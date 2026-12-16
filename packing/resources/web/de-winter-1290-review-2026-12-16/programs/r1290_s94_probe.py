"""Direct evaluation of the n = 94 charges at single poses, from their definitions.

Written by review lane r1290 from sections 1 and 2 of s94_proof/NOTE.tex (what a line,
a point and a directional selector pay to one closed tile) before the lane opened any
program of the source.  It uses none of the note's lower-bound lemmas: a pose's payment
is the line mass on the tile, the points in it and the selectors whose every projection
contains the selected scalar.  It decides nothing over the continuum.

Modes:
  selftest            synthetic checks of the geometry (K0)
  grid CERT           the 10 x 10 grid: closed and open tiles (K8)
  leaves CERT TRACE   poses sampled inside traced leaves of r1290_s94_check: the true
                      payment must be at least the bound the checker certified (K0b)
  search CERT N SEED  adversarial search for a pose paid less than T (K6)
"""

from __future__ import annotations

import json
import math
import random
import sys
from fractions import Fraction
from pathlib import Path

import numpy as np

K7 = (-20, -7, -2, 0, 2, 7, 20)
ZK = np.array([k / 20 for k in K7])
G = 10**9
D = 2**24


def load(cert: Path):
    lines = [[int(v) for v in row.split()] for row in (cert / "lines.txt").read_text().splitlines() if row.strip()]
    assert len(lines) == 101 and all(len(r) == 100 for r in lines)
    prow = [r.split() for r in (cert / "points.txt").read_text().splitlines() if r.strip()]
    threshold = int(prow[0][1])
    points = [(int(a), int(b), int(w)) for a, b, w in prow[1:]]
    assert len(points) == int(prow[0][0])
    srow = [r.split() for r in (cert / "selectors.txt").read_text().splitlines() if r.strip()]
    sels = [(int(r[0]), [int(v) for v in r[1:7]], [int(v) for v in r[7:13]]) for r in srow[1:]]
    assert len(sels) == int(srow[0][0])
    return lines, points, threshold, sels


def interp(vals7, z):
    """Piecewise-linear interpolation on the knots K7/20 (works for float or Fraction)."""
    for m in range(6):
        z0, z1 = Fraction(K7[m], 20), Fraction(K7[m + 1], 20)
        if z <= z1 or m == 5:
            lam = (z - z0) / (z1 - z0)
            return vals7[m] + (vals7[m + 1] - vals7[m]) * lam
    raise AssertionError


def q_dir(q1, q2, vx, vy):
    """The selector's homogeneous function at an arbitrary direction, in real units."""
    c1 = [*q1, q2[0]]  # q1(1) = q2(-1)
    c2 = [*q2, -q1[0]]  # q2(1) = -q1(-1)
    if vx == 0 and vy == 0:
        return 0
    if abs(vy) <= abs(vx):
        return vx * interp(c1, Fraction(vy) / Fraction(vx))
    return vy * interp(c2, -Fraction(vx) / Fraction(vy))


D4 = [((1, 0), (0, 1)), ((-1, 0), (0, 1)), ((1, 0), (0, -1)), ((-1, 0), (0, -1)),
      ((0, 1), (1, 0)), ((0, -1), (1, 0)), ((0, 1), (-1, 0)), ((0, -1), (-1, 0))]  # fmt: skip


def images(points, sels):
    """All eight board images of every point and selector, repeats kept."""
    pts = []
    q1img, q2img, wsel = [], [], []
    for a in D4:
        # p -> A p + d with d = c - A c, c = (5, 5)
        dx = 5 - (a[0][0] * 5 + a[0][1] * 5)
        dy = 5 - (a[1][0] * 5 + a[1][1] * 5)
        for i, j, w in points:
            px, py = Fraction(i, 20), Fraction(j, 20)
            pts.append((a[0][0] * px + a[0][1] * py + dx, a[1][0] * px + a[1][1] * py + dy, w))
        for w, q1, q2 in sels:
            f1 = [Fraction(v, G) for v in q1]
            f2 = [Fraction(v, G) for v in q2]

            def qimg(vx, vy, f1=f1, f2=f2):
                # q'(v) = q(A^T v) + v . d
                ux = a[0][0] * vx + a[1][0] * vy
                uy = a[0][1] * vx + a[1][1] * vy
                return q_dir(f1, f2, ux, uy) + vx * dx + vy * dy

            q1img.append([qimg(Fraction(1), Fraction(k, 20)) for k in K7])
            q2img.append([qimg(Fraction(-k, 20), Fraction(1)) for k in K7])
            wsel.append(w)
    return pts, q1img, q2img, wsel


