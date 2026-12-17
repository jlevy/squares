"""Numerical probes beside this lane's proof of Claim C of issue 1314. Evidence, not proof.

Review lane r1314, written from the statement of Claim C alone; no file of the
attachment was obtained. Needs numpy and scipy. Double precision throughout: nothing
this program prints is a proof, and a "violation" it found would be a candidate to check
exactly, not a refutation.

Three modes.

``selftest``
    The overlap measure on three hand cases, and the local model at two sides either
    side of ``1/sqrt 2``.

``local``
    The corner step of the proof, sampled. Coordinates put the box at ``[0, d]^2``. A
    tilted unit tile has edge normals ``(c, s)`` and ``(-s, c)``, ``c, s > 0``, and its
    centre in the window ``[w, d - w]^2`` that the strip lemma gives,
    ``w = (c + s)/2 - d c s``. Each of the four parallel tiles has its inner corner in the
    box. The proof says: for ``d < 2/sqrt 5``, a parallel tile whose interior misses the
    tilted tile is separated from it by the tilted tile's facing edge. The sampler draws
    poses, keeps those with disjoint interiors by a separating-axis test over all four
    axes, and reports the least facing-edge gap among them. A negative least gap is a
    counterexample candidate to that step. With ``--no-window`` the centre ranges over the
    whole box, which the proof does not allow; that run is the control showing the
    sampler can find tiles separated only by another edge.

``search``
    Packings of 25 parallel and ``k`` free unit squares in a square of side ``L``,
    ``L`` minimized by SLSQP from seeded starts. The best side found is an upper bound on
    the least side of that family, up to the reported overlap. Claim C says no start can
    end below ``5 + 2/sqrt 5`` when ``k = 3``.
"""

from __future__ import annotations

import argparse
import json
import math
import time
from pathlib import Path

import numpy as np
import numpy.typing as npt
from scipy.optimize import minimize

Arr = npt.NDArray[np.float64]
BOUND = 5 + 2 / math.sqrt(5)
N_PAR = 25


# ---------------------------------------------------------------- overlap measure


def separation(xa: Arr, ya: Arr, ta: Arr, xb: Arr, yb: Arr, tb: Arr) -> Arr:
    """Signed separation of unit squares: the greatest gap over the four edge normals.

    Non-negative exactly when the interiors are disjoint; minus the penetration depth
    along the best axis otherwise.
    """
    dx, dy = xb - xa, yb - ya
    ca, sa, cb, sb = np.cos(ta), np.sin(ta), np.cos(tb), np.sin(tb)
    half = 0.5 + 0.5 * (np.abs(np.cos(ta - tb)) + np.abs(np.sin(ta - tb)))
    gaps = np.stack(
        [
            np.abs(dx * ca + dy * sa),
            np.abs(-dx * sa + dy * ca),
            np.abs(dx * cb + dy * sb),
            np.abs(-dx * sb + dy * cb),
        ]
    )
    return gaps.max(axis=0) - half


# ---------------------------------------------------------------- local model

# Each parallel tile round the box, by the signs that take its inner corner to its
# centre and by the tilted tile's edge normal that faces it, as a rotation of (c, s).
TILES = {
    "a_sw": (-1.0, -1.0),
    "b_se": (1.0, -1.0),
    "d_nw": (-1.0, 1.0),
    "e_ne": (1.0, 1.0),
}


def facing_gap(name: str, c: Arr, s: Arr, px: Arr, py: Arr) -> Arr:
    """Gap along the facing edge normal; ``(px, py)`` is corner minus tilted centre."""
    if name == "a_sw":
        return -c * px - s * py - 0.5
    if name == "e_ne":
        return c * px + s * py - 0.5
    if name == "d_nw":
        return -s * px + c * py - 0.5
    return s * px - c * py - 0.5


