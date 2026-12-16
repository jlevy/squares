#!/usr/bin/env python3
"""Third pass on issue 1278: the three pinwheel packings replaced again, beside both earlier versions.

Decides nothing about validity; that is `r1278_route1_controls_v2.py`, run unchanged on
the three replaced witness files. This program reads its receipts and answers four
bookkeeping questions in exact rationals, as `r1278_pass2_compare.py` did for the second
pass:

1. Do the three replaced `.pin` certificates hold the packings of the three replaced
   Witness/v2 files? (The frozen `r1278_pin_equivalence.py`, with its count list set
   to the three.)
2. Is each third-version side strictly below the second-version side and the
   first-version side at the same count, and by how much?
3. Does the "decrease" column of the author's comment of 2026-12-16T10:15:56Z agree
   with the exact margin against the standing witness?
4. Does any neighbouring count of the standing partition cascade?

    python3 -I r1278_pass3_compare.py PIN_DIR WITNESS_DIR FIRST_OUT SECOND_OUT THIRD_OUT MANIFEST OUT_DIR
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

COUNTS = (421, 876, 999)

# The second comment's table, copied as data: new bound at 12 places, stated decrease.
COMMENT = {
    421: ("20.967154020948", "0.005189374860"),
    876: ("29.989254462627", "0.004103246814"),
    999: ("31.993784086525", "0.001259076188"),
}


def sides(out: Path, name: str) -> dict:
    return json.loads((out / name).read_text())["subjects"]


def main() -> int:
    pin_dir, witness_dir, first_out, second_out, third_out, manifest_path, out_dir = (Path(arg) for arg in sys.argv[1:8])
    out_dir.mkdir(parents=True, exist_ok=True)

    pins.COUNTS = COUNTS
    saved = sys.argv
    sys.argv = ["r1278_pin_equivalence.py", str(pin_dir), str(witness_dir), str(out_dir / "pin-equivalence.json")]
    pins_ok = pins.main() == 0
    sys.argv = saved

    route2 = [sides(out, "route2-cleanroom.json") for out in (first_out, second_out, third_out)]
    route1 = [sides(out, "route1-sqpack.json") for out in (first_out, second_out, third_out)]
    standing = json.loads((third_out / "standing-comparison.json").read_text())["comparison"]
    entries = {entry["n"]: manifest_side(entry) for entry in json.loads(manifest_path.read_text())["entries"]}

    rows = {}
    ok = pins_ok
    for n in COUNTS:
        key = str(n)
        side1, side2, side3 = (F(version[key]["side"]) for version in route2)
        routes_agree = all(F(r1[key]["side"]) == F(r2[key]["side"]) for r1, r2 in zip(route1, route2, strict=True))
        stand = F(standing[key]["standing_side"])
        claimed, stated_decrease = COMMENT[n]
        below = [m for m, side in entries.items() if m < n and side > side3]
        above = [m for m, side in entries.items() if m > n and side < side3]
        row = {
            "first_version_side": str(side1),
            "second_version_side": str(side2),
            "third_version_side": str(side3),
            "first_version_decimal_20": clean.decimal_text(side1, 20),
            "second_version_decimal_20": clean.decimal_text(side2, 20),
            "third_version_decimal_20": clean.decimal_text(side3, 20),
            "third_strictly_below_second": side3 < side2,
            "third_strictly_below_first": side3 < side1,
            "second_minus_third_decimal_20": clean.decimal_text(side2 - side3, 20),
            "first_minus_third_decimal_20": clean.decimal_text(side1 - side3, 20),
            "third_ceil12": clean.decimal_text(clean.ceil12(side3), 12),
            "comment_claimed12": claimed,
            "comment_claim_is_exact_ceil12": clean.ceil12(side3) == F(claimed),
            "standing_side": str(stand),
            "manifest_side_equals_standing": entries[n] == stand,
            "margin_against_standing_decimal_20": clean.decimal_text(stand - side3, 20),
            "third_strictly_below_standing": side3 < stand,
            "comment_decrease": stated_decrease,
            "comment_decrease_reference": "standing witness",
            "decrease_against_that_reference_nearest12": nearest12(stand - side3),
            "comment_decrease_matches_exact_nearest12": nearest12(stand - side3) == stated_decrease,
            "both_routes_agree_on_sides": routes_agree,
            "third_valid_both_routes": bool(route2[2][key]["valid"] and route1[2][key]["valid"]),
            "lower_counts_with_standing_side_above": below,
            "higher_counts_with_standing_side_below": above,
        }
        rows[key] = row
        ok = ok and row["third_strictly_below_second"] and row["third_strictly_below_first"]
        ok = ok and row["comment_claim_is_exact_ceil12"] and row["third_strictly_below_standing"]
        ok = ok and routes_agree and row["third_valid_both_routes"]
        ok = ok and not below and not above and row["comment_decrease_matches_exact_nearest12"]
        print(n, json.dumps({k: v for k, v in row.items() if "side" not in k or "strictly" in k}))
    payload = {"program": "r1278_pass3_compare.py", "counts": rows, "pin_equivalence_all_same": pins_ok, "all_ok": ok}
    (out_dir / "pin-comparison.json").write_text(json.dumps(payload, indent=1) + "\n")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
