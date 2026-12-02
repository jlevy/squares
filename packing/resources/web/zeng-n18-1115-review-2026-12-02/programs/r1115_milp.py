"""C3, test T9: the proof's reduced problem solved globally, by another method.

The proof of issue 1115 replaces each tilted square by a diamond of sum-radius r and
shows that 16 parallel unit squares and two such diamonds do not fit a side below
4 + 4r/3 (r = 0.618 gives 603/125). That reduced problem is piecewise linear, so its
least side is a mixed-integer linear program. This program solves it with HiGHS (through
scipy.optimize.milp) and reports the least d = L - 4.

What it takes from the proof: only the labelling (proof.md, "Labeling the sixteen
parallel squares"), which this review checked by hand and by T2 and T3: for L < 5 the
square (i, j) has centre (i + 1/2 + p_ij, j + 1/2 + q_ij) with 0 <= p, q <= d, p
nondecreasing along rows and q along columns. Under those bounds two parallel squares
can overlap only if they are diagonal neighbours, and for those the program keeps the
disjunction. It takes nothing from the later sections: where a diamond may sit, what it
forces on its neighbours and which pairs of places are possible are all left to the
solver. A result d* >= 4r/3 (to solver tolerance) therefore confirms those sections by a
global search; a result below would be a configuration of the reduced problem that the
proof's case analysis missed.

It is floating point with the solver's tolerances, so it is evidence, not proof. The
result is valid as a statement about packings only while d* < 1.

To give the solver tight bounds the centre of each diamond is confined to a cell of a
grid on [0, 5]^2 and every combination of cells is solved; the cells partition the places
a centre can be and assume nothing else.

Usage: python -I r1115_milp.py R [DIAMONDS] [--split N] [--time S] [--fix-d D] [--out F]
(R a decimal or a/b; cells have side 1/N; S is the time limit per cell combination)
"""

from __future__ import annotations

import json
import sys
import time
from fractions import Fraction

import numpy as np
from scipy.optimize import Bounds, LinearConstraint, milp
from scipy.sparse import lil_matrix

class Model:
    """A small builder: columns with bounds, rows a . x >= b, and switched rows.

    A switched row holds when its binary is 1. Its big-M is the least that makes the row
    vacuous at 0, computed from the column bounds, so the relaxation is as tight as the
    bounds allow; a row that cannot hold fixes its binary to 0.
    """

    def __init__(self) -> None:
        self.lb: list[float] = []
        self.ub: list[float] = []
        self.integer: list[int] = []
        self.rows: list[tuple[dict[int, float], float]] = []

    def var(self, lb: float, ub: float, integer: bool = False) -> int:
        self.lb.append(lb)
        self.ub.append(ub)
        self.integer.append(1 if integer else 0)
        return len(self.lb) - 1

    def ge(self, coeffs: dict[int, float], rhs: float) -> None:
        self.rows.append((coeffs, rhs))

    def switched(self, b: int, coeffs: dict[int, float], rhs: float) -> None:
        lo = sum(min(c * self.lb[v], c * self.ub[v]) for v, c in coeffs.items())
        hi = sum(max(c * self.lb[v], c * self.ub[v]) for v, c in coeffs.items())
        if hi < rhs - 1e-9:
            self.ub[b] = 0.0
            return
        if lo >= rhs:
            return
        big = rhs - lo
        row = dict(coeffs)
        row[b] = -big
        self.rows.append((row, rhs - big))


def scaled(expr: dict[int, float], s: float) -> dict[int, float]:
    return {k: s * v for k, v in expr.items()}


def merged(a: dict[int, float], b: dict[int, float]) -> dict[int, float]:
    out = dict(a)
    for key, val in b.items():
        out[key] = out.get(key, 0.0) + val
    return out


Cell = tuple[float, float, float, float]  # x_lo, x_hi, y_lo, y_hi of a diamond centre


