"""Lane r1223: decide H1 (an exact solution of the contact system near the stored root).

Standard library only; run with `-I` from outside the source directory:

    python -I r1223_root.py INPUT.json [--stationary] [--out RECEIPT.json]

1. The rows of `r1223_model` are reduced to an independent subset by exact linear algebra
   over Q; every other row is recorded as an exact Q-combination of earlier rows, so it
   vanishes wherever they do.
2. A square system is formed: the independent rows alone when they are as many as the
   reduced variables; with `--stationary` (or when the input says so), the independent
   rows together with this lane's own stationarity equations
   `sum_r eta_r grad g_r = e_L` in the multipliers `eta`.
3. The centre is the stored root (with multipliers from a least-squares solve when
   stationary), refined by a few steps `x <- x - Y F(x)` in exact arithmetic, where `Y`
   is a binary64 inverse of the Jacobian. The centre is a hint: it decides nothing.
4. A Krawczyk test in outward-rounded interval arithmetic: with the box `X = x~ + [-r, r]`,
   `K(X) - x~ = -Y F(x~) + (I - Y J(X)) [-r, r]` strictly inside `(-r, r)` proves a unique
   zero of the square system in `X` and the nonsingularity of every Jacobian in `J(X)`.

The receipt gives the box of every reduced variable, the side's enclosure, the dependent
rows and the Krawczyk margins.
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from fractions import Fraction
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from r1223_model import PREC, Iv, Model, Poly, Span, float_inverse  # noqa: E402


def square_system(model: Model, stationary: bool) -> tuple[list[Poly], list[int], Span, int]:
    rows = model.row_polys()
    span = Span([p for _, _, p in rows])
    indep = span.independent
    m = len(model.red)
    polys = [rows[i][2] for i in indep]
    if not stationary:
        if len(indep) != m:
            raise SystemExit(f"{len(indep)} independent rows for {m} variables: not square")
        return polys, indep, span, m
    # stationarity: sum_r eta_r d g_r / d x_k - [k == 0] = 0, eta_r = variable m + r
    eqs = list(polys)
    for k in range(m):
        acc = Poly()
        for r, g in enumerate(polys):
            acc = acc + g.deriv(k) * Poly.var(m + r)
        if k == model.var[0]:
            acc = acc - 1
        eqs.append(acc)
    return eqs, indep, span, m


def jacobian(polys: list[Poly], nvar: int) -> list[list[Poly]]:
    return [[p.deriv(j) for j in range(nvar)] for p in polys]


def eval_float(p: Poly, x: list[float]) -> float:
    return float(p.eval(dict(enumerate(x)), one=1.0)) if p.t else 0.0


def round_grid(x: Fraction) -> Fraction:
    return Fraction(round(x * (1 << PREC)), 1 << PREC)


def initial_centre(model: Model, polys_rows: list[Poly], stationary: bool) -> list[Fraction]:
    """The stored reduced root and, when stationary, multipliers by least squares in
    binary64 (a hint for the refinement; nothing depends on its accuracy)."""
    m = len(model.red)
    x = [model.root[k] for k in range(m)]
    if not stationary:
        return x
    nb = len(polys_rows)
    xf = [float(v) for v in x]
    G = [[eval_float(g.deriv(k), xf) for g in polys_rows] for k in range(m)]
    e = [1.0 if k == model.var[0] else 0.0 for k in range(m)]
    GtG = [[sum(G[k][a] * G[k][b] for k in range(m)) for b in range(nb)] for a in range(nb)]
    Gte = [sum(G[k][a] * e[k] for k in range(m)) for a in range(nb)]
    inv = float_inverse(GtG)
    eta = [sum(inv[a][b] * Gte[b] for b in range(nb)) for a in range(nb)]
    return x + [Fraction(v) for v in eta]


def newton_refine(eqs: list[Poly], J: list[list[Poly]], x: list[Fraction], steps: int) -> list[Fraction]:
    xf = [float(v) for v in x]
    Jf = [[eval_float(p, xf) for p in row] for row in J]
    Y = float_inverse(Jf)
    Yq = [[Fraction(v) for v in row] for row in Y]
    n = len(x)
    x0 = list(x)
    bound = Fraction(1, 10**6)
    for _ in range(steps):
        vals = dict(enumerate(x))
        F = [p.eval(vals) for p in eqs]
        nx = [round_grid(x[i] - sum(Yq[i][j] * F[j] for j in range(n) if F[j])) for i in range(n)]
        if any(abs(nx[i] - x0[i]) > bound for i in range(n)):
            return x0  # the refinement is for tiny corrections only; give up, keep the hint
        x = nx
    return x


def krawczyk(eqs: list[Poly], J: list[list[Poly]], x: list[Fraction], radius: Fraction) -> dict:
    n = len(x)
    vals = dict(enumerate(x))
    F = [Iv.of(p.eval(vals)) for p in eqs]
    xf = [float(v) for v in x]
    Jf = [[eval_float(p, xf) for p in row] for row in J]
    Y = float_inverse(Jf)
    Yi = [[round(Fraction(v) * (1 << PREC)) for v in row] for row in Y]  # exact points
    box = [Iv.span(v - radius, v + radius) for v in x]
    bvals = dict(enumerate(box))
    JX = [[p.eval_iv(bvals) if p.t else None for p in row] for row in J]
    R = Iv.span(-radius, radius)
    worst = Fraction(0)
    kpart = []
    for i in range(n):
        yrow = Yi[i]
        # -(Y F)_i
        acc = Iv(0, 0)
        for j in range(n):
            if yrow[j]:
                acc = acc - _pmul(yrow[j], F[j])
        # sum_j C_ij R with C = I - Y J(X)
        csum = 0  # upper bound of sum |C_ij| at scale 2**PREC
        for j in range(n):
            cij = Iv(0, 0)
            for k in range(n):
                jk = JX[k][j]
                if jk is not None and yrow[k]:
                    cij = cij + _pmul(yrow[k], jk)
            cij = (Iv.of(1) if i == j else Iv(0, 0)) - cij
            csum += cij.mag()
        acc = acc + R * Iv(-csum, csum)
        rel = Fraction(acc.mag(), 1 << PREC) / radius
        worst = max(worst, rel)
        kpart.append(acc)
    ok = all(-(R.hi) < k.lo and k.hi < R.hi for k in kpart)
    # strictness: K(X) - x~ must lie in the open box; use the rounded R endpoints
    ok = ok and worst < 1
    return {"ok": ok, "worst_ratio": float(worst), "box": box}


def _pmul(y: int, a: Iv) -> Iv:
    if y >= 0:
        lo, hi = y * a.lo, y * a.hi
    else:
        lo, hi = y * a.hi, y * a.lo
    return Iv(lo >> PREC, -((-hi) >> PREC))


def decide(model: Model, stationary: bool | None = None, radius: Fraction | None = None, steps: int = 12) -> dict:
    t0 = time.process_time()
    st = model.stationary if stationary is None else stationary
    eqs, indep, span, m = square_system(model, st)
    nvar = len(eqs)
    J = jacobian(eqs, nvar)
    x = initial_centre(model, eqs[: len(indep)], st)
    vals = dict(enumerate(x))
    res0 = max((abs(p.eval(vals)) for p in eqs[: len(indep)]), default=Fraction(0))
    x = newton_refine(eqs, J, x, steps)
    vals = dict(enumerate(x))
    res1 = max((abs(p.eval(vals)) for p in eqs), default=Fraction(0))
    if radius is None:
        radius = Fraction(1, 10**60)
    out = krawczyk(eqs, J, x, radius)
    box = out["box"]
    L = box[model.var[0]]
    return {
        "n": model.n,
        "stationary_system": st,
        "variables": m,
        "rows": len(span.independent) + len(span.dependent),
        "independent_rows": indep,
        "dependent_rows": [
            {"row": idx, "zero_relation": {str(k): str(v) for k, v in sorted(comb.items())}}
            for idx, comb in span.dependent
        ],
        "dependent_rows_meaning": "sum over k of c_k g_k is the zero polynomial",
        "square_system_size": nvar,
        "stored_root_residual": float(res0),
        "refined_centre_residual": float(res1),
        "radius": str(radius),
        "krawczyk_ok": out["ok"],
        "krawczyk_worst_ratio": out["worst_ratio"],
        "side_lo": str(L.lo_f()),
        "side_hi": str(L.hi_f()),
        "side_float": float(L.mid()),
        "box": box,
        "centre": x,
        "cpu_seconds": round(time.process_time() - t0, 2),
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("input")
    ap.add_argument("--stationary", action="store_true")
    ap.add_argument("--radius-exp", type=int, default=60)
    ap.add_argument("--out")
    ap.add_argument("--control", default=None, help="K1: root moved 1e-20, no refinement; K2: a pair row's w negated")
    a = ap.parse_args()
    model = Model(a.input)
    st = True if a.stationary else None
    steps = 12
    if a.control == "K1":
        k = 1 if len(model.red) > 1 else 0
        model.root[k] += Fraction(1, 10**20)
        steps = 0
    elif a.control == "K2":
        row = list(model.pairs[0])
        row[3] = -row[3]
        model.pairs[0] = row
    r = decide(model, st, Fraction(1, 10**a.radius_exp), steps)
    rec = {k: v for k, v in r.items() if k not in ("box", "centre")}
    rec["input"] = Path(a.input).name
    rec["control"] = a.control
    print(json.dumps(rec, indent=1))
    if a.out:
        Path(a.out).write_text(json.dumps(rec, indent=1) + "\n")
    sys.exit(0 if r["krawczyk_ok"] else 1)


if __name__ == "__main__":
    main()
