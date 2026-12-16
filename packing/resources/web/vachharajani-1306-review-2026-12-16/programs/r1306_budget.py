"""Recompute the mass budget of the periodic family, k = extra + 15.

Written after the findings freeze and after reading `SqPack/Draft/R26Periodic.lean`
of the source; the constants are transcribed from that file, so this is a second
computation of the source's arithmetic and not a clean-room derivation.  It checks
that the total mass of the family's measure falls short of (k^2 - 6) thresholds by
the same amount at every k, which is why one finite cover serves every k >= 15.

Usage: python3 -I r1306_budget.py OUT.json
"""

import json
import sys
from fractions import Fraction

LINE_BASE = 184_093_672_724  # line cost of the side-14 table, in line units
LINE_STEP = 23_200_002_328  # line cost of one more unit of side
SCALE = 29_000_002_910  # 29 times the threshold, in line units
FLOOR = 999_383_514  # what a corner tile collects before the pads
PAD_TENTHS = 371  # pad width 7.42, as 371/50
UNIT = 2500 * SCALE
STATED_MARGIN = 765_430_769_744


def total(extra: int) -> int:
    line_cost = 29 * (LINE_BASE + (extra + 1) * LINE_STEP)
    patch_cost = 100 * SCALE * (5 * extra + 17) ** 2
    pad_cost = 4 * (SCALE - 29 * FLOOR) * PAD_TENTHS**2
    return 2500 * line_cost + patch_cost + pad_cost


def margin(extra: int) -> int:
    side = extra + 15
    return (side * side - 6) * UNIT - total(extra)


def main() -> None:
    limit = 100_000
    margins = {margin(extra) for extra in range(limit + 1)}
    # The margin is a polynomial of degree at most two in `extra`; three equal
    # values make it constant.
    three = [margin(extra) for extra in (0, 1, 2)]
    result = {
        "program": "r1306_budget.py",
        "threshold_in_line_units": str(Fraction(SCALE, 29)),
        "unit": UNIT,
        "margin_at_extra_0_1_2": three,
        "distinct_margins_for_extra_0_to_limit": sorted(margins),
        "limit": limit,
        "stated_margin": STATED_MARGIN,
        "margin_equals_stated": margins == {STATED_MARGIN},
        "margin_in_tiles": float(Fraction(STATED_MARGIN, UNIT)),
        "step_cancels": Fraction(LINE_STEP) == Fraction(232, 10) * Fraction(SCALE, 29),
        "side_14_by_the_same_formula": {
            "margin": margin(-1),
            "note": "extra = -1 is outside the family; shown for comparison only",
        },
        "verdict": "ACCEPTED" if margins == {STATED_MARGIN} and len(set(three)) == 1 else "REFUSED",
    }
    with open(sys.argv[1], "w", encoding="utf-8") as handle:
        json.dump(result, handle, indent=2)
        handle.write("\n")
    print(result["verdict"], result["margin_in_tiles"])


if __name__ == "__main__":
    main()
