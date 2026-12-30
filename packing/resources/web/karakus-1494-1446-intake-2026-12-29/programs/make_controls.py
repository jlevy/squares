"""Write two negative controls of a corner Witness/v2 written by pin_to_witness.py.

Written by lane-aq-1229 on 29 December 2026. `side`: the container side lowered by
10^-15, which must fail containment. `duplicate`: square s2's corners replaced by s1's,
which must fail as an overlap. Both verifiers must refuse both.

Usage: python -I make_controls.py WITNESS_YAML OUT_DIR
"""

from __future__ import annotations

import re
import sys
from fractions import Fraction
from pathlib import Path


def main() -> int:
    source, out = Path(sys.argv[1]), Path(sys.argv[2])
    text = source.read_text(encoding="utf-8")
    side_line = re.search(r"^  side: '([0-9/]+)'$", text, re.MULTILINE)
    wid = re.search(r"^  id: (\S+)$", text, re.MULTILINE)
    if side_line is None or wid is None:
        sys.stderr.write("no side or id\n")
        return 2
    lowered = Fraction(side_line[1]) - Fraction(1, 10**15)
    side = text.replace(
        side_line[0], f"  side: '{lowered.numerator}/{lowered.denominator}'", 1
    ).replace(wid[0], f"  id: {wid[1]}-control-side", 1)
    first = re.search(r"    - id: s1\n      corners:\n((?:        - .*\n){4})", text)
    second = re.search(r"    - id: s2\n      corners:\n((?:        - .*\n){4})", text)
    if first is None or second is None:
        sys.stderr.write("no squares s1 and s2\n")
        return 2
    duplicate = (text[: second.start(1)] + first[1] + text[second.end(1) :]).replace(
        wid[0], f"  id: {wid[1]}-control-duplicate", 1
    )
    (out / "control-side.yaml").write_text(side, encoding="utf-8")
    (out / "control-duplicate.yaml").write_text(duplicate, encoding="utf-8")
    sys.stdout.write("wrote control-side.yaml and control-duplicate.yaml\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
