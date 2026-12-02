"""Method B: exact convex clipping in rationals (lane r264).

The four corners of a row are ``c +- u/2 +- v/2`` with this method's own conversion of
the half-angle tangent. Square ``j`` is clipped by the four half-planes of square ``i``
(Sutherland-Hodgman) and the area of the result is taken by the shoelace formula. The
interiors meet exactly when that area is positive. No filter and no tolerance.

Standard library only; it does not import the separating-axis method.
"""

from __future__ import annotations

from fractions import Fraction

Point = tuple[Fraction, Fraction]
HALF = Fraction(1, 2)


def corners(x: Fraction, y: Fraction, t: Fraction) -> list[Point]:
    """The corners of the row ``(x, y, t)``, counterclockwise."""
    square = t * t
    cos = (1 - square) / (1 + square)
    sin = 2 * t / (1 + square)
    ux, uy = cos * HALF, sin * HALF
    vx, vy = -uy, ux
    return [
        (x - ux - vx, y - uy - vy),
        (x + ux - vx, y + uy - vy),
        (x + ux + vx, y + uy + vy),
        (x - ux + vx, y - uy + vy),
    ]


def _side(a: Point, b: Point, p: Point) -> Fraction:
    """Positive when ``p`` is to the left of the directed line ``a -> b``."""
    return (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0])


def clip(subject: list[Point], clipper: list[Point]) -> list[Point]:
    """The intersection of two convex polygons given counterclockwise."""
    out = list(subject)
    for k in range(len(clipper)):
        if not out:
            break
        a = clipper[k]
        b = clipper[(k + 1) % len(clipper)]
        sides = [_side(a, b, p) for p in out]
        kept: list[Point] = []
        for m, p in enumerate(out):
            q = out[(m + 1) % len(out)]
            sp = sides[m]
            sq = sides[(m + 1) % len(out)]
            if sp >= 0:
                kept.append(p)
            if (sp > 0 and sq < 0) or (sp < 0 and sq > 0):
                along = sp / (sp - sq)
                kept.append((p[0] + along * (q[0] - p[0]), p[1] + along * (q[1] - p[1])))
        out = kept
    return out


def area(polygon: list[Point]) -> Fraction:
    """The signed area of a polygon by the shoelace formula."""
    total = Fraction(0)
    for m, p in enumerate(polygon):
        q = polygon[(m + 1) % len(polygon)]
        total += p[0] * q[1] - q[0] * p[1]
    return total * HALF


def overlap_area(a: list[Point], b: list[Point]) -> Fraction:
    """The area of the intersection of two squares given by their corners."""
    result = area(clip(b, a))
    if result < 0:
        raise ArithmeticError("a clipped polygon has negative area")
    return result


def wall_clearances(a: list[Point], side: Fraction) -> tuple[Fraction, Fraction, Fraction, Fraction]:
    """Clearances of the corners to the left, right, bottom and top walls."""
    xs = [p[0] for p in a]
    ys = [p[1] for p in a]
    return (min(xs), side - max(xs), min(ys), side - max(ys))
