#!/usr/bin/env python3
"""Route 1 (sqpack exact GMP verifier) + paired tamper controls on Route 1 & Route 2.

Runs this repository's official Witness/v2 loader and exact GMP verifier
(``sqpack.witness.load_witness`` + ``sqpack.witness.exact_verify(..., rational_backend="gmp")``)
on all three submitted witnesses (n = 497, 592, 636), cross-checks exact
standing-bound deltas against the published n=325..1024 witness manifest,
measures standing-witness padding for n = 497 and n = 592, and runs
negative/tamper controls (tightest-pair overlap push + box-wall shrink +
cardinality/shape tamper) on BOTH Route 1 (sqpack) and Route 2 (clean-room
``r1269_1270_exact``), verifying that both verifiers strictly refuse every
tampered configuration.
"""

from __future__ import annotations

import copy
import json
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from decimal import Decimal, localcontext
from fractions import Fraction
from pathlib import Path
from typing import Any

from r1269_1270_exact import (
    _edge_normals,
    _project_interval,
    ceiling_decimal,
    check_gobel_636_inequality,
    decide_squares,
    exact_terminating_decimal,
    parse_witness_v2,
)

from sqpack.witness import WitnessError, check_witness_semantics, exact_verify, load_witness

WITNESS_SCHEMA = (
    Path(__file__).resolve().parents[4] / "witnesses" / "witness.schema.yaml"
)


def _format_fraction_str(v: Fraction) -> str:
    return str(v.numerator) if v.denominator == 1 else f"{v.numerator}/{v.denominator}"


def _best_separating_normal(
    sq_i: tuple[tuple[Fraction, Fraction], ...],
    sq_j: tuple[tuple[Fraction, Fraction], ...],
) -> tuple[tuple[Fraction, Fraction], Fraction, int]:
    """Return (unit_normal, best_gap, direction_for_j_to_move_toward_i)."""
    best_gap: Fraction | None = None
    best_normal: tuple[Fraction, Fraction] = (Fraction(1), Fraction(0))
    best_dir = -1
    for sq in (sq_i, sq_j):
        for normal in _edge_normals(sq):  # type: ignore[arg-type]
            ilo, ihi = _project_interval(sq_i, normal)  # type: ignore[arg-type]
            jlo, jhi = _project_interval(sq_j, normal)  # type: ignore[arg-type]
            g1 = jlo - ihi
            if best_gap is None or g1 > best_gap:
                best_gap = g1
                best_normal = normal
                best_dir = -1
            g2 = ilo - jhi
            if g2 > best_gap:
                best_gap = g2
                best_normal = normal
                best_dir = 1
    assert best_gap is not None
    return best_normal, best_gap, best_dir


def _shift_witness_square(
    witness: dict[str, Any], sq_idx: int, dx: Fraction, dy: Fraction
) -> dict[str, Any]:
    mutated = copy.deepcopy(witness)
    entry = mutated["squares"][sq_idx]
    rep = mutated["representation"]
    if rep == "center-basis":
        cx = Fraction(entry["center"][0]) + dx
        cy = Fraction(entry["center"][1]) + dy
        entry["center"] = [_format_fraction_str(cx), _format_fraction_str(cy)]
    elif rep == "corners":
        entry["corners"] = [
            [_format_fraction_str(Fraction(pt[0]) + dx), _format_fraction_str(Fraction(pt[1]) + dy)]
            for pt in entry["corners"]
        ]
    else:
        raise ValueError(f"unsupported representation {rep!r}")
    return mutated


def _shrink_witness_side(witness: dict[str, Any], new_side: Fraction) -> dict[str, Any]:
    mutated = copy.deepcopy(witness)
    mutated["side"] = _format_fraction_str(new_side)
    return mutated


