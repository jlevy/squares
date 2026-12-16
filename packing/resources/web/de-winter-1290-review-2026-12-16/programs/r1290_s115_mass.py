"""Mass arithmetic and grid consistency of the line-only measure for n = 115 (issue 1290).

Entry B[i][j] puts mass B[i][j] / 10^9 on the segment from (j/10, i/10) to ((j+1)/10, i/10);
the measure is that plus its transpose. Checked here: shape, nonnegativity, both reflection
symmetries, the exact total against 115, and the payment of every closed and every open
tile of the 11 x 11 grid. Pose coverage for tilted tiles is not checked here.
Written after the checker freeze and after reading the author's `eleven` folder.

Usage: python -I r1290_s115_mass.py LINES_TXT
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

G = 10**9


def main() -> None:
    rows = [[int(v) for v in ln.split()] for ln in Path(sys.argv[1]).read_text(encoding="ascii").splitlines()]
    k = 11
    total = 2 * sum(map(sum, rows))

    def horizontal(i: int, j: int, closed: bool) -> int:
        # Tile [i, i+1] x [j, j+1]: horizontal lines at heights r/10, columns 10i..10i+9.
        heights = range(10 * j, 10 * j + 11) if closed else range(10 * j + 1, 10 * j + 10)
        return sum(sum(rows[r][10 * i : 10 * i + 10]) for r in heights)

    closed = [horizontal(i, j, True) + horizontal(j, i, True) for i in range(k) for j in range(k)]
    opened = [horizontal(i, j, False) + horizontal(j, i, False) for i in range(k) for j in range(k)]
    out = {
        "rows": len(rows),
        "columns": sorted({len(r) for r in rows}),
        "nonnegative": min(map(min, rows)) >= 0,
        "symmetric_under_both_reflections": rows == rows[::-1] and all(r == r[::-1] for r in rows),
        "total": total,
        "count_times_threshold": 115 * G,
        "margin": 115 * G - total,
        "margin_positive": total < 115 * G,
        "closed_grid_tile_min": min(closed),
        "closed_grid_tiles_below_threshold": sum(v < G for v in closed),
        "open_grid_tile_max": max(opened),
        "open_grid_tiles_below_threshold": sum(v < G for v in opened),
        "open_grid_sum": sum(opened),
        "open_grid_sum_at_most_total": sum(opened) <= total,
    }
    json.dump(out, sys.stdout, indent=1)
    sys.stdout.write("\n")


if __name__ == "__main__":
    main()
