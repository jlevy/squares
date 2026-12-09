"""Lane r1177: bins whose node is the axis direction, by the vertex argument, clean-room.

At angle 0 the capture of the core [x - h, x + h] x [y - h, y + h] is
F(x, y) = sum_k dens_k ox_k(x) oy_k(y), where ox_k(x) is the length of
[x - h, x + h] ∩ [x0_k, x1_k]. Each ox_k is affine between consecutive points of
{x0_k ± h, x1_k ± h}, so on every cell of the grid of those events F is bilinear and its
minimum over a rectangle of centres is attained at a grid vertex (the rectangle's own
ends are events). The events are computed and sorted in exact rationals.

Every vertex is first bounded below in binary64 (each overlap within DELTA = 4e-15 of
the exact one, DELTA subtracted and the result clipped at 0; densities rounded down; the
sum of K nonnegative products deflated by (K + 8) 2^-52). A vertex whose float bound is
below the threshold is evaluated in exact rationals, and the verdict uses the exact
value there. So DECIDED means every vertex is at or above the threshold, rigorously.
"""

from __future__ import annotations

import sys
from fractions import Fraction as F
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))

import r1177_common as rc  # noqa: E402

DELTA = 4e-15
EXACT_LIMIT = 4000


def _events(rects: list[rc.Rect], axis: int, h: F, lo: F, hi: F) -> list[F]:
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
    rects: list[rc.Rect], core: F, box: tuple[F, F, F, F], threshold: F = F(1), key: int = 0
) -> dict[str, object]:
    """Decide F >= threshold on the rectangle of centres box = (xlo, xhi, ylo, yhi)."""
    h = core / 2
    xlo, xhi, ylo, yhi = box
    ex = _events(rects, 0, h, xlo, xhi)
    ey = _events(rects, 1, h, ylo, yhi)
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
    order = np.argsort(flat, kind="stable")
    rigorous = float(flat[order[0]])
    need = float(rc.f_up(threshold))
    doubtful = [int(i) for i in order if float(flat[int(i)]) < need]
    out: dict[str, object] = {
        "key": key,
        "method": "vertices of the event grid",
        "x_events": len(ex),
        "y_events": len(ey),
        "vertices": len(ex) * len(ey),
        "float_least_bound": rigorous,
        "vertices_below_threshold_in_float": len(doubtful),
    }
    # the least few vertices exactly in any case, the doubtful ones as far as the limit goes
    chosen = list(dict.fromkeys([*doubtful[:EXACT_LIMIT], *(int(i) for i in order[:8])]))
    best: tuple[F, F, F] | None = None
    for idx in chosen:
        i, j = divmod(idx, len(ey))
        value = rc.capture(rects, core, F(0), ex[i], ey[j])
        if best is None or value < best[0]:
            best = (value, ex[i], ey[j])
    assert best is not None
    out["exact_vertices"] = len(chosen)
    out["least_pose"] = [rc.tok(best[1]), rc.tok(best[2])]
    out["least_pose_exact"] = rc.tok(best[0])
    out["least_pose_capture"] = float(best[0])
    if best[0] < threshold:
        out["verdict"] = "REFUSED_CORE"
        out["witness"] = out["least_pose"]
        out["witness_exact"] = out["least_pose_exact"]
        out["witness_capture"] = out["least_pose_capture"]
    elif len(doubtful) > EXACT_LIMIT:
        out["verdict"] = "UNDECIDED"
        out["why"] = "more doubtful vertices than the exact limit"
    else:
        out["verdict"] = "DECIDED"
        out["least_accepted_bound"] = min(float(rc.f_dn(best[0])), need) if doubtful else rigorous
    return out