def _route2_verify_witness_dict(witness: dict[str, Any]) -> dict[str, Any]:
    side = Fraction(witness["side"])
    rep = witness["representation"]
    squares = []
    extra_failures: list[str] = []
    half = Fraction(1, 2)
    if len(witness["squares"]) != witness["n"]:
        extra_failures.append(
            f"cardinality mismatch: declared n={witness['n']}, got {len(witness['squares'])}"
        )
    for idx, entry in enumerate(witness["squares"]):
        if rep == "corners":
            pts = [(Fraction(pt[0]), Fraction(pt[1])) for pt in entry["corners"]]
            squares.append((pts[0], pts[1], pts[2], pts[3]))
        elif rep == "center-basis":
            cx, cy = Fraction(entry["center"][0]), Fraction(entry["center"][1])
            ux, uy = Fraction(entry["basis"][0]), Fraction(entry["basis"][1])
            if ux * ux + uy * uy != 1:
                extra_failures.append(f"square {idx} basis norm^2 != 1")
            vx, vy = -uy, ux
            p0 = (cx - half * ux - half * vx, cy - half * uy - half * vy)
            p1 = (cx + half * ux - half * vx, cy + half * uy - half * vy)
            p2 = (cx + half * ux + half * vx, cy + half * uy + half * vy)
            p3 = (cx - half * ux + half * vx, cy - half * uy + half * vy)
            squares.append((p0, p1, p2, p3))
        else:
            raise ValueError(f"unsupported representation {rep!r}")
    dec = decide_squares(squares, side, extra_failures=extra_failures)
    return {
        "valid": dec.valid,
        "overlapping_pairs": dec.overlapping_pairs,
        "wall_violations": dec.wall_violations,
        "method_disagreements": dec.method_disagreements,
        "failure_count": len(dec.failures),
        "first_failure": dec.failures[0] if dec.failures else None,
        "elapsed_seconds": round(dec.elapsed_seconds, 4),
    }


def _route1_verify_witness_dict(witness: dict[str, Any]) -> dict[str, Any]:
    t0 = time.perf_counter()
    res, rep = exact_verify(witness, rational_backend="gmp")
    elapsed = time.perf_counter() - t0
    return {
        "valid": bool(res["verification_passed"]),
        "n": res["n"],
        "side": res["side"],
        "pairs_tested": res["pairs_tested"],
        "touching_pairs": rep.touching_pairs,
        "strict_pairs": rep.strict_pairs,
        "container_contacts": rep.container_contacts,
        "minimum_containment_clearance": res["minimum_containment_clearance"],
        "minimum_best_pair_gap": res["minimum_best_pair_gap"],
        "failure_count": len(rep.failures),
        "first_failure": list(rep.failures[0]) if rep.failures else None,
        "elapsed_seconds": round(elapsed, 4),
    }


