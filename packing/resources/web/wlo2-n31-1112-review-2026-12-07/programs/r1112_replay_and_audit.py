"""Post-audit comparison, sqverify-fast pricing, controls, and wall audit for #1112.

Written after auditing wlo2/s31-lower-bound-5978/tools/ and wallscan/.
Compares our local pinned-rustc-1.98.0 sqverify-fast 30-direction replay and negative
controls against wlo2's archived verify/directions.jsonl.gz and controls/, prices full
5,925-direction C3 confirmation in CPU-hours from measured single-thread user+sys CPU
time per node, audits verify/receipts.tar.gz, and separates the net-refinement vs
core-enlargement contributions at the wall (y = 3.48313).
Uses only the Python 3.14 standard library.
"""

from __future__ import annotations

import argparse
import gzip
import hashlib
import json
import subprocess
import sys
import tarfile
import time
from fractions import Fraction
from pathlib import Path
from typing import Any


def _parse_q(val: Any) -> Fraction:
    if isinstance(val, bool):
        raise TypeError(f"boolean is not a rational: {val!r}")
    if isinstance(val, int):
        return Fraction(val)
    if isinstance(val, str):
        return Fraction(val.strip())
    raise TypeError(f"unsupported rational token: {val!r}")


def _load_expanded(
    cand_path: Path,
) -> tuple[
    Fraction,
    Fraction,
    list[tuple[Fraction, Fraction, Fraction, Fraction, Fraction]],
]:
    data = json.loads(gzip.decompress(cand_path.read_bytes()).decode("utf-8"))
    side = _parse_q(data["L"])
    core_b = _parse_q(data["B"])
    merged: dict[tuple[Fraction, Fraction, Fraction, Fraction], Fraction] = {}
    for row in data["rectangles"]:
        x1, y1, x2, y2 = (_parse_q(c) for c in row["rectangle"])
        mass = _parse_q(row["mass"])
        dens = mass / (8 * (x2 - x1) * (y2 - y1))
        for img in (
            (x1, x2, y1, y2),
            (side - y2, side - y1, x1, x2),
            (side - x2, side - x1, side - y2, side - y1),
            (y1, y2, side - x2, side - x1),
            (side - x2, side - x1, y1, y2),
            (x1, x2, side - y2, side - y1),
            (y1, y2, x1, x2),
            (side - y2, side - y1, side - x2, side - x1),
        ):
            merged[img] = merged.get(img, Fraction(0)) + dens
    return side, core_b, [(r[0], r[1], r[2], r[3], d) for r, d in merged.items()]


def _domain_upper(side: Fraction, step_d: Fraction, r: int) -> Fraction:
    a = max(Fraction(0), r * step_d - step_d / 2)
    return side - (1 + 2 * a - a * a) / (2 * (1 + a * a))


def _clip_hp(
    poly: list[tuple[Fraction, Fraction]],
    a: Fraction,
    b: Fraction,
    rhs: Fraction,
) -> list[tuple[Fraction, Fraction]]:
    if not poly:
        return []
    out: list[tuple[Fraction, Fraction]] = []
    prev = poly[-1]
    prev_val = a * prev[0] + b * prev[1] - rhs
    prev_in = prev_val <= 0
    for curr in poly:
        curr_val = a * curr[0] + b * curr[1] - rhs
        curr_in = curr_val <= 0
        if curr_in:
            if not prev_in:
                t = prev_val / (prev_val - curr_val)
                out.append(
                    (
                        prev[0] + t * (curr[0] - prev[0]),
                        prev[1] + t * (curr[1] - prev[1]),
                    )
                )
            out.append(curr)
        elif prev_in:
            t = prev_val / (prev_val - curr_val)
            out.append(
                (
                    prev[0] + t * (curr[0] - prev[0]),
                    prev[1] + t * (curr[1] - prev[1]),
                )
            )
        prev, prev_val, prev_in = curr, curr_val, curr_in
    return out


