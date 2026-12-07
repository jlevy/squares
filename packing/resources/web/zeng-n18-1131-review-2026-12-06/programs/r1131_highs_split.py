"""Fast pose-split clean-room HiGHS MILP verifier and negative controls for issue #1131."""

from __future__ import annotations

import argparse
import json
import math
import sys
import time
from collections import Counter
from concurrent.futures import ProcessPoolExecutor, as_completed
from fractions import Fraction
from itertools import combinations, product
from math import ceil, floor
from pathlib import Path
from typing import Any

import numpy as np
from r1131_highs_milp import (
    DISK_AXES,
    EDGE,
    GROUPS,
    HALF,
    OUT_DIR,
    REFINE_POSES,
    ROOT_UP,
    STRAIGHT,
    THIRD_EDGES,
    Cell,
    MilpBuilder,
    Pose,
    arc_vertices,
    build_and_solve_leaf,
    core_axes,
    dir_sum,
    direction,
    make_bands,
    pose_shapes,
    signed_interval,
    support_level,
    unpack_verified_leaves,
)

WIDE_EXACT_PATH = Path(
    "/Volumes/spud-ext3/squares-intake-2026-12-06/sources/zeng-1131/n18-14flat-wide-exact.json"
)


def solve_fixed_poses(
    hole: tuple[int, int],
    cells: tuple[Cell, ...],
    poses: tuple[Pose, ...],
    grid: int,
    *,
    side_l: Fraction = Fraction("4.82288"),
    use_shared_lines: bool = True,
    use_pair_support: bool = False,
    use_core_between_tilted: bool = True,
    time_limit: float = 15.0,
    integer_coords: bool = False,
    drop_holes: set[tuple[int, int]] | None = None,
) -> tuple[str, float]:
    """Solve clean-room HiGHS MILP when every variable tile has a fixed pose band."""
    free = side_l - 4
    lines = tuple(EDGE + i * (side_l - 2 * EDGE) / 3 for i in range(4))

    def rho(w: Fraction) -> Fraction:
        return (w - free * (w * w - 1)) / 2

    def lane_limits(
        lane: tuple[int, int], radius: Fraction, clearance: Fraction
    ) -> tuple[Fraction, Fraction]:
        a, b = lane
        low = radius if a == -1 else lines[a] + clearance
        high = side_l - radius if b == 4 else lines[b] - clearance
        return max(radius, low), min(side_l - radius, high)

    mb = MilpBuilder(grid=grid, integer_coords=integer_coords)
    holes_set = drop_holes if drop_holes is not None else {hole}

    flats: dict[tuple[int, int], int] = {}
    for i, j in product(range(4), repeat=2):
        if (i, j) in holes_set:
            continue
        box: list[tuple[Fraction, Fraction]] = []
        for idx, axis_holes in (
            (i, [h[0] for h in holes_set if h[1] == j]),
            (j, [h[1] for h in holes_set if h[0] == i]),
        ):
            n_missing = len(axis_holes)
            rank = idx - sum(1 for m in axis_holes if m < idx)
            box.append(
                (
                    max(rank + HALF, lines[idx] - HALF),
                    min(rank + HALF + free + n_missing, lines[idx] + HALF, side_l - HALF),
                )
            )
        flats[(i, j)] = mb.add_center(box)

    for a, b in combinations(flats, 2):
        ti, tj = flats[a], flats[b]
        if a[0] == b[0]:
            mb.add_row(
                [(mb.coord_vars[tj][1], 1.0), (mb.coord_vars[ti][1], -1.0)],
                float(grid),
                np.inf,
            )
        elif a[1] == b[1]:
            mb.add_row(
                [(mb.coord_vars[tj][0], 1.0), (mb.coord_vars[ti][0], -1.0)],
                float(grid),
                np.inf,
            )
        else:
            mb.separate(ti, tj, STRAIGHT)

    tile_ids: list[int] = []
    tile_cores: list[tuple[Fraction, Fraction, Fraction]] = []
    tile_rads: list[Fraction] = []
    for cell, pose in zip(cells, poses, strict=True):
        band, sign = pose
        lo, hi = band
        rad = dir_sum(lo) / 2
        width = ROOT_UP if hi == THIRD_EDGES[-1] else dir_sum(hi)
        clr = rho(width)
        box = [lane_limits(lane, rad, clr) for lane in cell]
        if any(lo_v > hi_v for lo_v, hi_v in box):
            return "INFEASIBLE", 0.0
        tid = mb.add_center(box)
        core, outer, inner = pose_shapes(band, sign)
        for fid in flats.values():
            mb.separate(tid, fid, outer)
            mb.separate(tid, fid, inner)
        tile_ids.append(tid)
        tile_cores.append(core)
        tile_rads.append(rad)

    n_var = len(cells)
    for i, j in combinations(range(n_var), 2):
        ti, tj = tile_ids[i], tile_ids[j]
        mb.separate(ti, tj, DISK_AXES)
        if use_core_between_tilted:
            mb.separate(ti, tj, core_axes(tile_cores[i], tile_cores[j]))
        if use_pair_support:
            lvl = support_level(poses[i], poses[j])
            normals_sup: list[tuple[Fraction, Fraction, Fraction]] = []
            for p_owner in (poses[i], poses[j]):
                for vx, vy in arc_vertices(*signed_interval(p_owner)):
                    for u, v in ((vx, vy), (-vy, vx), (-vx, -vy), (vy, -vx)):
                        normals_sup.append((u, v, Fraction(lvl, 1000)))
            mb.separate(ti, tj, normals_sup)

    if use_shared_lines and drop_holes is None:
        for ax, idx in product(range(2), range(4)):
            short = idx == hole[ax]
            cap = side_l - 4 + int(short)
            max_len = floor(grid * cap)
            len_vars: list[int] = []
            line_int = round(1000 * grid * lines[idx])
            for cell, tid, pose, rad in zip(cells, tile_ids, poses, tile_rads, strict=True):
                a_lane, b_lane = cell[ax]
                if idx not in (a_lane, b_lane) and not (short and a_lane < idx < b_lane):
                    continue
                lv = mb.add_var(0.0, float(max_len), is_int=False)
                len_vars.append(lv)
                c_var = mb.coord_vars[tid][ax]
                c_lo, c_hi = mb.coord_bounds[tid][ax]
                if a_lane < idx < b_lane:
                    max_d = float(
                        max(abs(1000 * c_lo - line_int), abs(1000 * c_hi - line_int))
                    )
                    d_var = mb.add_var(0.0, max_d, is_int=False)
                    s_pos = mb.add_bool()
                    m1 = max_d - (1000 * c_lo - line_int)
                    mb.add_row(
                        [(d_var, 1.0), (c_var, -1000.0), (s_pos, m1)],
                        -np.inf,
                        float(-line_int) + m1,
                    )
                    m2 = max_d - (line_int - 1000 * c_hi)
                    mb.add_row(
                        [(d_var, 1.0), (c_var, 1000.0), (s_pos, -m2)],
                        -np.inf,
                        float(line_int),
                    )
                    dist_terms = [(d_var, 1.0)]
                    dist_const = 0.0
                    min_dist = 0.0
                else:
                    sgn = 1.0 if idx == a_lane else -1.0
                    dist_terms = [(c_var, 1000.0 * sgn)]
                    dist_const = -sgn * float(line_int)
                    min_dist = min(
                        sgn * float(1000 * c_lo - line_int),
                        sgn * float(1000 * c_hi - line_int),
                    )
                band, _ = pose
                co, si = direction(band[1])
                rate = ceil(1000 * (HALF if band[1] == THIRD_EDGES[-1] else co * si))
                rhs = float(floor(1000 * grid * rad) - rate - 501) - dist_const
                lhs_terms = [(lv, float(rate)), *dist_terms]
                min_lhs = min_dist - dist_const
                if short:
                    plateau = mb.add_bool()
                    mb.add_row([(lv, 1.0), (plateau, float(-grid))], 0.0, np.inf)
                    m_g = max(0.0, rhs - min_lhs)
                    if m_g > 0.0:
                        mb.add_row([*lhs_terms, (plateau, m_g)], rhs, np.inf)
                else:
                    mb.add_row(lhs_terms, rhs, np.inf)
            if len_vars:
                mb.add_row([(lv, 1.0) for lv in len_vars], -np.inf, float(max_len))

    return mb.solve(time_limit=time_limit)


