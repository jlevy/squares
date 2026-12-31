"""A search for a unit square that holds less than the threshold, by lane-r1523.

This is a falsification test, not a proof: it can refute a line certificate and cannot
establish one. It shares nothing with Joost de Winter's checkers: it never forms a box
or a bound, it only measures the weight a closed unit square holds at one pose. It was
written from the certificate format (PROOF.md, Section 2) and elementary geometry.

For a square with centre (x, y) and sides along (cos a, sin a) and (-sin a, cos a), a
point (x + p, y + q) lies in it when |p cos a + q sin a| <= 1/2 and
|-p sin a + q cos a| <= 1/2. A horizontal line at height Y therefore meets it in the
interval of p given by q = Y - y, and a vertical line x = Y in the interval of q given by
p = Y - x. The weight is the sum over both families of the cumulative density between
the ends of the interval.

Stages:
 1. uniform random poses in the reduced domain (centre in the lower left quarter, the
    angle in (0, pi/4]), evaluated in binary64;
 2. a random descent with an adaptive step from the lowest poses of stage 1 and, with
    --seeds, from the poses r1523_seeds.cpp prints: the middles of the boxes that
    check.cpp halved most often. Only the poses are taken from that program; the weight
    at every pose is measured here;
 3. the lowest poses of stage 2 re-evaluated exactly: the centre is rounded to units of
    1/G, the angle is replaced by a rational point of the circle (u = tan(a/2) rounded
    to 1/2^40), the square is confirmed to lie inside the board, and the weight is
    computed with fractions.

Only stage 3 is reported as a measurement. A pose there with weight below T would refute
the certificate; the smallest ratio found bounds the true minimum from above.

Usage: r1523_poses.py CERT OUT_JSON [--samples N] [--seed S] [--keep M] [--seeds FILE]
"""

from __future__ import annotations

import bisect
import hashlib
import json
import math
import sys
import time
from fractions import Fraction
from pathlib import Path
from typing import Any

import numpy as np

G = 10**9
HALF = Fraction(1, 2)


