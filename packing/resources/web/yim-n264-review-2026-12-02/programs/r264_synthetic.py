"""A 13-square certificate with hand-placed contacts, for running the controls (lane r264).

    python -I -B r264_synthetic.py OUT.cert [open]

Decides nothing. The packing has exact contacts between squares and with the four
walls, three tilted squares and a quarter-turned one. With ``open``
every centre and the side are scaled by 1 + 10^-6, which opens every contact, so that
the controls run once on a certificate with touching pairs and once on one with none.
"""

from __future__ import annotations

import os
import sys
from fractions import Fraction as F

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import r264_reader

GAP = F(1, 1000)
ROWS = [
    # bottom row, gaps of 1/1000
    (F(1, 2), F(1, 2), F(0)),
    (F(3, 2) + GAP, F(1, 2), F(0)),
    (F(5, 2) + 2 * GAP, F(1, 2), F(0)),
    # two squares of one tilt, u = (3/5, 4/5), touching edge to edge: centres apart by v
    (F(151, 100), F(171, 100), F(1, 2)),
    (F(71, 100), F(231, 100), F(1, 2)),
    # a free square of another tilt
    (F(47, 20), F(47, 20), F(-1, 3)),
    # top row, touching each other and the top wall
    (F(1, 2), F(18, 5), F(0)),
    (F(3, 2), F(18, 5), F(0)),
    (F(5, 2), F(18, 5), F(0)),
    # right column, touching each other and the right wall
    (F(18, 5), F(1, 2), F(0)),
    (F(18, 5), F(3, 2), F(1)),
    (F(18, 5), F(5, 2), F(0)),
    (F(18, 5), F(7, 2), F(0)),
]
SIDE = F(41, 10)


def main(argv: list[str]) -> int:
    rows, side = ROWS, SIDE
    if len(argv) > 2 and argv[2] == "open":
        scale = 1 + F(1, 10**6)
        rows = [(x * scale, y * scale, t) for x, y, t in ROWS]
        side = SIDE * scale
    text = "# lane r264 synthetic certificate; it is no one's result\n" + r264_reader.write_text(
        len(rows), side, rows
    )
    with open(argv[1], "w", encoding="ascii", newline="\n") as handle:
        handle.write(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
