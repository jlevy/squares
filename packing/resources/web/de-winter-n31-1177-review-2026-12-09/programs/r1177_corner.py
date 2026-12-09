"""Lane r1177: the axis-parallel square in the corner of the new board (after the freeze).

The decision found its least place there. This program evaluates, in exact rationals, the
capture of the unit square [L + eta - 1, L + eta]^2 (old-board coordinates) on the raised
and on the unraised field, the same square of T-366's own board (eta = 0), and the first
side on a grid of 10^-9 above the claimed one at which that square captures less than 1,
which no checker can then repair for this field embedded concentrically.

    python3 r1177_corner.py CERT.json.gz --eta 481/4000000 --total 30999999999/1000000000 --out OUT.json
"""

from __future__ import annotations

import argparse
import sys
from fractions import Fraction as F
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import r1177_common as rc  # noqa: E402

GRID = 10**9


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("cert")
    ap.add_argument("--eta", required=True)
    ap.add_argument("--total", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    cert = rc.load(args.cert)
    eta = F(args.eta)
    raised = rc.expand(rc.scaled_masses(cert, F(args.total) / cert.total_mass))
    plain = rc.expand(cert)
    side = cert.side

    def corner(rects: list[rc.Rect], pad: F) -> F:
        return rc.capture(rects, F(1), F(0), side + pad - F(1, 2), side + pad - F(1, 2))

    at = corner(raised, eta)
    lo, hi = 0, 2000  # steps of 1/GRID in the side, so 1/(2 GRID) in eta
    assert at >= 1 > corner(raised, eta + F(hi, 2 * GRID))
    while hi - lo > 1:
        mid = (lo + hi) // 2
        if corner(raised, eta + F(mid, 2 * GRID)) < 1:
            hi = mid
        else:
            lo = mid
    last, first = side + 2 * eta + F(lo, GRID), side + 2 * eta + F(hi, GRID)
    doc = {
        "program": "r1177_corner.py",
        "claimed_side": rc.tok(side + 2 * eta),
        "corner_square_capture_raised_field": float(at),
        "corner_square_margin_raised_field": float(at - 1),
        "corner_square_capture_exact": rc.tok(at),
        "corner_square_capture_unraised_field": float(corner(plain, eta)),
        "same_square_at_zero_padding": float(corner(raised, F(0))),
        "grid": f"1/{GRID}",
        "last_side_on_the_grid_where_it_captures_at_least_1": [rc.tok(last), float(last)],
        "first_side_on_the_grid_where_it_captures_less_than_1": [rc.tok(first), float(first)],
        "capture_there": float(corner(raised, eta + F(hi, 2 * GRID))),
        "first_failing_side_minus_claimed_side": float(first - side - 2 * eta),
        "share_of_the_claimed_gain": float((first - side - 2 * eta) / (2 * eta)),
    }
    rc.dump(doc, args.out)
    sys.stdout.write(str({k: v for k, v in doc.items() if k != "corner_square_capture_exact"}) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
