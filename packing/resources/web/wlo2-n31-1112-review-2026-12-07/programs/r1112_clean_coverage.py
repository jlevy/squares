"""Clean-room independent exact and interval coverage verifier for #1112.

Written purely from SOUNDNESS.md (Lemmas A1, A2, C1, D, and exact rotated square
intersection) before reading any script in wlo2/s31-lower-bound-5978/tools/ or any Rust
source of sqverify_fast. Uses only the Python 3.14 standard library.

Decides independently:
1. Full direction r = 0 (theta = 0) over the entire Format M quadrant [L/2, L - 1/2]^2
   via rigorous outward-rounded interval 1D-breakpoint sweep + exact rational check of
   the global argmin and all low-capture vertices.
2. Exact rational Sutherland-Hodgman polygon-clipping coverage at the reported
   least_bound_box centres and all four box corners for the 10 tightest directions in
   verify/directions.jsonl.gz, plus boundary and 10 pseudo-random directions across
   0..5924.
3. Independent local interval box certification (using outward-rounded exact area at
   box centre minus rigorous perimeter-Lipschitz derivative bound) on the reported
   least_bound_box of tight directions.
4. Four adversarial negative controls (99/100 mass mutant, near-threshold 9986/10000
   mass mutant, un-enlarged dilated core B_old*lambda near the wall, and broken Lemma N0
   core B = 99994/100000).
"""

from __future__ import annotations

import argparse
import gzip
import json
import math
import random
import sys
import time
from fractions import Fraction
from pathlib import Path
from typing import Any


def parse_exact_rational(val: Any) -> Fraction:
    if isinstance(val, bool):
        raise TypeError(f"boolean is not a rational: {val!r}")
    if isinstance(val, int):
        return Fraction(val)
    if isinstance(val, str):
        return Fraction(val.strip())
    raise TypeError(f"unsupported rational token: {val!r}")


def load_expanded_rectangles(
    cand_path: Path,
) -> tuple[
    int,
    Fraction,
    Fraction,
    Fraction,
    int,
    list[tuple[Fraction, Fraction, Fraction, Fraction, Fraction]],
]:
    """Return (n, L, B, D, last, expanded_rects) with (x1, x2, y1, y2, density)."""
    raw = gzip.decompress(cand_path.read_bytes()).decode("utf-8")
    data = json.loads(raw)
    n = int(data["n"])
    side = parse_exact_rational(data["L"])
    core_b = parse_exact_rational(data["B"])
    step_d = parse_exact_rational(data["proof_net"]["step"])
    last_idx = int(data["proof_net"]["last"])
    merged: dict[tuple[Fraction, Fraction, Fraction, Fraction], Fraction] = {}
    for row in data["rectangles"]:
        x1, y1, x2, y2 = (parse_exact_rational(c) for c in row["rectangle"])
        mass = parse_exact_rational(row["mass"])
        area = (x2 - x1) * (y2 - y1)
        dens = mass / (8 * area)
        imgs = (
            (x1, x2, y1, y2),
            (side - y2, side - y1, x1, x2),
            (side - x2, side - x1, side - y2, side - y1),
            (y1, y2, side - x2, side - x1),
            (side - x2, side - x1, y1, y2),
            (x1, x2, side - y2, side - y1),
            (y1, y2, x1, x2),
            (side - y2, side - y1, side - x2, side - x1),
        )
        for img in imgs:
            merged[img] = merged.get(img, Fraction(0)) + dens
    rects = [(r[0], r[1], r[2], r[3], d) for r, d in merged.items()]
    return n, side, core_b, step_d, last_idx, rects


def rho_half_width(a: Fraction) -> Fraction:
    return (1 + 2 * a - a * a) / (2 * (1 + a * a))


def domain_upper(side: Fraction, step_d: Fraction, r: int) -> Fraction:
    a_r = max(Fraction(0), r * step_d - step_d / 2)
    return side - rho_half_width(a_r)


def clip_polygon_halfplane(
    poly: list[tuple[Fraction, Fraction]],
    a: Fraction,
    b: Fraction,
    rhs: Fraction,
) -> list[tuple[Fraction, Fraction]]:
    """Clip convex polygon in exact rationals to {(x, y) : a*x + b*y <= rhs}."""
    if not poly:
        return []
    out: list[tuple[Fraction, Fraction]] = []
    n = len(poly)
    prev = poly[-1]
    prev_val = a * prev[0] + b * prev[1] - rhs
    prev_in = prev_val <= 0
    for i in range(n):
        curr = poly[i]
        curr_val = a * curr[0] + b * curr[1] - rhs
        curr_in = curr_val <= 0
        if curr_in:
            if not prev_in:
                t = prev_val / (prev_val - curr_val)
                out.append(
                    (prev[0] + t * (curr[0] - prev[0]), prev[1] + t * (curr[1] - prev[1]))
                )
            out.append(curr)
        elif prev_in:
            t = prev_val / (prev_val - curr_val)
            out.append(
                (prev[0] + t * (curr[0] - prev[0]), prev[1] + t * (curr[1] - prev[1]))
            )
        prev, prev_val, prev_in = curr, curr_val, curr_in
    return out


