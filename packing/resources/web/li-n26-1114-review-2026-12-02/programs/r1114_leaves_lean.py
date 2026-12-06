"""C7 on the leaf domains of agent f1's trees, read from the source's Lean data files
(issue 1114): plumbing around the frozen r1114_leaf.py.

Written by review lane r1114 AFTER the checker freeze. The source publishes no
leaf-domain files for the 381 trees of agent f1. Its Lean project holds 312 generated data
files, lean/Sq26Lean/Leaf/Data/F1/*.lean, each written by the source's tools/gen_leaves.py
from one such file: the board symmetry h, the corner and group, and per leaf the domain of
each role that the statement uses (the eight maxima q0..q7 of LEAF_SPEC Section 6 and the
runs of side angles as intervals of t = tan(theta/2), tagged with the offset 0, pi/4 or
pi/2 that turns the side angle into the deviation). This program reads those literals as
data (it does not run Lean) and verifies the statement on each leaf with r1114_leaf.py.
The hull of the deviations is recomputed here from the runs; the hull fields of the file
are not used.

Usage:
  python -I r1114_leaves_lean.py --dir SRC/lean/Sq26Lean/Leaf/Data/F1 --table TREES.csv --out OUT.json

What it means: the statement holds on every leaf domain listed in those files. That the
files list the domains the certificates derive rests on the source's e1check2 and on its
generator of these files.
"""

from __future__ import annotations

import argparse
import csv
import json
import re
import sys
from fractions import Fraction as F
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import r1114_leaf as leaf  # noqa: E402

TOK = re.compile(r"⟨|⟩|\[|\]|,|\(-?\d+/\d+\)|-?\d+|\.zero|\.quarter|\.half|true|false")
CORNER = {"SW": 0, "SE": 1, "NW": 2, "NE": 3}


def parse(tokens: list, pos: int):
    t = tokens[pos]
    if t in ("⟨", "["):
        close = "⟩" if t == "⟨" else "]"
        out = []
        pos += 1
        while tokens[pos] != close:
            v, pos = parse(tokens, pos)
            out.append(v)
            if tokens[pos] == ",":
                pos += 1
        return out, pos + 1
    if t.startswith("("):
        return F(t[1:-1]), pos + 1
    if t in (".zero", ".quarter", ".half", "true", "false"):
        return t, pos + 1
    return F(int(t)), pos + 1


def cs(t: F):
    return (1 - t * t) / (1 + t * t), 2 * t / (1 + t * t)


def end(t: F, off: str):
    c, s = cs(t)
    if off == ".zero":
        return (leaf.Iv.of(c), leaf.Iv.of(s))
    if off == ".half":
        return (leaf.Iv.of(s), leaf.Iv.of(-c))
    return (leaf.Iv.of(c + s) * leaf.INV_SQRT2, leaf.Iv.of(s - c) * leaf.INV_SQRT2)


def below_quarter(t: F) -> bool:
    return (t + 1) ** 2 < 2


