"""A sampling test of the wall lemma of the note under review in issue 1421 (K7, N5).

For a unit tile U on the contracted board, P is its inverse image under the note's map
Phi = (F, F).  The note claims, tile by tile,

    mu(P) - 1 >= D(P) - loss,

where mu is the measure of issue 1399, D is the note's cost measure, and loss is zero
unless exactly one axis of the tile is interior, in which case the note bounds it by
e H B_j / (lambda - e) (its inequality (7)), H coming from its centring equations (3), (4).

This program computes both sides for sampled tiles:

  mu(P)   with the clean-room evaluator of the 1399 packet, r1399_measure.py (float mode),
          on convex pieces of P;
  D(P)    by the reviewer's own integration of the note's definition;
  H       by solving (3) and (4) as written;
  loss    both as the note's bound with the price table, and directly as
          A_theta(Y) - A_phi(Y) from the strip measure.

and, separately, tests the containment claim of the note's pages 3 to 5: the comparison
square Q lies inside P.

What is approximate.  F is quadratic on the two ramps.  Each ramp is cut into SLABS slabs
and F is replaced on each by its chord, so that the inverse image of a convex polygon is a
union of convex polygons.  The displacement is at most e w / (8 SLABS^2), under 4e-6 here,
and the test allows TOLERANCE.  Where both axes are interior the note's inequality is an
equality on part of the board, so slacks of the size of that displacement, of either sign,
are expected there.  Sampling is evidence, never proof.

Controls.  The cost integrator is checked against the closed form 2 e T S - e^2 T^2 over
the whole board, and the decomposition against the evaluator on rectangles.  N5: with the
line mass perpendicular to the walls removed from mu, the same test must find failing tiles.

No program of the source had been opened when this file was frozen; `prices` is the one
list literal taken out of strip/turn.py by pattern.

Usage:  r1421_tiles.py R1399_PROGRAMS_DIR CHECK_PROGRAM TABLE PRICES.json OUT.json [SCALE]
"""

from __future__ import annotations

import bisect
import importlib.util
import json
import math
import random
import sys
import time
from pathlib import Path
from typing import Any

SLABS = 48
TOLERANCE = 2e-5
RHO = 0.82
Poly = list[tuple[float, float]]

CASES = [
    (28, 1, 1.11, 0.740, 0.010201, 0.041455),
    (29, 1, 1.60, 0.728, 0.006958, 0.026232),
    (30, 1, 2.09, 0.722, 0.005282, 0.018525),
    (31, 2, 2.50, 0.728, 0.004460, 0.027207),
    (31, 1, 2.58, 0.719, 0.004258, 0.013922),
    (32, 2, 2.97, 0.724, 0.003730, 0.021262),
    (32, 1, 3.07, 0.716, 0.003567, 0.010906),
]


def load_module(path: Path, name: str) -> Any:
    spec = importlib.util.spec_from_file_location(name, path)
    assert spec is not None
    assert spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


