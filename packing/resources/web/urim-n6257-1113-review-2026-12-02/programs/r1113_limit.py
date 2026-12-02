"""Lane r1113: where the top band's arrangement stops. An observation; decides no bound.

Written after the checker's freeze. Both packings at 6,257 (issue 1113's and the row of
issue 1019) have the same top band: width 9, 48 rows along the length 57, and upright
squares 6, 4, 2 at each end. With t the band's half-angle tangent, W = 9c + s,
F = 57 - 47/c - (9s + c) is the free length, and a level-i row of m upright squares needs
the lift i + 1 - (W - m - s) s/c. Both ends need the same lift y(t), so the band fits iff
F(t) >= 2 y(t), and the box side is at least 71 + W(t), which falls as t rises. This
program brackets the largest feasible t by bisection on exact rationals and prints
71 + W there, beside the two certificates' sides.

    python -I -B r1113_limit.py OUT.json
"""

from __future__ import annotations

import json
import os
import sys
from fractions import Fraction as Q

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import r1113_reader as reader

URIM = Q(80762438441087814445293794, 1015177724318994542508641)
DE_WINTER = Q(522629189907921681355726622, 6569409268969785183156881)
TILTS = {"issue 1113": Q(56516304611, 250000000000), "issue 1019": Q(565163046359, 2500000000000)}


def facts(t: Q) -> tuple[Q, Q]:
    """(F - 2y, 71 + W) for the top band at tilt t."""
    c, s = reader.direction(t)
    w = 9 * c + s
    free = 57 - 47 / c - (9 * s + c)
    lift = max([Q(0)] + [i + 1 - (w - m - s) * s / c for i, m in enumerate((6, 4, 2))])
    return free - 2 * lift, 71 + w


lo, hi = Q(226, 1000), Q(2261, 10000)
assert facts(lo)[0] >= 0 > facts(hi)[0]
for _ in range(120):
    mid = (lo + hi) / 2
    if facts(mid)[0] >= 0:
        lo = mid
    else:
        hi = mid
side_lo, side_hi = facts(hi)[1], facts(lo)[1]
receipt = {
    "program": "r1113_limit.py",
    "largest_feasible_tilt_between": [reader.decimal(lo, 30), reader.decimal(hi, 30)],
    "least_side_of_the_top_band_between": [reader.decimal(side_lo, 30), reader.decimal(side_hi, 30)],
    "issue_1019_side_less_that": reader.scientific(DE_WINTER - side_hi),
    "issue_1113_side_less_that": reader.scientific(URIM - side_hi),
    "tilts": {
        name: {"t": reader.decimal(t, 15), "free_less_twice_lift": reader.scientific(facts(t)[0]), "71_plus_W": reader.decimal(facts(t)[1], 30), "limit_tilt_less_t": reader.scientific(lo - t)}
        for name, t in TILTS.items()
    },
    "note": "Feasibility of the top band alone, on a bracket no bisection step left; monotone feasibility in t is observed at the bracket, not proved.",
}
with open(sys.argv[1], "w", encoding="ascii") as stream:
    json.dump(receipt, stream, indent=1)
    stream.write("\n")
print(json.dumps(receipt, indent=1))
