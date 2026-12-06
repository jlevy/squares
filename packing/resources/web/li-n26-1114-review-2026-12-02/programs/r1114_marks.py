"""C2: the mark property CP(L, M, rho) of issue 1114, decided by an exact branch and bound.

Written by review lane r1114 before any program of the source was opened; standard
library only. The method is the one this lane used for the covering lemma of issue 1050
(r1050_rack.py in this repository), rewritten here for a mark set without the diagonal
symmetry and for the closed inequality.

Usage:
  python -I r1114_marks.py --boards boards.json --board KEY --out OUT.json
      [--rho P/Q] [--drop I] [--side P/Q] [--limit SECONDS]

Claim checked: for every angle theta in [0, pi/2] and every centre c such that the closed
unit square at (c, theta) lies in [0, L]^2, some mark m has N(m - c) <= rho, where
N(d) = max(|d.u|, |d.v|), u = (cos, sin), v = (-sin, cos). A unit square is unchanged by
a quarter turn, so [0, pi/2] is every angle.

Method. theta = 2 arctan t, t in [0, 1]. A cell [t0,t1] x [x0,x1] x [y0,y1] is closed
exactly in one of two ways:
  * infeasible: the wall half-width w = (cos + sin)/2 is concave in theta on [0, pi/2],
    so its least value on the cell is at t0 or t1, and every centre of the cell lies
    strictly outside [w_min, L - w_min] in some coordinate;
  * captured by one mark p: with d = p - c, each of d.u <= rho, -d.u <= rho, d.v <= rho,
    -d.v <= rho becomes, after multiplying by 1 + t^2 > 0, a polynomial that is linear in
    d and quadratic in t. Its maximum over the cell is the maximum over the four corners
    of d of the maximum of a quadratic on [t0, t1], computed exactly.
Floats only choose which mark to try and where to split. Cells are closed and children
share their boundaries, so the leaves cover the root. At every cell that is not closed the
centre pose is tested exactly; a pose inside the board with N(m - c) > rho for every mark
is a witness that the property fails, and stops the search. Before the search a coarse
lattice of poses is tested the same way, so that a failure with a large uncovered region
is found at once.

Options --rho, --drop (remove mark I) and --side (another board side with the same marks)
are for the controls.
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from fractions import Fraction as F
from pathlib import Path

MAX_DEPTH = 150


def w_of(t: F) -> F:
    return (1 - t * t + 2 * t) / (2 * (1 + t * t))


def qmax_on(a: F, b: F, c: F, t0: F, t1: F) -> F:
    m = max(a * t0 * t0 + b * t0 + c, a * t1 * t1 + b * t1 + c)
    if a < 0:
        tv = -b / (2 * a)
        if t0 < tv < t1:
            m = max(m, a * tv * tv + b * tv + c)
    return m


def forms(dx, dy, h):
    return ((-dx - h, 2 * dy, dx - h), (dx - h, -2 * dy, -dx - h),
            (-dy - h, -2 * dx, dy - h), (dy - h, 2 * dx, -dy - h))


def capture_exact(p, cell, h) -> bool:
    t0, t1, x0, x1, y0, y1 = cell
    for dx in (p[0] - x1, p[0] - x0):
        for dy in (p[1] - y1, p[1] - y0):
            for a, b, c in forms(dx, dy, h):
                if qmax_on(a, b, c, t0, t1) > 0:
                    return False
    return True


def capture_float(p, cell, h) -> float:
    t0, t1, x0, x1, y0, y1 = cell
    worst = -1e300
    for dx in (p[0] - x1, p[0] - x0):
        for dy in (p[1] - y1, p[1] - y0):
            for a, b, c in forms(dx, dy, h):
                m = max(a * t0 * t0 + b * t0 + c, a * t1 * t1 + b * t1 + c)
                if a < 0:
                    tv = -b / (2 * a)
                    if t0 < tv < t1:
                        m = max(m, a * tv * tv + b * tv + c)
                worst = max(worst, m)
    return worst


def infeasible_exact(cell, L) -> bool:
    t0, t1, x0, x1, y0, y1 = cell
    wmin = min(w_of(t0), w_of(t1))
    return x1 < wmin or x0 > L - wmin or y1 < wmin or y0 > L - wmin


def pose_uncovered(c, t, marks, h, L) -> bool:
    """Exact: the square at (c, t) lies in the board and every mark has N > h."""
    w = w_of(t)
    if not (w <= c[0] <= L - w and w <= c[1] <= L - w):
        return False
    den = 1 + t * t
    cs, sn = (1 - t * t) / den, 2 * t / den
    for p in marks:
        dx, dy = p[0] - c[0], p[1] - c[1]
        if abs(dx * cs + dy * sn) <= h and abs(-dx * sn + dy * cs) <= h:
            return False
    return True


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--boards", type=Path, required=True)
    ap.add_argument("--board", required=True)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--rho")
    ap.add_argument("--drop", type=int)
    ap.add_argument("--side")
    ap.add_argument("--limit", type=float, default=1800.0)
    args = ap.parse_args()

    start = time.process_time()
    b = json.loads(args.boards.read_text())[args.board]
    L = F(args.side) if args.side else F(b["side"])
    h = F(args.rho) if args.rho else F(b["rho"])
    marks = [(F(x), F(y)) for x, y in b["marks"]]
    if args.drop is not None:
        marks = [m for i, m in enumerate(marks) if i != args.drop]
    fmarks = [(float(x), float(y)) for x, y in marks]
    fh = float(h)

    stack = [((F(0), F(1), F(0), L, F(0), L), 0)]
    captured = infeasible = 0
    max_depth = 0
    mark_use = [0] * len(marks)
    undecided: list = []
    witness = None
    # A first pass over a coarse lattice of poses, each tested exactly: nine angles, and
    # for each a 41 x 41 lattice of centres that includes the extreme centres. It can only
    # find a witness of failure; it closes nothing.
    for kt in range(9):
        t = F(kt, 8)
        w = w_of(t)
        if L - w < w:
            continue
        for kx in range(41):
            for ky in range(41):
                c = (w + (L - 2 * w) * F(kx, 40), w + (L - 2 * w) * F(ky, 40))
                if pose_uncovered(c, t, marks, h, L):
                    witness = {"t": str(t), "x": str(c[0]), "y": str(c[1]), "depth": -1}
                    break
            if witness:
                break
        if witness:
            break
    if witness:
        stack = []
    timed_out = False
    cells = 0
    while stack:
        cell, depth = stack.pop()
        cells += 1
        if cells % 4096 == 0 and time.process_time() - start > args.limit:
            timed_out = True
            break
        max_depth = max(max_depth, depth)
        t0, t1, x0, x1, y0, y1 = cell
        if infeasible_exact(cell, L):
            infeasible += 1
            continue
        fcell = tuple(float(v) for v in cell)
        cands = []
        for k, p in enumerate(fmarks):
            if p[0] < fcell[2] - 0.75 or p[0] > fcell[3] + 0.75 or p[1] < fcell[4] - 0.75 \
                    or p[1] > fcell[5] + 0.75:
                continue
            cands.append((capture_float(p, fcell, fh), k))
        cands.sort()
        closed = False
        for est, k in cands[:2]:
            if est < 1e-13 and capture_exact(marks[k], cell, h):
                captured += 1
                mark_use[k] += 1
                closed = True
                break
        if closed:
            continue
        tm, xm, ym = (t0 + t1) / 2, (x0 + x1) / 2, (y0 + y1) / 2
        if pose_uncovered((xm, ym), tm, marks, h, L):
            witness = {"t": str(tm), "x": str(xm), "y": str(ym), "depth": depth}
            break
        if depth >= MAX_DEPTH:
            undecided.append([str(v) for v in cell])
            if len(undecided) >= 5:
                break
            continue
        wt, wx, wy = 1.3 * (fcell[1] - fcell[0]), fcell[3] - fcell[2], fcell[5] - fcell[4]
        if wt >= wx and wt >= wy:
            kids = [(t0, tm, x0, x1, y0, y1), (tm, t1, x0, x1, y0, y1)]
        elif wx >= wy:
            kids = [(t0, t1, x0, xm, y0, y1), (t0, t1, xm, x1, y0, y1)]
        else:
            kids = [(t0, t1, x0, x1, y0, ym), (t0, t1, x0, x1, ym, y1)]
        for kid in kids:
            stack.append((kid, depth + 1))

    if witness is not None:
        verdict = "UNCOVERED_POSE_FOUND"
    elif timed_out:
        verdict = "UNDECIDED_TIME_LIMIT"
    elif undecided:
        verdict = "UNDECIDED_DEPTH_LIMIT"
    else:
        verdict = "COVERED"
    report = {
        "verdict": verdict, "board": args.board, "side": str(L), "rho": str(h),
        "marks": len(marks), "dropped": args.drop,
        "leaves_captured": captured, "leaves_infeasible": infeasible, "cells": cells,
        "max_depth": max_depth, "mark_use": mark_use, "witness": witness,
        "undecided": undecided, "cells_left_on_stack": len(stack),
        "cpu_s": round(time.process_time() - start, 2),
    }
    args.out.write_text(json.dumps(report, indent=1, sort_keys=True) + "\n")
    sys.stdout.write(f"{verdict} captured={captured} infeasible={infeasible} depth={max_depth} "
                     f"cpu={report['cpu_s']}s\n")
    return 0 if verdict == "COVERED" else 1


if __name__ == "__main__":
    sys.exit(main())
