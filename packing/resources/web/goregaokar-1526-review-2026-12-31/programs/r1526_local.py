"""A closer search for the least claim near the places where the table is tightest.

Starting points: the ends of the descents of r1526_scan.py and r1526_tight.py (JSON
files given as arguments). Points closer than 0.01 in x, y and log t are taken once.
From each, RESTARTS Nelder-Mead descents (binary64, clipped to the domain) with initial
simplexes of random size from 1e-7 to 1e-2. For slopes below 1/128 the descent moves in
the coordinates the claim is regular in there, ((x - x0) / t, (y - y0) / t, log t). The
least end of each start is evaluated exactly at the nearest tile on the 2^-44 grid with
a rational half-angle tangent, moved into the domain if rounding put it outside.

A falsification test: one exact claim below the threshold would refute the certificate.

Run: python3 -I r1526_local.py WITNESS.json OUT.json RESTARTS SEEDS.json...
"""

import json
import math
import os
import random
import sys
from fractions import Fraction

import numpy as np
from scipy.optimize import minimize

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import r1526_claim as rc  # noqa: E402


def main() -> int:
    wpath, opath, restarts = sys.argv[1], sys.argv[2], int(sys.argv[3])
    tab = rc.load(wpath)
    ft = rc.to_float(tab)
    half = float(tab.side) / 2
    rng = random.Random(1526)

    def big_r(t):
        return (1 + t) / (2 * math.hypot(1.0, t))

    def clip(x, y, t):
        t = min(max(t, 2.0**-34), 1.0)
        r = big_r(t)
        return min(max(x, r), half), min(max(y, r), half), t

    starts = []
    for path in sys.argv[4:]:
        with open(path) as fh:
            data = json.load(fh)
        if isinstance(data, dict):
            pts = [(x, y, t) for _v, x, y, t in data["descents"][:60]]
        else:
            pts = [tuple(r["descent_end"]) for r in data]
        for p in pts:
            if all(abs(p[0] - q[0]) > 0.01 or abs(p[1] - q[1]) > 0.01 or abs(math.log(p[2] / q[2])) > 0.01 for q in starts):
                starts.append(p)
    print("starting points:", len(starts), " restarts each:", restarts)
    rows = []
    for x0, y0, t0 in starts:
        small = t0 < 1 / 128
        best = (rc.claim_float(ft, *clip(x0, y0, t0)), x0, y0, t0)

        def tile_of(p, bx=x0, by=y0):
            t = math.exp(p[2])
            if small:
                return clip(bx + p[0] * t, by + p[1] * t, t)
            return clip(p[0], p[1], t)

        def val(p):
            return rc.claim_float(ft, *tile_of(p))

        for _ in range(restarts):
            cx, cy, ct = best[1], best[2], best[3]
            if small:
                base = np.array([(cx - x0) / ct, (cy - y0) / ct, math.log(ct)])
            else:
                base = np.array([cx, cy, math.log(ct)])
            size = 10 ** rng.uniform(-7, -2) * (100 if small else 1)
            simplex = np.array([base] + [base + size * np.array([rng.gauss(0, 1), rng.gauss(0, 1), rng.gauss(0, 1)]) for _ in range(3)])
            res = minimize(val, base, method="Nelder-Mead", options={"xatol": 1e-12, "fatol": 1e-14, "maxiter": 500, "initial_simplex": simplex})
            if res.fun < best[0]:
                best = (float(res.fun), *tile_of(res.x))
        v, x, y, t = best
        q = 2**44
        s = Fraction(round(math.tan(math.atan(t) / 2) * q), q)
        s = min(max(s, Fraction(1, q)), Fraction(math.floor((math.sqrt(2) - 1) * q), q))
        _c, n1, _n2 = rc.tile(Fraction(0), Fraction(0), s)
        rr = (n1[0] + n1[1]) / 2
        xe = min(max(Fraction(round(x * q), q), rr), tab.side / 2)
        ye = min(max(Fraction(round(y * q), q), rr), tab.side / 2)
        exact = rc.claim_exact(tab, xe, ye, s)
        te = float(2 * s / (1 - s * s))
        rows.append({"start": [x0, y0, t0], "end": [x, y, t], "float_claim": v, "exact": {"x": str(xe), "y": str(ye), "s": str(s), "claim": str(exact)},
                     "exact_claim": float(exact), "exact_t": te})
        print("start x %.6f y %.6f t %.3e -> x %.9f y %.9f t %.6e  claim %.12f  exact %.12f" % (x0, y0, t0, x, y, t, v, float(exact)), flush=True)
    rows.sort(key=lambda r: r["exact_claim"])
    print("least exact claim: %.12f at x %s y %s t %.9e" % (rows[0]["exact_claim"], float(Fraction(rows[0]["exact"]["x"])), float(Fraction(rows[0]["exact"]["y"])), rows[0]["exact_t"]))
    print("exact claims below the threshold:", sum(1 for r in rows if Fraction(r["exact"]["claim"]) < tab.theta))
    with open(opath, "w") as fh:
        json.dump(rows, fh, indent=1)
        fh.write("\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
