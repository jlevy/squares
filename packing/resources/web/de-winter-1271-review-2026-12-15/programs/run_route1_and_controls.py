#!/usr/bin/env python3
"""Run Route 1 (sqpack exact GMP verifier) on all 8 #1271 witnesses and run
tamper/negative controls on BOTH Route 1 (sqpack) and Route 2 (clean-room).
"""

from __future__ import annotations

import argparse
import copy
import hashlib
import json
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from fractions import Fraction
from pathlib import Path
from typing import Any

from sqpack.witness import exact_verify, load_witness, validate_witness_document

# Import sibling clean-room verifier directly from its path.
sys.path.insert(0, str(Path(__file__).resolve().parent))
import verify_cleanroom_1271 as cleanroom  # noqa: E402


def _fmt_frac(val: Fraction) -> str:
    return str(val.numerator) if val.denominator == 1 else f"{val.numerator}/{val.denominator}"


def _run_route1_one(args: tuple[str, str]) -> dict[str, Any]:
    path_str, schema_str = args
    path = Path(path_str)
    schema = Path(schema_str)
    t0 = time.perf_counter()
    raw_bytes = path.read_bytes()
    sha = hashlib.sha256(raw_bytes).hexdigest()
    w = load_witness(path, fallback_schema=schema)
    res, rep = exact_verify(w, rational_backend="gmp")
    elapsed = time.perf_counter() - t0
    return {
        "file": path.name,
        "bytes": len(raw_bytes),
        "sha256": sha,
        "n": int(rep.n),
        "valid": bool(rep.valid),
        "pairs_tested": int(rep.pairs_tested),
        "touching_pairs": int(rep.touching_pairs),
        "strict_pairs": int(rep.strict_pairs),
        "container_contacts": int(rep.container_contacts),
        "side": str(res["side"]),
        "minimum_containment_clearance": str(res["minimum_containment_clearance"]),
        "minimum_best_pair_gap": str(res["minimum_best_pair_gap"]),
        "failure_count": len(rep.failures),
        "failures": [list(item) for item in rep.failures[:20]],
        "elapsed_seconds": round(elapsed, 4),
    }


def _find_tight_axis_direction(
    sq_i: tuple[cleanroom.Pt, cleanroom.Pt, cleanroom.Pt, cleanroom.Pt],
    sq_j: tuple[cleanroom.Pt, cleanroom.Pt, cleanroom.Pt, cleanroom.Pt],
) -> tuple[cleanroom.Pt, Fraction]:
    """Return unit normal `u` (directed from sq_i toward sq_j) and exact SAT gap."""
    axes: list[cleanroom.Pt] = []
    for sq in (sq_i, sq_j):
        e0 = (sq[1][0] - sq[0][0], sq[1][1] - sq[0][1])
        e1 = (sq[2][0] - sq[1][0], sq[2][1] - sq[1][1])
        axes.append((-e0[1], e0[0]))
        axes.append((-e1[1], e1[0]))

    best_gap: Fraction | None = None
    best_dir: cleanroom.Pt = (Fraction(1), Fraction(0))
    for ax in axes:
        lo_a, hi_a = cleanroom._proj_interval(sq_i, ax)  # noqa: SLF001
        lo_b, hi_b = cleanroom._proj_interval(sq_j, ax)  # noqa: SLF001
        g1 = lo_b - hi_a  # sq_j is in +ax direction from sq_i
        g2 = lo_a - hi_b  # sq_j is in -ax direction from sq_i
        if g1 >= g2:
            gap = g1
            direction = ax
        else:
            gap = g2
            direction = (-ax[0], -ax[1])
        if best_gap is None or gap > best_gap:
            best_gap = gap
            best_dir = direction
    assert best_gap is not None
    return best_dir, best_gap


def _eval_both_routes(doc: dict[str, Any], schema: Path) -> dict[str, Any]:
    """Evaluate a tampered in-memory Witness/v2 document on both Route 1 and Route 2."""
    # Route 1 (sqpack)
    t1 = time.perf_counter()
    try:
        w = validate_witness_document(doc, path=schema, fallback_schema=schema)
        _, rep = exact_verify(w, rational_backend="gmp")
        r1_valid = bool(rep.valid)
        r1_failures = [f"{kind}: {detail}" for kind, detail in rep.failures[:10]]
    except Exception as exc:  # noqa: BLE001
        r1_valid = False
        r1_failures = [f"exception: {exc}"]
    r1_elapsed = round(time.perf_counter() - t1, 4)

    # Route 2 (clean-room)
    t2 = time.perf_counter()
    try:
        parsed = cleanroom.parse_witness_doc(doc)
        res2 = cleanroom.verify_witness_data(parsed)
        r2_valid = bool(res2.valid)
        r2_failures = list(res2.failures[:10])
        r2_disagree = res2.method_a_b_disagreements
    except Exception as exc:  # noqa: BLE001
        r2_valid = False
        r2_failures = [f"exception: {exc}"]
        r2_disagree = 0
    r2_elapsed = round(time.perf_counter() - t2, 4)

    return {
        "route1_valid": r1_valid,
        "route1_failures": r1_failures,
        "route1_elapsed_s": r1_elapsed,
        "route2_valid": r2_valid,
        "route2_failures": r2_failures,
        "route2_method_a_b_disagreements": r2_disagree,
        "route2_elapsed_s": r2_elapsed,
        "both_refused": (not r1_valid) and (not r2_valid),
    }


