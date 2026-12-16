"""Direct evaluation of the side-nine charges of issue 1309 at single poses, and the accounts.

Written by review lane r1309 from section 7 of papers/six-deletions-from-a-square-grid.tex
(what a line mass and a directional selector pay to one closed tile) before the lane
opened any program of the source.  It is cut down from this record's own probe of the
review of issue 1290 (r1290_s94_probe.py), which shares the selector knots: the mesh is a
twentieth, the board has side nine and there are no point charges.  It uses none of the
paper's lower-bound rules: a pose's payment is the line mass on the tile plus the selectors
whose every projection contains the selected scalar.  It decides nothing over the continuum.

Modes:
  selftest                    synthetic checks of the geometry (K0)
  synth OUT                   write a synthetic certificate of uniform lines and report the
                              least payment found in one cell, for the checker's self-test (K0)
  account CERT                exact costs, symmetry, signs and the three budgets (K1, K2)
  grid CERT T                 the 9 x 9 grid: closed and open tiles (K3)
  leaves CERT DUMP N SEED     poses sampled inside leaves dumped by r1309_nine_check: the true
                              payment must be at least the bound the checker certified
  search CERT T N SEED        adversarial search for a pose paid less than T (K4)
  fixed CERT T                the named poses of control K4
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
ONE = G * 65536
D = 2**24
SIDE = 9
ROWS, COLS = 181, 180


def load(cert: Path):
    lines = [[int(v) for v in row.split()] for row in (cert / "lines.txt").read_text().splitlines() if row.strip()]
    assert len(lines) == ROWS and all(len(r) == COLS for r in lines)
    srow = [r.split() for r in (cert / "selectors.txt").read_text().splitlines() if r.strip()]
    sels = [(int(r[0]), [int(v) for v in r[1:7]], [int(v) for v in r[7:13]]) for r in srow[1:]]
    assert len(sels) == int(srow[0][0]) and all(len(r) == 13 for r in srow[1:])
    return lines, sels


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
    c1 = [*q1, q2[0]]  # A(1) = B(-1)
    c2 = [*q2, -q1[0]]  # B(1) = -A(-1)
    if vx == 0 and vy == 0:
        return 0
    if abs(vy) <= abs(vx):
        return vx * interp(c1, Fraction(vy) / Fraction(vx))
    return vy * interp(c2, -Fraction(vx) / Fraction(vy))


D4 = [((1, 0), (0, 1)), ((-1, 0), (0, 1)), ((1, 0), (0, -1)), ((-1, 0), (0, -1)),
      ((0, 1), (1, 0)), ((0, -1), (1, 0)), ((0, 1), (-1, 0)), ((0, -1), (-1, 0))]  # fmt: skip


def images(sels):
    """All eight board images of every selector, repeats kept: q'(v) = q(U^T v) + b . v."""
    q1img, q2img, wsel = [], [], []
    half = Fraction(SIDE, 2)
    for a in D4:
        dx = half - (a[0][0] * half + a[0][1] * half)
        dy = half - (a[1][0] * half + a[1][1] * half)
        for w, q1, q2 in sels:
            f1 = [Fraction(v, G) for v in q1]
            f2 = [Fraction(v, G) for v in q2]

            def qimg(vx, vy, f1=f1, f2=f2):
                ux = a[0][0] * vx + a[1][0] * vy
                uy = a[0][1] * vx + a[1][1] * vy
                return q_dir(f1, f2, ux, uy) + vx * dx + vy * dy

            q1img.append([qimg(Fraction(1), Fraction(k, 20)) for k in K7])
            q2img.append([qimg(Fraction(-k, 20), Fraction(1)) for k in K7])
            wsel.append(w)
    return q1img, q2img, wsel


