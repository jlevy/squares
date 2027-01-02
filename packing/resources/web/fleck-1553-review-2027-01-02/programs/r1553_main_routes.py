#!/usr/bin/env python3
"""Decide an `x y t` packing with this repository's two exact routes.

Written by lane-r1553. It holds no geometry of its own: the text goes to the repository's
reader of Evan Daniel's certificate format (`devtools.evand_exact_certificates.parse`,
`n S` and then `n` rows `x y t`) behind a header line this program writes, and the
`Certificate` it returns goes to the two routes `devtools.evand_arrangement_reports.run_case`
runs for every registered upper bound of that format: `sqpack.witness.exact_verify` on the
centre-and-basis `Witness/v2`, and `devtools.check_rational_witness_independent.check_squares`
on the corners, both over all pairs, here on GMP rationals.

Two boxes are decided, and no number is rounded in either:

- `as-posted`: the posted rows unchanged in [0, CLAIM]^2, the header `N CLAIM`. This is
  the claim itself: the packing as placed lies in a box of the claimed side.
- `exact-side`: every centre moved by minus the least corner coordinate on each axis, and
  the box of side max(x extent, y extent). The shift is one exact rational per axis,
  written as `p/q`, which the reader accepts; the side is the least box the layout as
  placed fits in.

A file the reader refuses, or a packing a route refuses, is reported and not raised.

    python3 -I r1553_main_routes.py PACKING_DIR FILE N CLAIM [OUT.json]
"""

from __future__ import annotations

import hashlib
import json
import sys
from fractions import Fraction
from pathlib import Path
from typing import Any


def main() -> int:  # noqa: PLR0914
    packing, path, n, claim = Path(sys.argv[1]), Path(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
    sys.path.insert(0, str(packing.resolve()))
    from devtools import evand_arrangement_reports as kernel  # noqa: PLC0415
    from devtools import evand_exact_certificates as legacy  # noqa: PLC0415

    raw = path.read_bytes()
    result: dict[str, Any] = {
        "file_sha256": hashlib.sha256(raw).hexdigest(),
        "n": n,
        "claim": claim,
        "accepted": False,
    }

    def routes(certificate: Any) -> dict[str, Any]:
        first, _report = legacy.exact_verify(kernel.to_witness(certificate), rational_backend="gmp")
        second = legacy.independent.check_squares(
            legacy.corner_squares(certificate), certificate.side, rational_backend="gmp"
        )
        keys = (
            "verification_passed",
            "n",
            "side",
            "pairs_tested",
            "minimum_containment_clearance",
            "minimum_best_pair_gap",
            "failures",
        )
        return {
            "exact_verify": {key: first[key] for key in keys},
            "independent": {key: second[key] for key in keys},
            "both_pass": bool(first["verification_passed"] and second["verification_passed"]),
        }

    try:
        posted = legacy.parse(f"{n} {claim}\n" + raw.decode("ascii"), expected_n=n)
    except (legacy.CertificateError, UnicodeDecodeError) as error:
        result["refused_by_reader"] = str(error)
    else:
        if len(set(posted.poses)) != n:
            result["repeated_pose"] = True
        result["as_posted"] = routes(posted)
        squares = legacy.corner_squares(posted)
        xs = [x for square in squares for x, _ in square]
        ys = [y for square in squares for _, y in square]
        side = max(max(xs) - min(xs), max(ys) - min(ys))
        moved = legacy.Certificate(
            n,
            side,
            tuple(legacy.Pose(p.x - min(xs), p.y - min(ys), p.t) for p in posted.poses),
        )
        reread = legacy.parse(legacy.serialize(moved), expected_n=n)
        if reread != moved:
            message = "the shifted certificate does not survive the repository's own format"
            raise AssertionError(message)
        result["exact_side"] = routes(reread)
        left, right, gap, _direction = legacy.tightest_pair(reread)
        result["shift"] = [str(min(xs)), str(min(ys))]
        result["side"] = str(side)
        result["side_decimal"] = legacy.terminating_decimal(side)
        result["side_ceiling_15"] = legacy.ceiling_decimal(side, 15)
        result["side_at_most_claim"] = side <= Fraction(claim)
        result["claim_less_side"] = str(Fraction(claim) - side)
        result["tightest_pair_lines"] = [left + 1, right + 1]
        result["tightest_pair_gap"] = str(gap)
        result["tightest_pair_gap_float"] = float(gap)
        result["accepted"] = bool(
            result["as_posted"]["both_pass"]
            and result["exact_side"]["both_pass"]
            and result["side_at_most_claim"]
        )
    text = json.dumps(result, indent=2) + "\n"
    if len(sys.argv) > 5:
        Path(sys.argv[5]).write_text(text, encoding="utf-8")
    sys.stdout.write(text)
    return 0 if result["accepted"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
