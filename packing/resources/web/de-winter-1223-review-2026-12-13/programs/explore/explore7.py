"""Exploration only: move the 175 configuration along the reduced flex and see which contacts change."""
import sys, json
import mpmath as mp
import sympy as sp
sys.path.insert(0, '/tmp/claude-0/s/612915221956/scratchpad/r1223/work')
from explore1 import load, config, sat_gap, corners
from explore2 import build
mp.mp.dps = 80
path = '/tmp/claude-0/s/612915221956/scratchpad/r1223/x/main/algebraic/n175.json'
d = load(path)
d2, red, X, rows = build(path)
syms = [X[s] for s in red]
S = d['scale']
x0 = {X[s]: sp.Rational(d['root'][k], S) for k, s in enumerate(red)}
J = sp.Matrix([[sp.diff(g, s).subs(x0) for s in syms] for (_, _, g) in rows])
Jn = mp.matrix([[mp.mpf(sp.N(J[i, j], 70)) for j in range(J.cols)] for i in range(J.rows)])
# null vector via SVD
U_, Sv, V_ = mp.svd_r(Jn)
print('singular values', [mp.nstr(x, 5) for x in Sv])
dvec = [V_[V_.rows - 1, j] for j in range(V_.cols)]
print('reduced flex', [(red[j], mp.nstr(dvec[j], 6)) for j in range(len(red))])
def conf_at(eps):
    dd = json.loads(json.dumps(d))
    other = list(dd['other'])
    # replace root by root + eps*dvec (as mp values: store scaled ints)
    newroot = [int(mp.nint((mp.mpf(d['root'][k]) / S + eps * dvec[k]) * S)) for k in range(len(red))] + d['root'][len(red):]
    dd['root'] = newroot
    return config(dd)
eps = mp.mpf(10) ** -30
L0, sq0, _, _ = conf_at(0)
Lp, sqp, _, _ = conf_at(eps)
Lm, sqm, _, _ = conf_at(-eps)
print('dL/deps', mp.nstr((Lp - Lm) / (2 * eps), 8))
n = d['n']
changes = []
for i in range(n):
    for j in range(i + 1, n):
        ci, cj = sq0[i][0], sq0[j][0]
        if (ci[0]-cj[0])**2 + (ci[1]-cj[1])**2 > 2.0001: continue
        g0 = sat_gap(sq0[i], sq0[j])
        if abs(g0) > mp.mpf(10) ** -60: continue
        gp = sat_gap(sqp[i], sqp[j]); gm = sat_gap(sqm[i], sqm[j])
        if abs(gp) > mp.mpf(10)**-45 or abs(gm) > mp.mpf(10)**-45:
            changes.append((i, j, sq0[i][4], sq0[j][4], mp.nstr(gp/eps, 5), mp.nstr(gm/eps, 5)))
print('touching pairs whose SAT gap changes along the flex:', len(changes))
for c in changes[:20]: print('  ', c)
# walls
wch = []
for i in range(n):
    for (x, y), (xp, yp), (xm, ym) in zip(corners(sq0[i][0], sq0[i][2], sq0[i][3]), corners(sqp[i][0], sqp[i][2], sqp[i][3]), corners(sqm[i][0], sqm[i][2], sqm[i][3])):
        for v0, vp, vm, Lz, Lpp, Lmm, nm in ((x, xp, xm, 0, 0, 0, 'x0'), (y, yp, ym, 0, 0, 0, 'y0'), (L0 - x, Lp - xp, Lm - xm, 0, 0, 0, 'xL'), (L0 - y, Lp - yp, Lm - ym, 0, 0, 0, 'yL')):
            if abs(v0) < mp.mpf(10)**-60 and (abs(vp) > mp.mpf(10)**-45 or abs(vm) > mp.mpf(10)**-45):
                wch.append((i, nm, sq0[i][4], mp.nstr(vp/eps, 5), mp.nstr(vm/eps, 5)))
print('wall contacts that change:', len(wch))
for w in wch[:20]: print('  ', w)
