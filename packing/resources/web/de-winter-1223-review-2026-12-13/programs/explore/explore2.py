"""Exploration only: build the reduced rows symbolically (sympy) and look at their dependencies."""
import json, sys
import sympy as sp
from fractions import Fraction as Fr

def build(path):
    d = json.load(open(path))
    S = d['scale']
    other = d['other']
    red = [i for i, x in enumerate(other) if x is None]
    X = {slot: sp.Symbol('x%d' % slot) for slot in red}
    def val(k):
        if k < 0:
            return sp.Integer(0)
        if k in X:
            return X[k]
        return sp.Rational(other[k], S)
    L = X[0]
    centred = d.get('centered', False)
    p = d.get('pivot', 0) or 0
    def tf(f):
        return val(f) if f else sp.Integer(0)
    def loc(i):
        out = []
        for term in d['terms'][2*i:2*i+2]:
            if centred:
                j, dd, s, h = term
                out.append(s * val(j) + sp.Rational(dd, 2) + sp.Rational(h, 2) * L)
            else:
                j, dd = term
                out.append(val(j) + sp.Rational(dd, 2))
        return out
    rows = []
    # walls first
    for (i, ax, side, sg) in d['walls']:
        f = d['frames'][i]; t = tf(f)
        a, b = loc(i)
        # centre (times den): o + (a u + b v)
        den = 1 + t*t
        u = ((1 - t*t), 2*t)  # times den
        v = (-2*t, 1 - t*t)
        o = (L + p) / 2 if centred else 0
        cden = o * den + a * u[ax] + b * v[ax]  # centre coordinate times den
        dist = cden if side == 0 else (L * den - cden)
        g = sp.expand(2 * dist - ((1 - t*t) + sg * 2 * t))
        rows.append(('wall', (i, ax, side, sg), g))
    for (i, j, k, w, a_s, b_s) in d['pairs']:
        fi, fj = d['frames'][i], d['frames'][j]
        ti, tj = tf(fi), tf(fj)
        ai, bi = loc(i); aj, bj = loc(j)
        Di = 1 + ti*ti; Dj = 1 + tj*tj
        ui = ((1 - ti*ti), 2*ti); vi = (-2*ti, 1 - ti*ti)
        uj = ((1 - tj*tj), 2*tj); vj = (-2*tj, 1 - tj*tj)
        e = ui if k == 0 else vi   # times Di
        dot = lambda p_, q_: p_[0]*q_[0] + p_[1]*q_[1]
        # e.(cj - ci) * Di * Dj
        proj = aj * dot(e, uj) + bj * dot(e, vj) - (ai if k == 0 else bi) * Di * Dj
        cosD = (1 - ti*ti) * (1 - tj*tj) + 4 * ti * tj
        sinD = 2 * tj * (1 - ti*ti) - 2 * ti * (1 - tj*tj)
        if fi == fj:
            g = sp.expand(2 * w * (aj - ai if k == 0 else bj - bi) - 1 - a_s)  # same frame: cos=1, sin=0
        else:
            g = sp.expand(2 * w * proj - Di * Dj - a_s * cosD - b_s * sinD)
        rows.append(('pair', (i, j, k, w, a_s, b_s), g))
    return d, red, X, rows

if __name__ == '__main__':
    d, red, X, rows = build(sys.argv[1])
    syms = [X[s] for s in red]
    S = d['scale']
    root = {X[s]: sp.Rational(d['root'][k], S) for k, s in enumerate(red)}
    print('reduced', red)
    for idx, (kind, meta, g) in enumerate(rows):
        val = g.subs(root)
        print(idx, kind, meta, 'nterms', len(sp.Add.make_args(g)), 'deg', sp.Poly(g, *syms).total_degree(), 'val %.3e' % float(val))
    # linear dependencies over Q among rows
    P = [sp.Poly(g, *syms) for (_, _, g) in rows]
    monos = sorted(set(m for p_ in P for m in p_.monoms()))
    M = sp.Matrix([[p_.coeff_monomial(m) for m in monos] for p_ in P])
    print('rows', M.rows, 'monomials', M.cols, 'rank over Q', M.rank())
    ns = M.T.nullspace()
    for v in ns:
        print('dependency:', [ (i, v[i]) for i in range(len(v)) if v[i] != 0])
