"""The verifier's own tightest boxes, against the clean-room evaluator.

With the threshold raised to 5001/5000 the unmodified verifier refuses the table and
prints, for each range of slope that fails, up to eight boxes it could not certify at
its depth limit, each with its lower bound for the box (`best_lb`). Those boxes are
where the verifier found the table tightest. This program reads that log and, for each
box, evaluates the claim at the box's middle with r1526_claim.py (binary64), descends
from there (Nelder-Mead, clipped to the domain), and evaluates the end point exactly.

Two things are read off:
  - soundness at these places: the evaluator's claim at the middle of a box must not be
    below the verifier's lower bound for that box, beyond what the log's six printed
    decimals allow;
  - tightness: how far the verifier's bound is below the least claim found nearby.

Run: python3 -I r1526_tight.py WITNESS.json CONTROL.log OUT.json
"""

import json
import math
import os
import re
import sys
from fractions import Fraction

import numpy as np
from scipy.optimize import minimize

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import r1526_claim as rc  # noqa: E402

LINE = re.compile(
    r"UNCOVERED at depth (\d+): best_lb=([0-9.]+) < threshold=([0-9.]+) \| t=\[([0-9.]+), ([0-9.]+)\] "
    r"x=\[([0-9.]+)\+(-?[0-9.]+)t, ([0-9.]+)\+(-?[0-9.]+)t\] y=\[([0-9.]+)\+(-?[0-9.]+)t, ([0-9.]+)\+(-?[0-9.]+)t\]"
)


def main() -> int:
    wpath, lpath, opath = sys.argv[1], sys.argv[2], sys.argv[3]
    tab = rc.load(wpath)
    ft = rc.to_float(tab)
    half = float(tab.side) / 2

    def big_r(t):
        return (1 + t) / (2 * math.hypot(1.0, t))

    def clip(p):
        t = min(max(math.exp(p[2]), 2.0**-30), 1.0)
        r = big_r(t)
        return min(max(p[0], r), half), min(max(p[1], r), half), t

    def val(p):
        return rc.claim_float(ft, *clip(p))

    seen = set()
    rows = []
    with open(lpath, errors="replace") as fh:
        for line in fh:
            m = LINE.search(line)
            if not m or line in seen:
                continue
            seen.add(line)
            g = [float(v) for v in m.groups()]
            _depth, lb, _thr, t0, t1, ax0, bx0, ax1, bx1, ay0, by0, ay1, by1 = g
            tc = max((t0 + t1) / 2, 2.0**-22)
            xc = (ax0 + bx0 * tc + ax1 + bx1 * tc) / 2
            yc = (ay0 + by0 * tc + ay1 + by1 * tc) / 2
            xc, yc, tc = clip([xc, yc, math.log(tc)])
            at_mid = rc.claim_float(ft, xc, yc, tc)
            res = minimize(val, np.array([xc, yc, math.log(tc)]), method="Nelder-Mead",
                           options={"xatol": 1e-10, "fatol": 1e-13, "maxiter": 800,
                                    "initial_simplex": np.array([[xc, yc, math.log(tc)], [xc + 1e-3, yc, math.log(tc)],
                                                                 [xc, yc + 1e-3, math.log(tc)], [xc, yc, math.log(tc) + 1e-2]])})
            x2, y2, t2 = clip(res.x)
            q40 = 2**40
            s = Fraction(round(math.tan(math.atan(t2) / 2) * q40), q40)
            s = min(max(s, Fraction(1, q40)), Fraction(math.floor((math.sqrt(2) - 1) * q40), q40))
            _c, n1, _n2 = rc.tile(Fraction(0), Fraction(0), s)
            rr = (n1[0] + n1[1]) / 2
            xe = min(max(Fraction(round(x2 * q40), q40), rr), tab.side / 2)
            ye = min(max(Fraction(round(y2 * q40), q40), rr), tab.side / 2)
            exact = rc.claim_exact(tab, xe, ye, s)
            rows.append({"verifier_lower_bound": lb, "box_middle": [xc, yc, tc], "claim_at_middle": at_mid,
                         "descent_end": [x2, y2, t2], "claim_at_descent_end": float(res.fun),
                         "exact": {"x": str(xe), "y": str(ye), "s": str(s), "claim": str(exact)}, "exact_claim": float(exact)})
            print("bound %.9f | middle x %.6f y %.6f t %.6f claim %.9f (claim - bound %+.2e) | descent to x %.6f y %.6f t %.7f exact claim %.10f"
                  % (lb, xc, yc, tc, at_mid, at_mid - lb, x2, y2, t2, float(exact)))
    below = [r for r in rows if r["claim_at_middle"] < r["verifier_lower_bound"] - 1e-5]
    print("boxes read:", len(rows))
    print("boxes whose middle claims less than the verifier's bound minus 1e-5:", len(below))
    print("largest claim-at-middle minus bound: %.3e   least: %.3e" % (max(r["claim_at_middle"] - r["verifier_lower_bound"] for r in rows),
                                                                      min(r["claim_at_middle"] - r["verifier_lower_bound"] for r in rows)))
    least = min(rows, key=lambda r: r["exact_claim"])
    print("least exact claim found from these boxes: %.12f at" % least["exact_claim"], [round(v, 9) for v in least["descent_end"]])
    print("exact claims below 1:", sum(1 for r in rows if Fraction(r["exact"]["claim"]) < tab.theta))
    with open(opath, "w") as fh:
        json.dump(rows, fh, indent=1)
        fh.write("\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
