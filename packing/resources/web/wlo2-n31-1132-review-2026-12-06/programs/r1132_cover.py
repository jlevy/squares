"""Clean-room exact rational verifier for Bentz's 33-mark cover premise on [0, 6]^2.

Independently verifies that every closed unit square lying in [0, 6]^2 (hence in
particular strictly inside (0, 6)^2) contains at least one of the 33 marks in
data/marks.json, using exact rational arithmetic (fractions.Fraction):

1. Mirror symmetry x -> 6 - x preserves the 33 marks and maps theta -> pi/2 - theta,
   reducing theta in [0, pi/2] to theta in [0, pi/4], i.e. t = tan(theta/2) in [0, 5/12]
   (since (1 + 5/12)^2 = 289/144 > 2, so 5/12 > sqrt(2) - 1).
2. Near-axis band t in [0, 1/16]: elementary horizontal-chord lemma. Since c(t) - s(t)
   is strictly decreasing on [0, 1] and c(1/16) - s(1/16) = 223/257 > 17/20 and
   c(1/16) = 255/257 > 7/8, every unit square in [0, 6]^2 has center within
   (c(t) - s(t))/2 of one of the 6 horizontal mark rows y_i = 7/8 + (17/20)(i - 1),
   so that row intersects the square in a closed horizontal chord [xL, xR] subset [0, 6]
   of length 1/c(t) >= 1, which necessarily contains a mark of that row.
3. Tilted band t in [1/16, 5/12]: exact rational rotated-frame sweep-line cover.
   On each t-bin [t0, t1], let u_m = u((t0+t1)/2) and let {u0, u1, w} be the exact
   outer tangent-triangle enclosure of the unit-circle arc. With inflation factor
   infl = max_{v in {u0, u1, w}} (|v.u_m| + |v.rot90(u_m)|) and r_in = 1/(2*infl),
   each mark m captures the exact rotated axis-aligned square
   [X_m - r_in, X_m + r_in] x [Y_m - r_in, Y_m + r_in] in (u_m, rot90(u_m)) coordinates.
   A 1D sweep over X-slabs verifies that every uncovered (X, Y)-gap lies strictly
   outside the feasible center square [h_min, 6 - h_min]^2 (bisecting t if needed).
"""

from __future__ import annotations

import json
import sys
import time
from dataclasses import dataclass
from fractions import Fraction
from itertools import pairwise
from pathlib import Path

Vec = tuple[Fraction, Fraction]


def parse_frac(text: str) -> Fraction:
    return Fraction(text.strip())


def load_marks(marks_path: Path) -> list[Vec]:
    data = json.loads(marks_path.read_text(encoding="utf-8"))
    raw: list[list[str]] = data["marks"]
    return [(parse_frac(x), parse_frac(y)) for x, y in raw]


def expected_bentz_marks() -> list[Vec]:
    pts: list[Vec] = []
    for row_idx in range(1, 7):
        y = Fraction(7, 8) + Fraction(17, 20) * (row_idx - 1)
        if row_idx % 2 == 1:
            xs = [Fraction(k, 1) for k in range(1, 6)]
        else:
            xs = [Fraction(2 * k - 1, 2) for k in range(1, 7)]
        for x in xs:
            pts.append((x, y))
    pts.sort(key=lambda p: (p[0], p[1]))
    return pts


def unit_vec(t: Fraction) -> Vec:
    den = 1 + t * t
    return ((1 - t * t) / den, (2 * t) / den)


def rot90(v: Vec) -> Vec:
    return (-v[1], v[0])


def half_extent(t: Fraction) -> Fraction:
    c, s = unit_vec(t)
    return (c + s) / 2


def arc_hull_vectors(t0: Fraction, t1: Fraction) -> tuple[Vec, Vec, Vec]:
    u0 = unit_vec(t0)
    u1 = unit_vec(t1)
    if t0 == t1:
        return (u0, u1, u0)
    det = u0[0] * u1[1] - u0[1] * u1[0]
    w = ((u1[1] - u0[1]) / det, (u0[0] - u1[0]) / det)
    return (u0, u1, w)


def pose_covered(
    marks: list[Vec],
    t: Fraction,
    cx: Fraction,
    cy: Fraction,
    half_side: Fraction,
) -> bool:
    u = unit_vec(t)
    v = rot90(u)
    for mx, my in marks:
        dx = mx - cx
        dy = my - cy
        if abs(u[0] * dx + u[1] * dy) <= half_side and abs(v[0] * dx + v[1] * dy) <= half_side:
            return True
    return False