class Stretch:
    """The note's h and F, and the chord approximation of F on the ramps."""

    def __init__(self, k: int, w: float, d: float, beta: float, e: float, slabs: int = SLABS) -> None:
        self.k, self.w, self.d, self.beta, self.e = k, w, d, beta, e
        self.b = e * beta
        self.lam = 1 - self.b - e
        self.a0 = 12 + RHO
        self.p1, self.p2 = self.a0, self.a0 + w
        self.p3, self.p4 = k - self.a0 - w, k - self.a0
        nodes = [0.0]
        nodes += [self.p1 + w * i / slabs for i in range(slabs)]
        nodes += [self.p2]
        if self.p3 > self.p2:
            nodes += [self.p3]
        nodes += [self.p3 + w * i / slabs for i in range(1, slabs + 1)]
        nodes += [float(k)]
        self.nodes = nodes
        if any(abs(x - round(x)) < 1e-9 for x in nodes[1:-1]):
            raise ValueError("a node of the map lies on a line of the measure")
        self.fn = [self.f(x) for x in nodes]
        self.side = self.fn[-1]
        self.cuts = [12.0, 12 + 2 * d, k - 12 - 2 * d, k - 12.0]

    def h(self, x: float) -> float:
        return max(0.0, min(1.0, (x - self.a0) / self.w, (self.k - self.a0 - x) / self.w))

    def hslope(self, x: float) -> float:
        if self.p1 < x < self.p2:
            return 1 / self.w
        if self.p3 < x < self.p4:
            return -1 / self.w
        return 0.0

    def hint(self, x: float) -> float:
        """The integral of h from 0 to x."""
        w = self.w
        if x <= self.p1:
            return 0.0
        if x <= self.p2:
            return (x - self.p1) ** 2 / (2 * w)
        if x <= self.p3:
            return w / 2 + (x - self.p2)
        if x <= self.p4:
            return w / 2 + (self.p3 - self.p2) + w / 2 - (self.p4 - x) ** 2 / (2 * w)
        return w + self.p3 - self.p2

    def f(self, x: float) -> float:
        return (1 - self.b) * x - self.e * self.hint(x)

    def finv(self, y: float) -> float:
        lo, hi = 0.0, float(self.k)
        for _ in range(70):
            mid = (lo + hi) / 2
            if self.f(mid) < y:
                lo = mid
            else:
                hi = mid
        return (lo + hi) / 2

    def finv_lin(self, y: float) -> float:
        i = min(max(bisect.bisect_right(self.fn, y) - 1, 0), len(self.fn) - 2)
        return self.nodes[i] + (y - self.fn[i]) * (self.nodes[i + 1] - self.nodes[i]) / (self.fn[i + 1] - self.fn[i])

    def alpha(self, x: float) -> float:
        inside = 12 + 2 * self.d <= x <= self.k - 12 - 2 * self.d
        return self.e * self.h(x) + (self.b if inside else 0.0)


def clip(poly: Poly, axis: int, bound: float, keep_below: bool) -> Poly:
    """Sutherland-Hodgman against one axis-parallel half-plane."""
    out: Poly = []
    count = len(poly)
    for i in range(count):
        p, q = poly[i], poly[(i + 1) % count]
        pv, qv = p[axis], q[axis]
        p_in = pv <= bound if keep_below else pv >= bound
        q_in = qv <= bound if keep_below else qv >= bound
        if p_in:
            out.append(p)
        if p_in != q_in:
            t = (bound - pv) / (qv - pv)
            out.append((p[0] + t * (q[0] - p[0]), p[1] + t * (q[1] - p[1])))
    return out


def moments(poly: Poly) -> tuple[float, float, float, float]:
    """Integrals of 1, x, y and x y over the polygon, whatever its orientation."""
    a = mx = my = mxy = 0.0
    count = len(poly)
    for i in range(count):
        (x0, y0), (x1, y1) = poly[i], poly[(i + 1) % count]
        cr = x0 * y1 - x1 * y0
        a += cr
        mx += (x0 + x1) * cr
        my += (y0 + y1) * cr
        mxy += (x0 * y1 + 2 * x0 * y0 + 2 * x1 * y1 + x1 * y0) * cr
    a, mx, my, mxy = a / 2, mx / 6, my / 6, mxy / 24
    if a < 0:
        return -a, -mx, -my, -mxy
    return a, mx, my, mxy


def chord(poly: Poly, y: float) -> tuple[float, float] | None:
    hits: list[float] = []
    count = len(poly)
    for i in range(count):
        (px, py), (qx, qy) = poly[i], poly[(i + 1) % count]
        if (py - y) * (qy - y) <= 0:
            if py == qy:
                hits.extend((px, qx))
            else:
                hits.append(px + (y - py) * (qx - px) / (qy - py))
    if not hits:
        return None
    return min(hits), max(hits)


