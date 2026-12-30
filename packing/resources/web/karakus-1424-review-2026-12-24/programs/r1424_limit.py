"""The limit of mu(Q) as the tilt of Q tends to zero, for the review of issue 1424.

Written after the source's PROOF.md and audit.py were read: the formula is the one of
the upright-limit lemma of PROOF.md, section 6, programmed again from the lemma on the
loader of r1424_spot.py. What is this lane's own is the second half: the exact measure,
by the clean-room evaluator, of tilted squares that approach the least limit, which
shows that the limit is reached from positive tilt and is not only a lower bound.

A square of positive tilt t whose bounding box starts at (x, y), in tile units, tends to
the upright square [x, x + 1] x [y, y + 1]. Where x is an integer I >= 1 the square
takes, in the limit, the line x = I + 1 below a height z and the line x = I above it,
and every z in [y, y + 1] is the limit of some sequence; where y is an integer J >= 1 it
takes the line y = J left of a point and the line y = J + 1 right of it. The limit value
at a start on the mesh is the area of the upright square, plus the least of each of the
two switched sums over the mesh knots, plus the whole interval of the one line inside
where a coordinate is not an integer.

Modes:
  scan TABLE             the least limit over every start on the mesh of the reduced
                         domain [0, (K - 1) / 2]^2, as an exact fraction, and where
  approach TABLE P J     for the start (P / M, J / M): the limit, the switches that give
                         it, and the exact measure of the squares of u = tan(t / 2) =
                         2^-12, 2^-20, 2^-28, 2^-36 placed to realize those switches
  pose TABLE X0 Y0 U     the exact measure of one square: bounding-box start (X0, Y0) in
                         tile units and u = tan(t / 2), each a fraction or a decimal
"""

from __future__ import annotations

import json
import sys
import time
from fractions import Fraction
from itertools import accumulate
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from r1424_spot import SCALE, Measure, chord, square


def switched(first: list[int], second: list[int]) -> tuple[int, int]:
    """Least over z of sum(first[:z]) + sum(second[z:]), and the z that gives it."""
    best = total = sum(second)
    at = 0
    for z, diff in enumerate(accumulate(a - b for a, b in zip(first, second, strict=True)), 1):
        if total + diff < best:
            best, at = total + diff, z
    return best, at


def line_part(m: Measure, p: int, j: int, *, vertical: bool) -> tuple[int, int | None]:
    """Line mass, in units of 2^-32 / M, on the lines across the first coordinate of a
    start: p is that coordinate and j the other, both in cells."""
    mesh = m.mesh
    index = p // mesh
    if p % mesh or index == 0:
        return sum(m.line(index + 1, t) for t in range(j, j + mesh)), None
    near = [m.line(index, t) for t in range(j, j + mesh)]
    far = [m.line(index + 1, t) for t in range(j, j + mesh)]
    # Going up a vertical pair the far line comes first; going right along a
    # horizontal pair the near line comes first.
    return switched(far, near) if vertical else switched(near, far)


def limit_at(m: Measure, p: int, j: int) -> tuple[Fraction, int | None, int | None]:
    mesh = m.mesh
    area = sum(m.cell(a, b) for a in range(p, p + mesh) for b in range(j, j + mesh))
    v, zv = line_part(m, p, j, vertical=True)
    h, zh = line_part(m, j, p, vertical=False)
    value = Fraction(area, mesh * mesh * SCALE) + Fraction(v + h, mesh * SCALE)
    return value, zv, zh


def exact(m: Measure, x0: Fraction, y0: Fraction, u: Fraction) -> Fraction:
    """mu(Q), area part and line part together, by the evaluator of r1424_spot.py."""
    poly, _ = square(m.mesh, x0, y0, u)
    return m.measure(poly)


def chords(m: Measure, x0: Fraction, y0: Fraction, u: Fraction, axis: int) -> dict[str, str]:
    poly, _ = square(m.mesh, x0, y0, u)
    lo = min(q[axis] for q in poly)
    hi = max(q[axis] for q in poly)
    out = {}
    for index in range(1, m.side):
        at = Fraction(m.mesh * index)
        if lo <= at <= hi:
            ends = chord(poly, axis, at)
            out[str(index)] = f"{float(min(ends)) / m.mesh:.9f} to {float(max(ends)) / m.mesh:.9f}"
    return out


