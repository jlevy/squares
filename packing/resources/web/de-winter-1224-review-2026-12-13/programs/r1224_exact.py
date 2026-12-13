"""Lane r1224: exact capture of a rotated square by a rectangle measure, in rationals.

A square of side B, centre (cx, cy), half-angle tangent t has edge directions
u = ((1 - t^2)/(1 + t^2), 2t/(1 + t^2)) and v = (-u_y, u_x), both exact unit vectors, so
its corners are rational. Its intersection with an axis-parallel rectangle is clipped
by the rectangle's four half-planes (Sutherland-Hodgman) in Fraction arithmetic, and the
area is the shoelace sum. The capture is the sum of density times area.

Written by lane r1224 before r1185_common.py (the r1185 checker's exact evaluator) was
read. Standard library only; run with python3 -I.
"""

from __future__ import annotations

from fractions import Fraction
from math import floor

Point = tuple[Fraction, Fraction]
Rect = tuple[Fraction, Fraction, Fraction, Fraction]


def direction(t: Fraction) -> tuple[Fraction, Fraction]:
    d = 1 + t * t
    return (1 - t * t) / d, 2 * t / d


def corners(cx: Fraction, cy: Fraction, t: Fraction, side: Fraction) -> list[Point]:
    """Counter-clockwise corners: +u+v, -u+v, -u-v, +u-v, each half-side long."""
    c, s = direction(t)
    h = side / 2
    ux, uy = c * h, s * h
    vx, vy = -s * h, c * h
    return [
        (cx + ux + vx, cy + uy + vy),
        (cx - ux + vx, cy - uy + vy),
        (cx - ux - vx, cy - uy - vy),
        (cx + ux - vx, cy + uy - vy),
    ]


def half_extent(t: Fraction, side: Fraction) -> Fraction:
    """Half the width of the square's axis-parallel bounding box."""
    c, s = direction(t)
    return side * (abs(c) + abs(s)) / 2


def inside_board(cx: Fraction, cy: Fraction, t: Fraction, side: Fraction, board: Fraction) -> bool:
    return all(0 <= x <= board and 0 <= y <= board for x, y in corners(cx, cy, t, side))


def _clip(poly: list[Point], axis: int, bound: Fraction, keep_ge: bool) -> list[Point]:
    out: list[Point] = []
    n = len(poly)
    if n == 0:
        return out
    for i in range(n):
        p = poly[i - 1]
        q = poly[i]
        pv = p[axis]
        qv = q[axis]
        pin = pv >= bound if keep_ge else pv <= bound
        qin = qv >= bound if keep_ge else qv <= bound
        if qin:
            if not pin:
                out.append(_cut(p, q, axis, bound))
            out.append(q)
        elif pin:
            out.append(_cut(p, q, axis, bound))
    return out


def _cut(p: Point, q: Point, axis: int, bound: Fraction) -> Point:
    lam = (bound - p[axis]) / (q[axis] - p[axis])
    if axis == 0:
        return (bound, p[1] + lam * (q[1] - p[1]))
    return (p[0] + lam * (q[0] - p[0]), bound)


def area(poly: list[Point]) -> Fraction:
    n = len(poly)
    if n < 3:
        return Fraction(0)
    acc = Fraction(0)
    for i in range(n):
        x0, y0 = poly[i - 1]
        x1, y1 = poly[i]
        acc += x0 * y1 - x1 * y0
    return acc / 2


def clipped_area(poly: list[Point], r: Rect) -> Fraction:
    x0, y0, x1, y1 = r
    out = _clip(poly, 0, x0, True)
    out = _clip(out, 0, x1, False)
    out = _clip(out, 1, y0, True)
    out = _clip(out, 1, y1, False)
    return area(out)