def pieces(st: Stretch, quad: Poly) -> list[tuple[int, int, Poly]]:
    """Convex pieces of the inverse image of a convex polygon, with their zone indices."""
    out = []
    xs = [p[0] for p in quad]
    i0 = max(bisect.bisect_right(st.fn, min(xs)) - 1, 0)
    i1 = min(bisect.bisect_left(st.fn, max(xs)), len(st.fn) - 1)
    for i in range(i0, i1):
        col = clip(clip(quad, 0, st.fn[i], False), 0, st.fn[i + 1], True)
        if len(col) < 3:
            continue
        ys = [p[1] for p in col]
        j0 = max(bisect.bisect_right(st.fn, min(ys)) - 1, 0)
        j1 = min(bisect.bisect_left(st.fn, max(ys)), len(st.fn) - 1)
        sx = (st.nodes[i + 1] - st.nodes[i]) / (st.fn[i + 1] - st.fn[i])
        for j in range(j0, j1):
            cell = clip(clip(col, 1, st.fn[j], False), 1, st.fn[j + 1], True)
            if len(cell) < 3:
                continue
            sy = (st.nodes[j + 1] - st.nodes[j]) / (st.fn[j + 1] - st.fn[j])
            mapped = [(st.nodes[i] + (x - st.fn[i]) * sx, st.nodes[j] + (y - st.fn[j]) * sy) for x, y in cell]
            out.append((i, j, mapped))
    return out


def mu_of(st: Stretch, m: Any, one: int, parts: list[tuple[int, int, Poly]]) -> float:
    total = 0.0
    for i, j, poly in parts:
        if st.nodes[i] >= 12 and st.nodes[i + 1] <= st.k - 12 and st.nodes[j] >= 12 and st.nodes[j + 1] <= st.k - 12:
            total += moments(poly)[0]  # the centre is plain area: K4
        else:
            total += m.mass_of([(12 * x, 12 * y) for x, y in poly]) / one
    return total


def strip_cost(st: Stretch, poly: Poly, mrow: list[float], ell: dict[int, float]) -> float:
    """Integral of alpha(x) dx (x) eta(dy) over a polygon with 0 < y < 12, alpha affine on it."""
    a, mx, _my, _ = moments(poly)
    if a <= 0:
        return 0.0
    cx = mx / a
    q = st.e * st.hslope(cx)
    p0 = st.alpha(cx) - q * cx
    if p0 == 0 and q == 0:
        return 0.0
    ys = [p[1] for p in poly]
    ylo, yhi = min(ys), max(ys)
    total = 0.0
    for r in range(max(math.floor(12 * ylo), 0), min(math.ceil(12 * yhi), 144)):
        band = clip(clip(poly, 1, r / 12, False), 1, (r + 1) / 12, True)
        if len(band) < 3:
            continue
        ba, bmx, _, _ = moments(band)
        total += mrow[r] * (p0 * ba + q * bmx)
    for i, weight in ell.items():
        if ylo <= i <= yhi:
            hit = chord(poly, float(i))
            if hit is not None:
                xl, xr = hit
                total += weight * (p0 * (xr - xl) + q * (xr * xr - xl * xl) / 2)
    return total


def cost_of(st: Stretch, parts: list[tuple[int, int, Poly]], mrow: list[float], ell: dict[int, float]) -> float:
    """The note's cost measure of the union of the pieces."""
    k = st.k
    total = 0.0
    for _i, _j, poly in parts:
        subs = [poly]
        for axis in (0, 1):
            vals = [p[axis] for p in poly]
            lo, hi = min(vals), max(vals)
            for cut in st.cuts:
                if lo < cut < hi:
                    nxt = []
                    for s in subs:
                        for keep in (True, False):
                            part = clip(s, axis, cut, keep)
                            if len(part) >= 3:
                                nxt.append(part)
                    subs = nxt
        for s in subs:
            a, mx, my, mxy = moments(s)
            if a <= 1e-18:
                continue
            cx, cy = mx / a, my / a
            xin, yin = 12 < cx < k - 12, 12 < cy < k - 12
            if xin and yin:
                q, r = st.e * st.hslope(cx), st.e * st.hslope(cy)
                p0, r0 = st.alpha(cx) - q * cx, st.alpha(cy) - r * cy
                total += p0 * a + q * mx + r0 * a + r * my
                total -= p0 * r0 * a + p0 * r * my + q * r0 * mx + q * r * mxy
            elif xin:
                low = s if cy < 12 else [(x, k - y) for x, y in s]
                total += strip_cost(st, low, mrow, ell)
            elif yin:
                low = [(y, x) for x, y in s] if cx < 12 else [(y, k - x) for x, y in s]
                total += strip_cost(st, low, mrow, ell)
    return total


