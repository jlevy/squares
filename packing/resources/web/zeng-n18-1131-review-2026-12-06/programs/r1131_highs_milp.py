"""Clean-room SciPy HiGHS MILP verifier and negative controls for issue #1131."""

from __future__ import annotations

import argparse
import json
import sys
import time
from collections import Counter
from concurrent.futures import ProcessPoolExecutor, as_completed
from fractions import Fraction
from itertools import combinations, pairwise, product
from math import ceil, floor
from pathlib import Path
from typing import Any

import numpy as np
from scipy.optimize import Bounds, LinearConstraint, milp
from scipy.sparse import csc_matrix

SOURCE_DIR = Path("/Volumes/spud-ext3/squares-intake-2026-12-06/sources/zeng-1131")
OUT_DIR = Path(
    "/Volumes/spud-ext3/squares-intake-2026-12-06/staging/review-1131/"
    "packing/resources/web/zeng-n18-1131-review-2026-12-06/out"
)

HALF = Fraction(1, 2)
EDGE = Fraction(".99999")
ROOT_UP = Fraction("1.414214")
THIRD_EDGES = tuple(map(Fraction, ("0", ".08", ".16", ".24", ".32", ".39", ".41422")))
REFINE_EDGES = tuple(
    map(
        Fraction,
        (
            "0",
            ".04",
            ".08",
            ".12",
            ".16",
            ".20",
            ".24",
            ".28",
            ".32",
            ".36",
            ".39",
            ".41422",
        ),
    )
)
GROUPS = tuple(
    tuple(range(i, min(i + 4, 2 * (len(REFINE_EDGES) - 1))))
    for i in range(0, 2 * (len(REFINE_EDGES) - 1), 4)
)
STRAIGHT = (
    (Fraction(1), Fraction(0), Fraction(1)),
    (Fraction(-1), Fraction(0), Fraction(1)),
    (Fraction(0), Fraction(1), Fraction(1)),
    (Fraction(0), Fraction(-1), Fraction(1)),
)

Band = tuple[Fraction, Fraction]
Pose = tuple[Band, int]
Cell = tuple[tuple[int, int], tuple[int, int]]


def direction(u: Fraction) -> tuple[Fraction, Fraction]:
    d = 1 + u * u
    return (1 - u * u) / d, (2 * u) / d


def dir_sum(u: Fraction) -> Fraction:
    c, s = direction(u)
    return c + s


def dir_abs_sum(u: Fraction) -> Fraction:
    c, s = direction(u)
    return abs(c) + abs(s)


def arc_vertices(lo: Fraction, hi: Fraction) -> tuple[tuple[Fraction, Fraction], ...]:
    x, y = direction(lo)
    a, b = direction(hi)
    det = x * b - y * a
    return ((x, y), (a, b), ((b - y) / det, (x - a) / det))


def make_bands(edges: tuple[Fraction, ...]) -> tuple[Band, ...]:
    return tuple(pairwise(edges))


REFINE_POSES: tuple[Pose, ...] = tuple(product(make_bands(REFINE_EDGES), (-1, 1)))


def core_axes(
    first: tuple[Fraction, Fraction, Fraction],
    second: tuple[Fraction, Fraction, Fraction],
) -> list[tuple[Fraction, Fraction, Fraction]]:
    c, s, r = first
    d, t, h = second
    axes: list[tuple[Fraction, Fraction, Fraction]] = []
    for x, y in ((c, s), (-s, c), (d, t), (-t, d)):
        gap = r * (abs(c * x + s * y) + abs(-s * x + c * y)) + h * (
            abs(d * x + t * y) + abs(-t * x + d * y)
        )
        axes.append((x, y, gap))
        axes.append((-x, -y, gap))
    return axes


def pose_shapes(
    band: Band, sign: int
) -> tuple[
    tuple[Fraction, Fraction, Fraction],
    list[tuple[Fraction, Fraction, Fraction]],
    list[tuple[Fraction, Fraction, Fraction]],
]:
    lo, hi = band
    core = (*direction(sign * (lo + hi) / 2), HALF / (1 + hi - lo))
    radius = dir_sum(lo) / 2
    normals: list[tuple[Fraction, Fraction, Fraction]] = [
        (Fraction(x), Fraction(y), radius + HALF)
        for x, y in ((1, 0), (-1, 0), (0, 1), (0, -1))
    ]
    interval = (lo, hi) if sign > 0 else (-hi, -lo)
    for x, y in arc_vertices(*interval):
        for a, b in ((x, y), (-y, x), (-x, -y), (y, -x)):
            normals.append((a, b, (1 + abs(a) + abs(b)) / 2))
    flat = (Fraction(1), Fraction(0), HALF)
    return core, normals, core_axes(core, flat)


