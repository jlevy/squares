"""One table of what every checker said about every altered table, from the receipts of r1550_controls.py.

    python3 -I r1550_controls_table.py OUT_DIR N [N ...] > OUT_DIR/controls.md

Reads OUT_DIR/controls-N/summary.json. A cell gives the exit codes for the counts in the order named.
The last lines count the controls and say whether each behaved as its kind requires:
  coverage, mass, malformed, false statement, tree: every checker that was run must refuse (exit not 0);
  should be accepted: every checker must accept;
  probe: reported, not judged.
"""

from __future__ import annotations

import json
import os
import sys

WHAT = {
    "weight-lowered": "one weight lowered until a known tile is $10^{-4}$ below $\\theta$",
    "weights-scaled": "every weight scaled down until the same tile is $10^{-4}$ below $\\theta$",
    "rows-removed": "the row that gives that tile most, removed",
    "threshold-raised": "$\\theta$ raised to $10^{-4}$ above the least claim found",
    "shift-altered": "one of a row's 14 shift values changed",
    "height-moved": "one height moved by a few units of $1/1024$",
    "side-raised-1": "side raised by $1/1024$, rows where they were",
    "side-raised-4": "side raised by $4/1024$, rows where they were",
    "mass-above": "one weight raised until $M > n\\theta$",
    "mass-equal": "$\\theta$ and two weights raised until $M = n\\theta$ exactly",
    "threshold-overflow": "$n = 1$ and $\\theta = 2^{38}$",
    "malformed-negative-weight": "a negative weight",
    "malformed-piece-out-of-range": "a piece index out of range",
    "malformed-heights-not-increasing": "heights out of order",
    "malformed-odd-side": "`SIDE` raised by 1 and nothing else",
    "malformed-u-not-power-of-two": "`U = 1000`",
    "malformed-cut-short": "the last line cut off",
    "malformed-not-an-integer": "a weight with a fractional part",
    "malformed-trailing": "three integers after the threshold",
    "rows-reversed": "the rows in reverse order",
    "tree-done": "the unaltered table with a tree that halves nothing",
    "tree-empty": "the unaltered table with an empty tree",
}


def main() -> int:
    out, ns = sys.argv[1], sys.argv[2:]
    data = {n: json.load(open(os.path.join(out, f"controls-{n}", "summary.json"))) for n in ns}
    names = list(data[ns[0]])
    for n in ns:
        for k in data[n]:
            if k not in names:
                names.append(k)

    def cell(name: str, key: str) -> str:
        vals = []
        for n in ns:
            r = data[n].get(name, {}).get(key)
            vals.append("none" if r is None else str(r["exit"]))
        if all(v == "none" for v in vals):
            return "not run"
        if all(v == "not run" for v in vals):
            return "not reached"  # this lane's reader refused the file before the checker
        return ", ".join(vals)

    print(f"Exit codes for the tables for {', '.join(ns)}, in that order. \"Not reached\" means this lane's reader refused the file before `r1550_cover` saw it.\n")
    print("| Control | What was altered | A tile below $\\theta$ is known | The author's program | His bound with no tree, at the tile | `r1550_cover` | `r1550_mass.py` | The two on the unaltered table at that tile |")
    print("| --- | --- | --- | --- | --- | --- | --- | --- |")
    total = wrong = probes = 0
    notes = []
    for name in names:
        kinds = {data[n][name]["kind"] for n in ns if name in data[n]}
        kind = sorted(kinds)[0]
        tiles = ", ".join("yes" if data[n].get(name, {}).get("deficient_tile_below_threshold") else "no" for n in ns)
        una = "not run"
        if any("driver_unaltered" in data[n].get(name, {}) for n in ns):
            una = cell(name, "driver_unaltered") + " and " + cell(name, "cover_unaltered")
        print(f"| `{name}` | {WHAT.get(name, kind)} | {tiles if 'yes' in tiles else 'not applicable'} | {cell(name, 'verify')} | {cell(name, 'driver')} | {cell(name, 'cover')} | {cell(name, 'mass')} | {una} |")
        for n in ns:
            r = data[n].get(name)
            if r is None:
                continue
            total += 1
            exits = {k: r[k]["exit"] for k in ("verify", "driver", "cover", "mass") if k in r and r[k]["exit"] != "not run"}
            if r["probe"] and r["kind"] != "should be accepted":
                probes += 1
                continue
            if r["kind"] == "should be accepted":
                bad = [k for k, v in exits.items() if v != 0]
            elif r["kind"] in ("mass", "malformed"):
                bad = [k for k, v in exits.items() if v == 0]
            elif r["kind"] == "false statement":
                bad = [k for k, v in exits.items() if v == 0 and k != "mass"]  # the mass inequality itself is true
            elif r["kind"] == "tree":
                bad = [k for k, v in exits.items() if v == 0]
            else:  # coverage: the mass program is not asked (the mass inequality still holds)
                bad = [k for k, v in exits.items() if v == 0 and k != "mass"]
                for k in ("driver_unaltered", "cover_unaltered"):
                    if k in r and r[k]["exit"] != 0:
                        bad.append(k)
            if bad:
                wrong += 1
                notes.append(f"{name} for {n}: not as its kind requires: {', '.join(bad)}")
    print(f"\n{total} altered tables over {len(ns)} counts; {probes} are probes and not judged; {wrong} of the others did not behave as their kind requires.")
    for x in notes:
        print("-", x)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