def build(r: float, cells: list[Cell], order: bool) -> tuple[Model, int, dict[str, object]]:
    """The reduced problem with one diamond per cell (its centre confined to the cell)."""
    m = Model()
    d = m.var(0.0, 0.999)
    p = [[m.var(0.0, 0.999) for _j in range(4)] for _i in range(4)]
    q = [[m.var(0.0, 0.999) for _j in range(4)] for _i in range(4)]
    for i in range(4):
        for j in range(4):
            m.ge({d: 1.0, p[i][j]: -1.0}, 0.0)
            m.ge({d: 1.0, q[i][j]: -1.0}, 0.0)
            if i < 3:
                m.ge({p[i + 1][j]: 1.0, p[i][j]: -1.0}, 0.0)
            if j < 3:
                m.ge({q[i][j + 1]: 1.0, q[i][j]: -1.0}, 0.0)
    # Diagonal neighbours: centres differ by (1 + dp, +-1 + dq); disjoint iff dp >= 0 or
    # the vertical difference has absolute value >= 1.
    for i in range(3):
        for j in range(3):
            # (i, j) and (i+1, j+1): p' >= p or q' >= q
            z = m.var(0, 1, True)
            m.ge({p[i + 1][j + 1]: 1.0, p[i][j]: -1.0, z: -1.0}, -1.0)  # z = 1: dp >= 0
            m.ge({q[i + 1][j + 1]: 1.0, q[i][j]: -1.0, z: 1.0}, 0.0)  # z = 0: dq >= 0
            # (i, j+1) and (i+1, j): p[i+1][j] >= p[i][j+1] or q[i][j+1] >= q[i+1][j]
            z = m.var(0, 1, True)
            m.ge({p[i + 1][j]: 1.0, p[i][j + 1]: -1.0, z: -1.0}, -1.0)
            m.ge({q[i][j + 1]: 1.0, q[i + 1][j]: -1.0, z: 1.0}, 0.0)
    cx, cy = [], []
    for x_lo, x_hi, y_lo, y_hi in cells:
        cx.append(m.var(max(x_lo, r), min(x_hi, 5.0 - r)))
        cy.append(m.var(max(y_lo, r), min(y_hi, 5.0 - r)))
    for t in range(len(cells)):
        # inside the box: c <= 4 + d - r
        m.ge({d: 1.0, cx[t]: -1.0}, r - 4.0)
        m.ge({d: 1.0, cy[t]: -1.0}, r - 4.0)
        for i in range(4):
            for j in range(4):
                # X = cx - (i + 1/2 + p), Y = cy - (j + 1/2 + q); the open diamond misses
                # the open square iff (|X| - 1/2)_+ + (|Y| - 1/2)_+ >= r: one of 8 cases.
                x_expr, x_const = {cx[t]: 1.0, p[i][j]: -1.0}, -(i + 0.5)
                y_expr, y_const = {cy[t]: 1.0, q[i][j]: -1.0}, -(j + 0.5)
                choice = []
                for s in (1, -1):
                    b = m.var(0, 1, True)
                    choice.append(b)
                    m.switched(b, scaled(x_expr, s), 0.5 + r - s * x_const)
                    b = m.var(0, 1, True)
                    choice.append(b)
                    m.switched(b, scaled(y_expr, s), 0.5 + r - s * y_const)
                for sx, sy in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
                    b = m.var(0, 1, True)
                    choice.append(b)
                    m.switched(b, scaled(x_expr, sx), 0.5 - sx * x_const)
                    m.switched(b, scaled(y_expr, sy), 0.5 - sy * y_const)
                    m.switched(
                        b,
                        merged(scaled(x_expr, sx), scaled(y_expr, sy)),
                        1.0 + r - sx * x_const - sy * y_const,
                    )
                m.ge(dict.fromkeys(choice, 1.0), 1.0)
    if len(cells) == 2:
        choice = []
        for sx, sy in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
            b = m.var(0, 1, True)
            choice.append(b)
            m.switched(b, {cx[1]: sx, cx[0]: -sx, cy[1]: sy, cy[0]: -sy}, 2 * r)
        m.ge(dict.fromkeys(choice, 1.0), 1.0)
        if order:
            m.ge({cx[1]: 1.0, cx[0]: -1.0}, 0.0)  # symmetry: the first diamond is the left one
    names = {"d": d, "p": p, "q": q, "cx": cx, "cy": cy}
    return m, d, names


def solve(r: float, cells: list[Cell], order: bool, fix_d: float | None, time_limit: float) -> dict[str, object]:
    m, d, names = build(r, cells, order)
    n = len(m.lb)
    a = lil_matrix((len(m.rows), n))
    lo = np.empty(len(m.rows))
    for k, (coeffs, rhs) in enumerate(m.rows):
        for col, val in coeffs.items():
            a[k, col] = val
        lo[k] = rhs
    lb, ub = np.array(m.lb), np.array(m.ub)
    if fix_d is not None:
        lb[d] = ub[d] = fix_d
    cost = np.zeros(n)
    cost[d] = 1.0
    t0 = time.process_time()
    res = None
    presolve_used = True
    for presolve_used in (True, False):
        res = milp(
            cost,
            constraints=LinearConstraint(a.tocsr(), lo, np.inf),
            integrality=np.array(m.integer),
            bounds=Bounds(lb, ub),
            options={"time_limit": time_limit, "mip_rel_gap": 0.0, "presolve": presolve_used},
        )
        if res.status != 4:  # 4: HiGHS reported a solve error; retry without presolve
            break
    assert res is not None
    out: dict[str, object] = {
        "status": int(res.status),
        "message": str(res.message),
        "cpu_seconds": time.process_time() - t0,
        "binaries": int(sum(m.integer)),
        "rows": len(m.rows),
        "presolve": presolve_used,
    }
    if res.x is not None:
        x = res.x
        out["d"] = float(x[d])
        out["dual_bound"] = float(getattr(res, "mip_dual_bound", float("nan")))
        out["p"] = [[round(float(x[v]), 9) for v in row] for row in names["p"]]  # type: ignore[union-attr]
        out["q"] = [[round(float(x[v]), 9) for v in row] for row in names["q"]]  # type: ignore[union-attr]
        out["diamond_centres"] = [
            [round(float(x[a_]), 9), round(float(x[b_]), 9)]
            for a_, b_ in zip(names["cx"], names["cy"], strict=True)  # type: ignore[arg-type]
        ]
    return out