class Charges:
    def __init__(self, cert: Path):
        self.lines, self.points, self.T, self.sels = load(cert)
        self.pts, self.q1x, self.q2x, self.wsel = images(self.points, self.sels)
        self.q1f = np.array([[float(v) for v in r] for r in self.q1x])
        self.q2f = np.array([[float(v) for v in r] for r in self.q2x])
        self.wf = np.array(self.wsel, dtype=float)
        self.cum = [[0] * 101 for _ in range(101)]
        for i in range(101):
            for j in range(100):
                self.cum[i][j + 1] = self.cum[i][j] + self.lines[i][j]
        self.cost = 2 * sum(map(sum, self.lines)) + 8 * sum(w for _, _, w in self.points) + 8 * sum(s[0] for s in self.sels)

    def row_mass(self, i, lo, hi):
        """Mass of row i on [lo, hi] (real units along the row), exact for Fractions."""
        if hi <= lo:
            return 0
        lo = max(lo, 0)
        hi = min(hi, 10)
        if hi <= lo:
            return 0

        def upto(x):
            c = min(99, int(math.floor(x * 10)))
            return self.cum[i][c] + self.lines[i][c] * (x * 10 - c)

        return upto(hi) - upto(lo)

    def line_payment(self, x, y, t, sig):
        def chord_half(d):
            return min(sig / 2 - t * d, (sig / 2 + d) / t)

        total = 0
        for i in range(101):
            h = Fraction(i, 10) if isinstance(x, Fraction) else i / 10
            d = h - y
            if abs(d) <= 0.75:
                total += self.row_mass(i, x - chord_half(-d), x + chord_half(d))
            d = h - x
            if abs(d) <= 0.75:
                total += self.row_mass(i, y - chord_half(d), y + chord_half(-d))
        return total

    def point_payment(self, x, y, t, sig, tol=0):
        total = 0
        for px, py, w in self.pts:
            u, v = px - x, py - y
            if abs(u + t * v) <= sig / 2 + tol and abs(v - t * u) <= sig / 2 + tol:
                total += w
        return total

    def selector_payment_exact(self, x, y, t, sig):
        zs = sorted({*(Fraction(k, 20) for k in K7), t})
        total = 0
        for w, c1, c2 in zip(self.wsel, self.q1x, self.q2x, strict=True):
            ok = True
            for z in zs:
                rho = (1 + z * t + abs(z - t)) / (2 * sig)
                if abs(interp(c1, z) - (x + z * y)) > rho or abs(interp(c2, z) - (y - z * x)) > rho:
                    ok = False
                    break
            if ok:
                total += w
        return total

    def selector_payment_float(self, x, y, t, sig, tol=1e-9):
        rho = (1 + ZK * t + np.abs(ZK - t)) / (2 * sig)
        ok = np.all(np.abs(self.q1f - (x + ZK * y)) <= rho + tol, axis=1)
        ok &= np.all(np.abs(self.q2f - (y - ZK * x)) <= rho + tol, axis=1)
        m = 3
        while m < 5 and t > K7[m + 1] / 20:
            m += 1
        lam = (t - K7[m] / 20) / ((K7[m + 1] - K7[m]) / 20)
        e1 = self.q1f[:, m] + (self.q1f[:, m + 1] - self.q1f[:, m]) * lam - (x + t * y)
        e2 = self.q2f[:, m] + (self.q2f[:, m + 1] - self.q2f[:, m]) * lam - (y - t * x)
        ok &= (np.abs(e1) <= sig / 2 + tol) & (np.abs(e2) <= sig / 2 + tol)
        return float(self.wf[ok].sum())

    def selector_payment_hybrid(self, x: Fraction, y: Fraction, t: Fraction, sig: Fraction):
        """Float margins decide the clear cases; a copy within 1e-7 of the boundary is decided exactly."""
        xf, yf, tf, sf = float(x), float(y), float(t), float(sig)
        rho = (1 + ZK * tf + np.abs(ZK - tf)) / (2 * sf)
        mar = np.min(rho - np.abs(self.q1f - (xf + ZK * yf)), axis=1)
        mar = np.minimum(mar, np.min(rho - np.abs(self.q2f - (yf - ZK * xf)), axis=1))
        m = 3
        while m < 5 and tf > K7[m + 1] / 20:
            m += 1
        lam = (tf - K7[m] / 20) / ((K7[m + 1] - K7[m]) / 20)
        e1 = self.q1f[:, m] + (self.q1f[:, m + 1] - self.q1f[:, m]) * lam - (xf + tf * yf)
        e2 = self.q2f[:, m] + (self.q2f[:, m + 1] - self.q2f[:, m]) * lam - (yf - tf * xf)
        mar = np.minimum(mar, sf / 2 - np.maximum(np.abs(e1), np.abs(e2)))
        total = int(sum(self.wsel[i] for i in np.nonzero(mar > 1e-7)[0]))
        zs = sorted({*(Fraction(k, 20) for k in K7), t})
        for i in np.nonzero(np.abs(mar) <= 1e-7)[0]:
            c1, c2 = self.q1x[i], self.q2x[i]
            if all(
                abs(interp(c1, z) - (x + z * y)) <= (1 + z * t + abs(z - t)) / (2 * sig)
                and abs(interp(c2, z) - (y - z * x)) <= (1 + z * t + abs(z - t)) / (2 * sig)
                for z in zs
            ):
                total += self.wsel[i]
        return total

    def payment_hybrid(self, x: Fraction, y: Fraction, m: Fraction):
        """Lines and points exact; selectors exact wherever the float margin is below 1e-7."""
        t = 2 * m / (1 - m * m)
        sig = (1 + m * m) / (1 - m * m)
        return self.line_payment(x, y, t, sig) + self.point_payment(x, y, t, sig) + self.selector_payment_hybrid(x, y, t, sig)

    def payment_float(self, x, y, t):
        sig = math.sqrt(1 + t * t)
        return (
            float(self.line_payment(x, y, t, sig))
            + self.point_payment(x, y, t, sig, 1e-12)
            + self.selector_payment_float(x, y, t, sig)
        )

    def payment_exact(self, x: Fraction, y: Fraction, m: Fraction):
        """Exact payment at the pose with half-angle tangent m (slope and sigma rational)."""
        t = 2 * m / (1 - m * m)
        sig = (1 + m * m) / (1 - m * m)
        return (
            self.line_payment(x, y, t, sig) + self.point_payment(x, y, t, sig) + self.selector_payment_exact(x, y, t, sig)
        )


