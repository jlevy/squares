"""The covering measure of the rectangle bound of issue 1309: exact accounts (control K8).

Written by review lane r1309 from sections 2 to 4 of
papers/six-deletions-from-a-square-grid.tex before the lane opened any program of the
source.  It rebuilds the line arrays of the a x b board from the 4,549 seed codes of
FundedData.lean and the 68 x 68 array of refit.txt, applies the six corrections on each
integer line, and checks every number the paper states about masses: the total
G a b - 6,258,339,660, the fixed part, the increments, the corner saving, the period cost
5.8 G, the parallel-tile bounds with their six surpluses, and the density on line 58.

It checks accounts only.  That every tilted tile is paid at least G is not decided here.

Usage:  python -I r1309_rect_mass.py EIGHTEEN_DIR A,B [A,B ...]
"""

from __future__ import annotations

import json
import re
import sys
from fractions import Fraction
from pathlib import Path

G = 10**9
REDUCTIONS = (101, 101, 109, 105, 92, 74)
SUPPLEMENT = 32_000
CORNER_TARGET = 999_970_000
DEFICIT = 6_258_339_660


def reference_array(lean: Path):
    """Vachharajani's side-14 array: 141 lines of 140 tenths, seeds reflected in both midlines."""
    text = lean.read_text(encoding="utf-8")
    codes = []
    for body in re.findall(r"def chunk\d+ : List ℕ := \[(.*?)\]", text, flags=re.DOTALL):
        codes += [int(v) for v in body.replace("\n", " ").split(",") if v.strip()]
    a = [[0] * 140 for _ in range(141)]
    for code in codes:
        p, rest = code % 141, code // 141
        start, rest = rest % 141, rest // 141
        length, units = rest % 141, rest // 141
        images = {(p, start), (140 - p, start), (p, 140 - start - length), (140 - p, 140 - start - length)}
        for row, st in images:
            for j in range(st, st + length):
                a[row][j] += units
    return codes, a


def horizontal(a, c, wide: int, high: int, correct: bool = True, refit: bool = True):
    """The horizontal array of the board of width `wide` and height `high`."""
    rows, cols = 10 * high, 10 * wide

    def r(p):
        return p if p <= 60 else (p - rows + 140 if p >= rows - 60 else 70 + p % 10)

    def col(j):
        return j if j < 60 else (j - cols + 140 if j >= cols - 60 else 70 + j % 10)

    arr = [[a[r(p)][col(j)] for j in range(cols)] for p in range(rows + 1)]
    if refit:
        for p in range(68):
            for j in range(68):
                for pp in (p, rows - p):
                    for jj in (j, cols - 1 - j):
                        arr[pp][jj] = c[p][j]
    if correct:
        for u in range(7, high - 6):
            for ell, d in enumerate(REDUCTIONS):
                j = 5 + 10 * ell
                arr[10 * u][j] -= d
                arr[10 * u][cols - 1 - j] -= d
    return arr


def total(arr) -> int:
    return sum(map(sum, arr))