def centre(st: Stretch, x_int: float, psi: float) -> tuple[float, float, float]:
    """Solve the note's (3) and (4): returns theta, Z, H for an interior axis at X, angle psi."""

    def shifted(theta: float) -> tuple[float, float, float]:
        c, s = math.cos(theta), math.sin(theta)
        a = c - s
        if a <= 1e-12:
            return x_int, st.h(x_int), 0.0
        u = 1 - s / c
        fx = st.f(x_int)

        def balance(z: float) -> tuple[float, float]:
            big_h = (st.hint(z + a / 2) - st.hint(z - a / 2)) / a
            base = 2 * (fx - st.f(z)) / st.e
            hz = st.hint(z)
            cands = [-a, a]
            level = u * big_h  # stationary where h = u H
            for xs in (st.a0 + st.w * level, st.k - st.a0 - st.w * level):
                v = 2 * (xs - z)
                if -a < v < a:
                    cands.append(v)
            vals = [u * big_h * v - base - 2 * (st.hint(z + v / 2) - hz) for v in cands]
            return max(vals) + min(vals), big_h

        lo, hi = x_int - 0.2, x_int + 0.2
        for _ in range(60):
            mid = (lo + hi) / 2
            if balance(mid)[0] < 0:
                lo = mid
            else:
                hi = mid
        z = (lo + hi) / 2
        big_h = balance(z)[1]
        turn = st.e * big_h * s * a / (1 - st.b - st.e * big_h * c * a)
        return z, big_h, turn

    if psi <= 0:
        z, big_h, _ = shifted(0.0)
        return 0.0, z, big_h
    lo, hi = 0.0, psi
    for _ in range(50):
        mid = (lo + hi) / 2
        if mid + math.atan(shifted(mid)[2]) < psi:
            lo = mid
        else:
            hi = mid
    theta = (lo + hi) / 2
    z, big_h, _ = shifted(theta)
    return theta, z, big_h


def unit_square(xc: float, yc: float, phi: float, half: float = 0.5) -> Poly:
    c, s = math.cos(phi), math.sin(phi)
    return [(xc + half * (sx * c - sy * s), yc + half * (sx * s + sy * c))
            for sx, sy in ((1, 1), (-1, 1), (-1, -1), (1, -1))]  # fmt: skip


class Tester:
    def __init__(self, st: Stretch, m: Any, one: int, check: Any, eta: dict[str, Any], prices: list[int]) -> None:
        self.st, self.m, self.one, self.check, self.prices = st, m, one, check, prices
        self.mrow = [v / 2**32 for v in eta["mrow"]]
        self.ell = {i: v / 2**32 for i, v in eta["ell"].items()}
        self.jumps, _ = check.eta_data(eta)

    def tile(self, xc: float, yc: float, phi: float) -> dict[str, Any] | None:
        st = self.st
        quad = unit_square(xc, yc, phi)
        if any(not (1e-9 < x < st.side - 1e-9 and 1e-9 < y < st.side - 1e-9) for x, y in quad):
            return None
        parts = pieces(st, quad)
        mu = mu_of(st, self.m, self.one, parts)
        cost = cost_of(st, parts, self.mrow, self.ell)
        xs, ys = [p[0] for p in quad], [p[1] for p in quad]
        int_x = st.finv_lin(min(xs)) >= 12 and st.finv_lin(max(xs)) <= st.k - 12
        int_y = st.finv_lin(min(ys)) >= 12 and st.finv_lin(max(ys)) <= st.k - 12
        big_x, big_y = st.finv(xc), st.finv(yc)
        loss_price = loss_direct = big_h = theta = 0.0
        psi = math.fmod(phi, math.pi / 2)
        psi0 = min(psi, math.pi / 2 - psi)
        if int_x != int_y:
            x_int, y_non = (big_x, big_y) if int_x else (big_y, big_x)
            theta, _z, big_h = centre(st, x_int, psi0)
            height = min(y_non, st.k - y_non)
            price = self.prices[min(int(16 * height), 207)] / 1000
            loss_price = st.e * big_h * price / (st.lam - st.e)
            loss_direct = (self.check.a_gamma(height, math.sin(theta), math.cos(theta), self.jumps, self.ell)
                           - self.check.a_gamma(height, math.sin(psi0), math.cos(psi0), self.jumps, self.ell))  # fmt: skip
        return {
            "x": xc, "y": yc, "phi": phi, "interior": [int_x, int_y], "mu": mu, "cost": cost,
            "H": big_h, "theta": theta, "psi0": psi0, "loss_price": loss_price, "loss_direct": loss_direct,
            "slack_direct": mu - 1 - cost + loss_direct, "slack_price": mu - 1 - cost + loss_price,
        }  # fmt: skip

    def descend(self, start: dict[str, Any], key: str) -> dict[str, Any]:
        best = start
        steps = [0.02, 0.02, 0.02]
        for _ in range(40):
            moved = False
            for axis in range(3):
                for sign in (1, -1):
                    pos = [best["x"], best["y"], best["phi"]]
                    pos[axis] += sign * steps[axis]
                    if not 0 <= pos[2] < math.pi / 2:
                        continue
                    got = self.tile(pos[0], pos[1], pos[2])
                    if got is not None and got[key] < best[key] - 1e-12:
                        best, moved = got, True
            if not moved:
                steps = [s / 2 for s in steps]
                if steps[0] < 1e-5:
                    break
        return best


