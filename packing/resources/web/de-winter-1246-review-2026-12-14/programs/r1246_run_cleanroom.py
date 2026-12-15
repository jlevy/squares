"""Disclosed post-freeze data adapter and clean-room runner for #1246.

Written AFTER Commit 2 (checker freeze) and AFTER reading only prose docs (README.md,
PROOF.md, ARITHMETIC.md, FAMILIES.md, SOURCES.md, SPEED.md, paper/proof.typ) and CSV/data
headers — BEFORE reading any .py or .cpp source file in SquarePacking-LowerBounds.zip.

Calls the frozen clean-room modules (r1246_exact.py, r1246_decide_core.py,
r1246_frontier.py) without modifying them.
"""

from __future__ import annotations

import argparse
import csv
import gzip
import json
import random
import sys
import time
from fractions import Fraction
from pathlib import Path
from typing import Any

from r1246_decide_core import decide_field
from r1246_decide_core_v2 import decide_field_v2
from r1246_exact import (
    ExpandedRect,
    FieldSpec,
    RectRow,
    check_border,
    check_deletion,
    check_field_premises,
    check_unit_square_legal,
    exact_capture,
    fraction_is_terminating_decimal,
    half_extent,
    is_terminating_decimal_str,
    parse_exact_rational,
    unit_square_vertices,
)
from r1246_frontier import compare_claims_against_frontier


