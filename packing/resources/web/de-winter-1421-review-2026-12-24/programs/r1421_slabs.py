"""Does the tile test's negative slack come from its chord approximation of the map?

Written after the checkers were frozen and after the source's programs were read: a
diagnostic of the reviewer's own test, not a test of the note.  It takes, for each count,
the tile with both axes interior at which out/tiles.json ended its descent (the least slack
of the run), and evaluates it again with the ramps cut into 48, 96, 192 and 384 slabs.
If the slack is an artefact of the approximation it shrinks about fourfold at each step.

Usage:  r1421_slabs.py R1399_PROGRAMS_DIR TILES_PROGRAM CHECK_PROGRAM TABLE TILES.json OUT.json
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(sys.argv[2]).parent))
import r1421_tiles as tiles  # noqa: E402  (the frozen program beside this one)


def main(argv: list[str]) -> int:
    r1399 = tiles.load_module(Path(argv[1]) / "r1399_measure.py", "r1399_measure")
    check = tiles.load_module(Path(argv[3]), "r1421_check")
    table, receipt, out_path = Path(argv[4]), json.loads(Path(argv[5]).read_text()), Path(argv[6])
    rows = []
    for case, got in zip(tiles.CASES, receipt["cases"], strict=True):
        k, _j, w, d, beta, e = case
        worst = min((item["to"] for item in got["descents"] if item["to"]["interior"] == [True, True]),
                    key=lambda item: item["slack_direct"])  # fmt: skip
        m = r1399.load(table, k)
        eta = check.strip_measure(m)
        slacks = {}
        for slabs in (48, 96, 192, 384):
            st = tiles.Stretch(k, w, d, beta, e, slabs=slabs)
            tester = tiles.Tester(st, m, r1399.ONE, check, eta, [0] * 208)
            slacks[str(slabs)] = tester.tile(worst["x"], worst["y"], worst["phi"])["slack_direct"]
        rows.append({"n": got["n"], "x": worst["x"], "y": worst["y"], "phi": worst["phi"], "slack_by_slabs": slacks,
                     "ratio_48_to_96": slacks["48"] / slacks["96"], "ratio_96_to_192": slacks["96"] / slacks["192"],
                     "ratio_192_to_384": slacks["192"] / slacks["384"]})  # fmt: skip
        sys.stdout.write(json.dumps(rows[-1]) + "\n")
    result = {"rows": rows, "largest_abs_slack_at_384": max(abs(r["slack_by_slabs"]["384"]) for r in rows)}
    out_path.write_text(json.dumps(result, indent=1) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
