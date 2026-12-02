"""Lane r1113: write out a two-band packing from a table row with explicit end-fill counts.

Written after the checker's freeze, for the comparison: Joost de Winter's table of issue
1019 (``above1000/bands/bounds.csv`` at cc20a26) states each packing as a row, not a file.
This program is this lane's own expansion of one row, written from the row format and
from the source's ``bands/verify_refined.py`` read as a specification; it runs none of the
source's code. It decides nothing: whatever it writes is decided by r1113_check.py, and a
file that checker accepts is a packing of its ``n`` squares in its side, whether or not it
is the file the source's exporter would write.

    python -I -B r1113_expand_row.py BOUNDS.csv N OUT.cert

A row gives n, K, side_exact S, bV, tV, V, bH, tH, H. A pattern ``R:a0,a1,..:b0,b1,..``
is the number of tilted rows and the numbers of upright squares at each level of the near
and the far end. For a band of width b, tilt t (c, s as in the reader) and length L:
W = b c + s, row pitch 1/c, row height b s + c. A level-i end square row of m squares
occupies [W - m, W] x [i, i + 1] and needs the lift y >= i + 1 - (W - m - s) s / c; the
near lift is the least that serves every near level (at least 0), and the far end is the
same construction turned half round, with the lift the free length leaves.
"""

from __future__ import annotations

import csv
import os
import sys
from fractions import Fraction as Q

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import r1113_reader as reader

HALF = Q(1, 2)


def pattern(text: str) -> tuple[int, list[int], list[int]]:
    rows, near, far = text.split(":")
    return int(rows), [int(v) for v in near.split(",") if v], [int(v) for v in far.split(",") if v]


def band(width: int, t: Q, length: Q, shape: tuple[int, list[int], list[int]]) -> tuple[Q, list[tuple[Q, Q, Q]]]:
    rows, near, far = shape
    c, s = reader.direction(t)
    w = width * c + s
    free = length - (rows - 1) / c - (width * s + c)

    def needed(counts: list[int]) -> Q:
        return max([Q(0)] + [i + 1 - (w - m - s) * s / c for i, m in enumerate(counts)])

    lift = needed(near)
    if free < 0 or needed(far) > free - lift or any(m <= 0 or m > w for m in near + far):
        raise ValueError("the row's band does not fit as this program reads it")
    out = [(s + (i + HALF) * c - HALF * s, lift + j / c + (i + HALF) * s + HALF * c, t) for j in range(rows) for i in range(width)]
    for turned, counts in ((False, near), (True, far)):
        for level, m in enumerate(counts):
            for k in range(m):
                x, y = w - m + k + HALF, level + HALF
                out.append((w - x, length - y, Q(0)) if turned else (x, y, Q(0)))
    return w, out


def main(argv: list[str]) -> int:
    table, n, dest = argv[1], int(argv[2]), argv[3]
    with open(table, newline="", encoding="ascii") as stream:
        row = next(r for r in csv.DictReader(stream) if int(r["n"]) == n)
    k, bv, bh = int(row["K"]), int(row["bV"]), int(row["bH"])
    side, tv, th = Q(row["side_exact"]), Q(row["tV"]), Q(row["tH"])
    wv, vband = band(bv, tv, side, pattern(row["V"]))
    wh, hband = band(bh, th, Q(k - bv), pattern(row["H"]))
    if k - bv + wv > side or k - bh + wh > side:
        raise ValueError("a band is wider than the side leaves")
    squares = [(i + HALF, j + HALF, Q(0)) for i in range(k - bv) for j in range(k - bh)]
    squares += [(k - bv + x, y, t) for x, y, t in vband]
    squares += [(y, k - bh + x, -t) for x, y, t in hband]
    if len(squares) < n:
        raise ValueError(f"the row holds {len(squares)} squares, fewer than {n}")
    kept = squares[len(squares) - n :]
    with open(dest, "w", encoding="ascii") as stream:
        stream.write(f"# lane r1113's expansion of the n = {n} row of a two-band table\n")
        stream.write(reader.write_text(n, side, kept))
    print(f"wrote {n} of {len(squares)} squares, side {reader.decimal(side, 20)}; slack V {reader.scientific(side - (k - bv + wv))}, H {reader.scientific(side - (k - bh + wh))}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
