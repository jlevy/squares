"""Method A: separating axes in Python integers (lane r264).

A square is six integers ``(X, Y, D, P, Q, R)``: centre ``(X/D, Y/D)`` with ``D > 0``
and edge direction ``u = (P/R, Q/R)`` with ``P*P + Q*Q == R*R`` and ``R > 0``, made from
the half-angle tangent ``t = p/q`` as ``P = q*q - p*p``, ``Q = 2*p*q``,
``R = q*q + p*p``. Every sign is decided on an integer numerator over a positive
denominator. No filter and no tolerance.

Standard library only; it does not import the clipping method.
"""

from __future__ import annotations

from fractions import Fraction
from math import lcm

Square = tuple[int, int, int, int, int, int]
AXES = ("u_i", "v_i", "u_j", "v_j")


def int_square(x: Fraction, y: Fraction, t: Fraction) -> Square:
    """The integer form of the row ``(x, y, t)``."""
    d = lcm(x.denominator, y.denominator)
    big_x = x.numerator * (d // x.denominator)
    big_y = y.numerator * (d // y.denominator)
    p, q = t.numerator, t.denominator
    big_p = q * q - p * p
    big_q = 2 * p * q
    big_r = q * q + p * p
    if big_p * big_p + big_q * big_q != big_r * big_r or big_r <= 0 or d <= 0:
        raise ArithmeticError("the direction is not a unit vector")
    return (big_x, big_y, d, big_p, big_q, big_r)


def pair_numerators(a: Square, b: Square) -> tuple[list[int], int, list[tuple[int, int]]]:
    """The four axis margins of a pair, and the four closing factors.

    Returns ``(numerators, denominator, factors)``: margin on axis ``k`` is
    ``numerators[k] / denominator`` with ``denominator > 0``, in the order ``AXES``;
    ``factors[k] = (num, den)`` is ``r_a``, the scaling of the centre difference at
    which that axis is at exact contact, with ``den == 0`` when the axis is
    perpendicular to the difference.
    """
    xi, yi, di, pi, qi, ri = a
    xj, yj, dj, pj, qj, rj = b
    dd = di * dj
    dx = xj * di - xi * dj
    dy = yj * di - yi * dj
    # |cos| + |sin| of the angle between the two squares, over ri * rj
    spread = abs(pi * pj + qi * qj) + abs(pi * qj - qi * pj)
    reach = (ri * rj + spread) * dd  # (1/2 + spread/(2 ri rj)) * 2 ri rj dd
    numerators: list[int] = []
    factors: list[tuple[int, int]] = []
    for (ax, ay), other in (
        ((pi, qi), rj),
        ((-qi, pi), rj),
        ((pj, qj), ri),
        ((-qj, pj), ri),
    ):
        along = abs(ax * dx + ay * dy)  # |a.d| * r_owner * dd
        numerators.append(2 * other * along - reach)
        factors.append((reach, 2 * other * along))
    return numerators, 2 * ri * rj * dd, factors


def pair_margin(a: Square, b: Square) -> tuple[int, int, int]:
    """The pair's margin as ``(numerator, denominator, axis)``: the largest of the four.

    The interiors are disjoint exactly when the numerator is not negative.
    """
    numerators, denominator, _ = pair_numerators(a, b)
    best = max(range(4), key=lambda k: numerators[k])
    return numerators[best], denominator, best


def pair_factor(a: Square, b: Square) -> tuple[int, int, int]:
    """The pair's own closing factor ``r = min r_a`` as ``(num, den, axis)``."""
    _, _, factors = pair_numerators(a, b)
    best: tuple[int, int, int] | None = None
    for k, (num, den) in enumerate(factors):
        if den == 0:
            continue
        if best is None or num * best[1] < best[0] * den:
            best = (num, den, k)
    if best is None:
        raise ArithmeticError("coincident centres have no closing factor")
    return best


def half_extent(a: Square) -> Fraction:
    """Half the width of the square on either coordinate axis."""
    _, _, _, p, q, r = a
    return Fraction(abs(p) + abs(q), 2 * r)


def wall_clearances(a: Square, side: Fraction) -> tuple[Fraction, Fraction, Fraction, Fraction]:
    """Clearances to the left, right, bottom and top walls of ``[0, side]^2``."""
    x = Fraction(a[0], a[2])
    y = Fraction(a[1], a[2])
    h = half_extent(a)
    return (x - h, side - x - h, y - h, side - y - h)


def wall_signs(a: Square, side: Fraction) -> tuple[int, int, int, int]:
    """Integer numerators of the four clearances, each over a positive denominator."""
    big_x, big_y, d, p, q, r = a
    sp, sq = side.numerator, side.denominator
    width = d * (abs(p) + abs(q))
    left = 2 * r * big_x - width
    bottom = 2 * r * big_y - width
    right = 2 * r * d * sp - sq * (2 * r * big_x + width)
    top = 2 * r * d * sp - sq * (2 * r * big_y + width)
    return (left, right, bottom, top)


def extents(squares: list[Square], factor: Fraction = Fraction(1)) -> tuple[Fraction, Fraction]:
    """The widths on x and on y of the squares with their centres scaled by ``factor``."""
    lows = [None, None]
    highs = [None, None]
    for a in squares:
        h = half_extent(a)
        for axis in (0, 1):
            centre = factor * Fraction(a[axis], a[2])
            low, high = centre - h, centre + h
            if lows[axis] is None or low < lows[axis]:
                lows[axis] = low
            if highs[axis] is None or high > highs[axis]:
                highs[axis] = high
    return (highs[0] - lows[0], highs[1] - lows[1])


def contraction(squares: list[Square]) -> tuple[Fraction, tuple[int, int]]:
    """``lambda*`` and its binding pair (indices from 0).

    ``lambda*`` is the largest over pairs of the pair's closing factor: the least
    scaling of all centres at which every pair's interiors are still disjoint.
    """
    best: tuple[int, int] | None = None
    binding = (0, 0)
    for i in range(len(squares)):
        for j in range(i + 1, len(squares)):
            num, den, _ = pair_factor(squares[i], squares[j])
            if best is None or num * best[1] > best[0] * den:
                best = (num, den)
                binding = (i, j)
    if best is None:
        raise ArithmeticError("no pair")
    return Fraction(best[0], best[1]), binding