def _exact_capture(
    rects: list[tuple[Fraction, Fraction, Fraction, Fraction, Fraction]],
    core_b: Fraction,
    cx: Fraction,
    cy: Fraction,
    t: Fraction,
) -> Fraction:
    h = core_b / 2
    denom = 1 + t * t
    c = (1 - t * t) / denom
    s = (2 * t) / denom
    r_bb = h * (c + s)
    qx1, qx2 = cx - r_bb, cx + r_bb
    qy1, qy2 = cy - r_bb, cy + r_bb
    u0 = c * cx + s * cy
    v0 = -s * cx + c * cy
    total = Fraction(0)
    for x1, x2, y1, y2, dens in rects:
        if x2 <= qx1 or x1 >= qx2 or y2 <= qy1 or y1 >= qy2:
            continue
        poly = _clip_hp([(x1, y1), (x2, y1), (x2, y2), (x1, y2)], c, s, u0 + h)
        poly = _clip_hp(poly, -c, -s, h - u0)
        poly = _clip_hp(poly, -s, c, v0 + h)
        poly = _clip_hp(poly, s, -c, h - v0)
        if len(poly) >= 3:
            acc = Fraction(0)
            px0, py0 = poly[-1]
            for px1, py1 in poly:
                acc += px0 * py1 - px1 * py0
                px0, py0 = px1, py1
            total += dens * abs(acc) / 2
    return total


def load_jsonl_by_r(path: Path) -> tuple[dict[int, dict[str, Any]], dict[str, Any]]:
    raw = (
        gzip.decompress(path.read_bytes()).decode("utf-8")
        if path.suffix == ".gz"
        else path.read_text(encoding="utf-8")
    )
    by_r: dict[int, dict[str, Any]] = {}
    summary: dict[str, Any] = {}
    for line in raw.splitlines():
        if not line.strip():
            continue
        rec = json.loads(line)
        if rec.get("kind") == "sqverify-fast-summary/v1":
            summary = rec
        elif "r" in rec:
            by_r[int(rec["r"])] = rec
    return by_r, summary


def parse_posix_time(path: Path) -> dict[str, float]:
    out: dict[str, float] = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        parts = line.strip().split()
        if len(parts) == 2 and parts[0] in ("real", "user", "sys"):
            out[parts[0]] = float(parts[1])
    return out