class Charges:
    def __init__(self, cert: Path, with_images: bool = True):
        self.lines, self.sels = load(cert)
        self.q1x, self.q2x, self.wsel = images(self.sels) if with_images else ([], [], [])
        self.q1f = np.array([[float(v) for v in r] for r in self.q1x]).reshape(-1, 7)
        self.q2f = np.array([[float(v) for v in r] for r in self.q2x]).reshape(-1, 7)
        self.wf = np.array(self.wsel, dtype=float)
        self.cum = [[0] * (COLS + 1) for _ in range(ROWS)]
        for i in range(ROWS):
            for j in range(COLS):
                self.cum[i][j + 1] = self.cum[i][j] + self.lines[i][j]
        self.line_cost = 2 * sum(map(sum, self.lines))
        self.selector_cost = 8 * sum(s[0] for s in self.sels)
        self.cost = self.line_cost + self.selector_cost

    def row_mass(self, i, lo, hi):
        """Mass of row i on [lo, hi] (real units along the row), exact for Fractions."""
        lo = max(lo, 0)
        hi = min(hi, SIDE)
        if hi <= lo:
            return 0

        def upto(x):
            c = min(COLS - 1, math.floor(x * 20))
            return self.cum[i][c] + self.lines[i][c] * (x * 20 - c)

        return upto(hi) - upto(lo)

    def line_payment(self, x, y, t, sig):
        def chord_half(d):
            return min(sig / 2 - t * d, (sig / 2 + d) / t)

        total = 0
        exact = isinstance(x, Fraction)
        for i in range(ROWS):
            h = Fraction(i, 20) if exact else i / 20
            d = h - y
            if abs(d) <= 0.75:
                total += self.row_mass(i, x - chord_half(-d), x + chord_half(d))
            d = h - x
            if abs(d) <= 0.75:
                total += self.row_mass(i, y - chord_half(d), y + chord_half(-d))
        return total

    def margins(self, x, y, t, sig):
        """Least float margin of every selector copy over the knots and the direction z = t."""
        rho = (1 + ZK * t + np.abs(ZK - t)) / (2 * sig)
        mar = np.min(rho - np.abs(self.q1f - (x + ZK * y)), axis=1)
        mar = np.minimum(mar, np.min(rho - np.abs(self.q2f - (y - ZK * x)), axis=1))
        m = 3
        while m < 5 and t > K7[m + 1] / 20:
            m += 1
        lam = (t - K7[m] / 20) / ((K7[m + 1] - K7[m]) / 20)
        e1 = self.q1f[:, m] + (self.q1f[:, m + 1] - self.q1f[:, m]) * lam - (x + t * y)
        e2 = self.q2f[:, m] + (self.q2f[:, m + 1] - self.q2f[:, m]) * lam - (y - t * x)
        return np.minimum(mar, sig / 2 - np.maximum(np.abs(e1), np.abs(e2)))

    def selector_payment_float(self, x, y, t, sig, tol=1e-9):
        if not self.wsel:
            return 0.0
        return float(self.wf[self.margins(x, y, t, sig) >= -tol].sum())

    def selector_payment_hybrid(self, x: Fraction, y: Fraction, t: Fraction, sig: Fraction):
        """Float margins decide the clear cases; a copy within 1e-7 of the boundary is decided exactly."""
        if not self.wsel:
            return 0
        mar = self.margins(float(x), float(y), float(t), float(sig))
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
        """Lines exact; selectors exact wherever the float margin is below 1e-7.

        The pose has half-angle tangent m, so its slope and its sigma are rational.
        """
        t = 2 * m / (1 - m * m)
        sig = (1 + m * m) / (1 - m * m)
        return self.line_payment(x, y, t, sig), self.selector_payment_hybrid(x, y, t, sig)

    def payment_float(self, x, y, t):
        sig = math.sqrt(1 + t * t)
        return float(self.line_payment(x, y, t, sig)) + self.selector_payment_float(x, y, t, sig)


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
    # the half-span and the wall rule: (R(t) - 1/2) / t decreases, R is concave on [0, 1]
    rs = [(1 + k / 1000) / (2 * math.sqrt(1 + (k / 1000) ** 2)) for k in range(1001)]
    assert all(rs[k + 1] - 2 * rs[k] + rs[k - 1] < 0 for k in range(1, 1000))
    assert all((rs[k + 1] - 0.5) / (k + 1) < (rs[k] - 0.5) / k for k in range(1, 1000))
    out["half_span_concave"] = True
    # t / (1 + sqrt(1 + t^2)) is concave
    ph = [(k / 1000) / (1 + math.sqrt(1 + (k / 1000) ** 2)) for k in range(1001)]
    assert all(ph[k + 1] - 2 * ph[k] + ph[k - 1] < 0 for k in range(1, 1000))
    out["phi_concave"] = True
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
    # the eight images of a point selector are the point selectors of the eight image points
    seed = (1, [int(v * G) for v in q1], [int(v * G) for v in q2])
    i1, i2, _ = images([seed])
    pts = set()
    for c1, c2 in zip(i1, i2, strict=True):
        px, py = c1[3], c2[3]
        assert all(c1[k] == px + Fraction(K7[k], 20) * py and c2[k] == py - Fraction(K7[k], 20) * px for k in range(7))
        pts.add((px, py))
    want = {(u, v) for a, b in ((p[0], p[1]), (p[1], p[0])) for u in (a, SIDE - a) for v in (b, SIDE - b)}
    assert pts == want
    out["point_selector_images"] = len(pts)
    return out


