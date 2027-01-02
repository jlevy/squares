"""Tests of r1549_cover's box bound against the point evaluator r1549_claim.py (r1537_boxtest.py, adapted).

For random boxes of several sizes inside the domain, in every range of slope, the bound
that r1549_cover prints for the box must not exceed the claim of any tile inside it, and
for small boxes it should be close to it. The first groups are rectangles in position;
the last two have slanted edges through a critical coordinate, and one of them reaches
t = 0, where the sampled tiles are evaluated in exact rational arithmetic.

Boxes are given to r1549_cover in the claim's units; it scales them itself, outward.

Run: python3 -I r1549_boxtest.py TABLE.txt COVER_BINARY SEED COUNT
"""

from __future__ import annotations

import math
import os
import random
import subprocess
import sys
from fractions import Fraction

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import r1549_claim as rc  # noqa: E402


def wall(t):
    return (1 + t) / (2 * math.sqrt(1 + t * t))


def main() -> int:
    wit, binary, seed, count = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
    tab = rc.load(wit)
    ft = rc.to_float(tab)
    half = float(tab.side) / 2
    rng = random.Random(seed)
    heights = sorted({float(r[0]) for r in tab.rows})
    crit = sorted({u for h in heights for c in (h - 0.5, h + 0.5) for u in (c, float(tab.side) - c) if 0.5 <= u <= half})
    bounds = [0.0, 1 / 128, 1 / 8, 1 / 4, 1 / 2, 1.0]
    boxes = []
    for size in (1e-2, 1e-3, 1e-5, 1e-8):
        for k in range(count):
            sec = rng.randrange(5)
            ta, tb = bounds[sec], bounds[sec + 1]
            dt = min(size, (tb - ta) / 2)
            t0 = rng.uniform(max(ta, 1e-4), tb - dt)
            t1 = t0 + dt
            x0 = rng.uniform(wall(t1), half - size)
            y0 = rng.uniform(wall(t1), half - size)
            boxes.append(("rect %g" % size, (t0, t1, x0, x0, x0 + size, x0 + size, y0, y0, y0 + size, y0 + size)))
    # slanted boxes through critical coordinates, from t = 0
    for k in range(count):
        t1 = rng.choice([1 / 128, 1 / 512, 1 / 4096])
        cx, cy = rng.choice(crit), rng.choice(crit)
        sx0 = rng.uniform(-2, 2); sx1 = sx0 + rng.uniform(0, 0.3)
        sy0 = rng.uniform(-2, 2); sy1 = sy0 + rng.uniform(0, 0.3)
        if cx == 0.5:
            sx0 = rng.uniform(0.5, 2); sx1 = sx0 + rng.uniform(0, 0.3)
        if cy == 0.5:
            sy0 = rng.uniform(0.5, 2); sy1 = sy0 + rng.uniform(0, 0.3)
        boxes.append(("slant from 0", (0.0, t1, cx, cx + sx0 * t1, cx, cx + sx1 * t1, cy, cy + sy0 * t1, cy, cy + sy1 * t1)))
    for k in range(count):
        t1 = rng.choice([1 / 128, 1 / 512])
        t0 = t1 * rng.uniform(0.3, 0.9)
        cx, cy = rng.choice(crit), rng.uniform(1.0, half - 0.1)
        sx0 = rng.uniform(0.6, 2); sx1 = sx0 + rng.uniform(0, 0.2)
        boxes.append(("slant, t0 > 0", (t0, t1, cx + sx0 * t0, cx + sx0 * t1, cx + sx1 * t0, cx + sx1 * t1, cy, cy, cy + 1e-3, cy + 1e-3)))
    text = "".join(" ".join(repr(float(v)) for v in b) + "\n" for _, b in boxes)
    out = subprocess.run([binary, "boxes", wit], input=text, capture_output=True, text=True, check=True).stdout.split()
    assert len(out) == len(boxes)
    stats = {}
    bad = 0
    exact_points = 0
    for (kind, b), lbs in zip(boxes, out):
        lb = float(lbs)
        t0, t1, xl0, xl1, xh0, xh1, yl0, yl1, yh0, yh1 = b
        least = math.inf
        for _ in range(12):
            u, lx, ly = rng.random(), rng.random(), rng.random()
            if _ < 8:
                u, lx, ly = float(_ & 1), float((_ >> 1) & 1), float((_ >> 2) & 1)
            t = t0 + u * (t1 - t0)
            if t <= 0:
                # near t = 0 binary64 loses digits (the steep normal divides by t): evaluate exactly, at a tile
                # of the box whose angle has a rational half-angle tangent s
                s = Fraction(1, 2 ** rng.choice([14, 22, 30, 40]))
                tq = 2 * s / (1 - s * s)
                uq = tq / Fraction(t1)
                if uq > 1:
                    continue
                F = Fraction
                xl, xh = F(xl0) + uq * (F(xl1) - F(xl0)), F(xh0) + uq * (F(xh1) - F(xh0))
                yl, yh = F(yl0) + uq * (F(yl1) - F(yl0)), F(yh0) + uq * (F(yh1) - F(yh0))
                xq, yq = xl + F(lx) * (xh - xl), yl + F(ly) * (yh - yl)
                cs, sn = (1 - s * s) / (1 + s * s), 2 * s / (1 + s * s)
                if xq < (cs + sn) / 2 or yq < (cs + sn) / 2:
                    continue
                least = min(least, float(rc.claim_exact(tab, xq, yq, s)))
                exact_points += 1
                continue
            xl, xh = xl0 + u * (xl1 - xl0), xh0 + u * (xh1 - xh0)
            yl, yh = yl0 + u * (yl1 - yl0), yh0 + u * (yh1 - yh0)
            x, y = xl + lx * (xh - xl), yl + ly * (yh - yl)
            if x < wall(t) or y < wall(t):
                continue
            least = min(least, rc.claim_float(ft, x, y, t))
        gap = least - lb
        s = stats.setdefault(kind, [0, math.inf, -math.inf, 0, 0])
        s[0] += 1
        if least < math.inf:
            s[1] = min(s[1], gap); s[2] = max(s[2], gap)
            s[3] += gap < 1e-6
            s[4] += lb >= float(tab.theta)
            if gap < -1e-11:
                bad += 1
                print("BOUND ABOVE A CLAIM:", kind, b, "bound", lb, "least claim sampled", least)
    for kind, s in stats.items():
        print(f"{kind}: boxes {s[0]}, least (claim - bound) {s[1]:.3e}, greatest {s[2]:.3e}, within 1e-6: {s[3]}, bound >= threshold: {s[4]}")
    print("tiles evaluated exactly, near t = 0:", exact_points)
    print("bounds above a sampled claim:", bad)
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main())
