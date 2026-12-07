"""Clean-room continuous-coordinate MILP (HiGHS) verifier for #1133 + negative controls."""

from __future__ import annotations

import argparse
import json
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from fractions import Fraction
from itertools import combinations, product
from pathlib import Path
from typing import Any, cast

import numpy as np
from scipy.optimize import Bounds, LinearConstraint, milp
from scipy.sparse import csc_matrix

EDGE = Fraction("0.99999")
HALF = Fraction(1, 2)
BOX_RADIUS = Fraction("0.20")
MAX_U = Fraction("0.41422")
DEFAULT_SIDE = Fraction("4.82287")
USED_MARKS = tuple(
    (i, j) for i, j in product(range(4), repeat=2) if (i, j) not in {(1, 1), (1, 2)}
)
ANCHORS: dict[str, tuple[Fraction, Fraction]] = {
    "A": (Fraction("1.31"), Fraction("1.39")),
    "B": (Fraction("2.13"), Fraction("1.96")),
    "C": (Fraction("1.69"), Fraction("2.86")),
    "D": (Fraction("2.46"), Fraction("3.51")),
}

type FloatBox = tuple[tuple[float, float], tuple[float, float]]
type FracBox = tuple[tuple[Fraction, Fraction], tuple[Fraction, Fraction]]


def direction(u: Fraction) -> tuple[Fraction, Fraction]:
    """Return exact (cos theta, sin theta) for u = tan(theta / 2)."""
    denom = 1 + u * u
    return (1 - u * u) / denom, (2 * u) / denom


def arc_triangle(lo: Fraction, hi: Fraction) -> tuple[tuple[Fraction, Fraction], ...]:
    """Return the two arc endpoints and their tangent intersection enclosing [lo, hi]."""
    x1, y1 = direction(lo)
    x2, y2 = direction(hi)
    det = x1 * y2 - y1 * x2
    return ((x1, y1), (x2, y2), ((y2 - y1) / det, (x1 - x2) / det))


def make_bands(lo: Fraction, hi: Fraction, step: Fraction) -> list[tuple[Fraction, Fraction]]:
    """Partition [lo, hi] into sub-intervals of width at most step."""
    out: list[tuple[Fraction, Fraction]] = []
    cur = lo
    while cur < hi:
        nxt = min(cur + step, hi)
        out.append((cur, nxt))
        cur = nxt
    return out


def flat_bounds(side: Fraction, mark: tuple[int, int]) -> FracBox:
    """Exact center bounds for a marked axis-parallel tile."""
    ticks = tuple(EDGE + i * (side - 2 * EDGE) / 3 for i in range(4))
    res: list[tuple[Fraction, Fraction]] = []
    for axis in (0, 1):
        k = mark[axis]
        same_line = [m[axis] for m in USED_MARKS if m[1 - axis] == mark[1 - axis]]
        left_n = sum(1 for v in same_line if v < k)
        right_n = sum(1 for v in same_line if v > k)
        lo = max(ticks[k] - HALF, HALF + left_n)
        hi = min(ticks[k] + HALF, side - HALF - right_n)
        res.append((lo, hi))
    return (res[0], res[1])


def clip_poly(
    poly: tuple[tuple[Fraction, Fraction], ...],
    nx: Fraction,
    ny: Fraction,
    rhs: Fraction,
) -> tuple[tuple[Fraction, Fraction], ...]:
    """Intersect convex polygon with closed half-plane nx*x + ny*y <= rhs."""
    if not poly:
        return ()
    out: list[tuple[Fraction, Fraction]] = []
    prev = poly[-1]
    prev_v = nx * prev[0] + ny * prev[1] - rhs
    for curr in poly:
        curr_v = nx * curr[0] + ny * curr[1] - rhs
        if (prev_v < 0 < curr_v) or (curr_v < 0 < prev_v):
            t = prev_v / (prev_v - curr_v)
            out.append((prev[0] + t * (curr[0] - prev[0]), prev[1] + t * (curr[1] - prev[1])))
        if curr_v <= 0:
            out.append(curr)
        prev, prev_v = curr, curr_v
    return tuple(dict.fromkeys(out))


