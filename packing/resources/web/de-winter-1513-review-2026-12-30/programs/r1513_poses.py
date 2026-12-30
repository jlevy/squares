"""Exact mass of sampled unit squares on the 21 new tables of issue 1513 (control E3).

Written by lane-r1513; it imports nothing of the source and shares no code with its
checkers. A table claims that every unit square inside its board, at every centre and
every angle, holds mass at least one (an area table) or weight at least T (a periodic
table, counted here in units of T, with the closed square as engine/periodic/PROOF.md
states the hypothesis). This program cannot prove that. It looks for a square that
breaks it:

1. a search in floating point from random and structured starts (corners, walls, edges on
   knots and on weighted lines, the diagonal angle, slight tilts), each followed by a
   pattern descent on the centre and the angle;
2. the lowest poses of each board, and a fixed sample of the starts, evaluated again in
   exact rational arithmetic: the angle is a rational point of the circle
   (cos, sin) = ((1 - t^2), 2t) / (1 + t^2), the centre is rational, the square is clipped
   against each cell by exact half-plane cuts, and its chords on the weighted lines are
   exact.

For a periodic table it also builds the extended board with j inserted periods cell by
cell, for every j that a bound of improvements.csv uses, integrates it directly, holds the
total to C + 2jS + j^2 P from tables.json, and samples it like any other board, with
starts on the seams.

A pose with exact mass below one refutes a table. None found is evidence only.

Usage: r1513_poses.py FOLDER TABLES_JSON OUT_JSON [--starts N] [--only SUBSTRING] [--seed S]
"""

from __future__ import annotations

import argparse
import json
import math
import random
import sys
import time
from bisect import bisect_left, bisect_right
from fractions import Fraction
from pathlib import Path
from typing import Any

G = 10**9
Num = Any
Point = tuple[Num, Num]


class Board:
    """Knots in units of 1/G, integer densities, and what divides a raw integral."""

    def __init__(
        self, name: str, knots: list[int], dens: list[list[int]], lines: list[tuple[int, list[int]]],
        cell_unit: Fraction, line_unit: Fraction,
    ) -> None:
        self.name = name
        self.knots = knots
        self.side = knots[-1]
        self.dens = dens  # dens[j][i]: y interval j, x interval i
        self.lines = lines  # (height, densities by x interval); each is also a vertical line
        self.cell_unit = cell_unit  # mass per unit area is dens * cell_unit
        self.line_unit = line_unit  # mass per unit length is density * line_unit
        self.fk = [k / G for k in knots]
        self.qk = [Fraction(k, G) for k in knots]
        cu, lu = float(cell_unit), float(line_unit)
        self.fd = [[v * cu for v in row] for row in dens]
        self.fl = [(h / G, [v * lu for v in row]) for h, row in lines]
        self.fheights = [h / G for h, _ in lines]
        self.qheights = [Fraction(h, G) for h, _ in lines]

    def total(self) -> Fraction:
        width = [q - p for p, q in zip(self.knots, self.knots[1:])]
        cells = sum(w * sum(v * x for v, x in zip(row, width)) for w, row in zip(width, self.dens))
        lines = sum(sum(v * x for v, x in zip(row, width)) for _, row in self.lines)
        return Fraction(cells, G * G) * self.cell_unit + 2 * Fraction(lines, G) * self.line_unit