def _run_one_case(args: tuple[int, str, str, dict[str, Any], str | None]) -> dict[str, Any]:
    n, wpath_str, claimed_ceil12, st, standing_wpath_str = args
    wpath = Path(wpath_str)
    eps = Fraction(1, 10**30)

    # 1. Route 1 on unmodified witness
    witness = load_witness(wpath, fallback_schema=WITNESS_SCHEMA)
    r1 = _route1_verify_witness_dict(witness)

    # 2. Route 2 on unmodified witness
    _, squares, side, _ = parse_witness_v2(wpath)
    r2_dec = decide_squares(squares, side)
    assert r2_dec.valid and r2_dec.min_pair_indices is not None

    # 3. Standing bound delta (+ standing padding check for rational standing witnesses)
    ceil12_str, _ = ceiling_decimal(side, 12)
    term_dec = exact_terminating_decimal(side)
    delta_rec: dict[str, Any] = {
        "n": n,
        "new_side_exact": _format_fraction_str(side),
        "new_side_terminating_decimal": term_dec,
        "new_side_ceiling_12": ceil12_str,
        "claimed_ceiling_12": claimed_ceil12,
        "ceiling_matches_claim": ceil12_str == claimed_ceil12,
        "standing_author": st["author"],
        "standing_source_tier": st["source_tier"],
        "standing_source_name": st["source_name"],
        "standing_side_exact": st["side_exact"],
        "standing_witness_sha256": st["sha256"],
    }
    if st["kind"] == "rational":
        st_side = Fraction(st["side_exact"])
        st_ceil12, _ = ceiling_decimal(st_side, 12)
        diff = st_side - side
        with localcontext() as ctx:
            ctx.prec = 80
            diff_dec = Decimal(diff.numerator) / Decimal(diff.denominator)
        delta_rec["standing_ceiling_12"] = st_ceil12
        delta_rec["strictly_improves"] = bool(diff > 0)
        delta_rec["exact_improvement_rational"] = _format_fraction_str(diff)
        delta_rec["improvement_decimal_18"] = f"{diff_dec:.18f}"
        delta_rec["improvement_decimal_12"] = f"{diff_dec:.12f}"
        if standing_wpath_str is not None:
            _, st_sq, st_s, _ = parse_witness_v2(Path(standing_wpath_str))
            st_dec = decide_squares(st_sq, st_s)
            delta_rec["standing_witness_valid_r2"] = st_dec.valid
            delta_rec["standing_min_wall_clearance"] = st_dec.to_dict()["min_wall_clearance_approx"]
            delta_rec["standing_min_pair_gap"] = st_dec.to_dict()["min_pair_gap_approx"]
    else:
        gobel = check_gobel_636_inequality(side)
        delta_rec["standing_ceiling_12"] = "25.727922061358"
        delta_rec["strictly_improves"] = gobel["strictly_below_gobel"]
        delta_rec["gobel_exact_check"] = gobel

    # 4. Control K1: push tightest pair into overlap
    i_idx, j_idx = r2_dec.min_pair_indices
    normal, gap, direction = _best_separating_normal(squares[i_idx], squares[j_idx])
    push = gap + eps
    dx = direction * push * normal[0]
    dy = direction * push * normal[1]
    mut_ov = _shift_witness_square(witness, j_idx, dx, dy)
    r2_ov = _route2_verify_witness_dict(mut_ov)
    push_mode = f"normal_push(gap+1e-30) on pair ({i_idx}, {j_idx})"
    if r2_ov["overlapping_pairs"] == 0:
        ci_x = sum(p[0] for p in squares[i_idx]) / 4
        ci_y = sum(p[1] for p in squares[i_idx]) / 4
        cj_x = sum(p[0] for p in squares[j_idx]) / 4
        cj_y = sum(p[1] for p in squares[j_idx]) / 4
        pull = Fraction(1, 10**20)
        mut_ov = _shift_witness_square(witness, j_idx, (ci_x - cj_x) * pull, (ci_y - cj_y) * pull)
        r2_ov = _route2_verify_witness_dict(mut_ov)
        push_mode = f"center_pull(1e-20) on touching pair ({i_idx}, {j_idx})"
    r1_ov = _route1_verify_witness_dict(mut_ov)
    ov_ok = (
        (not r1_ov["valid"])
        and (not r2_ov["valid"])
        and (r2_ov["overlapping_pairs"] >= 1)
        and (r2_ov["method_disagreements"] == 0)
    )

    # 5. Control K2: shrink box past max coordinate extent by 1e-30
    max_coord = max(coord for sq in squares for pt in sq for coord in pt)
    mut_wall = _shrink_witness_side(witness, max_coord - eps)
    r2_wall = _route2_verify_witness_dict(mut_wall)
    r1_wall = _route1_verify_witness_dict(mut_wall)
    wall_ok = (
        (not r1_wall["valid"])
        and (not r2_wall["valid"])
        and (r2_wall["wall_violations"] >= 1)
        and (r2_wall["overlapping_pairs"] == 0)
    )

    # 6. Control K3: drop last square (cardinality mismatch refused by both Route 1 semantics & Route 2)
    mut_drop = copy.deepcopy(witness)
    mut_drop["squares"] = mut_drop["squares"][:-1]
    r1_drop_problems = check_witness_semantics(mut_drop)
    r2_drop = _route2_verify_witness_dict(mut_drop)
    drop_ok = (len(r1_drop_problems) >= 1) and (not r2_drop["valid"])

    return {
        "n": n,
        "route1": {"n": n, "file": wpath_str, "route1": r1},
        "delta": delta_rec,
        "controls": {
            "n": n,
            "K1_tightest_pair_overlap": {
                "mode": push_mode,
                "expected_refused": True,
                "passed": ov_ok,
                "route1": r1_ov,
                "route2": r2_ov,
            },
            "K2_box_wall_shrink": {
                "shrunk_below_max_coord_by": "1e-30",
                "original_min_wall_clearance": _format_fraction_str(r2_dec.min_wall_clearance),
                "expected_refused": True,
                "passed": wall_ok,
                "route1": r1_wall,
                "route2": r2_wall,
            },
            "K3_cardinality_drop": {
                "expected_refused": True,
                "passed": drop_ok,
                "route1_semantic_problems": r1_drop_problems,
                "route2": r2_drop,
            },
        },
        "all_ok": bool(r1["valid"] and ov_ok and wall_ok and drop_ok and delta_rec["ceiling_matches_claim"] and delta_rec["strictly_improves"]),
    }