def selftest() -> dict:
    out = {}
    # a unit square at slope t has area 1: integrate the two chord formulas numerically
    t = 0.37
    sig = math.sqrt(1 + t * t)

    def half(d):
        return min(sig / 2 - t * d, (sig / 2 + d) / t)

    n = 200000
    area = sum(max(0.0, half(d) + half(-d)) for d in ((k + 0.5) / n * 2 - 1 for k in range(n))) * 2 / n
    out["chord_area"] = area
    assert abs(area - 1) < 1e-6
    # a point selector q(v) = v . p is paid exactly when the tile contains p
    p = (Fraction(3, 10), Fraction(-1, 5))
    q1 = [p[0] + Fraction(k, 20) * p[1] for k in K7[:6]]
    q2 = [-Fraction(k, 20) * p[0] + p[1] for k in K7[:6]]
    assert q_dir(q1, q2, Fraction(1), Fraction(1)) == p[0] + p[1]
    assert q_dir(q1, q2, Fraction(-3), Fraction(1, 7)) == -3 * p[0] + p[1] / 7
    assert q_dir(q1, q2, Fraction(1, 9), Fraction(-2)) == p[0] / 9 - 2 * p[1]
    out["point_selector_linear"] = True
    rng = random.Random(7)
    agree = 0
    for _ in range(2000):
        m = Fraction(rng.randint(1, 40), 100)
        tt = 2 * m / (1 - m * m)
        sg = (1 + m * m) / (1 - m * m)
        x, y = Fraction(rng.randint(-100, 100), 100), Fraction(rng.randint(-100, 100), 100)
        inside = abs((p[0] - x) + tt * (p[1] - y)) <= sg / 2 and abs((p[1] - y) - tt * (p[0] - x)) <= sg / 2
        c1 = [*q1, q2[0]]
        c2 = [*q2, -q1[0]]
        paid = all(
            abs(interp(c1, z) - (x + z * y)) <= (1 + z * tt + abs(z - tt)) / (2 * sg)
            and abs(interp(c2, z) - (y - z * x)) <= (1 + z * tt + abs(z - tt)) / (2 * sg)
            for z in sorted({*(Fraction(k, 20) for k in K7), tt})
        )
        assert inside == paid
        agree += 1
    out["point_selector_matches_containment"] = agree
    return out


