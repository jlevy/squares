"""Lane r1552 (2 January 2027, think-ffk2): three pieces of arithmetic the review states,
each recomputed here in exact rationals or with a stated margin. Standard library only.

usage: python -I r1552_arithmetic.py

1. The strip of the source's `strip_wins` (Layer1_FanObstruction.lean): wall slope 1/33,
   turning slope 11/60 (the triangle 11, 60, 61), 37 columns and 21 rows, a = 179/180 ·
   2231/61, D = 0. The definitions are the source's, retyped: co, turn, rise
   (CurvedStripGluing.lean), span (ExplicitChungGraham.lean), stairs and upright
   (Layer1_FanObstruction.lean). Prints 37·21 minus the difference of `upright` across the
   strip, which the issue calls the gain and gives as 455/7442.
2. Where the bound 12.5 x^(3/5) first says more than the upright grid does, whose waste at
   side x is x² - floor(x)²; and where 6.26 n^(-1/5) first falls below 1, so that
   sqrt(n) + 6.26 n^(-1/5) can be below ceil(sqrt(n)).
3. Where 20 k^(2/3) first falls below 2k + 1, the supremum over β in [0, 1] of the upright
   grid's waste (k + β)² - k²; and 5 (k + 1)^(2/3) against 20 k^(2/3).
"""

from fractions import Fraction as Q
from math import floor, isqrt


def stairs(x: Q) -> Q:
    return sum((x - (j + 1) for j in range(floor(x))), Q(0))


def span(a: Q, sigma: Q, t: Q, d: Q) -> Q:
    return (a + sigma * d) / (1 - sigma * t)


def upright(a: Q, sigma: Q, d: Q, t: Q) -> Q:
    return (1 - sigma * t) / sigma * stairs(span(a, sigma, t, d))


def main() -> None:
    sigma, t, rows, cols = Q(1, 33), Q(11, 60), 21, 37
    co = Q(60, 61)  # 1 / sqrt(1 + t²), exact because 60² + 11² = 61²
    assert co * co * (1 + t * t) == 1
    turn = t + (1 - co) ** 2 * (1 - sigma * t) / sigma
    rise = rows + turn + (1 - co) / co
    a, d = Q(179, 180) * Q(2231, 61), Q(0)
    before, after = upright(a, sigma, d, t), upright(a, sigma, d + rise, turn)
    gain = cols * rows - (after - before)
    print(f"turn = {turn}, rise = {rise}")
    print(f"span before = {span(a, sigma, t, d)}, after = {span(a, sigma, turn, d + rise)}")
    print(f"upright after - before = {after - before} = {float(after - before):.9f}")
    print(f"squares in the strip = {cols * rows}; gain = {gain} = {float(gain):.9f}")
    print(f"gain == 455/7442: {gain == Q(455, 7442)}")

    # 2. 12.5 x^(3/5) < x² - floor(x)² needs x = k + β with β < 1; the right side is below
    # 2k + 1, and x >= k. So (25/2)^5 k^3 < (2k+1)^5 is necessary at integer part k.
    first = next(k for k in range(1, 10**6) if Q(25, 2) ** 5 * k**3 < (2 * k + 1) ** 5)
    print(f"12.5 x^(3/5) can be below the upright grid's waste only from floor(x) = {first}")
    print(f"  (at floor(x) = k the grid wastes under 2k + 1, and 12.5 k^(3/5) >= 2k + 1 for k < {first})")
    n0 = next(n for n in range(1, 10**6) if Q(626, 100) ** 5 < n)
    print(f"6.26 n^(-1/5) < 1 first at n = {n0} (6.26^5 = {float(Q(626, 100) ** 5):.3f})")

    # 3. 20 k^(2/3) < 2k + 1  iff  8000 k² < (2k + 1)³.
    k0 = next(k for k in range(1, 10**6) if 8000 * k * k < (2 * k + 1) ** 3)
    print(f"20 k^(2/3) < 2k + 1 first at k = {k0}")
    worst = max(range(1, 10**5), key=lambda k: Q(125 * (k + 1) ** 2, 8000 * k * k))
    print(f"5 (k+1)^(2/3) <= 20 k^(2/3) for every k >= 1: largest ratio at k = {worst}, "
          f"cube of ratio {float(Q(125 * (worst + 1) ** 2, 8000 * worst * worst)):.4f}")
    assert isqrt(61 * 61) == 61


if __name__ == "__main__":
    main()