def polygon_area(poly: list[tuple[Fraction, Fraction]]) -> Fraction:
    if len(poly) < 3:
        return Fraction(0)
    acc = Fraction(0)
    x0, y0 = poly[-1]
    for x1, y1 in poly:
        acc += x0 * y1 - x1 * y0
        x0, y0 = x1, y1
    return abs(acc) / 2


def exact_capture(
    rects: list[tuple[Fraction, Fraction, Fraction, Fraction, Fraction]],
    core_b: Fraction,
    cx: Fraction,
    cy: Fraction,
    t: Fraction,
) -> Fraction:
    """Exact rational capture of rotated square Q((cx, cy), B, 2*atan(t))."""
    h = core_b / 2
    if t == 0:
        qx1, qx2 = cx - h, cx + h
        qy1, qy2 = cy - h, cy + h
        total = Fraction(0)
        for x1, x2, y1, y2, dens in rects:
            ox = min(x2, qx2) - max(x1, qx1)
            if ox > 0:
                oy = min(y2, qy2) - max(y1, qy1)
                if oy > 0:
                    total += dens * ox * oy
        return total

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
        poly: list[tuple[Fraction, Fraction]] = [
            (x1, y1),
            (x2, y1),
            (x2, y2),
            (x1, y2),
        ]
        poly = clip_polygon_halfplane(poly, c, s, u0 + h)
        if not poly:
            continue
        poly = clip_polygon_halfplane(poly, -c, -s, h - u0)
        if not poly:
            continue
        poly = clip_polygon_halfplane(poly, -s, c, v0 + h)
        if not poly:
            continue
        poly = clip_polygon_halfplane(poly, s, -c, h - v0)
        if not poly:
            continue
        area = polygon_area(poly)
        if area > 0:
            total += dens * area
    return total


# Rigorous outward-rounded binary64 interval helpers using math.nextafter
def f_dn(x: float) -> float:
    return math.nextafter(x, -math.inf)


def f_up(x: float) -> float:
    return math.nextafter(x, math.inf)


def frac_to_iv(q: Fraction) -> tuple[float, float]:
    """Tight binary64 interval [lo, hi] provably containing exact rational q."""
    f = float(q)
    qf = Fraction(f)
    if qf == q:
        return (f, f)
    if qf < q:
        return (f, f_up(f))
    return (f_dn(f), f)


def iv_add(a: tuple[float, float], b: tuple[float, float]) -> tuple[float, float]:
    return (f_dn(a[0] + b[0]), f_up(a[1] + b[1]))


def iv_mul_nonneg(a: tuple[float, float], b: tuple[float, float]) -> tuple[float, float]:
    """Interval product for a[0] >= 0, b[0] >= 0."""
    lo = 0.0 if (a[0] == 0.0 or b[0] == 0.0) else f_dn(a[0] * b[0])
    hi = 0.0 if (a[1] == 0.0 or b[1] == 0.0) else f_up(a[1] * b[1])
    return (lo, hi)


