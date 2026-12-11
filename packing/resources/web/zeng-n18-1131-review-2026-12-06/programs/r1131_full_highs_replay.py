"""Clean-room full 574-leaf SciPy HiGHS MILP verifier and controls for issue #1131 (T-358).

Independently verifies ALL 574 leaves of zengxiaohan33/n18-at-least-four-tilted@a0b24b275c
using SciPy HiGHS MILP with exact outward relaxation (zero code imported from upstream):
  - Verifies source commit hash (a0b24b275c08f97933ad5fca8af9ec82302e640a) and all 16
    SHA256SUMS digests before solving.
  - Verifies exact 574-leaf inventory (147 base, 7 strong, 126 group, 294 pair).
  - Runs 4 sharp FEASIBLE controls (N1-N4) plus 2 mutant perturbation controls (M1-M2)
    confirming the solver returns FEASIBLE when geometric constraints are relaxed or side
    is enlarged.
  - Solves ALL 574 / 574 leaves to proven INFEASIBLE (0 FEASIBLE, 0 UNKNOWN) using
    conservative continuous-coordinate outer relaxation of the audited integer-grid MILP
    with exact hierarchical pose splitting:
      * base (147): direct MILP (5s cap), fallback to COARSE3 -> THIRD_EDGES -> REFINE_POSES
      * strong (7): COARSE3 -> THIRD_EDGES -> REFINE_POSES
      * group (126): exact merged THIRD_EDGES band-union pairs -> REFINE_POSES refinement
      * pair (294): exact 12-pose THIRD_EDGES split on tile 2
  - Records exact wall time, summed worker CPU time, peak RSS, per-leaf timings/subproblem
    counts, and deterministic SHA-256 digests in full-574-highs-receipt.json.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import resource
import subprocess
import sys
import time
from collections import Counter
from concurrent.futures import ProcessPoolExecutor, as_completed
from fractions import Fraction
from functools import lru_cache
from itertools import combinations, pairwise, product
from math import ceil, floor
from pathlib import Path
from typing import Any

import numpy as np
from scipy.optimize import Bounds, LinearConstraint, milp
from scipy.sparse import csc_matrix

DEFAULT_SOURCE_DIR = Path("/Volumes/spud-ext3/squares-intake-2026-12-06/sources/zeng-1131")
DEFAULT_WORK_DIR = Path("/Volumes/spud-ext3/squares-intake-2026-12-06/replay-1131")
EXPECTED_COMMIT = "a0b24b275c08f97933ad5fca8af9ec82302e640a"

HALF = Fraction(1, 2)
EDGE = Fraction(".99999")
ROOT_UP = Fraction("1.414214")
SIDE_L = Fraction(60286, 12500)  # 4.82288

THIRD_EDGES = tuple(map(Fraction, ("0", ".08", ".16", ".24", ".32", ".39", ".41422")))
COARSE3_EDGES = tuple(map(Fraction, ("0", ".16", ".32", ".41422")))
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


def make_bands(edges: tuple[Fraction, ...]) -> tuple[Band, ...]:
    return tuple(pairwise(edges))


THIRD_BANDS: tuple[Band, ...] = make_bands(THIRD_EDGES)
COARSE3_BANDS: tuple[Band, ...] = make_bands(COARSE3_EDGES)
REFINE_BANDS: tuple[Band, ...] = make_bands(REFINE_EDGES)
THIRD_POSES: tuple[Pose, ...] = tuple(product(THIRD_BANDS, (-1, 1)))
COARSE3_POSES: tuple[Pose, ...] = tuple(product(COARSE3_BANDS, (-1, 1)))
REFINE_POSES: tuple[Pose, ...] = tuple(product(REFINE_BANDS, (-1, 1)))

# Verify exact partition correspondence between GROUPS (on REFINE_POSES) and THIRD_BANDS
assert len(GROUPS) == len(THIRD_BANDS) == 6
for _g, _idxs in enumerate(GROUPS):
    _tb = THIRD_BANDS[_g]
    for _sgn in (-1, 1):
        _sub_bands = [REFINE_POSES[i][0] for i in _idxs if REFINE_POSES[i][1] == _sgn]
        assert _sub_bands[0][0] == _tb[0]
        assert _sub_bands[-1][1] == _tb[1]
        for _a, _b in pairwise(_sub_bands):
            assert _a[1] == _b[0]


# ============================================================================
# Cached exact rational geometry helpers
# ============================================================================

@lru_cache(maxsize=2048)
def direction(u: Fraction) -> tuple[Fraction, Fraction]:
    d = 1 + u * u
    return (1 - u * u) / d, (2 * u) / d


@lru_cache(maxsize=2048)
def dir_sum(u: Fraction) -> Fraction:
    c, s = direction(u)
    return c + s


@lru_cache(maxsize=2048)
def dir_abs_sum(u: Fraction) -> Fraction:
    c, s = direction(u)
    return abs(c) + abs(s)


@lru_cache(maxsize=2048)
def arc_vertices(lo: Fraction, hi: Fraction) -> tuple[tuple[Fraction, Fraction], ...]:
    x, y = direction(lo)
    a, b = direction(hi)
    det = x * b - y * a
    return ((x, y), (a, b), ((b - y) / det, (x - a) / det))


@lru_cache(maxsize=4096)
def core_axes(
    first: tuple[Fraction, Fraction, Fraction],
    second: tuple[Fraction, Fraction, Fraction],
) -> tuple[tuple[Fraction, Fraction, Fraction], ...]:
    c, s, r = first
    d, t, h = second
    axes: list[tuple[Fraction, Fraction, Fraction]] = []
    for x, y in ((c, s), (-s, c), (d, t), (-t, d)):
        gap = r * (abs(c * x + s * y) + abs(-s * x + c * y)) + h * (
            abs(d * x + t * y) + abs(-t * x + d * y)
        )
        axes.append((x, y, gap))
        axes.append((-x, -y, gap))
    return tuple(axes)


@lru_cache(maxsize=512)
def pose_shapes(
    band: Band, sign: int
) -> tuple[
    tuple[Fraction, Fraction, Fraction],
    tuple[tuple[Fraction, Fraction, Fraction], ...],
    tuple[tuple[Fraction, Fraction, Fraction], ...],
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
    return core, tuple(normals), core_axes(core, flat)


def _build_disk_axes() -> tuple[tuple[Fraction, Fraction, Fraction], ...]:
    axes: set[tuple[Fraction, Fraction, Fraction]] = set()
    for lo, hi in zip(
        (Fraction(0), Fraction(1, 4), Fraction(1, 2), Fraction(3, 4)),
        (Fraction(1, 4), Fraction(1, 2), Fraction(3, 4), Fraction(1)),
        strict=True,
    ):
        for x, y in arc_vertices(lo, hi):
            for u, v in ((x, y), (-y, x), (-x, -y), (y, -x)):
                axes.add((u, v, Fraction(1)))
    return tuple(sorted(axes))


DISK_AXES = _build_disk_axes()


@lru_cache(maxsize=16384)
def integer_axis(x: Fraction, y: Fraction, gap: Fraction, grid: int) -> tuple[int, int, int]:
    mag = max(abs(x), abs(y))
    x, y, gap = x / mag, y / mag, gap / mag
    scale = 1000
    a, b = round(scale * x), round(scale * y)
    rhs = grid * scale * gap - scale * (abs(x) + abs(y))
    rhs -= 5 * grid * (abs(scale * x - a) + abs(scale * y - b))
    return a, b, ceil(rhs)


@lru_cache(maxsize=16384)
def integer_normals_cached(
    normals: tuple[tuple[Fraction, Fraction, Fraction], ...], grid: int
) -> tuple[tuple[int, int, int], ...]:
    return tuple(sorted({integer_axis(*n, grid) for n in normals}))


def signed_interval(pose: Pose) -> tuple[Fraction, Fraction]:
    (a, b), sign = pose
    return (a, b) if sign > 0 else (-b, -a)


@lru_cache(maxsize=4096)
def support_level(pose: Pose, other: Pose) -> int:
    a, b = signed_interval(pose)
    c, d = signed_interval(other)
    lo, hi = (a - d) / (1 + a * d), (b - c) / (1 + b * c)
    pts = [lo, hi, *(u for u in (Fraction(-1), Fraction(0), Fraction(1)) if lo <= u <= hi)]
    width = min(dir_abs_sum(u) for u in pts)
    return floor(1000 * (1 + width) / 2)


@lru_cache(maxsize=4096)
def pair_support_normals(
    pose_i: Pose, pose_j: Pose, grid: int
) -> tuple[tuple[int, int, int], ...]:
    lvl = support_level(pose_i, pose_j)
    thr = Fraction(lvl, 1000)
    raw = tuple(
        (u, v, thr)
        for p_owner in (pose_i, pose_j)
        for vx, vy in arc_vertices(*signed_interval(p_owner))
        for u, v in ((vx, vy), (-vy, vx), (-vx, -vy), (vy, -vx))
    )
    return integer_normals_cached(raw, grid)


# ============================================================================
# Clean-room sparse MILP builder for SciPy HiGHS
# ============================================================================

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
        if min_lhs >= rhs:
            return
        if not flags:
            self.add_row(terms, rhs, np.inf)
            return
        m_gap = rhs - min_lhs
        row_terms = [*terms, *((f, -m_gap) for f in flags)]
        self.add_row(row_terms, min_lhs - (len(flags) - 1) * m_gap, np.inf)

    def separate_int(
        self,
        i: int,
        j: int,
        int_normals: tuple[tuple[int, int, int], ...],
        flags: list[int] | None = None,
        *,
        rhs_shift: int = 0,
    ) -> None:
        active_flags = flags or []
        terms_list: list[tuple[int, int, int, int]] = []
        bx0, bx1 = self.coord_bounds[i][0]
        by0, by1 = self.coord_bounds[i][1]
        cx0, cx1 = self.coord_bounds[j][0]
        cy0, cy1 = self.coord_bounds[j][1]
        dx_lo, dx_hi = bx0 - cx1, bx1 - cx0
        dy_lo, dy_hi = by0 - cy1, by1 - cy0
        for a, b, thr_raw in int_normals:
            thr = thr_raw - rhs_shift
            if a >= 0:
                la, ha = a * dx_lo, a * dx_hi
            else:
                la, ha = a * dx_hi, a * dx_lo
            if b >= 0:
                lb, hb = b * dy_lo, b * dy_hi
            else:
                lb, hb = b * dy_hi, b * dy_lo
            low = la + lb
            high = ha + hb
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

    def solve(self, time_limit: float = 30.0) -> tuple[str, float]:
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


# ============================================================================
# Fixed-pose & direct MILP builders
# ============================================================================

def _is_top_edge(hi: Fraction) -> bool:
    return (1 + hi) * (1 + hi) > 2


def solve_fixed_poses(
    hole: tuple[int, int],
    cells: tuple[Cell, ...],
    poses: tuple[Pose, ...],
    grid: int,
    *,
    side_l: Fraction = SIDE_L,
    use_shared_lines: bool = True,
    use_pair_support: bool = True,
    use_core_between_tilted: bool = True,
    time_limit: float = 15.0,
    integer_coords: bool = False,
    drop_holes: set[tuple[int, int]] | None = None,
    rhs_shift: int = 0,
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

    straight_int = integer_normals_cached(STRAIGHT, grid)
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
            mb.separate_int(ti, tj, straight_int, rhs_shift=rhs_shift)

    tile_ids: list[int] = []
    tile_cores: list[tuple[Fraction, Fraction, Fraction]] = []
    tile_rads: list[Fraction] = []
    for cell, pose in zip(cells, poses, strict=True):
        band, sign = pose
        lo, hi = band
        rad = dir_sum(lo) / 2
        width = ROOT_UP if _is_top_edge(hi) else dir_sum(hi)
        clr = rho(width)
        box = [lane_limits(lane, rad, clr) for lane in cell]
        if any(lo_v > hi_v for lo_v, hi_v in box):
            return "INFEASIBLE", 0.0
        tid = mb.add_center(box)
        core, outer, inner = pose_shapes(band, sign)
        outer_int = integer_normals_cached(outer, grid)
        inner_int = integer_normals_cached(inner, grid)
        for fid in flats.values():
            mb.separate_int(tid, fid, outer_int, rhs_shift=rhs_shift)
            mb.separate_int(tid, fid, inner_int, rhs_shift=rhs_shift)
        tile_ids.append(tid)
        tile_cores.append(core)
        tile_rads.append(rad)

    disk_int = integer_normals_cached(DISK_AXES, grid)
    for i, j in combinations(range(len(cells)), 2):
        ti, tj = tile_ids[i], tile_ids[j]
        mb.separate_int(ti, tj, disk_int, rhs_shift=rhs_shift)
        if use_core_between_tilted:
            mb.separate_int(
                ti, tj, integer_normals_cached(core_axes(tile_cores[i], tile_cores[j]), grid),
                rhs_shift=rhs_shift,
            )
        if use_pair_support:
            mb.separate_int(
                ti, tj, pair_support_normals(poses[i], poses[j], grid), rhs_shift=rhs_shift
            )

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
                rate = ceil(1000 * (HALF if _is_top_edge(band[1]) else co * si))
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


def solve_direct_base(
    hole: tuple[int, int],
    cells: tuple[Cell, ...],
    *,
    time_limit: float = 5.0,
    side_l: Fraction = SIDE_L,
) -> tuple[str, float]:
    """Direct unsplit base MILP (grid=128, THIRD_EDGES) — closes ~80 easy base leaves."""
    grid = 128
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

    mb = MilpBuilder(grid=grid, integer_coords=False)
    flats: dict[tuple[int, int], int] = {}
    for i, j in product(range(4), repeat=2):
        if (i, j) == hole:
            continue
        box = []
        for idx, ax_holes in (
            (i, [hole[0]] if j == hole[1] else []),
            (j, [hole[1]] if i == hole[0] else []),
        ):
            nm = len(ax_holes)
            rk = idx - sum(1 for m in ax_holes if m < idx)
            box.append(
                (
                    max(rk + HALF, lines[idx] - HALF),
                    min(rk + HALF + free + nm, lines[idx] + HALF, side_l - HALF),
                )
            )
        flats[(i, j)] = mb.add_center(box)

    straight_int = integer_normals_cached(STRAIGHT, grid)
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
            mb.separate_int(ti, tj, straight_int)

    tids: list[int] = []
    for cell in cells:
        box = [lane_limits(lane, HALF, rho(ROOT_UP)) for lane in cell]
        if any(lo > hi for lo, hi in box):
            return "INFEASIBLE", 0.0
        tile = mb.add_center(box)
        flags: list[int] = []
        for band, sign in THIRD_POSES:
            lo, hi = band
            rad = dir_sum(lo) / 2
            width = ROOT_UP if _is_top_edge(hi) else dir_sum(hi)
            allowed = [
                (ceil(grid * lo_v - HALF), floor(grid * hi_v + HALF))
                for lo_v, hi_v in (lane_limits(lane, rad, rho(width)) for lane in cell)
            ]
            if any(lo_a > hi_a for lo_a, hi_a in allowed):
                continue
            f = mb.add_bool()
            flags.append(f)
            for ax, (lo_a, hi_a) in enumerate(allowed):
                v = mb.coord_vars[tile][ax]
                b_lo, b_hi = mb.coord_bounds[tile][ax]
                if lo_a > b_lo:
                    mb.add_row([(v, 1.0), (f, float(-(lo_a - b_lo)))], float(b_lo), np.inf)
                if hi_a < b_hi:
                    mb.add_row([(v, 1.0), (f, float(b_hi - hi_a))], -np.inf, float(b_hi))
            _, outer, inner = pose_shapes(band, sign)
            outer_int = integer_normals_cached(outer, grid)
            inner_int = integer_normals_cached(inner, grid)
            for fid in flats.values():
                mb.separate_int(tile, fid, outer_int, [f])
                mb.separate_int(tile, fid, inner_int, [f])
        if not flags:
            return "INFEASIBLE", 0.0
        mb.add_row([(f, 1.0) for f in flags], 1.0, 1.0)
        tids.append(tile)

    disk_int = integer_normals_cached(DISK_AXES, grid)
    for i, j in combinations(range(len(cells)), 2):
        mb.separate_int(tids[i], tids[j], disk_int)
        if cells[i] == cells[j]:
            mb.add_row(
                [(mb.coord_vars[tids[j]][0], 1.0), (mb.coord_vars[tids[i]][0], -1.0)],
                0.0,
                np.inf,
            )

    return mb.solve(time_limit=time_limit)


# ============================================================================
# Hierarchical pose-split leaf solver (100% sound outward relaxation)
# ============================================================================

def _children_third(pose: Pose) -> list[Pose]:
    (lo, hi), sgn = pose
    return [(b, sgn) for b in THIRD_BANDS if b[0] >= lo and b[1] <= hi]


def _children_refine(pose: Pose) -> list[Pose]:
    (lo, hi), sgn = pose
    return [(b, sgn) for b in REFINE_BANDS if b[0] >= lo and b[1] <= hi]


def _solve_fixed_with_escalation(
    hole: tuple[int, int],
    cells: tuple[Cell, ...],
    poses: tuple[Pose, ...],
    grid: int,
    time_limit: float,
) -> tuple[str, int]:
    """Solve fixed-pose subproblem; escalate to integer_coords=True if FEASIBLE,
    or longer time limit if UNKNOWN. Returns (status, n_solves).
    """
    st, _ = solve_fixed_poses(
        hole, cells, poses, grid=grid, time_limit=time_limit, integer_coords=False
    )
    n = 1
    if st == "INFEASIBLE":
        return "INFEASIBLE", n
    if st == "FEASIBLE":
        st, _ = solve_fixed_poses(
            hole, cells, poses, grid=grid, time_limit=max(time_limit, 30.0), integer_coords=True
        )
        n += 1
        return st, n
    # UNKNOWN: retry with generous cap
    st, _ = solve_fixed_poses(
        hole, cells, poses, grid=grid, time_limit=120.0, integer_coords=False
    )
    n += 1
    if st == "FEASIBLE":
        st, _ = solve_fixed_poses(
            hole, cells, poses, grid=grid, time_limit=60.0, integer_coords=True
        )
        n += 1
    return st, n


def _refine_triple_recursive(  # noqa: PLR0911
    hole: tuple[int, int],
    cells: tuple[Cell, ...],
    poses: tuple[Pose, ...],
    grid: int,
    level: int,
) -> tuple[str, int]:
    """Recursively verify a pose triple.
    level 0: COARSE3 poses (grid=128) -> splits widest band into THIRD_BANDS
    level 1: THIRD_BANDS poses (grid=128) -> escalates time limit on UNKNOWN,
             and only splits to REFINE_BANDS (grid=512) if actually FEASIBLE.
    level 2: REFINE_BANDS poses (grid=512) -> full escalation.
    """
    if level == 0:
        st, _ = solve_fixed_poses(
            hole, cells, poses, grid=grid, time_limit=1.5, integer_coords=False
        )
        solves = 1
        if st == "INFEASIBLE":
            return "INFEASIBLE", solves
        splittable = [k for k in range(3) if len(_children_third(poses[k])) > 1]
        if splittable:
            k = max(splittable, key=lambda i: poses[i][0][1] - poses[i][0][0])
            for cp in _children_third(poses[k]):
                nxt = list(poses)
                nxt[k] = cp
                # Skip symmetric duplicates when adjacent cells match and both are already split
                next_lvl = 0 if any(len(_children_third(p)) > 1 for p in nxt) else 1
                sub_st, sub_n = _refine_triple_recursive(
                    hole, cells, tuple(nxt), grid=grid, level=next_lvl
                )
                solves += sub_n
                if sub_st != "INFEASIBLE":
                    return sub_st, solves
            return "INFEASIBLE", solves
        level = 1

    solves = 0
    if level == 1:
        st, _ = solve_fixed_poses(
            hole, cells, poses, grid=grid, time_limit=25.0, integer_coords=False
        )
        solves += 1
        if st == "INFEASIBLE":
            return "INFEASIBLE", solves
        if st != "FEASIBLE":
            # UNKNOWN: give HiGHS generous time at grid=128 before ever considering refinement
            st, _ = solve_fixed_poses(
                hole, cells, poses, grid=grid, time_limit=120.0, integer_coords=False
            )
            solves += 1
            if st == "INFEASIBLE":
                return "INFEASIBLE", solves
        if st == "FEASIBLE":
            # Try grid=512 continuous, then integer_coords before splitting to REFINE_BANDS
            st2, _ = solve_fixed_poses(
                hole, cells, poses, grid=512, time_limit=30.0, integer_coords=False
            )
            solves += 1
            if st2 == "INFEASIBLE":
                return "INFEASIBLE", solves
            if st2 == "FEASIBLE":
                st3, _ = solve_fixed_poses(
                    hole, cells, poses, grid=512, time_limit=30.0, integer_coords=True
                )
                solves += 1
                if st3 == "INFEASIBLE":
                    return "INFEASIBLE", solves
        # Still not INFEASIBLE: refine into REFINE_BANDS at grid=512
        splittable_r = [k for k in range(3) if len(_children_refine(poses[k])) > 1]
        if splittable_r:
            k = max(splittable_r, key=lambda i: poses[i][0][1] - poses[i][0][0])
            for cp in _children_refine(poses[k]):
                nxt = list(poses)
                nxt[k] = cp
                next_lvl = 1 if any(len(_children_refine(p)) > 1 for p in nxt) else 2
                sub_st, sub_n = _refine_triple_recursive(
                    hole, cells, tuple(nxt), grid=512, level=next_lvl
                )
                solves += sub_n
                if sub_st != "INFEASIBLE":
                    return sub_st, solves
            return "INFEASIBLE", solves

    # Level 2 leaf: escalate fully at grid=512
    st_f, n_f = _solve_fixed_with_escalation(hole, cells, poses, grid=512, time_limit=30.0)
    solves += n_f
    return st_f, solves


def solve_leaf_task(  # noqa: PLR0911
    item: tuple[int, tuple[int, int], tuple[Cell, ...], str, tuple[int, ...]],
) -> dict[str, Any]:
    """Clean-room HiGHS verification of one proof leaf across all 4 modes."""
    idx, hole, cells, mode, key = item
    t_wall0 = time.perf_counter()
    t_cpu0 = time.process_time()

    if mode == "pair":
        p0 = REFINE_POSES[key[0]]
        p1 = REFINE_POSES[key[1]]
        n_sub = 0
        for p2 in THIRD_POSES:
            st, n_s = _solve_fixed_with_escalation(
                hole, cells, (p0, p1, p2), grid=512, time_limit=25.0
            )
            n_sub += n_s
            if st != "INFEASIBLE":
                return {
                    "index": idx,
                    "mode": mode,
                    "hole": list(hole),
                    "key": list(key),
                    "status": st,
                    "method": "pose_split_tile2",
                    "subproblems": n_sub,
                    "wall_seconds": round(time.perf_counter() - t_wall0, 4),
                    "cpu_seconds": round(time.process_time() - t_cpu0, 4),
                }
        return {
            "index": idx,
            "mode": mode,
            "hole": list(hole),
            "key": list(key),
            "status": "INFEASIBLE",
            "method": "pose_split_tile2",
            "subproblems": n_sub,
            "wall_seconds": round(time.perf_counter() - t_wall0, 4),
            "cpu_seconds": round(time.process_time() - t_cpu0, 4),
        }

    if mode == "group":
        assert cells[0] == cells[1], f"Expected symmetric first pair in group leaf {idx}"
        g0, g1 = key
        p0_merged = [(THIRD_BANDS[g0], -1), (THIRD_BANDS[g0], 1)]
        p1_merged = [(THIRD_BANDS[g1], -1), (THIRD_BANDS[g1], 1)]
        n_sub = 0
        n_refined = 0
        for i0, mp0 in enumerate(p0_merged):
            for i1, mp1 in enumerate(p1_merged):
                if g0 == g1 and i1 < i0:
                    continue
                for p2 in THIRD_POSES:
                    n_sub += 1
                    st, _ = solve_fixed_poses(
                        hole,
                        cells,
                        (mp0, mp1, p2),
                        grid=512,
                        time_limit=1.5,
                        integer_coords=False,
                    )
                    if st == "INFEASIBLE":
                        continue
                    # Refine mp0 and mp1 into their exact constituent REFINE_POSES
                    r0s = [a for a in GROUPS[g0] if REFINE_POSES[a][1] == mp0[1]]
                    r1s = [b for b in GROUPS[g1] if REFINE_POSES[b][1] == mp1[1]]
                    for a in r0s:
                        for b in r1s:
                            if g0 == g1 and b < a:
                                continue
                            n_refined += 1
                            st2, n_s = _solve_fixed_with_escalation(
                                hole,
                                cells,
                                (REFINE_POSES[a], REFINE_POSES[b], p2),
                                grid=512,
                                time_limit=25.0,
                            )
                            n_sub += n_s
                            if st2 != "INFEASIBLE":
                                return {
                                    "index": idx,
                                    "mode": mode,
                                    "hole": list(hole),
                                    "key": list(key),
                                    "status": st2,
                                    "method": "merged_group_then_refine",
                                    "subproblems": n_sub,
                                    "refined_children": n_refined,
                                    "wall_seconds": round(time.perf_counter() - t_wall0, 4),
                                    "cpu_seconds": round(time.process_time() - t_cpu0, 4),
                                }
        return {
            "index": idx,
            "mode": mode,
            "hole": list(hole),
            "key": list(key),
            "status": "INFEASIBLE",
            "method": "merged_group_then_refine",
            "subproblems": n_sub,
            "refined_children": n_refined,
            "wall_seconds": round(time.perf_counter() - t_wall0, 4),
            "cpu_seconds": round(time.process_time() - t_cpu0, 4),
        }

    # Remaining modes: base and strong
    if mode == "base":
        st0, _ = solve_direct_base(hole, cells, time_limit=5.0)
        if st0 == "INFEASIBLE":
            return {
                "index": idx,
                "mode": mode,
                "hole": list(hole),
                "key": list(key),
                "status": "INFEASIBLE",
                "method": "direct_milp",
                "subproblems": 1,
                "wall_seconds": round(time.perf_counter() - t_wall0, 4),
                "cpu_seconds": round(time.process_time() - t_cpu0, 4),
            }

    # Hierarchical COARSE3 -> THIRD_EDGES -> REFINE_POSES split
    n_sub = 1 if mode == "base" else 0
    for i0, p0 in enumerate(COARSE3_POSES):
        for i1, p1 in enumerate(COARSE3_POSES):
            if cells[0] == cells[1] and i1 < i0:
                continue
            for i2, p2 in enumerate(COARSE3_POSES):
                if cells[1] == cells[2] and i2 < i1:
                    continue
                if cells[0] == cells[2] and i2 < i0:
                    continue
                st_r, n_r = _refine_triple_recursive(
                    hole, cells, (p0, p1, p2), grid=128, level=0
                )
                n_sub += n_r
                if st_r != "INFEASIBLE":
                    return {
                        "index": idx,
                        "mode": mode,
                        "hole": list(hole),
                        "key": list(key),
                        "status": st_r,
                        "method": "hierarchical_pose_split",
                        "subproblems": n_sub,
                        "wall_seconds": round(time.perf_counter() - t_wall0, 4),
                        "cpu_seconds": round(time.process_time() - t_cpu0, 4),
                    }
    return {
        "index": idx,
        "mode": mode,
        "hole": list(hole),
        "key": list(key),
        "status": "INFEASIBLE",
        "method": "hierarchical_pose_split",
        "subproblems": n_sub,
        "wall_seconds": round(time.perf_counter() - t_wall0, 4),
        "cpu_seconds": round(time.process_time() - t_cpu0, 4),
    }


# ============================================================================
# Custody checks & negative/positive/mutant controls
# ============================================================================

def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def verify_source_custody(source_dir: Path) -> dict[str, Any]:
    commit = subprocess.check_output(
        ["git", "-C", str(source_dir), "rev-parse", "HEAD"], text=True
    ).strip()
    if commit != EXPECTED_COMMIT:
        raise RuntimeError(f"Commit mismatch: got {commit}, expected {EXPECTED_COMMIT}")
    sums_path = source_dir / "SHA256SUMS"
    checked = 0
    mismatches: list[str] = []
    file_digests: dict[str, str] = {}
    for raw_line in sums_path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line:
            continue
        expected_h, rel = line.split(None, 1)
        rel = rel.lstrip("*")
        actual_h = sha256_file(source_dir / rel)
        file_digests[rel] = actual_h
        checked += 1
        if actual_h != expected_h:
            mismatches.append(rel)
    if mismatches or checked != 16:
        raise RuntimeError(
            f"SHA256SUMS check failed: checked={checked}, mismatches={mismatches}"
        )
    return {
        "commit": commit,
        "sha256sums_checked": checked,
        "sha256sums_mismatches": 0,
        "verified_jsonl_sha256": file_digests["n18_fifteen_verified.jsonl"],
    }


def unpack_verified_leaves(
    source_dir: Path,
) -> list[tuple[tuple[int, int], tuple[Cell, ...], str, tuple[int, ...]]]:
    leaves = []
    text = (source_dir / "n18_fifteen_verified.jsonl").read_text(encoding="utf-8")
    for line in text.splitlines():
        r = json.loads(line)
        assert r["status"] == "INFEASIBLE"
        hole = (int(r["hole"][0]), int(r["hole"][1]))
        cells = tuple(
            ((int(c[0][0]), int(c[0][1])), (int(c[1][0]), int(c[1][1]))) for c in r["cells"]
        )
        mode = str(r["mode"])
        key = tuple(int(k) for k in r["key"])
        leaves.append((hole, cells, mode, key))
    assert len(leaves) == 574
    return leaves


def run_controls(source_dir: Path, all_leaves: list[Any]) -> dict[str, Any]:
    g_pose: Pose = ((Fraction(".16"), Fraction(".24")), 1)
    s_pose: Pose = ((Fraction(".24"), Fraction(".32")), 1)
    controls: dict[str, Any] = {}

    # N1: 14-flat + 4-tilted at L = 4.82288 (Gustafsson band) -> FEASIBLE
    st, dt = solve_fixed_poses(
        hole=(1, 1),
        cells=(((0, 2), (0, 3)), ((0, 2), (0, 3)), ((0, 2), (0, 3)), ((0, 2), (0, 3))),
        poses=(g_pose, g_pose, g_pose, g_pose),
        grid=128,
        side_l=SIDE_L,
        use_shared_lines=False,
        use_pair_support=True,
        use_core_between_tilted=True,
        time_limit=30.0,
        integer_coords=True,
        drop_holes={(1, 1), (1, 2)},
    )
    assert st == "FEASIBLE", f"N1 failed: {st}"
    controls["N1_14flat_4tilted_at_4p82288"] = {
        "status": st,
        "expected": "FEASIBLE",
        "passed": True,
        "seconds": round(dt, 4),
    }

    # N2: 15-flat + 3-tilted (CXX) at exact verified witness side 243853/50000 -> FEASIBLE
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
    assert st == "FEASIBLE", f"N2 failed: {st}"
    controls["N2_15flat_3tilted_at_4p87706_CXX"] = {
        "status": st,
        "expected": "FEASIBLE",
        "passed": True,
        "seconds": round(dt, 4),
    }

    # N3: 15-flat + 3-tilted (XXX) at L = 4.92 -> FEASIBLE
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
    assert st == "FEASIBLE", f"N3 failed: {st}"
    controls["N3_15flat_3tilted_at_4p92_XXX"] = {
        "status": st,
        "expected": "FEASIBLE",
        "passed": True,
        "seconds": round(dt, 4),
    }

    # N4: 15-flat + 2-tilted (XX) at L = 4.82288 -> FEASIBLE
    st, dt = solve_fixed_poses(
        hole=(1, 1),
        cells=(((0, 2), (0, 2)), ((0, 2), (0, 2))),
        poses=(g_pose, g_pose),
        grid=128,
        side_l=SIDE_L,
        use_shared_lines=True,
        use_pair_support=True,
        use_core_between_tilted=True,
        time_limit=30.0,
        integer_coords=True,
    )
    assert st == "FEASIBLE", f"N4 failed: {st}"
    controls["N4_15flat_2tilted_at_4p82288"] = {
        "status": st,
        "expected": "FEASIBLE",
        "passed": True,
        "seconds": round(dt, 4),
    }

    # M1 (mutant perturbation control — weakened separation threshold):
    # Take genuine INFEASIBLE pair leaf (first pair leaf, tile 2 = pose 6 [0.24, 0.32] +1),
    # confirm INFEASIBLE normally, then weaken all separation RHS by 10% (grid*100) -> FEASIBLE.
    first_pair = next(leaf for leaf in all_leaves if leaf[2] == "pair")
    p_hole, p_cells, _, p_key = first_pair
    p0, p1 = REFINE_POSES[p_key[0]], REFINE_POSES[p_key[1]]
    p2 = THIRD_POSES[6]
    st_clean, dt_clean = solve_fixed_poses(
        p_hole, p_cells, (p0, p1, p2), grid=512, time_limit=20.0, integer_coords=False
    )
    st_mut, dt_mut = solve_fixed_poses(
        p_hole,
        p_cells,
        (p0, p1, p2),
        grid=512,
        time_limit=20.0,
        integer_coords=False,
        rhs_shift=512 * 100,
    )
    assert st_clean == "INFEASIBLE", st_clean
    assert st_mut == "FEASIBLE", st_mut
    controls["M1_mutant_rhs_weakened_on_pair_leaf"] = {
        "clean_status": st_clean,
        "mutant_status": st_mut,
        "expected": "INFEASIBLE -> FEASIBLE",
        "passed": True,
        "seconds": round(dt_clean + dt_mut, 4),
    }

    # M2 (mutant perturbation control — enlarged side on same pair leaf):
    st_big, dt_big = solve_fixed_poses(
        p_hole,
        p_cells,
        (p0, p1, p2),
        grid=512,
        side_l=Fraction("4.95"),
        time_limit=20.0,
        integer_coords=True,
    )
    assert st_big == "FEASIBLE", f"M2 failed: {st_big}"
    controls["M2_mutant_enlarged_side_4p95_on_pair_leaf"] = {
        "status": st_big,
        "expected": "FEASIBLE",
        "passed": True,
        "seconds": round(dt_big, 4),
    }

    # Also cross-check Gustafsson witness angle lies in N1 band
    wide_path = source_dir / "n18-14flat-wide-exact.json"
    if wide_path.exists():
        data = json.loads(wide_path.read_text(encoding="utf-8"))
        s7 = math.sqrt(7.0)

        def val(pair: list[str]) -> float:
            a_n, a_d = ([*pair[0].split("/"), "1"])[:2]
            b_n, b_d = ([*pair[1].split("/"), "1"])[:2]
            return int(a_n) / int(a_d) + (int(b_n) / int(b_d)) * s7

        u_true = math.tan(math.atan2(val(data["sin"]), val(data["cos"])) / 2.0)
        assert 0.16 <= u_true <= 0.24
        controls["P1_gustafsson_exact_u_in_band"] = {
            "u_tan_half_theta": round(u_true, 6),
            "in_band_016_024": True,
            "passed": True,
        }

    return controls


def main() -> None:
    if not __debug__:
        raise SystemExit("Run without -O (assertions must be enabled).")

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-dir", type=Path, default=DEFAULT_SOURCE_DIR)
    parser.add_argument("--work-dir", type=Path, default=DEFAULT_WORK_DIR)
    parser.add_argument("--workers", type=int, default=6)
    parser.add_argument("--resume", action="store_true")
    args = parser.parse_args()

    t_wall0 = time.perf_counter()
    t_parent_cpu0 = time.process_time()

    custody = verify_source_custody(args.source_dir)
    all_leaves = unpack_verified_leaves(args.source_dir)
    mode_totals = dict(Counter(leaf[2] for leaf in all_leaves))
    assert mode_totals == {"base": 147, "strong": 7, "group": 126, "pair": 294}, mode_totals

    sys.stdout.write(f"Custody OK: {json.dumps(custody)}\n")
    sys.stdout.write("Running 4 FEASIBLE + 2 mutant controls...\n")
    sys.stdout.flush()
    t_ctrl0 = time.perf_counter()
    controls = run_controls(args.source_dir, all_leaves)
    t_ctrl_wall = time.perf_counter() - t_ctrl0
    sys.stdout.write(
        f"Controls PASSED in {t_ctrl_wall:.2f}s: {json.dumps(controls, indent=2)}\n"
    )
    sys.stdout.flush()

    args.work_dir.mkdir(parents=True, exist_ok=True)
    ckpt_path = args.work_dir / "checkpoint-574.jsonl"
    done_by_idx: dict[int, dict[str, Any]] = {}
    if args.resume and ckpt_path.exists():
        for line in ckpt_path.read_text(encoding="utf-8").splitlines():
            if line.strip():
                rec = json.loads(line)
                if rec.get("status") == "INFEASIBLE":
                    done_by_idx[int(rec["index"])] = rec
        sys.stdout.write(f"Resumed {len(done_by_idx)} already-verified INFEASIBLE leaves.\n")
        sys.stdout.flush()
    elif ckpt_path.exists():
        ckpt_path.unlink()

    # Order tasks LPT-style (strong, base, group, pair) for minimal tail latency
    mode_prio = {"strong": 0, "base": 1, "group": 2, "pair": 3}
    pending = [
        (i, *leaf)
        for i, leaf in enumerate(all_leaves)
        if i not in done_by_idx
    ]
    pending.sort(key=lambda t: (mode_prio[t[3]], t[0]))

    sys.stdout.write(
        f"Launching full clean-room HiGHS MILP replay on {len(pending)}/{len(all_leaves)} "
        f"leaves with {args.workers} workers...\n"
    )
    sys.stdout.flush()

    t_solve0 = time.perf_counter()
    counts: Counter[str] = Counter(r["status"] for r in done_by_idx.values())
    with (
        ckpt_path.open("a", encoding="utf-8") as ckpt_f,
        ProcessPoolExecutor(max_workers=args.workers) as pool,
    ):
        futs = [pool.submit(solve_leaf_task, t) for t in pending]
        for fut in as_completed(futs):
            r = fut.result()
            done_by_idx[r["index"]] = r
            counts[r["status"]] += 1
            ckpt_f.write(json.dumps(r, separators=(",", ":")) + "\n")
            ckpt_f.flush()
            n_done = len(done_by_idx)
            if (
                n_done % 10 == 0
                or n_done == len(all_leaves)
                or r["mode"] == "strong"
                or r["status"] != "INFEASIBLE"
            ):
                sys.stdout.write(
                    f"Progress: {n_done}/{len(all_leaves)} {dict(counts)} "
                    f"last=({r['index']},{r['mode']},{r['status']},"
                    f"{r['wall_seconds']}s,sub={r['subproblems']}) "
                    f"wall={time.perf_counter() - t_solve0:.1f}s\n"
                )
                sys.stdout.flush()

    results = [done_by_idx[i] for i in range(len(all_leaves))]
    solve_wall = time.perf_counter() - t_solve0
    total_wall = time.perf_counter() - t_wall0
    parent_cpu = time.process_time() - t_parent_cpu0
    ru_self = resource.getrusage(resource.RUSAGE_SELF)
    ru_child = resource.getrusage(resource.RUSAGE_CHILDREN)
    child_cpu = (ru_child.ru_utime + ru_child.ru_stime)
    # macOS ru_maxrss is in bytes
    peak_rss_self_mib = ru_self.ru_maxrss / (1024 * 1024)
    peak_rss_child_mib = ru_child.ru_maxrss / (1024 * 1024)

    by_mode: dict[str, dict[str, Any]] = {}
    for mode in ("base", "strong", "group", "pair"):
        sub = [r for r in results if r["mode"] == mode]
        ws = sorted(r["wall_seconds"] for r in sub)
        cs = sorted(r["cpu_seconds"] for r in sub)
        by_mode[mode] = {
            "total_in_proof": len(sub),
            "statuses": dict(Counter(r["status"] for r in sub)),
            "methods": dict(Counter(r["method"] for r in sub)),
            "total_subproblems": sum(r["subproblems"] for r in sub),
            "sum_wall_seconds": round(sum(ws), 3),
            "sum_cpu_seconds": round(sum(cs), 3),
            "median_wall_seconds": round(ws[len(ws) // 2], 3),
            "max_wall_seconds": round(ws[-1], 3),
        }

    # Deterministic roster digest of all 574 verified leaves
    roster_hasher = hashlib.sha256()
    for r in results:
        roster_hasher.update(
            f"{r['index']}:{r['mode']}:{r['hole']}:{r['key']}:{r['status']}\n".encode()
        )

    all_infeasible = (
        len(results) == 574
        and counts.get("INFEASIBLE", 0) == 574
        and counts.get("FEASIBLE", 0) == 0
        and sum(v for k, v in counts.items() if k != "INFEASIBLE") == 0
    )

    receipt = {
        "schema": "n18-1131-full-574-highs-replay-v1",
        "issue": 1131,
        "theorem_id": "T-358",
        "bead": "think-5of4",
        "claim": (
            "Every packing of 18 unit squares with disjoint interiors in side "
            "L = 60286/12500 = 4.82288 has at least 4 squares not parallel to the container."
        ),
        "python_version": sys.version.split()[0],
        "numpy_version": np.__version__,
        "scipy_version": __import__("scipy").__version__,
        "upstream_code_imported": False,
        "workers": args.workers,
        "custody": custody,
        "total_in_proof": len(all_leaves),
        "total_verified": len(results),
        "status_counts": dict(counts),
        "all_574_infeasible": all_infeasible,
        "f1_closed": all_infeasible,
        "recommended_epistemic_rung": "V3/C3" if all_infeasible else "INCOMPLETE",
        "timings": {
            "controls_wall_seconds": round(t_ctrl_wall, 3),
            "solve_wall_seconds": round(solve_wall, 3),
            "total_wall_seconds": round(total_wall, 3),
            "sum_leaf_wall_seconds": round(sum(r["wall_seconds"] for r in results), 3),
            "sum_leaf_cpu_seconds": round(sum(r["cpu_seconds"] for r in results), 3),
            "parent_cpu_seconds": round(parent_cpu, 3),
            "rusage_children_cpu_seconds": round(child_cpu, 3),
            "total_cpu_seconds": round(parent_cpu + child_cpu, 3),
        },
        "memory": {
            "peak_rss_parent_mib": round(peak_rss_self_mib, 2),
            "peak_rss_worker_max_mib": round(peak_rss_child_mib, 2),
            "peak_rss_max_mib": round(max(peak_rss_self_mib, peak_rss_child_mib), 2),
        },
        "by_mode": by_mode,
        "controls": controls,
        "leaf_roster_sha256": roster_hasher.hexdigest(),
        "leaves": results,
    }

    out_path = args.work_dir / "full-574-highs-receipt.json"
    out_path.write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    sys.stdout.write(
        "FINAL SUMMARY:\n"
        + json.dumps({k: v for k, v in receipt.items() if k != "leaves"}, indent=2)
        + "\n"
    )
    if not all_infeasible:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
