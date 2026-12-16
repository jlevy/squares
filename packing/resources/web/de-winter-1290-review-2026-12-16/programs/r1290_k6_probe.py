"""The measure behind s(k^2 - 6) = k for 12 <= k <= 31: exact totals and single-pose probes.

Written by review lane r1290 from lower_bounds_dec16/analytical/eighteen/README.md and
proof.md (prose only) after the checker freeze and before the lane opened verify.py or
check.cpp of that directory.  It rebuilds the side-k line arrays from the 4,549 seed
codes of FundedData.lean with the stated index maps, checks the symmetries and the exact
totals against the stated formula and threshold, and evaluates the full measure (lines,
central patch, corner supplements, points) on single tiles.  The pose probes measure;
they decide nothing over the continuum.

Usage:  python -I r1290_k6_probe.py EIGHTEEN_DIR SEARCH_POSES SEED K [K ...]
"""

from __future__ import annotations

import json
import math
import random
import re
import sys
from fractions import Fraction
from pathlib import Path

T13 = 999_970_000  # threshold for sides 13..31
T12 = 999_475_000
PATCH = 10**9
SUPP = 495_000
PT = 100_000
PT12 = 340_000


def reference_array(lean: Path):
    text = lean.read_text(encoding="utf-8")
    codes = []
    for body in re.findall(r"def chunk\d+ : List ℕ := \[(.*?)\]", text, flags=re.S):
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


def side_array(a, k: int):
    m = 10 * k

    def r(p):
        return p if p <= 60 else (p - m + 140 if p >= m - 60 else 70 + p % 10)

    def c(j):
        return j if j < 60 else (j - m + 140 if j >= m - 60 else 70 + j % 10)

    return [[a[r(p)][c(j)] for j in range(m)] for p in range(m + 1)]


def side12_array(a, seam: Path):
    low = [[a[p][j] if max(p, j) < 56 else None for j in range(60)] for p in range(61)]
    rows = [tuple(int(v) for v in line.split()) for line in seam.read_text().splitlines() if line.strip()]
    for p, j, w in rows:
        assert max(p, j) >= 56 and low[p][j] is None and w >= 0, (p, j, w)
        low[p][j] = w
    assert all(v is not None for row in low for v in row), "seam12 does not fill the quarter"
    arr = [[0] * 120 for _ in range(121)]
    for p in range(121):
        for j in range(120):
            arr[p][j] = low[min(p, 120 - p)][min(j, 119 - j)]
    return arr, len(rows)


def symmetric(arr) -> bool:
    m = len(arr) - 1
    return all(arr[p][j] == arr[m - p][j] == arr[p][m - 1 - j] for p in range(m + 1) for j in range(m))


def clip_area(poly, x0, x1, y0, y1):
    """Area of a convex polygon inside [x0, x1] x [y0, y1] (Sutherland-Hodgman, exact for Fractions)."""
    for axis, bound, keep_ge in ((0, x0, True), (0, x1, False), (1, y0, True), (1, y1, False)):
        out = []
        for i in range(len(poly)):
            a, b = poly[i], poly[(i + 1) % len(poly)]
            ina = a[axis] >= bound if keep_ge else a[axis] <= bound
            inb = b[axis] >= bound if keep_ge else b[axis] <= bound
            if ina:
                out.append(a)
            if ina != inb:
                lam = (bound - a[axis]) / (b[axis] - a[axis])
                out.append((a[0] + (b[0] - a[0]) * lam, a[1] + (b[1] - a[1]) * lam))
        poly = out
        if not poly:
            return 0
    s = 0
    for i in range(len(poly)):
        a, b = poly[i], poly[(i + 1) % len(poly)]
        s += a[0] * b[1] - a[1] * b[0]
    return abs(s) / 2


