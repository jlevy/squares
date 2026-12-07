"""Stratified clean-room HiGHS MILP audit across all 4 leaf modes + 4 controls."""

from __future__ import annotations

import json
import sys
import time
from collections import Counter
from concurrent.futures import ProcessPoolExecutor, as_completed
from fractions import Fraction
from itertools import product
from typing import Any

from r1131_highs_milp import (
    GROUPS,
    OUT_DIR,
    REFINE_POSES,
    THIRD_EDGES,
    Cell,
    Pose,
    build_and_solve_leaf,
    make_bands,
    unpack_verified_leaves,
)
from r1131_highs_split import solve_fixed_poses

OUT_PATH = OUT_DIR / "highs-stratified-audit.json"


def run_controls() -> dict[str, Any]:
    g_pose: Pose = ((Fraction(".16"), Fraction(".24")), 1)
    s_pose: Pose = ((Fraction(".24"), Fraction(".32")), 1)
    controls: dict[str, Any] = {}

    st, dt = solve_fixed_poses(
        hole=(1, 1),
        cells=(((0, 2), (0, 3)), ((0, 2), (0, 3)), ((0, 2), (0, 3)), ((0, 2), (0, 3))),
        poses=(g_pose, g_pose, g_pose, g_pose),
        grid=128,
        side_l=Fraction("4.82288"),
        use_shared_lines=False,
        use_pair_support=True,
        use_core_between_tilted=True,
        time_limit=30.0,
        integer_coords=True,
        drop_holes={(1, 1), (1, 2)},
    )
    controls["N1_14flat_4tilted_at_4p82288"] = {"status": st, "seconds": round(dt, 4)}

    st, dt = solve_fixed_poses(
        hole=(1, 1),
        cells=(((0, 2), (0, 2)), ((0, 2), (0, 2)), ((0, 2), (2, 3))),
        poses=(s_pose, s_pose, s_pose),
        grid=128,
        side_l=Fraction(243853, 50000),
        use_shared_lines=True,
        use_pair_support=True,
        use_core_between_tilted=True,
        time_limit=30.0,
        integer_coords=True,
    )
    controls["N2_15flat_3tilted_at_4p87706_CXX"] = {"status": st, "seconds": round(dt, 4)}

    st, dt = solve_fixed_poses(
        hole=(1, 1),
        cells=(((0, 2), (0, 2)), ((0, 2), (0, 2)), ((0, 2), (0, 2))),
        poses=(g_pose, g_pose, g_pose),
        grid=128,
        side_l=Fraction("4.92"),
        use_shared_lines=True,
        use_pair_support=True,
        use_core_between_tilted=True,
        time_limit=30.0,
        integer_coords=True,
    )
    controls["N3_15flat_3tilted_at_4p92_XXX"] = {"status": st, "seconds": round(dt, 4)}

    st, dt = solve_fixed_poses(
        hole=(1, 1),
        cells=(((0, 2), (0, 2)), ((0, 2), (0, 2))),
        poses=(g_pose, g_pose),
        grid=128,
        side_l=Fraction("4.82288"),
        use_shared_lines=True,
        use_pair_support=True,
        use_core_between_tilted=True,
        time_limit=30.0,
        integer_coords=True,
    )
    controls["N4_15flat_2tilted_at_4p82288"] = {"status": st, "seconds": round(dt, 4)}
    return controls