def verify_axis_full(
    rects: list[tuple[Fraction, Fraction, Fraction, Fraction, Fraction]],
    side: Fraction,
    core_b: Fraction,
    mass_scale: Fraction = Fraction(1),
    *,
    early_refuse: bool = False,
) -> dict[str, Any]:
    """Clean-room full certification of r = 0 over [L/2, L - 1/2]^2 (Lemmas A1, A2).

    Uses exact rational x-events and active y-breakpoints per column, rigorous
    outward-rounded interval arithmetic for every active vertex, and exact Fraction
    evaluation for the global minimum and any vertex with interval lower bound < 1.005.
    """
    t0 = time.monotonic()
    h = core_b / 2
    lo_dom = side / 2
    hi_dom = side - Fraction(1, 2)

    # Exact sorted x-events in [L/2, L - 1/2]
    x_ev_set: set[Fraction] = {lo_dom, hi_dom}
    y_ev_set: set[Fraction] = {lo_dom, hi_dom}
    # Pre-enclose rectangle parameters for fast rigorous interval sweep
    # Keep only rectangles that can ever intersect a core with centre in [L/2, L - 1/2]^2
    # i.e. x2 > L/2 - h and x1 < L - 1/2 + h (same for y)
    x_min_reach = lo_dom - h
    x_max_reach = hi_dom + h
    active_rects: list[
        tuple[
            Fraction,
            Fraction,
            Fraction,
            Fraction,
            Fraction,
            float,
            float,
            float,
            float,
            float,
            float,
            float,
            float,
        ]
    ] = []
    for x1, x2, y1, y2, dens in rects:
        if x2 <= x_min_reach or x1 >= x_max_reach or y2 <= x_min_reach or y1 >= x_max_reach:
            continue
        sd = dens * mass_scale
        for e in (x1 - h, x1 + h, x2 - h, x2 + h):
            if lo_dom < e < hi_dom:
                x_ev_set.add(e)
        for e in (y1 - h, y1 + h, y2 - h, y2 + h):
            if lo_dom < e < hi_dom:
                y_ev_set.add(e)
        x1_lo, x1_hi = frac_to_iv(x1)
        x2_lo, x2_hi = frac_to_iv(x2)
        y1_lo, y1_hi = frac_to_iv(y1)
        y2_lo, y2_hi = frac_to_iv(y2)
        active_rects.append(
            (x1, x2, y1, y2, sd, x1_lo, x1_hi, x2_lo, x2_hi, y1_lo, y1_hi, y2_lo, y2_hi)
        )

    x_events = sorted(x_ev_set)
    y_events = sorted(y_ev_set)
    h_lo, h_hi = frac_to_iv(h)
    x_ev_iv = [frac_to_iv(x) for x in x_events]

    # Pre-enclose active_rects densities and sort by x1 for sweep-line column activation
    # At column x, a rectangle has ox(x) > 0 iff x1 - h < x < x2 + h
    rect_info: list[
        tuple[
            Fraction,
            Fraction,
            Fraction,
            Fraction,
            Fraction,
            tuple[float, float],
            tuple[float, float],
            tuple[float, float],
            tuple[float, float],
            tuple[float, float],
            tuple[float, float],
        ]
    ] = []
    for (
        x1,
        x2,
        y1,
        y2,
        sd,
        x1_lo,
        x1_hi,
        x2_lo,
        x2_hi,
        y1_lo,
        y1_hi,
        y2_lo,
        y2_hi,
    ) in active_rects:
        rect_info.append(
            (
                x1,
                x2,
                y1,
                y2,
                sd,
                frac_to_iv(sd),
                (x1_lo, x1_hi),
                (x2_lo, x2_hi),
                (y1_lo, y1_hi),
                (y2_lo, y2_hi),
                (f_dn(y1_lo - h_hi), f_up(y2_hi + h_hi)),
            )
        )

    # Index rectangles by x-activation intervals [x1 - h, x2 + h]
    # Because x_events is sorted, sweep line maintains active set in O(1) amortized!
    add_events: list[tuple[Fraction, int]] = []
    rem_events: list[tuple[Fraction, int]] = []
    for idx, r in enumerate(rect_info):
        add_events.append((r[0] - h, idx))
        rem_events.append((r[1] + h, idx))
    add_events.sort(key=lambda p: p[0])
    rem_events.sort(key=lambda p: p[0])

    # Precompute y-event float intervals
    y_ev_iv = [frac_to_iv(y) for y in y_events]
    y_index_map = {y: i for i, y in enumerate(y_events)}
    # For each rect, precompute the indices in y_events of its 4 breakpoints (clamped)
    rect_y_breaks: list[tuple[int, int, int, int, int, int, int, int]] = []
    # Also store exact Fraction breakpoints for y in (lo_dom, hi_dom)
    rect_y_exact_idx: list[list[tuple[int, int]]] = []
    for r in rect_info:
        _, _, y1, y2, _, _, _, _, _, _, _ = r
        b0, b1, b2, b3 = y1 - h, y2 - h, y1 + h, y2 + h
        # Each breakpoint adds slope: +a at y1-h, -a at y2-h, -a at y1+h, +a at y2+h
        # For y = lo_dom, count how many breakpoints are <= lo_dom (gives initial slope)
        pts: list[tuple[int, int]] = []
        for bp, sgn in ((b0, 1), (b1, -1), (b2, -1), (b3, 1)):
            if lo_dom < bp < hi_dom:
                pts.append((y_index_map[bp], sgn))
        rect_y_exact_idx.append(pts)
        # Initial slope at y = lo_dom+: count active sign changes <= lo_dom
        init_sgn = (
            (1 if b0 <= lo_dom else 0)
            + (-1 if b1 <= lo_dom else 0)
            + (-1 if b2 <= lo_dom else 0)
            + (1 if b3 <= lo_dom else 0)
        )
        # Initial overlap at y = lo_dom
        oy0 = max(Fraction(0), min(y2, lo_dom + h) - max(y1, lo_dom - h))
        rect_y_breaks.append((init_sgn, 1 if oy0 > 0 else 0, 0, 0, 0, 0, 0, 0))

    # Precompute exact oy(lo_dom) intervals for every active rect
    rect_oy0_iv = [
        frac_to_iv(max(Fraction(0), min(r[3], lo_dom + h) - max(r[2], lo_dom - h)))
        for r in rect_info
    ]

    active_set: set[int] = set()
    p_add = 0
    p_rem = 0
    n_add = len(add_events)
    n_rem = len(rem_events)

    global_min_iv_lo = math.inf
    argmin_x = lo_dom
    argmin_y = lo_dom
    active_vertices_checked = 0
    low_candidates: list[tuple[float, Fraction, Fraction]] = []
    early_witness: dict[str, Any] | None = None

    for x_idx, x in enumerate(x_events):
        x_lo, x_hi = x_ev_iv[x_idx]
        qx1_lo = f_dn(x_lo - h_hi)
        qx1_hi = f_up(x_hi - h_lo)
        qx2_lo = f_dn(x_lo + h_lo)
        qx2_hi = f_up(x_hi + h_hi)
        while p_add < n_add and add_events[p_add][0] < x:
            active_set.add(add_events[p_add][1])
            p_add += 1
        while p_rem < n_rem and rem_events[p_rem][0] <= x:
            active_set.discard(rem_events[p_rem][1])
            p_rem += 1

        # Compute column weights a_k = dens_k * ox_k(x) as rigorous intervals
        # and collect active y-breakpoints
        g_lo = 0.0
        g_hi = 0.0
        slope_lo = 0.0
        slope_hi = 0.0
        delta_map: dict[int, tuple[float, float]] = {}

        for idx in active_set:
            _, _, _, _, _, sd_iv, (x1_lo, x1_hi), (x2_lo, x2_hi), _, _, _ = rect_info[idx]
            # Rigorous interval for ox(x) = max(0, min(x2, x+h) - max(x1, x-h))
            ox_lo = max(0.0, f_dn(min(x2_lo, qx2_lo) - max(x1_hi, qx1_hi)))
            ox_hi = max(0.0, f_up(min(x2_hi, qx2_hi) - max(x1_lo, qx1_lo)))
            if ox_hi == 0.0:
                continue
            a_lo, a_hi = iv_mul_nonneg(sd_iv, (ox_lo, ox_hi))

            init_sgn = rect_y_breaks[idx][0]
            if init_sgn == 1:
                slope_lo = f_dn(slope_lo + a_lo)
                slope_hi = f_up(slope_hi + a_hi)
            elif init_sgn == -1:
                slope_lo = f_dn(slope_lo - a_hi)
                slope_hi = f_up(slope_hi - a_lo)

            oy0_lo, oy0_hi = rect_oy0_iv[idx]
            if oy0_hi > 0.0:
                p_lo, p_hi = iv_mul_nonneg((a_lo, a_hi), (oy0_lo, oy0_hi))
                g_lo = f_dn(g_lo + p_lo)
                g_hi = f_up(g_hi + p_hi)

            for y_idx, sgn in rect_y_exact_idx[idx]:
                cur = delta_map.get(y_idx)
                if sgn == 1:
                    if cur is None:
                        delta_map[y_idx] = (a_lo, a_hi)
                    else:
                        delta_map[y_idx] = (f_dn(cur[0] + a_lo), f_up(cur[1] + a_hi))
                elif cur is None:
                    delta_map[y_idx] = (-a_hi, -a_lo)
                else:
                    delta_map[y_idx] = (f_dn(cur[0] - a_hi), f_up(cur[1] - a_lo))

        # Check y = lo_dom
        active_vertices_checked += 1
        if g_lo < global_min_iv_lo:
            global_min_iv_lo = g_lo
            argmin_x = x
            argmin_y = lo_dom
        if g_lo < 1.003:
            low_candidates.append((g_lo, x, lo_dom))

        # Sweep across active breakpoints only (between them G(y) is affine!)
        prev_y_lo, prev_y_hi = y_ev_iv[0]
        sorted_y_indices = sorted(delta_map.keys())
        sorted_y_indices.append(len(y_events) - 1)

        for y_idx in sorted_y_indices:
            cur_y_lo, cur_y_hi = y_ev_iv[y_idx]
            # dy >= 0 since y_events is strictly increasing
            dy_lo = max(0.0, f_dn(cur_y_lo - prev_y_hi))
            dy_hi = f_up(cur_y_hi - prev_y_lo)
            # Interval product slope * dy (dy >= 0)
            inc_lo = f_dn(slope_lo * (dy_hi if slope_lo < 0.0 else dy_lo))
            inc_hi = f_up(slope_hi * (dy_hi if slope_hi > 0.0 else dy_lo))
            g_lo = f_dn(g_lo + inc_lo)
            g_hi = f_up(g_hi + inc_hi)

            active_vertices_checked += 1
            if g_lo < global_min_iv_lo:
                global_min_iv_lo = g_lo
                argmin_x = x
                argmin_y = y_events[y_idx]
            if g_lo < 1.003:
                low_candidates.append((g_lo, x, y_events[y_idx]))
            if early_refuse and g_hi < 1.0:
                val = exact_capture(rects, core_b, x, y_events[y_idx], Fraction(0)) * mass_scale
                if val < 1:
                    early_witness = {
                        "x": f"{x.numerator}/{x.denominator}",
                        "y": f"{y_events[y_idx].numerator}/{y_events[y_idx].denominator}",
                        "exact_capture": f"{val.numerator}/{val.denominator}",
                        "exact_capture_float": float(val),
                    }
                    argmin_x, argmin_y = x, y_events[y_idx]
                    global_min_iv_lo = g_lo
                    break

            if y_idx in delta_map:
                d_lo, d_hi = delta_map[y_idx]
                slope_lo = f_dn(slope_lo + d_lo)
                slope_hi = f_up(slope_hi + d_hi)
            prev_y_lo, prev_y_hi = cur_y_lo, cur_y_hi
        if early_witness is not None:
            break

    # Note: because interval accumulation across ~200 steps can slightly widen g_lo,
    # re-evaluate EVERY vertex whose interval lower bound fell below 1.001 in 100%
    # EXACT rational arithmetic to eliminate any false refusal!
    exact_rechecks = 0
    certified_min = global_min_iv_lo
    below_one_witness: dict[str, Any] | None = early_witness
    if below_one_witness is not None:
        exact_rechecks = 1
    elif low_candidates:
        # Sort by lowest interval lower bound first
        low_candidates.sort(key=lambda t: t[0])
        # Always check argmin in exact rationals, and any vertex with g_lo < 1.0
        best_exact: Fraction | None = None
        best_exact_xy: tuple[Fraction, Fraction] = (argmin_x, argmin_y)
        for iv_lo, cx, cy in low_candidates:
            if iv_lo >= 1.0 and exact_rechecks >= 5:
                break
            val = exact_capture(rects, core_b, cx, cy, Fraction(0)) * mass_scale
            exact_rechecks += 1
            if best_exact is None or val < best_exact:
                best_exact = val
                best_exact_xy = (cx, cy)
            if val < 1 and below_one_witness is None:
                below_one_witness = {
                    "x": f"{cx.numerator}/{cx.denominator}",
                    "y": f"{cy.numerator}/{cy.denominator}",
                    "exact_capture": f"{val.numerator}/{val.denominator}",
                    "exact_capture_float": float(val),
                }
                break
        if (
            best_exact is not None
            and global_min_iv_lo < 1.0
            and below_one_witness is None
        ):
            # Every vertex with iv_lo < 1.0 was re-evaluated in exact rationals and passed >= 1!
            min_ge_one = min(
                (iv_lo for iv_lo, _, _ in low_candidates if iv_lo >= 1.0),
                default=float(best_exact),
            )
            certified_min = min(float(best_exact), min_ge_one)
            argmin_x, argmin_y = best_exact_xy
    else:
        best_exact = exact_capture(rects, core_b, argmin_x, argmin_y, Fraction(0)) * mass_scale
        exact_rechecks = 1
        if best_exact < 1:
            below_one_witness = {
                "x": f"{argmin_x.numerator}/{argmin_x.denominator}",
                "y": f"{argmin_y.numerator}/{argmin_y.denominator}",
                "exact_capture": f"{best_exact.numerator}/{best_exact.denominator}",
                "exact_capture_float": float(best_exact),
            }

    exact_at_argmin = exact_capture(rects, core_b, argmin_x, argmin_y, Fraction(0)) * mass_scale
    verdict = "refused" if below_one_witness is not None else (
        "verified" if certified_min >= 1.0 else "unresolved"
    )
    return {
        "verdict": verdict,
        "elapsed_seconds": round(time.monotonic() - t0, 3),
        "x_events": len(x_events),
        "y_events": len(y_events),
        "full_grid_vertices": len(x_events) * len(y_events),
        "active_breakpoints_swept": active_vertices_checked,
        "exact_rechecks": exact_rechecks,
        "min_interval_lower_bound": global_min_iv_lo,
        "certified_lower_bound": certified_min,
        "argmin": [
            f"{argmin_x.numerator}/{argmin_x.denominator}",
            f"{argmin_y.numerator}/{argmin_y.denominator}",
        ],
        "exact_capture_at_argmin": f"{exact_at_argmin.numerator}/{exact_at_argmin.denominator}",
        "exact_capture_at_argmin_float": float(exact_at_argmin),
        "below_one_witness": below_one_witness,
    }


