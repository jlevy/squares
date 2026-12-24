"""Probe of the region of the source's Lemma 2 (lane-r1399).  Written AFTER the freeze.

For the pattern of K >= 26 the upright squares along a wall have measure exactly 1, so a
square tilted by a small angle near one of them has measure 1 + O(tilt), and no sample
that stops at a fixed tolerance can say anything there.  PROOF.md, section 4, proves
(mu(Q) - 1) / tan(tilt) > 1.64e-3 in that region by hand, and reports 3.00e-3 as the
least value its own sample found.

This program samples that region with the frozen module's evaluation: bounding boxes
whose lower edge is within 2^-16 of a lattice height j/12 (j = 0, ..., 143; above the
wall for j = 0), any horizontal position, tilt between 1e-7 and 2^-16 on either side of
upright.  It reports the least ratio (mu - 1) / tan(tilt) in floating point and
recomputes the lowest 30 in exact rationals.

Usage: python3 -I r1399_edge.py FILE K COUNT SEED OUT.json
"""

from __future__ import annotations

import json
import math
import random
import sys
import time
from fractions import Fraction
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import r1399_measure as rm

LIMIT = 2.0**-16


def main(argv: list[str]) -> int:
    path, side, count, seed, out = Path(argv[1]), int(argv[2]), int(argv[3]), int(argv[4]), argv[5]
    m = rm.load(path, side)
    rng = random.Random(seed)
    started = time.process_time()
    found: list[tuple[float, rm.Pose, float]] = []
    while len(found) < count:
        small = 10 ** rng.uniform(-7, math.log10(LIMIT))
        theta = small if rng.random() < 0.5 else math.pi / 2 - small
        j = rng.randrange(144)
        kind = rng.random()
        delta = 0.0 if kind < 0.2 else 10 ** rng.uniform(-9, math.log10(LIMIT))
        if kind >= 0.6 and j > 0:
            delta = -delta
        w = math.sin(theta) + math.cos(theta)
        pose = (rng.uniform(0, side - w), j / 12 + delta, theta)
        if not rm.inside(m, *pose):
            continue
        value = rm.tilted_float(m, *pose)
        found.append(((value - 1) / math.tan(small), pose, small))
    found.sort()
    exact = []
    for ratio, pose, small in found[:30]:
        x0, y0, u = rm.rational_pose(*pose)
        ex = rm.exact_at(m, x0, y0, u)
        tilt_u = u if u < Fraction(1, 2) else (1 - u) / (1 + u)
        tangent = 2 * tilt_u / (1 - tilt_u * tilt_u)
        exact.append({
            "float_ratio": ratio,
            "tilt": small,
            "x0": str(x0),
            "y0_times_12": float(y0 * 12),
            "exact_value_minus_one": float(ex - 1),
            "exact_ratio": float((ex - 1) / tangent),
            "exact_at_least_one": ex >= 1,
        })
    result = {
        "side": side,
        "seed": seed,
        "squares": len(found),
        "least_float_ratio": found[0][0],
        "float_ratios_below_1.64e-3": sum(1 for r, _, _ in found if r < 1.64e-3),
        "float_ratios_below_3.00e-3": sum(1 for r, _, _ in found if r < 3.00e-3),
        "float_ratios_below_1e-2": sum(1 for r, _, _ in found if r < 1e-2),
        "least_exact_ratio": min(e["exact_ratio"] for e in exact),
        "all_exact_at_least_one": all(e["exact_at_least_one"] for e in exact),
        "exact_rechecks": exact,
        "cpu_seconds": round(time.process_time() - started, 1),
    }
    Path(out).write_text(json.dumps(result, indent=1) + "\n", encoding="utf-8")
    sys.stdout.write(json.dumps({k: v for k, v in result.items() if k != "exact_rechecks"}) + "\n")
    return 0 if result["all_exact_at_least_one"] else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