def load_grid_as_fieldspec(path: Path, expected_n: int, expected_side: Fraction) -> tuple[FieldSpec, dict[str, Any]]:
    """Parse a grids/G<n>_<side>.txt file strictly from paper/proof.typ specification."""
    lines = [ln.strip() for ln in path.read_text(encoding="utf-8").splitlines() if ln.strip()]
    if len(lines) != 3:
        raise ValueError(f"{path.name}: expected 3 non-empty lines, got {len(lines)}")
    hdr = [int(x) for x in lines[0].split()]
    if len(hdr) != 5:
        raise ValueError(f"{path.name}: expected 5 header ints, got {len(hdr)}")
    n, v_int, n_cells, s_int, d_int = hdr
    side = Fraction(v_int, s_int)
    errors: list[str] = []
    if n != expected_n:
        errors.append(f"N_MISMATCH:{n}!={expected_n}")
    if side != expected_side:
        errors.append(f"SIDE_MISMATCH:{side}!={expected_side}")
    if n_cells < 1 or s_int <= 0 or d_int <= 0:
        errors.append("INVALID_HEADER_PARAMS")

    zs = [int(x) for x in lines[1].split()]
    if len(zs) != n_cells + 1:
        errors.append(f"MESH_LEN:{len(zs)}!={n_cells + 1}")
    if zs[0] != 0 or zs[-1] != v_int:
        errors.append("MESH_ENDPOINTS")
    for i in range(n_cells):
        if zs[i] >= zs[i + 1]:
            errors.append(f"MESH_NOT_STRICTLY_INC:{i}")
            break
    for i in range(n_cells + 1):
        if zs[i] + zs[n_cells - i] != v_int:
            errors.append(f"MESH_NOT_SYMMETRIC:{i}")
            break

    half = (n_cells + 1) // 2
    expected_nums = half * (half + 1) // 2
    nums = [int(x) for x in lines[2].split()]
    if len(nums) != expected_nums:
        errors.append(f"NUMS_LEN:{len(nums)}!={expected_nums}")
    if any(c < 0 for c in nums):
        errors.append("NEGATIVE_NUMERATOR")

    # Exact integer mass sum over all N^2 cells
    int_mass_sum = 0
    rows: list[RectRow] = []
    scale_sd = s_int * s_int * d_int
    nonzero_cells = 0
    max_dens_num = 0
    if not errors:
        # Build unique D4 orbit representatives to pass to FieldSpec, OR direct expanded rects.
        # Notice: for each (i, j) in 0..N-1, putting mass_ij directly as a RectRow and
        # running D4 expansion gives identical density because the grid IS D4-symmetric!
        # Better: emit one RectRow per orbit (0 <= p <= q < half) with its full orbit mass!
        # Check: in a symmetric mesh, orbit of cell (p, q) has size:
        #   1 if p == q and 2*p == N-1 (center cell when N is odd)
        #   4 if p == q and 2*p < N-1 (diagonal cells)
        #   4 if p < q and (2*q == N-1) (midline cross cells when N is odd)
        #   8 otherwise
        # Putting 1 RectRow per nonzero cell (i, j) with mass = cell_mass is ALSO exact under
        # D4 expansion (since averaging a D4-invariant function over D4 leaves it identical!),
        # and avoids any orbit-multiplicity bug! Let's verify both match exact integer total.
        for i in range(n_cells):
            ri = min(i, n_cells - 1 - i)
            dx = zs[i + 1] - zs[i]
            x0 = Fraction(zs[i], s_int)
            x1 = Fraction(zs[i + 1], s_int)
            for j in range(n_cells):
                rj = min(j, n_cells - 1 - j)
                p, q = (ri, rj) if ri <= rj else (rj, ri)
                c_ij = nums[p + q * (q + 1) // 2]
                if c_ij == 0:
                    continue
                nonzero_cells += 1
                if c_ij > max_dens_num:
                    max_dens_num = c_ij
                dy = zs[j + 1] - zs[j]
                int_mass_sum += dx * dy * c_ij
                y0 = Fraction(zs[j], s_int)
                y1 = Fraction(zs[j + 1], s_int)
                cell_mass = Fraction(dx * dy * c_ij, scale_sd)
                rows.append(RectRow(x0, y0, x1, y1, cell_mass))

    total_mass = Fraction(int_mass_sum, scale_sd)
    if int_mass_sum >= n * scale_sd:
        errors.append("INT_MASS_GE_N")

    spec = FieldSpec(
        n=n,
        side=side,
        frame=side,
        rows=tuple(rows),
        declared_total=total_mass,
    )
    meta = {
        "kind": "grid",
        "ok": len(errors) == 0,
        "errors": errors,
        "n": n,
        "side": str(side),
        "N_cells": n_cells,
        "S": s_int,
        "D": d_int,
        "nonzero_cells": nonzero_cells,
        "total_mass": str(total_mass),
        "n_minus_total": str(Fraction(n) - total_mass),
        "n_minus_total_float": float(Fraction(n) - total_mass),
        "max_density_float": max_dens_num / d_int if d_int > 0 else 0.0,
    }
    return spec, meta


def load_json_field_as_fieldspec(
    path: Path, expected_n: int, target_side: Fraction
) -> tuple[FieldSpec, dict[str, Any]]:
    """Parse fields/<n>.json.gz into FieldSpec with concentric target_side."""
    with gzip.open(path, "rt", encoding="utf-8") as f:
        doc = json.load(f)
    n = int(doc["n"])
    frame = parse_exact_rational(str(doc["L"]))
    errors: list[str] = []
    if n != expected_n:
        errors.append(f"N_MISMATCH:{n}!={expected_n}")
    if doc.get("points"):
        errors.append("NONEMPTY_POINTS")
    rows: list[RectRow] = []
    for item in doc["rectangles"]:
        x0, y0, x1, y1 = (parse_exact_rational(str(v)) for v in item["rectangle"])
        m = parse_exact_rational(str(item["mass"]))
        rows.append(RectRow(x0, y0, x1, y1, m))
    decl = parse_exact_rational(str(doc["total_mass"])) if "total_mass" in doc else None
    spec = FieldSpec(n=n, side=target_side, frame=frame, rows=tuple(rows), declared_total=decl)
    prem = check_field_premises(spec)
    all_errors = errors + prem["errors"]
    meta = {
        "kind": "json_field",
        "ok": len(all_errors) == 0,
        "errors": all_errors,
        "n": n,
        "side": str(target_side),
        "frame": str(frame),
        "input_rows": len(rows),
        "board_rects": prem["board_rects"],
        "total_mass": prem["total_mass"],
        "n_minus_total": prem["n_minus_total"],
        "n_minus_total_float": prem["n_minus_total_float"],
        "cropped_outside_board_mass": prem["cropped_outside_board_mass"],
    }
    return spec, meta


def load_finite_txt_as_fieldspec(
    path: Path, expected_n: int, target_side: Fraction
) -> tuple[FieldSpec, dict[str, Any]]:
    """Parse upstream/data/finite/<n>.txt into FieldSpec with concentric target_side."""
    lines = [ln.strip() for ln in path.read_text(encoding="utf-8").splitlines() if ln.strip()]
    hdr = lines[0].split()
    n = int(hdr[0])
    frame = parse_exact_rational(hdr[1])
    decl_total = parse_exact_rational(hdr[2])
    errors: list[str] = []
    if n != expected_n:
        errors.append(f"N_MISMATCH:{n}!={expected_n}")
    rows: list[RectRow] = []
    for ln in lines[1:]:
        parts = ln.split()
        x0, y0, x1, y1, m = (parse_exact_rational(p) for p in parts)
        rows.append(RectRow(x0, y0, x1, y1, m))
    spec = FieldSpec(
        n=n, side=target_side, frame=frame, rows=tuple(rows), declared_total=decl_total
    )
    prem = check_field_premises(spec)
    all_errors = errors + prem["errors"]
    meta = {
        "kind": "finite_txt",
        "ok": len(all_errors) == 0,
        "errors": all_errors,
        "n": n,
        "side": str(target_side),
        "frame": str(frame),
        "input_rows": len(rows),
        "board_rects": prem["board_rects"],
        "total_mass": prem["total_mass"],
        "n_minus_total": prem["n_minus_total"],
        "n_minus_total_float": prem["n_minus_total_float"],
        "cropped_outside_board_mass": prem["cropped_outside_board_mass"],
    }
    return spec, meta


def load_cert_spec(
    src_root: Path, cat_row: dict[str, str]
) -> tuple[FieldSpec, dict[str, Any]]:
    n = int(cat_row["n"])
    side = parse_exact_rational(cat_row["side"])
    witness_rel = cat_row["witness"]
    wpath = src_root / witness_rel
    if witness_rel.startswith("grids/"):
        return load_grid_as_fieldspec(wpath, n, side)
    if witness_rel.endswith(".json.gz"):
        return load_json_field_as_fieldspec(wpath, n, side)
    if witness_rel.endswith(".txt"):
        return load_finite_txt_as_fieldspec(wpath, n, side)
    raise ValueError(f"unsupported witness path: {witness_rel}")


def probe_field_exact(
    rects: list[ExpandedRect], side: Fraction, *, seed: int = 1246, n_rand: int = 40
) -> dict[str, Any]:
    """Evaluate exact Fraction unit-square captures at corners, walls, 45-deg, and random poses."""
    rng = random.Random(seed)
    poses: list[tuple[str, Fraction, Fraction, Fraction]] = []
    # Axis-parallel corner, wall midpoints, center
    h0 = Fraction(1, 2)
    poses.append(("axis_corner", side - h0, side - h0, Fraction(0)))
    poses.append(("axis_wall_mid", side / 2, side - h0, Fraction(0)))
    poses.append(("axis_center", side / 2, side / 2, Fraction(0)))
    # Near-45 deg corner, wall, center (t = 41421/100000 < sqrt(2)-1)
    t45 = Fraction(41421, 100000)
    h45 = half_extent(t45)
    poses.append(("tilt45_corner", side - h45, side - h45, t45))
    poses.append(("tilt45_wall_mid", side / 2, side - h45, t45))
    poses.append(("tilt45_center", side / 2, side / 2, t45))
    # 3-4-5 rotation (t = 1/3)
    t345 = Fraction(1, 3)
    h345 = half_extent(t345)
    poses.append(("tilt345_corner", side - h345, side - h345, t345))
    # Random legal poses in reduced quadrant
    for i in range(n_rand):
        t = Fraction(rng.randint(0, 41421), 100000)
        h = half_extent(t)
        lo = side / 2
        hi = side - h
        if hi < lo:
            continue
        cx = lo + (hi - lo) * Fraction(rng.randint(0, 1000), 1000)
        cy = lo + (hi - lo) * Fraction(rng.randint(0, 1000), 1000)
        poses.append((f"rand_{i}", cx, cy, t))

    min_cap: Fraction | None = None
    min_label = ""
    below_one = 0
    checked = 0
    for label, cx, cy, t in poses:
        if not check_unit_square_legal(cx, cy, t, side):
            continue
        cap = exact_capture(rects, unit_square_vertices(cx, cy, t))
        checked += 1
        if cap < 1:
            below_one += 1
        if min_cap is None or cap < min_cap:
            min_cap = cap
            min_label = label

    return {
        "checked": checked,
        "below_one": below_one,
        "min_capture_float": float(min_cap) if min_cap is not None else None,
        "min_capture_excess": (float(min_cap) - 1.0) if min_cap is not None else None,
        "min_label": min_label,
    }


def cmd_premises_and_frontier(src_root: Path, frontier_dir: Path, out_dir: Path) -> None:
    t0 = time.perf_counter()
    with (src_root / "results.csv").open(encoding="utf-8") as f:
        res_rows = list(csv.DictReader(f))
    with (src_root / "catalog.csv").open(encoding="utf-8") as f:
        cat_by_id = {r["certificate"]: r for r in csv.DictReader(f)}

    # 1. Exact frontier comparison on all 220 rows against main
    claims: dict[int, Fraction] = {}
    terminating_errors: list[str] = []
    for r in res_rows:
        n = int(r["n"])
        side_s = r["side"].strip()
        if not is_terminating_decimal_str(side_s):
            terminating_errors.append(f"n={n}:{side_s}")
        val = parse_exact_rational(side_s)
        if not fraction_is_terminating_decimal(val):
            terminating_errors.append(f"n={n}:nonterm:{val}")
        claims[n] = val

    frontier_cmp = compare_claims_against_frontier(frontier_dir, claims)
    frontier_cmp["terminating_decimal_errors"] = terminating_errors
    (out_dir / "frontier-comparison.json").write_text(
        json.dumps(frontier_cmp, indent=2) + "\n", encoding="utf-8"
    )

    # 2. Exact premises for all distinct certificates used in results.csv + all derivations
    distinct_certs = sorted({r["certificate"] for r in res_rows})
    cert_results: dict[str, dict[str, Any]] = {}
    all_ok = True
    for cid in distinct_certs:
        cat_row = cat_by_id[cid]
        _spec, meta = load_cert_spec(src_root, cat_row)
        # Check catalog declared mass matches exact rational total_mass
        cat_mass = parse_exact_rational(cat_row["mass"])
        our_mass = parse_exact_rational(meta["total_mass"])
        mass_match = cat_mass == our_mass
        meta["catalog_mass_match"] = mass_match
        if not mass_match:
            meta["ok"] = False
            meta["errors"].append("CATALOG_MASS_MISMATCH")
        if not meta["ok"]:
            all_ok = False
        cert_results[cid] = meta

    # 3. Check all 220 rows (direct match or exact deletion/border transfer)
    transfer_checks: list[dict[str, Any]] = []
    for r in res_rows:
        n = int(r["n"])
        src_n = int(r["source_n"])
        bw = int(r["border_width"])
        cid = r["certificate"]
        claimed = parse_exact_rational(r["side"])
        cert_side = parse_exact_rational(cat_by_id[cid]["side"])
        if n == src_n:
            ok = (bw == 0) and (claimed == cert_side)
            chk = {"n": n, "source_n": src_n, "certificate": cid, "rule": "direct", "ok": ok}
        elif bw == 0:
            chk = check_deletion(
                n,
                src_n,
                premise_val=cert_side,
                premise_strict=True,
                claimed_val=claimed,
                claimed_strict=True,
            )
            chk["certificate"] = cid
        else:
            chk = check_border(
                n,
                src_n,
                bw,
                premise_val=cert_side,
                premise_strict=True,
                claimed_val=claimed,
                claimed_strict=True,
            )
            chk["certificate"] = cid
        if not chk["ok"]:
            all_ok = False
        transfer_checks.append(chk)

    # Also check all 220 rows of standalone.csv transfers!
    with (src_root / "standalone.csv").open(encoding="utf-8") as f:
        st_rows = list(csv.DictReader(f))
    standalone_transfer_ok = 0
    for r in st_rows:
        n = int(r["n"])
        src_n = int(r["source_n"])
        bw = int(r["border_width"])
        cid = r["certificate"]
        claimed = parse_exact_rational(r["side"])
        cert_side = parse_exact_rational(cat_by_id[cid]["side"])
        if n == src_n:
            ok = (bw == 0) and (claimed == cert_side)
        elif bw == 0:
            ok = check_deletion(
                n,
                src_n,
                premise_val=cert_side,
                premise_strict=True,
                claimed_val=claimed,
                claimed_strict=True,
            )["ok"]
        else:
            ok = check_border(
                n,
                src_n,
                bw,
                premise_val=cert_side,
                premise_strict=True,
                claimed_val=claimed,
                claimed_strict=True,
            )["ok"]
        if ok:
            standalone_transfer_ok += 1

    wall = time.perf_counter() - t0
    premises_report = {
        "ok": all_ok and len(terminating_errors) == 0 and standalone_transfer_ok == len(st_rows),
        "results_rows": len(res_rows),
        "distinct_certificates": len(distinct_certs),
        "certificates_passed": sum(1 for v in cert_results.values() if v["ok"]),
        "results_transfers_passed": sum(1 for v in transfer_checks if v["ok"]),
        "standalone_rows": len(st_rows),
        "standalone_transfers_passed": standalone_transfer_ok,
        "terminating_decimal_errors": terminating_errors,
        "wall_s": round(wall, 3),
        "min_n_minus_total": min(
            (
                (v["n_minus_total_float"], cid)
                for cid, v in cert_results.items()
            ),
            key=lambda x: x[0],
        ),
        "certificates": cert_results,
    }
    (out_dir / "premises-all-219.json").write_text(
        json.dumps(premises_report, indent=2) + "\n", encoding="utf-8"
    )
    sys.stdout.write(
        json.dumps(
            {
                "premises_ok": premises_report["ok"],
                "distinct_certificates": premises_report["distinct_certificates"],
                "certificates_passed": premises_report["certificates_passed"],
                "results_transfers_passed": premises_report["results_transfers_passed"],
                "standalone_transfers_passed": premises_report["standalone_transfers_passed"],
                "min_n_minus_total": premises_report["min_n_minus_total"],
                "frontier_summary": frontier_cmp["summary"],
                "wall_s": premises_report["wall_s"],
            },
            indent=2,
        )
        + "\n"
    )


def cmd_decide_sample(
    src_root: Path,
    certs: list[str],
    workers: int,
    out_path: Path,
    *,
    initial_bins: int = 256,
    max_nodes: int = 40_000,
    max_ang_splits: int = 8,
) -> None:
    with (src_root / "catalog.csv").open(encoding="utf-8") as f:
        cat_by_id = {r["certificate"]: r for r in csv.DictReader(f)}

    results: list[dict[str, Any]] = []
    t_all = time.perf_counter()
    for cid in certs:
        cat_row = cat_by_id[cid]
        spec, meta = load_cert_spec(src_root, cat_row)
        prem = check_field_premises(spec)
        probe = probe_field_exact(prem["rects"], spec.side, seed=1246 + spec.n, n_rand=30)
        dec = decide_field(
            spec,
            initial_bins=initial_bins,
            workers=workers,
            max_nodes_per_iv=max_nodes,
            max_ang_splits=max_ang_splits,
        )
        entry = {
            "certificate": cid,
            "kind": meta["kind"],
            "n": spec.n,
            "side": str(spec.side),
            "board_rects": prem["board_rects"],
            "n_minus_total": prem["n_minus_total"],
            "probe_k6": probe,
            "cleanroom_decision": dec,
        }
        results.append(entry)
        sys.stdout.write(
            f"[cleanroom] {cid}: status={dec['status']} ivs={dec.get('intervals')} "
            f"nodes={dec.get('nodes')} least_excess={dec.get('least_excess')} "
            f"probe_min={probe['min_capture_float']} wall={dec.get('wall_s')}s\n"
        )
        sys.stdout.flush()
        summary = {
            "ok": all(
                r["cleanroom_decision"]["ok"] and r["probe_k6"]["below_one"] == 0 for r in results
            ),
            "count": len(results),
            "passed": sum(1 for r in results if r["cleanroom_decision"]["ok"]),
            "total_wall_s": round(time.perf_counter() - t_all, 3),
            "results": results,
        }
        out_path.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")


def cmd_decide_v2(
    src_root: Path,
    certs: list[str],
    workers: int,
    out_path: Path,
    *,
    initial_bins: int = 128,
    root_depth: int = 14,
    child_depth: int = 6,
    max_ang_splits: int = 12,
) -> None:
    # Self-test v2 on valid and invalid synthetic fields before running on submission certs.
    side_s = Fraction(3, 2)
    rg = decide_field_v2(
        FieldSpec(3, side_s, side_s, (RectRow(Fraction(0), Fraction(0), side_s, side_s, Fraction(2295, 1000)),)),
        initial_bins=16,
        workers=2,
    )
    rb = decide_field_v2(
        FieldSpec(3, side_s, side_s, (RectRow(Fraction(0), Fraction(0), side_s, side_s, Fraction(22275, 10000)),)),
        initial_bins=8,
        workers=1,
        root_depth=4,
        child_depth=2,
        max_ang_splits=2,
    )
    assert rg["ok"] and not rb["ok"], (rg, rb)

    with (src_root / "catalog.csv").open(encoding="utf-8") as f:
        cat_by_id = {r["certificate"]: r for r in csv.DictReader(f)}

    results: list[dict[str, Any]] = []
    t_all = time.perf_counter()
    for cid in certs:
        cat_row = cat_by_id[cid]
        spec, meta = load_cert_spec(src_root, cat_row)
        prem = check_field_premises(spec)
        probe = probe_field_exact(prem["rects"], spec.side, seed=1246 + spec.n, n_rand=30)
        dec = decide_field_v2(
            spec,
            initial_bins=initial_bins,
            workers=workers,
            root_depth=root_depth,
            child_depth=child_depth,
            max_ang_splits=max_ang_splits,
        )
        entry = {
            "certificate": cid,
            "kind": meta["kind"],
            "n": spec.n,
            "side": str(spec.side),
            "board_rects": prem["board_rects"],
            "n_minus_total": prem["n_minus_total"],
            "probe_k6": probe,
            "cleanroom_decision": dec,
        }
        results.append(entry)
        sys.stdout.write(
            f"[cleanroom-v2] {cid}: status={dec['status']} splits={dec.get('ang_splits')} "
            f"nodes={dec.get('nodes')} leaves={dec.get('leaves')} "
            f"least_excess={dec.get('least_excess')} "
            f"probe_min={probe['min_capture_float']} wall={dec.get('wall_s')}s\n"
        )
        sys.stdout.flush()
        summary = {
            "selftest_v2": {"valid_ok": rg["ok"], "valid_nodes": rg["nodes"], "invalid_refused": not rb["ok"]},
            "ok": all(
                r["cleanroom_decision"]["ok"] and r["probe_k6"]["below_one"] == 0 for r in results
            ),
            "count": len(results),
            "passed": sum(1 for r in results if r["cleanroom_decision"]["ok"]),
            "total_wall_s": round(time.perf_counter() - t_all, 3),
            "results": results,
        }
        out_path.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")


def cmd_controls(src_root: Path, workers: int, out_path: Path) -> None:
    """Run clean-room negative/tamper controls K1-K5 on real #1246 certificates."""
    with (src_root / "catalog.csv").open(encoding="utf-8") as f:
        cat_by_id = {r["certificate"]: r for r in csv.DictReader(f)}

    targets = ["G126_11.472815", "B30_5.89525", "F37_6.50009"]
    k1_res: list[dict[str, Any]] = []
    k2_res: list[dict[str, Any]] = []
    k3_res: list[dict[str, Any]] = []
    k4_res: list[dict[str, Any]] = []

    for cid in targets:
        spec, _meta = load_cert_spec(src_root, cat_by_id[cid])
        # K1: scale all masses by 99/100
        scale = Fraction(99, 100)
        scaled_rows = tuple(
            RectRow(r.x0, r.y0, r.x1, r.y1, r.mass * scale) for r in spec.rows
        )
        spec_k1 = FieldSpec(spec.n, spec.side, spec.frame, scaled_rows)
        prem_k1 = check_field_premises(spec_k1)
        # Check exact capture at corner under scaled field (or probe)
        probe_k1 = probe_field_exact(prem_k1["rects"], spec.side, seed=99 + spec.n, n_rand=20)
        dec_k1 = decide_field(
            spec_k1, initial_bins=16, workers=workers, max_nodes_per_iv=4000, max_ang_splits=1
        )
        k1_res.append(
            {
                "certificate": cid,
                "refused": not dec_k1["ok"],
                "status": dec_k1["status"],
                "probe_min_capture": probe_k1["min_capture_float"],
                "probe_below_one": probe_k1["below_one"],
            }
        )

        # K2: add (n - total) to first row so total == n
        total = sum((r.mass for r in spec.rows), Fraction(0))
        gap = Fraction(spec.n) - total
        rows_k2 = (
            RectRow(
                spec.rows[0].x0,
                spec.rows[0].y0,
                spec.rows[0].x1,
                spec.rows[0].y1,
                spec.rows[0].mass + gap,
            ),
            *spec.rows[1:],
        )
        prem_k2 = check_field_premises(FieldSpec(spec.n, spec.side, spec.frame, rows_k2))
        k2_res.append(
            {
                "certificate": cid,
                "refused": (not prem_k2["ok"]) and ("TOTAL_MASS_GE_N" in prem_k2["errors"]),
                "errors": prem_k2["errors"],
            }
        )

        # K3: out-of-frame rectangle + negative mass
        r0 = spec.rows[0]
        rows_k3a = (RectRow(r0.x0, r0.y0, spec.frame + Fraction(1, 100), r0.y1, r0.mass), *spec.rows[1:])
        prem_k3a = check_field_premises(FieldSpec(spec.n, spec.side, spec.frame, rows_k3a))
        rows_k3b = (RectRow(r0.x0, r0.y0, r0.x1, r0.y1, -r0.mass), *spec.rows[1:])
        prem_k3b = check_field_premises(FieldSpec(spec.n, spec.side, spec.frame, rows_k3b))
        k3_res.append(
            {
                "certificate": cid,
                "out_of_frame_refused": (not prem_k3a["ok"]) and ("RECT_OUT_OF_FRAME:0" in prem_k3a["errors"]),
                "neg_mass_refused": (not prem_k3b["ok"]) and ("NONPOSITIVE_MASS:0" in prem_k3b["errors"]),
            }
        )

        # K4: enlarge board side by +0.05 (empty margin)
        enlarged = spec.side + Fraction(1, 20)
        spec_k4 = FieldSpec(spec.n, enlarged, spec.frame, spec.rows)
        prem_k4 = check_field_premises(spec_k4)
        probe_k4 = probe_field_exact(prem_k4["rects"], enlarged, seed=44 + spec.n, n_rand=10)
        dec_k4 = decide_field(
            spec_k4, initial_bins=16, workers=workers, max_nodes_per_iv=4000, max_ang_splits=1
        )
        k4_res.append(
            {
                "certificate": cid,
                "refused": not dec_k4["ok"],
                "status": dec_k4["status"],
                "probe_min_capture": probe_k4["min_capture_float"],
                "probe_below_one": probe_k4["below_one"],
            }
        )

    # K5: derivation tamper (invalid border count m = n + 2*isqrt(n) + 2, and inflated deletion)
    k5_a = check_border(
        171,
        292,
        4,
        premise_val=Fraction(17212, 1000),
        premise_strict=True,
        claimed_val=Fraction(13212, 1000),
        claimed_strict=True,
    )
    k5_b = check_deletion(
        112,
        111,
        premise_val=Fraction(10815511, 1000000),
        premise_strict=True,
        claimed_val=Fraction(10815511, 1000000) + Fraction(1, 10**9),
        claimed_strict=True,
    )
    k5_res = {
        "border_over_max_refused": not k5_a["ok"],
        "border_errors": k5_a["errors"],
        "inflated_deletion_refused": not k5_b["ok"],
        "deletion_errors": k5_b["errors"],
    }

    report = {
        "ok": (
            all(x["refused"] and x["probe_below_one"] > 0 for x in k1_res)
            and all(x["refused"] for x in k2_res)
            and all(x["out_of_frame_refused"] and x["neg_mass_refused"] for x in k3_res)
            and all(x["refused"] and x["probe_below_one"] > 0 for x in k4_res)
            and k5_res["border_over_max_refused"]
            and k5_res["inflated_deletion_refused"]
        ),
        "K1_mass_deflation": k1_res,
        "K2_total_mass_eq_n": k2_res,
        "K3_geometry_sign": k3_res,
        "K4_enlarged_board": k4_res,
        "K5_derivation_tamper": k5_res,
    }
    out_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    sys.stdout.write(json.dumps(report, indent=2) + "\n")


def main() -> None:
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="cmd", required=True)
    p1 = sub.add_parser("premises")
    p1.add_argument("--src", type=Path, required=True)
    p1.add_argument("--frontier", type=Path, required=True)
    p1.add_argument("--out-dir", type=Path, required=True)

    p2 = sub.add_parser("decide")
    p2.add_argument("--src", type=Path, required=True)
    p2.add_argument("--certs", nargs="+", required=True)
    p2.add_argument("--workers", type=int, default=6)
    p2.add_argument("--initial-bins", type=int, default=256)
    p2.add_argument("--max-nodes", type=int, default=40_000)
    p2.add_argument("--max-ang-splits", type=int, default=8)
    p2.add_argument("--out", type=Path, required=True)

    p2b = sub.add_parser("decide-v2")
    p2b.add_argument("--src", type=Path, required=True)
    p2b.add_argument("--certs", nargs="+", required=True)
    p2b.add_argument("--workers", type=int, default=6)
    p2b.add_argument("--initial-bins", type=int, default=128)
    p2b.add_argument("--root-depth", type=int, default=14)
    p2b.add_argument("--child-depth", type=int, default=6)
    p2b.add_argument("--max-ang-splits", type=int, default=12)
    p2b.add_argument("--out", type=Path, required=True)

    p3 = sub.add_parser("controls")
    p3.add_argument("--src", type=Path, required=True)
    p3.add_argument("--workers", type=int, default=4)
    p3.add_argument("--out", type=Path, required=True)

    args = parser.parse_args()
    if args.cmd == "premises":
        cmd_premises_and_frontier(args.src, args.frontier, args.out_dir)
    elif args.cmd == "decide":
        cmd_decide_sample(
            args.src,
            args.certs,
            args.workers,
            args.out,
            initial_bins=args.initial_bins,
            max_nodes=args.max_nodes,
            max_ang_splits=args.max_ang_splits,
        )
    elif args.cmd == "decide-v2":
        cmd_decide_v2(
            args.src,
            args.certs,
            args.workers,
            args.out,
            initial_bins=args.initial_bins,
            root_depth=args.root_depth,
            child_depth=args.child_depth,
            max_ang_splits=args.max_ang_splits,
        )
    elif args.cmd == "controls":
        cmd_controls(args.src, args.workers, args.out)


if __name__ == "__main__":
    main()