def domain(tile: list, tilted: bool):
    oct_, runs = tile[0], tile[1]
    q = oct_
    ang = None
    if runs:
        if tilted:
            if all(r[2] == ".quarter" for r in runs):
                lo = min(r[0] for r in runs)
                hi = max(r[1] for r in runs)
                ang = leaf.Ang(end(lo, ".quarter"), end(hi, ".quarter"))
        else:
            zero = [r for r in runs if r[2] == ".zero"]
            half = [r for r in runs if r[2] == ".half"]
            ok = len(zero) + len(half) == len(runs) and all(below_quarter(r[1]) for r in zero) \
                and all(not below_quarter(r[0]) for r in half) and all(0 <= r[0] <= r[1] <= 1 for r in runs)
            if ok:
                lo = end(min(r[0] for r in half), ".half") if half else end(min(r[0] for r in zero), ".zero")
                hi = end(max(r[1] for r in zero), ".zero") if zero else end(max(r[1] for r in half), ".half")
                ang = leaf.Ang(lo, hi)
    iv = leaf.Iv
    return {"x": iv(iv.of(-q[1]).lo, iv.of(q[0]).hi), "y": iv(iv.of(-q[3]).lo, iv.of(q[2]).hi),
            "s": iv(iv.of(-q[5]).lo, iv.of(q[4]).hi), "d": iv(iv.of(-q[7]).lo, iv.of(q[6]).hi), "ang": ang}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dir", required=True)
    ap.add_argument("--table", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    with open(args.table, newline="", encoding="utf-8") as fh:
        table = {r["chk"][:-4]: r for r in csv.DictReader(fh) if r["source"] == "f1"}
    tally = {"files": 0, "leaves": 0, "verified": 0, "failed": [], "files_in_table": 0, "table_trees_f1": len(table),
             "table_trees_with_file": 0, "table_leaves_f1": sum(int(r["H_leaves"] or 0) for r in table.values()),
             "table_leaves_with_file": 0, "count_differs": [], "h_differs": [], "sel_differs": []}
    seen = set()
    min_margin = None
    per_class: dict = {}
    for path in sorted(Path(args.dir).glob("*.lean")):
        text = path.read_text(encoding="utf-8")
        name = path.stem
        m = re.search(r": BoardSym := ⟨(true|false), (true|false), (true|false)⟩", text)
        mc = re.search(r"\.all \(rleafCheck(1|2W|2E) \S+ \.(SW|SE|NW|NE)(?: \((\d+/\d+)\))?\)", text)
        mls = re.findall(r": List RLeaf(?:1|2W|2E) := (\[.*?\n\])", text, re.S)
        if not (m and mc and mls):
            tally["failed"].append({"file": name, "why": "not parsed"})
            continue
        h = tuple(int(g == "true") for g in m.groups())
        kind, corner = mc.group(1), CORNER[mc.group(2)]
        g = 1 if kind == "1" else 2
        mu = F(mc.group(3)) if mc.group(3) else F(1, 10000)
        leaves = []                      # a long tree is written as several lists in one file
        for part in mls:
            leaves += parse(TOK.findall(part), 0)[0]
        tally["files"] += 1
        ok_here = 0
        for li, lf in enumerate(leaves):
            if g == 1:
                doms = {leaf.ROLE_B[corner]: domain(lf[0], False), leaf.ROLE_T[corner]: domain(lf[1], True),
                        leaf.ROLE_Z: domain(lf[2], True)}
            else:
                doms = {leaf.ROLE_B[corner]: domain(lf[0], False), leaf.ROLE_A[corner]: domain(lf[1], False)}
                if kind == "2E":
                    doms[leaf.ROLE_C[corner]] = domain(lf[2], False)
            res = leaf.statement(doms, corner, g, h, mu)
            tally["leaves"] += 1
            if res["ok"]:
                ok_here += 1
                tally["verified"] += 1
                mm = min(res["margins"].values())
                min_margin = mm if min_margin is None else min(min_margin, mm)
            else:
                tally["failed"].append({"file": name, "leaf": li, "why": res.get("why"), "margins": res["margins"]})
        r = table.get(name)
        if r is not None:
            seen.add(name)
            tally["files_in_table"] += 1
            tally["table_leaves_with_file"] += int(r["H_leaves"] or 0)
            if int(r["H_leaves"] or 0) != len(leaves):
                tally["count_differs"].append({"file": name, "table": r["H_leaves"], "lean": len(leaves)})
            mh = re.match(r"h=\((\d),(\d),(\d)\)", r["pattern"])
            if mh and tuple(int(x) for x in mh.groups()) != h:
                tally["h_differs"].append(name)
            if (int(r["corner"]), int(r["group"])) != (corner, g):
                tally["sel_differs"].append(name)
            pc = per_class.setdefault(r["cls"], {"trees_with_file": 0, "leaves": 0, "verified": 0})
            pc["trees_with_file"] += 1
            pc["leaves"] += len(leaves)
            pc["verified"] += ok_here
    tally["table_trees_with_file"] = len(seen)
    tally["table_trees_without_file"] = sorted(n for n in table if n not in seen and int(table[n]["H_leaves"] or 0) > 0)
    tally["table_leaves_without_file"] = sum(int(table[n]["H_leaves"] or 0) for n in table if n not in seen)
    tally["min_margin"] = min_margin
    ok = tally["leaves"] > 0 and tally["verified"] == tally["leaves"]
    out = {"verdict": "ALL_LISTED_LEAVES_VERIFIED" if ok else "ATTENTION", "tally": tally, "per_class": per_class}
    Path(args.out).write_text(json.dumps(out, indent=1, sort_keys=True) + "\n")
    sys.stdout.write(f"{out['verdict']} files={tally['files']} leaves={tally['leaves']} verified={tally['verified']} "
                     f"in_table={tally['files_in_table']} table_trees_f1={len(table)} "
                     f"table_leaves_with_file={tally['table_leaves_with_file']} of {tally['table_leaves_f1']} "
                     f"count_differs={len(tally['count_differs'])} h_differs={len(tally['h_differs'])} "
                     f"sel_differs={len(tally['sel_differs'])} min_margin={min_margin}\n")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