def local_run(d: float, samples: int, seed: int, *, window: bool) -> dict[str, object]:
    rng = np.random.default_rng(seed)
    theta = rng.uniform(0.0, math.pi / 2, samples)
    c, s = np.cos(theta), np.sin(theta)
    w = (c + s) / 2 - d * c * s
    if window:
        keep = 2 * w <= d
        theta, c, s, w = theta[keep], c[keep], s[keep], w[keep]
        lo, hi = w, d - w
    else:
        lo, hi = np.zeros_like(w), np.full_like(w, d)
    n = theta.size
    x0 = lo + (hi - lo) * rng.uniform(size=n)
    y0 = lo + (hi - lo) * rng.uniform(size=n)
    zero = np.zeros(n)
    out: dict[str, object] = {"d": d, "window": window, "poses": int(n)}
    corners: dict[str, tuple[Arr, Arr, npt.NDArray[np.bool_]]] = {}
    for name, (sx, sy) in TILES.items():
        cx, cy = rng.uniform(0.0, d, n), rng.uniform(0.0, d, n)
        sep = separation(x0, y0, theta, cx + sx / 2, cy + sy / 2, zero)
        ok = sep >= 0
        gap = facing_gap(name, c, s, cx - x0, cy - y0)
        corners[name] = (cx, cy, ok)
        out[name] = {
            "disjoint": int(ok.sum()),
            "least_facing_gap": float(gap[ok].min()) if ok.any() else None,
            "separated_only_by_another_edge": int((ok & (gap < -1e-12)).sum()),
        }
    ax, ay, a_ok = corners["a_sw"]
    ex, ey, e_ok = corners["e_ne"]
    dx_, dy_, d_ok = corners["d_nw"]
    bx, by, b_ok = corners["b_se"]
    both = a_ok & e_ok
    cross = d_ok & b_ok
    out["a_and_e_disjoint"] = int(both.sum())
    out["d_and_b_disjoint"] = int(cross.sum())
    if both.any():
        out["least_jump_minus_half_d"] = float(
            np.minimum(ex - ax, ey - ay)[both].min() - d / 2
        )
    if cross.any():
        out["least_cross_jump_minus_half_d"] = float(
            np.minimum(bx - dx_, dy_ - by)[cross].min() - d / 2
        )
    return out


# ---------------------------------------------------------------- global search


def unpack(v: Arr, k: int) -> tuple[Arr, Arr, Arr, float]:
    n = N_PAR + k
    x, y = v[:n], v[n : 2 * n]
    t = np.concatenate([np.zeros(N_PAR), v[2 * n : 2 * n + k]])
    return x, y, t, float(v[-1])


def constraints(v: Arr, k: int, ii: npt.NDArray[np.intp], jj: npt.NDArray[np.intp]) -> Arr:
    x, y, t, side = unpack(v, k)
    pair = separation(x[ii], y[ii], t[ii], x[jj], y[jj], t[jj])
    h = 0.5 * (np.abs(np.cos(t)) + np.abs(np.sin(t)))
    return np.concatenate([pair, x - h, side - h - x, y - h, side - h - y])


