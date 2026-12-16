"""Sampled tile payments under the covering measure of the rectangle bound (issue 1309).

Written by review lane r1309 AFTER the clean-room freeze and after the lane had read the
source's programs, so it is not a blind check.  It shares no code with the source: the
arrays come from this lane's r1309_rect_mass.py, and a tile's payment is computed from
its four vertices by generic convex clipping, without the chord formula of the proof.

It samples.  A sample decides nothing about the continuum of poses; it can only refute.

Usage:  python -I r1309_rect_probe.py EIGHTEEN_DIR SEED POSES A,B [A,B ...]
"""

from __future__ import annotations

import json
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from r1309_rect_mass import G, REDUCTIONS, SUPPLEMENT, horizontal, reference_array  # noqa: E402


class Board:
    def __init__(self, a, c, wide: int, high: int, extra_correction: int = 0):
        self.wide, self.high = wide, high
        self.h = horizontal(a, c, wide, high)
        self.v = horizontal(a, c, high, wide)
        if extra_correction:
            for arr, n in ((self.h, high), (self.v, wide)):
                cols = len(arr[0])
                for u in range(7, n - 6):
                    for ell in range(len(REDUCTIONS)):
                        j = 5 + 10 * ell
                        arr[10 * u][j] -= extra_correction
                        arr[10 * u][cols - 1 - j] -= extra_correction
        self.hc = [self._cum(r) for r in self.h]
        self.vc = [self._cum(r) for r in self.v]

    @staticmethod
    def _cum(row):
        out = [0]
        for v in row:
            out.append(out[-1] + v)
        return out

    @staticmethod
    def _upto(row, cum, x: float) -> float:
        """Mass of a line on the part of it with coordinate below x."""
        n = len(row)
        if x <= 0:
            return 0.0
        if x >= n / 10:
            return float(cum[n])
        j = int(x * 10)
        if j >= n:
            j = n - 1
        return cum[j] + row[j] * (x * 10 - j)

    def lines(self, poly) -> float:
        pay = 0.0
        for axis, arr, cum in ((1, self.h, self.hc), (0, self.v, self.vc)):
            lo = min(p[axis] for p in poly)
            hi = max(p[axis] for p in poly)
            for p in range(max(0, math.ceil(lo * 10 - 1e-12)), min(len(arr) - 1, math.floor(hi * 10 + 1e-12)) + 1):
                ends = chord(poly, axis, p / 10)
                if ends is None:
                    continue
                pay += self._upto(arr[p], cum[p], ends[1]) - self._upto(arr[p], cum[p], ends[0])
        return pay

    def areas(self, poly) -> float:
        w, h = self.wide, self.high
        pay = G * clipped_area(poly, 5.8, w - 5.8, 5.8, h - 5.8)
        for x0, x1 in ((0.0, 7.6), (w - 7.6, float(w))):
            for y0, y1 in ((0.0, 7.6), (h - 7.6, float(h))):
                pay += SUPPLEMENT * clipped_area(poly, x0, x1, y0, y1)
        return pay

    def payment(self, x: float, y: float, theta: float) -> float:
        poly = tile(x, y, theta)
        return self.lines(poly) + self.areas(poly)

    def contained(self, x: float, y: float, theta: float) -> bool:
        poly = tile(x, y, theta)
        return all(0.0 <= px <= self.wide and 0.0 <= py <= self.high for px, py in poly)


def tile(x: float, y: float, theta: float):
    c, s = math.cos(theta) / 2, math.sin(theta) / 2
    return [(x + c - s, y + s + c), (x - c - s, y - s + c), (x - c + s, y - s - c), (x + c + s, y + s - c)]


def chord(poly, axis: int, level: float):
    """The interval a convex polygon cuts from the line {coordinate[axis] = level}."""
    other = 1 - axis
    found = []
    n = len(poly)
    for i in range(n):
        p, q = poly[i], poly[(i + 1) % n]
        a, b = p[axis] - level, q[axis] - level
        if a == 0.0:
            found.append(p[other])
        if (a < 0.0 < b) or (b < 0.0 < a):
            found.append(p[other] + (q[other] - p[other]) * a / (a - b))
    if len(found) < 2:
        return None
    return min(found), max(found)