class Index:
    """Rectangles bucketed on a grid of cells of side `cell`, for candidate lookup.

    Lookup is by float bounding boxes widened by `margin`; a rectangle it leaves out is
    disjoint from the square, and one it keeps is clipped exactly, so the lookup can only
    cost time, never change a value.
    """

    def __init__(self, measure: dict[Rect, Fraction], cell: float = 0.5, margin: float = 1e-6):
        self.items = list(measure.items())
        self.cell = cell
        self.margin = margin
        self.buckets: dict[tuple[int, int], list[int]] = {}
        self.fbox = []
        for k, (r, _) in enumerate(self.items):
            fx0, fy0, fx1, fy1 = (float(v) for v in r)
            self.fbox.append((fx0, fy0, fx1, fy1))
            for i in range(floor((fx0 - margin) / cell), floor((fx1 + margin) / cell) + 1):
                for j in range(floor((fy0 - margin) / cell), floor((fy1 + margin) / cell) + 1):
                    self.buckets.setdefault((i, j), []).append(k)

    def candidates(self, bx0: float, by0: float, bx1: float, by1: float) -> list[int]:
        m = self.margin
        seen: set[int] = set()
        out: list[int] = []
        for i in range(floor((bx0 - m) / self.cell), floor((bx1 + m) / self.cell) + 1):
            for j in range(floor((by0 - m) / self.cell), floor((by1 + m) / self.cell) + 1):
                for k in self.buckets.get((i, j), ()):
                    if k in seen:
                        continue
                    seen.add(k)
                    fx0, fy0, fx1, fy1 = self.fbox[k]
                    if fx0 > bx1 + m or fx1 < bx0 - m or fy0 > by1 + m or fy1 < by0 - m:
                        continue
                    out.append(k)
        return out


def capture(index: Index, cx: Fraction, cy: Fraction, t: Fraction, side: Fraction) -> Fraction:
    """The exact measure of the closed square (cx, cy, t, side)."""
    poly = corners(cx, cy, t, side)
    xs = [float(p[0]) for p in poly]
    ys = [float(p[1]) for p in poly]
    c, s = direction(t)
    h = side / 2
    total = Fraction(0)
    for k in index.candidates(min(xs), min(ys), max(xs), max(ys)):
        r, dens = index.items[k]
        x0, y0, x1, y1 = r
        # The whole rectangle inside the square: every corner within h on both axes.
        whole = True
        for qx, qy in ((x0, y0), (x1, y0), (x0, y1), (x1, y1)):
            dx = qx - cx
            dy = qy - cy
            if abs(c * dx + s * dy) > h or abs(-s * dx + c * dy) > h:
                whole = False
                break
        if whole:
            total += dens * (x1 - x0) * (y1 - y0)
            continue
        a = clipped_area(poly, r)
        if a:
            total += dens * a
    return total


def bin_interval(level: int, index: int, width0: Fraction = Fraction(7, 5000)) -> tuple[Fraction, Fraction]:
    """The r1185 tree's tangent bin, assuming each level splits every bin of the level above
    into four equal parts and `index` counts bins of the level from t = 0."""
    w = width0 / 4**level
    return index * w, (index + 1) * w


def core_of_bin(a: Fraction, b: Fraction) -> tuple[Fraction, Fraction, Fraction]:
    """Midpoint tangent, z and core side B = 1 - 2z of a bin, as PROOF.md and METHOD.md state."""
    m = (a + b) / 2
    z = max((m - a) / (1 + a * m), (b - m) / (1 + b * m))
    return m, z, 1 - 2 * z


def bin_rule(z: Fraction, side: Fraction) -> bool:
    """0 < B < 1 and B (1 + 2z - z^2) < 1 + z^2."""
    return 0 < side < 1 and side * (1 + 2 * z - z * z) < 1 + z * z


def contains(centre: Point, t: Fraction, side: Fraction, inner: list[Point]) -> bool:
    """Every point of `inner` within the square of side `side` at tangent t about `centre`."""
    c, s = direction(t)
    h = side / 2
    for qx, qy in inner:
        dx = qx - centre[0]
        dy = qy - centre[1]
        if abs(c * dx + s * dy) > h or abs(-s * dx + c * dy) > h:
            return False
    return True