def seeded_start(k: int, rng: np.random.Generator) -> Arr:
    """A 5 by 5 grid opened where the free squares are dropped.

    Each free square takes a crossing ``(I, J)`` of the gaps between columns and rows
    (0 and 5 are the walls). In the two rows beside it the tiles from column ``I`` on are
    pushed right, and in the two columns beside it the tiles from row ``J`` on are pushed
    up, by a share of the slack; a row or column beside two free squares splits its slack
    between them. A row or column beside no free square is split at a random place, so
    that the starts range over the ways the rest of the grid can be pushed. Shares and
    positions are jittered. Four starts in five keep the free squares off the walls.
    """
    side = 5.72 + 0.3 * rng.uniform()
    d = side - 5
    if rng.uniform() < 0.8:
        cells = rng.permutation(16)[:k]
        cross = [(1 + int(a) // 4, 1 + int(a) % 4) for a in cells]
    else:
        cells = rng.permutation(36)[:k]
        cross = [(int(a) // 6, int(a) % 6) for a in cells]
    push_x, push_y = np.zeros((5, 5)), np.zeros((5, 5))
    for big_i, big_j in cross:
        for j in (big_j - 1, big_j):
            if 0 <= j < 5:
                push_x[big_i:, j] += 1.0
        for i in (big_i - 1, big_i):
            if 0 <= i < 5:
                push_y[i, big_j:] += 1.0
    for j in range(5):
        if push_x[4, j] == 0:
            push_x[int(rng.integers(0, 6)) :, j] += 1.0
    for i in range(5):
        if push_y[i, 4] == 0:
            push_y[i, int(rng.integers(0, 6)) :] += 1.0
    xs, ys = np.zeros((5, 5)), np.zeros((5, 5))
    for i in range(5):
        for j in range(5):
            share_x = max(1.0, push_x[4, j])
            share_y = max(1.0, push_y[i, 4])
            jitter = 0.03 * rng.normal(size=2)
            xs[i, j] = i + 0.5 + min(d, max(0.0, d * push_x[i, j] / share_x + jitter[0]))
            ys[i, j] = j + 0.5 + min(d, max(0.0, d * push_y[i, j] / share_y + jitter[1]))
    fx = np.array([a for a, _ in cross]) + d * rng.uniform(0.3, 0.7, k)
    fy = np.array([b for _, b in cross]) + d * rng.uniform(0.3, 0.7, k)
    ft = rng.uniform(0.15, math.pi / 2 - 0.15, k)
    return np.concatenate([xs.ravel(), fx, ys.ravel(), fy, ft, [side]])


def search(k: int, starts: int, seed: int, budget_s: float) -> dict[str, object]:
    rng = np.random.default_rng(seed)
    n = N_PAR + k
    ii, jj = np.triu_indices(n, 1)
    cons = {"type": "ineq", "fun": constraints, "args": (k, ii, jj)}
    best: dict[str, object] | None = None
    sides: list[float] = []
    began = time.process_time()
    done = 0
    for _ in range(starts):
        if time.process_time() - began > budget_s:
            break
        done += 1
        res = minimize(
            lambda v: v[-1],
            seeded_start(k, rng),
            method="SLSQP",
            constraints=[cons],
            options={"maxiter": 400, "ftol": 1e-12},
        )
        worst = float(constraints(res.x, k, ii, jj).min())
        if worst < -1e-7:
            continue
        side = float(res.x[-1]) + 2 * max(0.0, -worst)
        sides.append(side)
        if best is None or side < float(best["side"]):  # type: ignore[arg-type]
            x, y, t, _ = unpack(res.x, k)
            best = {
                "side": side,
                "least_constraint": worst,
                "free_tilts_degrees": [
                    float(np.degrees(min(a % (math.pi / 2), math.pi / 2 - a % (math.pi / 2))))
                    for a in t[N_PAR:]
                ],
                "x": [float(a) for a in x],
                "y": [float(a) for a in y],
                "angles_radians": [float(a) for a in t],
            }
    sides.sort()
    return {
        "free_squares": k,
        "starts_run": done,
        "starts_feasible": len(sides),
        "cpu_seconds": round(time.process_time() - began, 1),
        "claimed_bound": BOUND,
        "best_side": sides[0] if sides else None,
        "best_minus_claimed_bound": sides[0] - BOUND if sides else None,
        "five_best_sides": sides[:5],
        "below_claimed_bound": sum(1 for a in sides if a < BOUND - 1e-6),
        "best": best,
    }


# ---------------------------------------------------------------- self-tests


def selftest() -> dict[str, object]:
    one = np.array([0.0])
    touching = float(separation(one, one, one, one + 1.0, one, one)[0])
    overlapped = float(separation(one, one, one, one + 1.0 - 1e-9, one, one)[0])
    # A 3-4-5 rotated square resting a corner on the top edge of an axis-parallel one.
    ang = np.array([math.atan2(3, 4)])
    lift = 0.5 + 0.5 * (0.6 + 0.8)
    rotated = float(separation(one, one, one, one + 0.3, one + lift, ang)[0])
    above = local_run(1 / math.sqrt(2) + 0.01, 400_000, 1, window=True)
    below = local_run(1 / math.sqrt(2) - 0.01, 400_000, 1, window=True)
    return {
        "K0c_touching": touching,
        "K0c_overlapped_1e-9": overlapped,
        "K0c_rotated_contact": rotated,
        "K0c_pass": abs(touching) < 1e-12 and overlapped < 0 and abs(rotated) < 1e-12,
        "K0a_above": above,
        "K0a_below_poses": below["poses"],
        "K0a_pass": int(above["poses"]) > 0  # type: ignore[call-overload]
        and int(below["poses"]) == 0,  # type: ignore[call-overload]
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="mode", required=True)
    sub.add_parser("selftest")
    loc = sub.add_parser("local")
    loc.add_argument("--d", type=float, nargs="+", required=True)
    loc.add_argument("--samples", type=int, default=4_000_000)
    loc.add_argument("--seed", type=int, default=1314)
    loc.add_argument("--no-window", action="store_true")
    sea = sub.add_parser("search")
    sea.add_argument("--free", type=int, required=True)
    sea.add_argument("--starts", type=int, default=40)
    sea.add_argument("--seed", type=int, default=1314)
    sea.add_argument("--budget", type=float, default=600.0, help="CPU seconds")
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    if args.mode == "selftest":
        result: object = selftest()
    elif args.mode == "local":
        result = [
            local_run(d, args.samples, args.seed, window=not args.no_window) for d in args.d
        ]
    else:
        result = search(args.free, args.starts, args.seed, args.budget)
    text = json.dumps(result, indent=1)
    if args.out is not None:
        args.out.write_text(text + "\n", encoding="utf-8")
    print(text if len(text) < 6000 else text[:6000] + "\n...")


if __name__ == "__main__":
    main()
