"""Tests of r1549_claim.py against the definition, before it is used on the table (r1537_selftest.py, adapted to the side of this table).

1. A zero-shift row: the claimed length equals the length of the chord that the line
   y = h cuts from the tile, computed here from the tile's four corners.
2. The 18-direction reduction: for random tiles and shifted rows of the witness, a
   point just inside the claimed interval satisfies the defining inequality at 520
   further directions, and a point just outside violates it at one of the 18.
3. The exact and the binary64 evaluators agree at random tiles.
4. The eight images: the claim is the same for a tile and for its image under each
   symmetry of the board (the table with its eight images is symmetric).

Run: python3 -I r1549_selftest.py TABLE.txt
"""

import random
import sys
from fractions import Fraction

sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
import r1549_claim as rc  # noqa: E402


def chord(h, c, n1, n2):
    """Length of {X : (X, h) in the tile}, from the corners."""
    corners = []
    for s1 in (-1, 1):
        for s2 in (-1, 1):
            corners.append((c[0] + (s1 * n1[0] + s2 * n2[0]) / 2, c[1] + (s1 * n1[1] + s2 * n2[1]) / 2))
    order = [corners[0], corners[1], corners[3], corners[2]]
    xs = []
    for i in range(4):
        p, q = order[i], order[(i + 1) % 4]
        if (p[1] - h) * (q[1] - h) <= 0 and p[1] != q[1]:
            xs.append(p[0] + (h - p[1]) * (q[0] - p[0]) / (q[1] - p[1]))
    return max(xs) - min(xs) if xs else None


def main() -> int:
    tab = rc.load(sys.argv[1])
    ft = rc.to_float(tab)
    rng = random.Random(1549)
    side = tab.side

    def rand_tile():
        s = Fraction(rng.randrange(1, 4096), 4096 * rng.choice((3, 5, 9, 17, 40, 300)))
        x = Fraction(rng.randrange(600, int(1024 * side / 2) + 1), 1024)
        y = Fraction(rng.randrange(600, int(1024 * side / 2) + 1), 1024)
        return x, y, s

    # 1. chords
    n1 = 0
    for _ in range(400):
        x, y, s = rand_tile()
        c, a, b = rc.tile(x, y, s)
        h = y + Fraction(rng.randrange(-700, 700), 1024)
        row = (h, Fraction(-100), Fraction(100), (0,) * 7, (0,) * 7, Fraction(1), True)
        iv = rc.interval(row, c, a, b)
        ch = chord(h, c, a, b)
        got = None if iv is None else iv[1] - iv[0]
        assert (got is None and ch is None) or (got is not None and ch is not None and got == ch), (x, y, s, h, got, ch)
        n1 += 1
    print("1. chord of a zero-shift row equals the interval:", n1, "tiles")

    # 2. the 18 directions
    shifted = [r for r in tab.rows if not r[6]]
    eps = Fraction(1, 10**6)
    inside = outside = empty = 0
    while inside < 300:
        x, y, s = rand_tile()
        g = rng.choice(rc.D4)
        cc, m1, m2 = rc.image(g, side, *rc.tile(x, y, s))
        row = rng.choice(shifted)
        if abs(row[0] - cc[1]) > Fraction(3, 4):
            continue
        iv = rc.interval(row, cc, m1, m2)
        if iv is None:
            empty += 1
            continue
        lo, hi = iv
        if hi - lo > 4 * eps:
            assert rc.brute_inside(row, cc, m1, m2, lo + eps), ("inside low end fails", x, y, s)
            assert rc.brute_inside(row, cc, m1, m2, hi - eps), ("inside high end fails", x, y, s)
            assert rc.brute_inside(row, cc, m1, m2, (lo + hi) / 2)
            inside += 1
        # outside: the defining inequality fails at one of the 18 directions by construction;
        # confirm with the brute test on the 18 themselves plus the grid
        dirs18 = [m1, m2, (1, 0), (0, 1)] + [p for p in rc.RAYS] + [(-p[0], p[1]) for p in rc.RAYS]
        for xx in (lo - eps, hi + eps):
            d = row[0] - cc[1]
            bad = any(
                abs((xx - cc[0]) * v[0] + d * v[1] + rc.shift(row[3], row[4], v[0], v[1])) > rc.half_shadow(v, m1, m2)
                for v in dirs18
            )
            assert bad
            outside += 1
    print("2. 18-direction reduction: inside points pass 520 directions:", inside, "intervals;", outside, "outside points fail; empty", empty)

    # 3. exact against binary64
    worst = 0.0
    for _ in range(60):
        x, y, s = rand_tile()
        ex = rc.claim_exact(tab, x, y, s)
        t = 2 * s / (1 - s * s)
        fl = rc.claim_float(ft, float(x), float(y), float(t))
        worst = max(worst, abs(float(ex) - fl))
    print("3. exact against binary64, 60 tiles: largest difference", worst)
    assert worst < 1e-9

    # 4. symmetry
    n4 = 0
    for _ in range(6):
        x, y, s = rand_tile()
        base = rc.claim_exact(tab, x, y, s)
        # the image under x -> L - x has slope 1/t: angle 90 degrees less the angle, s' = (1 - s)/(1 + s)
        s2 = (1 - s) / (1 + s)
        for xx, yy, ss in ((side - x, y, s2), (x, side - y, s2), (side - x, side - y, s), (y, x, s2), (side - y, x, s), (y, side - x, s), (side - y, side - x, s2)):
            assert rc.claim_exact(tab, xx, yy, ss) == base, (x, y, s, xx, yy, ss)
            n4 += 1
    print("4. claim equal for the seven other images of a tile:", n4, "comparisons")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
