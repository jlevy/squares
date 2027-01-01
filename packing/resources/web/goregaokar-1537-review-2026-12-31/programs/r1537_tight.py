"""Where r1537_cover finds the table tightest, looked at with the point evaluator.

Reads a log of r1537_cover run on the table with a raised threshold: each UNCOVERED line
is a box the checker could not certify at the raised threshold, at its depth limit. For
each box this program evaluates the claim at the middle (binary64), descends from it
(Nelder-Mead, clipped to the domain, three scales), and evaluates the lowest ends exactly
at the nearest tile of the 2^-40 grid, moved into the domain if rounding put it outside.

A falsification test and a search for the least claim, not a proof.

Run: python3 -I r1537_tight.py WITNESS.json COVER_LOG... OUT.json
"""

from __future__ import annotations

import json
import math
import os
import re
import sys
from fractions import Fraction

import numpy as np
from scipy.optimize import minimize

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import r1537_claim as rc  # noqa: E402
import r1537_scan as sc  # noqa: E402

BOX = re.compile(r"UNCOVERED.*bound ([-0-9.einf]+): t \[([^,]+), ([^\]]+)\] x lo \(([^,]+), ([^)]+)\) hi \(([^,]+), ([^)]+)\) "
                 r"y lo \(([^,]+), ([^)]+)\) hi \(([^,]+), ([^)]+)\)")


def main() -> int:
    wit, logs, out_path = sys.argv[1], sys.argv[2:-1], sys.argv[-1]
    tab = rc.load(wit)
    sc._init(wit)
    q40 = 2**40
    records = []
    for log in logs:
        with open(log) as fh:
            for line in fh:
                m = BOX.search(line)
                if not m:
                    continue
                bound, t0, t1, xl0, xl1, xh0, xh1, yl0, yl1, yh0, yh1 = (float(v) for v in m.groups())
                t = (t0 + t1) / 2
                x = (xl0 + xl1 + xh0 + xh1) / 4
                y = (yl0 + yl1 + yh0 + yh1) / 4
                t = max(t, 2.0**-30)
                mid = sc._eval(np.array([x, y, math.log(t)]))
                best = (mid, x, y, t)
                for scale in (1e-2, 1e-4, 1e-6):
                    p0 = np.array([best[1], best[2], math.log(best[3])])
                    simplex = [p0, p0 + [scale, 0, 0], p0 + [0, scale, 0], p0 + [0, 0, scale]]
                    res = minimize(sc._eval, p0, method="Nelder-Mead",
                                   options={"xatol": 1e-12, "fatol": 1e-14, "maxiter": 1500, "initial_simplex": simplex})
                    if res.fun < best[0]:
                        best = (float(res.fun), *sc._clip(res.x))
                v, bx, by, bt = best
                s = Fraction(round(math.tan(math.atan(bt) / 2) * q40), q40)
                s = min(max(s, Fraction(1, q40)), Fraction(math.floor((math.sqrt(2) - 1) * q40), q40))
                _c, n1, _n2 = rc.tile(Fraction(0), Fraction(0), s)
                rr = (n1[0] + n1[1]) / 2
                xe = min(max(Fraction(round(bx * q40), q40), rr), tab.side / 2)
                ye = min(max(Fraction(round(by * q40), q40), rr), tab.side / 2)
                val = rc.claim_exact(tab, xe, ye, s)
                records.append({"log": os.path.basename(log), "box_bound": bound, "box_t": [t0, t1], "middle": [x, y, t], "middle_claim": mid,
                                "descent_claim": v, "exact_claim": float(val),
                                "exact": {"x": str(xe), "y": str(ye), "s": str(s), "t": float(2 * s / (1 - s * s)), "claim": str(val)}})
    records.sort(key=lambda r: r["exact_claim"])
    print("boxes read:", len(records))
    print("exact claims below the threshold of the table:", sum(1 for r in records if Fraction(r["exact"]["claim"]) < tab.theta))
    seen = []
    for r in records:
        e = r["exact"]
        key = (round(float(Fraction(e["x"])), 4), round(float(Fraction(e["y"])), 4), round(e["t"], 5))
        if key in seen:
            continue
        seen.append(key)
        print("  exact claim %.12f at x %.9f y %.9f t %.9g | middle of the box %.9f, the checker's bound for it %.9f"
              % (r["exact_claim"], float(Fraction(e["x"])), float(Fraction(e["y"])), e["t"], r["middle_claim"], r["box_bound"]))
    with open(out_path, "w") as fh:
        json.dump(records, fh, indent=1)
        fh.write("\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
