"""Clean-room table checks for the review of issue 1424: shape, exact mass, every upright
square, and the exact measure of unit squares at points.

Written before PROOF.md, the C code, verify.py and the Lean file of the source were
opened, from the three tables as data and from the 1405 packet's evaluator
(../tessera-1405-review-2026-12-24/programs/r1405_spot.py). The format is that program's
with one change: the third word of the header, 12 there, is the mesh number M here (24
for sides 20 and 21, 48 for side 19), and every 12, 6 and 144 of that program is M, M/2
and M*M. So a table has a quarter of (M/2 * K) by (M/2 * K) cell densities and K // 2
rows of M/2 * K line densities, all in units of 2^-32.

What is changed from r1405_spot.py, in full:

1. the mesh number is read from the header;
2. `measure` adds whole cells by a prefix sum and clips only the cells the boundary
   meets (a cell whose four corners are in the convex polygon is inside it); the clipping
   code is that program's, unchanged;
3. the adversarial squares are placed on the mesh of the table, and a family of nearly
   upright squares is added;
4. modes `shape`, `upright`, `relate` and `poses` are new.

`same` runs this evaluator and the unchanged r1405_spot.py on one table of mesh 12 and
compares every value, which is the test that change 2 changed nothing.

Modes:
  shape TABLE                     header, shape, range, symmetry, exact mass
  upright TABLE                   every upright square: all one-sided limits on the mesh
  spot TABLE SEED OUT             adversarial, nearly upright and random squares, exactly
  same TABLE12 R1405_SPOT.py SEED the two evaluators on a table of mesh 12
  relate TABLE COARSE             TABLE against a table of a larger side and a coarser
                                  mesh, cut to the side and refined
"""

from __future__ import annotations

import hashlib
import importlib.util
import json
import random
import sys
import time
from fractions import Fraction
from pathlib import Path

SCALE = 2**32
Point = tuple[Fraction, Fraction]


class Measure:
    def __init__(self, path: Path) -> None:
        data = path.read_bytes()
        self.sha256 = hashlib.sha256(data).hexdigest()
        lines = data.decode("ascii").split("\n")
        head = lines[0].split()
        if len(head) != 4 or head[0] != "FINITE" or int(head[3]) != SCALE:
            raise ValueError("header")
        self.header = lines[0]
        self.side = int(head[1])
        self.mesh = int(head[2])
        if self.mesh % 2:
            raise ValueError("odd mesh")
        self.half = self.mesh // 2 * self.side
        self.n = self.mesh * self.side
        rows = [[int(t) for t in line.split()] for line in lines[1:] if line.strip()]
        self.line_rows = len(rows) - self.half
        if self.line_rows != self.side // 2 or any(len(r) != self.half for r in rows):
            raise ValueError("shape")
        self.cells = rows[: self.half]
        self.lines = rows[self.half :]
        self._column: list[list[int]] | None = None

    def fold(self, i: int) -> int:
        return i if i < self.half else self.n - 1 - i

    def cell(self, i: int, j: int) -> int:
        return self.cells[self.fold(i)][self.fold(j)]

    def line(self, index: int, piece: int) -> int:
        """Density of the line x = index (or y = index) on its piece number `piece`."""
        return self.lines[min(index, self.side - index) - 1][self.fold(piece)]

    def diagonal_symmetric(self) -> bool:
        return all(
            self.cells[i][j] == self.cells[j][i] for i in range(self.half) for j in range(i)
        )

    def total_units(self) -> tuple[int, int]:
        """Area in units of 1/(M*M*SCALE) and line mass in units of 1/(M*SCALE)."""
        area = 4 * sum(sum(row) for row in self.cells)
        on_lines = 0
        for index in range(1, self.side):
            row = self.lines[min(index, self.side - index) - 1]
            on_lines += 2 * sum(row)
        return area, 2 * on_lines

    def total(self) -> Fraction:
        area, on_lines = self.total_units()
        m = self.mesh
        return Fraction(area, m * m * SCALE) + Fraction(on_lines, m * SCALE)

    def column(self) -> list[list[int]]:
        """column()[i][j] is the sum of cell(i, 0..j-1)."""
        if self._column is None:
            out = []
            for i in range(self.n):
                acc = [0]
                for j in range(self.n):
                    acc.append(acc[-1] + self.cell(i, j))
                out.append(acc)
            self._column = out
        return self._column

    def measure(self, poly: list[Point]) -> Fraction:
        """Measure of the closed convex polygon `poly`, vertices in cell units."""
        m = self.mesh
        column = self.column()
        area = Fraction(0)
        lo = min(p[0] for p in poly)
        hi = max(p[0] for p in poly)
        for i in range(lo.__floor__(), hi.__ceil__()):
            strip = clip(
                clip(poly, 0, Fraction(i), above=True), 0, Fraction(i + 1), above=False
            )
            if len(strip) < 3:
                continue
            bottom = min(p[1] for p in strip)
            top = max(p[1] for p in strip)
            first, last = bottom.__floor__(), top.__ceil__()
            # Whole cells: those between the chords the polygon has on both sides of the
            # strip. A cell with its four corners in a convex set is inside it.
            left = chord(poly, 0, Fraction(i))
            right = chord(poly, 0, Fraction(i + 1))
            full_from, full_to = first, first
            if left and right:
                a = max(min(left), min(right)).__ceil__()
                b = min(max(left), max(right)).__floor__()
                if b > a:
                    full_from, full_to = a, b
                    area += column[i][b] - column[i][a]
            for j in range(first, last):
                if full_from <= j < full_to:
                    continue
                piece = clip(
                    clip(strip, 1, Fraction(j), above=True), 1, Fraction(j + 1), above=False
                )
                if len(piece) >= 3:
                    area += self.cell(i, j) * shoelace(piece)
        on_lines = Fraction(0)
        for axis in (0, 1):
            lo = min(p[axis] for p in poly)
            hi = max(p[axis] for p in poly)
            for index in range(1, self.side):
                at = Fraction(m * index)
                if at < lo or at > hi:
                    continue
                ends = chord(poly, axis, at)
                a, b = min(ends), max(ends)
                for piece in range(a.__floor__(), b.__ceil__()):
                    overlap = min(b, Fraction(piece + 1)) - max(a, Fraction(piece))
                    if overlap > 0:
                        on_lines += self.line(index, piece) * overlap
        return area / (m * m * SCALE) + on_lines / (m * SCALE)


