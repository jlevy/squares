"""Clean-room exact rational branch-and-bound checker for the 32-mark cover property (issue #1130).

Proves that every unit square contained in [0, B]^2 (B = 71339/12500) at any angle theta in [0, pi/2]
has at least one of the 32 marks within rho = 9999/20000 of its center in the square's own L_inf norm.
"""

from __future__ import annotations

import json
import time
from collections import deque
from fractions import Fraction
from math import lcm
from pathlib import Path

SOURCE_REPO = Path("/Volumes/spud-ext3/squares-intake-2026-12-06/sources/wlo2-1130")
OUT_JSON = Path(
    "/Volumes/spud-ext3/squares-intake-2026-12-06/staging/review-1130/"
    "packing/resources/web/wlo2-n27-1130-review-2026-12-06/out/marks_cover.json"
)


def trig_rat(t: Fraction) -> tuple[int, int, int]:
    """Return exact (C, S, R) with cos(theta)=C/R, sin(theta)=S/R for t = tan(theta/2)."""
    p = t.numerator
    q = t.denominator
    return (q * q - p * p, 2 * p * q, q * q + p * p)


def max_abs_dot_le_rho_scaled(
    dx: int,
    dy: int,
    c0: int,
    s0: int,
    r0: int,
    c1: int,
    s1: int,
    r1: int,
    rho_num: int,
    rho_den: int,
    coord_scale: int,
) -> bool:
    """Exact test: max_{theta in [theta0, theta1]} |u(theta) . (dx, dy) / coord_scale| <= rho_num/rho_den.

    Here u(theta) = (cos theta, sin theta), u0 = (c0/r0, s0/r0), u1 = (c1/r1, s1/r1),
    0 <= theta0 <= theta1 <= pi/2.
    """
    # Check if critical point of g(theta) = dx cos + dy sin lies in [theta0, theta1].
    # g'(theta) = dy cos - dx sin = u(theta) x (dx, dy).
    # u0 x w = c0*dy - s0*dx (scaled by r0 > 0)
    # w x u1 = dx*s1 - dy*c1 (scaled by r1 > 0)
    # Note u0 x u1 = sin(theta1 - theta0) >= 0.
    # w or -w is in closed cone(u0, u1) iff (u0 x w) and (w x u1) have same sign (or either is 0).
    cross0 = c0 * dy - s0 * dx
    cross1 = dx * s1 - dy * c1
    if cross0 * cross1 >= 0:
        # Critical value is sqrt(dx^2 + dy^2) / coord_scale <= rho_num / rho_den
        lhs = (dx * dx + dy * dy) * (rho_den * rho_den)
        rhs = (rho_num * rho_num) * (coord_scale * coord_scale)
        return lhs <= rhs
    # Strictly monotone on [theta0, theta1]: max is at endpoints.
    # |dx*c0 + dy*s0| / (coord_scale * r0) <= rho_num / rho_den
    if abs(dx * c0 + dy * s0) * rho_den > rho_num * coord_scale * r0:
        return False
    return abs(dx * c1 + dy * s1) * rho_den <= rho_num * coord_scale * r1


def cell_captured_by_mark(
    x0: int,
    x1: int,
    y0: int,
    y1: int,
    mx: int,
    my: int,
    c0: int,
    s0: int,
    r0: int,
    c1: int,
    s1: int,
    r1: int,
    rho_num: int,
    rho_den: int,
    coord_scale: int,
) -> bool:
    """Return True iff mark (mx, my) captures every center in [x0,x1]x[y0,y1] across [theta0, theta1].

    By convexity of d -> max(|u.d|, |v.d|), checking the 4 corners of d = m - c suffices.
    """
    corners = (
        (mx - x0, my - y0),
        (mx - x0, my - y1),
        (mx - x1, my - y0),
        (mx - x1, my - y1),
    )
    for dx, dy in corners:
        # u(theta) . (dx, dy)
        if not max_abs_dot_le_rho_scaled(
            dx, dy, c0, s0, r0, c1, s1, r1, rho_num, rho_den, coord_scale
        ):
            return False
        # v(theta) . (dx, dy) = (-sin theta)*dx + (cos theta)*dy = u(theta) . (dy, -dx)
        if not max_abs_dot_le_rho_scaled(
            dy, -dx, c0, s0, r0, c1, s1, r1, rho_num, rho_den, coord_scale
        ):
            return False
    return True


