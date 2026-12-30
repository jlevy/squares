"""Count the rows of a directional-selector table (the data93.txt format) with and without a shift.

Reads the table as verify.cpp's readTable describes it: a header K U nh ns W, nh heights and ns + 1 piece
ends in units 1/U, the row count, then one row per line as line index, piece index, weight w (units 2^-26 per
unit length) and the shift's 14 values f (units 1/128), and a last line n tn td. A row has no shift when all 14
values are 0. Prints the total weight the rows give with the board's 8 symmetries, in exact rationals, as a
control on the reading, and the selector at the middle of the rows the arguments name, counted from 1.
Runs no program of the source and imports nothing from it.

    python -I rows93.py TABLE [ROW ...]

TABLE may be the stored .gz copy.
"""

import gzip
import hashlib
import sys
from fractions import Fraction


def main() -> None:
    path = sys.argv[1]
    raw = open(path, "rb").read()
    if path.endswith(".gz"):
        raw = gzip.decompress(raw)
    print("input", path.split("/")[-1], "decompressed sha256", hashlib.sha256(raw).hexdigest())
    words = raw.decode().split()
    pos = 0

    def take(count: int) -> list[int]:
        nonlocal pos
        out = [int(v) for v in words[pos : pos + count]]
        pos += count
        return out

    k, u, nh, ns, w_unit = take(5)
    heights = take(nh)
    ends = take(ns + 1)
    (rows,) = take(1)
    table = []
    for _ in range(rows):
        line, piece, w = take(3)
        shift = take(14)
        table.append((line, piece, w, shift))
    n, tn, td = take(3)
    assert pos == len(words), "trailing words"
    print(f"board side {k}, positions in units 1/{u}, {nh} heights, {ns} pieces, weights in units 1/{w_unit}")
    print(f"rows {rows}; last line n = {n}, least claim {tn}/{td} = {Fraction(tn, td)}")
    plain = [i for i, (_, _, _, f) in enumerate(table) if not any(f)]
    print(f"rows without a shift (all 14 values 0): {len(plain)}; with a shift: {rows - len(plain)}")
    total = sum(Fraction(8 * w * (ends[p + 1] - ends[p]), w_unit * u) for _, p, w, _ in table)
    print(f"total weight with the 8 symmetries: {float(total):.9f} (exact {total.numerator}/{total.denominator})")
    for arg in sys.argv[2:]:
        r = int(arg)
        line, piece, w, f = table[r - 1]
        lo, hi = Fraction(ends[piece], u), Fraction(ends[piece + 1], u)
        h = Fraction(heights[line], u)
        print(
            f"row {r} (from 1): h = {float(h)}, piece [{float(lo)}, {float(hi)}], middle X = {float((lo + hi) / 2)},"
            f" weight {w}, shift {'none' if not any(f) else ' '.join(map(str, f))}"
        )


if __name__ == "__main__":
    main()