def synth(out_dir: Path) -> dict:
    """Uniform lines of mass 25,000,000 per twentieth and no selector: about one unit per tile."""
    out_dir.mkdir(parents=True, exist_ok=True)
    row = " ".join(["25000000"] * COLS)
    (out_dir / "lines.txt").write_text("\n".join([row] * ROWS) + "\n")
    (out_dir / "selectors.txt").write_text("0\n")
    ch = Charges(out_dir, with_images=False)
    rng = random.Random(11)
    best = None
    # cell (20, 20): centres in [1.5, 1.55]^2, far from the walls
    for _ in range(60000):
        t = rng.choice([rng.random(), 10 ** rng.uniform(-4, 0)])
        x, y = 1.5 + 0.05 * rng.random(), 1.5 + 0.05 * rng.random()
        v = ch.payment_float(x, y, t)
        if best is None or v < best[0]:
            best = (v, x, y, t)
    assert best is not None
    cur, step = best, 0.01
    while step > 1e-8:
        improved = False
        for _ in range(40):
            x = min(1.55, max(1.5, cur[1] + rng.gauss(0, step)))
            y = min(1.55, max(1.5, cur[2] + rng.gauss(0, step)))
            t = min(1.0, max(1e-6, cur[3] + rng.gauss(0, step)))
            v = ch.payment_float(x, y, t)
            if v < cur[0]:
                cur, improved = (v, x, y, t), True
        if not improved:
            step /= 3
    return {"cell": [20, 20], "least_payment_found": cur[0], "at": {"x": cur[1], "y": cur[2], "t": cur[3]}, "cost": ch.cost}


def account(ch: Charges) -> dict:
    sym = all(
        ch.lines[i][j] == ch.lines[ROWS - 1 - i][j] == ch.lines[i][COLS - 1 - j] for i in range(ROWS) for j in range(COLS)
    )
    budgets = {}
    for t in (997950000, 997500000, 997400000):
        budgets[str(t)] = {"75T": 75 * t, "75T_minus_M": 75 * t - ch.cost, "holds": 75 * t > ch.cost}
    consistent = all(c1[6] == c2[0] and c2[6] == -c1[0] for c1, c2 in zip(ch.q1x, ch.q2x, strict=True))
    # The order-free digest r1309_nine_check prints for its own eight images of every seed.
    digest = 0
    for w, c1, c2 in zip(ch.wsel, ch.q1x, ch.q2x, strict=True):
        h = w
        for v in (*c1, *c2):
            scaled = v * ONE
            assert scaled.denominator == 1
            h = (h * 1000003 + int(scaled)) % 2**64
        digest = (digest + h) % 2**64
    return {
        "line_cost": ch.line_cost,
        "selector_cost": ch.selector_cost,
        "M": ch.cost,
        "M_as_claimed": ch.cost == 74804053508,
        "line_masses_nonnegative": all(v >= 0 for r in ch.lines for v in r),
        "line_array_symmetric_in_both_midlines": sym,
        "greatest_line_mass": max(max(r) for r in ch.lines),
        "nonzero_line_entries": sum(1 for r in ch.lines for v in r if v),
        "seeds": len(ch.sels),
        "selector_copies": len(ch.wsel),
        "selector_weights_nonnegative": all(s[0] >= 0 for s in ch.sels),
        "least_and_greatest_weight": [min(s[0] for s in ch.sels), max(s[0] for s in ch.sels)],
        "images_consistent_at_the_diagonal_directions": consistent,
        "images_digest": digest,
        "least_T_with_75T_above_M": ch.cost // 75 + 1,
        "budgets": budgets,
    }