def solve_leaf_pose_split(
    item: tuple[int, tuple[int, int], tuple[Cell, ...], str, tuple[int, ...], float],
) -> dict[str, Any]:
    """Verify a leaf by clean-room HiGHS MILP (direct for base, pose-split for pair/hard)."""
    idx, hole, cells, mode, key, time_limit = item
    t0 = time.perf_counter()

    if mode == "pair":
        p0 = REFINE_POSES[key[0]]
        p1 = REFINE_POSES[key[1]]
        third_poses = list(product(make_bands(THIRD_EDGES), (-1, 1)))
        sub_statuses: Counter[str] = Counter()
        for p2 in third_poses:
            st, _ = solve_fixed_poses(
                hole,
                cells,
                (p0, p1, p2),
                grid=512,
                use_shared_lines=True,
                use_pair_support=True,
                use_core_between_tilted=True,
                time_limit=time_limit,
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
                    time_limit=time_limit,
                    integer_coords=True,
                )
            sub_statuses[st] += 1
            if st != "INFEASIBLE":
                break
        final_st = (
            "INFEASIBLE"
            if sub_statuses["INFEASIBLE"] == len(third_poses)
            else next(s for s in sub_statuses if s != "INFEASIBLE")
        )
        return {
            "index": idx,
            "mode": mode,
            "hole": list(hole),
            "key": list(key),
            "status": final_st,
            "seconds": round(time.perf_counter() - t0, 4),
            "subproblems": sum(sub_statuses.values()),
        }

    st, _ = build_and_solve_leaf(
        hole, cells, mode, key, time_limit=min(time_limit, 12.0), integer_coords=False
    )
    if st == "INFEASIBLE":
        return {
            "index": idx,
            "mode": mode,
            "hole": list(hole),
            "key": list(key),
            "status": st,
            "seconds": round(time.perf_counter() - t0, 4),
            "subproblems": 1,
        }
    if mode == "group":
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
                    time_limit=time_limit,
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
                        "subproblems": n_sub,
                    }
        return {
            "index": idx,
            "mode": mode,
            "hole": list(hole),
            "key": list(key),
            "status": "INFEASIBLE",
            "seconds": round(time.perf_counter() - t0, 4),
            "subproblems": n_sub,
        }

    return {
        "index": idx,
        "mode": mode,
        "hole": list(hole),
        "key": list(key),
        "status": st,
        "seconds": round(time.perf_counter() - t0, 4),
        "subproblems": 1,
    }