def solve_one(
    item: tuple[int, tuple[int, int], tuple[Cell, ...], str, tuple[int, ...]],
) -> dict[str, Any]:
    idx, hole, cells, mode, key = item
    t0 = time.perf_counter()

    if mode == "pair":
        p0 = REFINE_POSES[key[0]]
        p1 = REFINE_POSES[key[1]]
        third_poses = list(product(make_bands(THIRD_EDGES), (-1, 1)))
        n_sub = 0
        for p2 in third_poses:
            n_sub += 1
            st, _ = solve_fixed_poses(
                hole,
                cells,
                (p0, p1, p2),
                grid=512,
                use_shared_lines=True,
                use_pair_support=True,
                use_core_between_tilted=True,
                time_limit=15.0,
                integer_coords=False,
            )
            if st == "FEASIBLE":
                st, _ = solve_fixed_poses(
                    hole,
                    cells,
                    (p0, p1, p2),
                    grid=512,
                    use_shared_lines=True,
                    use_pair_support=True,
                    use_core_between_tilted=True,
                    time_limit=15.0,
                    integer_coords=True,
                )
            if st != "INFEASIBLE":
                return {
                    "index": idx,
                    "mode": mode,
                    "hole": list(hole),
                    "key": list(key),
                    "status": st,
                    "seconds": round(time.perf_counter() - t0, 4),
                    "method": "pose_split_tile2",
                    "subproblems": n_sub,
                }
        return {
            "index": idx,
            "mode": mode,
            "hole": list(hole),
            "key": list(key),
            "status": "INFEASIBLE",
            "seconds": round(time.perf_counter() - t0, 4),
            "method": "pose_split_tile2",
            "subproblems": n_sub,
        }

    if mode == "group":
        st, _ = build_and_solve_leaf(
            hole, cells, mode, key, time_limit=15.0, integer_coords=False
        )
        if st == "INFEASIBLE":
            return {
                "index": idx,
                "mode": mode,
                "hole": list(hole),
                "key": list(key),
                "status": st,
                "seconds": round(time.perf_counter() - t0, 4),
                "method": "direct_milp",
                "subproblems": 1,
            }
        pairs_in_group = [
            (a, b) for a in GROUPS[key[0]] for b in GROUPS[key[1]] if a <= b
        ]
        third_poses = list(product(make_bands(THIRD_EDGES), (-1, 1)))
        n_sub = 0
        for a, b in pairs_in_group:
            for p2 in third_poses:
                n_sub += 1
                st2, _ = solve_fixed_poses(
                    hole,
                    cells,
                    (REFINE_POSES[a], REFINE_POSES[b], p2),
                    grid=512,
                    use_shared_lines=True,
                    use_pair_support=True,
                    use_core_between_tilted=True,
                    time_limit=10.0,
                    integer_coords=False,
                )
                if st2 != "INFEASIBLE":
                    return {
                        "index": idx,
                        "mode": mode,
                        "hole": list(hole),
                        "key": list(key),
                        "status": st2,
                        "seconds": round(time.perf_counter() - t0, 4),
                        "method": "pose_split_group",
                        "subproblems": n_sub,
                    }
        return {
            "index": idx,
            "mode": mode,
            "hole": list(hole),
            "key": list(key),
            "status": "INFEASIBLE",
            "seconds": round(time.perf_counter() - t0, 4),
            "method": "pose_split_group",
            "subproblems": n_sub,
        }

    tl = 8.0 if mode == "base" else 20.0
    st, _ = build_and_solve_leaf(hole, cells, mode, key, time_limit=tl, integer_coords=False)
    if st == "FEASIBLE":
        st, _ = build_and_solve_leaf(
            hole, cells, mode, key, time_limit=tl, integer_coords=True
        )
    return {
        "index": idx,
        "mode": mode,
        "hole": list(hole),
        "key": list(key),
        "status": st,
        "seconds": round(time.perf_counter() - t0, 4),
        "method": "direct_milp",
        "subproblems": 1,
    }


def main() -> None:
    controls = run_controls()
    sys.stdout.write("Controls: " + json.dumps(controls, indent=2) + "\n")

    all_leaves = unpack_verified_leaves()
    chosen_indices: list[int] = [
        i for i, (_, _, mode, _) in enumerate(all_leaves) if mode in ("base", "strong")
    ]

    group_by_job: dict[tuple[Any, Any], list[int]] = {}
    for i, (h, c, mode, _) in enumerate(all_leaves):
        if mode == "group":
            group_by_job.setdefault((h, c), []).append(i)
    for idxs in group_by_job.values():
        chosen_indices.extend(idxs[:3])

    pair_by_job: dict[tuple[Any, Any], list[int]] = {}
    for i, (h, c, mode, _) in enumerate(all_leaves):
        if mode == "pair":
            pair_by_job.setdefault((h, c), []).append(i)
    for idxs in pair_by_job.values():
        step = max(1, len(idxs) // 10)
        chosen_indices.extend(idxs[::step][:10])

    tasks = [(i, *all_leaves[i]) for i in chosen_indices]
    sys.stdout.write(
        f"Launching clean-room HiGHS audit on {len(tasks)} stratified leaves...\n"
    )
    sys.stdout.flush()

    t0 = time.perf_counter()
    results = []
    counts: Counter[str] = Counter()
    with ProcessPoolExecutor(max_workers=4) as pool:
        futs = [pool.submit(solve_one, t) for t in tasks]
        for fut in as_completed(futs):
            r = fut.result()
            results.append(r)
            counts[r["status"]] += 1
            if len(results) % 25 == 0 or len(results) == len(tasks):
                sys.stdout.write(
                    f"Progress: {len(results)}/{len(tasks)} {dict(counts)} "
                    f"wall={time.perf_counter() - t0:.1f}s\n"
                )
                sys.stdout.flush()

    results.sort(key=lambda r: r["index"])
    by_mode: dict[str, dict[str, Any]] = {}
    for mode in ("base", "strong", "group", "pair"):
        sub = [r for r in results if r["mode"] == mode]
        if sub:
            secs = sorted(r["seconds"] for r in sub)
            by_mode[mode] = {
                "tested": len(sub),
                "total_in_proof": sum(1 for _, _, m, _ in all_leaves if m == mode),
                "statuses": dict(Counter(r["status"] for r in sub)),
                "sum_seconds": round(sum(secs), 3),
                "median_seconds": round(secs[len(secs) // 2], 3),
                "max_seconds": round(secs[-1], 3),
            }

    summary = {
        "total_in_proof": len(all_leaves),
        "total_tested": len(results),
        "status_counts": dict(counts),
        "any_feasible": counts.get("FEASIBLE", 0) > 0,
        "wall_seconds": round(time.perf_counter() - t0, 3),
        "sum_leaf_seconds": round(sum(r["seconds"] for r in results), 3),
        "by_mode": by_mode,
        "controls": controls,
        "leaves": results,
    }
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    sys.stdout.write(
        "SUMMARY: "
        + json.dumps({k: v for k, v in summary.items() if k != "leaves"}, indent=2)
        + "\n"
    )


if __name__ == "__main__":
    main()