def main() -> int:
    t0 = time.perf_counter()
    src = Path("/Volumes/spud-ext3/tmp/review-1269-1270-src/square-packing")
    stand_dir = Path("/Volumes/spud-ext3/tmp/review-1269-1270-src/n1024-standing")
    out_dir = Path(__file__).resolve().parent.parent / "out"
    out_dir.mkdir(parents=True, exist_ok=True)

    standing_manifest = json.loads((stand_dir / "manifest.json").read_text(encoding="utf-8"))
    standing_by_n = {row["n"]: row for row in standing_manifest["entries"]}

    work = [
        (
            497,
            str(src / "n497_n592/witnesses/n0497.yaml"),
            "22.780287243615",
            standing_by_n[497],
            str(stand_dir / "n-0497.yaml"),
        ),
        (
            592,
            str(src / "n497_n592/witnesses/n0592.yaml"),
            "24.796759942813",
            standing_by_n[592],
            str(stand_dir / "n-0592.yaml"),
        ),
        (
            636,
            str(src / "n636/witnesses/n-0636.yaml"),
            "25.727422603429",
            standing_by_n[636],
            None,
        ),
    ]

    with ProcessPoolExecutor(max_workers=3) as pool:
        results = list(pool.map(_run_one_case, work))

    results.sort(key=lambda r: r["n"])
    route1_results = [r["route1"] for r in results]
    controls_results = [r["controls"] for r in results]
    deltas_results = [r["delta"] for r in results]
    all_ok = all(r["all_ok"] for r in results)

    (out_dir / "route1-sqpack.json").write_text(json.dumps(route1_results, indent=2) + "\n", encoding="utf-8")
    (out_dir / "controls.json").write_text(json.dumps(controls_results, indent=2) + "\n", encoding="utf-8")
    (out_dir / "standing-deltas.json").write_text(json.dumps(deltas_results, indent=2) + "\n", encoding="utf-8")

    for r in results:
        n = r["n"]
        r1 = r["route1"]["route1"]
        c = r["controls"]
        sys.stdout.write(
            f"n={n}: R1_valid={r1['valid']} (pairs={r1['pairs_tested']}, t={r1['elapsed_seconds']}s) | "
            f"K1_overlap={c['K1_tightest_pair_overlap']['passed']} | "
            f"K2_wall={c['K2_box_wall_shrink']['passed']} | "
            f"K3_drop={c['K3_cardinality_drop']['passed']}\n"
        )
    sys.stdout.write(f"ALL_OK={all_ok} wall={time.perf_counter() - t0:.2f}s\n")
    return 0 if all_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