def run_audit(src_dir: Path, sqverify_out_dir: Path) -> dict[str, Any]:
    t0 = time.monotonic()

    src_dirs, src_summary = load_jsonl_by_r(src_dir / "verify/directions.jsonl.gz")
    our_dirs, our_summary = load_jsonl_by_r(sqverify_out_dir / "sample30.jsonl")

    compare_fields = (
        "verdict",
        "nodes",
        "leaves",
        "max_depth",
        "min_certified_lower_bound",
        "least_bound_box",
        "argmin",
        "x_events",
        "y_events",
    )
    mismatches: list[dict[str, Any]] = [
        {"r": r, "field": k, "ours": orec.get(k), "source": src_dirs[r].get(k)}
        for r, orec in sorted(our_dirs.items())
        for k in compare_fields
        if orec.get(k) != src_dirs[r].get(k)
    ]

    src_mut_dirs, _ = load_jsonl_by_r(src_dir / "controls/mutant_99_100.jsonl.gz")
    c1_dirs, c1_summary = load_jsonl_by_r(sqverify_out_dir / "ctrl_99_100.jsonl")
    c2_dirs, c2_summary = load_jsonl_by_r(sqverify_out_dir / "ctrl_9986.jsonl")
    c3_dirs, c3_summary = load_jsonl_by_r(sqverify_out_dir / "ctrl_unenlarged.jsonl")

    c1_shared_diffs = sum(
        1
        for r in (0, 895, 2962, 5924)
        if c1_dirs[r].get("verdict") != src_mut_dirs[r].get("verdict")
        or c1_dirs[r].get("nodes") != src_mut_dirs[r].get("nodes")
    )

    cal_dirs, cal_summary = load_jsonl_by_r(sqverify_out_dir / "cpu_cal_2dirs.jsonl")
    cal_time = parse_posix_time(sqverify_out_dir / "cpu_cal_2dirs.time")
    cal_cpu_s = cal_time["user"] + cal_time["sys"]
    cal_nodes = int(cal_summary["nodes"])
    cpu_s_per_node = cal_cpu_s / cal_nodes
    total_net_nodes = int(src_summary["nodes"])
    est_replay_cpu_h = (total_net_nodes * cpu_s_per_node) / 3600.0
    src_m4_cpu_h = (33584.55 + 128.52) / 3600.0

    c1_rot_nodes = [int(c1_dirs[r]["nodes"]) for r in (895, 1674, 2962, 5924)]
    mean_mut_nodes = sum(c1_rot_nodes) / len(c1_rot_nodes)
    est_control_cpu_h = ((mean_mut_nodes * 5924) * cpu_s_per_node) / 3600.0

    with tarfile.open(src_dir / "verify/receipts.tar.gz", "r:gz") as tf:
        all_files = [m.name for m in tf.getmembers() if m.isfile()]
    apple_double = [n for n in all_files if "/._" in n or n.startswith("._")]
    clean_json = [
        n
        for n in all_files
        if n.endswith(".json") and "/._" not in n and not n.startswith("._")
    ]
    clean_basenames = {Path(n).name for n in clean_json}
    expected_dir_names = {f"r{r:03d}.json" for r in range(5925)}
    missing_receipts = sorted(expected_dir_names - clean_basenames)

    side, core_b, rects = _load_expanded(src_dir / "candidate.json.gz")
    b_dil = Fraction(4999, 5000) * Fraction(11956, 11955)
    y_wall = Fraction("3.48313")
    wall_specs = (
        ("B_dil, step=1/8600, j=538 (wallscan failure point)", Fraction(1, 8600), 538, b_dil),
        ("B_dil, step=1/14300, r=894 (finer net only)", Fraction(1, 14300), 894, b_dil),
        ("B_dil, step=1/14300, r=895 (finer net only)", Fraction(1, 14300), 895, b_dil),
        (
            "B=99993/100000, step=1/14300, r=894 (finer net + larger core)",
            Fraction(1, 14300),
            894,
            core_b,
        ),
        (
            "B=99993/100000, step=1/14300, r=895 (finer net + larger core)",
            Fraction(1, 14300),
            895,
            core_b,
        ),
    )
    wall_cases: list[dict[str, Any]] = []
    for label, step, r, core in wall_specs:
        u_r = _domain_upper(side, step, r)
        val = _exact_capture(rects, core, u_r, y_wall, r * step)
        wall_cases.append(
            {
                "case": label,
                "step": f"{step.numerator}/{step.denominator}",
                "r": r,
                "t_float": float(r * step),
                "B": f"{core.numerator}/{core.denominator}",
                "U_r_float": float(u_r),
                "y": "348313/100000",
                "exact_capture_float": float(val),
                "below_1": val < 1,
            }
        )

    regen_path = sqverify_out_dir / "regen_check.json.gz"
    subprocess.run(
        [
            sys.executable,
            "-I",
            str(src_dir / "tools/dilate2.py"),
            str(src_dir / "source/mixed_n31_L59775_candidate.json.gz"),
            "2989/500",
            "1/14300",
            str(regen_path),
            "99993/100000",
        ],
        capture_output=True,
        text=True,
        check=True,
    )
    regen_sha = hashlib.sha256(gzip.decompress(regen_path.read_bytes())).hexdigest()
    cand_sha = hashlib.sha256(
        gzip.decompress((src_dir / "candidate.json.gz").read_bytes())
    ).hexdigest()

    return {
        "schema": "r1112-replay-and-audit/v1",
        "elapsed_seconds": round(time.monotonic() - t0, 3),
        "sqverify_sample30": {
            "build": our_summary["build"],
            "directions_run": sorted(our_dirs.keys()),
            "all_verified": our_summary["status"] == "PARTIAL"
            and our_summary["refused_directions"] == [],
            "total_nodes_sample": int(our_summary["nodes"]),
            "wall_seconds_6threads_loaded": round(float(our_summary["wall_seconds"]), 3),
            "bit_for_bit_mismatches_vs_source": len(mismatches),
            "mismatches": mismatches,
        },
        "sqverify_controls": {
            "C1_source_mutant_99_100": {
                "directions": [0, 895, 1674, 2962, 5924],
                "status": c1_summary["status"],
                "refused_directions": c1_summary["refused_directions"],
                "nodes": int(c1_summary["nodes"]),
                "shared_4dir_diffs_vs_source": c1_shared_diffs,
            },
            "C2_fresh_near_threshold_9986_10000": {
                "directions": [0, 1674],
                "status": c2_summary["status"],
                "refused_directions": c2_summary["refused_directions"],
                "nodes": int(c2_summary["nodes"]),
                "r0_min_bound": c2_dirs[0].get("min_certified_lower_bound"),
                "r1674_verdict": c2_dirs[1674].get("verdict"),
                "r1674_exact_below_threshold": (c2_dirs[1674].get("witness") or {}).get(
                    "exact_below_threshold"
                ),
            },
            "C3_unenlarged_core_on_finer_net_r895": {
                "direction": 895,
                "B": "14942011/14943750",
                "step": "1/14300",
                "status": c3_summary["status"],
                "verdict": c3_dirs[895].get("verdict"),
                "nodes": int(c3_summary["nodes"]),
            },
        },
        "c3_pricing": {
            "calibration_directions": sorted(cal_dirs.keys()),
            "calibration_nodes": cal_nodes,
            "calibration_user_s": cal_time["user"],
            "calibration_sys_s": cal_time["sys"],
            "calibration_cpu_s": round(cal_cpu_s, 3),
            "calibration_wall_s": cal_time["real"],
            "cpu_seconds_per_node": cpu_s_per_node,
            "nodes_per_cpu_second": round(cal_nodes / cal_cpu_s, 1),
            "full_net_nodes": total_net_nodes,
            "full_replay_est_cpu_hours_this_host": round(est_replay_cpu_h, 2),
            "source_m4_measured_cpu_hours": round(src_m4_cpu_h, 2),
            "source_m4_direction_seconds_hours": round(
                float(src_summary["direction_seconds"]) / 3600.0, 2
            ),
            "whole_net_control_est_cpu_hours": round(est_control_cpu_h, 2),
            "recommended_budget_central_cpu_hours": round(
                est_replay_cpu_h + est_control_cpu_h, 2
            ),
            "recommended_budget_high_cpu_hours": 12.0,
        },
        "receipts_tar_audit": {
            "total_file_entries": len(all_files),
            "clean_json_entries": len(clean_json),
            "apple_double_entries": len(apple_double),
            "has_summary_json": "summary.json" in clean_basenames,
            "missing_direction_receipts": len(missing_receipts),
        },
        "wall_decomposition": wall_cases,
        "dilate2_reproducibility": {
            "uncompressed_sha256_matches": regen_sha == cand_sha,
            "uncompressed_sha256": regen_sha,
        },
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("src_dir", type=Path)
    parser.add_argument("sqverify_out_dir", type=Path)
    parser.add_argument("out_json", type=Path)
    args = parser.parse_args()
    res = run_audit(args.src_dir, args.sqverify_out_dir)
    args.out_json.parent.mkdir(parents=True, exist_ok=True)
    args.out_json.write_text(json.dumps(res, indent=2) + "\n", encoding="utf-8")
    p = res["c3_pricing"]
    s = res["sqverify_sample30"]
    ra = res["receipts_tar_audit"]
    central = p["recommended_budget_central_cpu_hours"]
    high = p["recommended_budget_high_cpu_hours"]
    sys.stdout.write(
        f"REPLAY_AUDIT sample30_ok={s['all_verified']} "
        f"diffs={s['bit_for_bit_mismatches_vs_source']} "
        f"pricing={central} CPU-h (high {high}) "
        f"receipts_missing={ra['missing_direction_receipts']} "
        f"apple_double={ra['apple_double_entries']} "
        f"regen={res['dilate2_reproducibility']['uncompressed_sha256_matches']}\n"
    )


if __name__ == "__main__":
    main()
