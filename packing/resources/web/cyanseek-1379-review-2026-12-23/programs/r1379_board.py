#!/usr/bin/env python3
"""Aggregate data of Vachharajani's periodic board on side k, in exact arithmetic.

Written by lane-r1379 before any file of cyanseek/square-contraction-bounds was opened.
It reads one input, `incumbent.board.json` of pj-mathematician/square-packing-proofs at
e544dcb0 (the board T-443 pins), refuses any other bytes, and rebuilds the measure on
[0, k]^2 for the sides asked for. From it come the quantities Joost de Winter's note
(Sections 2 and 6, the input of T-458) uses as constants:

    A      the integral of the area density
    V      the sum of absolute jumps of the density across internal unit edges
    S      the integral of the density down one central column
    G0     the sum over retained rows of the least line density on the middle strip
    J      the sum over retained rows of the integral of the windowed minimum w*
    sigma  k^2 minus the total mass

The side-23 board is decoded by `load_board_independent` of the 1331 packet's
`cleanroom_1331.py`, loaded in place by path after its digest is checked. The extension
to side k is this program's: the unit band (11, 12] of each axis is repeated k - 23
times. A second reading of the same extension (the 1331 decoding rule applied with the
side as a parameter) must agree with it entry by entry.

    python3 -I r1379_board.py BOARD.json CLEANROOM_1331.py OUT.json [--sides 29 30 ...]

Exit status 0 when every check passed.
"""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import sys
from fractions import Fraction
from pathlib import Path
from typing import Any

F = Fraction

BOARD_SHA256 = "923dac7316257cad3248797fb6646a9b252202c57d8a1011e7e0d46c343fc3e8"
LOADER_SHA256 = "b94dc6e0ef48cfa8cb27f64b39dc5c432fb9900da4248c2d1daafe4014c55082"

SIGMA = F(2197817169088645079, 312500000000000000)

# The note's stated values (Sections 2 and 6), with r = k - 31.
NOTE_A31 = F(1819128491899484409, 6250000000000000)
NOTE_A_SLOPE = F("34.287901684")
NOTE_V31 = F(428685403287138747, 6250000000000000)
NOTE_V_SLOPE = F("3.999999948")
NOTE_S_OFFSET = F("13.856049158")
NOTE_G0 = F("1.175961869")
# The 1352 review's exact value of the line integral at k = 29.
REVIEW_J29 = F(1213506207533991391, 39062500000000000)
WINDOW = 15


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load_side23(board: Path, loader: Path) -> tuple[int, list[list[int]], list[list[int]], Any]:
    if sha256(board) != BOARD_SHA256:
        raise SystemExit(f"board digest differs: {sha256(board)}")
    if sha256(loader) != LOADER_SHA256:
        raise SystemExit(f"loader digest differs: {sha256(loader)}")
    spec = importlib.util.spec_from_file_location("cleanroom_1331", loader)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    unit, pixels, rails, doc = module.load_board_independent(board)
    return unit, pixels, rails, doc


def cell_map(i: int, k: int) -> int:
    """Unit cell i of side k as a cell of side 23: the band (11, 12] repeats."""
    if i <= 10:
        return i
    if i <= k - 12:
        return 11
    return i - (k - 23)


def line_map(r: int, k: int) -> int:
    """Line r/10 of side k as a line of side 23: lines 111..120 repeat."""
    if r <= 110:
        return r
    if r <= 10 * k - 110:
        return 111 + (r - 111) % 10
    return r - 10 * (k - 23)


def segment_map(c: int, k: int) -> int:
    """Tenth segment c of side k as a segment of side 23: segments 110..119 repeat."""
    if c < 110:
        return c
    if c < 10 * k - 110:
        return 110 + (c - 110) % 10
    return c - 10 * (k - 23)


