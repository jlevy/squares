"""Lane r1228: the assembled periodic density of issue 1228 on concrete boards, and probes.

Clean-room: written from Section 2 of the paper (papers/how-little-can-half-a-unit-cost.tex
at f87a048) before any program of the source was read. It reads field8.txt or
field16.txt as data.

DECIDES, exactly, for each board a x b given (a, b half-integers with a - 2T, b - 2T
integers at least 2):
  - the base cells (four corners in inward coordinates, the wall periods, the central
    rectangle) tile the board: their areas sum to ab and no two overlap;
  - the total mass of the assembled density, supplements included, equals ab - sigma;
  - the density is at least one on the central rectangle.

PROBES, which decide nothing: tile masses by midpoint quadrature (float) at random
poses near the walls, then local descent from the lowest, then the lowest few
evaluated exactly by clipping the tile, a rational rotation, against every cell it
meets. A probe below 1 would be a counterexample to the paper's claim on that board;
probes at or above 1 prove nothing.

Usage:
    python3 -I r1228_assemble.py FIELD.txt K A B OUT.json [--seed S] [--poses N]
        [--descents D] [--exact E] [--zero-corner] [--beta-zero]
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import time
from fractions import Fraction as F
from pathlib import Path

import numpy as np

DUNIT = 10**10
PAPER = {8: (42, F(21, 4), F("0.0007"), F("5.2518716919")), 16: (116, F(29, 4), F("0.00056"), F("5.7503345627171875"))}


def tok(v: F) -> str:
    return str(v.numerator) if v.denominator == 1 else f"{v.numerator}/{v.denominator}"


def read_field(path: Path, K: int, m: int) -> tuple[list[list[int]], list[list[int]]]:
    rows = [[int(v) for v in line.split(" ")] for line in path.read_text(encoding="ascii").split("\n") if line]
    corner, wall = rows[:m], rows[m:]
    assert len(corner) == m and len(wall) == m
    assert all(len(r) == m for r in corner) and all(len(r) == K for r in wall)
    return corner, wall


class Board:
    """The base density on the K-grid of [0, a] x [0, b], in units of 10^-10, and the supplements."""

    def __init__(self, corner: list[list[int]], wall: list[list[int]], K: int, a: F, b: F, beta: F, zero_corner: bool = False) -> None:
        m, T, _, _ = PAPER[K]
        self.K, self.m, self.T, self.a, self.b, self.beta = K, m, T, a, b, beta
        nx, ny = a * K, b * K
        assert nx.denominator == 1 and ny.denominator == 1
        self.nx, self.ny = int(nx), int(ny)
        p, r = a - 2 * T, b - 2 * T
        assert p.denominator == 1 and r.denominator == 1 and p >= 2 and r >= 2
        self.p, self.r = int(p), int(r)
        g = np.full((self.nx, self.ny), -1, dtype=np.int64)  # g[ix, iy]
        owner = np.zeros((self.nx, self.ny), dtype=np.int64)  # how many pieces claim the cell
        nx_, ny_ = self.nx, self.ny

        def put(ix: int, iy: int, v: int) -> None:
            g[ix, iy] = v
            owner[ix, iy] += 1

        for i in range(m):  # four corners, inward coordinates (i, j); corner symmetric
            for j in range(m):
                v = 0 if zero_corner else corner[i][j]
                put(i, j, v)
                put(nx_ - 1 - i, j, v)
                put(i, ny_ - 1 - j, v)
                put(nx_ - 1 - i, ny_ - 1 - j, v)
        for q in range(self.p):  # bottom and top walls: depth row i, phase column c
            for c in range(K):
                ix = m + q * K + c
                for i in range(m):
                    put(ix, i, wall[i][c])
                    put(ix, ny_ - 1 - i, wall[i][c])
        for q in range(self.r):  # left and right walls
            for c in range(K):
                iy = m + q * K + c
                for i in range(m):
                    put(i, iy, wall[i][c])
                    put(nx_ - 1 - i, iy, wall[i][c])
        for ix in range(m, nx_ - m):  # central rectangle, density one
            for iy in range(m, ny_ - m):
                put(ix, iy, DUNIT)
        self.grid = g
        self.owner = owner
        R = T + F(3, 2)
        self.R = R
        self.supp = [(F(0), F(0), R, R), (a - R, F(0), a, R), (F(0), b - R, R, b), (a - R, b - R, a, b)]

    def tiling_ok(self) -> bool:
        return bool((self.owner == 1).all() and (self.grid >= 0).all())

    def total(self) -> F:
        base = F(int(self.grid.sum()), DUNIT * self.K * self.K)
        supp = sum(((x1 - x0) * (y1 - y0) * self.beta for x0, y0, x1, y1 in self.supp), F(0))
        return base + supp

    def central_at_least_one(self) -> bool:
        m = self.m
        return bool((self.grid[m : self.nx - m, m : self.ny - m] >= DUNIT).all())

    # ------------------------------------------------------------ float probes

    def density_points(self, x: np.ndarray, y: np.ndarray) -> np.ndarray:
        K = self.K
        a, b = float(self.a), float(self.b)
        inside = (x >= 0) & (x < a) & (y >= 0) & (y < b)
        ix = np.clip(np.floor(x * K).astype(np.int64), 0, self.nx - 1)
        iy = np.clip(np.floor(y * K).astype(np.int64), 0, self.ny - 1)
        d = self.grid[ix, iy].astype(np.float64) / DUNIT
        beta = float(self.beta)
        for x0, y0, x1, y1 in self.supp:
            d = d + beta * ((x >= float(x0)) & (x < float(x1)) & (y >= float(y0)) & (y < float(y1)))
        return np.where(inside, d, 0.0)

    def masses(self, cx: np.ndarray, cy: np.ndarray, th: np.ndarray, nq: int) -> np.ndarray:
        """Midpoint quadrature with nq x nq points per tile, vectorized over poses."""
        u = (np.arange(nq) + 0.5) / nq - 0.5
        uu, vv = np.meshgrid(u, u, indexing="ij")
        uu, vv = uu.ravel(), vv.ravel()
        c, s = np.cos(th)[:, None], np.sin(th)[:, None]
        px = cx[:, None] + c * uu[None, :] - s * vv[None, :]
        py = cy[:, None] + s * uu[None, :] + c * vv[None, :]
        return self.density_points(px, py).mean(axis=1)

    def half_width(self, th: np.ndarray) -> np.ndarray:
        return 0.5 * (np.abs(np.cos(th)) + np.abs(np.sin(th)))

    # ------------------------------------------------------------ exact evaluation

    def exact_mass(self, cx: F, cy: F, t: F) -> F:
        """The tile at centre (cx, cy), direction ((1 - t^2), 2t)/(1 + t^2): exact clipped mass."""
        c, s = (1 - t * t) / (1 + t * t), 2 * t / (1 + t * t)
        h = F(1, 2)
        poly = [(cx + h * (su * c - sv * s), cy + h * (su * s + sv * c)) for su, sv in ((1, 1), (-1, 1), (-1, -1), (1, -1))]
        xs, ys = [q[0] for q in poly], [q[1] for q in poly]
        K = self.K
        total = F(0)
        ix0, ix1 = max(0, math.floor(min(xs) * K)), min(self.nx - 1, math.floor(max(xs) * K))
        iy0, iy1 = max(0, math.floor(min(ys) * K)), min(self.ny - 1, math.floor(max(ys) * K))
        for ix in range(ix0, ix1 + 1):
            for iy in range(iy0, iy1 + 1):
                v = int(self.grid[ix, iy])
                if v == 0:
                    continue
                area = clip_area(poly, F(ix, K), F(ix + 1, K), F(iy, K), F(iy + 1, K))
                if area:
                    total += area * F(v, DUNIT)
        for x0, y0, x1, y1 in self.supp:
            area = clip_area(poly, x0, x1, y0, y1)
            total += area * self.beta
        return total

    def inside(self, cx: F, cy: F, t: F) -> bool:
        c, s = (1 - t * t) / (1 + t * t), 2 * t / (1 + t * t)
        hw = (abs(c) + abs(s)) / 2
        return hw <= cx <= self.a - hw and hw <= cy <= self.b - hw


def clip_area(poly: list[tuple[F, F]], x0: F, x1: F, y0: F, y1: F) -> F:
    """Area of a convex polygon intersected with [x0, x1] x [y0, y1], exact (Sutherland-Hodgman)."""
    for axis, bound, keep_below in ((0, x1, True), (0, x0, False), (1, y1, True), (1, y0, False)):
        out: list[tuple[F, F]] = []
        count = len(poly)
        for i in range(count):
            p, q = poly[i], poly[(i + 1) % count]
            pin = p[axis] <= bound if keep_below else p[axis] >= bound
            qin = q[axis] <= bound if keep_below else q[axis] >= bound
            if pin:
                out.append(p)
            if pin != qin:
                lam = (bound - p[axis]) / (q[axis] - p[axis])
                out.append((p[0] + lam * (q[0] - p[0]), p[1] + lam * (q[1] - p[1])))
        poly = out
        if len(poly) < 3:
            return F(0)
    acc = F(0)
    for i in range(len(poly)):
        p, q = poly[i], poly[(i + 1) % len(poly)]
        acc += p[0] * q[1] - q[0] * p[1]
    return abs(acc) / 2


def rational_tangent(theta: float) -> F:
    """A rational t with 2 atan t close to theta, theta in [0, pi/2)."""
    return F(math.tan(theta / 2)).limit_denominator(10**6)


def probe(board: Board, rng: np.random.Generator, poses: int, descents: int, exact_count: int, near: float) -> dict[str, object]:
    a, b = float(board.a), float(board.b)
    started = time.time()
    # centres within `near` of some wall, angles uniform in [0, pi/2)
    th = rng.uniform(0, math.pi / 2, poses)
    hw = board.half_width(th)
    side = rng.integers(0, 4, poses)
    along = rng.uniform(0, 1, poses)
    depth = rng.uniform(0, 1, poses) * near
    cx = np.where(side == 0, hw + depth, np.where(side == 1, a - hw - depth, hw + along * (a - 2 * hw)))
    cy = np.where(side == 2, hw + depth, np.where(side == 3, b - hw - depth, hw + along * (b - 2 * hw)))
    cx = np.clip(cx, hw, a - hw)
    cy = np.clip(cy, hw, b - hw)
    vals = np.concatenate([board.masses(cx[i : i + 2000], cy[i : i + 2000], th[i : i + 2000], 48) for i in range(0, poses, 2000)])
    order = np.argsort(vals)[:descents]
    found: list[tuple[float, float, float, float]] = []
    for idx in order:
        x, y, t0 = float(cx[idx]), float(cy[idx]), float(th[idx])
        best = float(board.masses(np.array([x]), np.array([y]), np.array([t0]), 96)[0])
        step = [0.05, 0.05, 0.02]
        for _ in range(60):
            improved = False
            for dim in range(3):
                for sign in (1, -1):
                    nxp, nyp, ntp = x, y, t0
                    if dim == 0:
                        nxp += sign * step[0]
                    elif dim == 1:
                        nyp += sign * step[1]
                    else:
                        ntp = (ntp + sign * step[2]) % (math.pi / 2)
                    w = float(board.half_width(np.array([ntp]))[0])
                    nxp, nyp = min(max(nxp, w), a - w), min(max(nyp, w), b - w)
                    v = float(board.masses(np.array([nxp]), np.array([nyp]), np.array([ntp]), 96)[0])
                    if v < best:
                        best, x, y, t0, improved = v, nxp, nyp, ntp, True
            if not improved:
                step = [st / 2 for st in step]
                if max(step) < 1e-4:
                    break
        found.append((best, x, y, t0))
    found.sort()
    exact_rows = []
    for est, x, y, t0 in found[:exact_count]:
        t = rational_tangent(t0)
        c, s = (1 - t * t) / (1 + t * t), 2 * t / (1 + t * t)
        hwf = (abs(c) + abs(s)) / 2
        X = min(max(F(x).limit_denominator(10**8), hwf), board.a - hwf)
        Y = min(max(F(y).limit_denominator(10**8), hwf), board.b - hwf)
        assert board.inside(X, Y, t)
        val = board.exact_mass(X, Y, t)
        exact_rows.append({"estimate": est, "centre": [tok(X), tok(Y)], "tangent": tok(t), "degrees": math.degrees(2 * math.atan(float(t))), "exact": tok(val), "exact_float": float(val), "below_one": val < 1})
    exact_rows.sort(key=lambda r: r["exact_float"])
    return {
        "poses": poses,
        "near_walls": near,
        "least_sampled_estimate": float(vals.min()),
        "descents": descents,
        "least_descended_estimate": found[0][0] if found else None,
        "exact": exact_rows,
        "least_exact": exact_rows[0]["exact_float"] if exact_rows else None,
        "any_exact_below_one": any(r["below_one"] for r in exact_rows),
        "seconds": round(time.time() - started, 1),
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("field")
    ap.add_argument("K", type=int)
    ap.add_argument("a")
    ap.add_argument("b")
    ap.add_argument("out")
    ap.add_argument("--seed", type=int, default=1228)
    ap.add_argument("--poses", type=int, default=40000)
    ap.add_argument("--descents", type=int, default=40)
    ap.add_argument("--exact", type=int, default=12)
    ap.add_argument("--near", type=float, default=0.0, help="probe centres within this of a wall (default T + 1)")
    ap.add_argument("--zero-corner", action="store_true")
    ap.add_argument("--beta-zero", action="store_true")
    args = ap.parse_args()
    K = args.K
    m, T, beta, sigma = PAPER[K]
    if args.beta_zero:
        beta = F(0)
    a, b = F(args.a), F(args.b)
    path = Path(args.field)
    corner, wall = read_field(path, K, m)
    board = Board(corner, wall, K, a, b, beta, zero_corner=args.zero_corner)
    total = board.total()
    doc: dict[str, object] = {
        "program": "r1228_assemble.py",
        "field": path.name,
        "field_sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
        "K": K, "a": tok(a), "b": tok(b), "beta": tok(beta),
        "zero_corner": args.zero_corner, "beta_zero": args.beta_zero,
        "periods": [board.p, board.r],
        "tiling_ok": board.tiling_ok(),
        "total": tok(total),
        "ab_minus_sigma": tok(a * b - sigma),
        "total_is_ab_minus_sigma": total == a * b - sigma,
        "central_at_least_one": board.central_at_least_one(),
    }  # fmt: skip
    rng = np.random.default_rng(args.seed)
    near = args.near if args.near > 0 else float(T) + 1.0
    doc["probe"] = probe(board, rng, args.poses, args.descents, args.exact, near)
    doc["seed"] = args.seed
    Path(args.out).write_text(json.dumps(doc, indent=1) + "\n")
    pr = doc["probe"]
    assert isinstance(pr, dict)
    print(f"ASSEMBLE K={K} {tok(a)}x{tok(b)} tiling={doc['tiling_ok']} total_ok={doc['total_is_ab_minus_sigma']} "
          f"central={doc['central_at_least_one']} least_sampled={pr['least_sampled_estimate']:.6f} "
          f"least_exact={pr['least_exact']} below_one={pr['any_exact_below_one']} ({pr['seconds']} s)")  # fmt: skip
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
