"""Control K7b, written after the checker freeze (review of issue 1286).

The frozen control K7 was to drop the heaviest row touching the frame boundary. No row
of the field touches the frame boundary, so K7 dropped nothing. K7b replaces it: it drops
the heaviest input row with an image meeting the unit square at the axis minimiser (the
corner pose), and reruns the frozen axis decision at t = 0. It also reports how close the
field comes to the frame boundary. It uses the frozen modules unchanged.
"""

from __future__ import annotations

import argparse
import json
from fractions import Fraction
from pathlib import Path

from r1286_axis import AxisField
from r1286_field import Field, centred_rects, d4_images, field_from_doc, parse_field, read_field_bytes


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--zip", type=Path, required=True)
    ap.add_argument("--member", required=True)
    ap.add_argument("--side", required=True)
    ap.add_argument("--out", type=Path, required=True)
    args = ap.parse_args()
    side = Fraction(args.side)
    field = field_from_doc(parse_field(read_field_bytes(args.zip, args.member, None)))
    half = Fraction(1, 2)
    d0 = side / 2 - half
    centre = field.frame / 2 + d0  # corner pose, frame coordinates
    qlo, qhi = centre - half, centre + half
    gap = min(min(r[0], r[1], field.frame - r[2], field.frame - r[3]) for r in field.rows)
    best, best_mass = -1, Fraction(0)
    for idx, row in enumerate(field.rows):
        for x0, y0, x1, y1 in d4_images(row, field.frame):
            if x0 < qhi and x1 > qlo and y0 < qhi and y1 > qlo and row[4] > best_mass:
                best, best_mass = idx, row[4]
    rows = tuple(row for idx, row in enumerate(field.rows) if idx != best)
    dropped = AxisField(centred_rects(Field(field.n, field.frame, rows, None, 0)))
    res = dropped.decide(half, d0, quadrant=True)
    out = {
        "least_distance_of_any_row_to_the_frame_boundary": str(gap),
        "board_margin_beyond_frame": str((side - field.frame) / 2),
        "K7b_dropped_row": best,
        "K7b_dropped_row_mass": str(best_mass),
        "K7b": res,
    }
    args.out.write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
