"""For every control of r1549_mutate.py that records a deficient tile: run r1549_cover on the
root boxes that hold that tile, with the altered table and with the original.

The altered table must be refused there (the tile claims less than the threshold, so no
box that holds it can be certified), and the original must be certified there. A full run
on the altered table includes those root boxes, so it ends NOT PROVED as well; this
program shows each refusal at the place the evaluator names. A box is only declared
uncovered at the depth limit, so the refusals are what take time. For a control of the
side the table is the original and the side goes on the command line; for a control of
the threshold the rows are the original's, so no second run is made.

Run: python3 -I r1549_attile.py COVER_BINARY ORIGINAL.txt CONTROLS_DIR
(adapted from r1537_attile.py)
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
import time
from fractions import Fraction


def run(binary, table, x, y, t, side=None):
    cmd = [binary, "cover", table, "--at", repr(x), repr(y), repr(t), "--max-fail", "1"]
    if side is not None:
        cmd += ["--side", str(side.numerator), str(side.denominator)]
    out = subprocess.run(cmd, capture_output=True, text=True, check=False)
    verdict = [ln for ln in out.stdout.splitlines() if ln.startswith("VERDICT")]
    ranges = [ln.split("|")[0].strip() for ln in out.stdout.splitlines() if ln.startswith("  [")]
    return out.returncode, (verdict[0] if verdict else out.stderr.strip()[:80]), "; ".join(ranges)


def main() -> int:
    binary, original, mdir = sys.argv[1], sys.argv[2], sys.argv[3]
    with open(os.path.join(mdir, "controls.json")) as fh:
        controls = json.load(fh)
    bad = 0
    begin = time.process_time()
    for name, rec in controls.items():
        tile = rec.get("deficient_tile")
        if not tile:
            continue
        x, y, t = float(Fraction(tile["x"])), float(Fraction(tile["y"])), tile["t"]
        side = Fraction(rec["side"]) if "side" in rec else None
        code_m, verdict_m, ranges_m = run(binary, os.path.join(mdir, name + ".txt"), x, y, t, side)
        line = f"{name} | tile x {x:.9f} y {y:.9f} t {t:.9f} claim {tile['claim_float']:.9f} | altered: exit {code_m}, {verdict_m} ({ranges_m})"
        if side is None and not name.startswith("threshold"):
            code_o, verdict_o, ranges_o = run(binary, original, x, y, t)
            line += f" | original: exit {code_o}, {verdict_o} ({ranges_o})"
            bad += code_o != 0
        bad += code_m != 1
        print(line, flush=True)
    print("controls not behaving as they should:", bad)
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main())