def survivor_boxes(
    box: FracBox,
    rects: list[tuple[Fraction, Fraction, Fraction, Fraction]],
    u_lo: Fraction,
    u_hi: Fraction,
) -> list[FracBox]:
    """Outer bounding rectangles of centers where the inscribed core avoids forced rects."""
    u_mid = (u_lo + u_hi) / 2
    c, s = direction(u_mid)
    axes = ((c, s), (-s, c))
    r = HALF / (1 + (u_hi - u_lo))
    (x0, x1), (y0, y1) = box
    polys: list[tuple[tuple[Fraction, Fraction], ...]] = [
        ((x0, y0), (x1, y0), (x1, y1), (x0, y1))
    ]
    for rx0, rx1, ry0, ry1 in rects:
        rc = ((rx0, ry0), (rx1, ry0), (rx1, ry1), (rx0, ry1))
        forb: list[tuple[Fraction, Fraction, Fraction]] = []
        for ax, ay in ((Fraction(1), Fraction(0)), (Fraction(0), Fraction(1)), *axes):
            rad = r * (abs(ax * c + ay * s) + abs(-ax * s + ay * c))
            vals = [ax * px + ay * py for px, py in rc]
            forb.append((ax, ay, max(vals) + rad))
            forb.append((-ax, -ay, -min(vals) + rad))
        nxt: list[tuple[tuple[Fraction, Fraction], ...]] = []
        for poly in polys:
            rem = poly
            for nx, ny, h in forb:
                safe = clip_poly(rem, -nx, -ny, -h)
                if safe:
                    nxt.append(safe)
                rem = clip_poly(rem, nx, ny, h)
                if not rem:
                    break
        polys = nxt
        if not polys:
            break
    out: set[FracBox] = set()
    for poly in polys:
        xs = [p[0] for p in poly]
        ys = [p[1] for p in poly]
        out.add(((min(xs), max(xs)), (min(ys), max(ys))))
    return sorted(out)


def min_relative_support(
    band_a: tuple[Fraction, Fraction],
    band_b: tuple[Fraction, Fraction],
) -> float:
    """Lower bound on (1 + |cos(th_a - th_b)| + |sin(th_a - th_b)|) / 2 over bands."""
    a, b = -band_a[1], -band_a[0]
    c, d = -band_b[1], -band_b[0]
    u_lo = (a - d) / (1 + a * d)
    u_hi = (b - c) / (1 + b * c)
    pts = [u_lo, u_hi] + [Fraction(k) for k in (-1, 0, 1) if u_lo <= k <= u_hi]
    width = min(abs(direction(u)[0]) + abs(direction(u)[1]) for u in pts)
    return float((1 + width) * HALF)


class MilpBuilder:
    """Sparse MILP builder for scipy.optimize.milp (HiGHS)."""

    def __init__(self) -> None:
        self.lb: list[float] = []
        self.ub: list[float] = []
        self.integrality: list[int] = []
        self.rows: list[int] = []
        self.cols: list[int] = []
        self.vals: list[float] = []
        self.con_lb: list[float] = []
        self.con_ub: list[float] = []

    def add_var(self, lb: float, ub: float, *, binary: bool = False) -> int:
        idx = len(self.lb)
        self.lb.append(lb)
        self.ub.append(ub)
        self.integrality.append(1 if binary else 0)
        return idx

    def add_con(
        self,
        terms: list[tuple[int, float]],
        lb: float = -np.inf,
        ub: float = np.inf,
    ) -> None:
        r = len(self.con_lb)
        for col, coef in terms:
            if coef != 0.0:
                self.rows.append(r)
                self.cols.append(col)
                self.vals.append(coef)
        self.con_lb.append(lb)
        self.con_ub.append(ub)

    def add_disjunction(
        self,
        clauses: list[tuple[list[tuple[int, float]], float, float]],
        gate_var: int | None = None,
    ) -> None:
        """Enforce OR_k (expr_k >= rhs_k) when gate_var == 1 (or unconditionally if None)."""
        if not clauses:
            if gate_var is not None:
                self.add_con([(gate_var, 1.0)], ub=0.0)
            else:
                self.add_con([], lb=1.0, ub=0.0)
            return
        if len(clauses) == 1:
            terms, rhs, min_lhs = clauses[0]
            if gate_var is None:
                self.add_con(terms, lb=rhs)
            else:
                big_m = max(0.0, rhs - min_lhs)
                if big_m > 0.0:
                    self.add_con([*terms, (gate_var, -big_m)], lb=rhs - big_m)
            return
        z_vars: list[int] = []
        for terms, rhs, min_lhs in clauses:
            z = self.add_var(0.0, 1.0, binary=True)
            z_vars.append(z)
            big_m = max(0.0, rhs - min_lhs)
            if big_m > 0.0:
                self.add_con([*terms, (z, -big_m)], lb=rhs - big_m)
        if gate_var is None:
            self.add_con([(z, 1.0) for z in z_vars], lb=1.0)
        else:
            self.add_con([(z, 1.0) for z in z_vars] + [(gate_var, -1.0)], lb=0.0)

    def solve(self, time_limit: float) -> tuple[int, str]:
        n_vars = len(self.lb)
        n_cons = len(self.con_lb)
        c = np.zeros(n_vars, dtype=float)
        mat = csc_matrix((self.vals, (self.rows, self.cols)), shape=(n_cons, n_vars))
        var_bounds = Bounds(
            cast(Any, np.array(self.lb, dtype=float)),
            cast(Any, np.array(self.ub, dtype=float)),
        )
        lin_cons = LinearConstraint(
            mat,
            cast(Any, np.array(self.con_lb, dtype=float)),
            cast(Any, np.array(self.con_ub, dtype=float)),
        )
        res = milp(
            c=c,
            integrality=np.array(self.integrality, dtype=int),
            bounds=var_bounds,
            constraints=lin_cons,
            options={"time_limit": time_limit, "disp": False},
        )
        return int(res.status), str(res.message)


