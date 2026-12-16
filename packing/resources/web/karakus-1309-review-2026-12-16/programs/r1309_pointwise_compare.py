"""Two pointwise facts of the side-nine argument, tested without the formulas they give.

Written after the clean-room freeze.  The probe r1309_nine_probe.py pays a tile through
(i) the chord formula U(d) and (ii) the selector test at the knots and at z = t.  This
program recomputes both at pseudo-random poses by other means:

(i)  line payments from the tile's four vertices, by intersecting the polygon with each
     line (the function chord of r1309_rect_probe.py);
(ii) selector payments by sweeping all directions on a fine fan, with q interpolated
     linearly between knot directions, and the projection of the tile taken from its
     vertices.

A sweep can only find a direction that fails.  So (ii) counts the selectors that pass the
seven-direction test and fail somewhere on the fan, which the reduction says cannot
happen; the fan includes the knots and z = t, so it also counts the selectors that fail
the seven-direction test and survive the fan, which would be an error of this program.
Copies whose margin is within the tolerance of zero are left out of both counts.

Usage:  python -I r1309_pointwise_compare.py NINE_DIR SEED POSES FAN
"""

from __future__ import annotations

import json
import math
import random
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from r1309_nine_probe import COLS, K7, ROWS, Charges  # noqa: E402
from r1309_rect_probe import chord, tile  # noqa: E402


def lines_by_clipping(ch: Charges, x: float, y: float, theta: float) -> float:
    poly = tile(x, y, theta)
    pay = 0.0
    for axis in (1, 0):
        for i in range(ROWS):
            ends = chord(poly, axis, i / 20)
            if ends is None:
                continue
            lo, hi = max(ends[0], 0.0), min(ends[1], COLS / 20)
            if hi <= lo:
                continue

            def upto(v, i=i):
                c = min(COLS - 1, math.floor(v * 20))
                return ch.cum[i][c] + ch.lines[i][c] * (v * 20 - c)

            pay += upto(hi) - upto(lo)
    return pay


def sweep(ch: Charges, x: float, y: float, theta: float, fan: int) -> np.ndarray:
    """Least margin of every selector copy over a fan of directions in both families."""
    poly = np.array(tile(x, y, theta))
    zk = np.array(K7, dtype=float) / 20
    least = np.full(len(ch.wf), np.inf)
    t = math.tan(theta)
    for z in sorted({*np.linspace(-1.0, 1.0, fan).tolist(), *zk[:6].tolist(), t}):
        m = min(5, int(np.searchsorted(zk, z, side="right")) - 1)
        lam = (z - zk[m]) / (zk[m + 1] - zk[m])
        for table, v in ((ch.q1f, (1.0, z)), (ch.q2f, (-z, 1.0))):
            q = table[:, m] + (table[:, m + 1] - table[:, m]) * lam
            proj = poly @ np.array(v)
            least = np.minimum(least, np.minimum(q - proj.min(), proj.max() - q))
    return least


def main() -> int:
    cert, seed, poses, fan = Path(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
    ch = Charges(cert)
    rng = random.Random(seed)
    worst_line = 0.0
    refuted = 0
    missed = 0
    near = 0
    paid_total = 0
    for _ in range(poses):
        t = rng.choice((rng.uniform(0, 1), 10 ** rng.uniform(-6, 0)))
        theta = math.atan(t)
        r = (math.cos(theta) + math.sin(theta)) / 2
        x, y = rng.uniform(r, 9 - r), rng.uniform(r, 9 - r)
        sig = math.sqrt(1 + t * t)
        worst_line = max(worst_line, abs(float(ch.line_payment(x, y, t, sig)) - lines_by_clipping(ch, x, y, theta)))
        seven = ch.margins(x, y, t, sig)
        full = sweep(ch, x, y, theta, fan)
        clear = np.abs(seven) > 1e-4
        near += int((~clear).sum())
        paid_seven = seven > 0
        paid_full = full > -1e-9
        refuted += int((paid_seven & ~paid_full & clear).sum())
        missed += int((~paid_seven & paid_full & clear).sum())
        paid_total += int(paid_seven.sum())
    res = {
        "seed": seed,
        "poses": poses,
        "fan_directions_per_family": fan,
        "greatest_line_payment_difference": worst_line,
        "selector_copies_tested_per_pose": len(ch.wf),
        "copies_paid_in_all": paid_total,
        "copies_within_1e-4_of_the_boundary_left_out": near,
        "paid_by_the_seven_directions_and_failing_on_the_fan": refuted,
        "failing_the_seven_directions_and_surviving_the_fan": missed,
    }
    print(json.dumps(res, indent=1))
    return 0 if refuted == 0 and missed == 0 and worst_line < 1e-3 else 1


if __name__ == "__main__":
    raise SystemExit(main())