def disk_axes() -> list[tuple[Fraction, Fraction, Fraction]]:
    axes: set[tuple[Fraction, Fraction, Fraction]] = set()
    for lo, hi in zip(
        (Fraction(0), Fraction(1, 4), Fraction(1, 2), Fraction(3, 4)),
        (Fraction(1, 4), Fraction(1, 2), Fraction(3, 4), Fraction(1)),
        strict=True,
    ):
        for x, y in arc_vertices(lo, hi):
            for u, v in ((x, y), (-y, x), (-x, -y), (y, -x)):
                axes.add((u, v, Fraction(1)))
    return sorted(axes)


DISK_AXES = disk_axes()


def integer_axis(x: Fraction, y: Fraction, gap: Fraction, grid: int) -> tuple[int, int, int]:
    mag = max(abs(x), abs(y))
    x, y, gap = x / mag, y / mag, gap / mag
    scale = 1000
    a, b = round(scale * x), round(scale * y)
    rhs = grid * scale * gap - scale * (abs(x) + abs(y))
    rhs -= 5 * grid * (abs(scale * x - a) + abs(scale * y - b))
    return a, b, ceil(rhs)


def signed_interval(pose: Pose) -> tuple[Fraction, Fraction]:
    (a, b), sign = pose
    return (a, b) if sign > 0 else (-b, -a)


def support_level(pose: Pose, other: Pose) -> int:
    a, b = signed_interval(pose)
    c, d = signed_interval(other)
    lo, hi = (a - d) / (1 + a * d), (b - c) / (1 + b * c)
    pts = [lo, hi, *(u for u in (Fraction(-1), Fraction(0), Fraction(1)) if lo <= u <= hi)]
    width = min(dir_abs_sum(u) for u in pts)
    return floor(1000 * (1 + width) / 2)


