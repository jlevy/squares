"""Lane r1224, written after the checker freeze: an exact cover check of a replay's leaves.

A leaf (level, index, box) of an r1185 run asserts that every unit square whose
half-angle tangent lies in the tree bin (level, index) and whose centre lies in the
closed float box captures at least 1. This program decides, in exact rationals and
without r1185_cover.py, that the leaves of every cell cover the reduced pose space: for
every tangent t in [0, sqrt 2 - 1] and every centre in the cell within
[L/2, L - rho(t)]^2, some leaf holds (t, centre). It walks the tree from each level-0
bin: a bin's region (the part of the cell its squares can reach, clipped by
L - rho(a), which is the least room over the bin while t stays below the fold) minus its
own leaves is passed to each of its four children whose tangents reach below the fold;
anything left at the last level is a gap. It also checks that the cells tile
[L/2, L - 1/2]^2 exactly, as r1185_decide.py's grid() lays them out.

What it does not decide: the leaves' bounds themselves, which are r1185_bnb.c's.
Imports only the standard library and this lane's modules. Disclosed in the packet
README as written after the checker freeze.

Usage: r1224_cover.py REPLAY.json WORKDIR --out OUT [--drop I,J,K]
  --drop removes leaf K of cell (I, J) before the check (a control: a gap is expected).
"""

from __future__ import annotations

import argparse
import json
import math
import sys
import time
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import r1224_exact as rx  # noqa: E402

Box = tuple[Fraction, Fraction, Fraction, Fraction]
LEVEL0 = 296


def below_fold(t: Fraction) -> bool:
    return t * t + 2 * t - 1 <= 0


def rho(t: Fraction) -> Fraction:
    return (1 + 2 * t - t * t) / (2 * (1 + t * t))


def subtract(region: list[Box], cut: Box) -> list[Box]:
    """The closure of region minus cut, as boxes (closed boxes; shared edges are kept)."""
    cx0, cx1, cy0, cy1 = cut
    out: list[Box] = []
    for x0, x1, y0, y1 in region:
        if cx0 >= x1 or cx1 <= x0 or cy0 >= y1 or cy1 <= y0:
            out.append((x0, x1, y0, y1))
            continue
        if x0 < cx0:
            out.append((x0, cx0, y0, y1))
        if cx1 < x1:
            out.append((cx1, x1, y0, y1))
        ix0, ix1 = max(x0, cx0), min(x1, cx1)
        if y0 < cy0:
            out.append((ix0, ix1, y0, cy0))
        if cy1 < y1:
            out.append((ix0, ix1, cy1, y1))
    return out


def clip(region: list[Box], hi: Fraction, lo: Fraction) -> list[Box]:
    out = []
    for x0, x1, y0, y1 in region:
        x0, y0, x1, y1 = max(x0, lo), max(y0, lo), min(x1, hi), min(y1, hi)
        if x0 < x1 and y0 < y1:
            out.append((x0, x1, y0, y1))
    return out


def check_cell(side: Fraction, cell: Box, leaves: list[list], levels: int) -> dict[str, object]:
    by_bin: dict[tuple[int, int], list[Box]] = {}
    for lv, idx, x0, x1, y0, y1 in leaves:
        box = (Fraction(float.fromhex(x0)), Fraction(float.fromhex(x1)), Fraction(float.fromhex(y0)), Fraction(float.fromhex(y1)))
        by_bin.setdefault((int(lv), int(idx)), []).append(box)
    gaps: list[dict[str, object]] = []
    used = 0
    stack: list[tuple[int, int, list[Box]]] = [(0, i, [cell]) for i in range(LEVEL0)]
    while stack:
        lv, idx, region = stack.pop()
        a, _ = rx.bin_interval(lv, idx)
        if not below_fold(a):
            continue
        region = clip(region, side - rho(a), side / 2)
        for box in by_bin.get((lv, idx), []):
            used += 1
            region = subtract(region, box)
            if not region:
                break
        if not region:
            continue
        if lv == levels:
            gaps.append({"level": lv, "index": idx, "pieces": len(region), "first": [str(v) for v in region[0]]})
            continue
        for k in range(4):
            stack.append((lv + 1, 4 * idx + k, list(region)))
    return {"leaves": len(leaves), "leaf_boxes_used": used, "gaps": gaps}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("replay")
    ap.add_argument("workdir")
    ap.add_argument("--out", required=True)
    ap.add_argument("--drop")
    a = ap.parse_args()
    drop = tuple(int(v) for v in a.drop.split(",")) if a.drop else None
    t0 = time.process_time()
    doc = json.loads(Path(a.replay).read_text(encoding="utf-8"))
    side = Fraction(doc["board_side"])
    per_unit, levels = int(doc["per_unit"]), int(doc["levels"])
    lo, hi = side / 2, side - Fraction(1, 2)
    count = max(1, math.ceil((hi - lo) * per_unit))
    pitch = (hi - lo) / count
    tiles = count == doc["cells_per_axis"] and lo + count * pitch == hi
    cells = {(rec["i"], rec["j"]) for rec in doc["records"]}
    all_cells = cells == {(i, j) for i in range(count) for j in range(count)}
    results, gaps = {}, 0
    for i, j in sorted(cells):
        cell = (lo + i * pitch, lo + (i + 1) * pitch, lo + j * pitch, lo + (j + 1) * pitch)
        leaves = json.loads((Path(a.workdir) / f"leaves-{i}-{j}.json").read_text(encoding="utf-8"))
        if drop is not None and drop[:2] == (i, j):
            leaves = leaves[: drop[2]] + leaves[drop[2] + 1 :]
        res = check_cell(side, cell, leaves, levels)
        gaps += len(res["gaps"])  # type: ignore[arg-type]
        results[f"{i},{j}"] = res
    out = {
        "program": "r1224_cover.py",
        "replay": Path(a.replay).name,
        "board_side": str(side),
        "cells_per_axis": count,
        "cells_tile_the_centre_square": tiles,
        "every_cell_present": all_cells,
        "cells": len(cells),
        "dropped": a.drop,
        "leaves": sum(r["leaves"] for r in results.values()),
        "cells_with_gaps": [k for k, r in results.items() if r["gaps"]],
        "gaps": gaps,
        "covered": tiles and all_cells and gaps == 0,
        "cpu": round(time.process_time() - t0, 1),
        "gap_detail": {k: r["gaps"][:3] for k, r in results.items() if r["gaps"]},
    }
    Path(a.out).write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
    print(f"COVER {Path(a.replay).name}: covered={out['covered']} cells={len(cells)} leaves={out['leaves']} gaps={gaps} cpu={out['cpu']}")
    return 0 if out["covered"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
