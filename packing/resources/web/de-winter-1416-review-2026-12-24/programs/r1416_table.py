"""The table of issue 1416 read as data: shape, range, symmetry, exact mass, and its
relation to another table in the same format.

Written before any program of the folder s476_proof was opened. It shares no code with
the checker; the format is the one the 1399 and 1405 lanes established for a `FINITE`
file (docstring of r1399_measure.py, class Measure of r1405_spot.py): a header
`FINITE K 12 2^32`, then 6K rows of 6K cell densities for the lower left quarter, then
K // 2 rows of 6K line densities, row r for the lines x = r + 1 and x = K - r - 1 and for
the same lines in y. A density d stands for d / 2^32; a cell is 1/12 by 1/12.

The mass is added here in whole units of U = 1 / (144 * 2^32): a cell of density d has
mass d, and one cell length of a line of density d has mass 12 d. Each quarter cell has
four images. A line row has two images along the line; it serves the lines I and K - I,
which are one line when 2 I = K, and each of those both as x = I and as y = I.

Usage:
  r1416_table.py shape CERT
  r1416_table.py crop BIG SIDE OUT      the first 6*SIDE rows and columns of BIG's quarter
                                        table and the first 6*SIDE entries of its first
                                        SIDE // 2 line rows, as a FINITE file of side SIDE
  r1416_table.py relate CERT OTHER      CERT against the crop of OTHER to CERT's side, or
                                        against OTHER itself when the sides are equal
"""

from __future__ import annotations

import hashlib
import json
import sys
from fractions import Fraction
from pathlib import Path

SCALE = 2**32
UNIT = 144 * SCALE
LIMIT = 2**35


def read(path: Path) -> tuple[int, list[list[int]], list[list[int]], dict[str, object]]:
    data = path.read_bytes()
    text = data.decode("ascii")
    rows_text = text.split("\n")
    head = rows_text[0].split()
    if head[0] != "FINITE" or head[2:] != ["12", str(SCALE)]:
        raise ValueError("header")
    side = int(head[1])
    half = 6 * side
    rows = [[int(t) for t in line.split()] for line in rows_text[1:] if line.strip()]
    facts: dict[str, object] = {
        "sha256": hashlib.sha256(data).hexdigest(),
        "bytes": len(data),
        "header": rows_text[0],
        "side": side,
        "rows": len(rows),
        "rows_expected": half + side // 2,
        "every_row_has_6K_entries": all(len(r) == half for r in rows),
        "ends_with_one_newline": text.endswith("\n") and not text.endswith("\n\n"),
        "characters_other_than_digits_space_newline_after_header": sorted(
            set("".join(rows_text[1:])) - set("0123456789 ")
        ),
    }
    if len(rows) != half + side // 2 or not facts["every_row_has_6K_entries"]:
        raise ValueError(f"shape: {facts}")
    return side, rows[:half], rows[half:], facts


def mass_units(side: int, cells: list[list[int]], lines: list[list[int]]) -> int:
    area = 4 * sum(sum(r) for r in cells)
    on_lines = 0
    for index in range(1, side):
        row = lines[min(index, side - index) - 1]
        on_lines += 2 * 12 * 2 * sum(row)  # x = index and y = index; two halves of the line
    return area + on_lines


