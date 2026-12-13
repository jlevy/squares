"""Lane r1228: a stronger probe of the assembled densities, by local descent on clipped masses.

Written after the checker freeze and before the findings freeze, before any program of
the source was read, because the frozen probe of r1228_assemble.py descends on a float
quadrature that is biased low near the heavy corner cells (its estimates sit 0.02 to 0.03
below the exact masses it then computes). This one samples and descends on the tile
mass computed by clipping the tile against every cell in binary64 (r1228_assemble's own
`exact_mass` given floats), then evaluates the best poses exactly in rationals. It decides
nothing: a pose below 1 would be a counterexample, and none below 1 proves nothing.

    python3 -I r1228_probe_descent.py FIELD.txt K A B OUT.json [--samples N] [--starts S]
        [--budget E] [--seed SEED] [--near D] [--beta-zero] [--mid-wall] [--band-only]
"""

from __future__ import annotations

import argparse
import json
import math
import sys
import time
from fractions import Fraction as F
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import r1228_assemble as ra  # noqa: E402

QUARTER = math.pi / 2


XRANGE: list[float] = []  # with --mid-wall: the centre's x is kept in this range
BAND: list[float] = []  # with --band-only: [y*, least angle]; the tile's lowest point stays below y*


def clamp(board: ra.Board, x: float, y: float, th: float) -> tuple[float, float, float]:
    th = th % QUARTER
    if BAND:
        th = min(max(th, BAND[1]), QUARTER - BAND[1])
    hw = 0.5 * (abs(math.cos(th)) + abs(math.sin(th)))
    a, b = float(board.a), float(board.b)
    if XRANGE:
        x = min(max(x, XRANGE[0]), XRANGE[1])
    if BAND:
        y = min(y, BAND[0] + hw)
    return min(max(x, hw + 1e-12), a - hw - 1e-12), min(max(y, hw + 1e-12), b - hw - 1e-12), th


def mass(board: ra.Board, x: float, y: float, th: float) -> float:
    return float(board.exact_mass(x, y, math.tan(th / 2)))  # type: ignore[arg-type]


def descend(board: ra.Board, x: float, y: float, th: float, budget: int) -> tuple[float, float, float, float, int]:
    """Pattern search: a step that improves is doubled (up to its start), one that fails is halved."""
    best = mass(board, x, y, th)
    start = [0.02, 0.02, 0.01]
    steps = start[:]
    evals = 1
    while max(steps) > 1e-7 and evals < budget:
        for dim in range(3):
            moved = False
            for sign in (1, -1):
                p = [x, y, th]
                p[dim] += sign * steps[dim]
                nx, ny, nt = clamp(board, *p)
                v = mass(board, nx, ny, nt)
                evals += 1
                if v < best:
                    best, x, y, th, moved = v, nx, ny, nt, True
                    break
            steps[dim] = min(steps[dim] * 2, start[dim]) if moved else steps[dim] / 2
    return best, x, y, th, evals


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("field")
    ap.add_argument("K", type=int)
    ap.add_argument("a")
    ap.add_argument("b")
    ap.add_argument("out")
    ap.add_argument("--samples", type=int, default=20000)
    ap.add_argument("--starts", type=int, default=30)
    ap.add_argument("--budget", type=int, default=400, help="tile evaluations per descent")
    ap.add_argument("--seed", type=int, default=12281)
    ap.add_argument("--near", type=float, default=0.0)
    ap.add_argument("--beta-zero", action="store_true")
    ap.add_argument("--mid-wall", action="store_true", help="bottom wall only, centres at least T + 3/2 from both side walls; half the angles below 0.02")
    ap.add_argument("--band-only", action="store_true", help="with --mid-wall: lowest point below y*, angle at least 0.015 from the axes")
    args = ap.parse_args()
    started = time.time()
    K = args.K
    m, T, beta, _sigma = ra.PAPER[K]
    if args.beta_zero:
        beta = F(0)
    corner, wall = ra.read_field(Path(args.field), K, m)
    board = ra.Board(corner, wall, K, F(args.a), F(args.b), beta)
    a, b = float(board.a), float(board.b)
    near = args.near if args.near > 0 else float(T) + 1.0
    rng = np.random.default_rng(args.seed)
    samples = []
    if args.mid_wall:
        XRANGE.extend([float(T) + 1.5, a - float(T) - 1.5])
    if args.band_only:
        BAND.extend([(m - (1 if K == 8 else 3)) / K, 0.015])
    for i in range(args.samples):
        th = float(rng.uniform(0, QUARTER)) if not (args.mid_wall and i % 2) else float(rng.uniform(0, 0.02))
        hw = 0.5 * (math.cos(th) + math.sin(th))
        side = int(rng.integers(0, 4)) if not args.mid_wall else 2
        along, depth = float(rng.uniform(0, 1)), float(rng.uniform(0, 1)) * near
        x = hw + depth if side == 0 else (a - hw - depth if side == 1 else hw + along * (a - 2 * hw))
        y = hw + depth if side == 2 else (b - hw - depth if side == 3 else hw + along * (b - 2 * hw))
        if args.mid_wall:
            x = XRANGE[0] + along * (XRANGE[1] - XRANGE[0])
        x, y, th = clamp(board, x, y, th)
        samples.append((mass(board, x, y, th), x, y, th))
    samples.sort()
    found = []
    total_evals = 0
    for v0, x, y, th in samples[: args.starts]:
        v, x, y, th, ev = descend(board, x, y, th, args.budget)
        total_evals += ev
        found.append((v, x, y, th, v0))
    found.sort()
    rows = []
    for v, x, y, th, v0 in found[:10]:
        t = F(math.tan(th / 2)).limit_denominator(10**9)
        c, s = (1 - t * t) / (1 + t * t), 2 * t / (1 + t * t)
        hw = (abs(c) + abs(s)) / 2
        X = min(max(F(x).limit_denominator(10**12), hw), board.a - hw)
        Y = min(max(F(y).limit_denominator(10**12), hw), board.b - hw)
        assert board.inside(X, Y, t)
        ex = board.exact_mass(X, Y, t)
        rows.append({"start_sample": v0, "descended_float": v, "centre": [ra.tok(X), ra.tok(Y)], "tangent": ra.tok(t),
                     "degrees": math.degrees(2 * math.atan(float(t))), "exact": ra.tok(ex), "exact_float": float(ex), "below_one": ex < 1})  # fmt: skip
    rows.sort(key=lambda r: r["exact_float"])
    doc = {
        "program": "r1228_probe_descent.py", "field": Path(args.field).name, "K": K, "a": args.a, "b": args.b,
        "beta": ra.tok(beta), "mid_wall": args.mid_wall, "x_range": XRANGE, "band_only": BAND, "samples": args.samples, "starts": args.starts, "seed": args.seed, "near_walls": near,
        "least_sample": samples[0][0], "evaluations_in_descent": total_evals, "exact": rows,
        "least_exact": rows[0]["exact_float"], "any_exact_below_one": any(r["below_one"] for r in rows),
        "seconds": round(time.time() - started, 1),
    }  # fmt: skip
    Path(args.out).write_text(json.dumps(doc, indent=1) + "\n")
    print(f"PROBE K={K} {args.a}x{args.b} beta={ra.tok(beta)} least_sample={samples[0][0]:.9f} least_exact={doc['least_exact']:.12f} "
          f"below_one={doc['any_exact_below_one']} ({doc['seconds']} s)")  # fmt: skip
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