def add_pair_axes(
    mb: MilpBuilder,
    pair_i: tuple[tuple[int, int], FloatBox],
    pair_j: tuple[tuple[int, int], FloatBox],
    axes: list[tuple[float, float, float]],
    *,
    eps: float,
    gate_var: int | None = None,
) -> None:
    """Enforce OR_{(nx, ny, gap)} (nx*(x_i - x_j) + ny*(y_i - y_j) >= gap - eps)."""
    xi, bi = pair_i
    xj, bj = pair_j
    clauses: list[tuple[list[tuple[int, float]], float, float]] = []
    for nx, ny, gap in axes:
        rhs = gap - eps
        lo_x = min(nx * (bi[0][0] - bj[0][1]), nx * (bi[0][1] - bj[0][0]))
        hi_x = max(nx * (bi[0][0] - bj[0][1]), nx * (bi[0][1] - bj[0][0]))
        lo_y = min(ny * (bi[1][0] - bj[1][1]), ny * (bi[1][1] - bj[1][0]))
        hi_y = max(ny * (bi[1][0] - bj[1][1]), ny * (bi[1][1] - bj[1][0]))
        lo = lo_x + lo_y
        hi = hi_x + hi_y
        if lo >= rhs:
            return
        if hi < rhs:
            continue
        terms = [(xi[0], nx), (xj[0], -nx), (xi[1], ny), (xj[1], -ny)]
        clauses.append((terms, rhs, lo))
    mb.add_disjunction(clauses, gate_var=gate_var)


type TileCorePack = tuple[
    tuple[int, int],
    FloatBox,
    list[tuple[tuple[Fraction, Fraction], int]],
    list[tuple[float, float, float]],
]


def _add_pairwise_core_axes(
    mb: MilpBuilder,
    pair1: TileCorePack,
    pair2: TileCorePack,
    *,
    eps: float,
) -> None:
    """Enforce inscribed-core SAT separation between every pair of angle bands of two tiles."""
    v1, b1, bands1, cores1 = pair1
    v2, b2, bands2, cores2 = pair2
    for idx1, (_, z1) in enumerate(bands1):
        c1, s1, r1 = cores1[idx1]
        for idx2, (_, z2) in enumerate(bands2):
            c2, s2, r2 = cores2[idx2]
            c_axes: list[tuple[float, float, float]] = []
            for nx, ny in ((c1, s1), (-s1, c1), (c2, s2), (-s2, c2)):
                g1 = r1 * (abs(c1 * nx + s1 * ny) + abs(-s1 * nx + c1 * ny))
                g2 = r2 * (abs(c2 * nx + s2 * ny) + abs(-s2 * nx + c2 * ny))
                c_axes.append((nx, ny, g1 + g2))
                c_axes.append((-nx, -ny, g1 + g2))
            clauses_c: list[tuple[list[tuple[int, float]], float, float]] = []
            trivial = False
            for nx, ny, g in c_axes:
                rhs = g - eps
                lo = min(nx * (b1[0][0] - b2[0][1]), nx * (b1[0][1] - b2[0][0])) + min(
                    ny * (b1[1][0] - b2[1][1]), ny * (b1[1][1] - b2[1][0])
                )
                hi = max(nx * (b1[0][0] - b2[0][1]), nx * (b1[0][1] - b2[0][0])) + max(
                    ny * (b1[1][0] - b2[1][1]), ny * (b1[1][1] - b2[1][0])
                )
                if lo >= rhs:
                    trivial = True
                    break
                if hi < rhs:
                    continue
                terms_c = [(v1[0], nx), (v2[0], -nx), (v1[1], ny), (v2[1], -ny)]
                clauses_c.append((terms_c, rhs, lo))
            if trivial:
                continue
            if not clauses_c:
                mb.add_con([(z1, 1.0), (z2, 1.0)], ub=1.0)
            else:
                p_var = mb.add_var(0.0, 1.0, binary=True)
                mb.add_con([(p_var, 1.0), (z1, -1.0), (z2, -1.0)], lb=-1.0)
                mb.add_disjunction(clauses_c, gate_var=p_var)


