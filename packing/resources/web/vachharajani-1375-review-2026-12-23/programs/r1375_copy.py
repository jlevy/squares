"""The lines this lane's conditional file copies from `CellBase.lean`, compared (lane-r1375).

Written after the findings freeze.  `R1375Conditional.lean` cannot import `CellBase`
(that module runs the stock search when it is elaborated), so it repeats eight
definitions and takes three theorems and one evaluation a part as hypotheses.  Its
conclusion is about the source's evaluations only if the repeated lines are the source's.
This program reads both files and the template `Part.txt` as text and reports, for each
definition, whether the line stands in both files character for character, and for each
hypothesis whether the source's statement stands in the lane's file.

Usage: python3 -I r1375_copy.py CELLBASE_LEAN PART_TXT R1375CONDITIONAL_LEAN
"""

from __future__ import annotations

import json
import re
import sys

cellbase, template, mine = (open(path, encoding="utf-8").read() for path in sys.argv[1:4])
names = ["fine", "tune", "chartRule", "boardRule", "chart", "board", "tries", "last"]
out: dict[str, object] = {}
for name in names:
    lines = [line for line in cellbase.split("\n") if re.match(rf"def {name}\b", line)]
    out[f"def {name}"] = len(lines) == 1 and mine.split("\n").count(lines[0]) == 1
for name in ["tables", "fineTables", "stockWon"]:
    statement = re.search(rf"theorem {name} : (.*) := by native_decide", cellbase).group(1)  # type: ignore[union-attr]
    out[f"hypothesis {name}"] = f"({name} : {statement})" in mine
won = re.search(r"theorem won_@P@ : (.*) := by native_decide", template).group(1)  # type: ignore[union-attr]
out["hypothesis won"] = won.replace("@P@ @Q@", "p (p + 1)") in mine
paid = re.search(r"theorem paid_@P@ : (.*) := (.*)", template)
out["source derives a part by"] = paid.group(2)  # type: ignore[union-attr]
out["lane derives a part by"] = "paid_of_blocks tables (gone_of_settles tables stockWon) (lastOk fineTables) won" in mine
out["all_equal"] = all(value is True for key, value in out.items() if key != "source derives a part by")
sys.stdout.write(json.dumps(out) + "\n")
raise SystemExit(0 if out["all_equal"] else 1)