def read_area(path: Path) -> Board:
    lines = path.read_text(encoding="ascii").splitlines()
    _n, v, cells, s, d = (int(t) for t in lines[0].split())
    if s != G:
        raise ValueError("scale")
    knots = [int(t) for t in lines[1].split()]
    a = [int(t) for t in lines[2].split()]
    fold = [min(i, cells - 1 - i) for i in range(cells)]
    dens = [[a[max(p, q) * (max(p, q) + 1) // 2 + min(p, q)] for q in fold] for p in fold]
    if knots[-1] != v:
        raise ValueError("side")
    return Board(path.name, knots, dens, [], Fraction(1, d), Fraction(0))


def read_periodic(path: Path, periods: int) -> Board:
    """The table with `periods` unit periods inserted at depth c in both directions."""
    rows = path.read_text(encoding="ascii").splitlines()
    g, side, t, k, h = (int(x) for x in rows[0].split())
    if g != G:
        raise ValueError("scale")
    knots = [int(x) for x in rows[1].split()]
    heights = [int(x) for x in rows[2].split()]
    a, b = (k + 1) // 2, (h + 1) // 2
    cells = [[int(x) for x in row.split()] for row in rows[3 : 3 + a]]
    lin = [[int(x) for x in row.split()] for row in rows[3 + a : 3 + a + b]]
    fold = [min(i, k - 1 - i) for i in range(k)]
    dens = [[cells[min(p, q)][abs(p - q)] for q in fold] for p in fold]
    line_rows = [[lin[min(i, h - 1 - i)][q] for q in fold] for i in range(h)]
    c = 0
    while side - 2 * (c + G) - G >= 0 and (side - 2 * (c + G) - G) ** 2 >= 2 * G * G:
        c += G

    def back(x: int) -> int:
        """The coordinate of the base table that the extended coordinate x copies."""
        return x - G * max(0, min(periods, (x - c) // G))

    # Extended knots: the base knots below c + G, the period [c, c + G) again for each
    # inserted period, then the base knots from c + G on, moved out.
    new_knots = [x for x in knots if x < c + G]
    first_period = [x for x in knots if c <= x < c + G]
    for m in range(1, periods + 1):
        new_knots += [x + m * G for x in first_period]
    new_knots += [x + periods * G for x in knots if x >= c + G]
    new_knots = sorted(set(new_knots))
    index = [bisect_right(knots, back(x)) - 1 for x in new_knots[:-1]]
    for x, i in zip(new_knots[:-1], index):
        if not knots[i] == back(x):
            raise ValueError("an extended knot is not a base knot")
    new_dens = [[dens[p][q] for q in index] for p in index]
    new_lines: list[tuple[int, list[int]]] = []
    live = [(y, row) for y, row in zip(heights, line_rows) if any(row)]
    seen = set()
    for y, row in live:
        targets = [y] if y < c else ([y + m * G for m in range(periods + 1)] if y < c + G else [y + periods * G])
        for target in targets:
            if target in seen:
                continue
            seen.add(target)
            new_lines.append((target, [row[q] for q in index]))
    new_lines.sort()
    name = path.name if periods == 0 else f"{path.name} + {periods} periods"
    return Board(name, new_knots, new_dens, new_lines, Fraction(G, 2**24 * t), Fraction(1, t))


def clip(poly: list[Point], axis: int, bound: Num, keep_below: bool) -> list[Point]:
    """The part of a convex polygon with coordinate `axis` at most (or at least) `bound`."""
    out: list[Point] = []
    count = len(poly)
    for i in range(count):
        p, q = poly[i], poly[(i + 1) % count]
        dp, dq = p[axis] - bound, q[axis] - bound
        if not keep_below:
            dp, dq = -dp, -dq
        if dp <= 0:
            out.append(p)
        if (dp < 0 < dq) or (dq < 0 < dp):
            r = dp / (dp - dq)
            out.append((p[0] + (q[0] - p[0]) * r, p[1] + (q[1] - p[1]) * r))
    return out


def area(poly: list[Point]) -> Num:
    total = 0
    for i in range(1, len(poly) - 1):
        total += (poly[i][0] - poly[0][0]) * (poly[i + 1][1] - poly[0][1]) - (poly[i + 1][0] - poly[0][0]) * (
            poly[i][1] - poly[0][1]
        )
    return total / 2 if total >= 0 else -total / 2


def chord(poly: list[Point], axis: int, at: Num) -> tuple[Num, Num] | None:
    """The interval of the other coordinate where the line `axis = at` meets the polygon."""
    hits: list[Num] = []
    other = 1 - axis
    count = len(poly)
    for i in range(count):
        p, q = poly[i], poly[(i + 1) % count]
        dp, dq = p[axis] - at, q[axis] - at
        if dp == 0:
            hits.append(p[other])
        if (dp < 0 < dq) or (dq < 0 < dp):
            hits.append(p[other] + (q[other] - p[other]) * dp / (dp - dq))
    return (min(hits), max(hits)) if hits else None


def square(cx: Num, cy: Num, c: Num, s: Num) -> list[Point]:
    hx, hy = (c - s) / 2, (c + s) / 2
    return [(cx - hx, cy - hy), (cx + hy, cy - hx), (cx + hx, cy + hy), (cx - hy, cy + hx)]


def mass(board: Board, poly: list[Point], exact: bool) -> Num:
    knots = board.qk if exact else board.fk
    dens = board.dens if exact else board.fd
    xs = [p[0] for p in poly]
    ys = [p[1] for p in poly]
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    last = len(knots) - 2
    j0, j1 = max(0, bisect_right(knots, y0) - 1), min(last, bisect_left(knots, y1) - 1)
    total: Num = 0
    for j in range(j0, j1 + 1):
        strip = clip(clip(poly, 1, knots[j], False), 1, knots[j + 1], True)
        if len(strip) < 3:
            continue
        sx = [p[0] for p in strip]
        i0, i1 = max(0, bisect_right(knots, min(sx)) - 1), min(last, bisect_left(knots, max(sx)) - 1)
        row = dens[j]
        for i in range(i0, i1 + 1):
            if not row[i]:
                continue
            cell = clip(clip(strip, 0, knots[i], False), 0, knots[i + 1], True)
            if len(cell) >= 3:
                total += row[i] * area(cell)
    if exact:
        total *= board.cell_unit
    if board.lines:
        heights = board.qheights if exact else board.fheights
        line_total: Num = 0
        for axis, lo, hi in ((1, y0, y1), (0, x0, x1)):
            for m in range(bisect_left(heights, lo), bisect_right(heights, hi)):
                span = chord(poly, axis, heights[m])
                if span is None or span[1] <= span[0]:
                    continue
                row = board.lines[m][1] if exact else board.fl[m][1]
                i0, i1 = max(0, bisect_right(knots, span[0]) - 1), min(last, bisect_left(knots, span[1]) - 1)
                for i in range(i0, i1 + 1):
                    if row[i]:
                        cut = min(span[1], knots[i + 1]) - max(span[0], knots[i])
                        if cut > 0:
                            line_total += row[i] * cut
        total += line_total * board.line_unit if exact else line_total
    return total


def inside(poly: list[Point], side: Num) -> bool:
    return all(0 <= p[0] <= side and 0 <= p[1] <= side for p in poly)


def float_mass(board: Board, cx: float, cy: float, theta: float) -> float | None:
    poly = square(cx, cy, math.cos(theta), math.sin(theta))
    if not inside(poly, board.fk[-1]):
        return None
    return mass(board, poly, False)


def pull_in(board: Board, cx: float, cy: float, theta: float) -> tuple[float, float]:
    """Move a centre so that the square lies in the board."""
    half = (abs(math.cos(theta)) + abs(math.sin(theta))) / 2 + 1e-12
    side = board.fk[-1]
    return min(max(cx, half), side - half), min(max(cy, half), side - half)


def descend(
    board: Board, start: tuple[float, float, float], evals: list[int], budget: int
) -> tuple[float, tuple[float, float, float]]:
    x, y, th = start
    limit = evals[0] + budget
    x, y = pull_in(board, x, y, th)
    best = float_mass(board, x, y, th)
    evals[0] += 1
    if best is None:
        return math.inf, (x, y, th)
    step, turn = 0.04, 0.02
    while step > 2e-8 and evals[0] < limit:
        moved = False
        for dx, dy, dt in ((step, 0, 0), (-step, 0, 0), (0, step, 0), (0, -step, 0), (0, 0, turn), (0, 0, -turn),
                           (step, step, 0), (-step, -step, 0), (step, -step, 0), (-step, step, 0)):
            nt = th + dt
            if not -1e-15 <= nt <= math.pi / 2:
                continue
            nt = max(nt, 0.0)
            nx, ny = x + dx, y + dy
            if dt:
                nx, ny = pull_in(board, nx, ny, nt)
            value = float_mass(board, nx, ny, nt)
            evals[0] += 1
            if value is not None and value < best - 1e-15:
                best, x, y, th, moved = value, nx, ny, nt, True
                break
        if not moved:
            step /= 2
            turn /= 2
    return best, (x, y, th)


def starts(board: Board, rng: random.Random, count: int, seams: list[float]) -> list[tuple[float, float, float]]:
    side = board.fk[-1]
    knots = board.fk
    heights = board.fheights
    out: list[tuple[float, float, float]] = []
    angles = [0.0, 1e-4, 0.01, 0.1, math.pi / 8, math.pi / 4 - 0.01, math.pi / 4, math.pi / 2 - 0.05]

    def spot() -> float:
        if seams and rng.random() < 0.5:
            return rng.choice(seams) + rng.uniform(-1.0, 1.0)
        return rng.uniform(0, side)

    for i in range(count):
        kind = i % 6
        th = rng.choice(angles) if kind != 0 else rng.uniform(0, math.pi / 2)
        half = (math.cos(th) + math.sin(th)) / 2
        if kind == 0:  # anywhere
            out.append((spot(), spot(), th))
        elif kind == 1:  # in a corner
            out.append((half, half, th))
        elif kind == 2:  # on a wall
            out.append((spot(), half, th))
        elif kind == 3:  # a lower left vertex region on a knot pair
            out.append((rng.choice(knots) + half, rng.choice(knots) + half, th))
        elif kind == 4 and heights:  # the lowest point on a weighted line
            out.append((spot(), rng.choice(heights) + half + rng.choice([0.0, 1e-6, -1e-6]), th))
        else:  # near a wall, a knot under the left side
            out.append((rng.choice(knots) + half, rng.uniform(half, min(side - half, half + 1.5)), th))
    return out


def rational_pose(board: Board, pose: tuple[float, float, float]) -> tuple[Fraction, Fraction, Fraction]:
    x, y, th = pose
    t = Fraction(math.tan(th / 2)).limit_denominator(10**5)
    t = min(max(t, Fraction(0)), Fraction(1))
    cx, cy = Fraction(round(x * G), G), Fraction(round(y * G), G)
    c, s = (1 - t * t) / (1 + t * t), 2 * t / (1 + t * t)
    poly = square(cx, cy, c, s)
    side = board.qk[-1]
    for axis in (0, 1):
        low, high = min(p[axis] for p in poly), max(p[axis] for p in poly)
        shift = -low if low < 0 else (side - high if high > side else 0)
        if axis == 0:
            cx += shift
        else:
            cy += shift
    return cx, cy, t


def exact_mass(board: Board, pose: tuple[Fraction, Fraction, Fraction]) -> Fraction:
    cx, cy, t = pose
    c, s = (1 - t * t) / (1 + t * t), 2 * t / (1 + t * t)
    poly = square(cx, cy, c, s)
    if not inside(poly, board.qk[-1]):
        raise ValueError("a sampled square left the board")
    return mass(board, poly, True)


def run(board: Board, rng: random.Random, count: int, keep: int, seams: list[float], budget: int) -> dict[str, Any]:
    began = time.process_time()
    evals = [0]
    found: list[tuple[float, tuple[float, float, float]]] = []
    begun = starts(board, rng, count, seams)
    for start in begun:
        found.append(descend(board, start, evals, budget))
    found.sort(key=lambda r: r[0])
    chosen: list[tuple[str, tuple[float, float, float]]] = []
    for value, pose in found:
        if len(chosen) >= keep:
            break
        if all(max(abs(a - b) for a, b in zip(pose, other)) > 1e-3 for _, other in chosen):
            chosen.append(("descent", pose))
    for start in begun[: max(6, keep // 2)]:
        chosen.append(("start", (*pull_in(board, start[0], start[1], start[2]), start[2])))
    rows = []
    least: Fraction | None = None
    worst_gap = 0.0
    for kind, pose in chosen:
        exact_pose = rational_pose(board, pose)
        value = exact_mass(board, exact_pose)
        angle = 2 * math.atan(float(exact_pose[2]))
        again = float_mass(board, float(exact_pose[0]), float(exact_pose[1]), angle)
        if again is not None:
            worst_gap = max(worst_gap, abs(again - float(value)))
        if least is None or value < least:
            least = value
        rows.append({
            "kind": kind, "centre": [str(exact_pose[0]), str(exact_pose[1])], "t": str(exact_pose[2]),
            "angle_degrees": round(math.degrees(angle), 6), "exact_mass_minus_one": f"{float(value - 1):.9e}",
            "at_least_one": value >= 1,
        })
    if least is None:
        raise ValueError("no pose")
    return {
        "board": board.name, "side": str(Fraction(board.side, G)), "starts": count, "float_evaluations": evals[0],
        "evaluations_per_descent_at_most": budget,
        "least_float_mass_minus_one": f"{found[0][0] - 1:.9e}",
        "exact_poses": len(rows), "least_exact_mass_minus_one": f"{float(least - 1):.9e}",
        "exact_below_one": sum(1 for r in rows if not r["at_least_one"]),
        "largest_float_exact_difference": f"{worst_gap:.3e}",
        "cpu_seconds": round(time.process_time() - began, 1), "poses": rows,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("folder", type=Path)
    parser.add_argument("tables", type=Path)
    parser.add_argument("out", type=Path)
    parser.add_argument("--starts", type=int, default=48)
    parser.add_argument("--keep", type=int, default=10)
    parser.add_argument("--budget", type=int, default=500, help="float evaluations per descent")
    parser.add_argument("--only", default="")
    parser.add_argument("--seed", type=int, default=1513)
    args = parser.parse_args()
    tables = json.loads(args.tables.read_text(encoding="utf-8"))
    rng = random.Random(args.seed)
    results = []
    totals = []
    failures = []
    work: list[tuple[Board, list[float]]] = []
    for name in tables["new_files"]:
        if args.only and args.only not in name:
            continue
        if name.startswith("area/"):
            board = read_area(args.folder / name)
            expect = Fraction(tables["area_tables"][name]["mass"])
            got = board.total()
            totals.append({"board": board.name, "direct_total_equals_tables_json": got == expect})
            if got != expect:
                failures.append(f"total of {name}")
            work.append((board, []))
            continue
        record = tables["periodic_tables"][name]
        used = sorted({r["periods"] for r in tables["improvements"]["rows"] if r["table"] == name} | {0})
        for j in used:
            board = read_periodic(args.folder / name, j)
            c_mass, s_mass, p_mass = (Fraction(record[k]) for k in ("C", "S", "P"))
            expect = c_mass + 2 * j * s_mass + j * j * p_mass
            got = board.total()
            side_ok = Fraction(board.side, G) == Fraction(record["side"]) + j
            totals.append({
                "board": board.name, "periods": j, "side": str(Fraction(board.side, G)),
                "direct_total_equals_C_plus_2jS_plus_j2P": got == expect and side_ok,
                "total": f"{float(got):.9f}",
            })
            if got != expect or not side_ok:
                failures.append(f"extended total of {name} at {j}")
            depth = record["period"]["depth_c"]
            seams = [float(depth), float(depth + j), float(depth + j + 1), board.side / G - depth] if j else []
            work.append((board, seams))
    for board, seams in work:
        result = run(board, rng, args.starts, args.keep, seams, args.budget)
        results.append(result)
        if result["exact_below_one"]:
            failures.append(f"a square below one on {board.name}")
        sys.stdout.write(
            f"{board.name}: side {result['side']}, {result['starts']} starts, {result['float_evaluations']} float "
            f"evaluations, least float mass - 1 = {result['least_float_mass_minus_one']}; {result['exact_poses']} exact "
            f"poses, least exact mass - 1 = {result['least_exact_mass_minus_one']}, below one: {result['exact_below_one']}; "
            f"float against exact {result['largest_float_exact_difference']}; cpu {result['cpu_seconds']} s\n"
        )
        sys.stdout.flush()
    report = {"seed": args.seed, "starts_per_board": args.starts, "totals": totals, "boards": results, "failures": failures}
    args.out.write_text(json.dumps(report, indent=1) + "\n", encoding="utf-8")
    sys.stdout.write(
        f"boards {len(results)}; direct totals agree: {all(list(t.values())[-2 if 'total' in t else -1] is True for t in totals)}; "
        f"exact poses {sum(r['exact_poses'] for r in results)}; below one: {sum(r['exact_below_one'] for r in results)}; "
        f"failures: {failures or 'none'}\n"
    )
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