def grid(ch: Charges) -> dict:
    closed, opened = [], []
    for i in range(10):
        for j in range(10):
            lc = sum(ch.cum[r][(i + 1) * 10] - ch.cum[r][i * 10] for r in range(j * 10, j * 10 + 11))
            lc += sum(ch.cum[r][(j + 1) * 10] - ch.cum[r][j * 10] for r in range(i * 10, i * 10 + 11))
            lo = sum(ch.cum[r][(i + 1) * 10] - ch.cum[r][i * 10] for r in range(j * 10 + 1, j * 10 + 10))
            lo += sum(ch.cum[r][(j + 1) * 10] - ch.cum[r][j * 10] for r in range(i * 10 + 1, i * 10 + 10))
            pc = sum(w for px, py, w in ch.pts if i <= px <= i + 1 and j <= py <= j + 1)
            po = sum(w for px, py, w in ch.pts if i < px < i + 1 and j < py < j + 1)
            sc = so = 0
            x, y = Fraction(2 * i + 1, 2), Fraction(2 * j + 1, 2)
            for w, c1, c2 in zip(ch.wsel, ch.q1x, ch.q2x, strict=True):
                e = [abs(c1[m] - (x + Fraction(K7[m], 20) * y)) - (1 + abs(Fraction(K7[m], 20))) / 2 for m in range(7)]
                e += [abs(c2[m] - (y - Fraction(K7[m], 20) * x)) - (1 + abs(Fraction(K7[m], 20))) / 2 for m in range(7)]
                if max(e) <= 0:
                    sc += w
                if max(e) < 0:
                    so += w
            closed.append(lc + pc + sc)
            opened.append(lo + po + so)
    return {
        "T": ch.T,
        "C": ch.cost,
        "closed_min": min(closed),
        "closed_max": max(closed),
        "closed_below_T": sum(1 for v in closed if v < ch.T),
        "open_sum": sum(opened),
        "open_sum_at_most_C": sum(opened) <= ch.cost,
        "open_below_T": sum(1 for v in opened if v < ch.T),
        "open_min": min(opened),
        "open_max": max(opened),
        "open_best_94_sum": sum(sorted(opened, reverse=True)[:94]),
    }


def leaves(ch: Charges, trace: Path, per_leaf: int, seed: int) -> dict:
    """Exact poses inside traced leaves: the true payment against the certified bound."""
    rng = random.Random(seed)
    n_leaf = n_pose = 0
    worst = None
    fixed = ((Fraction(999999, 10**6), Fraction(0), Fraction(0)), (Fraction(1, 2), Fraction(1), Fraction(1)),
             (Fraction(1, 10**6), Fraction(0), Fraction(1)), (Fraction(1, 10**3), Fraction(1), Fraction(0)))  # fmt: skip
    for line in trace.read_text().splitlines():
        if not line.startswith("TRACE leaf"):
            continue
        f = dict(tok.split("=") for tok in line.split()[2:])
        a, b = int(f["a"]), int(f["b"])
        xr = [int(v) for v in f["x"].split(",")]
        yr = [int(v) for v in f["y"].split(",")]
        bound = int(f["total"])
        n_leaf += 1
        for s in range(per_leaf):
            lam, mu, nu = fixed[s] if s < len(fixed) else (Fraction(rng.randint(1, 999), 1000), Fraction(rng.randint(0, 100), 100), Fraction(rng.randint(0, 100), 100))
            target = (Fraction(a) + (b - a) * lam) / D
            # a half-angle tangent m whose slope 2m/(1-m^2) lies in (a/D, b/D]
            m = Fraction(math.tan(math.atan(float(target)) / 2)).limit_denominator(10**13)
            t = 2 * m / (1 - m * m)
            if not (Fraction(a, D) < t <= Fraction(b, D)):
                continue
            xl, xh = Fraction(xr[0] * D + xr[1] * t * D, G * D), Fraction(xr[2] * D + xr[3] * t * D, G * D)
            yl, yh = Fraction(yr[0] * D + yr[1] * t * D, G * D), Fraction(yr[2] * D + yr[3] * t * D, G * D)
            x, y = xl + (xh - xl) * mu, yl + (yh - yl) * nu
            pay = ch.payment_hybrid(x, y, m)
            n_pose += 1
            gap = pay - bound
            if worst is None or gap < worst[0]:
                worst = (gap, x, y, t, bound, pay)
    return {
        "leaves": n_leaf,
        "poses": n_pose,
        "least_true_minus_certified": float(worst[0]) if worst else None,
        "at": {"x": float(worst[1]), "y": float(worst[2]), "t": float(worst[3]), "certified": worst[4], "true": float(worst[5])} if worst else None,
        "all_true_at_least_certified": bool(worst and worst[0] >= 0),
    }