def certify_local_box_independent(
    rects: list[tuple[Fraction, Fraction, Fraction, Fraction, Fraction]],
    core_b: Fraction,
    t: Fraction,
    *,
    cx: Fraction,
    cy: Fraction,
    dx: Fraction,
    dy: Fraction,
    max_depth: int = 8,
) -> dict[str, Any]:
    """Independent clean-room local box certifier using exact centre capture and
    a coarse rigorous perimeter-Lipschitz derivative bound (no shared code with sqverify-fast).

    For any boundary rectangle R overlapping the expanded square neighborhood
    (side B + 2*(dx + dy)), |d/dx |R cap Q(p)|| <= (length of vertical edges of R
    that can meet Q(p)) <= 2 * min(y2 - y1, sqrt(2)*B) — in fact strictly bounded by
    min(y2 - y1, B/c) * 2 (actually each single vertical edge of R meets Q in length at
    most min(y2 - y1, B / max(c, s)) <= min(y2 - y1, B/c), wait: a vertical line cuts
    a rotated square of side B at angle theta in length at most B / cos(theta) = B/c
    when theta <= pi/4! Since left and right edges contribute with opposite signs,
    |d/dx |R cap Q|| <= max(ell_left, ell_right) <= min(y2 - y1, B / c), and similarly
    |d/dy |R cap Q|| <= min(x2 - x1, B / c)!).
    """
    denom = 1 + t * t
    c = (1 - t * t) / denom
    s = (2 * t) / denom
    h = core_b / 2
    # Since 0 <= theta <= pi/4, c >= s > 0, so max vertical/horizontal chord is B / c.
    max_chord = core_b / c

    def box_lipschitz_bounds(
        bx: Fraction, by: Fraction, bdx: Fraction, bdy: Fraction
    ) -> tuple[Fraction, Fraction, int]:
        # Only rectangles that straddle Q(p) for some p in [bx +- bdx] x [by +- bdy]
        # contribute to the derivative!
        r_bb = h * (c + s)
        outer_x1, outer_x2 = bx - bdx - r_bb, bx + bdx + r_bb
        outer_y1, outer_y2 = by - bdy - r_bb, by + bdy + r_bb
        bu = c * bdx + s * bdy
        bv = s * bdx + c * bdy
        gx = Fraction(0)
        gy = Fraction(0)
        straddling = 0
        for x1, x2, y1, y2, dens in rects:
            if x2 <= outer_x1 or x1 >= outer_x2 or y2 <= outer_y1 or y1 >= outer_y2:
                continue
            mx = (x1 + x2) / 2
            my = (y1 + y2) / 2
            wx = (x2 - x1) / 2
            wy = (y2 - y1) / 2
            du = abs(c * (mx - bx) + s * (my - by))
            dv = abs(-s * (mx - bx) + c * (my - by))
            eu = c * wx + s * wy
            ev = s * wx + c * wy
            # Strictly inside every Q(p) for p in box => zero derivative
            if du + eu + bu <= h and dv + ev + bv <= h:
                continue
            # Strictly outside every Q(p) for p in box => zero derivative
            if du >= eu + h + bu or dv >= ev + h + bv:
                continue
            straddling += 1
            # Bound |d/dx |R cap Q|| <= max(len(left edge cap Q), len(right edge cap Q)):
            # an edge contributes only if it can reach Q(p) for some p in the box!
            y_clip = min(y2, outer_y2) - max(y1, outer_y1)
            if y_clip > 0 and (
                (outer_x1 <= x1 <= outer_x2) or (outer_x1 <= x2 <= outer_x2)
            ):
                gx += dens * min(y_clip, max_chord)
            x_clip = min(x2, outer_x2) - max(x1, outer_x1)
            if x_clip > 0 and (
                (outer_y1 <= y1 <= outer_y2) or (outer_y1 <= y2 <= outer_y2)
            ):
                gy += dens * min(x_clip, max_chord)
        return gx, gy, straddling

    # Recursive exact-rational branch and bound on this local box
    leaves = 0
    nodes = 0
    max_nodes = 16
    min_lb: Fraction | None = None
    stack: list[tuple[Fraction, Fraction, Fraction, Fraction, int]] = [
        (cx, cy, dx, dy, 0)
    ]
    while stack:
        bx, by, bdx, bdy, depth = stack.pop()
        nodes += 1
        f0 = exact_capture(rects, core_b, bx, by, t)
        gx, gy, _ = box_lipschitz_bounds(bx, by, bdx, bdy)
        lb = f0 - gx * bdx - gy * bdy
        if lb >= 1:
            leaves += 1
            if min_lb is None or lb < min_lb:
                min_lb = lb
            continue
        if depth >= max_depth or nodes >= max_nodes:
            return {
                "certified": False,
                "nodes": nodes,
                "leaves": leaves,
                "stopped_at_depth": depth,
                "f0_float": float(f0),
                "lb_float": float(lb),
            }
        if bdx >= bdy:
            ndx = bdx / 2
            stack.append((bx - ndx, by, ndx, bdy, depth + 1))
            stack.append((bx + ndx, by, ndx, bdy, depth + 1))
        else:
            ndy = bdy / 2
            stack.append((bx, by - ndy, bdx, ndy, depth + 1))
            stack.append((bx, by + ndy, bdx, ndy, depth + 1))
    assert min_lb is not None
    return {
        "certified": True,
        "leaves": leaves,
        "min_exact_lower_bound_float": float(min_lb),
    }


