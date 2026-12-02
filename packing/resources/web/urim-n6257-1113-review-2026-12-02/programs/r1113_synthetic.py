"""Lane r1113: a 14-square synthetic certificate with hand-placed contacts, to run the
controls program on before the real certificate exists. Decides nothing.

    python -I -B r1113_synthetic.py OUT.cert

A 3 by 3 grid; two 3-4-5 squares (t = 1/2) in a row to its right, the first with a corner
on the grid's right edge and on the floor, the second reaching x = 5; their transposes
(t = -1/2) above the grid, reaching y = 5; and one aligned square 1/20 above the second
tilted square's top corner. The side is 5.
"""

from __future__ import annotations

import os
import sys
from fractions import Fraction as Q

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import r1113_reader as reader

rows = [(Q(1, 2) + i, Q(1, 2) + j, Q(0)) for i in range(3) for j in range(3)]
right = [(Q(37, 10), Q(7, 10), Q(1, 2)), (Q(43, 10), Q(15, 10), Q(1, 2))]
rows += right
rows += [(y, x, -t) for x, y, t in right]
rows.append((Q(44, 10), Q(275, 100), Q(0)))
with open(sys.argv[1], "w", encoding="ascii") as stream:
    stream.write("# lane r1113's synthetic certificate\n")
    stream.write(reader.write_text(len(rows), Q(5), rows))