def clipped_area(poly, x0: float, x1: float, y0: float, y1: float) -> float:
    if x1 <= x0 or y1 <= y0:
        return 0.0
    pts = poly
    for axis, bound, keep_above in ((0, x0, True), (0, x1, False), (1, y0, True), (1, y1, False)):
        out = []
        n = len(pts)
        for i in range(n):
            p, q = pts[i], pts[(i + 1) % n]
            dp = (p[axis] - bound) if keep_above else (bound - p[axis])
            dq = (q[axis] - bound) if keep_above else (bound - q[axis])
            if dp >= 0:
                out.append(p)
            if (dp > 0 > dq) or (dp < 0 < dq):
                f = dp / (dp - dq)
                out.append((p[0] + (q[0] - p[0]) * f, p[1] + (q[1] - p[1]) * f))
        pts = out
        if len(pts) < 3:
            return 0.0
    s = 0.0
    for i in range(len(pts)):
        p, q = pts[i], pts[(i + 1) % len(pts)]
        s += p[0] * q[1] - q[0] * p[1]
    return abs(s) / 2


def reach(theta: float) -> float:
    return (abs(math.cos(theta)) + abs(math.sin(theta))) / 2


def sample(board: Board, rng: random.Random, poses: int) -> dict:
    w, h = board.wide, board.high
    least = (math.inf, None)
    below = 0
    count = 0
    kinds: dict[str, list] = {}

    def offer(kind, x, y, th):
        nonlocal least, below, count
        r = reach(th)
        x = min(max(x, r), w - r)
        y = min(max(y, r), h - r)
        if not board.contained(x, y, th):
            return
        pay = board.payment(x, y, th)
        count += 1
        rec = kinds.setdefault(kind, [0, math.inf])
        rec[0] += 1
        rec[1] = min(rec[1], pay)
        if pay < G - 1.0:
            below += 1
        if pay < least[0]:
            least = (pay, (x, y, th))

    quarter = math.pi / 4
    for _ in range(poses):
        th = rng.uniform(-quarter, quarter)
        offer("uniform", rng.uniform(0, w), rng.uniform(0, h), th)
        small = math.atan(10 ** rng.uniform(-7, -1.5)) * rng.choice((-1, 1))
        # a tile against the lower wall, at every depth up to the inset area
        offer("wall, any tilt", rng.uniform(6.5, w - 6.5), rng.uniform(0, 7.2), th)
        offer("wall, small tilt", rng.uniform(6.5, w - 6.5), rng.uniform(0, 7.2), small)
        offer("left wall, small tilt", rng.uniform(0, 7.2), rng.uniform(6.5, h - 6.5), small)
        # nearly parallel tiles on the tenth grid, where the wall bound is an equality
        offer(
            "grid-aligned, small tilt",
            rng.randrange(5, 10 * w - 4) / 10 + rng.gauss(0, 1e-3),
            rng.randrange(5, 75) / 10 + rng.gauss(0, 1e-3),
            small,
        )
        offer("corner", rng.uniform(0, 7.5), rng.uniform(0, 7.5), th)
        offer("corner, small tilt", rng.uniform(0, 7.5), rng.uniform(0, 7.5), small)
        # where the corner, wall and patch cases of the reduction meet
        offer("junction", rng.uniform(6.2, 7.6), rng.uniform(5.2, 7.6), th)
        offer("junction, small tilt", rng.uniform(6.2, 7.6), rng.uniform(5.2, 7.6), small)
        offer("far corner", w - rng.uniform(0, 7.5), h - rng.uniform(0, 7.5), th)
        offer("inset edge", rng.uniform(0, w), rng.uniform(5.2, 6.6), th)
        # the six limiting parallel placements of the wall bound, approached from inside
        ell = rng.randrange(6)
        near = 10 ** rng.uniform(-9, -4)
        tiny = rng.choice((0.0, 1e-9, -1e-9, 1e-6, -1e-6))
        offer("limit of the parallel wall placements", ell + 0.5 + near, rng.uniform(6.9, h - 6.9), tiny)
        offer("limit of the parallel wall placements", rng.uniform(6.9, w - 6.9), ell + 0.5 + near, tiny)

    # local descent from the least pose found
    pay, pose = least
    step = 0.02
    evaluations = 0
    while step > 1e-9 and pose is not None:
        improved = False
        for dx, dy, dt in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)):
            x, y, th = pose[0] + dx * step, pose[1] + dy * step, pose[2] + dt * step
            if abs(th) > quarter or not board.contained(x, y, th):
                continue
            p = board.payment(x, y, th)
            evaluations += 1
            if p < pay - 1e-6:
                pay, pose, improved = p, (x, y, th), True
        if not improved:
            step /= 2
    return {
        "a": w,
        "b": h,
        "poses": count,
        "poses_more_than_one_unit_below_G": below,
        "least_payment": least[0],
        "least_minus_G": least[0] - G,
        "least_pose_x_y_theta": least[1],
        "after_descent_payment": pay,
        "after_descent_minus_G": pay - G,
        "after_descent_pose": pose,
        "descent_evaluations": evaluations,
        "by_kind": {k: {"poses": v[0], "least_minus_G": v[1] - G} for k, v in sorted(kinds.items())},
    }