def by_cells(r: float, diamonds: int, split: int, time_limit: float, fix_d: float | None) -> dict[str, object]:
    """Solve the reduced problem cell by cell: each diamond centre in a square cell of
    side 1/split of the grid [0, 5]^2. With two diamonds every unordered pair of cells is
    solved, equal cells included. The cells partition where a centre can be; nothing
    else is assumed. Returns the least d and the cells that attain it."""
    step = 1.0 / split
    cells = [
        (a * step, (a + 1) * step, b * step, (b + 1) * step)
        for a in range(5 * split)
        for b in range(5 * split)
        if (a + 1) * step > r and a * step < 5.0 - r and (b + 1) * step > r and b * step < 5.0 - r
    ]
    t0 = time.process_time()
    results = []
    combos: list[list[Cell]]
    if diamonds == 1:
        combos = [[c] for c in cells]
    else:
        combos = [[cells[u], cells[v]] for u in range(len(cells)) for v in range(u, len(cells))]
    undecided = 0
    subdivided = 0
    queue = [(combo, 0) for combo in combos]
    while queue:
        combo, depth = queue.pop()
        res = solve(r, combo, False, fix_d, time_limit)
        if res["status"] == 4 and depth < 3:
            # HiGHS failed on this combination: cover it by the 4 (or 16) combinations of
            # half-size cells and solve those instead.
            subdivided += 1
            halves = []
            for x_lo, x_hi, y_lo, y_hi in combo:
                xm, ym = (x_lo + x_hi) / 2, (y_lo + y_hi) / 2
                halves.append(
                    [(x_lo, xm, y_lo, ym), (xm, x_hi, y_lo, ym), (x_lo, xm, ym, y_hi), (xm, x_hi, ym, y_hi)]
                )
            if len(halves) == 1:
                queue.extend(([c], depth + 1) for c in halves[0])
            else:
                queue.extend(([c0, c1], depth + 1) for c0 in halves[0] for c1 in halves[1])
            continue
        entry = {"cells": [list(c) for c in combo], "status": res["status"], "d": res.get("d")}
        if not res["presolve"]:
            entry["retried_without_presolve"] = True
        if res["status"] == 0:
            entry["solution"] = {k: res[k] for k in ("p", "q", "diamond_centres")}
        elif res["status"] != 2:  # 2 = infeasible: no placement with d <= 0.999
            undecided += 1
            entry["dual_bound"] = res.get("dual_bound")
            entry["message"] = res["message"]
        results.append(entry)
    feasible = [e for e in results if e["status"] == 0]
    best = min((e["d"] for e in feasible), default=None)
    attain = [e for e in feasible if best is not None and e["d"] <= best + 1e-7]
    return {
        "r": r,
        "diamonds": diamonds,
        "split": split,
        "fixed_d": fix_d,
        "cell_combinations": len(combos),
        "combinations_subdivided_after_solver_error": subdivided,
        "combinations_solved": len(results),
        "feasible_combinations": len(feasible),
        "infeasible_combinations": sum(1 for e in results if e["status"] == 2),
        "undecided_combinations": undecided,
        "least_d": best,
        "least_side": None if best is None else 4 + best,
        "proof_bound_4r_over_3": 4 * r / 3,
        "attained_in": attain[:8],
        "attained_count": len(attain),
        "retried_without_presolve": sum(1 for e in results if e.get("retried_without_presolve")),
        "undecided": [e for e in results if e["status"] not in (0, 2)][:20],
        "feasible_d_values": sorted({round(e["d"], 6) for e in feasible})[:12],
        "cpu_seconds": time.process_time() - t0,
    }


def main() -> int:
    args = sys.argv[1:]
    fix_d = None
    if "--fix-d" in args:
        k = args.index("--fix-d")
        fix_d = float(Fraction(args[k + 1]))
        del args[k : k + 2]
    limit = 600.0
    if "--time" in args:
        k = args.index("--time")
        limit = float(args[k + 1])
        del args[k : k + 2]
    split = 1
    if "--split" in args:
        k = args.index("--split")
        split = int(args[k + 1])
        del args[k : k + 2]
    r = float(Fraction(args[0]))
    diamonds = int(args[1]) if len(args) > 1 else 2
    out_path = None
    if "--out" in args:
        k = args.index("--out")
        out_path = args[k + 1]
        del args[k : k + 2]
        r = float(Fraction(args[0]))
        diamonds = int(args[1]) if len(args) > 1 else 2
    text = json.dumps(by_cells(r, diamonds, split, limit, fix_d), indent=1) + "\n"
    if out_path:
        # HiGHS writes diagnostics to the process's standard output; keep the receipt apart.
        with open(out_path, "w", encoding="utf-8") as fh:
            fh.write(text)
    else:
        sys.stdout.write(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
