"""The slide that carries the Lean packing's diamonds to the repository's (lane-r1375).

Written after the checker freeze.  Moves every tilted square of FILE_A by (t, t) with
t = 2 - (5/4) sqrt 2 and compares the result with FILE_B up to the box's symmetries,
with the frozen `r1375_gobel.py`.  Usage: python3 -I r1375_slide.py FILE_A FILE_B
"""

from __future__ import annotations

import json
import os
import sys
from fractions import Fraction

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from r1375_gobel import ZERO, add, check, compare, load  # noqa: E402

side_a, a = load(sys.argv[1])
side_b, b = load(sys.argv[2])
t = (Fraction(2), Fraction(-5, 4))
moved = [(add(x, t), add(y, t), c, s) if s != ZERO else (x, y, c, s) for x, y, c, s in a]
out = {"slide": "every tilted square moved by (t, t), t = 2 - (5/4) sqrt 2 = 0.2322...", "moved_packing": check(side_a, moved)["accepted"], **compare(side_a, moved, side_b, b)}
sys.stdout.write(json.dumps(out) + "\n")
raise SystemExit(0 if out["identical_up_to_symmetry"] else 1)