def extend(
    pixels: list[list[int]], rails: list[list[int]], k: int
) -> tuple[list[list[int]], list[list[int]]]:
    pk = [[pixels[cell_map(y, k)][cell_map(x, k)] for x in range(k)] for y in range(k)]
    hk = [
        [rails[line_map(r, k)][segment_map(c, k)] for c in range(10 * k)]
        for r in range(10 * k + 1)
    ]
    return pk, hk


def rule_board(doc: Any, unit: int, k: int) -> tuple[list[list[int]], list[list[int]]]:
    """The 1331 decoding rule with the side as a parameter (second reading)."""
    scale = unit // int(doc["corner_unit"])
    wall = doc["wall"]
    pix_extra: dict[tuple[int, int], int] = {}
    for r, c, v in doc["repairs"]:
        pix_extra[(r, c)] = pix_extra.get((r, c), 0) + int(v)
        if r != c:
            pix_extra[(c, r)] = pix_extra.get((c, r), 0) + int(v)
    rail_extra: dict[tuple[int, int], int] = {}
    for r, c, v in doc.get("line_additions", []):
        rail_extra[(r, c)] = rail_extra.get((r, c), 0) + int(v)
    pk = [[0] * k for _ in range(k)]
    for y in range(k):
        for x in range(k):
            ry, rx = min(y, k - 1 - y), min(x, k - 1 - x)
            lo, hi = min(ry, rx), max(ry, rx)
            if hi < 10:
                val = int(doc["corner_pixels"][lo][hi]) * scale + pix_extra.get((lo, hi), 0)
            elif lo < 10:
                val = int(wall["area"][lo])
            else:
                val = unit // 100
            pk[y][x] = val
    hk = [[0] * (10 * k) for _ in range(10 * k + 1)]
    for r in range(10 * k + 1):
        for c in range(10 * k):
            nr, ac = min(r, 10 * k - r), min(c, 10 * k - 1 - c)
            if nr < 100 and ac < 100:
                val = int(doc["corner_segments"][nr][ac]) * scale + rail_extra.get((nr, ac), 0)
            elif nr <= 100 and ac >= 100:
                ph = min(ac % 10, 9 - ac % 10)
                val = 50 * int(wall["horizontal"][nr][ph])
            elif ac < 100:
                ph = min(nr % 10, (-nr) % 10)
                val = (100 if ph in (0, 5) else 50) * int(wall["transverse"][ac][ph])
            else:
                val = 0
            hk[r][c] = val
    return pk, hk


def aggregates(unit: int, pk: list[list[int]], hk: list[list[int]], k: int) -> dict[str, F]:
    area = F(100 * sum(map(sum, pk)), unit)
    jumps = 0
    for y in range(k):
        for x in range(k):
            if x + 1 < k:
                jumps += abs(pk[y][x] - pk[y][x + 1])
            if y + 1 < k:
                jumps += abs(pk[y][x] - pk[y + 1][x])
    columns = {sum(pk[y][x] for y in range(k)) for x in range(10, k - 10)}
    assert len(columns) == 1, "central columns differ"
    column = F(100 * columns.pop(), unit)
    line_mass = F(sum(map(sum, hk)), unit)  # horizontal lines; vertical lines are equal
    retained = [r for r in range(10 * k + 1) if r <= 100 or r >= 10 * k - 100]
    g0 = F(0)
    j_sum = F(0)
    for r in retained:
        row = hk[r]
        g0 += F(10 * min(row[100 : 10 * k - 100]), unit)
        for j in range(10 * k):
            window = row[max(0, j - WINDOW) : min(10 * k, j + WINDOW + 1)]
            j_sum += F(min(window), unit)
    return {
        "A": area,
        "V": F(100 * jumps, unit),
        "S": column,
        "G0": g0,
        "J": j_sum,
        "line_mass_both_directions": 2 * line_mass,
        "sigma": k * k - area - 2 * line_mass,
        "retained_rows": F(len(retained)),
    }


