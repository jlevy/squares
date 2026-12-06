"""Independent continuous counterexample search for #1133 (L-BFGS-B + exact SAT)."""

from __future__ import annotations

import argparse
import json
import math
import sys
import time
from itertools import product
from pathlib import Path
from typing import Any

import numpy as np
from scipy.optimize import minimize

EDGE = 0.99999
HALF = 0.5
BOX_RADIUS = 0.20
DEFAULT_SIDE = 4.82287
USED_MARKS = tuple(
    (i, j) for i, j in product(range(4), repeat=2) if (i, j) not in {(1, 1), (1, 2)}
)
ANCHORS: dict[str, tuple[float, float]] = {
    "A": (1.31, 1.39),
    "B": (2.13, 1.96),
    "C": (1.69, 2.86),
    "D": (2.46, 3.51),
}


def build_bounds(
    active_tilts: str,
    side: float,
) -> tuple[list[tuple[float, float]], np.ndarray]:
    """Return coordinate/angle bounds and tick coordinates."""
    ticks = np.array([EDGE + i * (side - 2.0 * EDGE) / 3.0 for i in range(4)], dtype=float)
    bounds: list[tuple[float, float]] = []
    eps_mark = 1e-9
    for m in USED_MARKS:
        for axis in (0, 1):
            k = m[axis]
            same_line = [p[axis] for p in USED_MARKS if p[1 - axis] == m[1 - axis]]
            left_n = sum(1 for v in same_line if v < k)
            right_n = sum(1 for v in same_line if v > k)
            lo = max(ticks[k] - HALF + eps_mark, HALF + left_n)
            hi = min(ticks[k] + HALF - eps_mark, side - HALF - right_n)
            bounds.append((lo, hi))
    for t in active_tilts:
        ax, ay = ANCHORS[t]
        bounds.append((ax - BOX_RADIUS, ax + BOX_RADIUS))
        bounds.append((ay - BOX_RADIUS, ay + BOX_RADIUS))
        bounds.append((-math.pi / 4.0, 0.0))
    return bounds, ticks


def evaluate_gaps(
    vec: np.ndarray,
    active_tilts: str,
    side: float,
    ticks: np.ndarray,
    *,
    bc_transverse: bool,
) -> tuple[float, float, np.ndarray]:
    """Compute (min_overall_gap, bc_transverse_gap, all_constraint_gaps)."""
    n_flat = len(USED_MARKS)
    n_tilt = len(active_tilts)
    n_tot = n_flat + n_tilt

    xs = np.empty(n_tot, dtype=float)
    ys = np.empty(n_tot, dtype=float)
    cs = np.ones(n_tot, dtype=float)
    ss = np.zeros(n_tot, dtype=float)

    for i in range(n_flat):
        xs[i] = vec[2 * i]
        ys[i] = vec[2 * i + 1]
    for k in range(n_tilt):
        base = 2 * n_flat + 3 * k
        xs[n_flat + k] = vec[base]
        ys[n_flat + k] = vec[base + 1]
        th = vec[base + 2]
        cs[n_flat + k] = math.cos(th)
        ss[n_flat + k] = math.sin(th)

    gaps: list[float] = []

    # 1. Wall margins for all squares.
    for i in range(n_tot):
        rad = 0.5 * (abs(cs[i]) + abs(ss[i]))
        gaps.extend((xs[i] - rad, side - rad - xs[i], ys[i] - rad, side - rad - ys[i]))

    # 2. Mark strict interior margins for 14 flats.
    for i, (mi, mj) in enumerate(USED_MARKS):
        gaps.append(0.5 - abs(xs[i] - ticks[mi]))
        gaps.append(0.5 - abs(ys[i] - ticks[mj]))

    # 3. Pairwise SAT gaps for all pairs.
    # For flat-flat pairs (both angles 0), gap = max(|dx|, |dy|) - 1.
    for i in range(n_flat):
        xi, yi = xs[i], ys[i]
        gaps.extend(
            max(abs(xi - xs[j]), abs(yi - ys[j])) - 1.0 for j in range(i + 1, n_flat)
        )

    # For tilted-flat pairs (flat has axes (1,0), (0,1); tilted has (c,s), (-s,c)).
    for k in range(n_tilt):
        ti = n_flat + k
        xt, yt, ct, st = xs[ti], ys[ti], cs[ti], ss[ti]
        r_axis = 0.5 * (abs(ct) + abs(st))
        req_card = 0.5 + r_axis
        req_rot = 0.5 * (1.0 + abs(ct) + abs(st))
        for j in range(n_flat):
            dx = xt - xs[j]
            dy = yt - ys[j]
            g1 = abs(dx) - req_card
            g2 = abs(dy) - req_card
            g3 = abs(ct * dx + st * dy) - req_rot
            g4 = abs(-st * dx + ct * dy) - req_rot
            gaps.append(max(g1, g2, g3, g4))

    # For tilted-tilted pairs.
    bc_gap = 0.0
    for k1 in range(n_tilt):
        i = n_flat + k1
        xi, yi, ci, si = xs[i], ys[i], cs[i], ss[i]
        for k2 in range(k1 + 1, n_tilt):
            j = n_flat + k2
            xj, yj, cj, sj = xs[j], ys[j], cs[j], ss[j]
            dx = xj - xi
            dy = yj - yi
            rc = ci * cj + si * sj
            rs = si * cj - ci * sj
            req = 0.5 * (1.0 + abs(rc) + abs(rs))
            g_i1 = abs(ci * dx + si * dy) - req
            g_i2 = abs(-si * dx + ci * dy) - req
            g_j1 = abs(cj * dx + sj * dy) - req
            g_j2 = abs(-sj * dx + cj * dy) - req
            if bc_transverse and active_tilts[k1] == "B" and active_tilts[k2] == "C":
                # Transverse normal (-sin theta, cos theta) for owner B or C (either sign).
                bc_gap = max(g_i2, g_j2)
                gaps.append(bc_gap)
            else:
                gaps.append(max(g_i1, g_i2, g_j1, g_j2))

    arr = np.array(gaps, dtype=float)
    return float(arr.min()), float(bc_gap), arr