def containment(st: Stretch, big_x: float, big_y: float, psi: float, interior: bool) -> dict[str, float]:
    """Least clearance of Phi(Q) inside U, with the note's shift and turn, and without them."""
    if interior:
        theta, z, _h = centre(st, big_x, psi)
    else:
        theta, z = psi, big_x
    ucx, ucy = st.f(big_x), st.f(big_y)
    c, s = math.cos(psi), math.sin(psi)

    def clearance(qx: float, qy: float, angle: float) -> float:
        quad = unit_square(qx, qy, angle)
        worst = 1.0
        for i in range(4):
            (x0, y0), (x1, y1) = quad[i], quad[(i + 1) % 4]
            for t in range(41):
                px, py = x0 + (x1 - x0) * t / 40, y0 + (y1 - y0) * t / 40
                dx, dy = st.f(px) - ucx, st.f(py) - ucy
                worst = min(worst, 0.5 - max(abs(c * dx + s * dy), abs(-s * dx + c * dy)))
        return worst

    return {"with_shift_and_turn": clearance(z, big_y, theta),
            "turn_without_shift": clearance(big_x, big_y, theta),
            "no_shift_no_turn": clearance(big_x, big_y, psi),
            "shift": z - big_x, "turn": psi - theta}  # fmt: skip


def self_tests(st: Stretch, m: Any, one: int, mrow: list[float], ell: dict[int, float], r0: float) -> dict[str, Any]:
    k = st.k
    coarse = Stretch(k, st.w, st.d, st.beta, st.e, slabs=8)
    parts = [(i, j, [(coarse.nodes[i], coarse.nodes[j]), (coarse.nodes[i + 1], coarse.nodes[j]),
                     (coarse.nodes[i + 1], coarse.nodes[j + 1]), (coarse.nodes[i], coarse.nodes[j + 1])])
             for i in range(len(coarse.nodes) - 1) for j in range(len(coarse.nodes) - 1)]  # fmt: skip
    total = cost_of(coarse, parts, mrow, ell)
    big_w = k - 24 - 2 * RHO - st.w
    big_t = big_w + st.beta * (k - 24 - 4 * st.d)
    big_s = k - 24 + 2 * r0
    closed = 2 * st.e * big_t * big_s - (st.e * big_t) ** 2
    lo, hi = (11.3, 0.2), (k - 11.3, 3.1)  # both ends where F is linear, across both ramps
    rect = [(st.f(lo[0]), st.f(lo[1])), (st.f(hi[0]), st.f(lo[1])), (st.f(hi[0]), st.f(hi[1])), (st.f(lo[0]), st.f(hi[1]))]
    by_pieces = mu_of(st, m, one, pieces(st, rect))
    direct = m.mass_of([(12 * lo[0], 12 * lo[1]), (12 * hi[0], 12 * lo[1]), (12 * hi[0], 12 * hi[1]),
                        (12 * lo[0], 12 * hi[1])]) / one  # fmt: skip
    return {"cost_of_the_board": total, "closed_form_2eTS_minus_e2T2": closed,
            "cost_difference": total - closed, "rectangle_by_pieces": by_pieces,
            "rectangle_direct": direct, "rectangle_difference": by_pieces - direct,
            "passed": abs(total - closed) < 1e-9 and abs(by_pieces - direct) < 1e-9}  # fmt: skip