def pose_covered_exact(
    x: Fraction,
    y: Fraction,
    t: Fraction,
    marks: list[tuple[Fraction, Fraction]],
    rho: Fraction,
) -> bool:
    """Exact rational check whether unit square at (x, y, tan(theta/2)=t) has a mark within rho."""
    c, s, r = trig_rat(t)
    cos_t = Fraction(c, r)
    sin_t = Fraction(s, r)
    for mx, my in marks:
        dx = mx - x
        dy = my - y
        u_dot = abs(dx * cos_t + dy * sin_t)
        v_dot = abs(-dx * sin_t + dy * cos_t)
        if u_dot <= rho and v_dot <= rho:
            return True
    return False


def pose_in_board_exact(x: Fraction, y: Fraction, t: Fraction, side: Fraction) -> bool:
    c, s, r = trig_rat(t)
    h = Fraction(c + s, 2 * r)
    return h <= x <= side - h and h <= y <= side - h


def check_cover(
    side: Fraction,
    rho: Fraction,
    marks: list[tuple[Fraction, Fraction]],
    initial_angle_bins: int = 64,
    max_depth: int = 34,
    use_bfs: bool = False,
) -> dict[str, object]:
    """Exact branch-and-bound over t in [0, 1] and (x, y) in [h_min, side - h_min]^2.

    Every coordinate is represented as exact integer over coord_scale * 2^depth.
    If an uncovered center is found, returns status='UNCOVERED' with an exact witness.
    """
    t0_wall = time.perf_counter()

    # Common integer denominator for side and marks
    base_den = side.denominator
    for mx, my in marks:
        base_den = lcm(base_den, mx.denominator, my.denominator)

    rho_num = rho.numerator
    rho_den = rho.denominator

    # Stack entries: (t_lo, t_hi, x0, x1, y0, y1, shift, depth)
    # where actual coordinate is integer / (base_den << shift)
    # Wait: simplify by working directly in a fixed fine shift? No, adaptive shift is exact and tiny!
    # Even simpler: maintain shift per cell, scaling marks on demand or precomputing per shift.
    marks_by_shift: dict[int, list[tuple[int, int]]] = {}

    def get_marks_scaled(shift: int) -> list[tuple[int, int]]:
        m = marks_by_shift.get(shift)
        if m is None:
            sc = base_den << shift
            m = [(int(mx * sc), int(my * sc)) for mx, my in marks]
            marks_by_shift[shift] = m
        return m

    side_base = int(side * base_den)
    captured_cells = 0
    max_depth_reached = 0
    angle_splits = 0
    spatial_splits = 0

    # Initialize stack with uniform bins in t in [0, 1]
    # Because [0, pi/2] covers all unit-square orientations by 4-fold symmetry.
    stack: deque[tuple[Fraction, Fraction, int, int, int, int, int, int]] = deque()
    for k in range(initial_angle_bins - 1, -1, -1):
        ta = Fraction(k, initial_angle_bins)
        tb = Fraction(k + 1, initial_angle_bins)
        c0, s0, r0 = trig_rat(ta)
        c1, s1, r1 = trig_rat(tb)
        # h_min = min((c0+s0)/(2*r0), (c1+s1)/(2*r1))
        h0 = Fraction(c0 + s0, 2 * r0)
        h1 = Fraction(c1 + s1, 2 * r1)
        h_min = min(h0, h1)
        # Conservative outward box on base_den grid: floor(h_min * base_den) to ceil((side - h_min)*base_den)
        lo_num = (h_min * base_den).numerator
        lo_den = (h_min * base_den).denominator
        lo_int = lo_num // lo_den  # floor
        hi_int = side_base - lo_int  # >= ceil((side - h_min)*base_den) since side_base is exact
        stack.append((ta, tb, lo_int, hi_int, lo_int, hi_int, 0, 0))

    trig_cache: dict[Fraction, tuple[int, int, int]] = {}

    def get_trig(t: Fraction) -> tuple[int, int, int]:
        v = trig_cache.get(t)
        if v is None:
            v = trig_rat(t)
            trig_cache[t] = v
        return v

    while stack:
        ta, tb, x0, x1, y0, y1, shift, depth = stack.popleft() if use_bfs else stack.pop()
        max_depth_reached = max(max_depth_reached, depth)
        c0, s0, r0 = get_trig(ta)
        c1, s1, r1 = get_trig(tb)
        sc = base_den << shift
        m_list = get_marks_scaled(shift)

        # Quick bounding check: filter candidate marks whose center is within (rho + half-diag) of box
        cx2 = x0 + x1
        cy2 = y0 + y1
        # Max L_inf distance from box center to any point in box + sqrt(2)*rho <= 0.72 * sc + half_w
        # Safe generous filter: |2*mx - (x0+x1)| <= (x1-x0) + 2 * ceil(sqrt(2)*rho * sc)
        # Since sqrt(2) < 3/2, (3 * rho_num * sc) // rho_den + 2 is always >= 2*sqrt(2)*rho*sc.
        pad = (3 * rho_num * sc) // rho_den + 2
        wx = (x1 - x0) + pad
        wy = (y1 - y0) + pad

        captured = False
        for mx, my in m_list:
            if abs(2 * mx - cx2) > wx or abs(2 * my - cy2) > wy:
                continue
            if cell_captured_by_mark(
                x0, x1, y0, y1, mx, my, c0, s0, r0, c1, s1, r1, rho_num, rho_den, sc
            ):
                captured = True
                break
        if captured:
            captured_cells += 1
            continue

        # Test clamped midpoint and cell corners as exact counterexample witnesses!
        tm = (ta + tb) / 2
        cm, sm, rm = get_trig(tm)
        hm = Fraction(cm + sm, 2 * rm)
        xm = Fraction(x0 + x1, 2 * sc)
        ym = Fraction(y0 + y1, 2 * sc)
        # Clamp into exact valid board region [hm, side - hm]
        c_xm = min(max(xm, hm), side - hm)
        c_ym = min(max(ym, hm), side - hm)
        if not pose_covered_exact(c_xm, c_ym, tm, marks, rho):
            elapsed = time.perf_counter() - t0_wall
            return {
                "status": "UNCOVERED",
                "witness": {
                    "x": str(c_xm),
                    "y": str(c_ym),
                    "t": str(tm),
                    "x_float": float(c_xm),
                    "y_float": float(c_ym),
                    "t_float": float(tm),
                },
                "captured_cells": captured_cells,
                "max_depth": max_depth_reached,
                "elapsed_s": round(elapsed, 3),
            }

        if depth >= max_depth:
            elapsed = time.perf_counter() - t0_wall
            return {
                "status": "MAX_DEPTH_EXCEEDED",
                "captured_cells": captured_cells,
                "max_depth": max_depth_reached,
                "elapsed_s": round(elapsed, 3),
            }

        # Decide whether to split angle or spatial dimension:
        # Spatial width in real units: (x1 - x0) / sc; angle arc in real units: ~ 2*(tb - ta)/(1 + tm^2) <= 2*(tb - ta).
        # At radius rho <= 0.5, angular displacement is <= 0.5 * 2 * (tb - ta) = tb - ta.
        dx_f = (x1 - x0) / sc
        dy_f = (y1 - y0) / sc
        dt_f = float(tb - ta)

        if dt_f >= dx_f and dt_f >= dy_f:
            angle_splits += 1
            # Tighten spatial box to each child's exact h_min!
            for sub_a, sub_b in ((tm, tb), (ta, tm)):
                ca, sa, ra = get_trig(sub_a)
                cb, sb, rb = get_trig(sub_b)
                ha = Fraction(ca + sa, 2 * ra)
                hb = Fraction(cb + sb, 2 * rb)
                h_sub = min(ha, hb)
                lo_sub = (h_sub * sc).numerator // (h_sub * sc).denominator
                hi_sub = (side_base << shift) - lo_sub
                nx0 = max(x0, lo_sub)
                nx1 = min(x1, hi_sub)
                ny0 = max(y0, lo_sub)
                ny1 = min(y1, hi_sub)
                if nx0 <= nx1 and ny0 <= ny1:
                    stack.append((sub_a, sub_b, nx0, nx1, ny0, ny1, shift, depth + 1))
        elif dx_f >= dy_f:
            spatial_splits += 1
            if (x0 + x1) & 1:
                x0 *= 2
                x1 *= 2
                y0 *= 2
                y1 *= 2
                shift += 1
            xm_i = (x0 + x1) // 2
            stack.append((ta, tb, xm_i, x1, y0, y1, shift, depth + 1))
            stack.append((ta, tb, x0, xm_i, y0, y1, shift, depth + 1))
        else:
            spatial_splits += 1
            if (y0 + y1) & 1:
                x0 *= 2
                x1 *= 2
                y0 *= 2
                y1 *= 2
                shift += 1
            ym_i = (y0 + y1) // 2
            stack.append((ta, tb, x0, x1, ym_i, y1, shift, depth + 1))
            stack.append((ta, tb, x0, x1, y0, ym_i, shift, depth + 1))

    elapsed = time.perf_counter() - t0_wall
    return {
        "status": "COVERED",
        "captured_cells": captured_cells,
        "angle_splits": angle_splits,
        "spatial_splits": spatial_splits,
        "max_depth": max_depth_reached,
        "elapsed_s": round(elapsed, 3),
    }