def shape(path: Path) -> dict[str, object]:
    side, cells, lines, facts = read(path)
    half = 6 * side
    flat_cells = [v for r in cells for v in r]
    flat_lines = [v for r in lines for v in r]
    mass = mass_units(side, cells, lines)
    total = Fraction(mass, UNIT)
    deficit = side * side - total
    c = (deficit.numerator - 1) // deficit.denominator if deficit > 0 else None
    asymmetric = sum(1 for i in range(half) for j in range(i) if cells[i][j] != cells[j][i])
    facts.update(
        {
            "cell_entries": len(flat_cells),
            "line_entries": len(flat_lines),
            "least_cell": min(flat_cells),
            "largest_cell": max(flat_cells),
            "largest_cell_as_density": max(flat_cells) / SCALE,
            "least_line": min(flat_lines),
            "largest_line": max(flat_lines),
            "largest_line_as_density": max(flat_lines) / SCALE,
            "zero_cells": flat_cells.count(0),
            "zero_line_entries": flat_lines.count(0),
            "every_entry_from_0_to_2_pow_35": all(
                0 <= v <= LIMIT for v in flat_cells + flat_lines
            ),
            "cell_pairs_not_symmetric_in_the_diagonal": asymmetric,
            "mass_in_units_of_1_over_144_2_pow_32": mass,
            "mass": str(total),
            "mass_decimal": f"{mass // UNIT}.{(mass % UNIT) * 10**15 // UNIT:015d}",
            "area_part": str(Fraction(4 * sum(flat_cells), UNIT)),
            "line_part": str(total - Fraction(4 * sum(flat_cells), UNIT)),
            "K2_minus_8_less_mass": str(side * side - 8 - total),
            "K2_minus_8_less_mass_float": float(side * side - 8 - total),
            "K2_less_mass": str(deficit),
            "K2_less_mass_float": float(deficit),
            "largest_c_with_mass_below_K2_minus_c": c,
            "count_proved_about": None if c is None else side * side - c,
        }
    )
    return facts


def crop(big: Path, side: int, target: Path) -> dict[str, object]:
    big_side, cells, lines, _ = read(big)
    if side > big_side:
        raise ValueError("side")
    half = 6 * side
    rows = [r[:half] for r in cells[:half]] + [r[:half] for r in lines[: side // 2]]
    text = f"FINITE {side} 12 {SCALE}\n" + "".join(" ".join(map(str, r)) + "\n" for r in rows)
    target.write_text(text, encoding="ascii")
    return {
        "from_side": big_side,
        "side": side,
        "sha256": hashlib.sha256(text.encode("ascii")).hexdigest(),
    }


def relate(path: Path, other: Path) -> dict[str, object]:
    side, cells, lines, facts = read(path)
    other_side, other_cells, other_lines, other_facts = read(other)
    half = 6 * side
    bands: dict[int, list[int]] = {}
    equal = 0
    equal_nonzero = 0  # added after the freeze: most equal cells are zero in both tables
    largest = 0
    total_abs = 0
    for i in range(half):
        for j in range(half):
            d = cells[i][j] - other_cells[i][j]
            band = bands.setdefault(max(i, j) // 12, [0, 0])
            band[1] += 1
            if d == 0:
                equal += 1
                band[0] += 1
                equal_nonzero += cells[i][j] != 0
            largest = max(largest, abs(d))
            total_abs += abs(d)
    line_rows = []
    for r in range(side // 2):
        same = sum(1 for p in range(half) if lines[r][p] == other_lines[r][p])
        line_rows.append(
            {
                "line": r + 1,
                "equal": same,
                "of": half,
                "largest_difference_as_density": max(
                    abs(lines[r][p] - other_lines[r][p]) for p in range(half)
                )
                / SCALE,
            }
        )
    return {
        "table": facts["sha256"],
        "side": side,
        "other": other_facts["sha256"],
        "other_side": other_side,
        "cells": half * half,
        "cells_equal": equal,
        "cells_equal_and_not_zero": equal_nonzero,
        "largest_cell_difference_as_density": largest / SCALE,
        "mean_cell_difference_as_density": total_abs / (half * half) / SCALE,
        "cells_equal_by_unit_block_distance_from_the_corner": {
            str(b): {"equal": v[0], "of": v[1]} for b, v in sorted(bands.items())
        },
        "line_rows": line_rows,
    }


def main(argv: list[str]) -> int:
    mode = argv[1]
    if mode == "shape":
        out = shape(Path(argv[2]))
    elif mode == "crop":
        out = crop(Path(argv[2]), int(argv[3]), Path(argv[4]))
    elif mode == "relate":
        out = relate(Path(argv[2]), Path(argv[3]))
    else:
        raise ValueError(mode)
    sys.stdout.write(json.dumps(out, indent=1) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
