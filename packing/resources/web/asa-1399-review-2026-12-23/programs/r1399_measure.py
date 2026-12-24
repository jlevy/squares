"""Clean-room checker of the three certificates of issue 1399 (lane-r1399, K7 to K10).

Written from the prose of the source's PROOF.md (sections 2 and 3) and from the
certificate files read as data, before any program or Lean file of the source was
opened.  The file format is not documented in prose; the reading below was inferred from
the data and is confirmed only by the exact identities this program checks (the total
masses PROOF.md states, the diagonal symmetry, the row equalities (1)).

Units.  Lengths are in cells (a cell is 1/12).  A density is an integer d standing for
d / 2^32.  Masses are integers or fractions in units of U = 1 / (144 * 2^32): a whole cell
of density d has mass d, and one cell length of a line of density d has mass 12 d.  A unit
square has measure at least 1 exactly when its mass is at least ONE = 144 * 2^32.

What is decided, and how much of the configuration space it covers:

  mass      the total mass of each measure, exactly, against the values of PROOF.md.
  upright   EVERY upright unit square in the open container, exactly: on each open cell of
            the 1/12 lattice of corner positions the mass is bilinear, so its infimum is
            the least of the four corner limits, and all four limits are computed at every
            lattice point in integers.  This is the whole slice of tilt 0 and nothing else.
  sample    tilted squares at points only: a seeded random sample over the whole container
            and every direction, with no use of symmetry, evaluated in floating point; a
            local descent from the lowest; then the lowest evaluated again exactly in
            rationals at rational positions with rational sine and cosine.  A sample is not
            a proof for any open set of positions.

Usage:
  r1399_measure.py mass FILE K [K ...]
  r1399_measure.py upright FILE K
  r1399_measure.py sample FILE K COUNT SEED OUT.json
  r1399_measure.py controls FILE K OUT.json
"""

from __future__ import annotations

import itertools
import json
import math
import random
import sys
import time
from fractions import Fraction
from pathlib import Path

SCALE = 2**32
ONE = 144 * SCALE
Num = Fraction | float


