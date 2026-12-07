"""C8: the cover of the 51 side cases by their statement trees (issue 1114).

Written by review lane r1114 AFTER the checker freeze, from docs/PIECES_SPEC.md (Sections
1 to 3) and docs/LEAF_SPEC.md (Sections 5 and 7), reading the source's published table
recheck/trees_e1check2.csv as data. Standard library only; exact rationals.

Usage:
  python -I r1114_cover.py --table TREES.csv --status STATUS.csv --grid GRID270.txt
                           --out OUT.json [--drop-one]

The rule checked (the one-level form, which PIECES_SPEC Section 4 says is equivalent to
its two levels and is the stronger test): for one case, take every tree the table lists
as accepted. A tree has a pattern, a statement (corner, group), a restriction (RBINS lines
on its own grid, RHALF lines) and a number of H leaves; a tree without an H leaf is an
exclusion tree for its restriction. For every tile with an RBINS line in some tree, the
end points of all the kept ranges, as exact values of t, cut [0, 1] into closed cells; for
every distinct line of an RHALF there are two closed sides. A signature is one cell per
such tile and one side per such line. A tree admits a signature when every one of its
RBINS tiles has the cell inside its kept set and every one of its RHALF lines has its own
side. The case is covered when every signature is admitted by an exclusion tree, or by
trees of all eight statements of ONE pattern.

Grids: the base grid of 270 bins and the six banded grids built from it (see
r1114_leaves_run.py for how each was pinned by digest). A case that has a restricted
tree on another grid is reported as not checkable here.

--drop-one (control K10): for every case that has a restricted tree and at most 5,000
signatures, remove each tree in turn that carries a restriction and report how many
removals leave a signature uncovered.
"""

from __future__ import annotations

import argparse
import csv
import itertools
import json
import re
import sys
from fractions import Fraction as F
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from r1114_leaves_run import BANDS, banded  # noqa: E402


def parse_tree(r: dict, grids: dict):
    """Returns (tree dict, None) or (None, reason)."""
    K = int(r["K"])
    rb: dict[int, list] = {}
    rh = []
    lines = [s.strip() for s in r["restriction_lines"].split(";") if s.strip()]
    for ln in lines:
        t = ln.split()
        if t[0] == "RBINS":
            if K not in grids:
                return None, f"restricted tree on a grid of {K} bins"
            g = grids[K]
            i, lo, hi = int(t[1]), int(t[2]), int(t[3])
            rb.setdefault(i, []).append((F(*g[lo]), F(*g[hi + 1])))
        elif t[0] == "RHALF":
            i, A, B, C = (int(x) for x in t[1:])
            sgn = 1 if (A, B) > (0, 0) else -1
            rh.append(((i, sgn * A, sgn * B, sgn * C), sgn))
        else:
            return None, f"unknown restriction line {ln!r}"
    return {"pattern": r["pattern"], "stmt": (r["corner"], r["group"]), "excl": int(r["H_leaves"] or 0) == 0,
            "rb": rb, "rh": rh, "chk": r["chk"], "restricted": bool(lines)}, None


def inside(cell, kept) -> bool:
    """The closed cell lies in the union of the closed kept intervals (merged)."""
    lo, hi = cell
    cur = lo
    for a, b in sorted(kept):
        if a <= cur <= b:
            cur = max(cur, b)
            if cur >= hi:
                return True
    return cur >= hi