class Cert:
    def __init__(self, path: Path) -> None:
        raw = path.read_bytes()
        self.sha256 = hashlib.sha256(raw).hexdigest()
        rows = [[int(t) for t in ln.split()] for ln in raw.decode("ascii").splitlines()]
        self.n, g, self.N, self.T, self.h, self.k = rows[0]
        assert g == G
        self.Y, self.K = rows[1], rows[2]
        a, b = (self.h + 1) // 2, (self.k + 1) // 2
        table = rows[3:]
        assert len(self.Y) == self.h and len(self.K) == self.k + 1 and len(table) == a and all(len(r) == b for r in table)
        self.rho = [[table[min(i, self.h - 1 - i)][min(j, self.k - 1 - j)] for j in range(self.k)] for i in range(self.h)]
        self.cum = []
        for r in self.rho:
            c = [0]
            for j, d in enumerate(r):
                c.append(c[-1] + d * (self.K[j + 1] - self.K[j]))
            self.cum.append(c)
        # binary64 copies, lengths in units of 1 (not 1/G), weights in units of T
        self.fy = np.array(self.Y, dtype=np.float64) / G
        self.fk = np.array(self.K, dtype=np.float64) / G
        self.frho = np.array(self.rho, dtype=np.float64) / self.T  # weight per unit length, in units of T
        self.fcum = np.array(self.cum, dtype=np.float64) / (self.T * G)
        self.side = self.N / G
        r = 0.7072
        self.width = max(bisect.bisect_right(self.Y, y + int(2 * r * G) + 2) - i for i, y in enumerate(self.Y)) + 2

    # ---- binary64 -----------------------------------------------------------------
    def _family(self, cx: np.ndarray, cy: np.ndarray, c: np.ndarray, s: np.ndarray, flip: bool) -> np.ndarray:
        """Weight from the lines of one family. cy is the coordinate across the lines."""
        r = (c + s) / 2
        start = np.searchsorted(self.fy, cy - r - 1e-9)
        idx = start[:, None] + np.arange(self.width)[None, :]
        live = idx < self.h
        idx = np.minimum(idx, self.h - 1)
        d = self.fy[idx] - cy[:, None]
        cc, ss = c[:, None], s[:, None]
        if not flip:  # horizontal lines: (p, q) = (a, d)
            lo = np.maximum((-0.5 - d * ss) / cc, (d * cc - 0.5) / ss)
            hi = np.minimum((0.5 - d * ss) / cc, (d * cc + 0.5) / ss)
        else:  # vertical lines: (p, q) = (d, a)
            lo = np.maximum((-0.5 - d * cc) / ss, (d * ss - 0.5) / cc)
            hi = np.minimum((0.5 - d * cc) / ss, (d * ss + 0.5) / cc)
        ok = live & (hi > lo)
        a = np.clip(cx[:, None] + lo, 0.0, self.side)
        b = np.clip(cx[:, None] + hi, 0.0, self.side)
        ja = np.clip(np.searchsorted(self.fk, a, side="right") - 1, 0, self.k - 1)
        jb = np.clip(np.searchsorted(self.fk, b, side="right") - 1, 0, self.k - 1)
        wa = self.fcum[idx, ja] + self.frho[idx, ja] * (a - self.fk[ja])
        wb = self.fcum[idx, jb] + self.frho[idx, jb] * (b - self.fk[jb])
        return np.where(ok, wb - wa, 0.0).sum(axis=1)

    def weight(self, x: np.ndarray, y: np.ndarray, ang: np.ndarray) -> np.ndarray:
        c, s = np.cos(ang), np.sin(ang)
        return self._family(x, y, c, s, flip=False) + self._family(y, x, c, s, flip=True)

    # ---- exact --------------------------------------------------------------------
    def left(self, i: int, x: Fraction) -> Fraction:
        """Weight of line i left of x (in units of 1/G), in units of 1/G^2."""
        if x <= 0:
            return Fraction(0)
        if x >= self.N:
            return Fraction(self.cum[i][-1])
        j = bisect.bisect_right(self.K, x) - 1
        return self.cum[i][j] + self.rho[i][j] * (x - self.K[j])

    def exact(self, x: int, y: int, u: Fraction) -> tuple[Fraction, bool]:
        """Weight of the closed square with centre (x, y)/G and angle 2 atan u, and whether it is inside."""
        c = (1 - u * u) / (1 + u * u)
        s = 2 * u / (1 + u * u)
        assert c > 0 and s > 0 and c * c + s * s == 1
        r = (c + s) / 2 * G
        inside = r <= x <= self.N - r and r <= y <= self.N - r
        total = Fraction(0)
        h = HALF * G
        for flip, cx, cy in ((False, x, y), (True, y, x)):
            i0 = bisect.bisect_left(self.Y, math.floor(cy - r))
            for i in range(i0, self.h):
                d = self.Y[i] - cy
                if d > r:
                    break
                if not flip:
                    lo = max((-h - d * s) / c, (d * c - h) / s)
                    hi = min((h - d * s) / c, (d * c + h) / s)
                else:
                    lo = max((-h - d * c) / s, (d * s - h) / c)
                    hi = min((h - d * c) / s, (d * s + h) / c)
                if hi > lo:
                    total += self.left(i, cx + hi) - self.left(i, cx + lo)
        return total, inside