class Measure:
    """A measure on the container of side K: cell densities and line densities."""

    def __init__(self, side: int, area: list[list[int]], vline: dict[int, list[int]]) -> None:
        self.side = side
        self.n = 12 * side
        self.area = area  # area[xc][yc]
        self.vline = vline  # vline[I][yc], the line x = I; the line y = I is its mirror image
        n = self.n
        # cx[yc][m]: sum of area[xc][yc] over xc < m
        self.cx = [[0] * (n + 1) for _ in range(n)]
        for yc in range(n):
            row = self.cx[yc]
            acc = 0
            for xc in range(n):
                acc += area[xc][yc]
                row[xc + 1] = acc
        self.phi = {}
        for index, pieces in vline.items():
            acc = 0
            cum = [0] * (n + 1)
            for yc in range(n):
                acc += pieces[yc]
                cum[yc + 1] = acc
            self.phi[index] = cum

    def diagonal_symmetric(self) -> bool:
        n = self.n
        return all(self.area[x][y] == self.area[y][x] for x in range(n) for y in range(x))

    def mirror_symmetric(self) -> bool:
        n = self.n
        ok = all(self.area[x][y] == self.area[n - 1 - x][y] for x in range(n) for y in range(n))
        for index, pieces in self.vline.items():
            other = self.vline[self.side - index]
            ok = ok and all(pieces[y] == other[y] == pieces[n - 1 - y] for y in range(n))
        return ok

    def total_mass(self) -> int:
        """In units of U.  Vertical and horizontal lines carry the same mass."""
        cells = sum(sum(col) for col in self.area)
        lines = sum(sum(p) for p in self.vline.values())
        return cells + 2 * 12 * lines

    def row_cum(self, yc: int, x: Num) -> Num:
        n = self.n
        if x <= 0:
            return 0
        if x >= n:
            return self.cx[yc][n]
        m = math.floor(x)
        return self.cx[yc][m] + (x - m) * self.area[m][yc]

    def line_cum(self, index: int, y: Num) -> Num:
        n = self.n
        cum = self.phi[index]
        if y <= 0:
            return 0
        if y >= n:
            return cum[n]
        m = math.floor(y)
        return cum[m] + (y - m) * self.vline[index][m]

    def mass_of(self, verts: list[tuple[Num, Num]]) -> Num:
        """Mass of the closed convex polygon with these vertices, in units of U."""
        return self._area_mass(verts) + self._line_mass(verts, 0) + self._line_mass(verts, 1)

    def _area_mass(self, verts: list[tuple[Num, Num]]) -> Num:
        n = self.n
        count = len(verts)
        edges = [(verts[i], verts[(i + 1) % count]) for i in range(count)]
        ys = [v[1] for v in verts]
        ymin, ymax = min(ys), max(ys)
        cuts: set[Num] = set(ys)
        for y in range(math.floor(ymin) + 1, math.ceil(ymax)):
            cuts.add(Fraction(y) if isinstance(ymin, Fraction) else float(y))
        for (px, py), (qx, qy) in edges:
            if px == qx:
                continue
            lo, hi = (px, qx) if px < qx else (qx, px)
            for x in range(math.floor(lo) + 1, math.ceil(hi)):
                cuts.add(py + (x - px) * (qy - py) / (qx - px))
        order = sorted(cuts)
        total: Num = 0
        for ya, yb in itertools.pairwise(order):
            if yb <= ya:
                continue
            ym = (ya + yb) / 2
            yc = math.floor(ym)
            if yc < 0 or yc >= n:
                continue
            xs = [
                px + (ym - py) * (qx - px) / (qy - py)
                for (px, py), (qx, qy) in edges
                if (py - ym) * (qy - ym) < 0
            ]
            if len(xs) < 2:
                continue
            total += (self.row_cum(yc, max(xs)) - self.row_cum(yc, min(xs))) * (yb - ya)
        return total

    def _line_mass(self, verts: list[tuple[Num, Num]], axis: int) -> Num:
        """Lines x = I for axis 0, lines y = I for axis 1 (the mirror image in the diagonal)."""
        pts = verts if axis == 0 else [(y, x) for x, y in verts]
        count = len(pts)
        xs = [p[0] for p in pts]
        xmin, xmax = min(xs), max(xs)
        total: Num = 0
        for index in range(1, self.side):
            pos = 12 * index
            if pos < xmin or pos > xmax:
                continue
            hits: list[Num] = []
            for i in range(count):
                (px, py), (qx, qy) = pts[i], pts[(i + 1) % count]
                if px == qx:
                    if px == pos:
                        hits.extend((py, qy))
                elif (px - pos) * (qx - pos) <= 0:
                    hits.append(py + (pos - px) * (qy - py) / (qx - px))
            if hits:
                total += 12 * (
                    self.line_cum(index, max(hits)) - self.line_cum(index, min(hits))
                )
        return total


def square(x0: Num, y0: Num, sine: Num, cosine: Num) -> list[tuple[Num, Num]]:
    """Vertices in cell units of the unit square whose bounding box has its lower left
    corner at (x0, y0) (in units of the container), turned by the angle with this sine and
    cosine, both non-negative."""
    return [
        (12 * x0, 12 * (y0 + cosine)),
        (12 * (x0 + sine), 12 * y0),
        (12 * (x0 + sine + cosine), 12 * (y0 + sine)),
        (12 * (x0 + cosine), 12 * (y0 + sine + cosine)),
    ]


