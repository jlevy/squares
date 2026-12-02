"""Lane r1112: direction 0 by the vertex argument, clean-room.

At angle 0 the capture is F(x, y) = sum_k dens_k ox_k(x) oy_k(y), where ox_k(x) is the
length of [x - h, x + h] ∩ [x0_k, x1_k], h = B/2. Each ox_k is affine between
consecutive points of {x0_k ± h, x1_k ± h}, so on every cell of the grid of those events
F is bilinear and its minimum over the quadrant [L/2, U_0]^2 is attained at a grid
vertex. The events are computed and sorted in exact rationals.

The values at all vertices are bounded below in binary64: each overlap is computed from
doubles nearest the exact event, half-side and coordinates, so it is within DELTA = 4e-15
of the exact overlap (three roundings of numbers below 8, each at most 4.5e-16, on each
side of the difference, and one rounding of the difference); DELTA is subtracted and the
result clipped at 0. Densities are rounded down. The matrix product sums K nonnegative
products, so its relative error is at most (K + 2) 2^-53 in any order of summation; the
result is deflated by (K + 8) 2^-52. The least vertices are then evaluated exactly.
"""

from __future__ import annotations

import sys
from fractions import Fraction as F
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))

import r1112_common as rc  # noqa: E402

DELTA = 4e-15


def _events(rects: list[tuple[F, F, F, F, F]], axis: int, h: F, lo: F, hi: F) -> list[F]:
    found = {lo, hi}
    for rect in rects:
        for edge in (rect[axis], rect[axis + 2]):
            for v in (edge - h, edge + h):
                if lo <= v <= hi:
                    found.add(v)
    return sorted(found)


def _overlaps(events: list[F], a: np.ndarray, b: np.ndarray, h: float) -> np.ndarray:
    pts = np.array([float(v) for v in events])[:, None]
    raw = np.minimum(pts + h, b[None, :]) - np.maximum(pts - h, a[None, :])
    return np.maximum(raw - DELTA, 0.0)


def decide_axis(
    cert: rc.Cert, rects: list[tuple[F, F, F, F, F]], threshold: F = F(1), top: int = 64
) -> dict[str, object]:
    h = cert.core / 2
    lo, hi = cert.side / 2, rc.domain_upper(cert, 0)
    ex = _events(rects, 0, h, lo, hi)
    ey = _events(rects, 1, h, lo, hi)
    count = len(rects)
    x0 = np.array([float(r[0]) for r in rects])
    y0 = np.array([float(r[1]) for r in rects])
    x1 = np.array([float(r[2]) for r in rects])
    y1 = np.array([float(r[3]) for r in rects])
    dens = np.array([rc.f_dn(r[4]) for r in rects])
    ox = _overlaps(ex, x0, x1, float(h))
    oy = _overlaps(ey, y0, y1, float(h))
    grid = ((ox * dens[None, :]) @ oy.T) * (1.0 - (count + 8) * 2.0**-52)
    flat = grid.ravel()
    order = np.argsort(flat, kind="stable")[: top + 1]
    rigorous = float(flat[order[0]])
    best: tuple[F, F, F] | None = None
    for idx in order[:top]:
        i, j = divmod(int(idx), len(ey))
        value = rc.capture(rects, cert.core, F(0), ex[i], ey[j])
        assert isinstance(value, F)
        if best is None or value < best[0]:
            best = (value, ex[i], ey[j])
    assert best is not None
    # every vertex not evaluated exactly has a float lower bound at least the next one's
    proved = len(order) <= top or float(flat[order[top]]) >= float(best[0])
    if rigorous >= float(rc.f_up(threshold)):
        verdict = "DECIDED"
    elif best[0] < threshold:
        verdict = "REFUSED_EXACT"
    else:
        verdict = "UNDECIDED"

    def tok(v: F) -> str:
        return str(v.numerator) if v.denominator == 1 else f"{v.numerator}/{v.denominator}"

    out: dict[str, object] = {
        "r": 0,
        "method": "vertices of the event grid",
        "verdict": verdict,
        "x_events": len(ex),
        "y_events": len(ey),
        "vertices": len(ex) * len(ey),
        "rigorous_least_capture": rigorous,
        "least_accepted_bound": rigorous,
        "least_pose": [tok(best[1]), tok(best[2])],
        "least_pose_exact": tok(best[0]),
        "least_pose_capture": float(best[0]),
        "exact_minimum_proved": bool(proved),
    }
    if verdict == "REFUSED_EXACT":
        out["witness"] = out["least_pose"]
        out["witness_exact"] = out["least_pose_exact"]
        out["witness_capture"] = out["least_pose_capture"]
    return out