def solve_instance(
    name: str,
    active_tilts: str,
    *,
    side: Fraction = DEFAULT_SIDE,
    step: Fraction = Fraction("0.02"),
    angle_ranges: dict[str, tuple[Fraction, Fraction]] | None = None,
    bc_transverse: bool = True,
    pairwise_cores: bool = False,
    eps: float = 1e-5,
    time_limit: float = 90.0,
) -> dict[str, Any]:
    """Build and solve the clean-room continuous MILP relaxation with HiGHS."""
    t0 = time.perf_counter()
    ticks = tuple(EDGE + i * (side - 2 * EDGE) / 3 for i in range(4))
    mb = MilpBuilder()

    # 1. Flat square continuous centers and forced rectangles.
    flat_vars: dict[tuple[int, int], tuple[int, int]] = {}
    flat_bnds: dict[tuple[int, int], FloatBox] = {}
    forced_rect_list: list[tuple[Fraction, Fraction, Fraction, Fraction]] = []
    for m in USED_MARKS:
        (x_lo, x_hi), (y_lo, y_hi) = flat_bounds(side, m)
        if x_lo > x_hi or y_lo > y_hi:
            return {"name": name, "status": "INFEASIBLE", "reason": "flat_bounds_empty"}
        fx = mb.add_var(float(x_lo) - eps, float(x_hi) + eps)
        fy = mb.add_var(float(y_lo) - eps, float(y_hi) + eps)
        flat_vars[m] = (fx, fy)
        flat_bnds[m] = (
            (float(x_lo) - eps, float(x_hi) + eps),
            (float(y_lo) - eps, float(y_hi) + eps),
        )
        rx0, rx1 = x_hi - HALF, x_lo + HALF
        ry0, ry1 = y_hi - HALF, y_lo + HALF
        if rx0 <= rx1 and ry0 <= ry1:
            forced_rect_list.append((rx0, rx1, ry0, ry1))

    # Flat-flat separation.
    for p, q in combinations(USED_MARKS, 2):
        if p[0] == q[0]:
            mb.add_con([(flat_vars[q][1], 1.0), (flat_vars[p][1], -1.0)], lb=1.0 - eps)
        elif p[1] == q[1]:
            mb.add_con([(flat_vars[q][0], 1.0), (flat_vars[p][0], -1.0)], lb=1.0 - eps)
        else:
            add_pair_axes(
                mb,
                (flat_vars[p], flat_bnds[p]),
                (flat_vars[q], flat_bnds[q]),
                [(1.0, 0.0, 1.0), (-1.0, 0.0, 1.0), (0.0, 1.0, 1.0), (0.0, -1.0, 1.0)],
                eps=eps,
            )

    # 2. Tilted squares: centers, angle-band binaries, survivor boxes, flat separation.
    tilt_vars: dict[str, tuple[int, int]] = {}
    tilt_bnds: dict[str, FloatBox] = {}
    tilt_bands: dict[str, list[tuple[tuple[Fraction, Fraction], int]]] = {}
    tilt_cores: dict[str, list[tuple[float, float, float]]] = {}
    surviving_counts: dict[str, int] = {}

    for tile in active_tilts:
        ax, ay = ANCHORS[tile]
        raw_box: FracBox = (
            (ax - BOX_RADIUS, ax + BOX_RADIUS),
            (ay - BOX_RADIUS, ay + BOX_RADIUS),
        )
        bx = (float(raw_box[0][0]) - eps, float(raw_box[0][1]) + eps)
        by = (float(raw_box[1][0]) - eps, float(raw_box[1][1]) + eps)
        tx = mb.add_var(bx[0], bx[1])
        ty = mb.add_var(by[0], by[1])
        tilt_vars[tile] = (tx, ty)
        tilt_bnds[tile] = (bx, by)

        if angle_ranges and tile in angle_ranges:
            lo_u, hi_u = angle_ranges[tile]
        else:
            lo_u, hi_u = (Fraction(0), MAX_U)
        active_bands: list[tuple[tuple[Fraction, Fraction], int]] = []
        cores_t: list[tuple[float, float, float]] = []
        for b_lo, b_hi in make_bands(lo_u, hi_u, step):
            sboxes = survivor_boxes(raw_box, forced_rect_list, -b_hi, -b_lo)
            if not sboxes:
                continue
            z = mb.add_var(0.0, 1.0, binary=True)
            active_bands.append(((b_lo, b_hi), z))
            u_mid = -(b_lo + b_hi) / 2
            cm, sm = direction(u_mid)
            r_core = float(HALF / (1 + (b_hi - b_lo)))
            cm_f, sm_f = float(cm), float(sm)
            cores_t.append((cm_f, sm_f, r_core))

            if len(sboxes) == 1:
                (sx0, sx1), (sy0, sy1) = sboxes[0]
                for var, (c_lo, c_hi), (s0, s1) in ((tx, bx, (sx0, sx1)), (ty, by, (sy0, sy1))):
                    m_lo = max(0.0, (float(s0) - eps) - c_lo)
                    m_hi = max(0.0, c_hi - (float(s1) + eps))
                    if m_lo > 0.0:
                        mb.add_con([(var, 1.0), (z, -m_lo)], lb=float(s0) - eps - m_lo)
                    if m_hi > 0.0:
                        mb.add_con([(var, -1.0), (z, -m_hi)], lb=-(float(s1) + eps) - m_hi)
            else:
                sb_vars: list[int] = []
                for (sx0, sx1), (sy0, sy1) in sboxes:
                    sb = mb.add_var(0.0, 1.0, binary=True)
                    sb_vars.append(sb)
                    for var, (c_lo, c_hi), (s0, s1) in (
                        (tx, bx, (sx0, sx1)),
                        (ty, by, (sy0, sy1)),
                    ):
                        m_lo = max(0.0, (float(s0) - eps) - c_lo)
                        m_hi = max(0.0, c_hi - (float(s1) + eps))
                        if m_lo > 0.0:
                            mb.add_con([(var, 1.0), (sb, -m_lo)], lb=float(s0) - eps - m_lo)
                        if m_hi > 0.0:
                            mb.add_con([(var, -1.0), (sb, -m_hi)], lb=-(float(s1) + eps) - m_hi)
                mb.add_con([(sb, 1.0) for sb in sb_vars] + [(z, -1.0)], lb=0.0)

            c0, s0 = direction(b_lo)
            cap = float((c0 + s0) * HALF)
            side_f = float(side)
            for coord_var, (c_lo, c_hi) in ((tx, bx), (ty, by)):
                m_lo = max(0.0, (cap - eps) - c_lo)
                m_hi = max(0.0, c_hi - (side_f - cap + eps))
                if m_lo > 0.0:
                    mb.add_con([(coord_var, 1.0), (z, -m_lo)], lb=cap - eps - m_lo)
                if m_hi > 0.0:
                    mb.add_con([(coord_var, -1.0), (z, -m_hi)], lb=-(side_f - cap + eps) - m_hi)

            outer_axes: list[tuple[float, float, float]] = [
                (1.0, 0.0, cap + 0.5),
                (-1.0, 0.0, cap + 0.5),
                (0.0, 1.0, cap + 0.5),
                (0.0, -1.0, cap + 0.5),
            ]
            for vx, vy in arc_triangle(-b_hi, -b_lo):
                for ax_n, ay_n in ((vx, vy), (-vy, vx), (-vx, -vy), (vy, -vx)):
                    ax_f, ay_f = float(ax_n), float(ay_n)
                    outer_axes.append((ax_f, ay_f, 0.5 * (1.0 + abs(ax_f) + abs(ay_f))))

            inner_axes: list[tuple[float, float, float]] = []
            for nx, ny in ((cm_f, sm_f), (-sm_f, cm_f), (1.0, 0.0), (0.0, 1.0)):
                proj_c = abs(cm_f * nx + sm_f * ny) + abs(-sm_f * nx + cm_f * ny)
                g = r_core * proj_c + 0.5 * (abs(nx) + abs(ny))
                inner_axes.append((nx, ny, g))
                inner_axes.append((-nx, -ny, g))

            for m in USED_MARKS:
                add_pair_axes(
                    mb,
                    ((tx, ty), (bx, by)),
                    (flat_vars[m], flat_bnds[m]),
                    outer_axes,
                    eps=eps,
                    gate_var=z,
                )
                add_pair_axes(
                    mb,
                    ((tx, ty), (bx, by)),
                    (flat_vars[m], flat_bnds[m]),
                    inner_axes,
                    eps=eps,
                    gate_var=z,
                )

        surviving_counts[tile] = len(active_bands)
        if not active_bands:
            return {
                "name": name,
                "active_tilts": active_tilts,
                "status": "INFEASIBLE",
                "reason": f"no_surviving_band_{tile}",
                "surviving_bands": surviving_counts,
                "elapsed_s": round(time.perf_counter() - t0, 3),
            }
        mb.add_con([(z, 1.0) for _, z in active_bands], lb=1.0, ub=1.0)
        tilt_bands[tile] = active_bands
        tilt_cores[tile] = cores_t

    # 3. Line budgets across all 8 mark lines.
    holes = ((1, 1), (1, 2))
    side_f = float(side)
    for axis, idx in product((0, 1), range(4)):
        cap_line = side_f - 4.0 + sum(1 for h in holes if h[axis] == idx)
        t_val = float(ticks[idx])
        budget_terms: list[tuple[int, float]] = []

        for m in USED_MARKS:
            if m[axis] == idx:
                continue
            f_var = flat_vars[m][axis]
            f_lo, f_hi = flat_bnds[m][axis]
            thr = 0.5 - eps
            if f_lo >= t_val + thr or f_hi <= t_val - thr:
                continue
            if f_lo > t_val - thr and f_hi < t_val + thr:
                cap_line -= 1.0
                continue
            paid = mb.add_var(0.0, 1.0, binary=True)
            clauses_ex: list[tuple[list[tuple[int, float]], float, float]] = [
                ([(paid, 1.0)], 1.0, 0.0)
            ]
            if f_lo <= t_val - thr:
                clauses_ex.append(([(f_var, -1.0)], -(t_val - thr), -f_hi))
            if f_hi >= t_val + thr:
                clauses_ex.append(([(f_var, 1.0)], t_val + thr, f_lo))
            mb.add_disjunction(clauses_ex)
            budget_terms.append((paid, 1.0))

        if not (axis == 0 and idx == 3):
            for tile in active_tilts:
                t_var = tilt_vars[tile][axis]
                t_lo, t_hi = tilt_bnds[tile][axis]
                chord = mb.add_var(0.0, max(0.0, cap_line + eps))
                budget_terms.append((chord, 1.0))

                if (axis == 0 and idx == 0) or (axis == 1 and idx == 0):
                    dist_terms = [(t_var, 1.0)]
                    dist_const = -t_val
                    dist_max = max(0.0, t_hi - t_val)
                    dist_var: int | None = None
                elif (axis == 0 and idx == 2) or (axis == 1 and idx == 3):
                    dist_terms = [(t_var, -1.0)]
                    dist_const = t_val
                    dist_max = max(0.0, t_val - t_lo)
                    dist_var = None
                else:
                    side_bin = mb.add_var(0.0, 1.0, binary=True)
                    dist_max = max(abs(t_lo - t_val), abs(t_hi - t_val))
                    dist_var = mb.add_var(0.0, dist_max)
                    m_pos = max(0.0, t_val - t_lo)
                    m_neg = max(0.0, t_hi - t_val)
                    mb.add_con([(t_var, 1.0), (side_bin, -m_pos)], lb=t_val - m_pos)
                    mb.add_con([(t_var, -1.0), (side_bin, m_neg)], lb=-t_val)
                    mb.add_con(
                        [(dist_var, 1.0), (t_var, -1.0), (side_bin, 2.0 * dist_max)],
                        ub=-t_val + 2.0 * dist_max,
                    )
                    mb.add_con(
                        [(dist_var, 1.0), (t_var, 1.0), (side_bin, -2.0 * dist_max)],
                        ub=t_val,
                    )
                    dist_terms = [(dist_var, 1.0)]
                    dist_const = 0.0

                long_cut: int | None = None
                if cap_line >= 1.0 - eps:
                    long_cut = mb.add_var(0.0, 1.0, binary=True)
                    mb.add_con([(chord, 1.0), (long_cut, -(1.0 - eps))], lb=0.0)

                for (b_lo, b_hi), z in tilt_bands[tile]:
                    c0, s0 = direction(b_lo)
                    c1, s1 = direction(b_hi)
                    rad = float((c0 + s0) * HALF)
                    rate = 0.5 if b_hi >= MAX_U else float(c1 * s1)
                    if long_cut is not None:
                        upper = float(max(c0, s1))
                        plat = 1.0 / upper - eps
                        mb.add_con([(chord, 1.0), (z, -plat), (long_cut, -plat)], lb=-plat)
                        rhs = rad - eps - dist_const
                        min_lhs = -dist_max if dist_var is None else 0.0
                        big_m = max(0.0, rhs - min_lhs)
                        mb.add_con(
                            [(chord, rate), *dist_terms, (z, -big_m), (long_cut, big_m)],
                            lb=rhs - big_m,
                        )
                    else:
                        rhs = rad - eps - dist_const
                        min_lhs = -dist_max if dist_var is None else 0.0
                        big_m = max(0.0, rhs - min_lhs)
                        mb.add_con(
                            [(chord, rate), *dist_terms, (z, -big_m)],
                            lb=rhs - big_m,
                        )

        if budget_terms:
            mb.add_con(budget_terms, ub=cap_line + eps)

    # 4. Pairwise tilted-tilted separation (pair_support + B/C transverse + optional cores).
    for t1, t2 in combinations(active_tilts, 2):
        is_bc = bc_transverse and (t1 == "B" and t2 == "C")
        if is_bc:
            mb.add_con([(tilt_vars["C"][1], 1.0), (tilt_vars["B"][1], -1.0)], lb=1.0 - eps)

        all_sups = [
            min_relative_support(bp, bq)
            for (bp, _) in tilt_bands[t1]
            for (bq, _) in tilt_bands[t2]
        ]
        sup_lo, sup_hi = min(all_sups), max(all_sups)
        sup_var = mb.add_var(sup_lo, sup_hi)
        for bp, zp in tilt_bands[t1]:
            m_sup = sup_hi - sup_lo
            terms_sup = [(sup_var, 1.0), (zp, -m_sup)] + [
                (zq, -min_relative_support(bp, bq)) for bq, zq in tilt_bands[t2]
            ]
            mb.add_con(terms_sup, lb=-m_sup)

        normal_indices = (3,) if is_bc else (0, 1, 2, 3)
        b1, b2 = tilt_bnds[t1], tilt_bnds[t2]
        choice_vars: list[int] = []
        for owner_bands in (tilt_bands[t1], tilt_bands[t2]):
            for (b_lo, b_hi), z_flag in owner_bands:
                verts = arc_triangle(-b_hi, -b_lo)
                normals_set: set[tuple[Fraction, Fraction]] = set()
                for vx, vy in verts:
                    rot4 = ((vx, vy), (-vy, vx), (-vx, -vy), (vy, -vx))
                    for k in normal_indices:
                        normals_set.add(rot4[k])
                for nx_q, ny_q in sorted(normals_set):
                    nx, ny = float(nx_q), float(ny_q)
                    lo_p = min(nx * (b1[0][0] - b2[0][1]), nx * (b1[0][1] - b2[0][0])) + min(
                        ny * (b1[1][0] - b2[1][1]), ny * (b1[1][1] - b2[1][0])
                    )
                    hi_p = max(nx * (b1[0][0] - b2[0][1]), nx * (b1[0][1] - b2[0][0])) + max(
                        ny * (b1[1][0] - b2[1][1]), ny * (b1[1][1] - b2[1][0])
                    )
                    if hi_p + eps < sup_lo:
                        continue
                    ch = mb.add_var(0.0, 1.0, binary=True)
                    choice_vars.append(ch)
                    mb.add_con([(ch, 1.0), (z_flag, -1.0)], ub=0.0)
                    min_lhs = lo_p - sup_hi
                    big_m = max(0.0, -eps - min_lhs)
                    mb.add_con(
                        [
                            (tilt_vars[t1][0], nx),
                            (tilt_vars[t2][0], -nx),
                            (tilt_vars[t1][1], ny),
                            (tilt_vars[t2][1], -ny),
                            (sup_var, -1.0),
                            (ch, -big_m),
                        ],
                        lb=-eps - big_m,
                    )
        mb.add_con([(ch, 1.0) for ch in choice_vars], lb=1.0)

        if pairwise_cores:
            _add_pairwise_core_axes(
                mb,
                (tilt_vars[t1], b1, tilt_bands[t1], tilt_cores[t1]),
                (tilt_vars[t2], b2, tilt_bands[t2], tilt_cores[t2]),
                eps=eps,
            )

    n_vars = len(mb.lb)
    n_bin = sum(mb.integrality)
    n_cons = len(mb.con_lb)
    status_code, msg = mb.solve(time_limit)
    elapsed = time.perf_counter() - t0
    status_map = {0: "FEASIBLE", 1: "TIME_LIMIT", 2: "INFEASIBLE", 3: "UNBOUNDED", 4: "ERROR"}
    status_str = status_map.get(status_code, f"CODE_{status_code}")
    return {
        "name": name,
        "active_tilts": active_tilts,
        "side": str(side),
        "step": str(step),
        "bc_transverse": bc_transverse,
        "pairwise_cores": pairwise_cores,
        "angle_ranges": (
            {k: [str(v[0]), str(v[1])] for k, v in angle_ranges.items()}
            if angle_ranges
            else None
        ),
        "eps": eps,
        "status": status_str,
        "solver_message": msg,
        "vars": n_vars,
        "binaries": n_bin,
        "constraints": n_cons,
        "surviving_bands": surviving_counts,
        "elapsed_s": round(elapsed, 3),
    }