def _build_tampered_controls(path: Path) -> list[dict[str, Any]]:
    base_doc = json.loads(path.read_text(encoding="utf-8"))
    parsed = cleanroom.parse_witness_doc(base_doc)
    base_res = cleanroom.verify_witness_data(parsed)
    assert base_res.valid and base_res.min_pair_indices is not None

    eps = Fraction(1, 10**60)
    side = parsed.side
    cases: list[dict[str, Any]] = []

    # C1: Push tightest pair (i, j) into exact overlap by 10^-60 along its separating axis.
    i, j = base_res.min_pair_indices
    u_dir, exact_gap = _find_tight_axis_direction(parsed.squares[i], parsed.squares[j])
    shift = exact_gap + eps
    doc_c1 = copy.deepcopy(base_doc)

    def shifted_corners(idx: int, dx: Fraction, dy: Fraction) -> list[list[str]]:
        return [
            [_fmt_frac(x + dx), _fmt_frac(y + dy)]
            for x, y in parsed.squares[idx]
        ]

    def fits_box(idx: int, dx: Fraction, dy: Fraction) -> bool:
        return all(
            0 <= x + dx <= side and 0 <= y + dy <= side
            for x, y in parsed.squares[idx]
        )

    dx_j, dy_j = -shift * u_dir[0], -shift * u_dir[1]
    dx_i, dy_i = shift * u_dir[0], shift * u_dir[1]
    if fits_box(j, dx_j, dy_j):
        moved_idx = j
        doc_c1["witness"]["squares"][j]["corners"] = shifted_corners(j, dx_j, dy_j)
    elif fits_box(i, dx_i, dy_i):
        moved_idx = i
        doc_c1["witness"]["squares"][i]["corners"] = shifted_corners(i, dx_i, dy_i)
    else:
        moved_idx = j
        doc_c1["witness"]["squares"][j]["corners"] = shifted_corners(j, dx_j / 2, dy_j / 2)
        doc_c1["witness"]["squares"][i]["corners"] = shifted_corners(i, dx_i / 2, dy_i / 2)

    cases.append(
        {
            "file": path.name,
            "n": parsed.n,
            "meta": {
                "control": "C1_tightest_pair_overlap",
                "pair_indices": [i, j],
                "moved_square_index": moved_idx,
                "target_overlap": "1e-60",
            },
            "doc": doc_c1,
        }
    )

    # C2: Shrink container side strictly below max corner coordinate by 10^-60.
    max_coord = max(max(x, y) for sq in parsed.squares for x, y in sq)
    doc_c2 = copy.deepcopy(base_doc)
    doc_c2["witness"]["side"] = _fmt_frac(max_coord - eps)
    cases.append(
        {
            "file": path.name,
            "n": parsed.n,
            "meta": {
                "control": "C2_shrink_box_past_wall",
                "original_side_minus_max_coord": str(side - max_coord),
                "target_overflow": "1e-60",
            },
            "doc": doc_c2,
        }
    )

    # C3: Deform corner 1 of square 0 by +-10^-60 in x (pure shape violation).
    doc_c3 = copy.deepcopy(base_doc)
    c1_x, c1_y = parsed.squares[0][1]
    delta_x = eps if c1_x + eps <= side else -eps
    doc_c3["witness"]["squares"][0]["corners"][1] = [_fmt_frac(c1_x + delta_x), _fmt_frac(c1_y)]
    cases.append(
        {
            "file": path.name,
            "n": parsed.n,
            "meta": {
                "control": "C3_deform_square_corner",
                "square_index": 0,
                "corner_index": 1,
                "perturbation": "1e-60",
            },
            "doc": doc_c3,
        }
    )

    # C4: Duplicate square 0 into square n-1 (identical overlapping square).
    doc_c4 = copy.deepcopy(base_doc)
    doc_c4["witness"]["squares"][-1]["corners"] = copy.deepcopy(
        doc_c4["witness"]["squares"][0]["corners"]
    )
    cases.append(
        {
            "file": path.name,
            "n": parsed.n,
            "meta": {
                "control": "C4_duplicate_square",
                "duplicated_from": 0,
                "overwritten_index": parsed.n - 1,
            },
            "doc": doc_c4,
        }
    )
    return cases


