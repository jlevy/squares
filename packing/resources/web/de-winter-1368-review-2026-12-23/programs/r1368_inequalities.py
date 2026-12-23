"""Numerical scan of the displayed analytic inequalities of the notes of issue 1368.

Clean-room: written by review lane r30 from the notes (paper.tex, rays/Rays.md,
rays/Moving.md, rays/SharpRays.md, rank/RankSpan.md, background/PROOF.md sections 8-9,
slope/ProofNinth.md section 1) before any program of the source was opened.

Each entry evaluates "left side minus right side" of one displayed inequality on a dense
grid of its stated domain and reports the least value found.  A negative least value
beyond rounding (-1e-12) is a counterexample to the displayed line.  A nonnegative value
is a test, not a proof: the grids are finite.

Usage: python3 -I r1368_inequalities.py OUT.json
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

K = np.sqrt(2.0) - 1.0
B = K / 2


def h(t: np.ndarray) -> np.ndarray:
    return np.sqrt(1 + t * t)


def big_p(t: np.ndarray) -> np.ndarray:
    a = np.abs(t)
    with np.errstate(divide="ignore"):
        return np.where(a == 0, 0.0, np.minimum(a, 1 / np.where(a == 0, 1, a)))


def big_h(z: np.ndarray, p: np.ndarray) -> np.ndarray:
    return (np.abs(1 + z * p) + np.abs(z - p)) / h(z)


def g(x: np.ndarray) -> np.ndarray:
    return h(x) + (1 + x) / h(x) - 2 - K * x


def slopes(n: int, top: float) -> np.ndarray:
    """Slopes in [-top, top], denser near 0 and +-1, plus exact landmarks."""
    core = np.linspace(-top, top, n)
    extra = np.array([0.0, 1.0, -1.0, K, -K, 43 / 80, 1 / 9, 0.221, 0.82, 0.3])
    return np.unique(np.concatenate([core, extra, 1 / core[np.abs(core) > 1e-3]]))


def scan() -> dict[str, float]:
    out: dict[str, float] = {}
    z = np.linspace(-1, 1, 401)[:, None, None]
    p = slopes(241, 6.0)[None, :, None]
    q = slopes(241, 6.0)[None, None, :]
    c = big_h(z, p) + big_h(z, q) - 2
    y = np.maximum(np.abs(p), np.abs(q))
    closed = h(y) + (np.abs(1 + p * q) + np.abs(p - q)) / h(y) - 2
    cmin = c.min(axis=0)
    out["Rays s1: min_z C(z,p,q) >= closed form (grid minimum cannot be below it)"] = float(
        (cmin - closed[0]).min()
    )
    out["Rays (1): C >= K(|p-q| + |P(p)-P(q)|)"] = float(
        (c - K * (np.abs(p - q) + np.abs(big_p(p) - big_p(q)))).min()
    )
    out["SharpRays (A): C >= K|p-q| + |g(P(p)) - g(P(q))|"] = float(
        (c - K * np.abs(p - q) - np.abs(g(big_p(p)) - g(big_p(q)))).min()
    )
    z2 = np.linspace(-1, 1, 2001)[:, None]
    p2 = slopes(4001, 40.0)[None, :]
    out["Rays (2): H(z,p) >= h_z + K(|p| - P(p))"] = float(
        (big_h(z2, p2) - h(z2) - K * (np.abs(p2) - big_p(p2))).min()
    )
    out["width: H(z,p) >= h_p"] = float((big_h(z2, p2) - h(p2)).min())
    x = np.linspace(0, 1, 200001)
    out["SharpRays: g(x) >= Kx on [0,1]"] = float((g(x) - K * x).min())
    out["SharpRays: g(x) <= (1-K)x on [0,1]"] = float(((1 - K) * x - g(x)).min())
    out["SharpRays: g increasing on [0,1]"] = float(np.diff(g(x)).min())
    out["SharpRays: g concave on [0,1] (negated second difference)"] = float(
        (-np.diff(g(x), 2)).min()
    )
    a = np.concatenate([np.linspace(1, 50, 400001), np.geomspace(50, 1e6, 2001)])
    out["SharpRays: g(1/a) + F_a >= K(1+a), a >= 1"] = float(
        (g(1 / a) + h(a) - 1 - K * (1 + a)).min()
    )
    th = np.linspace(0, np.pi / 4, 200001)
    cs, sn = np.cos(th), np.sin(th)
    out["chord threshold: (c+s)/2 - cs >= b on [0, pi/4]"] = float(((cs + sn) / 2 - cs * sn - B).min())
    qq = np.tan(th)
    w = (1 + qq - h(qq)) / (2 * h(qq))
    out["RankSpan s3: rho = 1/2 - w - 2w^2 (absolute identity error, negated)"] = float(
        -np.abs((cs + sn) / 2 - cs * sn - (0.5 - w - 2 * w * w)).max()
    )
    out["RankSpan s3: rho >= b"] = float((0.5 - w - 2 * w * w - B).min())
    ww = np.linspace(1, np.sqrt(2.0), 200001)
    out["Lemma 1: w - (w^2-1)/2 >= sqrt2 - 1/2 > 7/8"] = float(
        (ww - (ww * ww - 1) / 2 - 7 / 8).min()
    )
    # PROOF.md section 8: h(z,t) - 1 >= K(e)|z-t| for |z|,|t| <= e <= 0.62
    worst = np.inf
    for e in np.linspace(0, 0.62, 125):
        zz = np.linspace(-e, e, 301)[:, None]
        tt = np.linspace(-e, e, 301)[None, :]
        hz = (1 + zz * tt + np.abs(zz - tt)) / h(zz)
        worst = min(worst, float((hz - 1 - (1 - e) / (1 + e * e) ** 2 * np.abs(zz - tt)).min()))
    out["PROOF s8: h(z,t) - 1 >= K(e)|z-t|, e <= 0.62"] = worst
    e = np.linspace(0, 0.44, 44001)
    aa = np.arctan(e)

    def phi(u: np.ndarray) -> np.ndarray:
        return np.cos(u) + np.sin(u) - 1

    out["PROOF s9: phi(2A) - phi(A) >= e(1 - 3e/2 - e^2/2)/(1+e^2), e <= 0.44"] = float(
        (phi(2 * aa) - phi(aa) - e * (1 - 1.5 * e - 0.5 * e * e) / (1 + e * e)).min()
    )
    # PROOF.md section 9, monotone case: L >= 0 for 0 <= p <= z <= q, F/2 <= W <= 1 - F/2
    worst = np.inf
    for zv in np.linspace(0, 0.44, 45):
        f = h(np.array(zv)) - 1
        pv = np.linspace(0, zv, 41)[:, None, None]
        qv = np.linspace(zv, 0.44, 41)[None, :, None]
        wv = np.linspace(f / 2, 1 - f / 2, 81)[None, None, :]
        zarr = np.array(zv)
        hz = lambda t, zarr=zarr: (1 + zarr * t + np.abs(zarr - t)) / h(zarr)  # noqa: E731
        ell = (hz(pv) + hz(qv) - 2) / 2 + (pv - qv) * (0.5 - wv)
        worst = min(worst, float(ell.min()))
    out["PROOF s9 monotone case: L >= 0"] = worst
    # Moving.md
    t = np.linspace(1e-9, 1, 200001)
    f_t = h(t) - 1
    out["Moving: 4 + t + t^2 >= (1+t)(2+t) on (0,1]"] = float((4 + t + t * t - (1 + t) * (2 + t)).min())
    bad = t[(2 + t) * f_t < t]
    out["Moving: (2+t)F_t < t forces t < .82 (0.82 minus largest such t)"] = float(0.82 - bad.max())
    tt = t[t < 0.82]
    out["Moving: T_t >= K(1 - t^2) for t < .82"] = float(((1 - tt) / h(tt) - K * (1 - tt * tt)).min())
    out["Moving: (1+.82)h(.82) < 1/K"] = float(1 / K - 1.82 * np.sqrt(1 + 0.82**2))
    out["Moving: 2(1+t)/(sqrt2 + h_t) <= W_t"] = float(((1 + t) / h(t) - 2 * (1 + t) / (np.sqrt(2.0) + h(t))).min())
    # Rays section 3 and 4 constants
    w_t = (1 + t - h(t)) / (2 * h(t))
    b_t = (1 + t - h(t)) / 2
    out["Rays s3: w_t < t/2"] = float((t / 2 - w_t).min())
    out["Rays s3: B_t - w_t = F_t w_t (identity error, negated)"] = float(-np.abs(b_t - w_t - f_t * w_t).max())
    out["Rays s3: F_x + 2/h_x - 2 + F_x = 2F_x^2/h_x (identity error, negated)"] = float(
        -np.abs(2 * f_t + 2 / h(t) - 2 - 2 * f_t**2 / h(t)).max()
    )
    out["Rays s4: h_t + T_t >= sqrt2"] = float((h(t) + (1 - t) / h(t) - np.sqrt(2.0)).min())
    out["Rays s4: t - (1+t)F_t <= .2 + .6t - .6t^2 <= .35"] = float(
        min((0.2 + 0.6 * t - 0.6 * t * t - (t - (1 + t) * f_t)).min(), (0.35 - (0.2 + 0.6 * t - 0.6 * t * t)).min())
    )
    out["Rays s4: 2w_t(1-t) + 3F_t - t = 2F_t^2/h_t (identity error, negated)"] = float(
        -np.abs(2 * w_t * (1 - t) + 3 * f_t - t - 2 * f_t**2 / h(t)).max()
    )
    t3 = t[t >= 0.3]
    out["Rays s4: 4F_t - (1-K)t >= 0 for t >= 3/10"] = float((4 * (h(t3) - 1) - (1 - K) * t3).min())
    out["Rays s4: 1 - F_t - T_t <= t/h_t and 2F_t >= t^2/h_t"] = float(
        min((t / h(t) - (1 - f_t - (1 - t) / h(t))).min(), (2 * f_t - t * t / h(t)).min())
    )
    # SharpRays f and thresholds
    d = 43 / 80
    f = lambda s: 3 * h(s) + (1 + s) / h(s) - 4 - np.sqrt(2.0) * s  # noqa: E731
    out["SharpRays: f(43/80) > 0"] = float(f(np.array(d)))
    td = np.linspace(0, d, 100001)
    out["SharpRays: f(t) >= -t(d-t) on [0,d]"] = float((f(td) + td * (d - td)).min())
    te = np.linspace(d, 1, 100001)
    out["SharpRays: f(t) > 0 on [d,1]"] = float(f(te).min())
    out["SharpRays: g(t) + 4F_t - t > 0 at .221"] = float(f(np.array(0.221)) + 2 * (h(np.array(0.221)) - 1))
    # ProofNinth section 1 constants on [0, 1/9]
    q9 = np.linspace(0, 1 / 9, 100001)
    c9, s9 = 1 / h(q9), q9 / h(q9)
    w9 = (c9 + s9 - 1) / 2
    d9 = 1 - c9 - s9 + 2 * c9 * s9
    out["ProofNinth: .469q <= w(q) <= q/2"] = float(min((w9 - 0.469 * q9).min(), (q9 / 2 - w9).min()))
    out["ProofNinth: d(q) <= q + .5q^2 - 1.475q^3 <= 1.05q"] = float(
        min((q9 + 0.5 * q9**2 - 1.475 * q9**3 - d9).min(), (1.05 * q9 - (q9 + 0.5 * q9**2 - 1.475 * q9**3)).min())
    )
    out["ProofNinth: d(1/9) < .1153"] = float(0.1153 - d9[-1])
    out["ProofNinth: 5d-w < .525, 5d-2w < .473, 4.5d-w < .467 at T <= 1/9"] = float(
        min((0.525 - (5 * d9 - w9)).min(), (0.473 - (5 * d9 - 2 * w9)).min(), (0.467 - (4.5 * d9 - w9)).min())
    )
    z9 = np.linspace(-1 / 9, 1 / 9, 1201)[:, None]
    r9 = np.linspace(-1 / 9, 1 / 9, 1201)[None, :]
    out["ProofNinth: H(z,r) - 1 >= .910|z-r| for |z|,|r| <= 1/9"] = float(
        ((1 + z9 * r9 + np.abs(z9 - r9)) / h(z9) - 1 - 0.910 * np.abs(z9 - r9)).min()
    )
    out["ProofNinth: .577*sqrt2 < 1 and 5d(1/9) < .577"] = float(min(1 - 0.577 * np.sqrt(2.0), 0.577 - 5 * d9[-1]))
    return out


def main() -> None:
    res = scan()
    tol = -1e-12
    record = {"tolerance": tol, "violations": [k for k, v in res.items() if v < tol], "least_values": res}
    Path(sys.argv[1]).write_text(json.dumps(record, indent=1) + "\n", encoding="utf-8")
    for k, v in res.items():
        print(f"{v:+.3e}  {k}")
    print("violations:", record["violations"])


if __name__ == "__main__":
    main()
