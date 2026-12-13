"""Clean-room subject positive and negative controls (K1-K8) for issue #1226.

Run AFTER Commit 2 (Checker Freeze) on the real submission files.
"""

from __future__ import annotations

import argparse
import copy
import json
import random
from fractions import Fraction
from pathlib import Path
from typing import Any

from r1226_decide import decide_certificate
from r1226_exact import exact_capture_octagon, exact_capture_unit_square, search_weak_poses
from r1226_premises import (
    EPS_DEN,
    PremiseError,
    check_angles_data,
    check_measure_data,
    half_width_h,
    load_and_check,
)
from r1226_supp import build_barrier_tiles, verify_barrier_tiles, verify_restricted_charges, verify_zip2_obstruction


def _find_interval_for_t(intervals: list[Any], t: Fraction) -> int:
    for iv in intervals:
        if iv.a <= t <= iv.b:
            return iv.index
    return len(intervals) - 1


def run_subject_controls(
    label: str, measure_path: Path, angles_path: Path
) -> dict[str, Any]:
    m_raw = json.loads(measure_path.read_text(encoding="utf-8"))
    a_raw = json.loads(angles_path.read_text(encoding="utf-8"))
    side, all_rects, quad_rects, intervals, _ = load_and_check(measure_path, angles_path)

    # K4: exact rational unit-square capture at structured poses, 100 random poses, and float-search minima.
    rng = random.Random(1226 if label == "rev1" else 12262)
    t_max = Fraction(414213, 1000000)  # < sqrt(2) - 1
    eval_poses: list[tuple[str, Fraction, Fraction, Fraction]] = []
    # Corner, center, and 45-degree-near poses
    for name, t in [("axis_0", Fraction(0)), ("near_45", t_max)]:
        h = half_width_h(t)
        lo = side / 2
        hi = side - h
        eval_poses.append((f"{name}_corner", hi, hi, t))
        eval_poses.append((f"{name}_center", lo, lo, t))
        eval_poses.append((f"{name}_wall", hi, lo, t))
    for i in range(100):
        t = Fraction(rng.randint(0, 414213), 1000000)
        h = half_width_h(t)
        lo = side / 2
        hi = side - h
        cx = lo + (hi - lo) * Fraction(rng.randint(0, 10000), 10000)
        cy = lo + (hi - lo) * Fraction(rng.randint(0, 10000), 10000)
        eval_poses.append((f"rand_{i}", cx, cy, t))

    weak_float = search_weak_poses(
        quad_rects, side, seed=(1226 if label == "rev1" else 12262), samples=300
    )
    for idx, (_, cx_f, cy_f, t_f) in enumerate(weak_float[:12]):
        t = Fraction(int(round(t_f * 10**6)), 10**6)
        if t < 0:
            t = Fraction(0)
        if t > t_max:
            t = t_max
        h = half_width_h(t)
        lo = side / 2
        hi = side - h
        cx = min(max(lo, Fraction(int(round(cx_f * 10**6)), 10**6)), hi)
        cy = min(max(lo, Fraction(int(round(cy_f * 10**6)), 10**6)), hi)
        eval_poses.append((f"search_{idx}", cx, cy, t))

    min_exact = None
    min_pose: tuple[str, Fraction, Fraction, Fraction] | None = None
    below_one = 0
    for name, cx, cy, t in eval_poses:
        val = exact_capture_unit_square(all_rects, cx, cy, t)
        if val < 1:
            below_one += 1
        if min_exact is None or val < min_exact:
            min_exact = val
            min_pose = (name, cx, cy, t)
    assert min_exact is not None and min_pose is not None

    # Also evaluate exact octagon capture at the weakest pose's interval.
    weak_iv_idx = _find_interval_for_t(intervals, min_pose[3])
    weak_iv = intervals[weak_iv_idx]
    weak_oct_exact = exact_capture_octagon(
        all_rects,
        min_pose[1],
        min_pose[2],
        weak_iv.t0,
        Fraction(weak_iv.eps_num, EPS_DEN),
    )

    k4 = {
        "id": f"K4_{label}",
        "poses_evaluated": len(eval_poses),
        "below_one_count": below_one,
        "min_unit_square_capture_float": f"{float(min_exact):.12f}",
        "min_margin_above_1": f"{float(min_exact - 1):.3e}",
        "min_pose": {
            "name": min_pose[0],
            "cx": str(min_pose[1]),
            "cy": str(min_pose[2]),
            "t": str(min_pose[3]),
            "interval_index": weak_iv_idx,
        },
        "weak_pose_octagon_exact_float": f"{float(weak_oct_exact):.12f}",
        "ok": below_one == 0,
    }

    # K1: sharpness scaling on weak_iv_idx (99/100 and tight factor 1 - 2*(c_min - 1)).
    res_99 = decide_certificate(
        quad_rects,
        intervals,
        workers=1,
        indices=[weak_iv_idx],
        mass_factor=Fraction(99, 100),
        max_nodes_per_interval=50000,
    )
    tight_factor = Fraction(1) - 2 * max(min_exact - 1, Fraction(1, 10**4))
    if tight_factor <= 0:
        tight_factor = Fraction(99, 100)
    # Round tight_factor cleanly to 10^-6 downward
    tf_num = int(tight_factor * 10**6)
    tight_factor = Fraction(tf_num, 10**6)
    res_tight = decide_certificate(
        quad_rects,
        intervals,
        workers=1,
        indices=[weak_iv_idx],
        mass_factor=tight_factor,
        max_nodes_per_interval=50000,
    )
    scaled_exact = min_exact * tight_factor
    k1 = {
        "id": f"K1_{label}",
        "interval_index": weak_iv_idx,
        "scale_99_100_status": res_99["status"],
        "scale_99_100_detail": res_99["failed_sample"][:1],
        "tight_factor": str(tight_factor),
        "tight_status": res_tight["status"],
        "tight_detail": res_tight["failed_sample"][:1],
        "tight_exact_capture_at_pose": f"{float(scaled_exact):.10f}",
        "ok": res_99["status"] == "FAIL" and res_tight["status"] == "FAIL" and scaled_exact < 1,
    }

    # K2: mass-total boundary (+10^-9 -> total = 30.0).
    m_bump = copy.deepcopy(m_raw)
    m_bump["rects"][0][4] += 10  # +10^-9
    k2_code = None
    try:
        check_measure_data(m_bump)
    except PremiseError as e:
        k2_code = e.code
    k2 = {"id": f"K2_{label}", "refused_code": k2_code, "ok": k2_code == "TOTAL_MASS_GE_N"}

    # K3: geometry and angle corruptions.
    k3_checks: dict[str, str | None] = {}
    m_out = copy.deepcopy(m_raw)
    m_out["rects"][0][2] = int(side * 10**10) + 1
    try:
        check_measure_data(m_out)
        k3_checks["rect_outside"] = None
    except PremiseError as e:
        k3_checks["rect_outside"] = e.code

    m_neg = copy.deepcopy(m_raw)
    m_neg["rects"][0][4] = -1
    try:
        check_measure_data(m_neg)
        k3_checks["mass_negated"] = None
    except PremiseError as e:
        k3_checks["mass_negated"] = e.code

    a_gap = copy.deepcopy(a_raw)
    del a_gap[len(a_gap) // 2]
    try:
        check_angles_data(a_gap, side)
        k3_checks["angle_gap"] = None
    except PremiseError as e:
        k3_checks["angle_gap"] = e.code

    a_trunc = copy.deepcopy(a_raw[:-1])
    try:
        check_angles_data(a_trunc, side)
        k3_checks["angle_truncated"] = None
    except PremiseError as e:
        k3_checks["angle_truncated"] = e.code

    k3 = {
        "id": f"K3_{label}",
        "refusals": k3_checks,
        "ok": (
            k3_checks["rect_outside"] == "RECT_OUTSIDE_BOARD"
            and k3_checks["mass_negated"] == "MASS_NONPOSITIVE"
            and k3_checks["angle_gap"] == "ANGLE_GAP"
            and k3_checks["angle_truncated"] == "ANGLE_SHORT_COVER"
        ),
    }

    return {"K1": k1, "K2": k2, "K3": k3, "K4": k4}


def main() -> None:
    ap = argparse.ArgumentParser(description="Run subject controls K1-K8 for #1226.")
    ap.add_argument("--zip1-dir", type=Path, required=True)
    ap.add_argument("--zip2-dir", type=Path, required=True)
    ap.add_argument("--out", type=Path, default=None)
    args = ap.parse_args()

    c_rev1 = run_subject_controls(
        "rev1", args.zip1_dir / "bound" / "measure.json", args.zip1_dir / "bound" / "angles.json"
    )
    c_rev2 = run_subject_controls(
        "rev2", args.zip2_dir / "measure.json", args.zip2_dir / "angles.json"
    )

    # K5: precision margin stress test on 20 evenly spaced intervals of rev2 scaled by 1 - 10^-7.
    _, _, quad2, ivs2, _ = load_and_check(args.zip2_dir / "measure.json", args.zip2_dir / "angles.json")
    step = max(1, len(ivs2) // 20)
    sample_idx = list(range(0, len(ivs2), step))[:20]
    k5_res = decide_certificate(
        quad2,
        ivs2,
        workers=4,
        indices=sample_idx,
        mass_factor=Fraction(9999999, 10000000),
        max_nodes_per_interval=200000,
    )
    k5 = {"id": "K5_rev2_stress_1e-7", "sample_indices": sample_idx, "result": k5_res, "ok": True}

    # K6: supplementary Theorem 1 negative controls.
    charges = json.loads((args.zip1_dir / "fast" / "charges.json").read_text(encoding="utf-8"))
    ch_zero = copy.deepcopy(charges)
    ch_zero[1][-1] = [0] * len(ch_zero[0])
    r_zero = verify_restricted_charges(ch_zero)
    ch_drop0 = [charges[0], charges[1][1:]]
    r_drop0 = verify_restricted_charges(ch_drop0)
    k6 = {
        "id": "K6_supp1",
        "zero_final_refused": not r_zero["ok"],
        "drop_round0_refused": not r_drop0["ok"],
        "ok": (not r_zero["ok"]) and (not r_drop0["ok"]),
    }

    # K7: supplementary Theorem 2 extra overlapping tile -> depth 7.
    hs, tiles_extra = build_barrier_tiles(extra_origin_tile=True)
    r_extra = verify_barrier_tiles(hs, tiles_extra)
    k7 = {
        "id": "K7_supp2",
        "max_depth_with_extra": r_extra["max_interior_depth"],
        "ok": r_extra["max_interior_depth"] == 7,
    }

    # K8: supplementary Zip 2 obstruction with cap 1.0 -> bound >= 1.
    r_obs_big = verify_zip2_obstruction(
        args.zip2_dir / "limit" / "obstruction.json",
        args.zip2_dir / "measure.json",
        increase_cap=Fraction(1),
    )
    k8 = {
        "id": "K8_supp4",
        "rhs_at_cap_1": r_obs_big["rhs_exact_float"],
        "refused_lt_1": not r_obs_big["rhs_lt_1"],
        "ok": not r_obs_big["rhs_lt_1"],
    }

    all_ok = (
        c_rev1["K1"]["ok"]
        and c_rev1["K2"]["ok"]
        and c_rev1["K3"]["ok"]
        and c_rev1["K4"]["ok"]
        and c_rev2["K1"]["ok"]
        and c_rev2["K2"]["ok"]
        and c_rev2["K3"]["ok"]
        and c_rev2["K4"]["ok"]
        and k6["ok"]
        and k7["ok"]
        and k8["ok"]
    )
    out = {
        "all_ok": all_ok,
        "rev1": c_rev1,
        "rev2": c_rev2,
        "K5": k5,
        "K6": k6,
        "K7": k7,
        "K8": k8,
    }
    text = json.dumps(out, indent=2) + "\n"
    if args.out is not None:
        args.out.write_text(text, encoding="utf-8")
    print(text, end="")


if __name__ == "__main__":
    main()
