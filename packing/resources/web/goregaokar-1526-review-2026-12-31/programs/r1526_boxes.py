"""The verifier's box bounds against the claim at points inside the boxes.

A sound verifier's lower bound for a box is at most the claim of every tile in the box.
The unmodified verifier prints a box and its bound only when it fails to certify the
box at its depth limit. So the table is given a raised threshold (which changes no
claim) and the verifier a low depth limit: it then stops at large boxes and prints up
to eight per range of slope, each with `best_lb`, its lower bound for the whole box.

  make  WITNESS.json OUTDIR        writes copies of the witness with thresholds 51/50 and 6/5
  check WITNESS.json LOGDIR OUT.json [POINTS]
        reads every *.log in LOGDIR, and for each printed box evaluates the claim with
        the clean-room evaluator r1526_claim.py at POINTS (default 40) tiles inside it:
        the middle, points near the eight corners, and random points. The log prints a
        box's edges to six decimals and their slopes to four, so the points are taken
        in the box shrunk by that rounding; boxes thinner than the rounding are skipped.
        Binary64 at every point, and exact rational arithmetic at the lowest point of
        each box (at the nearest tile with a rational half-angle tangent that is still
        inside the shrunk box).

Reported: boxes read, used and skipped, points, the least of (claim - bound), and every
point where the claim is below the bound by more than 2e-9 (the bound is printed to nine
decimals). One such point would show the verifier's bound to be wrong.

Run: python3 -I r1526_boxes.py make|check ...
"""

import glob
import json
import math
import os
import random
import re
import sys
from fractions import Fraction

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import r1526_claim as rc  # noqa: E402

LINE = re.compile(
    r"UNCOVERED at depth (\d+): best_lb=(-?[0-9.]+) < threshold=([0-9.]+) \| t=\[([0-9.]+), ([0-9.]+)\] "
    r"x=\[(-?[0-9.]+)\+(-?[0-9.]+)t, (-?[0-9.]+)\+(-?[0-9.]+)t\] y=\[(-?[0-9.]+)\+(-?[0-9.]+)t, (-?[0-9.]+)\+(-?[0-9.]+)t\]"
)


def make(wpath, outdir):
    os.makedirs(outdir, exist_ok=True)
    with open(wpath, "rb") as fh:
        w = json.loads(fh.read())
    for name, num, den in (("threshold-51-50", 51, 50), ("threshold-6-5", 6, 5)):
        w["threshold_num"], w["threshold_den"] = num, den
        with open(os.path.join(outdir, name + ".json"), "w") as fh:
            fh.write(json.dumps(w, indent=2) + "\n")
        print("wrote", name)


def check(wpath, logdir, opath, points):
    tab = rc.load(wpath)
    ft = rc.to_float(tab)
    rng = random.Random(1526)
    boxes = {}
    for path in sorted(glob.glob(os.path.join(logdir, "*.log"))):
        with open(path, errors="replace") as fh:
            for line in fh:
                m = LINE.search(line)
                if m:
                    boxes.setdefault(m.group(0), os.path.basename(path))
    used = skipped = npoints = 0
    worst = None
    bad = []
    rows = []
    by_depth = {}
    for text, src in boxes.items():
        g = [float(v) for v in LINE.search(text).groups()]
        depth, lb, _thr, t0, t1, ax0, bx0, ax1, bx1, ay0, by0, ay1, by1 = g
        mt = 1e-6
        if t1 - t0 < 4 * mt:
            skipped += 1
            continue
        mxy = 1e-6 + 6e-5 * t1

        def edges(t):
            return ax0 + bx0 * t + mxy, ax1 + bx1 * t - mxy, ay0 + by0 * t + mxy, ay1 + by1 * t - mxy

        ok = all(e[1] - e[0] > 2 * mxy and e[3] - e[2] > 2 * mxy for e in (edges(t0 + mt), edges(t1 - mt)))
        if not ok:
            skipped += 1
            continue
        used += 1
        pts = [(0.5, 0.5, 0.5)]
        pts += [(lx, ly, lt) for lx in (0.0, 1.0) for ly in (0.0, 1.0) for lt in (0.0, 1.0)]
        pts += [(rng.random(), rng.random(), rng.random()) for _ in range(max(0, points - 9))]
        low = None
        for lx, ly, lt in pts:
            t = t0 + mt + lt * (t1 - t0 - 2 * mt)
            x0, x1, y0, y1 = edges(t)
            x, y = x0 + lx * (x1 - x0), y0 + ly * (y1 - y0)
            val = rc.claim_float(ft, x, y, t)
            npoints += 1
            if low is None or val < low[0]:
                low = (val, x, y, t)
            if val < lb - 2e-9:
                bad.append({"log": src, "box": text, "point": [x, y, t], "claim": val, "bound": lb})
        # exact, at a rational tile next to the lowest point
        val, x, y, t = low
        q = 2**44
        s = Fraction(round(math.tan(math.atan(t) / 2) * q), q)
        te = 2 * s / (1 - s * s)
        xe, ye = Fraction(round(x * q), q), Fraction(round(y * q), q)
        exact = rc.claim_exact(tab, xe, ye, s)
        inside = t0 < float(te) < t1
        if inside and float(exact) < lb - 2e-9:
            bad.append({"log": src, "box": text, "point": [str(xe), str(ye), str(s)], "claim": str(exact), "bound": lb, "exact": True})
        gap = low[0] - lb
        if worst is None or gap < worst[0]:
            worst = (gap, text, src)
        d = by_depth.setdefault(int(depth), [0, math.inf, 0.0])
        d[0] += 1
        d[1] = min(d[1], gap)
        d[2] = max(d[2], gap)
        rows.append({"log": src, "depth": int(depth), "bound": lb, "t": [t0, t1], "least_claim_in_box": low[0], "at": list(low[1:]),
                     "exact_claim_next_to_it": float(exact), "least_minus_bound": gap})
    print("boxes read:", len(boxes), " used:", used, " skipped as thinner than the log's rounding:", skipped)
    print("points evaluated:", npoints)
    print("points with claim below the verifier's bound by more than 2e-9:", len(bad))
    print("least (claim - bound) over all boxes: %.6e" % worst[0], "in", worst[2])
    print("by depth: boxes, least and greatest of (least claim in the box - bound)")
    for dpt in sorted(by_depth):
        c, lo, hi = by_depth[dpt]
        print("  depth %2d: %4d boxes  %.3e  %.3e" % (dpt, c, lo, hi))
    with open(opath, "w") as fh:
        json.dump({"boxes_read": len(boxes), "used": used, "skipped": skipped, "points": npoints, "violations": bad, "boxes": rows}, fh, indent=1)
        fh.write("\n")
    return 1 if bad else 0


if __name__ == "__main__":
    if sys.argv[1] == "make":
        make(sys.argv[2], sys.argv[3])
        raise SystemExit(0)
    raise SystemExit(check(sys.argv[2], sys.argv[3], sys.argv[4], int(sys.argv[5]) if len(sys.argv) > 5 else 40))