def board(a, c, wide: int, high: int) -> dict:
    h = horizontal(a, c, wide, high)
    v = horizontal(a, c, high, wide)
    lines = total(h) + total(v)
    patch = Fraction(G) * (Fraction(wide) - Fraction(116, 10)) * (Fraction(high) - Fraction(116, 10))
    corners = 4 * SUPPLEMENT * Fraction(76, 10) ** 2
    mass = lines + patch + corners
    formula = 207_174_271_716 + 11_600_001_164 * (wide + high - 30) - 1_164 * (wide + high - 26)
    # A refit entry with a local index from 60 is at least the entry it replaces, on this board.
    plain_h, plain_v = horizontal(a, c, wide, high, refit=False), horizontal(a, c, high, wide, refit=False)
    dominated = True
    for arr, plain in ((h, plain_h), (v, plain_v)):
        rows, cols = len(arr) - 1, len(arr[0])
        for p in range(68):
            for j in range(68):
                if p >= 60 or j >= 60:
                    for pp in (p, rows - p):
                        for jj in (j, cols - 1 - j):
                            dominated = dominated and arr[pp][jj] >= plain[pp][jj]
    return {
        "a": wide,
        "b": high,
        "refit_at_least_the_extension_where_an_index_is_from_60": dominated,
        "line_mass": lines,
        "line_mass_formula_holds": lines == formula,
        "least_entry": min(min(min(r) for r in h), min(min(r) for r in v)),
        "symmetric": all(h[p][j] == h[10 * high - p][j] == h[p][10 * wide - 1 - j] for p in range(10 * high + 1) for j in range(10 * wide)),
        "mass": str(mass),
        "G_ab_minus_mass": str(G * wide * high - mass),
        "deficit_as_claimed": G * wide * high - mass == DEFICIT,
        "tiles_at_most": int(mass // G),
        "tiles_at_most_is_ab_minus_7": int(mass // G) == wide * high - 7,
    }


def accounts(a, c) -> dict:
    out = {}
    raw = {(w, h): total(horizontal(a, c, w, h, correct=False)) for w, h in ((15, 15), (16, 15), (15, 16), (20, 23), (14, 14))}
    out["horizontal_15_15_before_correction"] = raw[15, 15]
    out["width_increment"] = raw[16, 15] - raw[15, 15]
    out["height_increment"] = raw[15, 16] - raw[15, 15]
    out["increments_constant"] = (
        raw[20, 23] == raw[15, 15] + 5 * out["width_increment"] + 8 * out["height_increment"]
        and raw[14, 14] == raw[15, 15] - out["width_increment"] - out["height_increment"]
    )
    fixed_rows = [*range(61), *range(71, 141)]
    fixed_cols = [*range(60), *range(80, 140)]
    period = range(70, 80)
    out["fixed_part"] = sum(a[p][j] for p in fixed_rows for j in fixed_cols)
    out["width_step_from_the_array"] = sum(a[p][j] for p in fixed_rows for j in period)
    out["height_step_from_the_array"] = sum(a[p][j] for p in period for j in fixed_cols)
    out["repeated_block"] = sum(a[p][j] for p in period for j in period)
    norefit = total(horizontal(a, c, 15, 15, correct=False, refit=False))
    out["corner_saving_each"] = Fraction(norefit - raw[15, 15], 4)
    out["refit_raises_every_entry_with_an_index_from_60"] = all(
        c[p][j] >= a[p][j] for p in range(68) for j in range(68) if p >= 60 or j >= 60
    )
    out["reference_array_symmetric"] = all(a[p][j] == a[140 - p][j] == a[p][139 - j] for p in range(141) for j in range(140))
    # The wall is its own mirror image in every integer abscissa.
    out["wall_mirror_symmetric"] = all(a[p][70 + j] == a[p][79 - j] for p in range(61) for j in range(10)) and all(
        a[70 + j][p] == a[80 - j][p] for p in range(60) for j in range(1, 10)
    )
    out["refit_entries_nonnegative"] = all(v >= 0 for row in c for v in row)
    # The periodic wall: H[p][j] = A[p][70 + j], V[p][j] = A[70 + j][p], less the six corrections.
    hw = [[a[p][70 + j] for j in range(10)] for p in range(61)]
    vw = [[a[70 + j][p] for j in range(10)] for p in range(60)]
    raw_period = total(hw) + total(vw)
    for ell, d in enumerate(REDUCTIONS):
        vw[5 + 10 * ell][0] -= d
    out["period_cost_before_correction"] = raw_period
    out["period_cost"] = total(hw) + total(vw)
    out["period_cost_is_58_tenths"] = total(hw) + total(vw) == 58 * G // 10
    out["wall_entries_nonnegative"] = min(min(map(min, hw)), min(map(min, vw))) >= 0
    out["deepest_nonzero_horizontal_line"] = max(p for p in range(61) if any(hw[p]))
    out["deepest_nonzero_vertical_start"] = max(p for p in range(60) if any(vw[p]))
    hs = [sum(r) for r in hw] + [0] * 20
    vs = [sum(r) for r in vw] + [0] * 20

    def parallel(i, u, vsum):
        area = G // 10 * min(10, max(0, i + u + 10 - 58))
        return sum(hs[i + 1 : i + 11]) + sum(vsum[i + u : i + u + 10]) + area

    bounds = [parallel(i, u, vs) for i in range(60) for u in (0, 1)]
    out["parallel_tile_least_bound"] = min(bounds)
    out["parallel_tile_bounds_at_G"] = sum(1 for v in bounds if v == G)
    vraw = [sum(a[70 + j][p] for j in range(10)) for p in range(60)] + [0] * 20
    out["surpluses_before_correction"] = [parallel(i, 0, vraw) - G for i in range(0, 60, 10)]
    out["surpluses_are_the_reductions"] = out["surpluses_before_correction"] == list(REDUCTIONS)
    out["line_58_least_density"] = 10 * min(hw[58])
    out["line_58_density_above_G_over_40"] = 10 * min(hw[58]) > G // 40
    out["corner_margin"] = CORNER_TARGET - 2 * sum(REDUCTIONS) + SUPPLEMENT - G
    return out


def main() -> int:
    root = Path(sys.argv[1])
    codes, a = reference_array(root / "FundedData.lean")
    c = [[int(v) for v in row.split()] for row in (root / "refit.txt").read_text().splitlines() if row.strip()]
    assert len(c) == 68 and all(len(r) == 68 for r in c)
    res = {"seeds": len(codes), "accounts": accounts(a, c), "boards": []}
    for spec in sys.argv[2:]:
        wide, high = (int(v) for v in spec.split(","))
        res["boards"].append(board(a, c, wide, high))
    res["all_boards_at_the_claimed_mass"] = all(b["deficit_as_claimed"] and b["line_mass_formula_holds"] for b in res["boards"])
    res["all_boards_refit_dominates"] = all(b["refit_at_least_the_extension_where_an_index_is_from_60"] for b in res["boards"])
    print(json.dumps(res, indent=1, default=str))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
