"""Sample of the pattern away from its centre (lane-r1399).  Written AFTER the freeze.

The frozen sampler of `r1399_measure.py` starts its descents from the lowest values of the
random sample.  For the pattern of K >= 26 those are all squares inside the centre, where
the density is 1 and every square has measure exactly 1, so the descents never left that
plateau.  This program repeats the sample with the centre left out: a square is kept only
if its bounding box is not inside [12, K - 12]^2.  Everything else, the evaluation
included, is the frozen module's.

Usage: python3 -I r1399_wall.py FILE K COUNT SEED OUT.json
"""

from __future__ import annotations

import json
import math
import random
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import r1399_measure as rm  # noqa: E402


def main(argv: list[str]) -> int:
    path, side, count, seed, out = (
        Path(argv[1]),
        int(argv[2]),
        int(argv[3]),
        int(argv[4]),
        argv[5],
    )
    m = rm.load(path, side)
    rng = random.Random(seed)
    started = time.process_time()
    found: list[tuple[float, rm.Pose]] = []
    below = 0
    while len(found) < count:
        if len(found) % 2 == 0:
            theta = rng.uniform(0, math.pi / 2)
        else:
            small = 10 ** rng.uniform(-7, -1)
            theta = small if rng.random() < 0.5 else math.pi / 2 - small
        w = math.sin(theta) + math.cos(theta)
        pose = (rng.uniform(0, side - w), rng.uniform(0, side - w), theta)
        centre = all(12 <= p and p + w <= side - 12 for p in pose[:2])
        if centre or not rm.inside(m, *pose):
            continue
        value = rm.tilted_float(m, *pose)
        if value < 1 - 1e-9:
            below += 1
        found.append((value, pose))
    found.sort()
    lowest = found[:100]
    refined = sorted(rm.descend(m, pose) for _, pose in lowest)
    exact = []
    for value, pose in refined[:20] + lowest[:20]:
        x0, y0, u = rm.rational_pose(*pose)
        ex = rm.exact_at(m, x0, y0, u)
        exact.append(
            {
                "float_value_minus_one": value - 1,
                "x0": str(x0),
                "y0": str(y0),
                "u": str(u),
                "exact_minus_one": float(ex - 1),
                "exact_at_least_one": ex >= 1,
            }
        )
    result = {
        "side": side,
        "seed": seed,
        "squares_sampled_outside_the_centre": len(found),
        "float_values_below_one_by_more_than_1e-9": below,
        "least_float_value_minus_one": found[0][0] - 1,
        "descents": len(refined),
        "least_after_descent_minus_one": refined[0][0] - 1,
        "descent_values_below_one_by_more_than_1e-9": sum(
            1 for v, _ in refined if v < 1 - 1e-9
        ),
        "exact_rechecks": exact,
        "all_exact_at_least_one": all(e["exact_at_least_one"] for e in exact),
        "cpu_seconds": round(time.process_time() - started, 1),
    }
    Path(out).write_text(json.dumps(result, indent=1) + "\n", encoding="utf-8")
    sys.stdout.write(
        json.dumps({k: v for k, v in result.items() if k != "exact_rechecks"}) + "\n"
    )
    return 0 if result["all_exact_at_least_one"] else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
