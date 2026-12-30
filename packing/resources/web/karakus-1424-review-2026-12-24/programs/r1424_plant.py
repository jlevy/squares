"""Planted and synthetic tables for the review of issue 1424.

Written after the source was read. Every output is a `FINITE K M 4294967296` file in the
format of the three tables: K*M/2 rows of K*M/2 cell densities for the lower left
quarter, then K // 2 rows of K*M/2 line densities, all in units of 2^-32.

Modes (TABLE is one of the three tables, unchanged):

  corner TABLE PART OUT      the cells [0, M/PART)^2 of the quarter set to 0 (PART = 1 is
                             the whole corner unit block)
  block TABLE I J PPM OUT    the unit block of cells [I*M, (I+1)*M) x [J*M, (J+1)*M) and
                             its transpose lowered by PPM parts in a million
  line TABLE ROW PERMIL OUT  line row ROW (1 is the line x = 1) lowered by PERMIL in 1000
  asym TABLE OUT             one cell raised by 1000, its transpose left
  negative TABLE OUT         one cell set to -1
  large TABLE OUT            one cell set to 2^35 + 1
  scale TABLE NUM DEN OUT    every cell density times NUM/DEN, rounded down
  bytes TABLE OUT            the same numbers, one more newline at the end
  mesh TABLE OUT             the header's mesh number halved, the data left
  extra TABLE OUT            one more number at the end
  short TABLE OUT            the last number removed
  cut COARSE SIDE FACTOR OUT_COARSE OUT_FINE
                             COARSE (a table of a larger side) cut to SIDE: the first rows
                             and columns of its quarter table and its first line rows;
                             written as it is and with every density repeated FACTOR times
  flat TABLE PERMIL OUT      every cell density PERMIL / 1000, the lines of TABLE: the
                             area part of a square is then a constant, with no jump, and
                             a bound is tested on its line part alone
  pinhole SIDE MESH OUT      every cell density 1 and no line, except single cells of
                             density 0 three units apart: the cells (a, b) of the quarter
                             with a and b in 2 M + 5, 5 M + 5, 8 M + 5
  coarsen TABLE FACTOR OUT   the table at a mesh FACTOR times coarser: each density the
                             least of the FACTOR^2 cells, or FACTOR line pieces, it
                             replaces. Its measure is at most TABLE's on every set, so a
                             checker that accepts it has shown TABLE covers
  level SIDE MESH CELL LINE OUT
                             every cell density CELL / 1000 and every line piece density
                             LINE / 1000: no jump anywhere, in cells or along a line, so
                             the only error terms of a bound that are not zero are its
                             second-order remainders
  stripe SIDE MESH OUT       every cell density 1/2; every line density 2/5 on the pieces
                             whose distance from the wall, in units, lies in [0, 3/2) or
                             [3, 9/2) and so on, and 0 on the others. The two ends of a
                             chord then often lie in different densities, far from a
                             change of density, and the mass on a line is not a convex
                             function of the tilt
  rough SIDE MESH SEED OUT   every density 0 or 2^35, the largest entry the verifier
                             reads: one cell in 16 and one line piece in 64 by a seeded
                             generator, symmetric in the diagonal, so that the mass stays
                             below K^2 and the loader accepts it. It has the largest
                             jumps a table can have and covers nothing

Every mode prints the SHA-256 of what it wrote and its exact mass.
"""

from __future__ import annotations

import hashlib
import random
import sys
from fractions import Fraction
from pathlib import Path

SCALE = 2**32


def read(path: Path) -> tuple[int, int, list[list[int]], list[list[int]]]:
    lines = path.read_text(encoding="ascii").split("\n")
    head = lines[0].split()
    if head[0] != "FINITE" or int(head[3]) != SCALE:
        raise ValueError("header")
    side, mesh = int(head[1]), int(head[2])
    half = mesh // 2 * side
    rows = [[int(t) for t in line.split()] for line in lines[1:] if line.strip()]
    if len(rows) != half + side // 2 or any(len(r) != half for r in rows):
        raise ValueError("shape")
    return side, mesh, rows[:half], rows[half:]


def mass(side: int, mesh: int, cells: list[list[int]], lines: list[list[int]]) -> Fraction:
    area = 4 * sum(sum(row) for row in cells)
    on_lines = 0
    for index in range(1, side):
        on_lines += 4 * sum(lines[min(index, side - index) - 1])
    return Fraction(area, mesh * mesh * SCALE) + Fraction(on_lines, mesh * SCALE)


def write(
    out: Path,
    side: int,
    mesh: int,
    cells: list[list[int]],
    lines: list[list[int]],
    *,
    header_mesh: int | None = None,
    tail: str = "",
    drop_last: bool = False,
) -> None:
    rows = [" ".join(str(v) for v in row) for row in cells + lines]
    if drop_last:
        rows[-1] = rows[-1].rsplit(" ", 1)[0]
    text = f"FINITE {side} {header_mesh or mesh} {SCALE}\n" + "\n".join(rows) + "\n" + tail
    out.write_bytes(text.encode("ascii"))
    digest = hashlib.sha256(text.encode("ascii")).hexdigest()
    total = mass(side, mesh, cells, lines)
    sys.stdout.write(
        f"{out.name} sha256 {digest} mass {total} = {float(total):.9f}, "
        f"k^2 - mass = {float(side * side - total):.9f}\n"
    )


