#!/usr/bin/env python3
"""Fourth pass on issue 1278: the two pinwheel packings replaced again, beside the earlier versions.

Decides nothing about validity; that is `r1278_route1_controls_v2.py`, run unchanged on
the two replaced witness files. This program reads its receipts and answers four
bookkeeping questions in exact rationals, as `r1278_pass3_compare.py` did for the third
pass:

1. Do the two replaced `.pin` certificates hold the packings of the two replaced
   Witness/v2 files? (The frozen `r1278_pin_equivalence.py`, with its count list set
   to the two.)
2. Is each new side strictly below every earlier version's side at the same count, and
   by how much? 876 has three earlier versions (passes 1, 2, 3); 937 has two (passes 1
   and 2, the second being the file at the third pin as well).
3. Does the "decrease" column of the author's comment of 2026-12-16T17:44:49Z agree
   with the exact margin against the standing witness?
4. Does any neighbouring count of the standing partition cascade?

    python3 -I r1278_pass4_compare.py PIN_DIR WITNESS_DIR FIRST_OUT SECOND_OUT THIRD_OUT FOURTH_OUT MANIFEST OUT_DIR
"""

from __future__ import annotations

import json
import sys
from fractions import Fraction as F
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import r1278_exact as clean  # noqa: E402
import r1278_pin_equivalence as pins  # noqa: E402
from r1278_pass2_compare import manifest_side, nearest12  # noqa: E402

COUNTS = (876, 937)

# The third comment's table, copied as data: new bound at 12 places, stated decrease.
COMMENT = {
    876: ("29.989254462592", "0.004103246848"),
    937: ("30.993108152723", "0.006643176520"),
}


def sides(out: Path, name: str) -> dict:
    return json.loads((out / name).read_text())["subjects"]


def main() -> int:
    pin_dir, witness_dir, *outs, manifest_path, out_dir = (Path(arg) for arg in sys.argv[1:9])
    out_dir.mkdir(parents=True, exist_ok=True)

    pins.COUNTS = COUNTS
    saved = sys.argv
    sys.argv = ["r1278_pin_equivalence.py", str(pin_dir), str(witness_dir), str(out_dir / "pin-equivalence.json")]
    pins_ok = pins.main() == 0
    sys.argv = saved

    route2 = [sides(out, "route2-cleanroom.json") for out in outs]
    route1 = [sides(out, "route1-sqpack.json") for out in outs]
    standing = json.loads((outs[3] / "standing-comparison.json").read_text())["comparison"]
    entries = {entry["n"]: manifest_side(entry) for entry in json.loads(manifest_path.read_text())["entries"]}

    rows = {}
    ok = pins_ok
    for n in COUNTS:
        key = str(n)
        new = F(route2[3][key]["side"])
        earlier = {f"pass{i + 1}": F(route2[i][key]["side"]) for i in range(3) if key in route2[i]}
        routes_agree = all(F(r1[key]["side"]) == F(r2[key]["side"]) for r1, r2 in zip(route1, route2, strict=True) if key in r2)
        stand = F(standing[key]["standing_side"])
        claimed, stated_decrease = COMMENT[n]
        below = [m for m, side in entries.items() if m < n and side > new]
        above = [m for m, side in entries.items() if m > n and side < new]
        previous = earlier[max(earlier)]
        row = {
            "earlier_version_sides": {name: str(side) for name, side in earlier.items()},
            "earlier_version_decimal_20": {name: clean.decimal_text(side, 20) for name, side in earlier.items()},
            "previous_version_read_in": max(earlier),
            "new_side": str(new),
            "new_decimal_20": clean.decimal_text(new, 20),
            "new_strictly_below_each_earlier": {name: new < side for name, side in earlier.items()},
            "earlier_minus_new_decimal_20": {name: clean.decimal_text(side - new, 20) for name, side in earlier.items()},
            "previous_minus_new_decimal_20": clean.decimal_text(previous - new, 20),
            "new_ceil12": clean.decimal_text(clean.ceil12(new), 12),
            "comment_claimed12": claimed,
            "comment_claim_is_exact_ceil12": clean.ceil12(new) == F(claimed),
            "standing_side": str(stand),
            "manifest_side_equals_standing": entries[n] == stand,
            "margin_against_standing_decimal_20": clean.decimal_text(stand - new, 20),
            "new_strictly_below_standing": new < stand,
            "comment_decrease": stated_decrease,
            "comment_decrease_reference": "standing witness",
            "decrease_against_that_reference_nearest12": nearest12(stand - new),
            "comment_decrease_matches_exact_nearest12": nearest12(stand - new) == stated_decrease,
            "both_routes_agree_on_sides": routes_agree,
            "new_valid_both_routes": bool(route2[3][key]["valid"] and route1[3][key]["valid"]),
            "lower_counts_with_standing_side_above": below,
            "higher_counts_with_standing_side_below": above,
        }
        rows[key] = row
        ok = ok and all(row["new_strictly_below_each_earlier"].values())
        ok = ok and row["comment_claim_is_exact_ceil12"] and row["new_strictly_below_standing"]
        ok = ok and routes_agree and row["new_valid_both_routes"]
        ok = ok and not below and not above and row["comment_decrease_matches_exact_nearest12"]
        print(n, json.dumps({k: v for k, v in row.items() if "side" not in k or "strictly" in k}))
    payload = {"program": "r1278_pass4_compare.py", "counts": rows, "pin_equivalence_all_same": pins_ok, "all_ok": ok}
    (out_dir / "pin-comparison.json").write_text(json.dumps(payload, indent=1) + "\n")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
