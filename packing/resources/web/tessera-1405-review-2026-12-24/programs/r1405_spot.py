"""Clean-room spot check for the review of issue 1405: the exact measure of unit squares.

Written from PROOF.md (sections 2, 3.1, 4.1 and 5.1) of asa20261224/squares-k2-minus-8
at the pin and from the certificate file as data, before any program of that tree was
opened. It reads a FINITE certificate, rebuilds the whole measure by the eight
symmetries, and evaluates the measure of a closed unit square exactly in rationals: the
square is cut along the grid of side 1/12 cell by cell, and each integer line is charged
with the closed chord the square has on it. Nothing is rounded.

A square is given as in PROOF.md 4.1 and 5.1: (x0, y0) is the lower left corner of its
bounding box and u = tan(theta/2), so that sine and cosine are rational.

Modes:
  mass CERT                      exact K^2 less the mass, and the symmetry of the table
  spot CERT SEED OUT [SAMPLE]    random and adversarial squares; SAMPLE is a receipt of
                                 the 1399 lane (out/sample-k24.json) whose exact
                                 rechecks are recomputed here
"""

from __future__ import annotations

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
        lines = path.read_text(encoding="ascii").split("\n")
        head = lines[0].split()
        if head[0] != "FINITE" or head[2] != "12" or int(head[3]) != SCALE:
            raise ValueError("header")
        self.side = int(head[1])
        self.half = 6 * self.side
        self.n = 12 * self.side
        rows = [[int(t) for t in line.split()] for line in lines[1:] if line.strip()]
        self.line_rows = len(rows) - self.half
        if self.line_rows != self.side // 2 or any(len(r) != self.half for r in rows):
            raise ValueError("shape")
        self.cells = rows[: self.half]
        self.lines = rows[self.half :]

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

    def total(self) -> Fraction:
        area = sum(self.cell(i, j) for i in range(self.n) for j in range(self.n))
        on_lines = sum(
            self.line(index, piece) for index in range(1, self.side) for piece in range(self.n)
        )
        return Fraction(area, 144 * SCALE) + 2 * Fraction(on_lines, 12 * SCALE)

    def measure(self, poly: list[Point]) -> Fraction:
        """Measure of the closed convex polygon `poly`, vertices in cell units."""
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
            for j in range(bottom.__floor__(), top.__ceil__()):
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
                at = Fraction(12 * index)
                if at < lo or at > hi:
                    continue
                ends = chord(poly, axis, at)
                a, b = min(ends), max(ends)
                for piece in range(a.__floor__(), b.__ceil__()):
                    overlap = min(b, Fraction(piece + 1)) - max(a, Fraction(piece))
                    if overlap > 0:
                        on_lines += self.line(index, piece) * overlap
        return area / (144 * SCALE) + on_lines / (12 * SCALE)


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