class MilpBuilder:
    """Clean-room sparse MILP builder for SciPy HiGHS."""

    def __init__(self, grid: int, *, integer_coords: bool = False) -> None:
        self.grid = grid
        self.integer_coords = integer_coords
        self.lb: list[float] = []
        self.ub: list[float] = []
        self.integrality: list[int] = []
        self.rows: list[int] = []
        self.cols: list[int] = []
        self.vals: list[float] = []
        self.c_lb: list[float] = []
        self.c_ub: list[float] = []
        self.n_rows = 0
        self.infeasible_flag = False
        self.coord_vars: list[tuple[int, int]] = []
        self.coord_bounds: list[tuple[tuple[int, int], tuple[int, int]]] = []

    def add_var(self, lo: float, hi: float, *, is_int: bool) -> int:
        if lo > hi:
            self.infeasible_flag = True
        idx = len(self.lb)
        self.lb.append(float(lo))
        self.ub.append(float(hi))
        self.integrality.append(1 if is_int else 0)
        return idx

    def add_bool(self) -> int:
        return self.add_var(0.0, 1.0, is_int=True)

    def add_row(self, terms: list[tuple[int, float]], lo: float, hi: float) -> None:
        r = self.n_rows
        self.n_rows += 1
        merged: dict[int, float] = {}
        for col, coef in terms:
            merged[col] = merged.get(col, 0.0) + float(coef)
        for col, coef in merged.items():
            if coef != 0.0:
                self.rows.append(r)
                self.cols.append(col)
                self.vals.append(coef)
        self.c_lb.append(lo)
        self.c_ub.append(hi)

    def add_center(self, box: list[tuple[Fraction, Fraction]]) -> int:
        g = self.grid
        b0 = (ceil(g * box[0][0] - HALF), floor(g * box[0][1] + HALF))
        b1 = (ceil(g * box[1][0] - HALF), floor(g * box[1][1] + HALF))
        if b0[0] > b0[1] or b1[0] > b1[1]:
            self.infeasible_flag = True
        v0 = self.add_var(b0[0], b0[1], is_int=self.integer_coords)
        v1 = self.add_var(b1[0], b1[1], is_int=self.integer_coords)
        tile = len(self.coord_vars)
        self.coord_vars.append((v0, v1))
        self.coord_bounds.append((b0, b1))
        return tile

    def add_conditional_ge(
        self,
        terms: list[tuple[int, float]],
        rhs: float,
        min_lhs: float,
        flags: list[int],
    ) -> None:
        """Enforce sum(terms) >= rhs whenever all binary vars in flags equal 1."""
        if min_lhs >= rhs:
            return
        if not flags:
            self.add_row(terms, rhs, np.inf)
            return
        m_gap = rhs - min_lhs
        row_terms = [*terms, *((f, -m_gap) for f in flags)]
        self.add_row(row_terms, min_lhs - (len(flags) - 1) * m_gap, np.inf)

    def separate(
        self,
        i: int,
        j: int,
        normals: (
            list[tuple[Fraction, Fraction, Fraction]]
            | tuple[tuple[Fraction, Fraction, Fraction], ...]
        ),
        flags: list[int] | None = None,
    ) -> None:
        active_flags = flags or []
        terms_list: list[tuple[int, int, int, int]] = []
        for a, b, thr in sorted({integer_axis(*n, self.grid) for n in normals}):
            low = 0
            high = 0
            for ax, coef in enumerate((a, b)):
                x0, x1 = self.coord_bounds[i][ax]
                y0, y1 = self.coord_bounds[j][ax]
                e1 = coef * (x0 - y1)
                e2 = coef * (x1 - y0)
                low += min(e1, e2)
                high += max(e1, e2)
            if low >= thr:
                return
            if high >= thr:
                terms_list.append((a, b, thr, low))
        if not terms_list:
            if not active_flags:
                self.infeasible_flag = True
            else:
                self.add_row(
                    [(f, 1.0) for f in active_flags], -np.inf, float(len(active_flags) - 1)
                )
            return
        xi, yi = self.coord_vars[i]
        xj, yj = self.coord_vars[j]
        if len(terms_list) == 1:
            a, b, thr, low = terms_list[0]
            self.add_conditional_ge(
                [(xi, float(a)), (xj, float(-a)), (yi, float(b)), (yj, float(-b))],
                float(thr),
                float(low),
                active_flags,
            )
            return
        z_vars: list[int] = []
        for a, b, thr, low in terms_list:
            z = self.add_bool()
            z_vars.append(z)
            self.add_conditional_ge(
                [(xi, float(a)), (xj, float(-a)), (yi, float(b)), (yj, float(-b))],
                float(thr),
                float(low),
                [z],
            )
        row_terms = [(z, 1.0) for z in z_vars] + [(f, -1.0) for f in active_flags]
        self.add_row(row_terms, float(1 - len(active_flags)), np.inf)

    def solve(self, time_limit: float = 60.0) -> tuple[str, float]:
        t0 = time.perf_counter()
        if self.infeasible_flag:
            return "INFEASIBLE", time.perf_counter() - t0
        n_vars = len(self.lb)
        c = np.zeros(n_vars, dtype=float)
        bounds = Bounds(self.lb, self.ub)  # type: ignore[arg-type]
        integrality = np.array(self.integrality, dtype=int)
        if self.n_rows > 0:
            mat = csc_matrix(
                (self.vals, (self.rows, self.cols)), shape=(self.n_rows, n_vars), dtype=float
            )
            constraints = LinearConstraint(mat, self.c_lb, self.c_ub)  # type: ignore[arg-type]
        else:
            constraints = None
        res = milp(
            c=c,
            integrality=integrality,
            bounds=bounds,
            constraints=constraints,
            options={"time_limit": time_limit, "disp": False},
        )
        dt = time.perf_counter() - t0
        if res.status == 0:
            return "FEASIBLE", dt
        if res.status == 2:
            return "INFEASIBLE", dt
        return f"UNKNOWN_{res.status}", dt