def clip(poly: list[Point], axis: int, bound: Fraction, *, above: bool) -> list[Point]:
    out: list[Point] = []
    count = len(poly)
    for k in range(count):
        p, q = poly[k], poly[(k + 1) % count]
        dp = p[axis] - bound if above else bound - p[axis]
        dq = q[axis] - bound if above else bound - q[axis]
        if dp >= 0:
            out.append(p)
        if (dp > 0 and dq < 0) or (dp < 0 and dq > 0):
            t = dp / (dp - dq)
            out.append((p[0] + t * (q[0] - p[0]), p[1] + t * (q[1] - p[1])))
    return out


def shoelace(poly: list[Point]) -> Fraction:
    total = Fraction(0)
    count = len(poly)
    for k in range(count):
        p, q = poly[k], poly[(k + 1) % count]
        total += p[0] * q[1] - q[0] * p[1]
    return abs(total) / 2


def chord(poly: list[Point], axis: int, at: Fraction) -> list[Fraction]:
    """The other coordinate of every point of the boundary of `poly` on the line."""
    other = 1 - axis
    out: list[Fraction] = []
    count = len(poly)
    for k in range(count):
        p, q = poly[k], poly[(k + 1) % count]
        dp, dq = p[axis] - at, q[axis] - at
        if dp == 0:
            out.append(p[other])
        if (dp > 0 and dq < 0) or (dp < 0 and dq > 0):
            out.append(p[other] + dp / (dp - dq) * (q[other] - p[other]))
    return out


def square(mesh: int, x0: Fraction, y0: Fraction, u: Fraction) -> tuple[list[Point], Fraction]:
    """Vertices in cell units of the unit square whose bounding box has its lower left
    corner at (x0, y0) and whose tilt has half-angle tangent u; and sine plus cosine."""
    sine = 2 * u / (1 + u * u)
    cosine = (1 - u * u) / (1 + u * u)
    if sine * sine + cosine * cosine != 1 or sine < 0 or cosine <= 0:
        raise ValueError("tilt")
    poly = [
        (mesh * x0, mesh * (y0 + cosine)),
        (mesh * (x0 + sine), mesh * y0),
        (mesh * (x0 + sine + cosine), mesh * (y0 + sine)),
        (mesh * (x0 + cosine), mesh * (y0 + sine + cosine)),
    ]
    return poly, sine + cosine