def cover(trees: list) -> dict:
    tiles = sorted({i for t in trees for i in t["rb"]})
    lines = sorted({ln for t in trees for ln, _ in t["rh"]})
    cells = {}
    for i in tiles:
        pts = {F(0), F(1)}
        for t in trees:
            for a, b in t["rb"].get(i, []):
                pts.update((a, b))
        pts = sorted(pts)
        cells[i] = list(zip(pts, pts[1:]))
    # per tree and tile: which cells it keeps
    keep = []
    for t in trees:
        k = {}
        for i in tiles:
            if i in t["rb"]:
                k[i] = {c for c in range(len(cells[i])) if inside(cells[i][c], t["rb"][i])}
        keep.append(k)
    stmts = {(str(k), str(g)) for k in range(4) for g in (1, 2)}
    patterns = sorted({t["pattern"] for t in trees})
    n_sig = 0
    uncovered = 0
    first = None
    for sig in itertools.product(*[range(len(cells[i])) for i in tiles]):
        for sides in itertools.product((1, -1), repeat=len(lines)):
            n_sig += 1
            side = dict(zip(lines, sides))
            adm = []
            for t, k in zip(trees, keep):
                if all(sig[j] in k[i] for j, i in enumerate(tiles) if i in k) and \
                        all(side[ln] == s for ln, s in t["rh"]):
                    adm.append(t)
            ok = any(t["excl"] for t in adm)
            if not ok:
                for p in patterns:
                    if {t["stmt"] for t in adm if t["pattern"] == p} >= stmts:
                        ok = True
                        break
            if not ok:
                uncovered += 1
                if first is None:
                    first = {"cells": [[str(cells[i][c][0]), str(cells[i][c][1])] for i, c in zip(tiles, sig)],
                             "tiles": tiles, "sides": list(sides)}
    return {"restricted_tiles": tiles, "halfplane_lines": len(lines), "signatures": n_sig,
            "uncovered": uncovered, "first_uncovered": first, "patterns": len(patterns),
            "exclusion_trees": sum(t["excl"] for t in trees), "trees": len(trees)}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--table", required=True)
    ap.add_argument("--status", required=True)
    ap.add_argument("--grid", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--drop-one", action="store_true")
    args = ap.parse_args()
    base = [tuple(int(t) for t in ln.split()) for ln in Path(args.grid).read_text().split("\n") if ln.strip()]
    grids = {270: base}
    for bands in BANDS.values():
        g = banded(base, bands)
        grids[len(g) - 1] = g
    with open(args.status, newline="", encoding="utf-8") as fh:
        side = sorted("(" + r["cls"].replace(" ", ",") + ")" for r in csv.DictReader(fh) if r["group"] == "trees")
    with open(args.table, newline="", encoding="utf-8") as fh:
        rows = [r for r in csv.DictReader(fh) if r["e1check2"] == "ACCEPT"]
    report = {}
    covered = 0
    not_checkable = []
    failed = []
    for cls in side:
        mine = [r for r in rows if r["cls"] == cls]
        marks = [int(x) for x in re.findall(r"\d+", cls)]
        trees = []
        why = None
        for r in mine:
            t, w = parse_tree(r, grids)
            if t is None:
                why = w
                break
            # the 15 role marks are distinct and none is unowned
            m = re.match(r"h=\((\d),(\d),(\d)\); roles ((?:\d+ ?){15})$", r["pattern"])
            if not m:
                why = "pattern not parsed"
                break
            rm = [int(x) for x in m.group(4).split()]
            if len(set(rm)) != 15 or set(rm) & set(marks) or not all(0 <= x < 30 for x in rm):
                why = "pattern does not name 15 distinct owned marks"
                break
            trees.append(t)
        if why:
            report[cls] = {"checkable": False, "why": why, "trees": len(mine)}
            not_checkable.append(cls)
            continue
        res = cover(trees)
        res["checkable"] = True
        if args.drop_one and any(t["restricted"] for t in trees) and res["signatures"] <= 5000:
            broke = 0
            tried = 0
            for k, t in enumerate(trees):
                if not t["restricted"]:
                    continue
                tried += 1
                if cover(trees[:k] + trees[k + 1:])["uncovered"] > 0:
                    broke += 1
            res["drop_one"] = {"restricted_trees_removed_in_turn": tried, "removals_that_uncover": broke}
        report[cls] = res
        if res["uncovered"] == 0 and res["signatures"] > 0:
            covered += 1
        else:
            failed.append(cls)
    out = {"verdict": "COVER_HOLDS_WHERE_CHECKABLE" if not failed else "UNCOVERED_SIGNATURES",
           "side_cases": len(side), "covered": covered, "not_checkable": not_checkable, "failed": failed,
           "cases": report}
    Path(args.out).write_text(json.dumps(out, indent=1, sort_keys=True) + "\n")
    sys.stdout.write(f"{out['verdict']} side_cases={len(side)} covered={covered} "
                     f"not_checkable={not_checkable} failed={failed}\n")
    return 0 if not failed else 1


if __name__ == "__main__":
    sys.exit(main())