def pose_in_board(
    t: Fraction,
    cx: Fraction,
    cy: Fraction,
    board_side: Fraction,
    half_side: Fraction,
    strict: bool,
) -> bool:
    c, s = unit_vec(t)
    h = half_side * (c + s)
    if strict:
        return h < cx < board_side - h and h < cy < board_side - h
    return h <= cx <= board_side - h and h <= cy <= board_side - h


def verify_near_axis_chord_band(marks: list[Vec], t_cut: Fraction) -> dict[str, object]:
    """Verify the exact horizontal-chord lemma on t in [0, t_cut] for [0, 6]^2."""
    c_cut, s_cut = unit_vec(t_cut)
    assert Fraction(0) < t_cut <= Fraction(1, 1)
    rows_by_y: dict[Fraction, list[Fraction]] = {}
    for x, y in marks:
        rows_by_y.setdefault(y, []).append(x)
    ys = sorted(rows_by_y.keys())
    assert len(ys) == 6
    for y in ys:
        xs = sorted(rows_by_y[y])
        assert xs[0] <= Fraction(1, 1)
        assert Fraction(6, 1) - xs[-1] <= Fraction(1, 1)
        for a, b in pairwise(xs):
            assert b - a <= Fraction(1, 1)
    max_gap = max(b - a for a, b in pairwise(ys))
    assert ys[0] <= c_cut and Fraction(6, 1) - ys[-1] <= c_cut and max_gap <= c_cut - s_cut
    return {
        "t_cut": str(t_cut),
        "c_at_t_cut": str(c_cut),
        "s_at_t_cut": str(s_cut),
        "c_minus_s_at_t_cut": str(c_cut - s_cut),
        "y_min": str(ys[0]),
        "six_minus_y_max": str(Fraction(6, 1) - ys[-1]),
        "max_row_gap": str(max_gap),
        "status": "PROVED_FOR_CLOSED_0_6",
    }


def feasible_y_interval_at_x(
    X: Fraction,
    cm: Fraction,
    sm: Fraction,
    lo: Fraction,
    hi: Fraction,
) -> tuple[Fraction, Fraction] | None:
    """Exact Y-interval of {(X, Y) : cx = cm*X - sm*Y in [lo, hi], cy = sm*X + cm*Y in [lo, hi]}.

    Assumes cm > 0 and sm > 0.
    """
    # cm*X - sm*Y in [lo, hi]  =>  (cm*X - hi)/sm <= Y <= (cm*X - lo)/sm
    # sm*X + cm*Y in [lo, hi]  =>  (lo - sm*X)/cm <= Y <= (hi - sm*X)/cm
    y_lo = max((cm * X - hi) / sm, (lo - sm * X) / cm)
    y_hi = min((cm * X - lo) / sm, (hi - sm * X) / cm)
    if y_lo > y_hi:
        return None
    return (y_lo, y_hi)


def merge_intervals(intervals: list[tuple[Fraction, Fraction]]) -> list[tuple[Fraction, Fraction]]:
    if not intervals:
        return []
    ivs = sorted(intervals)
    merged: list[tuple[Fraction, Fraction]] = [ivs[0]]
    for a, b in ivs[1:]:
        pa, pb = merged[-1]
        if a <= pb:
            if b > pb:
                merged[-1] = (pa, b)
        else:
            merged.append((a, b))
    return merged


