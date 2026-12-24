"""Exact measure of a unit square at a position the folder's search reports, and a short
descent from it, with the 1405 lane's clean-room evaluator.

Written after the folder's search stopped on its earlier trial table with an unresolved
box. The position is given in the checker's units: x and y in 2^-48 of a cell, u in
2^-50. The descent moves one coordinate at a time by a step that is halved when no move
lowers the value; every value is an exact rational.

Usage: r1416_probe.py R1405_SPOT.py CERT X Y U OUT.json
"""

from __future__ import annotations

import importlib.util
import json
import sys
from fractions import Fraction
from pathlib import Path


def main(argv: list[str]) -> int:
    spec = importlib.util.spec_from_file_location("r1405_spot", argv[1])
    if spec is None or spec.loader is None:
        raise ValueError(argv[1])
    spot = importlib.util.module_from_spec(spec)
    sys.modules["r1405_spot"] = spot
    spec.loader.exec_module(spot)
    m = spot.Measure(Path(argv[2]))
    x, y, u = int(argv[3]), int(argv[4]), int(argv[5])
    unit_xy, unit_u = 12 * 2**48, 2**50

    def excess(p: tuple[int, int, int]) -> Fraction | None:
        x0, y0, uu = Fraction(p[0], unit_xy), Fraction(p[1], unit_xy), Fraction(p[2], unit_u)
        if uu <= 0:
            return None
        poly, width = spot.square(x0, y0, uu)
        if x0 <= 0 or y0 <= 0 or x0 + width >= m.side or y0 + width >= m.side:
            return None
        return m.measure(poly) - 1

    start = excess((x, y, u))
    if start is None:
        raise ValueError("the position is not inside the open container")
    best, at = start, (x, y, u)
    steps = [2**44, 2**44, 2**44]
    evaluations = 1
    while max(steps) > 2**20 and evaluations < 4000:
        moved = False
        for e in range(3):
            for sign in (1, -1):
                q = list(at)
                q[e] += sign * steps[e]
                value = excess((q[0], q[1], q[2]))
                evaluations += 1
                if value is not None and value < best:
                    best, at, moved = value, (q[0], q[1], q[2]), True
        if not moved:
            steps = [s // 2 for s in steps]
    out = {
        "start_x_y_u": [x, y, u],
        "excess_at_start": str(start),
        "excess_at_start_float": float(start),
        "evaluations": evaluations,
        "least_x_y_u": list(at),
        "least_excess": str(best),
        "least_excess_float": float(best),
        "least_excess_in_ticks": float(best * 144 * 2**44),
        "a_square_below_one_was_found": best < 0,
    }
    Path(argv[6]).write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
    sys.stdout.write(json.dumps(out) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
