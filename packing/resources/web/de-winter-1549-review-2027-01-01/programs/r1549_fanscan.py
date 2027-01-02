"""A search for a tile of least claim where a coordinate is within a few slopes' width of a critical number.

r1549_scan.py draws positions at random, so it almost never puts a coordinate within a slope's
width of a critical number, and its descents reach such places only along a wall. That is the
part of the domain where the claim changes fastest at small slopes (Step 6 of the source's proof
text), so this program samples it on purpose. A falsification test, not a proof: one tile in the
domain with a claim below the threshold would refute the certificate.

A critical number c is as the source's makeStart has it (r1549_table.critical_numbers). For a
slope t = 2^u, u uniform in [-24, -7], a coordinate "in a fan" is c + eta * t with eta uniform in
[-4, 4]; at the wall c = 1/2 it is R(t) + |eta| * t. Half the tiles have x in a fan and y uniform
in [R(t), K/2]; the other half have both coordinates in fans. By the board's symmetry nothing is
lost by putting the fan on x. The lowest tiles are evaluated again exactly, at the nearest tile
on the 2^-40 grid inside the domain.

Run: python3 -I r1549_fanscan.py TABLE.txt N SEED
"""

import math
import os
import sys
from fractions import Fraction

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import r1549_claim as rc  # noqa: E402
import r1549_table as rt  # noqa: E402


def big_r(t):
    return (1 + t) / (2 * math.hypot(1.0, t))


def main() -> int:
    path, n, seed = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
    tab = rc.load(path)
    ft = rc.to_float(tab)
    _bytes, raw = rt.read(path)
    u = raw["U"]
    crit = rt.critical_numbers(raw)
    half = float(tab.side) / 2
    rng = np.random.default_rng(seed)

    def fan(t, r):
        c = crit[int(rng.integers(len(crit)))]
        eta = rng.uniform(-4, 4)
        v = r + abs(eta) * t if 2 * c == u else c / u + eta * t
        return min(max(v, r), half), c, eta

    found = []
    for i in range(n):
        t = 2.0 ** rng.uniform(-24, -7)
        r = big_r(t)
        x, cx, ex = fan(t, r)
        if i % 2:
            y, cy, ey = fan(t, r)
        else:
            y, cy, ey = rng.uniform(r, half), None, None
        found.append((rc.claim_float(ft, x, y, t), x, y, t, cx, ex, cy, ey))
    values = np.array([f[0] for f in found])
    for name, part in (("x in a fan, y anywhere", found[0::2]), ("both in fans", found[1::2])):
        v = np.array([f[0] for f in part])
        print("%s: %d tiles, least claim %.9f, below 1: %d, below 1.001: %d, median %.6f" % (name, len(part), v.min(), int((v < 1).sum()), int((v < 1.001).sum()), float(np.median(v))))
    found.sort()
    print("the 8 lowest (claim, x, y, t; critical numbers in units of 1/%d and offsets in slopes):" % u)
    for f in found[:8]:
        print("    %.9f  x %.9f y %.9f t %.3e  x: c %s eta %.3f  y: %s" % (f[0], f[1], f[2], f[3], f[4], f[5], "anywhere" if f[6] is None else "c %s eta %.3f" % (f[6], f[7])))
    q40 = 2**40
    exact = []
    for v, x, y, t, *_ in found[:16]:
        s = max(Fraction(round(math.tan(math.atan(t) / 2) * q40), q40), Fraction(1, q40))
        _c, n1, _n2 = rc.tile(Fraction(0), Fraction(0), s)
        rr = (n1[0] + n1[1]) / 2  # R(t), exact
        xe = min(max(Fraction(round(x * q40), q40), rr), tab.side / 2)
        ye = min(max(Fraction(round(y * q40), q40), rr), tab.side / 2)
        te = 2 * s / (1 - s * s)
        assert 0 < te <= 1
        val = rc.claim_exact(tab, xe, ye, s)
        exact.append((float(val), float(xe), float(ye), float(te), val < tab.theta, v))
    exact.sort()
    print("exact claims at the 16 lowest (tiles on the 2^-40 grid, inside the domain):")
    for e in exact[:6]:
        print("    claim %.12f  x %.12f y %.12f t %.3e  (binary64 gave %.12f)" % (e[0], e[1], e[2], e[3], e[5]))
    print("least exact claim %.12f; exact claims below the threshold %.9f: %d; binary64 claims below it among all %d tiles: %d" % (
        exact[0][0], float(tab.theta), sum(1 for e in exact if e[4]), len(found), int((values < float(tab.theta)).sum())))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