def _run_job(spec: tuple[str, str, dict[str, Any]]) -> dict[str, Any]:
    name, tilts, kwargs = spec
    return solve_instance(name, tilts, **kwargs)


def prove_abc_by_partition(
    *,
    workers: int,
    step: Fraction,
    time_limit: float,
    max_depth: int = 5,
) -> dict[str, Any]:
    """Prove 17-square ABC infeasible over [0, MAX_U]^3 via adaptive angle bisection."""
    q = MAX_U / 4
    m = MAX_U / 2
    initial_boxes: list[tuple[int, dict[str, tuple[Fraction, Fraction]]]] = []
    # Start with 4x2x1 on (A, B, C) for A in lower half, 4x2x2 for A in upper half.
    for ia, a_rng in enumerate(((Fraction(0), q), (q, 2 * q), (2 * q, 3 * q), (3 * q, MAX_U))):
        for b_rng in ((Fraction(0), m), (m, MAX_U)):
            c_splits = ((Fraction(0), MAX_U),) if ia < 2 else ((Fraction(0), m), (m, MAX_U))
            initial_boxes.extend(
                (0, {"A": a_rng, "B": b_rng, "C": c_rng}) for c_rng in c_splits
            )

    queue = list(initial_boxes)
    closed: list[dict[str, Any]] = []
    unresolved: list[dict[str, Any]] = []
    total_vol = Fraction(0)

    while queue:
        batch = queue
        queue = []
        specs = [
            (
                f"claim_ABC_17_leaf_{len(closed) + i}",
                "ABC",
                {
                    "step": step,
                    "bc_transverse": True,
                    "pairwise_cores": True,
                    "angle_ranges": rngs,
                    "time_limit": time_limit,
                },
            )
            for i, (_, rngs) in enumerate(batch)
        ]
        with ProcessPoolExecutor(max_workers=workers) as pool:
            fmap = {pool.submit(_run_job, sp): b for sp, b in zip(specs, batch, strict=True)}
            for fut in as_completed(fmap):
                depth, rngs = fmap[fut]
                row = fut.result()
                if row["status"] == "INFEASIBLE":
                    vol = (
                        (rngs["A"][1] - rngs["A"][0])
                        * (rngs["B"][1] - rngs["B"][0])
                        * (rngs["C"][1] - rngs["C"][0])
                    )
                    total_vol += vol
                    closed.append(row)
                elif row["status"] == "TIME_LIMIT" and depth < max_depth:
                    # Bisect widest tile angle interval among A, B, C.
                    widest = max("ABC", key=lambda t: rngs[t][1] - rngs[t][0])
                    lo, hi = rngs[widest]
                    mid_u = (lo + hi) / 2
                    for sub in ((lo, mid_u), (mid_u, hi)):
                        nxt = dict(rngs)
                        nxt[widest] = sub
                        queue.append((depth + 1, nxt))
                else:
                    unresolved.append(row)
                sys.stdout.write(
                    f"ABC leaf {row['name']}: {row['status']} ({row['elapsed_s']}s) "
                    f"ranges={row['angle_ranges']}\n"
                )
                sys.stdout.flush()

    expected_vol = MAX_U**3
    return {
        "all_infeasible": len(unresolved) == 0 and total_vol == expected_vol,
        "closed_leaves": len(closed),
        "unresolved_leaves": len(unresolved),
        "coverage_fraction": float(total_vol / expected_vol),
        "exact_volume_match": total_vol == expected_vol,
        "leaves": closed,
        "unresolved": unresolved,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument("--time-limit", type=float, default=60.0)
    args = parser.parse_args()

    mid = MAX_U / 2
    direct_specs: list[tuple[str, str, dict[str, Any]]] = [
        ("claim_BCD_17", "BCD", {"step": Fraction("0.02"), "time_limit": args.time_limit}),
        (
            "claim_ABCD_18_full",
            "ABCD",
            {"step": Fraction("0.02"), "time_limit": args.time_limit},
        ),
        (
            "claim_ABCD_18_split_B0_C0",
            "ABCD",
            {
                "step": Fraction("0.015"),
                "angle_ranges": {"B": (Fraction(0), mid), "C": (Fraction(0), mid)},
                "time_limit": args.time_limit,
            },
        ),
        (
            "claim_ABCD_18_split_B0_C1",
            "ABCD",
            {
                "step": Fraction("0.015"),
                "angle_ranges": {"B": (Fraction(0), mid), "C": (mid, MAX_U)},
                "time_limit": args.time_limit,
            },
        ),
        (
            "claim_ABCD_18_split_B1_C0",
            "ABCD",
            {
                "step": Fraction("0.015"),
                "angle_ranges": {"B": (mid, MAX_U), "C": (Fraction(0), mid)},
                "time_limit": args.time_limit,
            },
        ),
        (
            "claim_ABCD_18_split_B1_C1",
            "ABCD",
            {
                "step": Fraction("0.015"),
                "angle_ranges": {"B": (mid, MAX_U), "C": (mid, MAX_U)},
                "time_limit": args.time_limit,
            },
        ),
        # Negative controls (must return FEASIBLE).
        (
            "ctrl_BC_16_feasible",
            "BC",
            {"step": Fraction("0.02"), "time_limit": args.time_limit},
        ),
        (
            "ctrl_ABC_relaxed_side_4_95",
            "ABC",
            {"side": Fraction("4.95"), "step": Fraction("0.02"), "time_limit": args.time_limit},
        ),
        (
            "ctrl_BCD_relaxed_side_4_95",
            "BCD",
            {"side": Fraction("4.95"), "step": Fraction("0.02"), "time_limit": args.time_limit},
        ),
        (
            "ctrl_ABCD_relaxed_side_5_10",
            "ABCD",
            {"side": Fraction("5.10"), "step": Fraction("0.02"), "time_limit": args.time_limit},
        ),
        (
            "ctrl_ABCD_no_transverse_4_95",
            "ABCD",
            {
                "side": Fraction("4.95"),
                "step": Fraction("0.02"),
                "bc_transverse": False,
                "time_limit": args.time_limit,
            },
        ),
    ]

    direct_results: list[dict[str, Any]] = []
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        futs = [pool.submit(_run_job, sp) for sp in direct_specs]
        for fut in futs:
            row = fut.result()
            direct_results.append(row)
            sys.stdout.write(
                f"{row['name']}: {row['status']} (vars={row['vars']}, bin={row['binaries']}, "
                f"cons={row['constraints']}, {row['elapsed_s']}s)\n"
            )
            sys.stdout.flush()

    abc_summary = prove_abc_by_partition(
        workers=args.workers,
        step=Fraction("0.02"),
        time_limit=args.time_limit,
    )
    sys.stdout.write(
        f"ABC_PARTITION_ALL_INFEASIBLE={abc_summary['all_infeasible']} "
        f"leaves={abc_summary['closed_leaves']} unresolved={abc_summary['unresolved_leaves']}\n"
    )

    receipt = {"direct_runs": direct_results, "abc_17_partition": abc_summary}
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")

    claims_ok = all(
        r["status"] == "INFEASIBLE" for r in direct_results if r["name"].startswith("claim_")
    )
    ctrls_ok = all(
        r["status"] == "FEASIBLE" for r in direct_results if r["name"].startswith("ctrl_")
    )
    return 0 if (claims_ok and ctrls_ok and abc_summary["all_infeasible"]) else 1


if __name__ == "__main__":
    raise SystemExit(main())
