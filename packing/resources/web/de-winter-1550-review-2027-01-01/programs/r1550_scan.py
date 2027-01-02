"""A search for the tile that claims least from the witness, with the point evaluator r1550_claim.py (the program of the review of issues 1526 and 1537, reused for issue 1550 with only the names changed).

A falsification test, not a proof: it evaluates the claim at points. One tile in the
domain (0 < t <= 1, R(t) <= x, y <= L/2) with a claim below the threshold would
refute the certificate.

Stages, each printed:
  A. N random tiles (binary64): half with t uniform in (0, 1], half log-uniform in
     (2^-20, 1]; x and y uniform in [R(t), L/2], with one in five put on the wall
     x = R(t), one in five on y = R(t) and one in ten in the corner.
  B. Nelder-Mead descent (binary64) from the K lowest tiles of A, clipped to the domain.
  C. The lowest tiles of B re-evaluated exactly, at the nearest tile whose
     coordinates are multiples of 2^-40 and whose angle has s = tan(angle/2) a
     multiple of 2^-40, moved into the domain if rounding put it outside.

Run: python3 -I r1550_scan.py WITNESS.json N K SEED OUT.json [WORKERS]
"""

import json
import math
import os
import sys
from fractions import Fraction
from multiprocessing import Pool

import numpy as np
from scipy.optimize import minimize

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import r1550_claim as rc  # noqa: E402

_FT = None
_HALF = None


def _init(path):
    global _FT, _HALF
    tab = rc.load(path)
    _FT = rc.to_float(tab)
    _HALF = float(tab.side) / 2


def big_r(t):
    return (1 + t) / (2 * math.hypot(1.0, t))


def _clip(p):
    t = min(max(math.exp(p[2]), 2.0**-30), 1.0)
    r = big_r(t)
    return min(max(p[0], r), _HALF), min(max(p[1], r), _HALF), t


def _eval(p):
    x, y, t = _clip(p)
    return rc.claim_float(_FT, x, y, t)


def _sample(args):
    seed, count = args
    rng = np.random.default_rng(seed)
    out = []
    for _ in range(count):
        t = rng.uniform(0, 1) if rng.random() < 0.5 else 2.0 ** rng.uniform(-20, 0)
        t = max(t, 2.0**-20)
        r = big_r(t)
        x = rng.uniform(r, _HALF)
        y = rng.uniform(r, _HALF)
        u = rng.random()
        if u < 0.2:
            x = r
        elif u < 0.4:
            y = r
        elif u < 0.5:
            x = y = r
        out.append((rc.claim_float(_FT, x, y, t), x, y, t))
    out.sort()
    return out[:400], len(out), [v for v, *_ in out]


def _descend(start):
    _v, x, y, t = start
    res = minimize(_eval, np.array([x, y, math.log(t)]), method="Nelder-Mead",
                   options={"xatol": 1e-9, "fatol": 1e-12, "maxiter": 600, "initial_simplex": None})
    x2, y2, t2 = _clip(res.x)
    return (float(res.fun), x2, y2, t2)


def main() -> int:
    path, n, k, seed, out_path = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), sys.argv[5]
    workers = int(sys.argv[6]) if len(sys.argv) > 6 else 2
    tab = rc.load(path)
    chunks = [(seed * 1000 + i, n // 40) for i in range(40)]
    with Pool(workers, initializer=_init, initargs=(path,)) as pool:
        parts = pool.map(_sample, chunks)
        lows = sorted(p for part in parts for p in part[0])
        values = np.array([v for part in parts for v in part[2]])
        total = sum(part[1] for part in parts)
        print("A. random tiles:", total)
        print("   least claim", lows[0])
        qs = [0, 0.001, 0.01, 0.1, 0.5, 0.9, 1]
        print("   quantiles", dict(zip(qs, [float(q) for q in np.quantile(values, qs)])))
        print("   tiles below 1:", int((values < 1).sum()), " below 1.001:", int((values < 1.001).sum()), " below 1.01:", int((values < 1.01).sum()))
        # spread the starts: lowest k, skipping near-duplicates
        starts = []
        for p in lows:
            if all(abs(p[1] - q[1]) + abs(p[2] - q[2]) + abs(math.log(p[3] / q[3])) > 0.02 for q in starts):
                starts.append(p)
            if len(starts) == k:
                break
        found = sorted(pool.map(_descend, starts))
    print("B. descents:", len(found))
    for f in found[:12]:
        print("   ", f)
    print("   descents ending below 1:", sum(1 for f in found if f[0] < 1))
    exact = []
    q40 = 2**40
    for v, x, y, t in found[:40]:
        s = Fraction(round(math.tan(math.atan(t) / 2) * q40), q40)
        s = max(s, Fraction(1, q40))
        s = min(s, Fraction(math.floor((math.sqrt(2) - 1) * q40), q40))  # t <= 1
        c, n1, _n2 = rc.tile(Fraction(0), Fraction(0), s)
        rr = (n1[0] + n1[1]) / 2  # R(t) = (cos + sin) / 2, exact
        xe = min(max(Fraction(round(x * q40), q40), rr), tab.side / 2)
        ye = min(max(Fraction(round(y * q40), q40), rr), tab.side / 2)
        te = 2 * s / (1 - s * s)
        assert 0 < te <= 1 and rr <= xe <= tab.side / 2 and rr <= ye <= tab.side / 2
        val = rc.claim_exact(tab, xe, ye, s)
        exact.append({"float_claim": v, "x": str(xe), "y": str(ye), "s": str(s), "t": float(te), "claim": str(val), "claim_float": float(val), "claim_minus_threshold": float(val - tab.theta)})
    exact.sort(key=lambda e: e["claim_float"])
    print("C. exact claims at the", len(exact), "lowest descents (tiles on the 2^-40 grid, inside the domain):")
    for e in exact[:10]:
        print("    claim %.12f  x %.9f y %.9f t %.9f" % (e["claim_float"], float(Fraction(e["x"])), float(Fraction(e["y"])), e["t"]))
    print("   least exact claim", exact[0]["claim_float"], " exact claims below the threshold:", sum(1 for e in exact if Fraction(e["claim"]) < tab.theta))
    with open(out_path, "w") as fh:
        json.dump({"random_tiles": total, "random_least": lows[0], "descents": found, "exact": exact}, fh, indent=1)
        fh.write("\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
