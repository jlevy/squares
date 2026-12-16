"""Cost accounting of a shortened-board charge certificate (issue 1290, n = 75 and 114).

Written after the findings plan and after reading the author's `analytical/shifted`
README, `verify.py` and `cover.cpp`, so it is a second implementation, not a blind one.
It decides only the budget inequality n * T > cost; pose coverage is not checked here.

Usage: python -I r1290_shifted_accounting.py SHIFTED_DIR COUNT SIDE SHORTENING_NUM SHORTENING_DEN
"""

from __future__ import annotations

import json
import sys
from fractions import Fraction
from math import ceil
from pathlib import Path

G = 10**9


def main() -> None:
    root = Path(sys.argv[1])
    count, side = int(sys.argv[2]), int(sys.argv[3])
    delta = Fraction(int(sys.argv[4]), int(sys.argv[5]))
    board = side - delta
    steps = 10 * side

    def knot(i: int) -> Fraction:
        shift = 0 if 2 * i < steps else delta / 2 if 2 * i == steps else delta
        return Fraction(i, 10) - shift

    knots = [knot(i) for i in range(steps + 1)]
    widths = [b - a for a, b in zip(knots[:-1], knots[1:], strict=True)]
    folder = root / str(count)
    lines = [[int(v) for v in row.split()] for row in (folder / "lines.txt").read_text().splitlines()]
    selectors = [[int(v) for v in row.split()] for row in (folder / "selectors.txt").read_text().splitlines()]
    points = [[int(v) for v in row.split()] for row in (folder / "points.txt").read_text().splitlines()]
    threshold = points[0][1]
    # Linear density 10 w / G on a segment of length `width`, plus the transpose.
    exact_line = 2 * sum(Fraction(10 * w) * width for row in lines for w, width in zip(row, widths, strict=True))
    ceiling_line = 2 * sum(ceil(Fraction(10 * w) * width) for row in lines for w, width in zip(row, widths, strict=True))
    selector_cost = 8 * sum(row[0] for row in selectors[1:])
    point_cost = 8 * sum(row[2] for row in points[1:])
    total = ceiling_line + selector_cost + point_cost
    out = {
        "count": count,
        "reference_side": side,
        "board_side": str(board),
        "board_side_decimal": float(board),
        "knots_reach_board_side": knots[-1] == board and knots[0] == 0,
        "knots_symmetric": all(a + b == board for a, b in zip(knots, reversed(knots), strict=True)),
        "line_rows": len(lines),
        "line_columns": sorted({len(r) for r in lines}),
        "lines_nonnegative": min(min(r) for r in lines) >= 0,
        "lines_symmetric_under_both_reflections": lines == lines[::-1] and all(r == r[::-1] for r in lines),
        "selector_seeds": len(selectors) - 1,
        "selector_count_header": selectors[0],
        "selector_weights_nonnegative": min(r[0] for r in selectors[1:]) >= 0,
        "point_seeds": len(points) - 1,
        "point_weights_nonnegative": min(r[2] for r in points[1:]) >= 0,
        "threshold": threshold,
        "line_cost_exact": str(exact_line),
        "line_cost_ceiling_bound": ceiling_line,
        "selector_cost": selector_cost,
        "point_cost": point_cost,
        "total_cost_bound": total,
        "count_times_threshold": count * threshold,
        "margin": count * threshold - total,
        "margin_positive": count * threshold > total,
        "threshold_below_one_by": G - threshold,
    }
    json.dump(out, sys.stdout, indent=1)
    sys.stdout.write("\n")


if __name__ == "__main__":
    main()
