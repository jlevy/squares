"""Lane r1385: a Krawczyk test for a square polynomial system, in scaled integers.

For F: R^N -> R^N with polynomial rows, a point x, a matrix C and the box
X = x +- r (the same radius in every coordinate), the Krawczyk operator is

    K(X) = x - C F(x) + (I - C J(X)) (X - x),

with J(X) the interval Jacobian over X. If K(X) lies in the interior of X, F has
exactly one zero in X, and every matrix of J(X) is nonsingular. With a uniform radius
the test is, row by row,

    |C F(x)|_a + r * sum_b |I - C J(X)|_ab  <  r,

which also gives the bound q = max_a sum_b |I - C J(X)|_ab < 1 on the infinity norm.
C is any matrix: here the binary64 inverse of the Jacobian at the witness, read into
scaled integers. All enclosures are `r1385_fixed` intervals; numpy only carries arrays
of Python integers (dtype object), whose arithmetic is exact.
"""

from __future__ import annotations

from fractions import Fraction as F

import numpy as np

import r1385_fixed as fx
import r1385_system as S


def coeff_interval(q):
    return fx.from_fraction(q)


def eval_interval(poly, box):
    """Enclose a polynomial over a box (list of intervals)."""
    lo = hi = 0
    for mono, coef in poly.items():
        if not mono:
            t = fx.from_fraction(coef)
        else:
            t = box[mono[0]]
            for i in mono[1:]:
                t = fx.mul(t, box[i])
            t = fx.scale(t, coef)
        lo += t[0]
        hi += t[1]
    return (lo, hi)


def to_scaled(c_float):
    """A binary64 matrix as an object array of scaled integers (rounded; any C will do)."""
    n, m = c_float.shape
    out = np.empty((n, m), dtype=object)
    for a in range(n):
        row = c_float[a]
        for b in range(m):
            out[a, b] = int(F(float(row[b])) * fx.ONE)
    return out


def refine(rows, x, cmat, steps=40):
    """Chord iteration x <- x - C F(x) on scaled integers. Decides nothing."""
    x = list(x)
    last = None
    for _ in range(steps):
        pt = [(v, v) for v in x]
        f = np.array([sum(eval_interval(r, pt)) // 2 for r in rows], dtype=object)
        step = cmat.dot(f)
        x = [v - (int(d) >> fx.P) for v, d in zip(x, step)]
        size = max(abs(int(v)) for v in f)
        if last is not None and size >= last:
            break
        last = size
    return x


def test(rows, jac, x, cmat, radius):
    """The Krawczyk test on the box x +- radius (a scaled integer > 0).

    `jac[a]` is the dict {variable: derivative polynomial} of row a. Returns a dict with
    `passed`, the bound `q` (as a Fraction), the largest |C F(x)| and the radius of
    K(X) about x (scaled integers).
    """
    n = len(rows)
    pt = [(v, v) for v in x]
    box = [(v - radius, v + radius) for v in x]
    f = [eval_interval(r, pt) for r in rows]
    flo = np.array([t[0] for t in f], dtype=object)
    fhi = np.array([t[1] for t in f], dtype=object)
    # C F(x): entrywise products of a point matrix with an interval vector
    cf_lo = np.zeros(n, dtype=object)
    cf_hi = np.zeros(n, dtype=object)
    for a in range(n):
        col = cmat[:, a]
        p1, p2 = col * flo[a], col * fhi[a]
        cf_lo += np.minimum(p1, p2)
        cf_hi += np.maximum(p1, p2)
    # (C J(X)) accumulated at scale 2P
    mlo = np.zeros((n, n), dtype=object)
    mhi = np.zeros((n, n), dtype=object)
    for a in range(n):
        col = cmat[:, a]
        for b, dpoly in jac[a].items():
            jl, jh = eval_interval(dpoly, box)
            p1, p2 = col * jl, col * jh
            mlo[:, b] += np.minimum(p1, p2)
            mhi[:, b] += np.maximum(p1, p2)
    one2 = 1 << (2 * fx.P)
    worst_q = 0
    worst_cf = 0
    krad = 0
    passed = True
    for a in range(n):
        total = 0
        lo_row, hi_row = mlo[a], mhi[a]
        for b in range(n):
            lo, hi = int(lo_row[b]), int(hi_row[b])
            if a == b:
                lo, hi = one2 - hi, one2 - lo
            else:
                lo, hi = -hi, -lo
            total += max(abs(lo), abs(hi))
        qa = -((-total) >> fx.P)  # row sum of |I - C J(X)|, rounded up, scale P
        cfa = max(abs(int(cf_lo[a])), abs(int(cf_hi[a])))
        cfa = -((-cfa) >> fx.P)  # |C F(x)|_a rounded up, scale P
        reach = cfa + (-((-(qa * radius)) >> fx.P))
        if not reach < radius:
            passed = False
        worst_q = max(worst_q, qa)
        worst_cf = max(worst_cf, cfa)
        krad = max(krad, reach)
    return {"passed": passed, "q": F(worst_q, fx.ONE), "cf": worst_cf, "krad": krad,
            "row_q": None}


def row_abs_sum(rows, jac, x, cmat, radius, a):
    """sum_b |I - C J(X)|_ab for one row a, rounded up at scale P (for multipliers)."""
    n = len(rows)
    box = [(v - radius, v + radius) for v in x]
    lo_acc = [0] * n
    hi_acc = [0] * n
    for i in range(n):
        cai = int(cmat[a, i])
        if cai == 0:
            continue
        for b, dpoly in jac[i].items():
            jl, jh = eval_interval(dpoly, box)
            p1, p2 = cai * jl, cai * jh
            lo_acc[b] += min(p1, p2)
            hi_acc[b] += max(p1, p2)
    one2 = 1 << (2 * fx.P)
    total = 0
    for b in range(n):
        lo, hi = lo_acc[b], hi_acc[b]
        if a == b:
            lo, hi = one2 - hi, one2 - lo
        else:
            lo, hi = -hi, -lo
        total += max(abs(lo), abs(hi))
    return -((-total) >> fx.P)


def jacobian(rows):
    out = []
    for r in rows:
        vs = sorted({i for mono in r for i in mono})
        d = {}
        for i in vs:
            dp = S.pdiff(r, i)
            if dp:
                d[i] = dp
        out.append(d)
    return out