def _run_one_control(args: tuple[dict[str, Any], str]) -> dict[str, Any]:
    case, schema_str = args
    ev = _eval_both_routes(case["doc"], Path(schema_str))
    return {
        "file": case["file"],
        "n": case["n"],
        **case["meta"],
        **ev,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--witness-dir", type=Path, required=True)
    parser.add_argument("--schema", type=Path, required=True)
    parser.add_argument("--route1-out", type=Path, required=True)
    parser.add_argument("--controls-out", type=Path, required=True)
    parser.add_argument("--workers", type=int, default=8)
    parser.add_argument("--controls-only", action="store_true")
    parser.add_argument(
        "--control-counts",
        type=int,
        nargs="+",
        default=[328, 374, 737, 971],
    )
    args = parser.parse_args()

    witness_files = sorted(args.witness_dir.glob("n-*.yaml"))
    if not witness_files:
        raise SystemExit(f"no witness files under {args.witness_dir}")

    r1_all_valid = True
    if not args.controls_only:
        t_all = time.perf_counter()
        print(f"Running Route 1 (sqpack GMP exhaustive) on {len(witness_files)} witnesses...")
        with ProcessPoolExecutor(max_workers=args.workers) as pool:
            r1_rows = list(
                pool.map(_run_route1_one, [(str(p), str(args.schema)) for p in witness_files])
            )

        for row in r1_rows:
            status = "VALID" if row["valid"] else "INVALID"
            print(
                f"  R1 {status:7s} {row['file']:12s} n={row['n']:4d} "
                f"pairs={row['pairs_tested']:6d} touch={row['touching_pairs']} "
                f"({row['elapsed_seconds']:.2f}s)"
            )

        r1_all_valid = all(r["valid"] for r in r1_rows)
        args.route1_out.parent.mkdir(parents=True, exist_ok=True)
        args.route1_out.write_text(
            json.dumps(
                {
                    "checker": "sqpack.witness.exact_verify(rational_backend='gmp')",
                    "total_elapsed_seconds": round(time.perf_counter() - t_all, 4),
                    "all_valid": r1_all_valid,
                    "results": r1_rows,
                },
                indent=2,
            )
            + "\n",
            encoding="utf-8",
        )

    control_files = [
        p for p in witness_files if any(f"n-{n:04d}.yaml" == p.name for n in args.control_counts)
    ]
    all_cases: list[dict[str, Any]] = []
    for p in control_files:
        all_cases.extend(_build_tampered_controls(p))

    print(
        f"Running {len(all_cases)} tamper controls (C1-C4 x {len(control_files)} counts) "
        f"on both routes with {args.workers} workers...",
        flush=True,
    )
    t_ctrl = time.perf_counter()
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        flat_results = list(
            pool.map(_run_one_control, [(case, str(args.schema)) for case in all_cases])
        )

    grouped: dict[str, dict[str, Any]] = {}
    for res in flat_results:
        fname = res["file"]
        entry = grouped.setdefault(
            fname, {"file": fname, "n": res["n"], "controls": []}
        )
        entry["controls"].append({k: v for k, v in res.items() if k not in ("file", "n")})

    ctrl_rows = list(grouped.values())
    for row in ctrl_rows:
        row["all_controls_refused"] = all(c["both_refused"] for c in row["controls"])
        ok = "PASS" if row["all_controls_refused"] else "FAIL"
        print(f"  CTRL {ok} {row['file']} (n={row['n']}):", flush=True)
        for c in row["controls"]:
            print(
                f"    {c['control']:26s} R1_valid={c['route1_valid']} "
                f"R2_valid={c['route2_valid']} R2_disagree={c['route2_method_a_b_disagreements']} "
                f"(R1 {c['route1_elapsed_s']:.1f}s, R2 {c['route2_elapsed_s']:.1f}s)",
                flush=True,
            )

    args.controls_out.parent.mkdir(parents=True, exist_ok=True)
    args.controls_out.write_text(
        json.dumps(
            {
                "total_elapsed_seconds": round(time.perf_counter() - t_ctrl, 4),
                "all_controls_refused": all(r["all_controls_refused"] for r in ctrl_rows),
                "results": ctrl_rows,
            },
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )

    if not r1_all_valid:
        return 1
    if not all(r["all_controls_refused"] for r in ctrl_rows):
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