Pose = tuple[str, Fraction, Fraction, Fraction]

# Convergents of tan(22.5 degrees) = sqrt(2) - 1, so that the tilt is within 1e-5 of 45.
NEAR_45 = [Fraction(12, 29), Fraction(29, 70), Fraction(70, 169), Fraction(169, 408)]
TILTS = [
    Fraction(0),
    Fraction(1, 2**20),
    Fraction(1, 1000),
    Fraction(1, 64),
    Fraction(1, 16),
    Fraction(1, 8),
    Fraction(1, 4),
    Fraction(1, 3),
    *NEAR_45,
    Fraction(1, 2),
    Fraction(2, 3),
    Fraction(9, 10),
]
TINY = Fraction(1, 2**30)
UPRIGHT_TILTS = [Fraction(1, 2**j) for j in (4, 8, 12, 16, 20, 30, 40)]


def adversarial(side: int, mesh: int) -> list[Pose]:
    half = side // 2
    cell = Fraction(1, mesh)
    steps = (Fraction(0), TINY, Fraction(1, 1000))
    parts = (Fraction(0), cell / 2, cell - TINY, Fraction(1, 2))
    wall_tilts = (Fraction(0), Fraction(1, 2**20), Fraction(1, 64), Fraction(1, 8))
    small_tilts = (Fraction(1, 2**16), Fraction(1, 2**10), Fraction(1, 64))
    shifts_x = (-TINY, Fraction(0), TINY)
    shifts_y = (-TINY, Fraction(0), TINY, Fraction(1, 2))
    poses: list[Pose] = [("corner", step, step, u) for u in TILTS for step in steps]
    poses.extend(
        ("wall", i + part, Fraction(0), u)
        for i in range(half + 1)
        for part in parts
        for u in wall_tilts
    )
    poses.extend(
        ("rail-upright", index + dx, j + dy, Fraction(0))
        for index in range(1, half + 1)
        for j in (0, 1, 2, 5, half)
        for dx in shifts_x
        for dy in shifts_y
        if j + dy >= 0
    )
    poses.extend(
        ("rail-vertex", index - 2 * u / (1 + u * u), Fraction(j), u)
        for index in range(1, half + 1)
        for j in (1, 2, 5, half)
        for u in small_tilts
    )
    poses.extend(
        ("near-45", Fraction(a, 2), Fraction(b, 2), NEAR_45[(a + b) % 4])
        for a in range(side + 1)
        for b in range(a + 1)
    )
    return poses


def nearly_upright(side: int, mesh: int, seed: int) -> list[Pose]:
    """Small tilts, which issue 1424 singles out. Three families: the bounding box on a
    point of the mesh and just off it; the left vertex on an integer line, just short of
    it and just past it, with the bottom vertex on, short of and past another; and the
    corner of the board."""
    rng = random.Random(seed + 1)
    half = side // 2
    cell = Fraction(1, mesh)
    poses: list[Pose] = []
    for u in UPRIGHT_TILTS:
        sine = 2 * u / (1 + u * u)
        cosine = (1 - u * u) / (1 + u * u)
        for _ in range(40):
            a = rng.randrange(half * mesh + 1)
            b = rng.randrange(half * mesh + 1)
            for dx, dy in ((0, 0), (TINY, TINY), (-TINY, TINY), (TINY, -TINY)):
                poses.append(("upright-mesh", a * cell + dx, b * cell + dy, u))
        # Left vertex A1 = (x0, y0 + cos); bottom vertex A2 = (x0 + sin, y0).
        poses.extend(
            ("upright-rail", index + dx, j + dy, u)
            for index in (1, 2, 3, half - 1, half)
            for j in (1, 2, half)
            for dx in (Fraction(0), TINY, -TINY, -sine / 2, -sine)
            for dy in (Fraction(0), TINY, -TINY, -cosine + 1)
        )
        for step in (Fraction(0), TINY, cell, 1 - sine, Fraction(1)):
            poses.append(("upright-corner", step, Fraction(0), u))
            poses.append(("upright-corner", step, step, u))
            poses.append(("upright-corner", Fraction(0), step, u))
    return poses