def build_and_solve_leaf(
    hole: tuple[int, int],
    cells: tuple[Cell, ...],
    mode: str,
    key: tuple[int, ...],
    *,
    side_l: Fraction = Fraction("4.82288"),
    time_limit: float = 60.0,
    integer_coords: bool = False,
    drop_holes: set[tuple[int, int]] | None = None,
) -> tuple[str, float]:
    """Clean-room MILP construction matching the geometric relaxation for a leaf."""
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

    def pose_meta(band: Band, sign: int) -> tuple[Fraction, Fraction, tuple[Any, Any, Any]]:
        lo, hi = band
        rad = dir_sum(lo) / 2
        width = ROOT_UP if hi == THIRD_EDGES[-1] else dir_sum(hi)
        return rad, rho(width), pose_shapes(band, sign)

    if mode == "base":
        grid = 128
        edges = THIRD_EDGES
        strong = False
        fixed: tuple[tuple[int, ...] | None, ...] = ()
        pinned: tuple[Pose | None, ...] = ()
    elif mode == "strong":
        grid = 128
        edges = THIRD_EDGES
        strong = True
        fixed = ()
        pinned = ()
    elif mode == "group":
        grid = 512
        edges = REFINE_EDGES
        strong = True
        fixed = (GROUPS[key[0]], GROUPS[key[1]], None)
        pinned = ()
    elif mode == "pair":
        grid = 512
        edges = THIRD_EDGES
        strong = False
        fixed = ()
        pinned = (REFINE_POSES[key[0]], REFINE_POSES[key[1]], None)
    else:
        raise ValueError(f"Unknown mode: {mode}")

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

    n_var = len(cells)
    tiles: list[tuple[int, dict[int, tuple[Pose, int | None]], int | None]] = []
    for k, cell in enumerate(cells):
        pose_list: list[Pose] = (
            list(product(make_bands(edges), (-1, 1)))
            if not pinned or k >= len(pinned) or pinned[k] is None
            else [pinned[k]]  # type: ignore[list-item]
        )
        if len(pose_list) == 1:
            rad0, clr0, _ = pose_meta(*pose_list[0])
        else:
            rad0, clr0 = HALF, rho(ROOT_UP)
        box = [lane_limits(lane, rad0, clr0) for lane in cell]
        if any(lo > hi for lo, hi in box):
            return "INFEASIBLE", 0.0
        tile = mb.add_center(box)
        poses: dict[int, tuple[Pose, int | None]] = {}
        for p, (band, sign) in enumerate(pose_list):
            if fixed and k < len(fixed) and fixed[k] is not None and p not in fixed[k]:  # type: ignore[operator]
                continue
            rad, clr, (_, outer, inner) = pose_meta(band, sign)
            allowed = [
                (ceil(grid * lo_v - HALF), floor(grid * hi_v + HALF))
                for lo_v, hi_v in (lane_limits(lane, rad, clr) for lane in cell)
            ]
            if any(lo > hi for lo, hi in allowed):
                continue
            flag: int | None = None if len(pose_list) == 1 else mb.add_bool()
            poses[p] = ((band, sign), flag)
            if flag is not None:
                for ax, (lo_a, hi_a) in enumerate(allowed):
                    v = mb.coord_vars[tile][ax]
                    b_lo, b_hi = mb.coord_bounds[tile][ax]
                    if lo_a > b_lo:
                        mb.add_row(
                            [(v, 1.0), (flag, float(-(lo_a - b_lo)))], float(b_lo), np.inf
                        )
                    if hi_a < b_hi:
                        mb.add_row(
                            [(v, 1.0), (flag, float(b_hi - hi_a))], -np.inf, float(b_hi)
                        )
            f_list = [] if flag is None else [flag]
            for flat_id in flats.values():
                mb.separate(tile, flat_id, outer, f_list)
                mb.separate(tile, flat_id, inner, f_list)
        if not poses:
            return "INFEASIBLE", 0.0
        if len(pose_list) > 1:
            flag_vars = [f for _, f in poses.values() if f is not None]
            mb.add_row([(f, 1.0) for f in flag_vars], 1.0, 1.0)
        pose_idx_var: int | None = None
        if strong:
            pose_idx_var = mb.add_var(min(poses), max(poses), is_int=False)
            mb.add_row(
                [
                    (pose_idx_var, -1.0),
                    *((f, float(p)) for p, (_, f) in poses.items() if f is not None),
                ],
                0.0,
                0.0,
            )
        tiles.append((tile, poses, pose_idx_var))

    for i, j in combinations(range(n_var), 2):
        ti, pi_map, idx_i = tiles[i]
        tj, pj_map, idx_j = tiles[j]
        mb.separate(ti, tj, DISK_AXES)
        if strong:
            all_lvls = [
                support_level(pi_pose, pj_pose)
                for pi_pose, _ in pi_map.values()
                for pj_pose, _ in pj_map.values()
            ]
            min_lvl = min(all_lvls)
            max_lvl = max(all_lvls)
            level_var = mb.add_var(min_lvl, max_lvl, is_int=False)
            for pi_pose, fi in pi_map.values():
                if fi is None:
                    terms_l = [
                        (level_var, 1.0),
                        *(
                            (fj, float(-support_level(pi_pose, pj_pose)))
                            for pj_pose, fj in pj_map.values()
                            if fj is not None
                        ),
                    ]
                    mb.add_row(terms_l, 0.0, np.inf)
                else:
                    m_l = float(max_lvl - min_lvl)
                    terms_l = [(level_var, 1.0), (fi, -m_l)]
                    for pj_pose, fj in pj_map.values():
                        lvl_pq = support_level(pi_pose, pj_pose)
                        if fj is not None:
                            terms_l.append((fj, float(-lvl_pq)))
                    mb.add_row(terms_l, -m_l, np.inf)
            choices: list[int] = []
            xi, yi = mb.coord_vars[ti]
            xj, yj = mb.coord_vars[tj]
            for owner_poses in (pi_map, pj_map):
                for pose_val, flag_var in owner_poses.values():
                    verts = arc_vertices(*signed_interval(pose_val))
                    normals_set = {
                        (u, v)
                        for x, y in verts
                        for u, v in ((x, y), (-y, x), (-x, -y), (y, -x))
                    }
                    for x, y in sorted(normals_set):
                        a, b = round(1000 * x), round(1000 * y)
                        err = ceil(
                            1000 * (abs(x) + abs(y))
                            + 5 * grid * (abs(1000 * x - a) + abs(1000 * y - b))
                        )
                        low_d = 0
                        high_d = 0
                        for ax, coef in enumerate((a, b)):
                            x0, x1 = mb.coord_bounds[ti][ax]
                            y0, y1 = mb.coord_bounds[tj][ax]
                            e1, e2 = coef * (x0 - y1), coef * (x1 - y0)
                            low_d += min(e1, e2)
                            high_d += max(e1, e2)
                        if high_d + err < grid * 1000:
                            continue
                        ax_var = mb.add_bool()
                        choices.append(ax_var)
                        if flag_var is not None:
                            mb.add_row([(ax_var, 1.0), (flag_var, -1.0)], -np.inf, 0.0)
                        min_expr = float(low_d + err - grid * max_lvl)
                        if min_expr < 0.0:
                            m_ax = -min_expr
                            mb.add_row(
                                [
                                    (xi, float(a)),
                                    (xj, float(-a)),
                                    (yi, float(b)),
                                    (yj, float(-b)),
                                    (level_var, float(-grid)),
                                    (ax_var, -m_ax),
                                ],
                                min_expr,
                                np.inf,
                            )
            if not choices:
                mb.infeasible_flag = True
            else:
                mb.add_row([(z, 1.0) for z in choices], 1.0, np.inf)

        if fixed or pinned:
            for (pi_pose, fi), (pj_pose, fj) in product(pi_map.values(), pj_map.values()):
                ca = pose_meta(*pi_pose)[2][0]
                cb = pose_meta(*pj_pose)[2][0]
                f_pair = ([fi] if fi is not None and len(pi_map) > 1 else []) + (
                    [fj] if fj is not None and len(pj_map) > 1 else []
                )
                mb.separate(ti, tj, core_axes(ca, cb), f_pair)

        if cells[i] == cells[j] and not pinned:
            if strong:
                assert idx_i is not None
                assert idx_j is not None
                mb.add_row([(idx_j, 1.0), (idx_i, -1.0)], 0.0, np.inf)
            else:
                mb.add_row(
                    [(mb.coord_vars[tj][0], 1.0), (mb.coord_vars[ti][0], -1.0)], 0.0, np.inf
                )

    if (strong or pinned) and drop_holes is None:
        for ax, idx in product(range(2), range(4)):
            short = idx == hole[ax]
            cap = side_l - 4 + int(short)
            max_len = floor(grid * cap)
            len_vars: list[int] = []
            line_int = round(1000 * grid * lines[idx])
            for cell, (tile, poses_map, _) in zip(cells, tiles, strict=True):
                a_lane, b_lane = cell[ax]
                if idx not in (a_lane, b_lane) and not (short and a_lane < idx < b_lane):
                    continue
                lv = mb.add_var(0.0, float(max_len), is_int=False)
                len_vars.append(lv)
                c_var = mb.coord_vars[tile][ax]
                c_lo, c_hi = mb.coord_bounds[tile][ax]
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
                plateau: int | None = None
                if short:
                    plateau = mb.add_bool()
                    mb.add_row([(lv, 1.0), (plateau, float(-grid))], 0.0, np.inf)
                for (band, sign), flag_var in poses_map.values():
                    rad, _, _ = pose_meta(band, sign)
                    co, si = direction(band[1])
                    rate = ceil(1000 * (HALF if band[1] == THIRD_EDGES[-1] else co * si))
                    rhs = float(floor(1000 * grid * rad) - rate - 501) - dist_const
                    lhs_terms = [(lv, float(rate)), *dist_terms]
                    min_lhs = min_dist - dist_const
                    if short:
                        assert plateau is not None
                        m_g = max(0.0, rhs - min_lhs)
                        if m_g > 0.0:
                            row_t = [*lhs_terms, (plateau, m_g)]
                            if flag_var is not None:
                                row_t.append((flag_var, -m_g))
                                mb.add_row(row_t, rhs - m_g, np.inf)
                            else:
                                mb.add_row(row_t, rhs, np.inf)
                    else:
                        f_list = [] if flag_var is None else [flag_var]
                        mb.add_conditional_ge(lhs_terms, rhs, min_lhs, f_list)
            if len_vars:
                mb.add_row([(lv, 1.0) for lv in len_vars], -np.inf, float(max_len))

    return mb.solve(time_limit=time_limit)