def sample_positions(st: Stretch, rng: random.Random, scale: float) -> list[tuple[str, float, float, float]]:
    k, side = st.k, st.side
    out: list[tuple[str, float, float, float]] = []
    quarter = math.pi / 4

    def angle() -> float:
        pick = rng.random()
        if pick < 0.3:
            return rng.uniform(0, 0.12)
        if pick < 0.45:
            return rng.uniform(quarter - 0.12, quarter + 0.12)
        if pick < 0.55:
            return rng.uniform(math.pi / 2 - 0.12, math.pi / 2 - 1e-6)
        return rng.uniform(0, math.pi / 2 - 1e-6)

    ramp_lo, ramp_hi = st.f(st.a0 - 1.2), st.f(st.p2 + 1.2)
    for _ in range(int(900 * scale)):  # the wall strip, across the ramp and the plateau
        x = rng.uniform(ramp_lo, ramp_hi) if rng.random() < 0.7 else rng.uniform(ramp_lo, side / 2)
        out.append(("strip", x, rng.uniform(0.5, 13.7), angle()))
    for _ in range(int(350 * scale)):  # against the wall
        x = rng.uniform(st.f(11.0), side / 2)
        phi = angle()
        reach = (abs(math.cos(phi)) + abs(math.sin(phi))) / 2
        out.append(("on the wall", x, reach + rng.choice([1e-6, 1e-3, 0.01, 0.05, 0.2]), phi))
    for _ in range(int(120 * scale)):  # upright, on the wall, every phase of the period
        x = st.f(12.6) + rng.uniform(0, 3.0)
        out.append(("upright on the wall", x, 0.5 + rng.choice([1e-7, 1e-4, 1e-2]), 0.0))
    for _ in range(int(120 * scale)):  # the transposed strip and the far walls
        x = rng.uniform(ramp_lo, ramp_hi)
        y = rng.uniform(0.5, 13.7)
        phi = angle()
        pick = rng.random()
        if pick < 0.34:
            out.append(("left strip", y, x, phi))
        elif pick < 0.67:
            out.append(("top strip", side - x, side - y, phi))
        else:
            out.append(("right strip", side - y, x, phi))
    for _ in range(int(350 * scale)):  # a corner
        out.append(("corner", rng.uniform(0.5, 14.2), rng.uniform(0.5, 14.2), angle()))
    for _ in range(int(60 * scale)):  # the centre
        out.append(("centre", rng.uniform(st.f(13.6), st.f(k - 13.6)), rng.uniform(st.f(13.6), st.f(k - 13.6)), angle()))
    return out


