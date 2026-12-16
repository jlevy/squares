#!/usr/bin/env python3
"""Second pass on issue 1278: the six replaced pinwheel packings beside the first six.

Decides nothing about validity; that is `r1278_route1_controls_v2.py`, run unchanged on
the six replaced witness files. This program reads its receipts and answers four
bookkeeping questions in exact rationals:

1. Do the six replaced `.pin` certificates hold the packings of the six replaced
   Witness/v2 files? (The frozen `r1278_pin_equivalence.py`, with its count list set
   to the six.)
2. Is each second-pin side strictly below the first-pin side at the same count, and by
   how much?
3. Does the "decrease" column of the author's comment of 2026-12-16T09:02:47Z agree
   with the exact margin against the standing witness, and at 1000 against which
   reference?
4. Does any neighbouring count of the standing partition cascade?

    python3 -I r1278_pass2_compare.py PIN_DIR WITNESS_DIR FIRST_OUT SECOND_OUT MANIFEST OUT_DIR
"""

from __future__ import annotations

import json
import sys
from fractions import Fraction as F
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import r1278_exact as clean  # noqa: E402
import r1278_pin_equivalence as pins  # noqa: E402

COUNTS = (421, 707, 876, 937, 999, 1000)

# The comment's table, copied as data: new bound at 12 places, stated decrease.
COMMENT = {
    421: ("20.967154020954", "0.005189374854"),
    707: ("26.993277762041", "0.001847383392"),
    876: ("29.989254497074", "0.004103212366"),
    937: ("30.993108152817", "0.006643176426"),
    999: ("31.994504636621", "0.000538526092"),
    1000: ("31.996790888867", "0.000207836238"),
}
# The claim-only figure the partition manifest carries at 1000, which both versions of
# the source README print as the "current" value there.
CLAIM_ONLY_1000 = "31.996998725105293"


def nearest12(value: F) -> str:
    scaled = value * 10**12
    rounded = (2 * scaled.numerator + scaled.denominator) // (2 * scaled.denominator)
    return f"{rounded // 10**12}.{rounded % 10**12:012d}"


def manifest_side(entry: dict) -> F:
    """The manifest's side: exact where the entry is rational, its binary64 value where algebraic."""
    try:
        return F(entry["side_exact"])
    except ValueError:
        return F(entry["side_float"])


def main() -> int:
    pin_dir, witness_dir, first_out, second_out, manifest_path, out_dir = (Path(arg) for arg in sys.argv[1:7])
    out_dir.mkdir(parents=True, exist_ok=True)

    pins.COUNTS = COUNTS
    saved = sys.argv
    sys.argv = ["r1278_pin_equivalence.py", str(pin_dir), str(witness_dir), str(out_dir / "pin-equivalence.json")]
    pins_ok = pins.main() == 0
    sys.argv = saved

    first = json.loads((first_out / "route2-cleanroom.json").read_text())["subjects"]
    second = json.loads((second_out / "route2-cleanroom.json").read_text())["subjects"]
    first_r1 = json.loads((first_out / "route1-sqpack.json").read_text())["subjects"]
    second_r1 = json.loads((second_out / "route1-sqpack.json").read_text())["subjects"]
    standing = json.loads((second_out / "standing-comparison.json").read_text())["comparison"]
    entries = {entry["n"]: manifest_side(entry) for entry in json.loads(manifest_path.read_text())["entries"]}

    rows = {}
    ok = pins_ok
    for n in COUNTS:
        key = str(n)
        side1, side2 = F(first[key]["side"]), F(second[key]["side"])
        routes_agree = F(second_r1[key]["side"]) == side2 and F(first_r1[key]["side"]) == side1
        stand = F(standing[key]["standing_side"])
        claimed, stated_decrease = COMMENT[n]
        margin = stand - side2
        reference = F(CLAIM_ONLY_1000) if n == 1000 else stand
        below = [m for m, side in entries.items() if m < n and side > side2]
        above = [m for m, side in entries.items() if m > n and side < side2]
        row = {
            "first_pin_side": str(side1),
            "second_pin_side": str(side2),
            "first_pin_decimal_20": clean.decimal_text(side1, 20),
            "second_pin_decimal_20": clean.decimal_text(side2, 20),
            "second_strictly_below_first": side2 < side1,
            "first_minus_second_decimal_20": clean.decimal_text(side1 - side2, 20),
            "second_ceil12": clean.decimal_text(clean.ceil12(side2), 12),
            "comment_claimed12": claimed,
            "comment_claim_is_exact_ceil12": clean.ceil12(side2) == F(claimed),
            "standing_side": str(stand),
            "manifest_side_equals_standing": entries[n] == stand,
            "margin_against_standing_decimal_20": clean.decimal_text(margin, 20),
            "second_strictly_below_standing": side2 < stand,
            "comment_decrease": stated_decrease,
            "comment_decrease_reference": "claim-only figure " + CLAIM_ONLY_1000 if n == 1000 else "standing witness",
            "decrease_against_that_reference_nearest12": nearest12(reference - side2),
            "comment_decrease_matches_exact_nearest12": nearest12(reference - side2) == stated_decrease,
            "both_routes_agree_on_sides": routes_agree,
            "second_valid_both_routes": bool(second[key]["valid"] and second_r1[key]["valid"]),
            "lower_counts_with_standing_side_above": below,
            "higher_counts_with_standing_side_below": above,
        }
        rows[key] = row
        ok = ok and row["second_strictly_below_first"] and row["comment_claim_is_exact_ceil12"]
        ok = ok and row["second_strictly_below_standing"] and routes_agree and row["second_valid_both_routes"]
        ok = ok and not below and not above and row["comment_decrease_matches_exact_nearest12"]
        print(n, json.dumps({k: v for k, v in row.items() if "side" not in k or "strictly" in k}))
    payload = {"program": "r1278_pass2_compare.py", "counts": rows, "pin_equivalence_all_same": pins_ok, "all_ok": ok}
    (out_dir / "pin-comparison.json").write_text(json.dumps(payload, indent=1) + "\n")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
