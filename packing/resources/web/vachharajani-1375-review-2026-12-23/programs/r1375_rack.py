"""The marks and mirrors of the Lean source against this lane's transcription (lane-r1375).

Written after the findings freeze.  Reads the definition `rack` of
`SqPack/T3/ControlBoard.lean` (a flat list x.num, x.den, y.num, y.den) and the arrays
`mirrorH`, `mirrorV` of `SqPack/T3/Opus/Engine/Blocks.lean` as text, and compares them,
index by index, with the 45 marks that `r1375_marks.py` took from the table of PROOF.md
and with the two reflections that `r1375_orbits.py` derives from the coordinates.

Usage: python3 -I r1375_rack.py CONTROLBOARD_LEAN BLOCKS_LEAN
"""

from __future__ import annotations

import json
import os
import re
import sys
from fractions import Fraction

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from r1375_marks import B_UNITS, MARKS, RHO, UNIT  # noqa: E402
from r1375_orbits import group  # noqa: E402

control = open(sys.argv[1], encoding="utf-8").read()
blocks = open(sys.argv[2], encoding="utf-8").read()

flat = [int(v) for v in re.search(r"def rack : List QPt := \(pts \[([^\]]*)\]", control).group(1).split(",")]  # type: ignore[union-attr]
rack = [(Fraction(flat[i], flat[i + 1]), Fraction(flat[i + 2], flat[i + 3])) for i in range(0, len(flat), 4)]
mine = [(Fraction(x, UNIT), Fraction(y, UNIT)) for x, y in MARKS]
board = re.search(r"def board : ℚ := mkQ (\d+) (\d+)", control)
core = re.search(r"core := mkQ (\d+) (\d+)", control)


def array(name: str) -> list[int]:
    """A literal array of naturals."""
    body = re.search(rf"def {name} : Array Nat := #\[([^\]]*)\]", blocks).group(1)  # type: ignore[union-attr]
    return [int(v) for v in body.split(",")]


perms = group(MARKS)  # identity, flip y, flip x, both (itertools.product over (flip_x, flip_y))
out = {
    "lean_marks": len(rack),
    "marks_equal_index_by_index": rack == mine,
    "lean_board_equals_B": Fraction(int(board.group(1)), int(board.group(2))) == Fraction(B_UNITS, UNIT),  # type: ignore[union-attr]
    "lean_core_equals_rho": Fraction(int(core.group(1)), int(core.group(2))) == RHO,  # type: ignore[union-attr]
    "mirrorH_is_flip_x": array("mirrorH") == perms[2],
    "mirrorV_is_flip_y": array("mirrorV") == perms[1],
}
sys.stdout.write(json.dumps(out) + "\n")
raise SystemExit(0 if all(v is True or v == 45 for v in out.values()) else 1)
