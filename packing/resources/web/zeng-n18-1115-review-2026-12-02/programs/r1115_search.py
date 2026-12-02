"""C1 of the review plan for issue 1115: a counterexample search.

Looks for packings of unit squares in a square of least side when some squares are
axis-parallel and the others have their angle confined to an interval. The family of
issue 1115 is 16 axis-parallel squares and two with angle in [36, 54] degrees.

Method: successive linear programming. At a configuration, every near pair gets its best
separating axis among the four edge normals of the two squares; the gap along that axis
is linearized in the centres and angles; an LP inside a trust region minimizes the side
plus a heavy penalty on one elastic slack. With the angles frozen the chosen-axis
constraints are exactly linear, so the last rounds give a configuration whose worst true
violation is at the LP's tolerance. A candidate counts only at violation <= 1e-9.

This program is the lane's own. It imports NumPy and SciPy and nothing from the source
under review or from this repository. It reads packings only through --record and
--mira, which name files of this repository.

Usage: python -I r1115_search.py MODE [options]; see main().
"""

from __future__ import annotations

import argparse
import json
import math
import sys
import time
from dataclasses import dataclass
from fractions import Fraction
from itertools import combinations
from pathlib import Path

import numpy as np
from scipy.optimize import linprog

DEG = math.pi / 180.0
THRESHOLD = 603 / 125
TOL = 1e-9
PENALTY = 1.0e3


@dataclass
class Config:
    """A configuration: centres, angles in radians, side."""

    x: np.ndarray
    y: np.ndarray
    th: np.ndarray
    side: float

    def copy(self) -> Config:
        return Config(self.x.copy(), self.y.copy(), self.th.copy(), self.side)


def half_width(th: np.ndarray) -> np.ndarray:
    """Half the extent of a unit square at angle th along a coordinate axis."""
    return (np.abs(np.cos(th)) + np.abs(np.sin(th))) / 2.0


