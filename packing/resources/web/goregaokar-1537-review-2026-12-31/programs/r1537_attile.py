"""For every control of r1537_mutate.py that records a deficient tile: run r1537_cover on the
root boxes that hold that tile, with the damaged table and with the original.

The damaged table must be refused there (the tile claims less than the threshold, so no
box that holds it can be certified), and the original must be certified there. This shows
each refusal at the place the evaluator names, which a run with --first need not reach.
A box is only declared uncovered at the depth limit, so the refusals are what take time.

Run: python3 -I r1537_attile.py COVER_BINARY ORIGINAL.json MUTANTS_DIR
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
from fractions import Fraction


def run(binary, witness, x, y, t):
    out = subprocess.run([binary, "cover", witness, "--at", repr(x), repr(y), repr(t), "--max-fail", "1"],
                         capture_output=True, text=True, check=False)
    verdict = [ln for ln in out.stdout.splitlines() if ln.startswith("VERDICT")]
    return out.returncode, verdict[0] if verdict else out.stderr.strip()[:80]


def main() -> int:
    binary, original, mdir = sys.argv[1], sys.argv[2], sys.argv[3]
    with open(os.path.join(mdir, "controls.json")) as fh:
        controls = json.load(fh)
    bad = 0
    for name, rec in controls.items():
        tile = rec.get("deficient_tile")
        if not tile:
            continue
        x, y, t = float(Fraction(tile["x"])), float(Fraction(tile["y"])), tile["t"]
        threshold_only = name.startswith("threshold")
        code_m, verdict_m = run(binary, os.path.join(mdir, name + ".json"), x, y, t)
        line = f"{name} | tile x {x:.9f} y {y:.9f} t {t:.9f} claim {tile['claim_float']:.9f} | damaged: exit {code_m}, {verdict_m}"
        if not name.startswith("side") and not threshold_only:
            code_o, verdict_o = run(binary, original, x, y, t)
            line += f" | original: exit {code_o}, {verdict_o}"
            bad += code_o != 0
        bad += code_m != 1
        print(line, flush=True)
    print("controls not behaving as they should:", bad)
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main())