def search(ch: Charges, n: int, seed: int) -> dict:
    rng = random.Random(seed)

    def feasible(x, y, t):
        r = (1 + t) / (2 * math.sqrt(1 + t * t))
        return 1e-6 <= t <= 1 and r <= x <= 5 and r <= y <= 5

    def rand_pose():
        t = rng.choice([rng.random(), rng.random() ** 3, 10 ** rng.uniform(-5, -1)])
        r = (1 + t) / (2 * math.sqrt(1 + t * t))
        mode = rng.random()
        if mode < 0.4:
            x, y = rng.uniform(r, 5), rng.uniform(r, 5)
        elif mode < 0.7:  # near the walls and the corner
            x, y = r + rng.random() ** 2 * 1.5, rng.choice([r + rng.random() ** 2 * 1.5, rng.uniform(r, 5)])
        else:  # near grid positions
            x = min(5, max(r, rng.randint(0, 4) + 0.5 + rng.gauss(0, 0.03)))
            y = min(5, max(r, rng.randint(0, 4) + 0.5 + rng.gauss(0, 0.03)))
        return x, y, t

    pool = []
    for _ in range(n):
        x, y, t = rand_pose()
        pool.append((ch.payment_float(x, y, t), x, y, t))
    pool.sort()
    best = pool[0]
    refined = 0
    for start in pool[:40]:
        cur = start
        step = 0.02
        while step > 1e-7:
            improved = False
            for _ in range(30):
                x = cur[1] + rng.gauss(0, step)
                y = cur[2] + rng.gauss(0, step)
                t = cur[3] * math.exp(rng.gauss(0, step * 5)) if rng.random() < 0.5 else cur[3] + rng.gauss(0, step)
                if not feasible(x, y, t):
                    continue
                v = ch.payment_float(x, y, t)
                refined += 1
                if v < cur[0]:
                    cur = (v, x, y, t)
                    improved = True
            if not improved:
                step /= 3
        best = min(best, cur)
    # exact evaluation next to the best pose
    m = Fraction(math.tan(math.atan(best[3]) / 2)).limit_denominator(10**12)
    xq = Fraction(best[1]).limit_denominator(10**12)
    yq = Fraction(best[2]).limit_denominator(10**12)
    # the rational pose must itself be feasible: both centre coordinates at least the half-span
    tq, sq = 2 * m / (1 - m * m), (1 + m * m) / (1 - m * m)
    span = (1 + tq) / (2 * sq)
    xq, yq = max(xq, span), max(yq, span)
    exact = ch.payment_exact(xq, yq, m)
    # the forty least poses of the random pool, re-evaluated with exact lines and points
    hybrid = []
    for v, x, y, t in pool[:40]:
        mm = Fraction(math.tan(math.atan(t) / 2)).limit_denominator(10**9)
        hybrid.append(ch.payment_hybrid(Fraction(x).limit_denominator(10**9), Fraction(y).limit_denominator(10**9), mm))
    return {
        "random_poses": n,
        "refinement_evaluations": refined,
        "T": ch.T,
        "least_payment_float": best[0],
        "least_minus_T": best[0] - ch.T,
        "at": {"x": best[1], "y": best[2], "t": best[3]},
        "exact_pose": {"x": str(xq), "y": str(yq), "half_angle_tangent": str(m)},
        "exact_payment_floor": int(exact // 1),
        "exact_payment_at_least_T": exact >= ch.T,
        "poses_below_T": sum(1 for v in pool if v[0] < ch.T),
        "least_of_forty_exact_reevaluations": float(min(hybrid)),
        "exact_reevaluations_below_T": sum(1 for v in hybrid if v < ch.T),
    }


def main() -> int:
    mode = sys.argv[1]
    if mode == "selftest":
        res = selftest()
    else:
        ch = Charges(Path(sys.argv[2]))
        if mode == "grid":
            res = grid(ch)
        elif mode == "leaves":
            res = leaves(ch, Path(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5]))
        elif mode == "search":
            res = search(ch, int(sys.argv[3]), int(sys.argv[4]))
        else:
            raise SystemExit("unknown mode")
    print(json.dumps(res, indent=1, default=str))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