def read_finite(path: Path) -> Measure:
    """`FINITE K 12 2^32`, then h rows of h cell densities for the quarter [0, K/2]^2 with
    h = 6 K, then 12 rows of h densities: row r is the line x = r + 1 from y = 0 upward."""
    lines = path.read_text(encoding="ascii").split("\n")
    head = lines[0].split()
    if head[0] != "FINITE" or head[2:] != ["12", str(SCALE)]:
        raise ValueError("header")
    side = int(head[1])
    half = 6 * side
    rows = [[int(t) for t in line.split()] for line in lines[1:] if line.strip()]
    if len(rows) != half + 12 or any(len(r) != half for r in rows):
        raise ValueError("shape")
    if any(v < 0 for r in rows for v in r):
        raise ValueError("negative density")
    n = 12 * side

    def fold(i: int) -> int:
        return i if i < half else n - 1 - i

    area = [[rows[fold(x)][fold(y)] for y in range(n)] for x in range(n)]
    vline = {}
    for index in range(1, side):
        source = rows[half + min(index, side - index) - 1]
        vline[index] = [source[fold(y)] for y in range(n)]
    return Measure(side, area, vline)


def read_cover(path: Path, side: int) -> Measure:
    """`COVER 12 12 2^32`, then for every class (a, b) with 12 >= a >= b >= 0 a block `B a b`
    of 14 rows of 12: rows 0 to 11 are the cell densities, first index along the class a;
    row 12 is the line on the side of the block that faces the wall of class a, along b;
    row 13 is the line on the side that faces the wall of class b, along a.  The measure of
    side K gives block (i, j) the class (min(i, K-1-i, 12), min(j, K-1-j, 12)), mirrored
    where the block lies in the far half, and transposed where a < b."""
    if side < 26:
        raise ValueError("the pattern is stated for K >= 26")
    lines = path.read_text(encoding="ascii").split("\n")
    if lines[0].split() != ["COVER", "12", "12", str(SCALE)]:
        raise ValueError("header")
    blocks: dict[tuple[int, int], list[list[int]]] = {}
    pos = 1
    while pos < len(lines) and lines[pos].strip():
        tag, a, b = lines[pos].split()
        if tag != "B":
            raise ValueError("block header")
        body = [[int(t) for t in lines[pos + 1 + r].split()] for r in range(14)]
        if any(len(r) != 12 for r in body) or any(v < 0 for r in body for v in r):
            raise ValueError("block shape")
        blocks[int(a), int(b)] = body
        pos += 15
    if sorted(blocks) != [(a, b) for a in range(13) for b in range(a + 1)]:
        raise ValueError("classes")
    n = 12 * side

    def cls(i: int) -> tuple[int, bool]:
        far = i > side - 1 - i
        return min(i, side - 1 - i, 12), far

    def cell(x: int, y: int) -> int:
        (a, fa), (b, fb) = cls(x // 12), cls(y // 12)
        u = 11 - x % 12 if fa else x % 12
        v = 11 - y % 12 if fb else y % 12
        return blocks[a, b][u][v] if a >= b else blocks[b, a][v][u]

    def piece(index: int, y: int) -> int:
        a = min(index, side - index, 12)
        b, fb = cls(y // 12)
        v = 11 - y % 12 if fb else y % 12
        return blocks[a, b][12][v] if a >= b else blocks[b, a][13][v]

    area = [[cell(x, y) for y in range(n)] for x in range(n)]
    vline = {index: [piece(index, y) for y in range(n)] for index in range(1, side)}
    return Measure(side, area, vline)


def load(path: Path, side: int) -> Measure:
    first = path.read_text(encoding="ascii").split("\n", 1)[0].split()[0]
    return read_finite(path) if first == "FINITE" else read_cover(path, side)


def row_equalities(m: Measure) -> list[int]:
    """PROOF.md (1) in the strip along the bottom wall: a_j + V_j + Lambda_{j+1} - 1 per
    unit length for j = 0 to 11, in units of U, at the column of blocks 12."""
    out = []
    for j in range(12):
        cells = sum(m.area[x][y] for x in range(144, 156) for y in range(12 * j, 12 * j + 12))
        vertical = 12 * sum(m.vline[12][y] for y in range(12 * j, 12 * j + 12))
        above = 12 * sum(m.vline[j + 1][x] for x in range(144, 156))
        out.append(cells + vertical + above - ONE)
    return out


def upright(m: Measure) -> dict[str, object]:
    """The least mass over every upright unit square in the open container, exactly."""
    n = m.n
    pre = [[0] * (n + 1) for _ in range(n + 1)]  # pre[a][b]: cells with xc < a and yc < b
    for a in range(n):
        col = m.area[a]
        acc = 0
        prev, cur = pre[a], pre[a + 1]
        for b in range(n):
            acc += col[b]
            cur[b + 1] = prev[b + 1] + acc
    least = None
    where: tuple[int, int, int, int] | None = None
    below = 0
    tight = 0
    tested = 0
    span = n - 12
    # chord[I][b]: mass of the line x = I between y = b and y = b + 12
    chord = {i: [12 * (c[b + 12] - c[b]) for b in range(span + 1)] for i, c in m.phi.items()}
    for a in range(span + 1):
        for dx in (1, -1):
            if (a == 0 and dx < 0) or (a == span and dx > 0):
                continue
            # lines x = I strictly inside the square as its corner leaves a in direction dx
            lo, hi = (a + 1, a + 12) if dx > 0 else (a, a + 11)
            inside_x = [i for i in range(1, m.side) if lo <= 12 * i <= hi]
            for b in range(span + 1):
                rect = pre[a + 12][b + 12] - pre[a][b + 12] - pre[a + 12][b] + pre[a][b]
                vert = sum(chord[i][b] for i in inside_x)
                for dy in (1, -1):
                    if (b == 0 and dy < 0) or (b == span and dy > 0):
                        continue
                    lo2, hi2 = (b + 1, b + 12) if dy > 0 else (b, b + 11)
                    horiz = sum(chord[i][a] for i in range(1, m.side) if lo2 <= 12 * i <= hi2)
                    value = rect + vert + horiz
                    tested += 1
                    if value < ONE:
                        below += 1
                    if value == ONE:
                        tight += 1
                    if least is None or value < least:
                        least, where = value, (a, dx, b, dy)
    assert least is not None
    return {
        "side": m.side,
        "limits_tested": tested,
        "least_minus_one_in_U": least - ONE,
        "least_minus_one": float(Fraction(least - ONE, ONE)),
        "at_corner_cells_and_directions": where,
        "limits_below_one": below,
        "limits_equal_to_one": tight,
    }


def tilted_float(m: Measure, x0: float, y0: float, theta: float) -> float:
    return m.mass_of(square(x0, y0, math.sin(theta), math.cos(theta))) / ONE


def rational_pose(x0: float, y0: float, theta: float) -> tuple[Fraction, Fraction, Fraction]:
    """A rational position near the given one: corner on the 2^-40 grid, u = tan(theta/2)
    on the 2^-40 grid."""
    grid = 2**40
    return (
        Fraction(round(x0 * grid), grid),
        Fraction(round(y0 * grid), grid),
        Fraction(round(math.tan(theta / 2) * grid), grid),
    )


def exact_at(m: Measure, x0: Fraction, y0: Fraction, u: Fraction) -> Fraction:
    sine = 2 * u / (1 + u * u)
    cosine = (1 - u * u) / (1 + u * u)
    value = m.mass_of(square(x0, y0, sine, cosine))
    if not isinstance(value, Fraction):
        raise TypeError("the exact evaluation left the rationals")
    return value / ONE


def inside(m: Measure, x0: float, y0: float, theta: float) -> bool:
    w = math.sin(theta) + math.cos(theta)
    return (
        x0 > 0 and y0 > 0 and x0 + w < m.side and y0 + w < m.side and 0 <= theta < math.pi / 2
    )


Pose = tuple[float, float, float]


def descend(m: Measure, pose: Pose) -> tuple[float, Pose]:
    """Coordinate descent on the floating-point mass, steps from 1/24 down to 2^-30.  A
    move must gain more than 1e-12, and at most 3000 squares are evaluated, so that a
    plateau (the centre, where every square has measure 1) ends the descent."""
    best = tilted_float(m, *pose)
    step = 1 / 24
    spent = 0
    while step > 2**-30 and spent < 3000:
        moved = False
        for axis in range(3):
            for sign in (1, -1):
                trial = list(pose)
                trial[axis] += sign * step
                cand = (trial[0], trial[1], trial[2])
                if not inside(m, *cand):
                    continue
                value = tilted_float(m, *cand)
                spent += 1
                if value < best - 1e-12:
                    best, pose, moved = value, cand, True
        if not moved:
            step /= 2
    return best, pose


def sample(m: Measure, count: int, seed: int) -> dict[str, object]:
    """Half of the sample has its direction uniform in [0, pi/2); the other half is nearly
    upright, with the tilt log-uniform between 1e-7 and 0.1 on either side of upright."""
    rng = random.Random(seed)
    started = time.process_time()
    found: list[tuple[float, tuple[float, float, float]]] = []
    below = 0
    for index in range(count):
        if index % 2 == 0:
            theta = rng.uniform(0, math.pi / 2)
        else:
            small = 10 ** rng.uniform(-7, -1)
            theta = small if rng.random() < 0.5 else math.pi / 2 - small
        w = math.sin(theta) + math.cos(theta)
        pose = (rng.uniform(0, m.side - w), rng.uniform(0, m.side - w), theta)
        if not inside(m, *pose):
            continue
        value = tilted_float(m, *pose)
        if value < 1 - 1e-9:
            below += 1
        found.append((value, pose))
    found.sort()
    lowest = found[:100]
    refined = [descend(m, pose) for _, pose in lowest]
    refined.sort()
    exact = []
    for value, pose in refined[:20] + lowest[:20]:
        x0, y0, u = rational_pose(*pose)
        ex = exact_at(m, x0, y0, u)
        exact.append(
            {
                "float_value_minus_one": value - 1,
                "x0": str(x0),
                "y0": str(y0),
                "u": str(u),
                "exact_minus_one": float(ex - 1),
                "exact_at_least_one": ex >= 1,
            }
        )
    return {
        "side": m.side,
        "seed": seed,
        "squares_sampled": len(found),
        "float_values_below_one_by_more_than_1e-9": below,
        "least_float_value_minus_one": found[0][0] - 1,
        "descents": len(refined),
        "least_after_descent_minus_one": refined[0][0] - 1,
        "descent_values_below_one_by_more_than_1e-9": sum(
            1 for v, _ in refined if v < 1 - 1e-9
        ),
        "exact_rechecks": exact,
        "all_exact_at_least_one": all(e["exact_at_least_one"] for e in exact),
        "cpu_seconds": round(time.process_time() - started, 1),
    }


def scaled(m: Measure, numerator: int, denominator: int) -> Measure:
    """Every density multiplied by numerator / denominator, rounded down."""
    area = [[v * numerator // denominator for v in col] for col in m.area]
    vline = {i: [v * numerator // denominator for v in p] for i, p in m.vline.items()}
    return Measure(m.side, area, vline)


def controls(m: Measure) -> dict[str, object]:
    out: dict[str, object] = {}
    # K8: densities scaled by 999/1000.  The mass drops by about a thousandth of K^2.
    low = scaled(m, 999, 1000)
    scan = upright(low)
    out["K8_scaled_999_1000"] = {
        "mass_drop_in_units_of_one": float(Fraction(m.total_mass() - low.total_mass(), ONE)),
        "upright_limits_below_one": scan["limits_below_one"],
        "least_minus_one": scan["least_minus_one"],
        "caught": scan["limits_below_one"] > 0,
    }
    # K9: the densest cell of the block column 3, row 3 set to zero; a tilted square over it.
    best = max((m.area[x][y], x, y) for x in range(36, 48) for y in range(36, 48))
    _, bx, by = best
    area = [list(col) for col in m.area]
    area[bx][by] = 0
    planted = Measure(m.side, area, m.vline)
    scan = upright(planted)
    rng = random.Random(9)
    starts = []
    for _ in range(400):
        theta = rng.uniform(0.05, math.pi / 2 - 0.05)
        w = math.sin(theta) + math.cos(theta)
        centre = (
            (bx + 0.5) / 12 + rng.uniform(-0.3, 0.3),
            (by + 0.5) / 12 + rng.uniform(-0.3, 0.3),
        )
        pose = (centre[0] - w / 2, centre[1] - w / 2, theta)
        starts.append((tilted_float(planted, *pose), pose))
    starts.sort()
    after, pose = min(descend(planted, p) for _, p in starts[:10])
    x0, y0, u = rational_pose(*pose)
    tilted_exact = exact_at(planted, x0, y0, u)
    out["K9_planted_zero_cell"] = {
        "cell": [bx, by],
        "density_removed": best[0] / SCALE,
        "upright_limits_below_one": scan["limits_below_one"],
        "caught_by_upright_scan": scan["limits_below_one"] > 0,
        "tilted_starts": len(starts),
        "tilted_descent_value_minus_one": after - 1,
        "tilted_exact_minus_one": float(tilted_exact - 1),
        "caught_by_tilted_descent": tilted_exact < 1,
    }
    # K10: two closed upright squares that share an edge on the line x = 2, bottom at y = 2.
    left = [(12, 24), (24, 24), (24, 36), (12, 36)]
    right = [(24, 24), (36, 24), (36, 36), (24, 36)]
    both = [(12, 24), (36, 24), (36, 36), (12, 36)]
    f = [
        Fraction(m.mass_of([(Fraction(x), Fraction(y)) for x, y in p]))
        for p in (left, right, both)
    ]
    out["K10_shared_edge"] = {
        "left_closed": float(f[0] / ONE),
        "right_closed": float(f[1] / ONE),
        "union_closed": float(f[2] / ONE),
        "sum_minus_union": float((f[0] + f[1] - f[2]) / ONE),
        "closed_squares_double_count_the_shared_line": f[0] + f[1] > f[2],
    }
    return out


def main(argv: list[str]) -> int:
    mode, path = argv[1], Path(argv[2])
    if mode == "mass":
        rows = []
        for text in argv[3:]:
            m = load(path, int(text))
            deficit = Fraction(m.side**2 * ONE - m.total_mass(), ONE)
            row: dict[str, object] = {
                "side": m.side,
                "K2_minus_mass": f"{deficit.numerator * (ONE // deficit.denominator)}/{ONE}",
                "K2_minus_mass_float": float(deficit),
                "mass_below_K2_minus_8": deficit > 8,
                "diagonal_symmetric": m.diagonal_symmetric(),
                "mirror_symmetric": m.mirror_symmetric(),
            }
            if path.read_text(encoding="ascii").startswith("COVER"):
                row["row_equalities_residual_in_U"] = row_equalities(m)
            rows.append(row)
        sys.stdout.write(json.dumps(rows, indent=1) + "\n")
        return 0
    m = load(path, int(argv[3]))
    if mode == "upright":
        started = time.process_time()
        result = upright(m)
        result["cpu_seconds"] = round(time.process_time() - started, 1)
        sys.stdout.write(json.dumps(result, indent=1) + "\n")
        return 0 if result["limits_below_one"] == 0 else 1
    if mode == "sample":
        result = sample(m, int(argv[4]), int(argv[5]))
        Path(argv[6]).write_text(json.dumps(result, indent=1) + "\n", encoding="utf-8")
        sys.stdout.write(
            json.dumps({k: v for k, v in result.items() if k != "exact_rechecks"}) + "\n"
        )
        return 0 if result["all_exact_at_least_one"] else 1
    if mode == "controls":
        result = controls(m)
        Path(argv[4]).write_text(json.dumps(result, indent=1) + "\n", encoding="utf-8")
        sys.stdout.write(json.dumps(result) + "\n")
        return 0
    raise SystemExit("unknown mode")


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
