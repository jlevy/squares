"""Control K4 of the response review (issue 1114): the tally on the real result lines of the
board with one defect put in. A driver written by lane r1114b after the checker freeze;
the verdicts are those of the frozen r1114b_tally.py, run as a subprocess.

Usage:
  python -I r1114b_tally_controls.py --tally r1114b_tally.py --python PATH --boards data/boards.json
      --board 1113_200 --side 1113/200 --table data/cases_1113_200.csv --results R.jsonl [...]
      --work DIR --out OUT.json

Four runs of the tally: the lines as they are, and three copies with one change each,
made on the case at position 6,877 of the lines in the given order (the middle of the
board):
  removed    the line is left out
  reject     its e1check_verdict is set to REJECT
  twice      the line is written a second time
Expected: BOARD_COMPLETE for the first, BOARD_INCOMPLETE for the three others, each with
its defect counted (missing_count, rejects_count, counted_twice_count).
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

PICK = 6877


def main() -> int:
    ap = argparse.ArgumentParser()
    for a in ("--tally", "--python", "--boards", "--board", "--side", "--table", "--work", "--out"):
        ap.add_argument(a, required=True)
    ap.add_argument("--results", nargs="+", required=True)
    args = ap.parse_args()
    work = Path(args.work)
    work.mkdir(parents=True, exist_ok=True)
    lines = []
    for f in sorted(args.results):
        lines += [ln for ln in Path(f).read_text(encoding="utf-8").splitlines() if ln.strip()]
    cases = [i for i, ln in enumerate(lines) if '"unowned"' in ln]
    k = cases[PICK]
    picked = json.loads(lines[k])
    rej = dict(picked, e1check_verdict="REJECT")
    variants = {
        "as_they_are": lines,
        "removed": lines[:k] + lines[k + 1:],
        "reject": lines[:k] + [json.dumps(rej)] + lines[k + 1:],
        "twice": lines + [lines[k]],
    }
    expect = {"as_they_are": ("BOARD_COMPLETE", None), "removed": ("BOARD_INCOMPLETE", "missing_count"),
              "reject": ("BOARD_INCOMPLETE", "rejects_count"), "twice": ("BOARD_INCOMPLETE", "counted_twice_count")}
    rows, bad = [], []
    for name, ls in variants.items():
        f = work / f"k4-{name}.jsonl"
        f.write_text("\n".join(ls) + "\n", encoding="utf-8")
        o = work / f"k4-{name}.json"
        subprocess.run([args.python, "-I", args.tally, "--boards", args.boards, "--board", args.board, "--side",
                        args.side, "--table", args.table, "--results", str(f), "--out", str(o)],
                       capture_output=True, text=True, check=False)
        t = json.loads(o.read_text(encoding="utf-8"))
        row = {"variant": name, "verdict": t["verdict"], "counted_orbits": t["counted_orbits"],
               "missing_count": t["missing_count"], "rejects_count": t["rejects_count"],
               "counted_twice_count": t["counted_twice_count"]}
        want, field = expect[name]
        ok = t["verdict"] == want and (field is None or t[field] == 1)
        if name == "removed":
            ok = ok and t["missing_first_in_order"][:1] == [picked["unowned"]]
        row["as_expected"] = ok
        rows.append(row)
        if not ok:
            bad.append(name)
        f.unlink()
        o.unlink()
    res = {"verdict": "TALLY_CONTROLS_AS_EXPECTED" if not bad else "TALLY_CONTROL_NOT_AS_EXPECTED",
           "case_changed": picked["unowned"], "rows": rows}
    Path(args.out).write_text(json.dumps(res, indent=1) + "\n", encoding="utf-8")
    sys.stdout.write(res["verdict"] + " " + json.dumps(rows) + "\n")
    return 0 if not bad else 1


if __name__ == "__main__":
    sys.exit(main())