def grid(ch: Charges, threshold: int) -> dict:
    closed, opened, closed_lines = [], [], []
    for i in range(SIDE):
        for j in range(SIDE):
            lc = sum(ch.cum[r][(i + 1) * 20] - ch.cum[r][i * 20] for r in range(j * 20, j * 20 + 21))
            lc += sum(ch.cum[r][(j + 1) * 20] - ch.cum[r][j * 20] for r in range(i * 20, i * 20 + 21))
            lo = sum(ch.cum[r][(i + 1) * 20] - ch.cum[r][i * 20] for r in range(j * 20 + 1, j * 20 + 20))
            lo += sum(ch.cum[r][(j + 1) * 20] - ch.cum[r][j * 20] for r in range(i * 20 + 1, i * 20 + 20))
            sc = so = 0
            x, y = Fraction(2 * i + 1, 2), Fraction(2 * j + 1, 2)
            for w, c1, c2 in zip(ch.wsel, ch.q1x, ch.q2x, strict=True):
                e = [abs(c1[m] - (x + Fraction(K7[m], 20) * y)) - (1 + abs(Fraction(K7[m], 20))) / 2 for m in range(7)]
                e += [abs(c2[m] - (y - Fraction(K7[m], 20) * x)) - (1 + abs(Fraction(K7[m], 20))) / 2 for m in range(7)]
                if max(e) <= 0:
                    sc += w
                if max(e) < 0:
                    so += w
            closed.append(lc + sc)
            closed_lines.append(lc)
            opened.append(lo + so)
    return {
        "T": threshold,
        "M": ch.cost,
        "closed_min": min(closed),
        "closed_max": max(closed),
        "closed_below_T": sum(1 for v in closed if v < threshold),
        "closed_lines_only_min": min(closed_lines),
        "closed_lines_only_below_T": sum(1 for v in closed_lines if v < threshold),
        "open_sum": sum(opened),
        "open_sum_at_most_M": sum(opened) <= ch.cost,
        "open_below_T": sum(1 for v in opened if v < threshold),
        "open_min": min(opened),
        "open_max": max(opened),
        "open_best_75_sum": sum(sorted(opened, reverse=True)[:75]),
    }


def leaves(ch: Charges, dump: Path, per_leaf: int, seed: int) -> dict:
    """Exact poses inside dumped leaves: the true payment against the certified bound."""
    rng = random.Random(seed)
    n_leaf = n_pose = 0
    worst = worst_line = None
    near1, near0 = Fraction(999999, 10**6), Fraction(1, 10**6)
    fixed = ((near1, Fraction(0), Fraction(0)), (Fraction(1, 2), Fraction(1), Fraction(1)),
             (near0, Fraction(0), Fraction(1)), (Fraction(1, 10**3), Fraction(1), Fraction(0)),
             (near1, Fraction(0), Fraction(1)), (near1, Fraction(1), Fraction(0)))  # fmt: skip
    for row in dump.read_text().splitlines():
        f = [int(v) for v in row.split()]
        xla, xlb, xha, xhb, yla, ylb, yha, yhb, ja, jb, line_units, credit = f
        n_leaf += 1
        for s in range(per_leaf):
            if s < len(fixed):
                lam, mu, nu = fixed[s]
            else:
                lam = Fraction(rng.randint(1, 999), 1000)
                mu, nu = Fraction(rng.randint(0, 100), 100), Fraction(rng.randint(0, 100), 100)
            target = (Fraction(ja) + (jb - ja) * lam) / D
            m = Fraction(math.tan(math.atan(float(target)) / 2)).limit_denominator(10**13)
            t = 2 * m / (1 - m * m)
            if not (Fraction(ja, D) < t <= Fraction(jb, D)):
                continue
            w = (t * D - ja) / (jb - ja)
            xl, xh = (xla + (xlb - xla) * w) / ONE, (xha + (xhb - xha) * w) / ONE
            yl, yh = (yla + (ylb - yla) * w) / ONE, (yha + (yhb - yha) * w) / ONE
            if xh < xl or yh < yl:
                continue
            x, y = xl + (xh - xl) * mu, yl + (yh - yl) * nu
            lp, sp = ch.payment_hybrid(x, y, m)
            n_pose += 1
            gap = lp + sp - (line_units + credit)
            if worst is None or gap < worst[0]:
                worst = (gap, x, y, t, line_units + credit, lp + sp)
            if worst_line is None or lp - line_units < worst_line:
                worst_line = lp - line_units
    assert worst is not None and worst_line is not None
    return {
        "leaves": n_leaf,
        "poses": n_pose,
        "least_true_minus_certified": float(worst[0]),
        "least_true_line_payment_minus_certified_line_bound": float(worst_line),
        "at": {"x": float(worst[1]), "y": float(worst[2]), "t": float(worst[3]), "certified": worst[4], "true": float(worst[5])},
        "all_true_at_least_certified": bool(worst[0] >= 0 and worst_line >= 0),
    }