class Measure:
    def __init__(self, a, k: int, seam: Path | None = None):
        self.k = k
        self.m = 10 * k
        if k == 12:
            assert seam is not None
            self.arr, self.seam_rows = side12_array(a, seam)
            self.T = T12
            self.points = [(Fraction(14, 10), Fraction(28, 10), PT), (Fraction(555, 100), Fraction(55, 100), PT12)]
            self.supp = 0
        else:
            self.arr = side_array(a, k)
            self.T = T13
            self.points = [(Fraction(14, 10), Fraction(28, 10), PT)]
            self.supp = SUPP
        self.pts = []
        for px, py, w in self.points:
            for sw in (0, 1):
                for rx in (0, 1):
                    for ry in (0, 1):
                        u, v = (py, px) if sw else (px, py)
                        self.pts.append((k - u if rx else u, k - v if ry else v, w))
        self.cum = [[0] * (self.m + 1) for _ in range(self.m + 1)]
        for p in range(self.m + 1):
            for j in range(self.m):
                self.cum[p][j + 1] = self.cum[p][j] + self.arr[p][j]
        self.lo, self.hi = Fraction(58, 10), k - Fraction(58, 10)
        self.line_mass = 2 * sum(self.cum[p][self.m] for p in range(self.m + 1))
        self.patch_mass = PATCH * (self.hi - self.lo) ** 2
        self.supp_mass = 4 * self.supp * Fraction(15, 2) ** 2
        self.point_mass = sum(w for _, _, w in self.pts)
        self.total = self.line_mass + self.patch_mass + self.supp_mass + self.point_mass
        self.n = k * k - 6

    def row_mass(self, p, lo, hi):
        lo = max(lo, 0)
        hi = min(hi, self.k)
        if hi <= lo:
            return 0

        def upto(x):
            c = min(self.m - 1, math.floor(x * 10))
            return self.cum[p][c] + self.arr[p][c] * (x * 10 - c)

        return upto(hi) - upto(lo)

    def payment(self, x, y, t, sig, cos, sin, tol=0):
        """Mass on the closed tile with centre (x, y), slope t, sigma = sqrt(1 + t^2)."""

        def half(d):
            return min(sig / 2 - t * d, (sig / 2 + d) / t)

        total = 0
        frac = isinstance(x, Fraction)
        for p in range(max(0, math.floor((y - 0.75) * 10)), min(self.m, math.ceil((y + 0.75) * 10)) + 1):
            d = (Fraction(p, 10) if frac else p / 10) - y
            total += self.row_mass(p, x - half(-d), x + half(d))
        for p in range(max(0, math.floor((x - 0.75) * 10)), min(self.m, math.ceil((x + 0.75) * 10)) + 1):
            d = (Fraction(p, 10) if frac else p / 10) - x
            total += self.row_mass(p, y - half(d), y + half(-d))
        h = Fraction(1, 2) if frac else 0.5
        poly = [(x + cos * a - sin * b, y + sin * a + cos * b) for a, b in ((-h, -h), (h, -h), (h, h), (-h, h))]
        total += PATCH * clip_area(poly, self.lo, self.hi, self.lo, self.hi)
        if self.supp:
            c = Fraction(15, 2) if frac else 7.5
            for x0, y0 in ((0, 0), (self.k - c, 0), (0, self.k - c), (self.k - c, self.k - c)):
                total += self.supp * clip_area(poly, x0, x0 + c, y0, y0 + c)
        for px, py, w in self.pts:
            u, v = px - x, py - y
            if abs(u + t * v) <= sig / 2 + tol and abs(v - t * u) <= sig / 2 + tol:
                total += w
        return total

    def payment_float(self, x, y, t):
        sig = math.sqrt(1 + t * t)
        return float(self.payment(x, y, t, sig, 1 / sig, t / sig, 1e-12))

    def payment_exact(self, x: Fraction, y: Fraction, hm: Fraction):
        t = 2 * hm / (1 - hm * hm)
        sig = (1 + hm * hm) / (1 - hm * hm)
        return self.payment(x, y, t, sig, 1 / sig, t / sig)

    def grid(self) -> dict:
        k, m = self.k, self.m
        closed, opened = [], []
        for i in range(k):
            for j in range(k):
                lc = sum(self.cum[r][(i + 1) * 10] - self.cum[r][i * 10] for r in range(j * 10, j * 10 + 11))
                lc += sum(self.cum[r][(j + 1) * 10] - self.cum[r][j * 10] for r in range(i * 10, i * 10 + 11))
                lo = sum(self.cum[r][(i + 1) * 10] - self.cum[r][i * 10] for r in range(j * 10 + 1, j * 10 + 10))
                lo += sum(self.cum[r][(j + 1) * 10] - self.cum[r][j * 10] for r in range(i * 10 + 1, i * 10 + 10))
                sq = [(Fraction(i), Fraction(j)), (Fraction(i + 1), Fraction(j)), (Fraction(i + 1), Fraction(j + 1)), (Fraction(i), Fraction(j + 1))]
                area = PATCH * clip_area(sq, self.lo, self.hi, self.lo, self.hi)
                if self.supp:
                    c = Fraction(15, 2)
                    for x0, y0 in ((0, 0), (k - c, 0), (0, k - c), (k - c, k - c)):
                        area += self.supp * clip_area(sq, x0, x0 + c, y0, y0 + c)
                pc = sum(w for px, py, w in self.pts if i <= px <= i + 1 and j <= py <= j + 1)
                po = sum(w for px, py, w in self.pts if i < px < i + 1 and j < py < j + 1)
                closed.append(lc + area + pc)
                opened.append(lo + area + po)
        assert m == 10 * k
        return {
            "closed_min": float(min(closed)),
            "closed_below_T": sum(1 for v in closed if v < self.T),
            "open_sum": float(sum(opened)),
            "open_sum_at_most_total": sum(opened) <= self.total,
            "open_below_T": sum(1 for v in opened if v < self.T),
            "open_best_n_sum_below_nT": sum(sorted(opened, reverse=True)[: self.n]) < self.n * self.T,
        }

    def search(self, n: int, seed: int) -> dict:
        rng = random.Random(seed)
        k = self.k

        def feasible(x, y, t):
            r = (1 + t) / (2 * math.sqrt(1 + t * t))
            return 1e-5 <= t <= 1 and r <= x <= k / 2 and r <= y <= k / 2

        def rand_pose():
            t = rng.choice([rng.random(), rng.random() ** 3, 10 ** rng.uniform(-4.5, -1)])
            r = (1 + t) / (2 * math.sqrt(1 + t * t))
            mode = rng.random()
            if mode < 0.35:
                x, y = rng.uniform(r, k / 2), rng.uniform(r, k / 2)
            elif mode < 0.6:  # the corner region and the patch edge
                x, y = rng.uniform(r, 7.5), rng.uniform(r, 7.5)
            elif mode < 0.8:  # near the walls
                x, y = r + rng.random() ** 2 * 1.5, rng.uniform(r, k / 2)
                if rng.random() < 0.5:
                    x, y = y, x
            else:  # near grid positions
                x = min(k / 2, max(r, rng.randint(0, k // 2) + 0.5 + rng.gauss(0, 0.03)))
                y = min(k / 2, max(r, rng.randint(0, k // 2) + 0.5 + rng.gauss(0, 0.03)))
            return x, y, t

        pool = []
        for _ in range(n):
            x, y, t = rand_pose()
            pool.append((self.payment_float(x, y, t), x, y, t))
        pool.sort()
        best = pool[0]
        refined = 0
        for start in pool[:30]:
            cur = start
            step = 0.02
            while step > 1e-7:
                improved = False
                for _ in range(24):
                    x = cur[1] + rng.gauss(0, step)
                    y = cur[2] + rng.gauss(0, step)
                    t = cur[3] * math.exp(rng.gauss(0, step * 5)) if rng.random() < 0.5 else cur[3] + rng.gauss(0, step)
                    if not feasible(x, y, t):
                        continue
                    v = self.payment_float(x, y, t)
                    refined += 1
                    if v < cur[0]:
                        cur = (v, x, y, t)
                        improved = True
                if not improved:
                    step /= 3
            best = min(best, cur)
        exact = []
        for v, x, y, t in [best, *pool[:30]]:
            hm = Fraction(math.tan(math.atan(t) / 2)).limit_denominator(10**9)
            exact.append(self.payment_exact(Fraction(x).limit_denominator(10**9), Fraction(y).limit_denominator(10**9), hm))
        return {
            "random_poses": n,
            "refinement_evaluations": refined,
            "least_payment_float": best[0],
            "least_minus_T": best[0] - self.T,
            "at": {"x": best[1], "y": best[2], "t": best[3]},
            "float_poses_below_T": sum(1 for v in pool if v[0] < self.T),
            "exact_reevaluations": len(exact),
            "least_exact_reevaluation": float(min(exact)),
            "exact_reevaluations_below_T": sum(1 for v in exact if v < self.T),
        }


def main() -> int:
    folder = Path(sys.argv[1])
    n_search, seed = int(sys.argv[2]), int(sys.argv[3])
    probe_ks = [int(v) for v in sys.argv[4:]]
    codes, a = reference_array(folder / "FundedData.lean")
    res = {
        "seed_codes": len(codes),
        "reference_horizontal_mass": sum(map(sum, a)),
        "reference_nonnegative": all(v >= 0 for row in a for v in row),
        "reference_symmetric": symmetric(a),
        "reference_rows_61_69_equal_rows_71_79": all(a[60 + i] == a[70 + i] for i in range(1, 10)),
        "sides": {},
    }
    for k in range(12, 32):
        ms = Measure(a, k, folder / "seam12.txt")
        row = {
            "n": ms.n,
            "symmetric": symmetric(ms.arr),
            "nonnegative": all(v >= 0 for r in ms.arr for v in r),
            "line_mass": ms.line_mass,
            "patch_mass": str(ms.patch_mass),
            "supplement_mass": str(ms.supp_mass),
            "point_mass": ms.point_mass,
            "total": str(ms.total),
            "threshold": ms.T,
            "margin": str(ms.n * ms.T - ms.total),
            "margin_positive": ms.n * ms.T - ms.total > 0,
        }
        if k >= 13:
            formula = 184093672724 + 23200002328 * (k - 14) + 10**7 * (10 * k - 116) ** 2 + 111375000 + 800000
            row["matches_stated_formula"] = formula == ms.total
            # the periodic zone: period one and symmetry about integers, rows and columns
            m = ms.m
            row["periodic_zone_ok"] = all(
                ms.arr[p][j] == ms.arr[p + 10][j] for p in range(61, m - 70) for j in range(m)
            ) and all(ms.arr[p][j] == ms.arr[p][j + 10] for p in range(m + 1) for j in range(60, m - 70))
        if k in probe_ks:
            row["grid"] = ms.grid()
            row["search"] = ms.search(n_search, seed + k)
        res["sides"][k] = row
    # the arithmetic of the open range: where the margin formula first fails
    res["first_k_with_nonpositive_margin_by_formula"] = next(
        k for k in range(13, 100)
        if (k * k - 6) * T13 - (184093672724 + 23200002328 * (k - 14) + 10**7 * (10 * k - 116) ** 2 + 111375000 + 800000) <= 0
    )  # fmt: skip
    print(json.dumps(res, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