def check_t_bin_sweep(
    marks: list[Vec],
    t0: Fraction,
    t1: Fraction,
    board_side: Fraction,
    square_side: Fraction,
    strict_interior: bool,
) -> tuple[bool, dict[str, str] | None]:
    """Verify via exact X-sweep in midpoint frame that all feasible centers are covered on [t0, t1].

    Returns (covered_ok, counterexample_pose_if_found).
    """
    tm = (t0 + t1) / 2
    um = unit_vec(tm)
    cm, sm = um
    assert cm > 0 and sm > 0
    u_hull = arc_hull_vectors(t0, t1)
    infl = max(abs(vx * cm + vy * sm) + abs(-vx * sm + vy * cm) for vx, vy in u_hull)
    r_in = square_side / (2 * infl)
    h_min = min(half_extent(t0), half_extent(t1)) * square_side
    lo = h_min
    hi = board_side - h_min
    if lo >= hi:
        return (True, None)

    # Rotate marks into (u_m, rot90(u_m)) coordinates: X = cm*x + sm*y, Y = -sm*x + cm*y.
    rects: list[tuple[Fraction, Fraction, Fraction, Fraction]] = []
    xs_set: set[Fraction] = set()
    for mx, my in marks:
        xm = cm * mx + sm * my
        ym = -sm * mx + cm * my
        rects.append((xm - r_in, xm + r_in, ym - r_in, ym + r_in))
        xs_set.add(xm - r_in)
        xs_set.add(xm + r_in)

    # Add X-coordinates of the 4 corners of feasible square [lo, hi]^2
    corners = [(lo, lo), (lo, hi), (hi, lo), (hi, hi)]
    corner_xs = [cm * x + sm * y for x, y in corners]
    x_min_f = min(corner_xs)
    x_max_f = max(corner_xs)
    for cx_v in corner_xs:
        xs_set.add(cx_v)

    xs = sorted(x for x in xs_set if x_min_f <= x <= x_max_f)
    half_side = square_side / 2

    for xa, xb in pairwise(xs):
        if xa == xb:
            continue
        iv_a = feasible_y_interval_at_x(xa, cm, sm, lo, hi)
        iv_b = feasible_y_interval_at_x(xb, cm, sm, lo, hi)
        if iv_a is None and iv_b is None:
            continue
        assert iv_a is not None and iv_b is not None
        # Because feasible region F is a convex polygon with no corner strictly inside (xa, xb),
        # its boundary Y_lo(X) and Y_hi(X) are linear on [xa, xb], so F cap ([xa, xb] x R)
        # is a trapezoid contained in [xa, xb] x [min(iv_a[0], iv_b[0]), max(iv_a[1], iv_b[1])].
        y_lo_slab = min(iv_a[0], iv_b[0])
        y_hi_slab = max(iv_a[1], iv_b[1])

        active_y = [(ry0, ry1) for rx0, rx1, ry0, ry1 in rects if rx0 <= xa and rx1 >= xb]
        merged = merge_intervals(active_y)

        # Check if merged covers [y_lo_slab, y_hi_slab]; if any gap remains, check exact trapezoid intersection!
        gaps: list[tuple[Fraction, Fraction]] = []
        cur = y_lo_slab
        for ma, mb in merged:
            if mb <= cur:
                continue
            if ma > cur:
                gaps.append((cur, min(ma, y_hi_slab)))
            if mb >= y_hi_slab:
                cur = y_hi_slab
                break
            cur = mb
        if cur < y_hi_slab:
            gaps.append((cur, y_hi_slab))

        if not gaps:
            continue

        # Check each gap [ga, gb] against the exact trapezoid between (xa, iv_a) and (xb, iv_b):
        # The trapezoid is bounded below by segment from (xa, iv_a[0]) to (xb, iv_b[0])
        # and above by segment from (xa, iv_a[1]) to (xb, iv_b[1]).
        # A horizontal strip Y in [ga, gb] intersects the trapezoid iff
        # max(ga, y_lo(X)) <= min(gb, y_hi(X)) for some X in [xa, xb].
        # Since y_lo(X) and y_hi(X) are linear, check at both endpoints AND where they cross ga/gb.
        for ga, gb in gaps:
            # Check if gap is strictly above y_hi on [xa, xb] or strictly below y_lo on [xa, xb]
            if ga > max(iv_a[1], iv_b[1]) or gb < min(iv_a[0], iv_b[0]):
                continue
            # Find X-interval within [xa, xb] where y_lo(X) <= gb AND y_hi(X) >= ga
            x_ok_lo = xa
            x_ok_hi = xb
            # Condition 1: y_lo(X) <= gb (linear between iv_a[0] at xa and iv_b[0] at xb)
            ya0, yb0 = iv_a[0], iv_b[0]
            if ya0 > gb and yb0 > gb:
                continue
            if ya0 > gb and yb0 <= gb:
                x_cross = xa + (xb - xa) * (ya0 - gb) / (ya0 - yb0)
                x_ok_lo = max(x_ok_lo, x_cross)
            elif ya0 <= gb and yb0 > gb:
                x_cross = xa + (xb - xa) * (gb - ya0) / (yb0 - ya0)
                x_ok_hi = min(x_ok_hi, x_cross)

            # Condition 2: y_hi(X) >= ga
            ya1, yb1 = iv_a[1], iv_b[1]
            if ya1 < ga and yb1 < ga:
                continue
            if ya1 < ga and yb1 >= ga:
                x_cross = xa + (xb - xa) * (ga - ya1) / (yb1 - ya1)
                x_ok_lo = max(x_ok_lo, x_cross)
            elif ya1 >= ga and yb1 < ga:
                x_cross = xa + (xb - xa) * (ya1 - ga) / (ya1 - yb1)
                x_ok_hi = min(x_ok_hi, x_cross)

            if x_ok_lo > x_ok_hi:
                continue
            if strict_interior and x_ok_lo == x_ok_hi:
                continue

            # Genuine uncovered gap inside F for this inner approximation!
            # Test the midpoint of the gap at tm as an exact counterexample!
            x_test = (x_ok_lo + x_ok_hi) / 2
            iv_test = feasible_y_interval_at_x(x_test, cm, sm, lo, hi)
            if iv_test is not None:
                y_lo_t = max(ga, iv_test[0])
                y_hi_t = min(gb, iv_test[1])
                if y_lo_t <= y_hi_t:
                    y_test = (y_lo_t + y_hi_t) / 2
                    cx = cm * x_test - sm * y_test
                    cy = sm * x_test + cm * y_test
                    if pose_in_board(tm, cx, cy, board_side, half_side, strict_interior) and not pose_covered(
                        marks, tm, cx, cy, half_side
                    ):
                            return (
                                False,
                                {
                                    "t": str(tm),
                                    "cx": str(cx),
                                    "cy": str(cy),
                                    "board_side": str(board_side),
                                    "square_side": str(square_side),
                                    "strict_interior": str(strict_interior),
                                },
                            )
            return (False, None)

    return (True, None)