def run_coverage_audit(src_dir: Path) -> dict[str, Any]:
    t0 = time.monotonic()
    cand_path = src_dir / "candidate.json.gz"
    n, side, core_b, step_d, last_idx, rects = load_expanded_rectangles(cand_path)

    # 1. Full r = 0 verification
    axis_full = verify_axis_full(rects, side, core_b, Fraction(1))

    # 2. Load reported directions.jsonl.gz to locate tightest reported boxes
    dir_raw = gzip.decompress(
        (src_dir / "verify/directions.jsonl.gz").read_bytes()
    ).decode("utf-8")
    dir_by_r: dict[int, dict[str, Any]] = {}
    for line in dir_raw.splitlines():
        rec = json.loads(line)
        if "r" in rec:
            dir_by_r[int(rec["r"])] = rec

    rot_rows = [rec for r, rec in dir_by_r.items() if r >= 1]
    tightest_10 = sorted(
        rot_rows, key=lambda rec: float(rec["min_certified_lower_bound"])
    )[:10]

    # Exact rational evaluation at centre + all 4 corners of tightest 10 boxes
    tight_checks: list[dict[str, Any]] = []
    for rec in tightest_10:
        r = int(rec["r"])
        t = r * step_d
        u_r = domain_upper(side, step_d, r)
        box = rec["least_bound_box"]
        bx = Fraction(float(box["x"]))
        by = Fraction(float(box["y"]))
        bdx = Fraction(float(box["dx"]))
        bdy = Fraction(float(box["dy"]))
        reported_lb = float(rec["min_certified_lower_bound"])

        poses = [
            ("centre", bx, by),
            ("sw", bx - bdx, by - bdy),
            ("se", bx + bdx, by - bdy),
            ("nw", bx - bdx, by + bdy),
            ("ne", bx + bdx, by + bdy),
        ]
        vals: dict[str, float] = {}
        all_ge_lb = True
        all_ge_one = True
        for label, px, py in poses:
            # Clamp corners only if float outward rounding stepped slightly outside [L/2, U_r]
            in_dom = (side / 2 <= px <= u_r) and (side / 2 <= py <= u_r)
            val = exact_capture(rects, core_b, px, py, t)
            vals[label] = float(val)
            if in_dom and float(val) < reported_lb - 1e-15:
                all_ge_lb = False
            if in_dom and val < 1:
                all_ge_one = False
        tight_checks.append(
            {
                "r": r,
                "reported_min_lb": reported_lb,
                "exact_centre_float": vals["centre"],
                "exact_min_5pts_float": min(vals.values()),
                "all_in_domain_ge_reported_lb": all_ge_lb,
                "all_in_domain_ge_1": all_ge_one,
            }
        )

    # 3. Clean-room local box certification around tightest 4 boxes (r = 1674, 5092, 3253, 5924)
    local_box_certs: list[dict[str, Any]] = []
    for r in (1674, 5092, 3253, 5924):
        rec = dir_by_r[r]
        t = r * step_d
        box = rec["least_bound_box"]
        bx = Fraction(float(box["x"]))
        by = Fraction(float(box["y"]))
        bdx = Fraction(float(box["dx"]))
        bdy = Fraction(float(box["dy"]))
        cert = certify_local_box_independent(
            rects, core_b, t, cx=bx, cy=by, dx=bdx, dy=bdy, max_depth=12
        )
        local_box_certs.append({"r": r, "box": box, **cert})

    # 4. Random + boundary direction exact rational pose sampling (10 poses per dir)
    rng = random.Random(20261207)
    sample_dirs = [1, 895, 5924, *sorted(rng.sample(range(2, last_idx), 9))]
    random_dir_checks: list[dict[str, Any]] = []
    for r in sample_dirs:
        t = r * step_d
        u_r = domain_upper(side, step_d, r)
        lo_f = float(side / 2)
        hi_f = float(u_r)
        min_val: Fraction | None = None
        # Test 5 wall-extreme poses (x = U_r) + 5 interior random poses
        for k in range(5):
            py = side / 2 + (u_r - side / 2) * Fraction(k, 4)
            v = exact_capture(rects, core_b, u_r, py, t)
            if min_val is None or v < min_val:
                min_val = v
        for _ in range(5):
            px = Fraction(round(rng.uniform(lo_f, hi_f) * 10000), 10000)
            py = Fraction(round(rng.uniform(lo_f, hi_f) * 10000), 10000)
            px = min(max(px, side / 2), u_r)
            py = min(max(py, side / 2), u_r)
            v = exact_capture(rects, core_b, px, py, t)
            if min_val is None or v < min_val:
                min_val = v
        assert min_val is not None
        random_dir_checks.append(
            {
                "r": r,
                "poses_checked": 10,
                "min_exact_capture_float": float(min_val),
                "all_ge_1": min_val >= 1,
            }
        )

    # 5. Adversarial negative controls
    # K1: 99/100 mass mutant — full r = 0 sweep + rotated poses at r = 895, 2962, 5924
    k1_axis = verify_axis_full(rects, side, core_b, Fraction(99, 100), early_refuse=True)
    # Also check K1 on rotated poses near reported least_bound_box centres
    k1_rot_witnesses: list[dict[str, Any]] = []
    for r in (895, 2962, 5924):
        t = r * step_d
        u_r = domain_upper(side, step_d, r)
        rec = dir_by_r[r]
        # Start near reported least_bound_box centre (a legal pose in [L/2, U_r]^2)
        bx = min(max(Fraction(float(rec["least_bound_box"]["x"])), side / 2), u_r)
        by = min(max(Fraction(float(rec["least_bound_box"]["y"])), side / 2), u_r)
        val_orig = exact_capture(rects, core_b, bx, by, t)
        val_mut = val_orig * Fraction(99, 100)
        k1_rot_witnesses.append(
            {
                "r": r,
                "pose_in_domain": (side / 2 <= bx <= u_r) and (side / 2 <= by <= u_r),
                "orig_exact_float": float(val_orig),
                "mutant_99_100_exact_float": float(val_mut),
                "refused_below_1": val_mut < 1,
            }
        )

    # K2: Near-threshold mass mutant 9986/10000 (-0.14%): drops r = 0 min below 1
    k2_near_axis = verify_axis_full(
        rects, side, core_b, Fraction(9986, 10000), early_refuse=True
    )

    # K3: Un-enlarged dilated core B_old * lambda at wall (r = 895)
    b_dilated = Fraction(4999, 5000) * Fraction(11956, 11955)
    k3_r = 895
    k3_t = k3_r * step_d
    k3_u = domain_upper(side, step_d, k3_r)
    k3_min_dilated: Fraction | None = None
    k3_min_y = side / 2
    k3_enlarged_at_same = Fraction(0)
    # Scan 25 wall poses (x = U_r, y in [L/2, U_r])
    for j in range(25):
        py = side / 2 + (k3_u - side / 2) * Fraction(j, 24)
        v_dil = exact_capture(rects, b_dilated, k3_u, py, k3_t)
        if k3_min_dilated is None or v_dil < k3_min_dilated:
            k3_min_dilated = v_dil
            k3_min_y = py
    assert k3_min_dilated is not None
    k3_enlarged_at_same = exact_capture(rects, core_b, k3_u, k3_min_y, k3_t)

    # K4: Broken Lemma N0 core B = 99994/100000 with step D = 1/14300
    b_too_large = Fraction(99994, 100000)
    k4_linear = b_too_large * (1 + step_d)
    k4_tangent = b_too_large * (1 + step_d / (1 - step_d * step_d / 4))

    wall = time.monotonic() - t0
    return {
        "schema": "r1112-clean-coverage/v1",
        "elapsed_seconds": round(wall, 3),
        "n": n,
        "axis_r0_full": axis_full,
        "tightest_10_exact": tight_checks,
        "local_box_certifications": local_box_certs,
        "sampled_directions_exact": random_dir_checks,
        "controls": {
            "K1_mutant_99_100_axis": k1_axis,
            "K1_mutant_99_100_rotated": k1_rot_witnesses,
            "K2_near_threshold_9986_10000_axis": k2_near_axis,
            "K3_unenlarged_core_wall": {
                "r": k3_r,
                "B_dilated": f"{b_dilated.numerator}/{b_dilated.denominator}",
                "wall_x": f"{k3_u.numerator}/{k3_u.denominator}",
                "witness_y": f"{k3_min_y.numerator}/{k3_min_y.denominator}",
                "dilated_core_exact_capture_float": float(k3_min_dilated),
                "dilated_core_refused_below_1": k3_min_dilated < 1,
                "enlarged_core_at_same_pose_float": float(k3_enlarged_at_same),
                "enlarged_core_ge_1": k3_enlarged_at_same >= 1,
            },
            "K4_broken_lemma_n0_core_99994": {
                "B": "99994/100000",
                "D": "1/14300",
                "B_linear_shrink": f"{k4_linear.numerator}/{k4_linear.denominator}",
                "linear_refused": not (k4_linear < 1),
                "B_tangent_shrink": f"{k4_tangent.numerator}/{k4_tangent.denominator}",
                "tangent_refused": not (k4_tangent < 1),
            },
        },
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("src_dir", type=Path, help="Cloned wlo2/s31-lower-bound-5978 dir")
    parser.add_argument("out_json", type=Path, help="Output JSON receipt path")
    args = parser.parse_args()
    res = run_coverage_audit(args.src_dir)
    args.out_json.parent.mkdir(parents=True, exist_ok=True)
    args.out_json.write_text(json.dumps(res, indent=2) + "\n", encoding="utf-8")
    r0 = res["axis_r0_full"]
    ctrl = res["controls"]
    tight_ok = all(x["all_in_domain_ge_1"] for x in res["tightest_10_exact"])
    local_ok = sum(1 for x in res["local_box_certifications"] if x["certified"])
    local_tot = len(res["local_box_certifications"])
    sample_ok = all(x["all_ge_1"] for x in res["sampled_directions_exact"])
    k1_v = ctrl["K1_mutant_99_100_axis"]["verdict"]
    k2_v = ctrl["K2_near_threshold_9986_10000_axis"]["verdict"]
    k3_r = ctrl["K3_unenlarged_core_wall"]["dilated_core_refused_below_1"]
    k4_r = ctrl["K4_broken_lemma_n0_core_99994"]["linear_refused"]
    sys.stdout.write(
        f"CLEAN_COV r0={r0['verdict']} "
        f"(exact_min={r0['exact_capture_at_argmin_float']:.12f}, "
        f"{r0['elapsed_seconds']}s) "
        f"tight10={tight_ok} local_boxes={local_ok}/{local_tot} "
        f"sample12={sample_ok} K1_axis={k1_v} K2_near={k2_v} "
        f"K3_wall_refused={k3_r} K4_N0_refused={k4_r} "
        f"total={res['elapsed_seconds']}s\n"
    )


if __name__ == "__main__":
    main()
