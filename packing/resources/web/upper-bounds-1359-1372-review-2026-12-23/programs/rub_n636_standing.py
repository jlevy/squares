#!/usr/bin/env python3
"""The standing witness at 636, which is algebraic, read by Route 1 alone.

Written by lane-rub after the frozen driver had run: the driver's Route 2 reads
rational files only and refused this one, and devtools.contraction_margin refuses it
too. This program decides nothing about the new packing. It records what
sqpack.witness.exact_verify returns for the standing file (side, touching pairs), and
encloses the gain 13 + 9*sqrt(2) - S between rationals with an integer square root.

A packing with one touching pair has uniform-contraction margin 0: for a touching pair
the largest of |u.d| - T over the four edge normals is 0, and scaling the centre
difference d by a factor below 1 makes every |u.d| smaller while T > 0 stays, so the
pair overlaps. So `touching_pairs > 0` gives lambda* = 1 without the tool.

    python3 -I rub_n636_standing.py STANDING_n-0636.yaml SCHEMA NEW_SIDE OUT.json
"""

from __future__ import annotations

import hashlib
import json
import sys
from fractions import Fraction
from math import isqrt
from pathlib import Path

import sqpack.witness as sq
from sqpack.witness import exact_verify


def main() -> int:
    path, schema, new_side, out = (
        Path(sys.argv[1]),
        Path(sys.argv[2]),
        sys.argv[3],
        Path(sys.argv[4]),
    )
    document = sq.load_yaml(path.read_text(encoding="utf-8"))
    witness = sq.validate_witness_document(document, path=schema.parent / path.name)
    result, report = exact_verify(witness)
    inner = document["witness"]
    scale = 10**40
    low = Fraction(isqrt(2 * scale * scale), scale)
    high = low + Fraction(1, scale)
    assert low * low <= 2 < high * high
    a, b = (Fraction(c) for c in inner["side"])
    new = Fraction(new_side)
    gain_low, gain_high = a + b * low - new, a + b * high - new
    payload = {
        "program": "rub_n636_standing.py",
        "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
        "scalar": inner["scalar"],
        "side_coefficients_in_1_and_root": inner["side"],
        "route1_valid": bool(result["verification_passed"]),
        "route1_side": str(result["side"]),
        "pairs_tested": result["pairs_tested"],
        "touching_pairs": getattr(report, "touching_pairs", None),
        "container_contacts": getattr(report, "container_contacts", None),
        "new_side": str(new),
        "gain_lower": str(gain_low),
        "gain_upper": str(gain_high),
        "gain_lower_float": float(gain_low),
        "gain_positive": gain_low > 0,
        "contraction_margin_is_zero_by_touching_pair": bool(
            getattr(report, "touching_pairs", 0)
        ),
    }
    out.write_text(json.dumps(payload, indent=1) + "\n", encoding="utf-8")
    sys.stdout.write(
        json.dumps({k: v for k, v in payload.items() if k != "scalar"}, indent=1)[:900] + "\n"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