def run_case(r1399: Any, check: Any, table: Path, prices: list[int], case: tuple[Any, ...],
             scale: float, seed: int) -> dict[str, Any]:  # fmt: skip
    k, j, w, d, beta, e = case
    m = r1399.load(table, k)
    eta = check.strip_measure(m)
    st = Stretch(k, w, d, beta, e)
    tester = Tester(st, m, r1399.ONE, check, eta, prices)
    out: dict[str, Any] = {"k": k, "j": j, "n": k * k - 8 - j, "w": w, "d": d, "beta": beta, "e": e,
                           "slabs": SLABS, "tolerance": TOLERANCE}  # fmt: skip
    out["self_tests"] = self_tests(st, m, r1399.ONE, tester.mrow, tester.ell, float(eta["R0"]))
    rng = random.Random(seed)
    kinds: dict[str, dict[str, Any]] = {}
    results: list[dict[str, Any]] = []
    bound_seven_violations = 0
    worst_seven = 0.0
    for kind, x, y, phi in sample_positions(st, rng, scale):
        got = tester.tile(x, y, phi)
        if got is None:
            continue
        got["kind"] = kind
        results.append(got)
        label = {(True, True): "both axes interior", (False, False): "neither axis interior"}.get(
            (got["interior"][0], got["interior"][1]), "one axis interior")  # fmt: skip
        for name in (kind, label):
            row = kinds.setdefault(name, {"tiles": 0, "least_slack_direct": 9.0, "least_slack_price": 9.0, "below": 0})
            row["tiles"] += 1
            row["least_slack_direct"] = min(row["least_slack_direct"], got["slack_direct"])
            row["least_slack_price"] = min(row["least_slack_price"], got["slack_price"])
            if got["slack_direct"] < -TOLERANCE or got["slack_price"] < -TOLERANCE:
                row["below"] += 1
        excess = got["loss_direct"] - got["loss_price"]
        worst_seven = max(worst_seven, excess)
        if excess > 1e-9:
            bound_seven_violations += 1
    out["tiles"] = len(results)
    out["by_kind"] = kinds
    out["inequality_7_sampled_violations"] = bound_seven_violations
    out["inequality_7_largest_direct_minus_bound"] = worst_seven
    turned = [r for r in results if r["loss_direct"] > 0]
    out["tiles_that_turn"] = len(turned)
    out["largest_loss_direct"] = max((r["loss_direct"] for r in turned), default=0.0)
    out["largest_loss_bound"] = max((r["loss_price"] for r in results), default=0.0)
    out["largest_ratio_direct_to_bound"] = max((r["loss_direct"] / r["loss_price"] for r in turned
                                                if r["loss_price"] > 1e-7), default=0.0)  # fmt: skip
    results.sort(key=lambda r: r["slack_direct"])
    starts = []
    for flags, count in (((True, False), 2), ((False, True), 2), ((False, False), 3), ((True, True), 1)):
        starts += [r for r in results if tuple(r["interior"]) == flags][:count]
    descents = []
    for start in starts:
        end = tester.descend(start, "slack_direct")
        descents.append({"from": {key: start[key] for key in ("kind", "x", "y", "phi", "slack_direct")},
                         "to": {key: end[key] for key in ("x", "y", "phi", "interior", "mu", "cost", "H",
                                                          "loss_direct", "loss_price", "slack_direct",
                                                          "slack_price")}})  # fmt: skip
    out["descents"] = descents
    out["least_slack_direct_after_descent"] = min(d["to"]["slack_direct"] for d in descents)
    out["least_slack_price_sampled"] = min(r["slack_price"] for r in results)
    out["passed"] = (out["self_tests"]["passed"] and all(row["below"] == 0 for row in kinds.values())
                     and out["least_slack_direct_after_descent"] >= -TOLERANCE
                     and bound_seven_violations == 0)  # fmt: skip
    # Containment, in the note's local axes: x interior, y near the lower wall.
    cont = {"samples": 0, "least_clearance": 1.0, "least_at": None, "fails_without_the_shift": 0,
            "fails_with_no_shift_and_no_turn": 0, "largest_shift": 0.0, "largest_turn": 0.0,
            "neither_samples": 0, "neither_least_clearance": 1.0}  # fmt: skip
    for _ in range(int(1500 * scale)):
        psi = rng.choice([rng.uniform(0, math.pi / 4), rng.uniform(0, 0.3), rng.uniform(0.2, 0.6)])
        reach = (math.cos(psi) + math.sin(psi)) / (2 * st.lam)
        big_x = rng.uniform(12 + reach, min(st.p2 + 1.0, k - 12 - reach))
        big_y = rng.uniform(reach * st.lam / (1 - st.b) + 1e-6, 12 + reach * 0.999)
        got = containment(st, big_x, big_y, psi, True)
        cont["samples"] += 1
        if got["with_shift_and_turn"] < cont["least_clearance"]:
            cont["least_clearance"] = got["with_shift_and_turn"]
            cont["least_at"] = {"X": big_x, "Y": big_y, "angle": psi, **got}
        cont["fails_without_the_shift"] += got["turn_without_shift"] < 0
        cont["fails_with_no_shift_and_no_turn"] += got["no_shift_no_turn"] < 0
        cont["largest_shift"] = max(cont["largest_shift"], abs(got["shift"]))
        cont["largest_turn"] = max(cont["largest_turn"], got["turn"])
    for _ in range(int(500 * scale)):
        psi = rng.uniform(0, math.pi / 4)
        reach = (math.cos(psi) + math.sin(psi)) / (2 * st.lam)
        lo = reach * st.lam / (1 - st.b) + 1e-6
        got = containment(st, rng.uniform(lo, 12 + reach * 0.999), rng.uniform(lo, 12 + reach * 0.999), psi, False)
        cont["neither_samples"] += 1
        cont["neither_least_clearance"] = min(cont["neither_least_clearance"], got["with_shift_and_turn"])
    cont["shift_bound_3e_over_16_w_lambda"] = 3 * e / (16 * w * st.lam)
    cont["passed"] = (cont["least_clearance"] > 0 and cont["neither_least_clearance"] > 0
                      and cont["largest_shift"] <= cont["shift_bound_3e_over_16_w_lambda"] + 1e-12)  # fmt: skip
    out["containment"] = cont
    out["passed"] = out["passed"] and cont["passed"]
    return out


