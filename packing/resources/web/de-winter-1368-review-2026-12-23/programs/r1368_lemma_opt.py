"""Direct numerical search for thirty tiles with all twelve group widths at most K.

Clean-room: written by review lane r30 from the statement of the grouping result
(paper.tex section 2.6) before any program of the source was opened.  numpy and scipy.

An energy is minimised over 30 centres and angles on a board of side L: squared overlap
depth of every pair (separating-axis depth over the four side normals), squared wall
violations, and squared excess of each of the twelve group widths over K = sqrt(2) - 1.
Energy zero means a packing on the closed board whose twelve groups are all narrow.
The minimiser works on the same energy with every constraint tightened by 1e-4 and the
reported value is the plain energy at its end point, so a reported zero is an exact zero
of the floating-point constraints.

  control K3   L = 6 + 1/100: a zero must be found (the statement is false there);
               L = 6, the grid with one hole per row and column: energy exactly zero;
               two coincident tiles: energy positive (not a packing).
  test         L = 6 - 1/100 and L = 6 - 1/1000: a zero would contradict the grouping
               result (and the theorem).  Not finding one is a test, not a proof.

Usage: python3 -I r1368_lemma_opt.py OUT.json [RESTARTS]
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from scipy.optimize import minimize

K = np.sqrt(2.0) - 1.0
IU = np.triu_indices(30, 1)
MARGIN = 1e-4  # the search asks for this much room, so a zero of the plain energy is exact


def energy(v: np.ndarray, side: float, margin: float = 0.0) -> float:
    x, y, a = v[:30], v[30:60], v[60:]
    c, s = np.cos(a), np.sin(a)
    i, j = IU
    dx, dy = x[j] - x[i], y[j] - y[i]
    best = np.full(i.shape, -np.inf)
    for src in (i, j):
        for nx, ny in ((c[src], s[src]), (-s[src], c[src])):
            reach = 0.5 * sum(
                np.abs(nx * c[t] + ny * s[t]) + np.abs(-nx * s[t] + ny * c[t]) for t in (i, j)
            )
            best = np.maximum(best, np.abs(nx * dx + ny * dy) - reach)
    e = float(np.sum(np.minimum(best - margin, 0.0) ** 2))
    r = 0.5 * (np.abs(c) + np.abs(s))
    for coord in (x, y):
        lo, hi = coord - r - margin, side - r - coord - margin
        e += float(np.sum(np.minimum(lo, 0.0) ** 2 + np.minimum(hi, 0.0) ** 2))
        srt = np.sort(coord)
        e += float(np.sum(np.maximum(srt[4::5] - srt[0::5] - K + margin, 0.0) ** 2))
    return e


def grid_start(side: float, rng: np.random.Generator, jitter: float) -> np.ndarray:
    perm = rng.permutation(6)
    cells = [(cx, cy) for cy in range(6) for cx in range(6) if perm[cy] != cx]
    pts = np.array(cells, dtype=float) + 0.5
    pts *= side / 6
    x = pts[:, 0] + rng.normal(0, jitter, 30)
    y = pts[:, 1] + rng.normal(0, jitter, 30)
    a = rng.normal(0, 3 * jitter, 30)
    return np.concatenate([x, y, a])


def run(side: float, restarts: int, rng: np.random.Generator) -> dict[str, float]:
    best = np.inf
    for _ in range(restarts):
        v0 = grid_start(side, rng, rng.choice([0.01, 0.05, 0.15]))
        res = minimize(energy, v0, args=(side, MARGIN), method="L-BFGS-B",
                       options={"maxiter": 600, "maxfun": 90000, "ftol": 1e-30, "gtol": 1e-12})
        best = min(best, energy(res.x, side))
    return {"side": side, "restarts": restarts, "least_energy": best}


def main() -> None:
    restarts = int(sys.argv[2]) if len(sys.argv) > 2 else 12
    rng = np.random.default_rng(1368)
    exact = np.concatenate(
        [np.array([cx + 0.5 for cy in range(6) for cx in range(6) if cx != cy]),
         np.array([cy + 0.5 for cy in range(6) for cx in range(6) if cx != cy]), np.zeros(30)]
    )
    doubled = exact.copy()
    doubled[1], doubled[31] = doubled[0], doubled[30]
    record = {
        "K3_grid_at_side_6_energy": energy(exact, 6.0),
        "K3_coincident_tiles_energy": energy(doubled, 6.0),
        "K3_side_6_plus_1_100": run(6.01, restarts, rng),
        "test_side_6_minus_1_1000": run(5.999, restarts, rng),
        "test_side_6_minus_1_100": run(5.99, restarts, rng),
    }
    record["controls_pass"] = (
        record["K3_grid_at_side_6_energy"] == 0.0
        and record["K3_coincident_tiles_energy"] > 0.1
        and record["K3_side_6_plus_1_100"]["least_energy"] == 0.0
    )
    record["zero_found_below_6"] = (
        min(record["test_side_6_minus_1_1000"]["least_energy"], record["test_side_6_minus_1_100"]["least_energy"]) == 0.0
    )
    Path(sys.argv[1]).write_text(json.dumps(record, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(record))


if __name__ == "__main__":
    main()
