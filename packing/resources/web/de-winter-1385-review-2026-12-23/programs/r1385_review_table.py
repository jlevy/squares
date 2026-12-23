#!/usr/bin/env python3
"""Lane r1385: the review's per-count tables, printed from the receipts.

Usage: r1385_review_table.py RECEIPTS_DIR   (holding rebuild/ and source/)

Written after the checker freeze; it formats receipts and decides nothing.
"""

from __future__ import annotations

import json
import os
import sys

ROWS = ("68 90 103 105 108 110listed 110 127 131 132 155 156 176 180 181 182 204 208 211 229 232 234 "
        "238 239 264 271 272 299 305 306 308").split()
HOUSE = {
    "68": "T-174", "90": "T-338", "103": "T-174", "105": "T-369", "108": "T-174", "110listed": "T-174",
    "110": "T-460", "127": "T-430", "131": "T-174", "132": "T-292", "155": "T-404", "156": "T-369",
    "176": "T-186", "180": "T-369", "181": "T-174", "182": "T-369", "204": "T-370", "208": "T-174",
    "211": "T-435", "229": "T-348", "232": "T-431", "234": "T-349", "238": "T-174", "239": "T-174",
    "264": "T-390", "271": "T-432", "272": "T-369", "299": "T-369", "305": "T-342", "306": "T-433",
    "308": "T-434",
}
NAME = {"110listed": "110 (listed)", "110": "110 (#1372)"}
REBUILD = {"110listed": "110-listed", "110": "110-1372"}
KERNEL = {"176", "182", "208", "234", "306"}


def load(path):
    with open(path, encoding="utf-8") as handle:
        return json.load(handle)


def tex(value):
    """'1.234e-56' -> '1.2e-56' (kept as code-free plain text)."""
    if value is None:
        return "n/a"
    mant, _, exp = str(value).partition("e")
    if not exp:
        return str(value)
    m, e = float(mant), int(exp)
    while abs(m) >= 9.95:
        m, e = m / 10, e + 1
    return f"{m:.1f}e{e}"


def main():
    base = sys.argv[1]
    one, two = [], []
    for row in ROWS:
        reb = load(os.path.join(base, "rebuild", f"rebuild-{REBUILD.get(row, row)}.json"))
        co = load(os.path.join(base, "source", f"coords-{row}.json"))
        sy = load(os.path.join(base, "source", f"system-{row}.json"))
        s1, s2, s3 = co["S1"], co["S2"], sy["S3"]
        feas = s2.get("feasibility") or {}
        meet = co.get("S2_side_against_sides_csv", {}).get("intervals_meet")
        hfeas = reb.get("feasibility") or {}
        arr = (f"here: {tex(s1['largest_centre_deviation'])} / {tex(s1['largest_direction_deviation'])}"
               if s1.get("matched") else "NOT matched")
        uniq = ("here" if s3.get("zero_in_stated_box") else "NOT decided") + \
            f": {sy['equations']} eq., box {tex(sy['stated_radius'])}, q {tex(s3.get('q'))}"
        own = (f"{tex(s2.get('enclosure_width'))}; " + ("agrees" if meet else "DIFFERS"))
        if feas.get("feasible"):
            fz = f"here: gap {tex(feas['min_noncontact_lower_bound'])}"
        else:
            fz = f"read: {len(feas.get('undecided', []))} contacts not proved exact here, none violated"
        one.append(f"| {NAME.get(row, row)} | {HOUSE[row]} | {arr} | {uniq} | {own} | {fz} |")
        s4, s5 = sy.get("S4", {}), sy.get("S5", {})
        if s4.get("evaluated"):
            form = ("here" if s4["enclosures_meet"] else "DIFFERS") + f": within {tex(s4['formula_width'])}"
        else:
            form = "not checked (determinant form)"
        gap = s1.get("side_house_minus_source")
        sign = "above" if gap and not str(gap).startswith("-") else "BELOW"
        lit = reb.get("witness_side_minus_side", ["n/a"])[0]
        if row in KERNEL:
            mv = sy.get("multiplier_variables")
            loc = "read (stationary point, curvature)"
            if mv:
                loc += f"; here: {mv['strictly_positive']} of {mv['count']} stored multipliers positive"
        elif s5.get("computed") and s5["negative"] == 0 and s5["zero_or_undecided"] == 0:
            loc = f"here: all {s5['positive']} positive"
        elif s5.get("computed"):
            loc = (f"read: here {s5['positive']} positive, {s5['negative']} negative, "
                   f"{s5['zero_or_undecided']} about zero")
        else:
            loc = "read"
        mine = s2.get("multipliers") or {}
        if mine.get("computed"):
            own5 = f"{mine['positive']} / {mine['negative']} / {mine['zero_or_undecided']}"
        else:
            own5 = "not computed"
        hm = reb.get("multipliers") or {}
        hown = f"{hm['positive']} / {hm['negative']} / {hm['zero_or_undecided']}" if hm.get("computed") else "not computed"
        two.append(f"| {NAME.get(row, row)} | {form} | {sign} by {tex(gap)} | {tex(lit)}"
                   f"{'' if hfeas.get('feasible') else ' (feasibility not decided)'} | {loc} | {own5} | {hown} |")
    print("| Row | House | 1. Same arrangement (centre / direction deviation) | 2. One zero in the source's box | "
          "2. Rebuilt enclosure width; against `sides.csv` | 3. Feasible at the zero (smallest non-contact gap) |")
    print("| --- | --- | --- | --- | --- | --- |")
    print("\n".join(one))
    print()
    print("| Row | 4. Formula against the enclosure | 4. House side against the source's L | "
          "House side minus the house pattern's L | 5. Multipliers of the source's side system | "
          "Rebuilt from the source (+ / − / about 0) | Rebuilt from the house (+ / − / about 0) |")
    print("| --- | --- | --- | --- | --- | --- | --- |")
    print("\n".join(two))


if __name__ == "__main__":
    main()