def pair_gaps(cfg: Config, ii: np.ndarray, jj: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """For pairs (ii, jj): the gaps along the four candidate axes, shape (m, 4).

    Axis k = 0, 1 are the edge normals of square ii; k = 2, 3 those of square jj.
    Returns (gaps, best index).
    """
    dx = cfg.x[jj] - cfg.x[ii]
    dy = cfg.y[jj] - cfg.y[ii]
    gaps = np.empty((len(ii), 4))
    for k in range(4):
        owner = ii if k < 2 else jj
        other = jj if k < 2 else ii
        ang = cfg.th[owner] + (k % 2) * (math.pi / 2)
        ex, ey = np.cos(ang), np.sin(ang)
        p = ex * dx + ey * dy
        rel = cfg.th[other] - ang
        gaps[:, k] = np.abs(p) - 0.5 - (np.abs(np.cos(rel)) + np.abs(np.sin(rel))) / 2.0
    return gaps, np.argmax(gaps, axis=1)


def violation(cfg: Config) -> float:
    """The worst violation (positive means overlap or a square outside the box)."""
    n = len(cfg.x)
    ii, jj = np.triu_indices(n, 1)
    gaps, _ = pair_gaps(cfg, ii, jj)
    worst = float(-gaps.max(axis=1).min()) if n > 1 else 0.0
    w = half_width(cfg.th)
    wall = max(
        float((w - cfg.x).max()),
        float((w - cfg.y).max()),
        float((cfg.x + w - cfg.side).max()),
        float((cfg.y + w - cfg.side).max()),
    )
    return max(worst, wall)


def slp_step(
    cfg: Config,
    lo: np.ndarray,
    hi: np.ndarray,
    trust: float,
    trust_angle: float,
) -> Config | None:
    """One linear program about cfg. Returns the moved configuration, or None."""
    n = len(cfg.x)
    free = np.flatnonzero(hi > lo)
    slot = -np.ones(n, dtype=int)
    slot[free] = np.arange(len(free))
    nv = 2 * n + len(free) + 2  # dx, dy, dtheta(free), dside, slack
    i_side = 2 * n + len(free)
    i_slack = i_side + 1

    ii, jj = np.triu_indices(n, 1)
    reach = 1.5 + 3.0 * trust
    near = (np.abs(cfg.x[jj] - cfg.x[ii]) < reach) & (np.abs(cfg.y[jj] - cfg.y[ii]) < reach)
    ii, jj = ii[near], jj[near]
    gaps, best = pair_gaps(cfg, ii, jj)
    m = len(ii)

    rows = m + 4 * n
    a_ub = np.zeros((rows, nv))
    b_ub = np.zeros(rows)

    # Pair rows: gap + grad . delta + slack >= 0, written as -grad . delta - slack <= gap.
    r = np.arange(m)
    owner = np.where(best < 2, ii, jj)
    other = np.where(best < 2, jj, ii)
    ang = cfg.th[owner] + (best % 2) * (math.pi / 2)
    ex, ey = np.cos(ang), np.sin(ang)
    dx = cfg.x[jj] - cfg.x[ii]
    dy = cfg.y[jj] - cfg.y[ii]
    p = ex * dx + ey * dy
    s = np.where(p >= 0, 1.0, -1.0)
    rel = cfg.th[other] - ang
    ca, sa = np.cos(rel), np.sin(rel)
    # h(other) = (|cos rel| + |sin rel|) / 2; d h / d rel:
    dh = (-np.sign(ca) * sa + np.sign(sa) * ca) / 2.0
    g = gaps[r, best]
    grad_xj, grad_yj = s * ex, s * ey
    # d gap / d theta_owner = s * (d' . D) + dh ; d gap / d theta_other = -dh
    g_owner = s * (-ey * dx + ex * dy) + dh
    g_other = -dh
    a_ub[r, jj] -= grad_xj
    a_ub[r, ii] += grad_xj
    a_ub[r, n + jj] -= grad_yj
    a_ub[r, n + ii] += grad_yj
    so, st = slot[owner], slot[other]
    mo, mt = so >= 0, st >= 0
    a_ub[r[mo], 2 * n + so[mo]] -= g_owner[mo]
    a_ub[r[mt], 2 * n + st[mt]] -= g_other[mt]
    a_ub[r, i_slack] = -1.0
    b_ub[r] = g

    # Wall rows.
    w = half_width(cfg.th)
    c, sn = np.cos(cfg.th), np.sin(cfg.th)
    dw = (-np.sign(c) * sn + np.sign(sn) * c) / 2.0
    k = np.arange(n)
    for q, (coord, off, upper) in enumerate(
        ((cfg.x, 0, False), (cfg.y, n, False), (cfg.x, 0, True), (cfg.y, n, True))
    ):
        rr = m + q * n + k
        if not upper:
            # coord - w >= 0  ->  -d coord + dw dth - slack <= coord - w
            a_ub[rr, off + k] = -1.0
            a_ub[rr[free], 2 * n + slot[free]] = dw[free]
            b_ub[rr] = coord - w
        else:
            # side - coord - w >= 0 -> d coord + dw dth - dside - slack <= side - coord - w
            a_ub[rr, off + k] = 1.0
            a_ub[rr[free], 2 * n + slot[free]] = dw[free]
            a_ub[rr, i_side] = -1.0
            b_ub[rr] = cfg.side - coord - w
        a_ub[rr, i_slack] = -1.0

    cost = np.zeros(nv)
    cost[i_side] = 1.0
    cost[i_slack] = PENALTY
    bounds: list[tuple[float, float | None]] = [(-trust, trust)] * (2 * n)
    for f in free:
        bounds.append(
            (max(-trust_angle, lo[f] - cfg.th[f]), min(trust_angle, hi[f] - cfg.th[f]))
        )
    bounds.append((-trust, trust))
    bounds.append((0.0, None))
    res = linprog(
        cost,
        A_ub=a_ub,
        b_ub=b_ub,
        bounds=bounds,
        method="highs",
        options={"primal_feasibility_tolerance": 1e-10, "dual_feasibility_tolerance": 1e-10},
    )
    if res.status != 0 or res.x is None:
        return None
    d = res.x
    out = cfg.copy()
    out.x += d[:n]
    out.y += d[n : 2 * n]
    out.th[free] += d[2 * n : 2 * n + len(free)]
    out.th = np.minimum(np.maximum(out.th, lo), hi)
    out.side += d[i_side]
    return out


def compact(
    start: Config,
    lo: np.ndarray,
    hi: np.ndarray,
    max_iter: int = 400,
    trust0: float = 0.1,
) -> tuple[Config, float]:
    """Run successive LPs to a local minimum of the side. Returns (config, violation)."""
    cfg = start.copy()
    trust = trust0
    merit = cfg.side + PENALTY * max(violation(cfg), 0.0)
    for _ in range(max_iter):
        new = slp_step(cfg, lo, hi, trust, trust)
        if new is None:
            trust *= 0.5
            if trust < 1e-7:
                break
            continue
        new_merit = new.side + PENALTY * max(violation(new), 0.0)
        if new_merit < merit - 1e-11:
            cfg, merit = new, new_merit
            trust = min(trust * 1.5, trust0)
        else:
            trust *= 0.5
            if trust < 1e-7:
                break
    # Final rounds with the angles frozen: the constraints are then exactly linear.
    frozen_lo, frozen_hi = cfg.th.copy(), cfg.th.copy()
    for trust in (1e-3, 1e-4, 1e-5, 1e-6):
        for _ in range(4):
            new = slp_step(cfg, frozen_lo, frozen_hi, trust, 0.0)
            if new is None:
                break
            cfg = new
    return inflate(cfg)


def inflate(cfg: Config) -> tuple[Config, float]:
    """Remove a residual violation v <= 1e-6 by scaling the centres out from the origin.

    With every pair's best gap >= -v and every wall slack >= -v, centres scaled by
    lam = 1 + 2 v / (1 - 2 v) and side lam * (side + v) are feasible: a gap along a fixed
    axis grows by (lam - 1) * |d . D| >= (lam - 1) * (1 - v), and a lower wall slack by
    (lam - 1) * (1/2 - v). The side this returns is therefore never understated.
    """
    v = violation(cfg)
    for _ in range(3):
        if v <= 0.0 or v > 1e-6:
            break
        lam = 1.0 + 2.0 * v / (1.0 - 2.0 * v) + 1e-15
        cfg = Config(cfg.x * lam, cfg.y * lam, cfg.th.copy(), lam * (cfg.side + v))
        v = violation(cfg)
    return cfg, v


def angle_bounds(n: int, tilted: list[int], lo_deg: float, hi_deg: float) -> tuple[np.ndarray, np.ndarray]:
    """Angle bounds: zero for parallel squares, [lo, hi] degrees for the tilted ones."""
    lo = np.zeros(n)
    hi = np.zeros(n)
    for t in tilted:
        lo[t] = lo_deg * DEG
        hi[t] = hi_deg * DEG
    return lo, hi


# ---------------------------------------------------------------------------
# Starts


def lattice_start(
    rng: np.random.Generator,
    places: list[tuple[float, float]],
    side: float,
    lo_deg: float,
    hi_deg: float,
    jitter: float,
) -> Config:
    """16 parallel squares on a jittered 4 x 4 lattice in [0, side]^2, tilted at places.

    places are in lattice units: (a, b) with a, b in [0, 4] maps to (a, b) * side / 4.
    """
    step = side / 4.0
    xs, ys = [], []
    for r in range(4):
        for c in range(4):
            xs.append((c + 0.5) * step + rng.uniform(-jitter, jitter))
            ys.append((r + 0.5) * step + rng.uniform(-jitter, jitter))
    th = [0.0] * 16
    for a, b in places:
        xs.append(a * step)
        ys.append(b * step)
        th.append(rng.uniform(lo_deg, hi_deg) * DEG)
    return Config(np.array(xs), np.array(ys), np.array(th), side)


def motif_start(
    rng: np.random.Generator,
    gaps: list[tuple[int, int]],
    lo_deg: float,
    hi_deg: float,
) -> Config:
    """The 5-square motif at each interstice: open the lattice by 1/sqrt 2 around it.

    For an interstice (a, b), columns right of a move right by 1/sqrt 2 in rows b - 1 and
    b, and rows above b move up by 1/sqrt 2 in columns a - 1 and a (0-based rows and
    columns; the interstice (a, b) is the corner shared by cells (a-1..a, b-1..b)).
    Overlaps this creates are left to the elastic LP.
    """
    g = 1.0 / math.sqrt(2.0)
    x = np.array([[c + 0.5 for c in range(4)] for _ in range(4)])
    y = np.array([[r + 0.5 for _ in range(4)] for r in range(4)])
    tx, ty = [], []
    for a, b in gaps:
        for r in (b - 1, b):
            x[r, a:] += g
        for c in (a - 1, a):
            y[b:, c] += g
        tx.append(float(x[b - 1 : b + 1, a - 1 : a + 1].mean()))
        ty.append(float(y[b - 1 : b + 1, a - 1 : a + 1].mean()))
    xs = list(x.ravel() + rng.uniform(-0.02, 0.02, 16))
    ys = list(y.ravel() + rng.uniform(-0.02, 0.02, 16))
    th = [0.0] * 16
    for px, py in zip(tx, ty, strict=True):
        xs.append(px)
        ys.append(py)
        th.append(rng.uniform(lo_deg, hi_deg) * DEG)
    side = max(max(xs), max(ys)) + 0.75
    return Config(np.array(xs), np.array(ys), np.array(th), side)


def random_start(
    rng: np.random.Generator, n: int, tilted: list[int], side: float, lo_deg: float, hi_deg: float
) -> Config:
    """Uniform centres in a loose box."""
    x = rng.uniform(0.7, side - 0.7, n)
    y = rng.uniform(0.7, side - 0.7, n)
    th = np.zeros(n)
    for t in tilted:
        th[t] = rng.uniform(lo_deg, hi_deg) * DEG
    return Config(x, y, th, side)


def read_record(path: Path) -> Config:
    """Read a witness YAML of this repository (centre-angle, decimal strings).

    A minimal line reader for the one layout the record uses; no YAML library.
    """
    side = None
    cx: list[float] = []
    cy: list[float] = []
    ang: list[float] = []
    lines = path.read_text(encoding="utf-8").splitlines()
    i = 0
    while i < len(lines):
        s = lines[i].strip()
        if s.startswith("side:") and side is None:
            side = float(s.split(":", 1)[1].strip().strip("'\""))
        if s == "center:":
            cx.append(float(lines[i + 1].strip().lstrip("- ").strip("'\"")))
            cy.append(float(lines[i + 2].strip().lstrip("- ").strip("'\"")))
            i += 2
        elif s.startswith("angle:"):
            ang.append(float(s.split(":", 1)[1].strip().strip("'\"")))
        i += 1
    if side is None or not (len(cx) == len(cy) == len(ang)):
        raise ValueError(f"cannot read {path}")
    return Config(np.array(cx), np.array(cy), np.array(ang) * DEG, side)


def read_mira(path: Path) -> Config:
    """Read six-tilt18.json of issue 1050: numbers a + b sqrt 7, orientation bit."""
    data = json.loads(path.read_text(encoding="utf-8"))
    r7 = math.sqrt(7.0)

    def val(pair: list[str]) -> float:
        return float(Fraction(pair[0])) + float(Fraction(pair[1])) * r7

    tilt = math.atan2((r7 - 1) / 4, (r7 + 1) / 4)
    cx, cy, ang = [], [], []
    for _mark, bit, px, py in data["centers"]:
        cx.append(val(px))
        cy.append(val(py))
        ang.append(tilt if bit else 0.0)
    return Config(np.array(cx), np.array(cy), np.array(ang), val(data["side"]))


def describe(cfg: Config) -> dict[str, object]:
    """Counts and tilts of a packing, reduced to [0, 45] degrees."""
    red = []
    for t in cfg.th:
        a = (t / DEG) % 90.0
        red.append(min(a, 90.0 - a))
    tilted = [round(a, 9) for a in red if a > 1e-9]
    return {
        "n": len(cfg.x),
        "side": cfg.side,
        "violation": violation(cfg),
        "axis_parallel": sum(1 for a in red if a <= 1e-9),
        "tilted": len(tilted),
        "reduced_tilts_deg": sorted(tilted),
    }


def derived_starts(
    base: Config, rng: np.random.Generator, lo_deg: float, hi_deg: float, scale: float
) -> list[tuple[str, Config]]:
    """Every pair of the base packing's tilted squares kept tilted, the rest set parallel.

    The kept pair is moved to the end (indices 16, 17), turned into [lo, hi], and the
    centres are scaled out about the box centre.
    """
    red = (base.th / DEG) % 90.0
    tilted = [i for i in range(len(red)) if min(red[i], 90.0 - red[i]) > 1e-9]
    out = []
    for a, b in combinations(tilted, 2):
        for variant in ("lo", "hi", "rand"):
            order = [i for i in range(len(red)) if i not in (a, b)] + [a, b]
            x = base.x[order].copy()
            y = base.y[order].copy()
            mid = base.side / 2.0
            x = mid * scale + (x - mid) * scale
            y = mid * scale + (y - mid) * scale
            th = np.zeros(len(order))
            for k in (16, 17):
                if variant == "lo":
                    th[k] = lo_deg * DEG
                elif variant == "hi":
                    th[k] = hi_deg * DEG
                else:
                    th[k] = rng.uniform(lo_deg, hi_deg) * DEG
            x += rng.uniform(-0.01, 0.01, len(x))
            y += rng.uniform(-0.01, 0.01, len(y))
            out.append((f"pair{a}-{b}-{variant}", Config(x, y, th, base.side * scale)))
    return out


# ---------------------------------------------------------------------------
# Drivers


def emit(fh, record: dict[str, object]) -> None:
    fh.write(json.dumps(record) + "\n")
    fh.flush()


def cfg_json(cfg: Config) -> dict[str, object]:
    return {
        "side": cfg.side,
        "x": [float(v) for v in cfg.x],
        "y": [float(v) for v in cfg.y],
        "angle_deg": [float(v / DEG) for v in cfg.th],
    }


def run_one(
    kind: str, label: str, start: Config, lo: np.ndarray, hi: np.ndarray, fh, best: dict[str, object]
) -> float | None:
    cfg, v = compact(start, lo, hi)
    ok = v <= TOL
    rec: dict[str, object] = {"kind": kind, "label": label, "side": cfg.side, "violation": v, "valid": ok}
    if ok and (best.get("side") is None or cfg.side < best["side"] - 1e-10):  # type: ignore[operator]
        best["side"] = cfg.side
        best["config"] = cfg_json(cfg)
        best["kind"] = kind
        best["label"] = label
        rec["new_best"] = True
        rec["config"] = cfg_json(cfg)
    elif ok and cfg.side < THRESHOLD - TOL:
        rec["config"] = cfg_json(cfg)
    emit(fh, rec)
    return cfg.side if ok else None


def perturb(rng: np.random.Generator, cfg: Config, lo: np.ndarray, hi: np.ndarray) -> Config:
    """A basin-hopping move: shake some squares, maybe re-place a tilted one, loosen."""
    out = cfg.copy()
    n = len(out.x)
    mode = rng.integers(0, 4)
    scale = 1.0 + rng.uniform(0.01, 0.06)
    mid = out.side / 2.0
    out.x = mid * scale + (out.x - mid) * scale
    out.y = mid * scale + (out.y - mid) * scale
    out.side *= scale
    amp = rng.uniform(0.02, 0.35)
    k = int(rng.integers(1, n + 1))
    idx = rng.choice(n, k, replace=False)
    out.x[idx] += rng.uniform(-amp, amp, k)
    out.y[idx] += rng.uniform(-amp, amp, k)
    free = np.flatnonzero(hi > lo)
    if mode >= 1:
        for f in free:
            out.th[f] = rng.uniform(lo[f], hi[f])
    if mode == 2 and len(free) > 0:
        f = int(rng.choice(free))
        out.x[f] = rng.uniform(0.7, out.side - 0.7)
        out.y[f] = rng.uniform(0.7, out.side - 0.7)
    if mode == 3 and len(free) > 0:
        f = int(rng.choice(free))
        g = int(rng.integers(0, n))
        out.x[[f, g]] = out.x[[g, f]]
        out.y[[f, g]] = out.y[[g, f]]
    return out


def family_places() -> list[tuple[str, list[tuple[float, float]]]]:
    """Unordered pairs of places for two tilted squares on the 4 x 4 lattice."""
    inter = [(float(a), float(b)) for a in (1, 2, 3) for b in (1, 2, 3)]
    walls = [(float(a), b) for a in (1, 2, 3) for b in (0.15, 3.85)]
    walls += [(a, float(b)) for b in (1, 2, 3) for a in (0.15, 3.85)]
    mids = [(a + 0.5, b) for a in range(4) for b in (0.15, 3.85)]
    mids += [(a, b + 0.5) for b in range(4) for a in (0.15, 3.85)]
    corners = [(0.15, 0.15), (3.85, 0.15), (0.15, 3.85), (3.85, 3.85)]
    edges = [(a + 0.5, float(b)) for a in range(4) for b in (1, 2, 3)]
    edges += [(float(a), b + 0.5) for a in (1, 2, 3) for b in range(4)]
    named = (
        [("gap", p) for p in inter]
        + [("wall", p) for p in walls]
        + [("wallmid", p) for p in mids]
        + [("corner", p) for p in corners]
        + [("edge", p) for p in edges]
    )
    out = []
    for i in range(len(named)):
        for j in range(i, len(named)):
            (ka, pa), (kb, pb) = named[i], named[j]
            if pa == pb:
                pb = (pb[0] + 0.3, pb[1] + 0.3)
            out.append((f"{ka}{pa}+{kb}{pb}", [pa, pb]))
    return out


def search_family(args: argparse.Namespace) -> None:
    """The family search: n parallel + k tilted in [lo, hi] degrees."""
    rng = np.random.default_rng(args.seed)
    n_par, n_tilt = args.parallel, args.tilted
    n = n_par + n_tilt
    tilted = list(range(n_par, n))
    lo, hi = angle_bounds(n, tilted, args.lo, args.hi)
    best: dict[str, object] = {"side": None}
    counts: dict[str, int] = {}
    valid: dict[str, int] = {}
    least: dict[str, float] = {}
    t0 = time.process_time()
    deadline = t0 + args.seconds

    def note(kind: str, side: float | None) -> None:
        counts[kind] = counts.get(kind, 0) + 1
        if side is not None:
            valid[kind] = valid.get(kind, 0) + 1
            least[kind] = min(least.get(kind, math.inf), side)

    with open(args.out, "a", encoding="utf-8") as fh:
        emit(fh, {"event": "begin", "args": {k: v for k, v in vars(args).items() if k != "func"}, "threshold": THRESHOLD})
        # Configurations handed over from a narrower family (control K4): each is a start.
        for src in args.pool_from:
            for line in Path(src).read_text(encoding="utf-8").splitlines():
                rec0 = json.loads(line)
                c0 = rec0.get("best_config") if rec0.get("event") == "end" else None
                if c0 and len(c0["x"]) == n:
                    st = Config(np.array(c0["x"]), np.array(c0["y"]), np.array(c0["angle_deg"]) * DEG, float(c0["side"]))
                    st.th = np.minimum(np.maximum(st.th, lo), hi)
                    note("handed-over", run_one("handed-over", Path(src).name, st, lo, hi, fh, best))
        # (iii) derived from named packings
        for name, path, reader in (("record", args.record, read_record), ("mira", args.mira, read_mira)):
            if path is None or (n_par, n_tilt) != (16, 2):
                continue
            base = reader(Path(path))
            emit(fh, {"event": "base", "name": name, **describe(base)})
            for rep in range(args.derived_reps):
                for scale in (1.08, 1.15):
                    for label, st in derived_starts(base, rng, args.lo, args.hi, scale):
                        if time.process_time() > deadline:
                            break
                        note(f"derived-{name}", run_one(f"derived-{name}", f"{label}-s{scale}-r{rep}", st, lo, hi, fh, best))
        # (ii) lattice places and (iv) motif
        if (n_par, n_tilt) == (16, 2):
            places = family_places()
            for rep in range(args.lattice_reps):
                for label, pl in places:
                    if time.process_time() > deadline:
                        break
                    side0 = rng.uniform(5.0, 5.6)
                    st = lattice_start(rng, pl, side0, args.lo, args.hi, jitter=rng.uniform(0.0, 0.12))
                    kind = "lattice-" + "+".join(sorted(p.split("(")[0] for p in label.split("+")))
                    note(kind, run_one(kind, f"{label}-r{rep}", st, lo, hi, fh, best))
            gap_pairs = [(label, pl) for label, pl in places if label.count("gap") == 2]
            for rep in range(args.gap_reps):
                for label, pl in gap_pairs:
                    if time.process_time() > deadline:
                        break
                    side0 = rng.uniform(4.9, 5.4)
                    st = lattice_start(rng, pl, side0, args.lo, args.hi, jitter=rng.uniform(0.0, 0.2))
                    note("lattice-gap+gap-extra", run_one("lattice-gap+gap-extra", f"{label}-x{rep}", st, lo, hi, fh, best))
            inter = [(a, b) for a in (1, 2, 3) for b in (1, 2, 3)]
            for rep in range(args.motif_reps):
                for ga, gb in combinations(inter, 2):
                    if time.process_time() > deadline:
                        break
                    st = motif_start(rng, [ga, gb], args.lo, args.hi)
                    note("motif", run_one("motif", f"{ga}+{gb}-r{rep}", st, lo, hi, fh, best))
        # (i) random starts, then basin hopping from the best, until the deadline
        k = 0
        while time.process_time() < deadline and k < args.random_starts:
            st = random_start(rng, n, tilted, rng.uniform(5.2, 6.0) * math.sqrt(n / 18.0), args.lo, args.hi)
            note("random", run_one("random", f"r{k}", st, lo, hi, fh, best))
            k += 1
        pool: list[Config] = []
        if best.get("config") is not None:
            c = best["config"]
            pool.append(
                Config(np.array(c["x"]), np.array(c["y"]), np.array(c["angle_deg"]) * DEG, float(c["side"]))  # type: ignore[index]
            )
        k = 0
        while time.process_time() < deadline and pool and k < args.hops:
            base_cfg = pool[int(rng.integers(0, len(pool)))]
            st = perturb(rng, base_cfg, lo, hi)
            cfg, v = compact(st, lo, hi)
            ok = v <= TOL
            rec: dict[str, object] = {"kind": "hop", "label": f"h{k}", "side": cfg.side, "violation": v, "valid": ok}
            if ok and cfg.side < float(best["side"]) - 1e-10:  # type: ignore[arg-type]
                best.update(side=cfg.side, config=cfg_json(cfg), kind="hop", label=f"h{k}")
                rec["new_best"] = True
                rec["config"] = cfg_json(cfg)
            if ok and cfg.side < float(best["side"]) + args.pool_window:  # type: ignore[arg-type]
                pool.append(cfg)
                pool.sort(key=lambda c: c.side)
                del pool[args.pool_size :]
            emit(fh, rec)
            note("hop", cfg.side if ok else None)
            k += 1
        summary = {
            "event": "end",
            "cpu_seconds": time.process_time() - t0,
            "starts": counts,
            "valid": valid,
            "least_by_kind": least,
            "best_side": best.get("side"),
            "best_kind": best.get("kind"),
            "best_label": best.get("label"),
            "best_config": best.get("config"),
            "below_threshold": bool(best.get("side") is not None and float(best["side"]) < THRESHOLD - TOL),  # type: ignore[arg-type]
        }
        emit(fh, summary)
    print(json.dumps({k: v for k, v in summary.items() if k != "best_config"}, indent=1))


def control_free(args: argparse.Namespace) -> None:
    """K2: all tilts free, start from a named packing; K3: all free, random starts."""
    rng = np.random.default_rng(args.seed)
    out: dict[str, object] = {}
    for name, path, reader in (("record", args.record, read_record), ("mira", args.mira, read_mira)):
        if path is None:
            continue
        base = reader(Path(path))
        n = len(base.x)
        info = describe(base)
        lo = np.full(n, -math.pi)
        hi = np.full(n, math.pi)
        cfg, v = compact(base, lo, hi)
        loose = base.copy()
        mid = loose.side / 2
        loose.x = mid * 1.02 + (loose.x - mid) * 1.02
        loose.y = mid * 1.02 + (loose.y - mid) * 1.02
        loose.side *= 1.02
        cfg2, v2 = compact(loose, lo, hi)
        out[name] = {
            "as_read": info,
            "after_compaction": {"side": cfg.side, "violation": v},
            "loosened_2pct_then_compacted": {"side": cfg2.side, "violation": v2},
        }
    t0 = time.process_time()
    sides = []
    n = 18
    lo = np.full(n, -math.pi)
    hi = np.full(n, math.pi)
    k = 0
    while time.process_time() - t0 < args.seconds and k < args.random_starts:
        st = random_start(rng, n, list(range(n)), rng.uniform(5.2, 6.0), 0.0, 90.0)
        cfg, v = compact(st, lo, hi)
        if v <= TOL:
            sides.append(cfg.side)
        k += 1
    sides.sort()
    out["free_random"] = {
        "starts": k,
        "valid": len(sides),
        "least": sides[0] if sides else None,
        "quartiles": [sides[len(sides) * q // 4] for q in (1, 2, 3)] if sides else None,
        "cpu_seconds": time.process_time() - t0,
    }
    Path(args.out).write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(out, indent=1))


def selftest(_args: argparse.Namespace) -> None:
    """Gradient and geometry checks on synthetic inputs."""
    rng = np.random.default_rng(7)
    # 1. two unit squares side by side touch with gap 0; shifted apart by 0.25 gap 0.25
    cfg = Config(np.array([0.5, 1.75]), np.array([0.5, 0.5]), np.array([0.0, 0.0]), 3.0)
    gaps, best = pair_gaps(cfg, np.array([0]), np.array([1]))
    assert abs(gaps[0, best[0]] - 0.25) < 1e-15, gaps
    # 2. a 45-degree square whose corner touches the side of an axis square
    cfg = Config(np.array([0.5, 1.0 + math.sqrt(0.5)]), np.array([0.5, 0.5]), np.array([0.0, math.pi / 4]), 3.0)
    gaps, best = pair_gaps(cfg, np.array([0]), np.array([1]))
    assert abs(gaps[0].max()) < 1e-12, gaps
    # 3. the s(5) packing is feasible at 2 + 1/sqrt 2 and infeasible below
    s5 = 2 + math.sqrt(0.5)
    x = np.array([0.5, s5 - 0.5, 0.5, s5 - 0.5, s5 / 2])
    y = np.array([0.5, 0.5, s5 - 0.5, s5 - 0.5, s5 / 2])
    th = np.array([0, 0, 0, 0, math.pi / 4])
    assert abs(violation(Config(x, y, th, s5))) < 1e-12
    # 4. finite-difference check of the LP's gradients through one small step
    for _ in range(200):
        n = 4
        cfg = Config(rng.uniform(0, 3, n), rng.uniform(0, 3, n), rng.uniform(0, 1.5, n), 4.0)
        ii, jj = np.triu_indices(n, 1)
        gaps, best = pair_gaps(cfg, ii, jj)
        g0 = gaps[np.arange(len(ii)), best]
        h = 1e-6
        for var in range(3 * n):
            c2 = cfg.copy()
            arr = (c2.x, c2.y, c2.th)[var // n]
            arr[var % n] += h
            gaps2, _ = pair_gaps(c2, ii, jj)
            g1 = gaps2[np.arange(len(ii)), best]
            num = (g1 - g0) / h
            # analytic, recomputed as in slp_step
            owner = np.where(best < 2, ii, jj)
            other = np.where(best < 2, jj, ii)
            ang = cfg.th[owner] + (best % 2) * (math.pi / 2)
            ex, ey = np.cos(ang), np.sin(ang)
            dx = cfg.x[jj] - cfg.x[ii]
            dy = cfg.y[jj] - cfg.y[ii]
            p = ex * dx + ey * dy
            s = np.where(p >= 0, 1.0, -1.0)
            rel = cfg.th[other] - ang
            dh = (-np.sign(np.cos(rel)) * np.sin(rel) + np.sign(np.sin(rel)) * np.cos(rel)) / 2.0
            ana = np.zeros(len(ii))
            v = var % n
            if var // n == 0:
                ana = np.where(jj == v, s * ex, 0.0) - np.where(ii == v, s * ex, 0.0)
            elif var // n == 1:
                ana = np.where(jj == v, s * ey, 0.0) - np.where(ii == v, s * ey, 0.0)
            else:
                ana = np.where(owner == v, s * (-ey * dx + ex * dy) + dh, 0.0) + np.where(other == v, -dh, 0.0)
            assert np.allclose(num, ana, atol=2e-4), (num, ana)
    print("SELFTEST_OK")


def main() -> None:
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="mode", required=True)
    f = sub.add_parser("family")
    f.add_argument("--parallel", type=int, default=16)
    f.add_argument("--tilted", type=int, default=2)
    f.add_argument("--lo", type=float, default=36.0)
    f.add_argument("--hi", type=float, default=54.0)
    f.add_argument("--seed", type=int, default=1115)
    f.add_argument("--seconds", type=float, default=3300.0)
    f.add_argument("--record", default=None)
    f.add_argument("--mira", default=None)
    f.add_argument("--derived-reps", type=int, default=2)
    f.add_argument("--lattice-reps", type=int, default=1)
    f.add_argument("--gap-reps", type=int, default=10)
    f.add_argument("--pool-from", action="append", default=[])
    f.add_argument("--motif-reps", type=int, default=3)
    f.add_argument("--random-starts", type=int, default=200)
    f.add_argument("--hops", type=int, default=10**9)
    f.add_argument("--pool-size", type=int, default=12)
    f.add_argument("--pool-window", type=float, default=0.03)
    f.add_argument("--out", required=True)
    f.set_defaults(func=search_family)
    c = sub.add_parser("free")
    c.add_argument("--record", default=None)
    c.add_argument("--mira", default=None)
    c.add_argument("--seed", type=int, default=1115)
    c.add_argument("--seconds", type=float, default=600.0)
    c.add_argument("--random-starts", type=int, default=10**9)
    c.add_argument("--out", required=True)
    c.set_defaults(func=control_free)
    s = sub.add_parser("selftest")
    s.set_defaults(func=selftest)
    args = ap.parse_args()
    args.func(args)


if __name__ == "__main__":
    sys.exit(main())