def check_controls() -> dict[str, Any]:
    """Run sharp positive/negative controls including exact Gustafsson 14-flat witness."""
    controls: dict[str, Any] = {}
    g_pose: Pose = ((Fraction(".16"), Fraction(".24")), 1)
    s1, t1 = solve_fixed_poses(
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
    controls["N1_14flat_4tilted_at_4p82288_band016_024"] = {
        "status": s1,
        "seconds": round(t1, 4),
    }

    s2, t2 = solve_fixed_poses(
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
    controls["N2_15flat_3tilted_at_4p92_XXX_fixed_band"] = {
        "status": s2,
        "seconds": round(t2, 4),
    }

    s3, t3 = solve_fixed_poses(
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
    controls["N3_15flat_2tilted_at_4p82288"] = {"status": s3, "seconds": round(t3, 4)}

    data = json.loads(WIDE_EXACT_PATH.read_text(encoding="utf-8"))
    s7 = math.sqrt(7.0)

    def val(pair: list[str]) -> float:
        a_n, a_d = ([*pair[0].split("/"), "1"])[:2]
        b_n, b_d = ([*pair[1].split("/"), "1"])[:2]
        return int(a_n) / int(a_d) + (int(b_n) / int(b_d)) * s7

    u_true = math.tan(math.atan2(val(data["sin"]), val(data["cos"])) / 2.0)
    controls["N4_wide_14flat_exact_u"] = {
        "u_tan_half_theta": round(u_true, 6),
        "in_band_016_024": 0.16 <= u_true <= 0.24,
        "in_refine_band_020_024": 0.20 <= u_true <= 0.24,
    }
    return controls


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument("--time-limit", type=float, default=15.0)
    parser.add_argument("--mode-filter", type=str, default="all")
    parser.add_argument("--limit", type=int, default=0)
    parser.add_argument("--out", type=Path, default=OUT_DIR / "highs-pose-split.json")
    args = parser.parse_args()

    controls = check_controls()
    sys.stdout.write("Controls: " + json.dumps(controls, indent=2) + "\n")

    all_leaves = unpack_verified_leaves()
    tasks = [
        (i, *leaf, args.time_limit)
        for i, leaf in enumerate(all_leaves)
        if args.mode_filter == "all" or leaf[2] == args.mode_filter
    ]
    if args.limit > 0:
        tasks = tasks[: args.limit]

    t0 = time.perf_counter()
    results = []
    counts: Counter[str] = Counter()
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        futs = [pool.submit(solve_leaf_pose_split, t) for t in tasks]
        for fut in as_completed(futs):
            r = fut.result()
            results.append(r)
            counts[r["status"]] += 1
            if len(results) % 10 == 0 or len(results) == len(tasks):
                sys.stdout.write(
                    f"Progress: {len(results)}/{len(tasks)} {dict(counts)} "
                    f"wall={time.perf_counter() - t0:.1f}s\n"
                )
                sys.stdout.flush()

    results.sort(key=lambda r: r["index"])
    summary = {
        "mode_filter": args.mode_filter,
        "total_tested": len(results),
        "status_counts": dict(counts),
        "wall_seconds": round(time.perf_counter() - t0, 3),
        "sum_leaf_seconds": round(sum(r["seconds"] for r in results), 3),
        "controls": controls,
        "leaves": results,
    }
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    sys.stdout.write(
        "SUMMARY: "
        + json.dumps({k: v for k, v in summary.items() if k != "leaves"}, indent=2)
        + "\n"
    )


if __name__ == "__main__":
    main()