def selftest(a, c) -> dict:
    board = Board(a, c, 15, 14)
    sq = tile(3.3, 4.4, 0.3)
    area = clipped_area(sq, -1, 20, -1, 20)
    half = clipped_area(tile(5.0, 5.0, 0.0), 5.0, 9.0, 0.0, 9.0)
    # the mass of all lines and areas, recovered by paying a tile at every lattice shift:
    # an axis-parallel unit tile centred on (i + 1/2, j + 1/2) for all cells sums to the area
    # masses and, with centres offset by a tenth-cell fraction, sees every line cell once.
    total_area = sum(board.areas(tile(i + 0.5, j + 0.5, 0.0)) for i in range(15) for j in range(14))
    expect_area = G * (15 - 11.6) * (14 - 11.6) + 4 * SUPPLEMENT * 7.6 * 7.6
    # the six parallel placements on the wall where the paper's bound is an equality,
    # approached from inside so that no edge of the closed tile lies on a line
    # and on a board wide enough for the tile to miss the four corner supplements
    wide = Board(a, c, 17, 17)
    wall = [wide.payment(8.5 + 1e-9, i + 0.5 + 1e-9, 0.0) for i in range(6)]
    return {
        "tile_area": area,
        "half_tile_area": half,
        "area_mass_by_tiling": total_area,
        "area_mass_expected": expect_area,
        "area_mass_agrees": abs(total_area - expect_area) < 1e-3,
        "parallel_wall_tiles_minus_G": [v - G for v in wall],
    }


def main() -> int:
    root = Path(sys.argv[1])
    seed, poses = int(sys.argv[2]), int(sys.argv[3])
    _, a = reference_array(root / "FundedData.lean")
    c = [[int(v) for v in row.split()] for row in (root / "refit.txt").read_text().splitlines() if row.strip()]
    rng = random.Random(seed)
    res = {"seed": seed, "poses_per_kind": poses, "selftest": selftest(a, c), "boards": [], "mutants": []}
    for spec in sys.argv[4:]:
        wide, high = (int(v) for v in spec.split(","))
        res["boards"].append(sample(Board(a, c, wide, high), rng, poses))
    # Mutant: take the six corrections twice.  The probe has to see tiles below G.
    mutant = sample(Board(a, c, 17, 17, extra_correction=200), random.Random(seed), max(200, poses // 10))
    res["mutants"].append({"change": "each corrected entry lowered by a further 200 units", **mutant})
    res["no_sampled_pose_below_G"] = all(b["poses_more_than_one_unit_below_G"] == 0 for b in res["boards"])
    res["mutant_seen_below_G"] = mutant["after_descent_minus_G"] < -100.0
    print(json.dumps(res, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
