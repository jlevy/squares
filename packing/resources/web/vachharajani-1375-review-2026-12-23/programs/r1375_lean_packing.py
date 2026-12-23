"""The packing of `SqPack.T3.TwoCorners.packable_band 4 5`, transcribed by hand (lane-r1375).

Written after the checker freeze, from the definitions `axis`, `diamond`, `flank`, `corner`
and `centers` of `s38/lean/SqPack/SqPack/T3/TwoCorners.lean` at the pin.  It writes the 38
poses in the format of `r1375_gobel.py`.  With rad = sqrt(2)/2 and side = 6 + rad:

    flank east (i, j), 0 <= j <= i <= 4:  axis (i + 1 + rad) j   -> centre (i + 3/2 + rad, j + 1/2)
    flank west (i, j):                    axis j (i + 1 + rad)   -> centre (j + 1/2, i + 3/2 + rad)
    corner near, far:                     axis 0 0, axis (side - 1) (side - 1)
    diamond idx, 0 <= idx <= 5:           centre (c, c), c = 1 + rad/2 + idx * rad, angle pi/4

Usage: python3 -I r1375_lean_packing.py OUT.json
"""

from __future__ import annotations

import json
import sys
from fractions import Fraction as F


def num(a: F | int, b: F | int = 0) -> list[str]:
    """a + b*sqrt(2) in the file's form."""
    return [str(F(a)), str(F(b))]


def main(out: str) -> int:
    """Write the file."""
    up = [num(1), num(0)]
    tilt = [num(0, F(1, 2)), num(0, F(1, 2))]
    squares = []
    for i in range(5):
        for j in range(i + 1):
            squares.append({"c": [num(F(2 * i + 3, 2), F(1, 2)), num(F(2 * j + 1, 2))], "dir": up})
            squares.append({"c": [num(F(2 * j + 1, 2)), num(F(2 * i + 3, 2), F(1, 2))], "dir": up})
    squares.append({"c": [num(F(1, 2)), num(F(1, 2))], "dir": up})
    squares.append({"c": [num(F(11, 2), F(1, 2)), num(F(11, 2), F(1, 2))], "dir": up})
    for idx in range(6):
        c = num(1, F(1, 4) + F(idx, 2))
        squares.append({"c": [c, c], "dir": tilt})
    with open(out, "w", encoding="utf-8") as handle:
        json.dump({"side": num(6, F(1, 2)), "squares": squares}, handle, indent=1)
        handle.write("\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1]))