def run_search(
    name: str,
    active_tilts: str,
    side: float,
    *,
    bc_transverse: bool,
    n_starts: int,
    seed: int,
) -> dict[str, Any]:
    """Run multi-start continuous counterexample search maximizing minimum clearance."""
    t0 = time.perf_counter()
    rng = np.random.default_rng(seed)
    bounds, ticks = build_bounds(active_tilts, side)
    lb = np.array([b[0] for b in bounds], dtype=float)
    ub = np.array([b[1] for b in bounds], dtype=float)

    best_gap = -1e9
    best_bc_gap = -1e9
    best_vec: np.ndarray | None = None
    feasible_count = 0

    for start_idx in range(n_starts):
        x0 = rng.uniform(lb, ub)
        # First pass: drive all gaps toward +0.005 (soft penalty), then refine to 0.
        for target in (0.005, 0.0):

            def obj(v: np.ndarray, tgt: float = target) -> float:
                _, _, arr = evaluate_gaps(
                    v,
                    active_tilts,
                    side,
                    ticks,
                    bc_transverse=bc_transverse,
                )
                viol = np.maximum(0.0, tgt - arr)
                return float(np.dot(viol, viol))

            res = minimize(
                obj,
                x0,
                method="L-BFGS-B",
                bounds=bounds,
                options={"maxiter": 250, "ftol": 1e-13, "gtol": 1e-9},
            )
            x0 = np.clip(res.x, lb, ub)

        g_min, g_bc, _ = evaluate_gaps(
            x0,
            active_tilts,
            side,
            ticks,
            bc_transverse=bc_transverse,
        )
        if g_min >= -1e-9:
            feasible_count += 1
        if g_min > best_gap:
            best_gap = g_min
            best_bc_gap = g_bc
            best_vec = x0.copy()
        if start_idx == 0 or (start_idx + 1) % 50 == 0:
            pass

    # Polish the best solution with Powell (derivative-free) to check nonsmooth ridges.
    if best_vec is not None:

        def neg_min_gap(v: np.ndarray) -> float:
            vc = np.clip(v, lb, ub)
            g, _, _ = evaluate_gaps(
                vc,
                active_tilts,
                side,
                ticks,
                bc_transverse=bc_transverse,
            )
            return -g

        res_p = minimize(
            neg_min_gap,
            best_vec,
            method="Powell",
            bounds=bounds,
            options={"maxiter": 40, "ftol": 1e-9},
        )
        vp = np.clip(res_p.x, lb, ub)
        gp, gbc, _ = evaluate_gaps(
            vp,
            active_tilts,
            side,
            ticks,
            bc_transverse=bc_transverse,
        )
        if gp > best_gap:
            best_gap = gp
            best_bc_gap = gbc
            if gp >= -1e-9:
                feasible_count += 1

    elapsed = time.perf_counter() - t0
    return {
        "name": name,
        "active_tilts": active_tilts,
        "side": side,
        "bc_transverse": bc_transverse,
        "starts": n_starts,
        "feasible_starts": feasible_count,
        "best_min_gap": round(best_gap, 8),
        "best_bc_transverse_gap": round(best_bc_gap, 8),
        "elapsed_s": round(elapsed, 2),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--starts", type=int, default=80)
    args = parser.parse_args()

    jobs = [
        ("ctrl_BC_16_transverse", "BC", DEFAULT_SIDE, True, 30, 1001),
        ("ctrl_ABCD_18_free_4_828", "ABCD", 4.828, False, 40, 1002),
        ("search_ABC_17_transverse", "ABC", DEFAULT_SIDE, True, args.starts, 2001),
        ("search_BCD_17_transverse", "BCD", DEFAULT_SIDE, True, args.starts, 2002),
        ("search_ABCD_18_transverse", "ABCD", DEFAULT_SIDE, True, args.starts, 2003),
    ]
    rows: list[dict[str, Any]] = []
    for name, tilts, side, trans, n_starts, seed in jobs:
        row = run_search(
            name,
            tilts,
            side,
            bc_transverse=trans,
            n_starts=n_starts,
            seed=seed,
        )
        rows.append(row)
        sys.stdout.write(
            f"{row['name']}: best_gap={row['best_min_gap']:.6f} "
            f"feasible={row['feasible_starts']}/{row['starts']} ({row['elapsed_s']}s)\n"
        )
        sys.stdout.flush()

    receipt = {"runs": rows}
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