@dataclass
class SweepResult:
    status: str
    bins_proved: int
    max_depth: int
    uncovered_pose: dict[str, str] | None
    elapsed_seconds: float


def check_cover_sweep(
    marks: list[Vec],
    t_lo: Fraction,
    t_hi: Fraction,
    board_side: Fraction = Fraction(6, 1),
    square_side: Fraction = Fraction(1, 1),
    strict_interior: bool = False,
    max_depth_limit: int = 16,
) -> SweepResult:
    start = time.perf_counter()
    stack: list[tuple[Fraction, Fraction, int]] = [(t_lo, t_hi, 0)]
    bins_proved = 0
    max_depth = 0
    while stack:
        a, b, depth = stack.pop()
        max_depth = max(max_depth, depth)
        ok, cex = check_t_bin_sweep(marks, a, b, board_side, square_side, strict_interior)
        if ok:
            bins_proved += 1
            continue
        if cex is not None:
            return SweepResult(
                status="UNCOVERED_POSE_FOUND",
                bins_proved=bins_proved,
                max_depth=max_depth,
                uncovered_pose=cex,
                elapsed_seconds=time.perf_counter() - start,
            )
        if depth >= max_depth_limit:
            return SweepResult(
                status="MAX_DEPTH_EXCEEDED",
                bins_proved=bins_proved,
                max_depth=max_depth,
                uncovered_pose=None,
                elapsed_seconds=time.perf_counter() - start,
            )
        mid = (a + b) / 2
        stack.append((mid, b, depth + 1))
        stack.append((a, mid, depth + 1))

    return SweepResult(
        status="COVERED",
        bins_proved=bins_proved,
        max_depth=max_depth,
        uncovered_pose=None,
        elapsed_seconds=time.perf_counter() - start,
    )


def verify_uncovered_witness(
    marks: list[Vec],
    t: Fraction,
    cx: Fraction,
    cy: Fraction,
    board_side: Fraction,
    square_side: Fraction,
    strict_interior: bool,
) -> bool:
    half_side = square_side / 2
    return pose_in_board(t, cx, cy, board_side, half_side, strict_interior) and not pose_covered(
        marks, t, cx, cy, half_side
    )