def main() -> None:
    boards = json.loads((SOURCE_REPO / "data" / "boards.json").read_text(encoding="utf-8"))
    cfg = boards["rack_27"]
    side = Fraction(cfg["side"])
    rho = Fraction(cfg["rho"])
    marks = [(Fraction(x), Fraction(y)) for x, y in cfg["marks"]]

    assert len(marks) == 32
    assert len(set(marks)) == 32, "duplicate marks!"
    # Check H = 5 + sqrt(2)/2 < side: (2*side - 10)^2 > 2
    lhs_h = (2 * side - 10) ** 2
    assert lhs_h > 2, "board side is NOT > 5 + sqrt(2)/2!"

    main_res = check_cover(side, rho, marks, initial_angle_bins=64)
    print("MAIN:", main_res)

    controls: list[dict[str, object]] = []
    for drop_idx in (0, 5, 13, 31):
        sub_marks = [m for i, m in enumerate(marks) if i != drop_idx]
        res = check_cover(side, rho, sub_marks, initial_angle_bins=16, use_bfs=True)
        controls.append({"control": f"drop_mark_{drop_idx}", **res})
        print(f"CTRL drop_mark_{drop_idx}:", res["status"], res.get("witness"))

    res_rho = check_cover(side, Fraction(49, 100), marks, initial_angle_bins=16, use_bfs=True)
    controls.append({"control": "rho_49_100", **res_rho})
    print("CTRL rho=49/100:", res_rho["status"], res_rho.get("witness"))

    res_side = check_cover(
        side + Fraction(1, 10), rho, marks, initial_angle_bins=16, use_bfs=True
    )
    controls.append({"control": "side_plus_0.1", **res_side})
    print("CTRL side+0.1:", res_side["status"], res_side.get("witness"))

    out = {
        "side": str(side),
        "rho": str(rho),
        "marks_count": len(marks),
        "side_gt_H_check": {"(2*side-10)^2": str(lhs_h), "gt_2": lhs_h > 2},
        "main_cover": main_res,
        "controls": controls,
    }
    OUT_JSON.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
