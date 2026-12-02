"""Lane r1113's two pair decisions, the walls and the grid filter (clean-room, issue 1113).

Method A decides a pair by separating axes on centres and half-extents; method B by the
hull of the candidate points of the two squares' intersection. They share the square's
pose and nothing else: B works on corners and never forms an axis margin.
"""

from __future__ import annotations

from fractions import Fraction
from itertools import combinations

from r1113_reader import Square

HALF = Fraction(1, 2)
Point = tuple[Fraction, Fraction]


# ---- walls -------------------------------------------------------------------------------


def clearances(sq: Square, side: Fraction) -> tuple[Fraction, Fraction, Fraction, Fraction]:
    """(left, bottom, right, top): each is >= 0 exactly when the square is inside that wall."""
    h = (abs(sq.c) + abs(sq.s)) * HALF
    return sq.x - h, sq.y - h, side - sq.x - h, side - sq.y - h


# ---- method A: separating axes -----------------------------------------------------------


def axis_margins(p: Square, q: Square) -> tuple[Fraction, Fraction, Fraction, Fraction]:
    """m_a on p's two edge directions, then q's two: |d.a| - 1/2 - (|a.u| + |a.v|)/2."""
    dx, dy = q.x - p.x, q.y - p.y
    out = []
    for own, other in ((p, q), (q, p)):
        for ax, ay in ((own.c, own.s), (-own.s, own.c)):
            reach = (abs(ax * other.c + ay * other.s) + abs(-ax * other.s + ay * other.c)) * HALF
            out.append(abs(dx * ax + dy * ay) - HALF - reach)
    return out[0], out[1], out[2], out[3]


def margin(p: Square, q: Square) -> Fraction:
    """The pair margin: >= 0 iff the interiors are disjoint, 0 iff the squares touch."""
    return max(axis_margins(p, q))


# ---- method B: the candidates' hull ------------------------------------------------------


def corners(sq: Square) -> list[Point]:
    """The four corners, counterclockwise."""
    ux, uy = sq.c * HALF, sq.s * HALF
    vx, vy = -sq.s * HALF, sq.c * HALF
    return [
        (sq.x - ux - vx, sq.y - uy - vy),
        (sq.x + ux - vx, sq.y + uy - vy),
        (sq.x + ux + vx, sq.y + uy + vy),
        (sq.x - ux + vx, sq.y - uy + vy),
    ]


def cross(o: Point, a: Point, b: Point) -> Fraction:
    return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])


def inside(point: Point, poly: list[Point], strict: bool) -> bool:
    for k in range(4):
        turn = cross(poly[k], poly[(k + 1) % 4], point)
        if turn < 0 or (strict and turn == 0):
            return False
    return True


def candidates(pa: list[Point], pb: list[Point]) -> list[Point]:
    """Corners of each square in the other (closed), and non-parallel edge meetings."""
    found = [v for v in pa if inside(v, pb, False)]
    found.extend(v for v in pb if inside(v, pa, False))
    for i in range(4):
        a1, b1 = pa[i], pa[(i + 1) % 4]
        rx, ry = b1[0] - a1[0], b1[1] - a1[1]
        for j in range(4):
            a2, b2 = pb[j], pb[(j + 1) % 4]
            qx, qy = b2[0] - a2[0], b2[1] - a2[1]
            den = rx * qy - ry * qx
            if den == 0:
                continue
            wx, wy = a2[0] - a1[0], a2[1] - a1[1]
            along1 = (wx * qy - wy * qx) / den
            along2 = (wx * ry - wy * rx) / den
            if 0 <= along1 <= 1 and 0 <= along2 <= 1:
                found.append((a1[0] + along1 * rx, a1[1] + along1 * ry))
    return found


def hull_overlap(p: Square, q: Square) -> tuple[bool, Point | None]:
    """Whether the interiors meet, and then a witness point strictly inside both."""
    pa, pb = corners(p), corners(q)
    points = candidates(pa, pb)
    if len(points) < 3:
        return False, None
    first = points[0]
    second = next((pt for pt in points if pt != first), None)
    if second is None:
        return False, None
    third = next((pt for pt in points if cross(first, second, pt) != 0), None)
    if third is None:
        return False, None
    witness = (
        (first[0] + second[0] + third[0]) / 3,
        (first[1] + second[1] + third[1]) / 3,
    )
    if not (inside(witness, pa, True) and inside(witness, pb, True)):
        raise AssertionError("method B's witness is not strictly inside both squares")
    return True, witness


# ---- route G: the grid filter ------------------------------------------------------------


def floor(value: Fraction) -> int:
    return value.numerator // value.denominator


def candidate_pairs(squares: tuple[Square, ...] | list[Square]) -> list[tuple[int, int]]:
    """Every pair (i < j, zero-based) whose centres have d^2 <= 2, by exact comparison.

    Two closed unit squares that meet have centres with d^2 <= 2, so |dx| and |dy| are
    below 3/2 and the floors differ by at most 2: each cell is compared with the cells
    within 2 in both indices. A pair left out is disjoint as closed sets.
    """
    cells: dict[tuple[int, int], list[int]] = {}
    for index, sq in enumerate(squares):
        cells.setdefault((floor(sq.x), floor(sq.y)), []).append(index)
    pairs = []
    for (cx, cy), members in cells.items():
        for ox in range(-2, 3):
            for oy in range(-2, 3):
                others = cells.get((cx + ox, cy + oy))
                if others is None:
                    continue
                for i in members:
                    pi = squares[i]
                    for j in others:
                        if j <= i:
                            continue
                        pj = squares[j]
                        dx, dy = pj.x - pi.x, pj.y - pi.y
                        if dx * dx + dy * dy <= 2:
                            pairs.append((i, j))
    pairs.sort()
    return pairs


def all_pairs_within(squares: tuple[Square, ...] | list[Square]) -> list[tuple[int, int]]:
    """The same set with no grid, for the self-test on small packings."""
    return [
        (i, j)
        for i, j in combinations(range(len(squares)), 2)
        if (squares[j].x - squares[i].x) ** 2 + (squares[j].y - squares[i].y) ** 2 <= 2
    ]