def unpack_verified_leaves() -> list[
    tuple[tuple[int, int], tuple[Cell, ...], str, tuple[int, ...]]
]:
    leaves = []
    text = (SOURCE_DIR / "n18_fifteen_verified.jsonl").read_text(encoding="utf-8")
    for line in text.splitlines():
        r = json.loads(line)
        hole = (int(r["hole"][0]), int(r["hole"][1]))
        cells = tuple(
            ((int(c[0][0]), int(c[0][1])), (int(c[1][0]), int(c[1][1]))) for c in r["cells"]
        )
        mode = str(r["mode"])
        key = tuple(int(k) for k in r["key"])
        leaves.append((hole, cells, mode, key))
    return leaves


def solve_leaf_task(
    item: tuple[int, tuple[int, int], tuple[Cell, ...], str, tuple[int, ...], float],
) -> dict[str, Any]:
    idx, hole, cells, mode, key, time_limit = item
    status, dt = build_and_solve_leaf(
        hole, cells, mode, key, time_limit=time_limit, integer_coords=False
    )
    used_int_coords = False
    if status == "FEASIBLE":
        status2, dt2 = build_and_solve_leaf(
            hole, cells, mode, key, time_limit=time_limit, integer_coords=True
        )
        status = status2
        dt += dt2
        used_int_coords = True
    return {
        "index": idx,
        "hole": list(hole),
        "cells": [[list(c[0]), list(c[1])] for c in cells],
        "mode": mode,
        "key": list(key),
        "status": status,
        "seconds": round(dt, 4),
        "used_int_coords": used_int_coords,
    }


