"""The angle grids of the 83 published problem files (finding F2, question 3; issue 1114,
response review). A reader written by lane r1114b after the checker freeze; it checks no
certificate.

Usage: python -I r1114b_grids.py --src SRC --base GRID270.txt --out OUT.json

GRID270.txt is the base grid lane r1114 rebuilt on 2 December with the source's
make_spec.build_grid (packet of 2 December, out/grid-base-270.txt). For every problem
file it reports the number of bins and whether the grid is the base grid; for a file with
a field `refined` it applies the recorded rule to the base grid (every bin lo..hi cut in f
equal parts of t, the cut points written over f*q) and compares the result with the
file's grid exactly, as fractions and as text.
"""

from __future__ import annotations

import argparse
import glob
import hashlib
import json
import os
import sys
from fractions import Fraction as Fr


def digest(grid: list) -> str:
    return hashlib.sha256("\n".join("%d %d" % tuple(pq) for pq in grid).encode()).hexdigest()


def cut(base: list, bands: list) -> list:
    fac: dict[int, int] = {}
    for lo, hi, f in bands:
        for a in range(lo, hi + 1):
            fac[a] = max(fac.get(a, 1), f)
    out = []
    for a in range(len(base) - 1):
        (p, q), (p2, q2) = base[a], base[a + 1]
        assert q == q2
        f = fac.get(a, 1)
        out += [(p * (f - j) + p2 * j, q * f) for j in range(f)] if f > 1 else [(p, q)]
    out.append(base[-1])
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    for a in ("--src", "--base", "--out"):
        ap.add_argument(a, required=True)
    args = ap.parse_args()
    with open(args.base, encoding="ascii") as fh:
        base = [tuple(int(t) for t in ln.split()) for ln in fh if ln.strip()]
    rows = []
    for d in ("endgame/specs", "trees_f2/specs", "open_case/specs"):
        for f in sorted(glob.glob(os.path.join(args.src, d, "*.json"))):
            with open(f, encoding="utf-8") as fh:
                s = json.load(fh)
            g = [tuple(x) for x in s["grid"]]
            row = {"file": d + "/" + os.path.basename(f), "bins": s["K"], "breakpoints": len(g),
                   "grid_sha256": digest(g), "is_base_grid": g == base}
            r = s.get("refined")
            if r:
                if "bands" in r:
                    bands = [(int(b.split(":")[0].split("-")[0]), int(b.split(":")[0].split("-")[1]),
                              int(b.split(":")[1])) for b in r["bands"].split(",")]
                else:
                    bands = [(int(r["lo"]), int(r["hi"]), int(r["M"]))]
                mine = cut(base, bands)
                row["rule"] = r
                row["rule_gives_grid_as_text"] = mine == g
                row["rule_gives_grid_as_fractions"] = [Fr(p, q) for p, q in mine] == [Fr(p, q) for p, q in g]
            rows.append(row)
    out = {"base_grid_sha256": digest(base), "files": len(rows),
           "files_on_base_grid": sum(r["is_base_grid"] for r in rows),
           "files_with_rule": sum("rule" in r for r in rows),
           "rules_reproduced_as_text": sum(bool(r.get("rule_gives_grid_as_text")) for r in rows),
           "rules_reproduced_as_fractions": sum(bool(r.get("rule_gives_grid_as_fractions")) for r in rows),
           "files_neither_base_nor_rule": [r["file"] for r in rows if not r["is_base_grid"] and "rule" not in r],
           "rows": rows}
    with open(args.out, "w", encoding="utf-8") as fh:
        json.dump(out, fh, indent=1)
        fh.write("\n")
    sys.stdout.write(json.dumps({k: v for k, v in out.items() if k != "rows"}) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
