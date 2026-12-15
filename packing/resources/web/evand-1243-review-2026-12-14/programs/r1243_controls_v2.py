#!/usr/bin/env python3
"""Subject positive and negative controls (K1-K9) for Stage 4 review lane r1243 (#1243), v2.

Minimal post-freeze fix to the controls driver only (imports frozen r1243_exact.py verbatim):
  1. Pass `n` explicitly to `_rec(...)` so every record has boolean `as_expected`.
  2. Handle YAML block-wrapped `exact_form:` values (e.g. `packing/frontier/n-206.md`)
     where the rational appears on the indented line following `exact_form:`.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
import time
from fractions import Fraction
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))
import r1243_exact as ex

EPS = Fraction(1, 10**30)

ISSUE_CLAIMS: dict[int, dict[str, str]] = {
    155: {
        "ceil12": "12.951440609832",
        "reg_ceil12": "12.952260944651",
        "improvement_str": "8.20e-4",
        "s_prime_str": "12.951440609831853747347862751882",
        "sha256": "c32cd335a2b914bad617c247d01c2d04c8875b12f6049b65b6baaf34edcb5514",
        "reg_sha256": "2f65d5a2e00c5f872f53dcfb1aa37bb6f40eb59093f30249dc3c9c799b812bea",
    },
    206: {
        "ceil12": "14.860133426996",
        "reg_ceil12": "14.860158663392",
        "improvement_str": "2.52e-5",
        "s_prime_str": "14.86013342699576400606212711558",
        "sha256": "bdb24242753dfb17db8b4fa75f54205a0dbb1cf3b69fe11291185b9a75da20b7",
        "reg_sha256": "7ee08b0eac6397ec0366d6b4db8ff48a7163dff159e968cf86b7da615a3ae094",
    },
    271: {
        "ceil12": "16.947786891164",
        "reg_ceil12": "16.948940028372",
        "improvement_str": "1.15e-3",
        "s_prime_str": "16.947786891163543611171899281043",
        "sha256": "cbc4a34dbb1dd7fed7e2bb1c5db763b5e68c57a2c5eaaf09ba38f08740a72631",
        "reg_sha256": "91016585e82d7001a52dd2e27eb7b6cbc2dcf7340149d11afc574d37d276c9c3",
    },
    292: {
        "ceil12": "17.589053943332",
        "reg_ceil12": "17.590016439231",
        "improvement_str": "9.62e-4",
        "s_prime_str": "17.589053943331050005706866253627",
        "sha256": "dd1b9f3818b1b2e22027d5e52f85b102760d48e774d84a1feda3da2b318e8287",
        "reg_sha256": "1296ea1f8ee5435b3b8e585fae430779144a8eb0e25a610415c75e761404065e",
    },
    306: {
        "ceil12": "17.962897960649",
        "reg_ceil12": "17.963433717492",
        "improvement_str": "5.36e-4",
        "s_prime_str": "17.96289796064818884026321684209",
        "sha256": "2f10bf52be0f358a2ba71483ef8069a36a10e9fe486fc5a1c08088e303a8a3c7",
        "reg_sha256": "8202064fa8321274d2b1e85b11925d632b1107cfa1a4655e5d9843bb9cbd6cf0",
    },
    308: {
        "ceil12": "17.993415893337",
        "reg_ceil12": "17.995554047369",
        "improvement_str": "2.14e-3",
        "s_prime_str": "17.993415893336004502687748598964",
        "sha256": "d381208c9f4c5e58e8758a5dcae597cfdfc887b900dbe11e6d5d1eb896ebb100",
        "reg_sha256": "a0998028fb7bd7dc489045a7ec8ee6690a38b1f7c5f4bd8f25da8239d0975e4d",
    },
}


def read_frontier_verified_exact(frontier_path: Path) -> Fraction:
    """Extract verified_upper_bound.exact_form from a frontier case markdown file (stdlib only)."""
    text = frontier_path.read_text(encoding="utf-8")
    parts = text.split("---", 2)
    if len(parts) < 3:
        raise ValueError(f"Missing YAML frontmatter in {frontier_path}")
    fm_lines = parts[1].splitlines()
    in_verified = False
    expect_next = False
    for line in fm_lines:
        if re.match(r"^\s*verified_upper_bound:\s*$", line):
            in_verified = True
            expect_next = False
            continue
        if in_verified:
            if expect_next:
                tok = line.strip().strip("'\"")
                return ex.parse_rational(tok)
            m = re.match(r"^\s*exact_form:\s*(.*?)\s*$", line)
            if m:
                val = m.group(1).strip().strip("'\"")
                if val:
                    return ex.parse_rational(val)
                expect_next = True
                continue
            if re.match(r"^\s{2}[a-z_]+:", line):
                break
    raise ValueError(f"verified_upper_bound.exact_form not found in {frontier_path}")


def _rec(
    out: list[dict[str, Any]],
    n: int,
    cid: str,
    name: str,
    as_expected: bool,
    detail: str = "",
    *,
    is_probe: bool = False,
) -> None:
    if not isinstance(as_expected, bool):
        raise TypeError(f"as_expected must be bool, got {type(as_expected)}: {as_expected!r}")
    out.append(
        {
            "n": n,
            "control": cid,
            "name": name,
            "as_expected": as_expected,
            "is_probe": is_probe,
            "detail": detail,
        }
    )


def run_controls_for_count(
    n: int,
    cert_dir: Path,
    frontier_dir: Path,
) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    records: list[dict[str, Any]] = []
    claim = ISSUE_CLAIMS[n]
    primary_path = cert_dir / f"s{n}_1213.cert"
    reg_path = cert_dir / f"s{n}_1213_regularized.cert"

    # H1 digest check
    p_sha = hashlib.sha256(primary_path.read_bytes()).hexdigest()
    r_sha = hashlib.sha256(reg_path.read_bytes()).hexdigest()
    _rec(records, n, "H1", "primary_sha256", p_sha == claim["sha256"], p_sha)
    _rec(records, n, "H1", "regularized_sha256", r_sha == claim["reg_sha256"], r_sha)

    # Full primary & regularized exact checks
    p_receipt, p_squares, side = ex.verify_cert_file(primary_path, expected_n=n)
    r_receipt, r_squares, r_side = ex.verify_cert_file(reg_path, expected_n=n)
    _rec(records, n, "H2_H5", "primary_valid", bool(p_receipt["valid"]), p_receipt["verdict"])
    _rec(records, n, "H2_H5", "regularized_valid", bool(r_receipt["valid"]), r_receipt["verdict"])

    # Obtain tightest pair from full primary verification
    base_res = ex.verify_squares(p_squares, side)
    ma = base_res["pairs"]["method_a"]
    min_pair: tuple[int, int] = ma["min_pair"]
    min_gap: Fraction = ma["min_gap"]
    min_normal: ex.Point = ma["min_normal"]
    i_min, j_min = min_pair

    # K1: Sharp pair contact and 1e-30 overlap on tightest pair
    sj = p_squares[j_min]
    sj_touch = ex.build_square(
        j_min,
        sj.cx - min_gap * min_normal[0],
        sj.cy - min_gap * min_normal[1],
        sj.t,
    )
    touch_gap, _ = ex.pair_gap_method_a(p_squares[i_min], sj_touch)
    touch_area = ex.clip_intersection_twice_area_method_b(p_squares[i_min].corners, sj_touch.corners)
    sq_k1_touch = list(p_squares)
    sq_k1_touch[j_min] = sj_touch
    res_k1_touch = ex.verify_squares(sq_k1_touch, side)
    _rec(
        records,
        n,
        "K1_contact",
        "tightest_pair_exact_contact",
        bool(
            touch_gap == 0
            and touch_area == 0
            and res_k1_touch["valid"]
            and res_k1_touch["pairs"]["method_a"]["touching"] >= 1
        ),
        f"pair=({i_min},{j_min}) min_gap={float(min_gap):.3e} whole_valid={res_k1_touch['valid']} touching={res_k1_touch['pairs']['method_a']['touching']}",
    )

    sj_ov = ex.build_square(
        j_min,
        sj.cx - (min_gap + EPS) * min_normal[0],
        sj.cy - (min_gap + EPS) * min_normal[1],
        sj.t,
    )
    sq_k1_ov = list(p_squares)
    sq_k1_ov[j_min] = sj_ov
    res_k1_ov = ex.verify_squares(sq_k1_ov, side)
    ov_a_pairs = {(p["i"], p["j"]) for p in res_k1_ov["pairs"]["method_a"]["overlapping_pairs"]}
    ov_b_pairs = {(p["i"], p["j"]) for p in res_k1_ov["pairs"]["method_b"]["overlapping_pairs"]}
    _rec(
        records,
        n,
        "K1_overlap",
        "tightest_pair_overlap_1e-30",
        bool(
            (not res_k1_ov["valid"])
            and (i_min, j_min) in ov_a_pairs
            and (i_min, j_min) in ov_b_pairs
            and len(res_k1_ov["pairs"]["disagreements"]) == 0
        ),
        f"pair=({i_min},{j_min}) ov_a={len(ov_a_pairs)} ov_b={len(ov_b_pairs)}",
    )

    # K2: Wall exact extent, extent - 1e-30, left-wall shift, uniform contraction
    max_ext: Fraction = base_res["walls"]["max_extent"]
    res_ext = ex.verify_squares(p_squares, max_ext)
    _rec(
        records,
        n,
        "K2_wall_exact",
        "side_lowered_to_extent",
        bool(res_ext["valid"] and res_ext["walls"]["zero"] >= 1),
        f"side_minus_ext={float(side - max_ext):.3e} wall_zero={res_ext['walls']['zero']}",
    )

    res_ext_fail = ex.verify_squares(p_squares, max_ext - EPS)
    _rec(
        records,
        n,
        "K2_wall_fail",
        "side_below_extent_1e-30",
        bool((not res_ext_fail["valid"]) and res_ext_fail["walls"]["negative"] >= 1 and res_ext_fail["pairs"]["ok"]),
        f"wall_neg={res_ext_fail['walls']['negative']}",
    )

    shift_x = min(sq.min_x for sq in p_squares) + EPS
    sq_left_fail = [ex.build_square(sq.index, sq.cx - shift_x, sq.cy, sq.t) for sq in p_squares]
    res_left_fail = ex.verify_squares(sq_left_fail, side)
    _rec(
        records,
        n,
        "K2_wall_fail",
        "shift_left_past_x0_1e-30",
        bool((not res_left_fail["valid"]) and res_left_fail["walls"]["negative"] >= 1 and res_left_fail["pairs"]["ok"]),
        f"wall_neg={res_left_fail['walls']['negative']}",
    )

    # Uniform contraction
    ctr = ex.uniform_contraction(p_squares, side)
    lam: Fraction = ctr["lambda_star"]
    dx_s, dy_s = ctr["shift"]
    c_side: Fraction = ctr["contracted_side"]
    sq_ctr_ok = [
        ex.build_square(sq.index, sq.cx * lam + dx_s, sq.cy * lam + dy_s, sq.t)
        for sq in p_squares
    ]
    res_ctr_ok = ex.verify_squares(sq_ctr_ok, c_side)
    lam_bad = lam - EPS
    sq_ctr_bad = [
        ex.build_square(sq.index, sq.cx * lam_bad + dx_s, sq.cy * lam_bad + dy_s, sq.t)
        for sq in p_squares
    ]
    res_ctr_bad = ex.verify_squares(sq_ctr_bad, c_side)
    _rec(
        records,
        n,
        "K2_contract",
        "uniform_contraction_lambda_star_and_minus_1e-30",
        bool(
            res_ctr_ok["valid"]
            and res_ctr_ok["pairs"]["method_a"]["touching"] >= 1
            and (not res_ctr_bad["valid"])
            and res_ctr_bad["pairs"]["method_a"]["overlapping_count"] >= 1
            and res_ctr_bad["pairs"]["method_b"]["overlapping_count"] >= 1
        ),
        f"margin={float(ctr['margin']):.3e} binding={ctr['binding_pair']} touch={res_ctr_ok['pairs']['method_a']['touching']} bad_ov={res_ctr_bad['pairs']['method_a']['overlapping_count']}",
    )

    # K3: Count and duplicate mutations
    sq_dup = list(p_squares[:-1]) + [ex.build_square(n - 1, p_squares[0].cx, p_squares[0].cy, p_squares[0].t)]
    res_dup = ex.verify_squares(sq_dup, side)
    _rec(
        records,
        n,
        "K3_count_dup",
        "replace_last_with_first",
        bool(
            (not res_dup["valid"])
            and res_dup["pairs"]["method_a"]["overlapping_count"] >= 1
            and res_dup["pairs"]["method_b"]["overlapping_count"] >= 1
        ),
        f"ov={res_dup['pairs']['method_a']['overlapping_count']}",
    )

    raw_text = primary_path.read_text(encoding="utf-8")
    raw_lines = [ln for ln in raw_text.splitlines() if ln.strip() and not ln.strip().startswith("#")]
    drop_refused = False
    try:
        ex.parse_cert_text("\n".join(raw_lines[:-1]) + "\n", expected_n=n)
    except ex.CertFormatError:
        drop_refused = True
    _rec(records, n, "K3_count_dup", "drop_last_row_refused", drop_refused, "")

    append_refused = False
    try:
        ex.parse_cert_text("\n".join(raw_lines + [raw_lines[1]]) + "\n", expected_n=n)
    except ex.CertFormatError:
        append_refused = True
    _rec(records, n, "K3_count_dup", "append_row_refused", append_refused, "")

    # K4: Shape mutations
    turned_idx = next((sq.index for sq in p_squares if sq.ux != 0 and sq.uy != 0), 0)
    k4_all_refused = True
    for idx in sorted({0, turned_idx}):
        sq = p_squares[idx]
        for factor in (1 + EPS, 1 - EPS):
            scaled_c = tuple(
                (sq.cx + (px - sq.cx) * factor, sq.cy + (py - sq.cy) * factor)
                for px, py in sq.corners
            )
            mut = list(p_squares)
            mut[idx] = ex.build_square_from_corners(idx, scaled_c)  # type: ignore[arg-type]
            rm = ex.verify_squares(mut, side)
            if rm["valid"] or rm["unit_squares_ok"]:
                k4_all_refused = False
    c0, c1, c2, c3 = p_squares[turned_idx].corners
    mut_skew = list(p_squares)
    mut_skew[turned_idx] = ex.build_square_from_corners(turned_idx, ((c0[0] + EPS, c0[1]), c1, c2, c3))
    r_skew = ex.verify_squares(mut_skew, side)
    if r_skew["valid"] or r_skew["unit_squares_ok"]:
        k4_all_refused = False
    _rec(records, n, "K4_shape", "non_unit_and_skew_1e-30_refused", k4_all_refused, f"tested_indices={sorted({0, turned_idx})}")

    # K5: Orientation mutations
    sq_neg_all = [
        ex.build_square(sq.index, sq.cx, sq.cy, -sq.t) if (sq.ux != 0 and sq.uy != 0) else sq
        for sq in p_squares
    ]
    res_neg_all = ex.verify_squares(sq_neg_all, side)
    _rec(
        records,
        n,
        "K5_orient_negate_all",
        "negate_all_turned_tangents",
        bool((not res_neg_all["valid"]) and res_neg_all["pairs"]["method_a"]["overlapping_count"] >= 1),
        f"ov={res_neg_all['pairs']['method_a']['overlapping_count']} wall_neg={res_neg_all['walls']['negative']}",
    )

    turned_indices = [sq.index for sq in p_squares if sq.ux != 0 and sq.uy != 0 and sq.t != 1 and sq.t != -1][:3]
    sq_reparam = list(p_squares)
    for k, idx in enumerate(turned_indices):
        sq = p_squares[idx]
        t_new = (1 + sq.t) / (1 - sq.t) if k % 2 == 0 else -Fraction(1, 1) / sq.t
        sq_reparam[idx] = ex.build_square(idx, sq.cx, sq.cy, t_new)
    res_reparam = ex.verify_squares(sq_reparam, side)
    _rec(
        records,
        n,
        "K5_orient_reparam",
        "quarter_turn_reparam_3_squares",
        bool(
            res_reparam["valid"]
            and res_reparam["pairs"]["method_a"]["min_gap"] == min_gap
            and res_reparam["walls"]["min_slack"] == base_res["walls"]["min_slack"]
        ),
        f"indices={turned_indices}",
    )

    # K6: Board symmetry & order permutation invariance
    sq_refl = [ex.build_square(sq.index, side - sq.cx, sq.cy, -sq.t) for sq in p_squares]
    res_refl = ex.verify_squares(sq_refl, side)
    sq_qturn = [ex.build_square(sq.index, side - sq.cy, sq.cx, sq.t) for sq in p_squares]
    res_qturn = ex.verify_squares(sq_qturn, side)
    sq_rev = [
        ex.build_square(new_i, sq.cx, sq.cy, sq.t)
        for new_i, sq in enumerate(reversed(p_squares))
    ]
    res_rev = ex.verify_squares(sq_rev, side)
    _rec(
        records,
        n,
        "K6_symmetry",
        "reflect_qturn_reverse",
        bool(
            res_refl["valid"]
            and res_qturn["valid"]
            and res_rev["valid"]
            and res_refl["pairs"]["method_a"]["min_gap"] == min_gap
            and res_qturn["pairs"]["method_a"]["min_gap"] == min_gap
            and res_rev["pairs"]["method_a"]["min_gap"] == min_gap
        ),
        "all 3 symmetries preserve validity and exact min_gap",
    )

    # K7: Regularized view vs primary KKT certificate
    same_side = r_side == side
    moved_gt_1e15 = 0
    max_move_f = 0.0
    for s1, s2 in zip(p_squares, r_squares, strict=True):
        d = ((float(s1.cx - s2.cx)) ** 2 + (float(s1.cy - s2.cy)) ** 2) ** 0.5
        if d > 1e-15:
            moved_gt_1e15 += 1
        if d > max_move_f:
            max_move_f = d
    _rec(
        records,
        n,
        "K7_regularized_pair",
        "regularized_same_side_valid",
        bool(same_side and r_receipt["valid"]),
        f"same_side={same_side} moved_gt_1e-15={moved_gt_1e15} max_index_move={max_move_f:.6g}",
    )

    # K8: Exact 12-place ceiling and S' comparison
    c12 = ex.ceil_decimal(side, 12)
    d12 = Fraction(claim["ceil12"])
    d12_below = d12 - Fraction(1, 10**12)
    s_prime = Fraction(claim["s_prime_str"])
    ceil_ok = bool((c12 == claim["ceil12"]) and (d12_below < side <= d12))
    _rec(
        records,
        n,
        "K8_ceilings",
        "exact_12_place_ceiling_and_s_prime",
        ceil_ok,
        f"ceil12={c12} d12_minus_S={float(d12 - side):.6e} S_minus_Sprime={float(side - s_prime):.6e}",
    )

    # K9: Register delta on main
    reg_exact = read_frontier_verified_exact(frontier_dir / f"n-{n}.md")
    reg_c12 = ex.ceil_decimal(reg_exact, 12)
    delta = reg_exact - side
    imp_claimed = float(claim["improvement_str"])
    imp_3sf = float(f"{float(delta):.2e}")
    _rec(
        records,
        n,
        "K9_register_delta",
        "strict_improvement_over_main",
        bool((side < reg_exact) and (reg_c12 == claim["reg_ceil12"]) and (imp_3sf == imp_claimed)),
        f"reg_ceil12={reg_c12} delta={float(delta):.12e} delta_3sf={imp_3sf:.2e} claimed={imp_claimed:.2e}",
    )

    summary = {
        "n": n,
        "primary": p_receipt,
        "regularized": r_receipt,
        "register_exact": f"{reg_exact.numerator}/{reg_exact.denominator}",
        "register_ceil_12": reg_c12,
        "delta_exact_float": float(delta),
        "delta_exact_trunc_18": ex.trunc_decimal(delta, 18),
        "s_minus_s_prime_float": float(side - s_prime),
        "d12_minus_side_float": float(d12 - side),
        "primary_contraction": {
            "lambda_star_float": float(lam),
            "margin_float": float(ctr["margin"]),
            "margin_exact": f"{ctr['margin'].numerator}/{ctr['margin'].denominator}",
            "binding_pair": list(ctr["binding_pair"]),
            "contracted_side_trunc_30": ex.trunc_decimal(c_side, 30),
        },
        "regularized_diff_indexwise": {
            "same_side": same_side,
            "moved_gt_1e15": moved_gt_1e15,
            "max_move_float": max_move_f,
        },
    }
    return records, summary


def main() -> None:
    parser = argparse.ArgumentParser(description="Run K1-K9 subject controls (v2) across all 6 counts")
    parser.add_argument("--cert-dir", type=Path, required=True, help="Directory with extracted .cert files")
    parser.add_argument("--frontier-dir", type=Path, required=True, help="Path to packing/frontier")
    parser.add_argument("--out-controls", type=Path, required=True, help="Output JSON for controls")
    parser.add_argument("--out-decisions", type=Path, required=True, help="Output JSON for exact decisions")
    args = parser.parse_args()

    t0 = time.perf_counter()
    all_records: list[dict[str, Any]] = []
    summaries: dict[str, Any] = {}
    for n in [155, 206, 271, 292, 306, 308]:
        recs, summ = run_controls_for_count(n, args.cert_dir, args.frontier_dir)
        all_records.extend(recs)
        summaries[str(n)] = summ
        ok_n = sum(1 for r in recs if r["as_expected"])
        print(
            f"COUNT n={n} primary={summ['primary']['verdict']} reg={summ['regularized']['verdict']} "
            f"controls={ok_n}/{len(recs)} delta={summ['delta_exact_float']:.6e}"
        )

    dt = round(time.perf_counter() - t0, 3)
    as_expected = sum(1 for r in all_records if (not r["is_probe"]) and r["as_expected"])
    unexpected = sum(1 for r in all_records if (not r["is_probe"]) and (not r["as_expected"]))
    probes = sum(1 for r in all_records if r["is_probe"])

    ctrl_payload = {
        "lane": "r1243",
        "driver": "r1243_controls_v2.py",
        "total_records": len(all_records),
        "as_expected": as_expected,
        "unexpected": unexpected,
        "probes": probes,
        "elapsed_sec": dt,
        "records": all_records,
    }
    dec_payload = {
        "lane": "r1243",
        "driver": "r1243_controls_v2.py",
        "elapsed_sec": dt,
        "counts": summaries,
    }
    args.out_controls.parent.mkdir(parents=True, exist_ok=True)
    args.out_controls.write_text(json.dumps(ctrl_payload, indent=2) + "\n", encoding="utf-8")
    args.out_decisions.write_text(json.dumps(dec_payload, indent=2) + "\n", encoding="utf-8")
    print(f"CONTROLS total={len(all_records)} as_expected={as_expected} unexpected={unexpected} probes={probes} dt={dt}s")
    if unexpected > 0:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