def main() -> None:
    cert_path, out_path = Path(sys.argv[1]), Path(sys.argv[2])
    opt = dict(zip(sys.argv[3::2], sys.argv[4::2]))
    samples, seed, keep = int(opt.get("--samples", 3_000_000)), int(opt.get("--seed", 1523)), int(opt.get("--keep", 400))
    t0 = time.time()
    cert = Cert(cert_path)
    rng = np.random.default_rng(seed)
    batch = 20000

    def domain(x: np.ndarray, y: np.ndarray, a: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        a = np.clip(a, 1e-7, math.pi / 4)
        r = (np.cos(a) + np.sin(a)) / 2
        return np.clip(x, r, cert.side / 2), np.clip(y, r, cert.side / 2), a

    # Stage 1.
    best: list[tuple[float, float, float, float]] = []
    low1 = math.inf
    done = 0
    while done < samples:
        a = rng.uniform(0, math.pi / 4, batch)
        # a third of the angles are small, where an edge nearly follows a line
        small = rng.random(batch) < 1 / 3
        a = np.where(small, 10 ** rng.uniform(-6, -1, batch), a)
        r = (np.cos(a) + np.sin(a)) / 2
        x = r + rng.random(batch) * (cert.side / 2 - r)
        y = r + rng.random(batch) * (cert.side / 2 - r)
        x, y, a = domain(x, y, a)
        w = cert.weight(x, y, a)
        low1 = min(low1, float(w.min()))
        order = np.argsort(w)[:keep]
        best.extend((float(w[i]), float(x[i]), float(y[i]), float(a[i])) for i in order)
        best = sorted(best)[:keep]
        done += batch
    stage1 = {"poses": done, "lowest_weight_over_T_binary64": low1}

    # Stage 2.
    start = [(b[1], b[2], b[3], 0.02) for b in best]
    seeds = 0
    if "--seeds" in opt:
        for ln in Path(opt["--seeds"]).read_text(encoding="ascii").splitlines():
            _, _, t, sx, sy = ln.split()
            start.append((float(sx) / G, float(sy) / G, math.atan(float(t)), 1e-3))
            seeds += 1
    pts = np.array([[b[0], b[1], b[2]] for b in start])
    px, py, pa = domain(pts[:, 0], pts[:, 1], pts[:, 2])
    pts = np.stack([px, py, pa], axis=1)
    val = cert.weight(pts[:, 0], pts[:, 1], pts[:, 2])
    start_low = float(val.min())
    step = np.array([b[3] for b in start])
    evaluated = len(pts)
    fan = 40
    rows_i = np.arange(len(pts))
    for _ in range(170):
        trial = pts[:, None, :] + rng.normal(size=(len(pts), fan, 3)) * step[:, None, None] * np.array([1.0, 1.0, 0.5])
        tx, ty, ta = domain(trial[:, :, 0].ravel(), trial[:, :, 1].ravel(), trial[:, :, 2].ravel())
        w = cert.weight(tx, ty, ta).reshape(len(pts), fan)
        evaluated += w.size
        j = np.argmin(w, axis=1)
        wj = w[rows_i, j]
        better = wj < val
        sel = rows_i[better]
        pts[sel, 0] = tx.reshape(len(pts), fan)[sel, j[sel]]
        pts[sel, 1] = ty.reshape(len(pts), fan)[sel, j[sel]]
        pts[sel, 2] = ta.reshape(len(pts), fan)[sel, j[sel]]
        val[sel] = wj[sel]
        step = np.maximum(np.where(better, step * 1.2, step * 0.75), 1e-10)
    stage2 = {"starts_from_stage_1": len(best), "starts_from_seed_file": seeds, "lowest_start_weight_over_T_binary64": start_low,
              "poses": evaluated, "lowest_weight_over_T_binary64": float(val.min())}

    # Stage 3.
    target = cert.T * G
    rows = []
    for i in np.argsort(val)[:60]:
        x, y, a = (float(v) for v in pts[i])
        u = Fraction(round(math.tan(a / 2) * 2**40), 2**40)
        if u <= 0:
            u = Fraction(1, 2**40)
        xi, yi = round(x * G), round(y * G)
        c = (1 - u * u) / (1 + u * u)
        s = 2 * u / (1 + u * u)
        rr = math.ceil((c + s) / 2 * G)
        xi, yi = max(xi, rr), max(yi, rr)
        wex, inside = cert.exact(xi, yi, u)
        rows.append({
            "x_units": xi, "y_units": yi, "u_numerator_over_2_40": u.numerator * (2**40 // u.denominator),
            "angle_degrees": round(math.degrees(2 * math.atan(float(u))), 9), "inside_board": inside,
            "weight_over_T": f"{float(wex / target):.12f}", "weight_minus_T_units_of_1_over_G": f"{float((wex - target) / G):.3f}",
            "below_T": wex < target, "binary64_weight_over_T": f"{val[i]:.12f}",
        })
    rows.sort(key=lambda r: r["weight_over_T"])
    refuted = [r for r in rows if r["below_T"] and r["inside_board"]]
    out: dict[str, Any] = {
        "certificate_sha256": cert.sha256, "n": cert.n, "N": cert.N, "T": cert.T, "seed": seed,
        "stage1": stage1, "stage2": stage2,
        "stage3_exact_poses": len(rows), "stage3_poses_below_T": len(refuted),
        "stage3_lowest": rows[0], "stage3_first_ten": rows[:10],
        "wall_s": round(time.time() - t0, 1),
    }
    out_path.write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
    low = rows[0]
    print(f"n {cert.n}: stage 1 {stage1['poses']} poses, lowest {stage1['lowest_weight_over_T_binary64']:.9f} T; "
          f"stage 2 {stage2['poses']} poses from {stage2['starts_from_stage_1']} + {stage2['starts_from_seed_file']} starts, lowest {stage2['lowest_weight_over_T_binary64']:.9f} T; "
          f"stage 3 {len(rows)} exact poses, {len(refuted)} below T, lowest {low['weight_over_T']} T "
          f"({low['weight_minus_T_units_of_1_over_G']} units of 1/G above T) at x {low['x_units']} y {low['y_units']} "
          f"angle {low['angle_degrees']} deg; wall {out['wall_s']} s")


if __name__ == "__main__":
    main()