def random_poses(side: int, seed: int, count: int, wall: int, small: int) -> list[Pose]:
    rng = random.Random(seed)
    grid = 2**40
    poses: list[Pose] = []
    while len(poses) < count + wall + small:
        u = Fraction(rng.randrange(grid), grid)
        kind = "random"
        if len(poses) >= count + wall:
            kind = "random-small-tilt"
            u = u / 2 ** rng.randrange(3, 30)
        elif len(poses) >= count:
            kind = "random-wall"
        width = 2 * u / (1 + u * u) + (1 - u * u) / (1 + u * u)
        x0 = Fraction(rng.randrange(side * grid), grid)
        y0 = Fraction(rng.randrange((1 if kind == "random-wall" else side) * grid), grid)
        if x0 + width <= side and y0 + width <= side:
            poses.append((kind, x0, y0, u))
    return poses


def run_shape(m: Measure) -> dict[str, object]:
    area, on_lines = m.total_units()
    mesh = m.mesh
    mass = m.total()
    k = m.side
    flat = [v for row in m.cells for v in row]
    flat_lines = [v for row in m.lines for v in row]
    # Can the table be written at half the mesh number without changing a density?
    coarse_cells = all(
        m.cells[i][j] == m.cells[i ^ 1][j] == m.cells[i][j ^ 1] == m.cells[i ^ 1][j ^ 1]
        for i in range(0, m.half, 2)
        for j in range(0, m.half, 2)
    )
    coarse_lines = all(row[j] == row[j + 1] for row in m.lines for j in range(0, m.half, 2))
    blocks = sum(
        1
        for i in range(0, m.half, 2)
        for j in range(0, m.half, 2)
        if not (
            m.cells[i][j] == m.cells[i + 1][j] == m.cells[i][j + 1] == m.cells[i + 1][j + 1]
        )
    )
    target = k * k - 8
    return {
        "sha256": m.sha256,
        "header": m.header,
        "side": k,
        "mesh": mesh,
        "table": [m.half, m.half],
        "line_rows": m.line_rows,
        "entries_min_max": [min(flat + flat_lines), max(flat + flat_lines)],
        "cell_density_max": max(flat) / SCALE,
        "line_density_max": max(flat_lines) / SCALE,
        "cells_zero": sum(1 for v in flat if v == 0),
        "cells": len(flat),
        "line_entries_zero": sum(1 for v in flat_lines if v == 0),
        "line_entries": len(flat_lines),
        "all_entries_from_0_to_2_pow_35": min(flat + flat_lines) >= 0
        and max(flat + flat_lines) <= 2**35,
        "diagonal_symmetric": m.diagonal_symmetric(),
        "constant_on_2_by_2_blocks": coarse_cells and coarse_lines,
        "blocks_2_by_2_not_constant": blocks,
        "blocks_2_by_2": (m.half // 2) ** 2,
        "area_units_of_1_over_M2_scale": area,
        "line_units_of_1_over_M_scale": on_lines,
        "mass": str(mass),
        "mass_float": float(mass),
        "mass_to_12_places": str(int(mass * 10**12)),
        "area_part_float": area / (mesh * mesh * SCALE),
        "line_part_float": on_lines / (mesh * SCALE),
        "k2_minus_8_less_mass": str(target - mass),
        "k2_minus_8_less_mass_float": float(target - mass),
        "k2_less_mass_float": float(k * k - mass),
        "mass_below_k2_minus_8": mass < target,
    }


def run_upright(m: Measure) -> dict[str, object]:
    """Every closed upright unit square in the open board. Between points of the mesh
    the measure is bilinear in the corner (x0, y0), with the integer line strictly inside
    fixed, so its infimum is one of the one-sided limits at the corners of a mesh cell.
    A square with an edge on an integer line has that line too and weighs no less."""
    started = time.process_time()
    mesh, k, n = m.mesh, m.side, m.n
    column = m.column()
    # box[a][b]: sum of cells [a, a+mesh) x [0, b)
    span = n - mesh
    window: list[list[int]] = []
    acc = [sum(column[i][b] for i in range(mesh)) for b in range(n + 1)]
    window.append(acc)
    for a in range(1, span + 1):
        add, drop = column[a + mesh - 1], column[a - 1]
        acc = [acc[b] + add[b] - drop[b] for b in range(n + 1)]
        window.append(acc)
    prefix = {}
    for index in range(1, k):
        row = [0]
        for piece in range(n):
            row.append(row[-1] + m.line(index, piece))
        prefix[index] = row
    need = mesh * mesh * SCALE
    least = None
    least_at = None
    below = 0
    count = 0

    def inside(a: int, toward: int) -> int:
        """The integer line strictly inside (x0, x0 + 1) as x0 tends to a/mesh from the
        side `toward` (+1 from above, -1 from below); 0 if none carries mass."""
        index = a // mesh + 1 if a % mesh else a // mesh + (1 if toward > 0 else 0)
        return index if 1 <= index <= k - 1 else 0

    for i in range(span):
        for j in range(span):
            for da, sx in ((0, 1), (1, -1)):
                a = i + da
                ix = inside(a, sx)
                for db, sy in ((0, 1), (1, -1)):
                    b = j + db
                    iy = inside(b, sy)
                    value = window[a][b + mesh] - window[a][b]
                    if ix:
                        value += mesh * (prefix[ix][b + mesh] - prefix[ix][b])
                    if iy:
                        value += mesh * (prefix[iy][a + mesh] - prefix[iy][a])
                    count += 1
                    if value < need:
                        below += 1
                    if least is None or value < least:
                        least, least_at = value, (a, sx, b, sy)
    assert least is not None
    assert least_at is not None
    return {
        "sha256": m.sha256,
        "side": k,
        "mesh": mesh,
        "one_sided_limits": count,
        "below_one": below,
        "least_excess": str(Fraction(least - need, need)),
        "least_excess_float": (least - need) / need,
        "least_at_cells_a_side_b_side": list(least_at),
        "cpu_seconds": round(time.process_time() - started, 1),
    }


def evaluate(m: Measure, poses: list[Pose]) -> dict[str, object]:
    started = time.process_time()
    squares: dict[str, int] = {}
    below_one: dict[str, int] = {}
    least: dict[str, tuple[Fraction, Fraction, Fraction, Fraction]] = {}
    first_below: list[dict[str, str]] = []
    skipped = 0
    for kind, x0, y0, u in poses:
        poly, width = square(m.mesh, x0, y0, u)
        if x0 < 0 or y0 < 0 or x0 + width > m.side or y0 + width > m.side:
            skipped += 1
            continue
        excess = m.measure(poly) - 1
        squares[kind] = squares.get(kind, 0) + 1
        below_one.setdefault(kind, 0)
        if kind not in least or excess < least[kind][0]:
            least[kind] = (excess, x0, y0, u)
        if excess < 0:
            below_one[kind] += 1
            if len(first_below) < 20:
                row = {"kind": kind, "x0": str(x0), "y0": str(y0), "u": str(u)}
                first_below.append({**row, "excess": str(excess)})
    by_kind = {
        kind: {
            "squares": squares[kind],
            "below_one": below_one[kind],
            "least_excess_float": float(least[kind][0]),
            "least_excess": str(least[kind][0]),
            "at_x0_y0_u": [str(v) for v in least[kind][1:]],
        }
        for kind in squares
    }
    return {
        "sha256": m.sha256,
        "side": m.side,
        "mesh": m.mesh,
        "squares": sum(squares.values()),
        "outside_the_board_and_left_out": skipped,
        "below_one": sum(below_one.values()),
        "by_kind": by_kind,
        "first_squares_below_one": first_below,
        "cpu_seconds": round(time.process_time() - started, 1),
    }


def run_same(m: Measure, other_program: Path, seed: int) -> dict[str, object]:
    spec = importlib.util.spec_from_file_location("r1405_spot", other_program)
    assert spec is not None
    assert spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    theirs = module.Measure(Path(sys.argv[2]))
    poses = (
        adversarial(m.side, m.mesh)[::7]
        + nearly_upright(m.side, m.mesh, seed)[::11]
        + random_poses(m.side, seed, 300, 100, 100)
    )
    compared = differ = 0
    for _kind, x0, y0, u in poses:
        poly, width = square(m.mesh, x0, y0, u)
        if x0 < 0 or y0 < 0 or x0 + width > m.side or y0 + width > m.side:
            continue
        poly_theirs, _ = module.square(x0, y0, u)
        compared += 1
        if poly != poly_theirs or m.measure(poly) != theirs.measure(poly_theirs):
            differ += 1
    return {
        "table_sha256": m.sha256,
        "other_program_sha256": hashlib.sha256(other_program.read_bytes()).hexdigest(),
        "mass_equal": m.total() == theirs.total(),
        "squares_compared": compared,
        "squares_that_differ": differ,
    }


def run_relate(m: Measure, coarse: Measure) -> dict[str, object]:
    """`coarse` cut to the side of `m` (the first rows and columns of its quarter table,
    the first line rows) and refined to the mesh of `m` by repeating each density."""
    factor = m.mesh // coarse.mesh
    if m.mesh % coarse.mesh or coarse.side < m.side:
        raise ValueError("relate")
    equal = equal_nonzero = 0
    largest = 0
    total_abs = 0
    for i in range(m.half):
        for j in range(m.half):
            a, b = m.cells[i][j], coarse.cells[i // factor][j // factor]
            if a == b:
                equal += 1
                equal_nonzero += 1 if a else 0
            largest = max(largest, abs(a - b))
            total_abs += abs(a - b)
    line_equal = 0
    line_largest = 0
    for r in range(m.line_rows):
        for j in range(m.half):
            a, b = m.lines[r][j], coarse.lines[r][j // factor]
            line_equal += 1 if a == b else 0
            line_largest = max(line_largest, abs(a - b))
    # Mass of the plain cut: the same sums on the coarse table's first rows and columns.
    ch = coarse.mesh // 2 * m.side
    area = 4 * sum(sum(row[:ch]) for row in coarse.cells[:ch])
    on_lines = 0
    for index in range(1, m.side):
        on_lines += 2 * sum(coarse.lines[min(index, m.side - index) - 1][:ch])
    cut_mass = Fraction(area, coarse.mesh**2 * SCALE) + Fraction(
        2 * on_lines, coarse.mesh * SCALE
    )
    return {
        "table_sha256": m.sha256,
        "coarse_sha256": coarse.sha256,
        "side": m.side,
        "mesh": m.mesh,
        "coarse_side": coarse.side,
        "coarse_mesh": coarse.mesh,
        "cells": m.half * m.half,
        "cells_equal": equal,
        "cells_equal_and_not_zero": equal_nonzero,
        "largest_cell_difference_as_density": largest / SCALE,
        "mean_cell_difference_as_density": total_abs / (m.half * m.half) / SCALE,
        "line_entries": m.line_rows * m.half,
        "line_entries_equal": line_equal,
        "largest_line_difference_as_density": line_largest / SCALE,
        "mass_of_the_plain_cut": str(cut_mass),
        "mass_of_the_plain_cut_float": float(cut_mass),
        "plain_cut_below_k2_minus_8": cut_mass < m.side**2 - 8,
    }


def main(argv: list[str]) -> int:
    mode = argv[1]
    m = Measure(Path(argv[2]))
    if mode == "shape":
        out = run_shape(m)
    elif mode == "upright":
        out = run_upright(m)
    elif mode == "same":
        out = run_same(m, Path(argv[3]), int(argv[4]))
    elif mode == "relate":
        out = run_relate(m, Measure(Path(argv[3])))
    elif mode == "spot":
        seed = int(argv[3])
        poses = (
            adversarial(m.side, m.mesh)
            + nearly_upright(m.side, m.mesh, seed)
            + random_poses(m.side, seed, 3000, 1000, 2000)
        )
        out = evaluate(m, poses)
        out["seed"] = seed
        Path(argv[4]).write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
        sys.stdout.write(
            f"squares {out['squares']}, below one {out['below_one']}, "
            f"cpu {out['cpu_seconds']} s\n"
        )
        return 1 if out["below_one"] else 0
    else:
        raise ValueError(mode)
    sys.stdout.write(json.dumps(out, indent=1) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