def run_planted(r1399: Any, check: Any, table: Path, prices: list[int], case: tuple[Any, ...],
                scale: float, seed: int) -> dict[str, Any]:  # fmt: skip
    """N5: the same test on a measure without the line mass perpendicular to the walls."""
    k, _j, w, d, beta, e = case
    m = r1399.load(table, k)
    eta = check.strip_measure(m)
    removed = 0
    vline = {}
    for index, row in m.vline.items():
        if 12 <= index <= k - 12:
            removed += sum(row)
            vline[index] = [0] * len(row)
        else:
            vline[index] = list(row)
    planted = r1399.Measure(k, m.area, vline)
    st = Stretch(k, w, d, beta, e)
    tester = Tester(st, planted, r1399.ONE, check, eta, prices)
    rng = random.Random(seed)
    below = total = 0
    least = 9.0
    for _kind, x, y, phi in sample_positions(st, rng, scale):
        got = tester.tile(x, y, phi)
        if got is None:
            continue
        total += 1
        least = min(least, got["slack_price"])
        below += got["slack_price"] < -TOLERANCE
    return {"k": k, "line_mass_removed_in_units_of_2^-32_per_cell": removed, "tiles": total,
            "tiles_below_the_claim": below, "least_slack_price": least, "test_can_fail": below > 0}  # fmt: skip


def main(argv: list[str]) -> int:
    r1399 = load_module(Path(argv[1]) / "r1399_measure.py", "r1399_measure")
    check = load_module(Path(argv[2]), "r1421_check")
    table, prices, out_path = Path(argv[3]), json.loads(Path(argv[4]).read_text()), Path(argv[5])
    scale = float(argv[6]) if len(argv) > 6 else 1.0
    started = time.process_time()
    result: dict[str, Any] = {"cases": []}
    for number, case in enumerate(CASES):
        got = run_case(r1399, check, table, prices, case, scale, 14210 + number)
        result["cases"].append(got)
        sys.stdout.write(f"n={got['n']} tiles={got['tiles']} least_direct={got['least_slack_direct_after_descent']:.3e} "
                         f"least_price={got['least_slack_price_sampled']:.3e} "
                         f"containment={got['containment']['least_clearance']:.3e} passed={got['passed']} "
                         f"cpu={time.process_time() - started:.0f}s\n")  # fmt: skip
        sys.stdout.flush()
    result["N5_planted"] = run_planted(r1399, check, table, prices, CASES[0], scale * 0.5, 14219)
    result["tiles_total"] = sum(c["tiles"] for c in result["cases"])
    result["containment_samples_total"] = sum(c["containment"]["samples"] + c["containment"]["neither_samples"]
                                              for c in result["cases"])  # fmt: skip
    result["all_passed"] = all(c["passed"] for c in result["cases"]) and result["N5_planted"]["test_can_fail"]
    result["cpu_seconds"] = round(time.process_time() - started, 1)
    out_path.write_text(json.dumps(result, indent=1) + "\n", encoding="utf-8")
    sys.stdout.write(json.dumps({k: v for k, v in result.items() if k != "cases"}, indent=1) + "\n")
    return 0 if result["all_passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