def symmetric(pk: list[list[int]], hk: list[list[int]], k: int) -> bool:
    """Nonnegative, and invariant under the two reflections and the transposition."""
    ok = all(v >= 0 for row in pk for v in row) and all(v >= 0 for row in hk for v in row)
    for y in range(k):
        for x in range(k):
            ok = ok and pk[y][x] == pk[x][y] == pk[k - 1 - y][x] == pk[y][k - 1 - x]
    for r in range(10 * k + 1):
        for c in range(10 * k):
            ok = ok and hk[r][c] == hk[10 * k - r][c] == hk[r][10 * k - 1 - c]
    return ok


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("board", type=Path)
    parser.add_argument("loader", type=Path)
    parser.add_argument("out", type=Path)
    parser.add_argument("--sides", type=int, nargs="+", default=[29, 30, 31, 32, 33, 34])
    args = parser.parse_args()

    unit, pixels, rails, doc = load_side23(args.board, args.loader)
    checks: dict[str, bool] = {}
    rows: dict[str, dict[str, str]] = {}
    checks["board_states_sigma"] = F(doc["saving"]) == SIGMA
    base = aggregates(unit, *extend(pixels, rails, 23), 23)
    checks["side_23_mass_is_529_minus_sigma"] = base["sigma"] == SIGMA
    j29: F | None = None
    for k in args.sides:
        if k < 29:
            raise SystemExit("the note's line data need k >= 29")
        pk, hk = extend(pixels, rails, k)
        checks[f"k{k}_two_readings_agree"] = (pk, hk) == rule_board(doc, unit, k)
        checks[f"k{k}_nonnegative_and_symmetric"] = symmetric(pk, hk, k)
        agg = aggregates(unit, pk, hk, k)
        r = k - 31
        checks[f"k{k}_A_is_note"] = agg["A"] == NOTE_A31 + NOTE_A_SLOPE * r + r * r
        checks[f"k{k}_V_is_note"] = agg["V"] == NOTE_V31 + NOTE_V_SLOPE * r
        checks[f"k{k}_S_is_note"] = agg["S"] == k - NOTE_S_OFFSET
        checks[f"k{k}_G0_is_note"] = agg["G0"] == NOTE_G0
        checks[f"k{k}_mass_is_k2_minus_sigma"] = agg["sigma"] == SIGMA
        # Control N9: a sigma one unit in the 18th place away is refused.
        checks[f"k{k}_control_N9_other_sigma_refused"] = agg["sigma"] != SIGMA + F(1, 10**18)
        if j29 is None and k == 29:
            j29 = agg["J"]
            checks["k29_J_is_review_value"] = agg["J"] == REVIEW_J29
            checks["k29_J_exceeds_31.06575"] = agg["J"] > F("31.06575")
        if j29 is not None:
            checks[f"k{k}_J_is_J29_plus_G0_steps"] = agg["J"] == j29 + (k - 29) * NOTE_G0
        rows[str(k)] = {name: str(value) for name, value in agg.items()}
        rows[str(k)]["J_minus_31.06575_minus_steps"] = str(
            agg["J"] - F("31.06575") - (k - 29) * NOTE_G0
        )

    receipt = {
        "program": "r1379_board.py",
        "board_sha256": BOARD_SHA256,
        "loader_sha256": LOADER_SHA256,
        "sigma": str(SIGMA),
        "window": WINDOW,
        "sides": args.sides,
        "aggregates": rows,
        "checks": checks,
        "all_passed": all(checks.values()),
    }
    args.out.write_text(json.dumps(receipt, indent=2) + "\n")
    failed = [name for name, ok in checks.items() if not ok]
    print(f"{len(checks) - len(failed)} of {len(checks)} checks passed", file=sys.stderr)
    for name in failed:
        print(f"FAILED {name}", file=sys.stderr)
    return 0 if not failed else 1


if __name__ == "__main__":
    sys.exit(main())