def run_negative_controls() -> dict[str, Any]:
    controls: dict[str, Any] = {}
    s1, t1 = build_and_solve_leaf(
        hole=(1, 1),
        cells=(((0, 2), (0, 3)), ((0, 2), (0, 3)), ((0, 2), (0, 3)), ((0, 2), (0, 3))),
        mode="base",
        key=(),
        side_l=Fraction("4.82288"),
        time_limit=30.0,
        integer_coords=True,
        drop_holes={(1, 1), (1, 2)},
    )
    controls["N1_14flat_4tilted_at_4p82288"] = {"status": s1, "seconds": round(t1, 4)}

    s2, t2 = build_and_solve_leaf(
        hole=(1, 1),
        cells=(((0, 2), (0, 2)), ((0, 2), (0, 2)), ((0, 2), (0, 2))),
        mode="base",
        key=(),
        side_l=Fraction("4.95"),
        time_limit=30.0,
        integer_coords=True,
    )
    controls["N2_15flat_3tilted_at_4p95_XXX"] = {"status": s2, "seconds": round(t2, 4)}

    s3, t3 = build_and_solve_leaf(
        hole=(1, 1),
        cells=(((0, 2), (0, 2)), ((0, 2), (0, 2)), ((2, 3), (2, 3))),
        mode="base",
        key=(),
        side_l=Fraction("4.90"),
        time_limit=30.0,
        integer_coords=True,
    )
    controls["N3_15flat_3tilted_at_4p90_OXX"] = {"status": s3, "seconds": round(t3, 4)}

    s4, t4 = build_and_solve_leaf(
        hole=(1, 1),
        cells=(((0, 2), (0, 2)), ((0, 2), (0, 2))),
        mode="base",
        key=(),
        side_l=Fraction("4.82288"),
        time_limit=30.0,
        integer_coords=True,
    )
    controls["N4_15flat_2tilted_at_4p82288"] = {"status": s4, "seconds": round(t4, 4)}

    return controls


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument("--time-limit", type=float, default=60.0)
    parser.add_argument("--pilot", action="store_true")
    parser.add_argument("--out", type=Path, default=OUT_DIR / "highs-verification.json")
    args = parser.parse_args()

    controls = run_negative_controls()
    sys.stdout.write("Negative controls: " + json.dumps(controls, indent=2) + "\n")

    all_leaves = unpack_verified_leaves()
    if args.pilot:
        by_mode: dict[str, list[int]] = {"base": [], "strong": [], "group": [], "pair": []}
        for idx, (_, _, mode, _) in enumerate(all_leaves):
            by_mode[mode].append(idx)
        chosen = (
            by_mode["base"][:10]
            + by_mode["strong"]
            + by_mode["group"][:5]
            + by_mode["pair"][:10]
        )
        tasks = [(i, *all_leaves[i], args.time_limit) for i in chosen]
    else:
        tasks = [(i, *leaf, args.time_limit) for i, leaf in enumerate(all_leaves)]

    t_start = time.perf_counter()
    results: list[dict[str, Any]] = []
    counts: Counter[str] = Counter()
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        futs = [pool.submit(solve_leaf_task, t) for t in tasks]
        for fut in as_completed(futs):
            r = fut.result()
            results.append(r)
            counts[r["status"]] += 1
            if len(results) % 25 == 0 or len(results) == len(tasks):
                sys.stdout.write(
                    f"Progress: {len(results)}/{len(tasks)} {dict(counts)} "
                    f"wall={time.perf_counter() - t_start:.1f}s\n"
                )
                sys.stdout.flush()

    results.sort(key=lambda r: r["index"])
    wall = time.perf_counter() - t_start
    total_cpu = sum(r["seconds"] for r in results)
    by_mode_stats: dict[str, dict[str, Any]] = {}
    for mode in ("base", "strong", "group", "pair"):
        sub = [r for r in results if r["mode"] == mode]
        if sub:
            by_mode_stats[mode] = {
                "count": len(sub),
                "statuses": dict(Counter(r["status"] for r in sub)),
                "sum_seconds": round(sum(r["seconds"] for r in sub), 3),
                "max_seconds": round(max(r["seconds"] for r in sub), 3),
                "median_seconds": round(sorted(r["seconds"] for r in sub)[len(sub) // 2], 3),
            }

    summary = {
        "pilot": args.pilot,
        "workers": args.workers,
        "time_limit_per_leaf": args.time_limit,
        "total_leaves_tested": len(results),
        "status_counts": dict(counts),
        "wall_seconds": round(wall, 3),
        "sum_leaf_seconds": round(total_cpu, 3),
        "by_mode": by_mode_stats,
        "negative_controls": controls,
        "non_infeasible_leaves": [r for r in results if r["status"] != "INFEASIBLE"],
        "leaves": results,
    }
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    sys.stdout.write(
        "SUMMARY: " + json.dumps({k: v for k, v in summary.items() if k != "leaves"}, indent=2)
        + "\n"
    )


if __name__ == "__main__":
    main()
