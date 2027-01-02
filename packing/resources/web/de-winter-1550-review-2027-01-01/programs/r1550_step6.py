"""Step 6 of the author's argument on a table whose lines lie closer than 1/32: an exact check.

    r1550_driver dump TABLE.dat > DUMP
    python3 -I r1550_step6.py DUMP TABLE.dat

Written for the stage 4 review of issue 1550. For slopes from 0 the author's bound (the case
INSIDE of his function enough) takes a line to meet the tile at every slope of the range
without testing it: it sets the cap for |d| <= R to "no cap". His proof text justifies that
with two numbers of the table for 58 squares ("two critical numbers differ by at least 1/32",
"all positions are multiples of 1/20"), which do not hold for the tables of issue 1550, and
the folder of issue 1550 has no text in their place. This program checks the needed fact
itself, in exact rationals, on the charts his program builds:

  for every chart that a box with slopes from 0 uses, every height h of the table and both
  mirror images h* = h and h* = S - h, and every slope t of that box's range (0, t1]:

  near chart (around a critical number a): if the program treats the line as INSIDE, that is
      |h* - a| < 1/2, then |h* - v| <= 1/2 for every coordinate v of the chart at slope t
      that lies in the domain [1/2, S/2];
  between chart (from c to d): no line has h* - 1/2 or h* + 1/2 strictly between c and d, so
      a line within 1/2 of one point strictly between them is within 1/2 of all of [c, d];
      and the chart stays inside [c, d].

Since R(t) >= 1/2, |d| <= 1/2 gives |d| <= R. |h* - v| is convex in t along a chart line,
so the two ends of the range of slopes decide. Prints the least margin 1/2 - |h* - v| found.
Exit 0 only if every case holds. It does not check the formulas that are then applied.
"""

from __future__ import annotations

import os
import sys
from fractions import Fraction

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r1550_mass import read  # noqa: E402


def main(argv: list[str]) -> int:
    dump, dat = argv
    t = read(dat)
    with open(dump) as fh:
        head = fh.readline().split()
        side, u, one = int(head[1]), int(head[3]), int(head[5])
        assert (side, u) == (t["side"], t["u"])
        charts = {}
        t1_of: dict = {}
        for line in fh:
            p = line.split()
            if p[0] == "C":
                charts[int(p[1])] = tuple(int(v) for v in p[2:8])
            elif p[0] == "B" and int(p[7]) == 0:
                for c in (int(p[1]), int(p[2])):
                    t1_of[c] = max(t1_of.get(c, 0), int(p[8]))
    half, mid = Fraction(1, 2), Fraction(side, 2 * u)
    lines = [Fraction(h, u) for h in t["heights"]]
    stars = sorted(set(lines) | {Fraction(side, u) - h for h in lines})
    bad = []
    inside = 0
    margin = None
    near_n = between_n = 0
    for c, t1i in sorted(t1_of.items()):
        a0, b0, a1, b1, near, critical = charts[c]
        t1 = Fraction(t1i, one)
        lo = lambda s: Fraction(a0, one) + Fraction(b0, one) * s  # noqa: E731
        hi = lambda s: Fraction(a1, one) + Fraction(b1, one) * s  # noqa: E731
        if near:
            near_n += 1
            a = Fraction(critical, u)
            for hs in stars:
                if abs(hs - a) >= half:
                    continue
                inside += 1
                for s in (Fraction(0), t1):
                    v0, v1 = max(lo(s), half), min(hi(s), mid)
                    if v0 > v1:
                        continue
                    m = half - max(abs(hs - v0), abs(hs - v1))
                    margin = m if margin is None else min(margin, m)
                    if m < 0:
                        bad.append(f"near chart {c} around {a}: line at {hs} is up to {float(half - m):.6f} from the coordinate at slope {float(s):.6f}")
        else:
            between_n += 1
            cc, dd = Fraction(a0, one), Fraction(a1, one)
            if not (b0 >= 0 and b1 <= 0 and lo(t1) <= hi(t1)):
                bad.append(f"between chart {c}: it leaves [{cc}, {dd}] or is empty at slope {float(t1):.6f}")
            for hs in stars:
                for e in (hs - half, hs + half):
                    if cc < e < dd:
                        bad.append(f"between chart {c} from {cc} to {dd}: the line at {hs} is at distance 1/2 from {e}, strictly inside")
    print(
        f"side {side}/{u}: {near_n} near charts and {between_n} between charts in boxes with slopes from 0; "
        f"{inside} pairs of a near chart and a line treated as INSIDE; least margin 1/2 - |d| = "
        f"{margin} = {float(margin):.6f}: {'HOLDS' if not bad else 'FAILS'}"
    )
    for b in bad[:8]:
        print("   ", b)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
