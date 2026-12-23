"""The cover statement (Lemma 1 of the paper of issue 1368), checked from its hand proof.

Clean-room: written by review lane r30 from paper.tex, section 2.1, before any program of
the source was opened.  Standard library, exact integer and rational arithmetic.

What it does:
  facts     the finitely many exact facts the hand proof uses (triangle diameters of the
            strip triangulation, row gaps, sqrt(2) - 1/2 > 7/8) -- with the derivation in
            the review these give the lemma;
  sample    an independent exhaustive sample that does not use the proof: every pose on
            a lattice (centre on a 1/40 grid, half-angle tangent a/32, a = 0..32) whose
            closed unit square lies strictly inside the board must contain a mark; this
            is a test, not a proof;
  controls  K1: with any one mark removed, with tile side 99/100, and with the board
            enlarged to 61/10, an uncovered pose must be found.

Usage: python3 -I r1368_cover.py OUT.json
"""

from __future__ import annotations

import json
import sys
from fractions import Fraction as Fr
from pathlib import Path

U = 40  # lattice units per unit length
ROWS = [35 + 34 * j for j in range(6)]


def marks() -> list[tuple[int, int]]:
    out: list[tuple[int, int]] = []
    for j, y in enumerate(ROWS):
        xs = [40 * i for i in range(1, 6)] if j % 2 == 0 else [20 + 40 * i for i in range(6)]
        out.extend((x, y) for x in xs)
    return out


def facts() -> dict[str, object]:
    # strip triangulation: vertices of row j are its marks plus the two wall points
    worst = Fr(0)
    for j in range(5):
        lo = sorted({0, 240} | {x for x, y in marks() if y == ROWS[j]})
        hi = sorted({0, 240} | {x for x, y in marks() if y == ROWS[j + 1]})
        # sweep the strip from the left wall: each new vertex (by increasing x) forms a
        # triangle with the last vertex seen on each row; these triangles tile the strip
        # (staggered diagonals; at a tie in x the row that lags behind advances first)
        rows = {0: lo, 1: hi}
        at = {0: 0, 1: 0}
        last = {0: (0, 0), 1: (0, 1)}
        area2 = 0
        while at[0] + 1 < len(lo) or at[1] + 1 < len(hi):
            cand = [r for r in (0, 1) if at[r] + 1 < len(rows[r])]
            r = min(cand, key=lambda k: (rows[k][at[k] + 1], rows[k][at[k]]))
            at[r] += 1
            nxt = (rows[r][at[r]], r)
            tri = (last[0], last[1], nxt)
            (ax, ay), (bx, by), (cx, cy) = tri
            twice = abs((bx - ax) * (cy - ay) - (cx - ax) * (by - ay))
            if twice == 0:
                raise SystemExit("degenerate triangle in the strip")
            area2 += twice
            for p in tri:
                for q in tri:
                    d2 = Fr(p[0] - q[0], U) ** 2 + (Fr(34, U) * (p[1] - q[1])) ** 2
                    worst = max(worst, d2)
            last[nxt[1]] = nxt
        if area2 != 2 * 240:  # twice the strip area in (1/40) x (row step) units
            raise SystemExit("the triangles do not tile the strip")
    gaps = []
    for y in ROWS:
        xs = [0] + sorted(x for x, yy in marks() if yy == y) + [240]
        gaps.append(max(b - a for a, b in zip(xs, xs[1:], strict=False)))
    return {
        "max_squared_diameter_of_strip_triangles": str(worst),
        "diameters_at_most_one": worst <= 1,
        "max_gap_on_a_row_including_walls_units_1_40": max(gaps),
        "row_gaps_at_most_one": max(gaps) <= U,
        "bottom_row_height": "7/8",
        "top_row_distance_to_wall": str(Fr(240 - ROWS[-1], U)),
        # sqrt(2) - 1/2 > 7/8  <=>  2 > (11/8)^2
        "sqrt2_minus_half_exceeds_7_8": Fr(11, 8) ** 2 < 2,
        "f_decreasing_on_1_sqrt2": "f(w) = w - (w*w - 1)/2 has f'(w) = 1 - w <= 0 for w >= 1",
    }


def contains(cx: int, cy: int, a: int, n: int, m: tuple[int, int], side: Fr, scale: int) -> bool:
    """Closed square of the given side, centre (cx, cy)/scale, half-angle tangent a/n."""
    ux, uy, den = n * n - a * a, 2 * a * n, n * n + a * a
    dx, dy = m[0] * scale // U - cx, m[1] * scale // U - cy
    lim = side * den * scale / 2
    return abs(dx * ux + dy * uy) <= lim and abs(-dx * uy + dy * ux) <= lim


def inside(cx: int, cy: int, a: int, n: int, side: Fr, board: Fr, scale: int) -> bool:
    ux, uy, den = n * n - a * a, 2 * a * n, n * n + a * a
    reach = side * (abs(ux) + abs(uy)) * scale / 2
    return all(reach < c * den < board * scale * den - reach for c in (cx, cy))


def sample(ms: list[tuple[int, int]], n: int = 32) -> dict[str, int]:
    poses = uncovered = 0
    for a in range(n + 1):
        for cx in range(1, 240):
            for cy in range(1, 240):
                if not inside(cx, cy, a, n, Fr(1), Fr(6), U):
                    continue
                poses += 1
                near = [m for m in ms if abs(m[0] - cx) <= 29 and abs(m[1] - cy) <= 29]
                if not any(contains(cx, cy, a, n, m, Fr(1), U) for m in near):
                    uncovered += 1
    return {"poses_strictly_inside": poses, "uncovered": uncovered}


def find_uncovered(ms: list[tuple[int, int]], side: Fr, board: Fr) -> list[int] | None:
    """Axis-parallel search on a 1/400 lattice near every mark and near the far wall."""
    scale = 400
    seeds = {(x * 10 + ex, y * 10 + ey) for x, y in marks() for ex in (-3, 0, 3) for ey in (-3, 0, 3)}
    top = int(board * scale)
    seeds |= {(top - 205 + e, y * 10 + f) for _x, y in marks() for e in (-4, 0, 4) for f in (170, 200)}
    for cx, cy in sorted(seeds):
        for ox in range(-8, 9, 2):
            for oy in range(-8, 9, 2):
                px, py = cx + ox * 25, cy + oy * 25
                if not inside(px, py, 0, 1, side, board, scale):
                    continue
                if not any(contains(px, py, 0, 1, m, side, scale) for m in ms):
                    return [px, py, scale]
    return None


def main() -> None:
    ms = marks()
    record: dict[str, object] = {"marks": len(ms), "facts": facts()}
    record["sample"] = sample(ms)
    record["full_set_axis_search"] = find_uncovered(ms, Fr(1), Fr(6))
    deletions = []
    for i in range(len(ms)):
        pose = find_uncovered(ms[:i] + ms[i + 1 :], Fr(1), Fr(6))
        deletions.append(pose is not None)
    record["K1_single_deletions_uncovered"] = sum(deletions)
    record["K1_side_99_100"] = find_uncovered(ms, Fr(99, 100), Fr(6))
    record["K1_board_61_10"] = find_uncovered(ms, Fr(1), Fr(61, 10))
    ok = (
        record["full_set_axis_search"] is None
        and sum(deletions) == 33
        and record["K1_side_99_100"] is not None
        and record["K1_board_61_10"] is not None
    )
    record["controls_pass"] = ok
    Path(sys.argv[1]).write_text(json.dumps(record, indent=1) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in record.items() if k != "facts"}))
    print(json.dumps(record["facts"]))


if __name__ == "__main__":
    main()