def holes(mesh: int, half: int) -> list[int]:
    return [a for a in range(2 * mesh + 5, half - mesh, 3 * mesh)]


def main(argv: list[str]) -> int:
    mode = argv[1]
    if mode == "pinhole":
        side, mesh, out = int(argv[2]), int(argv[3]), Path(argv[4])
        half = mesh // 2 * side
        cells = [[SCALE] * half for _ in range(half)]
        for i in holes(mesh, half):
            for j in holes(mesh, half):
                cells[i][j] = 0
        write(out, side, mesh, cells, [[0] * half for _ in range(side // 2)])
        return 0
    if mode == "level":
        side, mesh, out = int(argv[2]), int(argv[3]), Path(argv[6])
        half = mesh // 2 * side
        cell, line = SCALE * int(argv[4]) // 1000, SCALE * int(argv[5]) // 1000
        write(out, side, mesh, [[cell] * half] * half, [[line] * half] * (side // 2))
        return 0
    if mode == "stripe":
        side, mesh, out = int(argv[2]), int(argv[3]), Path(argv[4])
        half = mesh // 2 * side
        row = [SCALE * 2 // 5 if (2 * j // (3 * mesh)) % 2 == 0 else 0 for j in range(half)]
        write(out, side, mesh, [[SCALE // 2] * half] * half, [row] * (side // 2))
        return 0
    if mode == "rough":
        side, mesh, seed, out = int(argv[2]), int(argv[3]), int(argv[4]), Path(argv[5])
        half = mesh // 2 * side
        rng = random.Random(seed)
        cells = [[0] * half for _ in range(half)]
        for i in range(half):
            for j in range(i + 1):
                cells[i][j] = cells[j][i] = 2**35 if rng.randrange(16) == 0 else 0
        lines = [
            [2**35 if rng.randrange(64) == 0 else 0 for _ in range(half)]
            for _ in range(side // 2)
        ]
        write(out, side, mesh, cells, lines)
        return 0
    if mode == "cut":
        _side, mesh, cells, lines = read(Path(argv[2]))
        side, factor = int(argv[3]), int(argv[4])
        half = mesh // 2 * side
        cut_cells = [row[:half] for row in cells[:half]]
        cut_lines = [row[:half] for row in lines[: side // 2]]
        write(Path(argv[5]), side, mesh, cut_cells, cut_lines)
        fine_cells = [
            [v for v in row for _ in range(factor)] for row in cut_cells for _ in range(factor)
        ]
        fine_lines = [[v for v in row for _ in range(factor)] for row in cut_lines]
        write(Path(argv[6]), side, mesh * factor, fine_cells, fine_lines)
        return 0
    side, mesh, cells, lines = read(Path(argv[2]))
    out = Path(argv[-1])
    if mode == "corner":
        width = mesh // int(argv[3])
        for i in range(width):
            for j in range(width):
                cells[i][j] = 0
        write(out, side, mesh, cells, lines)
    elif mode == "block":
        bi, bj, ppm = int(argv[3]), int(argv[4]), int(argv[5])
        before = [row[:] for row in cells]
        for i in range(bi * mesh, (bi + 1) * mesh):
            for j in range(bj * mesh, (bj + 1) * mesh):
                cells[i][j] = cells[j][i] = before[i][j] * (1000000 - ppm) // 1000000
        write(out, side, mesh, cells, lines)
    elif mode == "line":
        row, permil = int(argv[3]), int(argv[4])
        lines[row - 1] = [v * (1000 - permil) // 1000 for v in lines[row - 1]]
        write(out, side, mesh, cells, lines)
    elif mode == "asym":
        cells[7][3] += 1000
        write(out, side, mesh, cells, lines)
    elif mode == "negative":
        cells[7][7] = -1
        write(out, side, mesh, cells, lines)
    elif mode == "large":
        cells[7][7] = 2**35 + 1
        write(out, side, mesh, cells, lines)
    elif mode == "scale":
        num, den = int(argv[3]), int(argv[4])
        write(out, side, mesh, [[v * num // den for v in row] for row in cells], lines)
    elif mode == "bytes":
        write(out, side, mesh, cells, lines, tail="\n")
    elif mode == "mesh":
        write(out, side, mesh, cells, lines, header_mesh=mesh // 2)
    elif mode == "extra":
        write(out, side, mesh, cells, lines, tail="7\n")
    elif mode == "short":
        write(out, side, mesh, cells, lines, drop_last=True)
    elif mode == "coarsen":
        f = int(argv[3])
        coarse = len(cells) // f
        low_cells = [
            [
                min(cells[f * i + a][f * j + b] for a in range(f) for b in range(f))
                for j in range(coarse)
            ]
            for i in range(coarse)
        ]
        low_lines = [[min(row[f * j : f * j + f]) for j in range(coarse)] for row in lines]
        write(out, side, mesh // f, low_cells, low_lines)
    elif mode == "flat":
        level = SCALE * int(argv[3]) // 1000
        write(out, side, mesh, [[level] * len(row) for row in cells], lines)
    else:
        raise ValueError(mode)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