def rational_pose(x: float, y: float, t: float):
    m = Fraction(math.tan(math.atan(t) / 2)).limit_denominator(10**12)
    tq, sq = 2 * m / (1 - m * m), (1 + m * m) / (1 - m * m)
    span = (1 + tq) / (2 * sq)
    xq = max(Fraction(x).limit_denominator(10**12), span)
    yq = max(Fraction(y).limit_denominator(10**12), span)
    return xq, yq, m


def search(ch: Charges, threshold: int, n: int, seed: int) -> dict:
    rng = random.Random(seed)
    half = SIDE / 2

    def feasible(x, y, t):
        r = (1 + t) / (2 * math.sqrt(1 + t * t))
        return 1e-6 <= t <= 1 and r <= x <= half and r <= y <= half

    def rand_pose():
        t = rng.choice([rng.random(), rng.random() ** 3, 10 ** rng.uniform(-5, -1)])
        r = (1 + t) / (2 * math.sqrt(1 + t * t))
        mode = rng.random()
        if mode < 0.4:
            x, y = rng.uniform(r, half), rng.uniform(r, half)
        elif mode < 0.7:  # near the walls and the corner
            x, y = r + rng.random() ** 2 * 1.5, rng.choice([r + rng.random() ** 2 * 1.5, rng.uniform(r, half)])
        else:  # near grid positions
            x = min(half, max(r, rng.randint(0, 4) + 0.5 + rng.gauss(0, 0.03)))
            y = min(half, max(r, rng.randint(0, 4) + 0.5 + rng.gauss(0, 0.03)))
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
    xq, yq, m = rational_pose(best[1], best[2], best[3])
    exact = sum(ch.payment_hybrid(xq, yq, m))
    hybrid = [sum(ch.payment_hybrid(*rational_pose(x, y, t))) for _, x, y, t in pool[:40]]
    return {
        "random_poses": n,
        "refinement_evaluations": refined,
        "T": threshold,
        "least_payment_float": best[0],
        "least_minus_T": best[0] - threshold,
        "at": {"x": best[1], "y": best[2], "t": best[3]},
        "exact_pose": {"x": str(xq), "y": str(yq), "half_angle_tangent": str(m)},
        "exact_payment_floor": int(exact // 1),
        "exact_payment_at_least_T": exact >= threshold,
        "poses_below_T": sum(1 for v in pool if v[0] < threshold),
        "least_of_forty_exact_reevaluations": float(min(hybrid)),
        "exact_reevaluations_below_T": sum(1 for v in hybrid if v < threshold),
    }


def fixed_poses(ch: Charges, threshold: int) -> dict:
    """Named poses of control K4, each just inside the board at a rational half-angle tangent."""
    out = {}
    small = Fraction(1, 10**6)
    diag = Fraction(math.tan(math.pi / 8)).limit_denominator(10**12)  # slope just below or at 1
    if 2 * diag / (1 - diag * diag) > 1:
        diag -= Fraction(1, 10**12)
    for name, cx, cy, m in (
        ("axis_corner", 0, 0, small),
        ("axis_wall", 0, Fraction(SIDE, 2), small),
        ("axis_centre", Fraction(SIDE, 2), Fraction(SIDE, 2), small),
        ("diagonal_corner", 0, 0, diag),
        ("diagonal_wall", 0, Fraction(SIDE, 2), diag),
        ("diagonal_centre", Fraction(SIDE, 2), Fraction(SIDE, 2), diag),
    ):
        t, sig = 2 * m / (1 - m * m), (1 + m * m) / (1 - m * m)
        span = (1 + t) / (2 * sig)
        x, y = max(Fraction(cx), span), max(Fraction(cy), span)
        lp, sp = ch.payment_hybrid(x, y, m)
        out[name] = {"lines": float(lp), "selectors": sp, "total_minus_T": float(lp + sp - threshold)}
    out["all_at_least_T"] = all(v["total_minus_T"] >= 0 for v in out.values())
    return out


def main() -> int:
    mode = sys.argv[1]
    if mode == "selftest":
        res = selftest()
    elif mode == "synth":
        res = synth(Path(sys.argv[2]))
    else:
        ch = Charges(Path(sys.argv[2]))
        if mode == "account":
            res = account(ch)
        elif mode == "grid":
            res = grid(ch, int(sys.argv[3]))
        elif mode == "leaves":
            res = leaves(ch, Path(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5]))
        elif mode == "search":
            res = search(ch, int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5]))
        elif mode == "fixed":
            res = fixed_poses(ch, int(sys.argv[3]))
        else:
            raise SystemExit("unknown mode")
    print(json.dumps(res, indent=1, default=str))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
