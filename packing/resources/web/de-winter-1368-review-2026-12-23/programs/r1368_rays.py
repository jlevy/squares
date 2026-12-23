"""Adversarial geometric search against the one-wall ("ray") claims of the grouping lemma.

Clean-room: written by review lane r30 from rays/Rays.md (section 2), rays/Moving.md
("One wall at a time"), rays/SharpRays.md (the recurrence A_i(q) > g(P(q))) and
rank/RankSpan.md (display (1)) before any program of the source was opened.

Setting.  k closed unit squares (k = 1..5) read from the wall x = 0: tile 0 inside the
half-plane x > 0, centres with nondecreasing x, all transverse coordinates in one window
of width K = sqrt(2) - 1, consecutive tiles disjoint (mode "chain", the hypotheses the
proof uses) or all pairs disjoint (mode "all").  For given angles and heights the tiles
are pushed left as far as the hypotheses allow, which minimises every left side below, so
the search runs over the 2k angles and heights only.  Contact is allowed, so each strict
claim of the notes becomes "slack >= 0" here, with equality possible in the limit.

Claims tested at the last tile (index i, nominal abscissa i + 1/2, displacement u, signed
slope z, q = |z|, F = sqrt(1+q^2) - 1, w = (1+q-h)/(2h)):
  C1  2u >= F                                   (Rays s2, Moving theorem)
  C2  2(u + Q(y_i - c)) + H(z,Q) - 1 >= g(P(Q))   for every real Q and every c with all
      |y_j - c| <= K/2                           (SharpRays recurrence, moving form)
  C3  u - w >= min(0, F - q(V - min_j v_j))      (RankSpan (1), middle inequality)
Control KR: the false claim 2u >= 1.2 F + 0.01 must be refuted by the same search.

A slack below -1e-9 is a counterexample to the displayed claim.  Slacks >= 0 are a test,
not a proof.

Usage: python3 -I r1368_rays.py OUT.json [STARTS]
"""

from __future__ import annotations

import json
import math
import random
import sys
from pathlib import Path

from scipy.optimize import minimize

K = math.sqrt(2.0) - 1.0
B = K / 2
QS = sorted(
    {s * v for s in (-1, 1) for v in [i / 40 for i in range(41)] + [40 / i for i in range(1, 40)] + [60.0, 200.0]}
)


def hh(t: float) -> float:
    return math.sqrt(1 + t * t)


def gfun(x: float) -> float:
    return hh(x) + (1 + x) / hh(x) - 2 - K * x


def pfun(t: float) -> float:
    a = abs(t)
    return 0.0 if a == 0 else min(a, 1 / a)


def width(phi: float, nx: float, ny: float) -> float:
    c, s = math.cos(phi), math.sin(phi)
    return abs(nx * c + ny * s) + abs(-nx * s + ny * c)


def offset(phi_l: float, phi_r: float, dy: float) -> float:
    """Least x advance of the right tile that makes two closed unit squares disjoint."""
    best = math.inf
    for phi in (phi_l, phi_r):
        c, s = math.cos(phi), math.sin(phi)
        for nx, ny in ((c, s), (-s, c)):
            if nx < 0:
                nx, ny = -nx, -ny
            if nx < 1e-15:
                continue
            reach = (width(phi_l, nx, ny) + width(phi_r, nx, ny)) / 2
            best = min(best, (reach - ny * dy) / nx)
    return best


def place(phis: list[float], ys: list[float], mode: str) -> list[float]:
    xs = [width(phis[0], 1.0, 0.0) / 2]
    for i in range(1, len(phis)):
        back = range(i) if mode == "all" else (i - 1,)
        xs.append(max(xs[e] + offset(phis[e], phis[i], ys[i] - ys[e]) for e in back))
    return xs


def slacks(v: list[float], k: int, mode: str) -> tuple[float, float, float, float]:
    phis = [max(-math.pi / 4, min(math.pi / 4, a)) for a in v[:k]]
    ys = [max(0.0, min(K, a)) for a in v[k:]]
    xs = place(phis, ys, mode)
    i = k - 1
    u = xs[i] - (i + 0.5)
    z = math.tan(phis[i])
    q = abs(z)
    hq = hh(q)
    f, w = hq - 1, (1 + q - hq) / (2 * hq)
    c1 = 2 * u - f
    lo, hi = min(ys), max(ys)
    c2 = math.inf
    for cc in (hi - B, lo + B):
        for big_q in QS:
            hzq = (abs(1 + z * big_q) + abs(z - big_q)) / hq
            c2 = min(c2, 2 * (u + big_q * (ys[i] - cc)) + hzq - 1 - gfun(pfun(big_q)))
    span = ys[i] - lo if z >= 0 else hi - ys[i]
    c3 = u - w - min(0.0, f - q * span)
    control = 2 * u - 1.2 * f - 0.01
    return c1, c2, c3, control


def search(k: int, mode: str, which: int, starts: int, rng: random.Random) -> tuple[float, list[float]]:
    best, arg = math.inf, []
    for _ in range(starts):
        x0 = [rng.uniform(-math.pi / 4, math.pi / 4) for _ in range(k)] + [rng.choice((0.0, K, rng.uniform(0, K))) for _ in range(k)]
        if rng.random() < 0.3:
            x0[:k] = [rng.choice((-math.pi / 4, 0.0, math.pi / 4, rng.uniform(-0.3, 0.3))) for _ in range(k)]
        res = minimize(lambda v: slacks(list(v), k, mode)[which], x0, method="Nelder-Mead",
                       options={"xatol": 1e-10, "fatol": 1e-13, "maxiter": 4000})
        val = slacks(list(res.x), k, mode)[which]
        if val < best:
            best, arg = val, [float(a) for a in res.x]
    return best, arg


def main() -> None:
    starts = int(sys.argv[2]) if len(sys.argv) > 2 else 40
    rng = random.Random(1368)
    names = ["C1", "C2", "C3", "KR_false_claim"]
    rows = []
    for mode in ("chain", "all"):
        for k in range(1, 6):
            for which, name in enumerate(names):
                val, arg = search(k, mode, which, starts, rng)
                rows.append({"mode": mode, "tiles": k, "claim": name, "least_slack": val, "argmin": arg})
                print(f"{mode:5s} k={k} {name:15s} {val:+.3e}", flush=True)
    real = [r for r in rows if r["claim"] != "KR_false_claim"]
    ctrl = [r for r in rows if r["claim"] == "KR_false_claim"]
    record = {
        "starts_per_case": starts,
        "seed": 1368,
        "tolerance": -1e-9,
        "violations": [r for r in real if r["least_slack"] < -1e-9],
        "control_refuted_in_every_case": all(r["least_slack"] < -1e-3 for r in ctrl),
        "rows": rows,
    }
    Path(sys.argv[1]).write_text(json.dumps(record, indent=1) + "\n", encoding="utf-8")
    print("violations:", len(record["violations"]), "control refuted:", record["control_refuted_in_every_case"])


if __name__ == "__main__":
    main()