def square(x0: Fraction, y0: Fraction, u: Fraction) -> tuple[list[Point], Fraction]:
    """Vertices A1..A4 of PROOF.md 4.1 in cell units, and sine plus cosine."""
    sine = 2 * u / (1 + u * u)
    cosine = (1 - u * u) / (1 + u * u)
    if sine * sine + cosine * cosine != 1 or sine < 0 or cosine <= 0:
        raise ValueError("tilt")
    poly = [
        (12 * x0, 12 * (y0 + cosine)),
        (12 * (x0 + sine), 12 * y0),
        (12 * (x0 + sine + cosine), 12 * (y0 + sine)),
        (12 * (x0 + cosine), 12 * (y0 + sine + cosine)),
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


def adversarial(side: int) -> list[Pose]:
    half = side // 2
    steps = (Fraction(0), TINY, Fraction(1, 1000))
    parts = (Fraction(0), Fraction(1, 24), Fraction(1, 12) - TINY, Fraction(1, 2))
    wall_tilts = (Fraction(0), Fraction(1, 2**20), Fraction(1, 64), Fraction(1, 8))
    small_tilts = (Fraction(1, 2**16), Fraction(1, 2**10), Fraction(1, 64))
    shifts_x = (-TINY, Fraction(0), TINY)
    shifts_y = (-TINY, Fraction(0), TINY, Fraction(1, 2))
    # Tucked into the corner, the bounding box touching both walls, and small steps in.
    poses: list[Pose] = [("corner", step, step, u) for u in TILTS for step in steps]
    # Along the bottom wall, the bounding box touching it.
    poses.extend(
        ("wall", i + part, Fraction(0), u)
        for i in range(half + 1)
        for part in parts
        for u in wall_tilts
    )
    # Upright squares with an edge on an integer line, just short of it and just past it.
    poses.extend(
        ("rail-upright", index + dx, j + dy, Fraction(0))
        for index in range(1, half + 1)
        for j in (0, 1, 2, 5, 11)
        for dx in shifts_x
        for dy in shifts_y
        if j + dy >= 0
    )
    # Slightly tilted squares with their lowest vertex on a crossing of two lines.
    poses.extend(
        ("rail-vertex", index - 2 * u / (1 + u * u), Fraction(j), u)
        for index in range(1, half + 1)
        for j in (1, 2, 5, 11)
        for u in small_tilts
    )
    # Tilted by 45 degrees to within 1e-5, on a lattice of half units in the quarter.
    poses.extend(
        ("near-45", Fraction(a, 2), Fraction(b, 2), NEAR_45[(a + b) % 4])
        for a in range(side + 1)
        for b in range(a + 1)
    )
    return poses


def random_poses(side: int, seed: int, count: int, wall: int) -> list[Pose]:
    rng = random.Random(seed)
    grid = 2**40
    poses: list[Pose] = []
    while len(poses) < count + wall:
        u = Fraction(rng.randrange(grid), grid)
        width = 2 * u / (1 + u * u) + (1 - u * u) / (1 + u * u)
        x0 = Fraction(rng.randrange(side * grid), grid)
        near_wall = len(poses) >= count
        y0 = Fraction(rng.randrange((1 if near_wall else side) * grid), grid)
        if x0 + width <= side and y0 + width <= side:
            poses.append(("random-wall" if near_wall else "random", x0, y0, u))
    return poses


def run_mass(m: Measure) -> dict[str, object]:
    deficit = m.side**2 - m.total()
    return {
        "side": m.side,
        "table": [m.half, m.half],
        "line_rows": m.line_rows,
        "diagonal_symmetric": m.diagonal_symmetric(),
        "side_squared_less_mass": str(deficit),
        "side_squared_less_mass_over_144_scale": str(deficit * 144 * SCALE) + f"/{144 * SCALE}",
        "side_squared_less_mass_float": float(deficit),
    }


def run_spot(m: Measure, seed: int, sample: Path | None) -> dict[str, object]:
    started = time.process_time()
    poses = adversarial(m.side) + random_poses(m.side, seed, 6000, 2000)
    stated: dict[tuple[Fraction, Fraction, Fraction], float] = {}
    if sample is not None:
        for row in json.loads(sample.read_text(encoding="utf-8"))["exact_rechecks"]:
            key = (Fraction(row["x0"]), Fraction(row["y0"]), Fraction(row["u"]))
            stated[key] = float(row["exact_minus_one"])
            poses.append(("lane-1399", *key))
    squares: dict[str, int] = {}
    below_one: dict[str, int] = {}
    least: dict[str, tuple[Fraction, Fraction, Fraction, Fraction]] = {}
    first_below: list[dict[str, str]] = []
    skipped = 0
    disagreements = 0
    for kind, x0, y0, u in poses:
        poly, width = square(x0, y0, u)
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
        if kind == "lane-1399" and float(excess) != stated[(x0, y0, u)]:
            disagreements += 1
    by_kind = {
        kind: {
            "squares": squares[kind],
            "below_one": below_one[kind],
            "least_excess": str(least[kind][0]),
            "least_excess_float": float(least[kind][0]),
            "at_x0_y0_u": [str(v) for v in least[kind][1:]],
        }
        for kind in squares
    }
    return {
        "side": m.side,
        "seed": seed,
        "squares": sum(squares.values()),
        "outside_the_container_and_left_out": skipped,
        "below_one": sum(below_one.values()),
        "by_kind": by_kind,
        "first_squares_below_one": first_below,
        "lane_1399_rechecks": len(stated),
        "lane_1399_rechecks_that_differ": disagreements,
        "cpu_seconds": round(time.process_time() - started, 1),
    }


def main(argv: list[str]) -> int:
    mode = argv[1]
    m = Measure(Path(argv[2]))
    if mode == "mass":
        out = run_mass(m)
        sys.stdout.write(json.dumps(out, indent=1) + "\n")
        return 0
    if mode == "spot":
        out = run_spot(m, int(argv[3]), Path(argv[5]) if len(argv) > 5 else None)
        Path(argv[4]).write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
        sys.stdout.write(
            f"squares {out['squares']}, below one {out['below_one']}, "
            f"cpu {out['cpu_seconds']} s\n"
        )
        return 1 if out["below_one"] else 0
    raise ValueError(mode)


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