def main() -> int:
    source_root = Path(sys.argv[1])
    out_path = Path(sys.argv[2])

    marks = load_marks(source_root / "data" / "marks.json")
    expected = expected_bentz_marks()
    assert len(marks) == 33 and marks == expected

    mark_set = set(marks)
    mirror_ok = all((Fraction(6, 1) - x, y) in mark_set for x, y in marks)
    assert mirror_ok

    t_max = Fraction(5, 12)
    assert (1 + t_max) ** 2 > 2
    t_cut = Fraction(1, 16)

    near_axis = verify_near_axis_chord_band(marks, t_cut)
    tilted_closed = check_cover_sweep(
        marks, t_cut, t_max, Fraction(6, 1), Fraction(1, 1), strict_interior=False
    )

    controls: list[dict[str, object]] = []

    # 1. Square of side 999/1000 strictly inside (0, 6)^2 near bottom-left corner
    eps = Fraction(1, 1000)
    w_t = Fraction(0, 1)
    w_cx = Fraction(1, 2) - eps / 4
    w_cy = Fraction(1, 2) - eps / 4
    assert verify_uncovered_witness(marks, w_t, w_cx, w_cy, Fraction(6, 1), Fraction(1, 1) - eps, True)
    controls.append(
        {
            "name": "square_side_999_1000_strict_interior",
            "status": "UNCOVERED_POSE_FOUND",
            "uncovered_pose": {"t": str(w_t), "cx": str(w_cx), "cy": str(w_cy)},
        }
    )

    # 2. Enlarged board 601/100
    w_cx_big = Fraction(5505, 1000)
    w_cy_big = Fraction(505, 1000)
    assert verify_uncovered_witness(marks, Fraction(0, 1), w_cx_big, w_cy_big, Fraction(601, 100), Fraction(1, 1), True)
    controls.append(
        {
            "name": "board_601_100_strict_interior",
            "status": "UNCOVERED_POSE_FOUND",
            "uncovered_pose": {"t": "0", "cx": str(w_cx_big), "cy": str(w_cy_big)},
        }
    )

    # 3. Drop individual marks (verified strictly inside (0, 6)^2)
    for drop_idx in (0, 3, 15, 16, 17, 32):
        reduced = [m for i, m in enumerate(marks) if i != drop_idx]
        mx, my = marks[drop_idx]
        cx_test = min(max(mx, Fraction(501, 1000)), Fraction(5499, 1000))
        cy_test = min(max(my, Fraction(501, 1000)), Fraction(5499, 1000))
        if verify_uncovered_witness(reduced, Fraction(0, 1), cx_test, cy_test, Fraction(6, 1), Fraction(1, 1), True):
            controls.append(
                {
                    "name": f"drop_mark_{drop_idx}",
                    "dropped_mark": [str(mx), str(my)],
                    "status": "UNCOVERED_POSE_FOUND",
                    "uncovered_pose": {"t": "0", "cx": str(cx_test), "cy": str(cy_test)},
                }
            )
        else:
            r = check_cover_sweep(reduced, t_cut, t_max, Fraction(6, 1), Fraction(1, 1), strict_interior=True)
            controls.append(
                {
                    "name": f"drop_mark_{drop_idx}",
                    "dropped_mark": [str(mx), str(my)],
                    "status": r.status,
                    "uncovered_pose": r.uncovered_pose,
                    "elapsed_seconds": round(r.elapsed_seconds, 3),
                }
            )

    # 4. Move mark 16 (3, 103/40) vertically by +1/4 (check sweep finds uncovered pose)
    moved = list(marks)
    moved[16] = (moved[16][0], moved[16][1] + Fraction(1, 4))
    r_move = check_cover_sweep(moved, Fraction(1, 128), t_max, Fraction(6, 1), Fraction(1, 1), strict_interior=True)
    controls.append(
        {
            "name": "move_mark_16_plus_1_4_y",
            "status": r_move.status,
            "uncovered_pose": r_move.uncovered_pose,
            "elapsed_seconds": round(r_move.elapsed_seconds, 3),
        }
    )

    all_controls_uncovered = all(c["status"] == "UNCOVERED_POSE_FOUND" for c in controls)

    receipt = {
        "marks_count": len(marks),
        "matches_bentz_formula": True,
        "mirror_invariant": mirror_ok,
        "symmetry_reduction": {
            "t_max": str(t_max),
            "proof_t_max_gt_sqrt2_minus_1": "(1 + 5/12)^2 = 289/144 > 2",
        },
        "near_axis_band": near_axis,
        "tilted_band_closed_0_6": {
            "t_range": [str(t_cut), str(t_max)],
            "status": tilted_closed.status,
            "bins_proved": tilted_closed.bins_proved,
            "max_depth": tilted_closed.max_depth,
            "elapsed_seconds": round(tilted_closed.elapsed_seconds, 3),
        },
        "controls": controls,
        "all_controls_uncovered": all_controls_uncovered,
    }
    out_path.write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    print(f"NEAR_AXIS={near_axis['status']} (t in [0, {t_cut}])")
    print(
        f"TILTED_CLOSED={tilted_closed.status} (t in [{t_cut}, {t_max}]) "
        f"bins={tilted_closed.bins_proved} depth={tilted_closed.max_depth} "
        f"time={tilted_closed.elapsed_seconds:.3f}s"
    )
    print(f"ALL_CONTROLS_UNCOVERED={all_controls_uncovered} ({len(controls)} controls)")
    return 0 if (tilted_closed.status == "COVERED" and all_controls_uncovered) else 1


if __name__ == "__main__":
    raise SystemExit(main())
