#!/usr/bin/env python3
"""Lane r1385: one line per row of the issue's table from the rebuild receipts.

Usage: python -I r1385_tally.py TABLE.json RECEIPT_DIR [--markdown]

Compares each receipt's side enclosure with the issue's 18-place value "rounded up":
the value must be at or above the enclosure's upper end and less than 1e-18 above its
lower end. It decides nothing else and reads only this lane's receipts and the table.
"""

from __future__ import annotations

import json
import os
import sys
from fractions import Fraction as F


def main():
    table = json.load(open(sys.argv[1], encoding="utf-8"))
    folder = sys.argv[2]
    for row, n, shown, equations in table["rows"]:
        path = os.path.join(folder, f"rebuild-{row}.json")
        if not os.path.exists(path):
            print(f"{row}: no receipt")
            continue
        rec = json.load(open(path, encoding="utf-8"))
        if "side_low" not in rec:
            print(f"{row}: {rec['verdict']}")
            continue
        lo, hi, val = F(rec["side_low"]), F(rec["side_high"]) + F(1, 10**100), F(shown)
        agrees = hi <= val and val - lo < F(1, 10**18)
        feas = rec["feasibility"]
        mult = rec["multipliers"]
        msum = (f"{mult['positive']}+/{mult['negative']}-/{mult['zero_or_undecided']}0"
                if mult.get("computed") else "not computed")
        print(f"{row}: side {rec['side_low'][:32]} width {rec['enclosure_width']} issue18 "
              f"{'agrees' if agrees else 'DIFFERS'} | unique r={rec['uniqueness_radius']} q={rec['uniqueness_q']} | "
              f"feasible {feas['feasible']} (undecided {len(feas['undecided'])}, violated {len(feas['violated'])}, "
              f"min gap {feas['min_noncontact_lower_bound']}) | witness-L {rec['witness_side_minus_side'][0]} | "
              f"rows {rec['chosen_contact_rows']}+{rec['implied_rows_proved']} implied, pins {len(rec['pins'])}, "
              f"vars {rec['variables']} (issue equations {equations}) | multipliers {msum} | cpu {rec['cpu_seconds']}")


if __name__ == "__main__":
    main()
