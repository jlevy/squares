"""The table against packings this repository already holds: a test of Lemma 1 and of the evaluator.

Each known packing of n unit squares in a square of side s < K is put through Step 1 of
the proof text: the centres are enlarged by K/s about the centre of the board, the squares
keep side 1, and every square parallel to the board is turned by a small angle. The
result is n disjoint tiles in the open board, so by Lemma 1 their claims must add up to
at most the table's total weight M, and by the claim under review each must claim at least
the threshold. The program checks both, and that the tiles are in fact disjoint and inside
the board after the turn (separating axes, binary64, with the margin printed).

This says nothing about a packing of n squares for the table's own n; none exists to test.

Run: python3 -I r1549_packings.py TABLE.txt REGULARIZED_DIR N [N ...]
where REGULARIZED_DIR holds n-N-regularized.yaml.gz (packing/atlas/known-best/regularized).
"""

from __future__ import annotations

import gzip
import math
import os
import sys
from fractions import Fraction

import yaml

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import r1549_claim as rc  # noqa: E402

TURN = 1e-5  # slope given to a square parallel to the board


def corners(x, y, t):
    r = math.hypot(1.0, t)
    c, s = 1.0 / r, t / r
    return [(x + (i * c - j * s) / 2, y + (i * s + j * c) / 2) for i, j in ((1, 1), (-1, 1), (-1, -1), (1, -1))]


def gap(p, q):
    """The largest separation of two squares over their four side normals; positive means disjoint."""
    best = -math.inf
    for sq in (p, q):
        for k in range(2):
            ex, ey = sq[k + 1][0] - sq[k][0], sq[k + 1][1] - sq[k][1]
            nx, ny = -ey, ex
            a = [u * nx + v * ny for u, v in p]
            b = [u * nx + v * ny for u, v in q]
            best = max(best, min(b) - max(a), min(a) - max(b))
    return best


def main() -> int:
    tab = rc.load(sys.argv[1])
    ft = rc.to_float(tab)
    side, theta = float(tab.side), float(tab.theta)
    mass = float(8 * sum(row[5] * (row[2] - row[1]) for row in tab.rows))
    print("side %g, threshold %.9f, total weight M %.9f" % (side, theta, mass))
    sys.set_int_max_str_digits(0)
    loader = getattr(yaml, "CSafeLoader", yaml.SafeLoader)
    bad = 0
    for n in map(int, sys.argv[3:]):
        name = os.path.join(sys.argv[2], "n-%d-regularized.yaml.gz" % n)
        with gzip.open(name, "rt") as fh:
            wit = yaml.load(fh, Loader=loader)["witness"]
        try:
            s = float(Fraction(str(wit["side"])))
            plain = [[Fraction(str(v)) for v in sq["center"] + sq["basis"]] for sq in wit["squares"]]
        except ValueError:
            print("n %d: the record writes its numbers in a number field, which this program does not read; skipped" % n)
            continue
        del plain
        if not s < side:
            print("n %d: side %.6f is not below %g; skipped" % (n, s, side))
            continue
        tiles = []
        turned = 0
        for sq in wit["squares"]:
            cx, cy = (float(Fraction(str(v))) for v in sq["center"])
            bx, by = (float(Fraction(str(v))) for v in sq["basis"])
            ang = math.atan2(by, bx) % (math.pi / 2)
            t = math.tan(ang)
            if abs(t) < 1e-12 or abs(t) > 1e12:
                t = TURN
                turned += 1
            x = side / 2 + (cx - s / 2) * side / s
            y = side / 2 + (cy - s / 2) * side / s
            tiles.append((x, y, t))
        cs = [corners(*tl) for tl in tiles]
        inside = min(min(min(u, v, side - u, side - v) for u, v in c) for c in cs)
        least_gap = math.inf
        for i in range(len(cs)):
            for j in range(i):
                if math.hypot(tiles[i][0] - tiles[j][0], tiles[i][1] - tiles[j][1]) < 1.5:
                    least_gap = min(least_gap, gap(cs[i], cs[j]))
        claims = [rc.claim_float(ft, *tl) for tl in tiles]
        total, low = sum(claims), min(claims)
        ok = inside > 0 and least_gap > 0 and low >= theta and total <= mass
        bad += not ok
        print("n %d: side %.6f, %d squares (%d parallel to the board, turned to slope %g); least gap %.2e, least distance to the wall %.2e; least claim %.9f, sum of claims %.6f, M minus the sum %.6f: %s" % (
            n, s, len(tiles), turned, TURN, least_gap, inside, low, total, mass - total, "as it must be" if ok else "NOT as it must be"))
    print("packings not as they must be:", bad)
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main())