def run_scan(m: Measure) -> dict[str, object]:
    started = time.process_time()
    mesh = m.mesh
    top = mesh * (m.side - 1) // 2
    # Area of every upright unit square on the mesh by a two-dimensional prefix sum.
    size = top + mesh + 1
    table = [[0] * size for _ in range(size)]
    for a in range(1, size):
        row, above = table[a], table[a - 1]
        run = 0
        for b in range(1, size):
            run += m.cell(a - 1, b - 1)
            row[b] = above[b] + run
    best: tuple[Fraction, int, int] | None = None
    count = 0
    for p in range(top + 1):
        for j in range(top + 1):
            area = table[p + mesh][j + mesh] - table[p][j + mesh] - table[p + mesh][j] + table[p][j]
            v, _ = line_part(m, p, j, vertical=True)
            h, _ = line_part(m, j, p, vertical=False)
            value = Fraction(area, mesh * mesh * SCALE) + Fraction(v + h, mesh * SCALE) - 1
            count += 1
            if best is None or value < best[0]:
                best = (value, p, j)
    assert best is not None
    return {
        "sha256": m.sha256,
        "side": m.side,
        "mesh": mesh,
        "starts": count,
        "least_limit_minus_one": str(best[0]),
        "least_limit_minus_one_float": float(best[0]),
        "over_the_unit_of_the_source": f"{best[0] * mesh * mesh * SCALE}/{mesh * mesh * SCALE}",
        "at_cells": [best[1], best[2]],
        "at_tile_units": [str(Fraction(best[1], mesh)), str(Fraction(best[2], mesh))],
        "not_above_zero": int(best[0] <= 0),
        "cpu_seconds": round(time.process_time() - started, 1),
    }


def run_approach(m: Measure, p: int, j: int) -> dict[str, object]:
    mesh = m.mesh
    value, zv, zh = limit_at(m, p, j)
    rows = []
    for bits in (12, 20, 28, 36):
        u = Fraction(1, 1 << bits)
        s = 2 * u / (1 + u * u)
        # The line x = I takes the part above the switch when the start is
        # (1 - zv / M) s to the left of it; the line y = J takes the part left of the
        # switch when the start is (zh / M) s below it.
        x0 = Fraction(p, mesh) - (s * (1 - Fraction(zv, mesh)) if zv is not None else 0)
        y0 = Fraction(j, mesh) - (s * Fraction(zh, mesh) if zh is not None else 0)
        got = exact(m, max(x0, Fraction(0)), max(y0, Fraction(0)), u)
        rows.append(
            {
                "u": f"2^-{bits}",
                "measure_minus_one": float(got - 1),
                "measure_minus_limit": float(got - value),
                "vertical_lines_taken": chords(m, x0, y0, u, 0),
                "horizontal_lines_taken": chords(m, x0, y0, u, 1),
            }
        )
    return {
        "sha256": m.sha256,
        "start_cells": [p, j],
        "limit_minus_one": str(value - 1),
        "limit_minus_one_float": float(value - 1),
        "switch_on_the_vertical_pair_cells": zv,
        "switch_on_the_horizontal_pair_cells": zh,
        "squares": rows,
    }


def main(argv: list[str]) -> int:
    mode, m = argv[1], Measure(Path(argv[2]))
    if mode == "scan":
        report = run_scan(m)
    elif mode == "approach":
        report = run_approach(m, int(argv[3]), int(argv[4]))
    elif mode == "pose":
        x0, y0, u = (Fraction(t) for t in argv[3:6])
        got = exact(m, x0, y0, u)
        report = {
            "sha256": m.sha256,
            "x0_y0_u": [str(x0), str(y0), str(u)],
            "measure": str(got),
            "measure_minus_one_float": float(got - 1),
        }
    else:
        raise ValueError(mode)
    sys.stdout.write(json.dumps(report, indent=1) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
