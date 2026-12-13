"""Exploration only: full-coordinate first-order model (floats) for one count; LP for a positive stress; rank."""
import sys, json
import numpy as np
from scipy.optimize import linprog
import mpmath as mp
sys.path.insert(0, '/tmp/claude-0/s/612915221956/scratchpad/r1223/work')
from explore1 import load, config
mp.mp.dps = 60
path = sys.argv[1]
d = load(path)
L, sq, vals, red = config(d)
n = d['n']
TOL = mp.mpf(10) ** -40
# per square: centre c, angle via t, axes u, v; frame f
C = [(s[0][0], s[0][1]) for s in sq]
U = [s[2] for s in sq]; V = [s[3] for s in sq]; F = [s[4] for s in sq]
def dot(a, b): return a[0]*b[0] + a[1]*b[1]
# coordinate index: 0 = L; square i: 1+3i (a along u*), 2+3i (b along v*), 3+3i (theta)
N = 1 + 3 * n
rows = []  # (gradient dict, label)
def add(grad, label): rows.append((grad, label))
def cgrad(i, vec, sign=1):
    # gradient of sign*(vec . c_i) wrt local (a,b): c_i = origin + a u* + b v*
    return {1+3*i: sign*dot(vec, U[i]), 2+3*i: sign*dot(vec, V[i])}
def merge(*ds):
    out = {}
    for dd in ds:
        for k, v in dd.items(): out[k] = out.get(k, 0) + v
    return out
corners = [(-0.5,-0.5),(-0.5,0.5),(0.5,-0.5),(0.5,0.5)]
def corner(i, kap):
    return (C[i][0] + kap[0]*U[i][0] + kap[1]*V[i][0], C[i][1] + kap[0]*U[i][1] + kap[1]*V[i][1])
def dcorner_dtheta(i, kap):  # derivative of R(theta)kappa: kap0 * du/dth + kap1 * dv/dth = kap0 * v - kap1 * u
    return (kap[0]*V[i][0] - kap[1]*U[i][0], kap[0]*V[i][1] - kap[1]*U[i][1])
# walls
nw = 0
for i in range(n):
    for kap in corners:
        p = corner(i, kap)
        dth = dcorner_dtheta(i, kap)
        for ax in (0, 1):
            e = (1, 0) if ax == 0 else (0, 1)
            if abs(p[ax]) < TOL:
                add(merge(cgrad(i, e), {3+3*i: dth[ax]}), ('wall0', i, kap, ax)); nw += 1
            if abs(L - p[ax]) < TOL:
                add(merge({0: 1}, cgrad(i, e, -1), {3+3*i: -dth[ax]}), ('wall1', i, kap, ax)); nw += 1
# pairs
npar = nnon = nskip = 0
skipped = []
for i in range(n):
    for j in range(i+1, n):
        dd = (C[j][0]-C[i][0], C[j][1]-C[i][1])
        if dd[0]**2 + dd[1]**2 > 2.0001: continue
        axes = [('i', U[i]), ('i', V[i]), ('j', U[j]), ('j', V[j])]
        gaps = []
        for own, e in axes:
            pr = dot(e, dd)
            hw = lambda uu, vv: (abs(dot(e, uu)) + abs(dot(e, vv))) / 2
            gaps.append(abs(pr) - hw(U[i], V[i]) - hw(U[j], V[j]))
        g = max(gaps)
        if g > TOL: continue
        if g < -TOL: print('OVERLAP', i, j); continue
        cosd = dot(U[i], U[j]); sind = dot(U[i], V[j])
        parallel = abs(cosd*sind) < mp.mpf(10)**-30
        if not parallel:
            k = max(range(4), key=lambda q: gaps[q])
            others = sorted(gaps)[:3]
            if others[-1] > -mp.mpf(10)**-20:
                skipped.append((i, j, 'nonparallel-degenerate', [mp.nstr(x, 5) for x in gaps])); nskip += 1; continue
            own, e = axes[k]
            a, b = (i, j) if own == 'i' else (j, i)  # a owns the face
            sgn = 1 if dot(e, (C[b][0]-C[a][0], C[b][1]-C[a][1])) > 0 else -1
            nvec = (sgn*e[0], sgn*e[1])
            # corner of b with least projection on nvec
            kap = min(corners, key=lambda kk: dot(nvec, corner(b, kk)))
            pb = corner(b, kap)
            # h = n.(pb - c_a) - 1/2 ; n rotates with a: dn/dtheta_a = perp
            dn = (-nvec[1], nvec[0])
            dth_b = dcorner_dtheta(b, kap)
            grad = merge(cgrad(b, nvec), cgrad(a, nvec, -1), {3+3*b: dot(nvec, dth_b), 3+3*a: dot(dn, (pb[0]-C[a][0], pb[1]-C[a][1]))})
            add(grad, ('corner-edge', a, b)); nnon += 1
        else:
            # parallel: face contact along axis with gap 0; e = i's axis
            k = max(range(2), key=lambda q: gaps[q])
            e = U[i] if k == 0 else V[i]
            f = V[i] if k == 0 else (-U[i][0], -U[i][1])
            sgn = 1 if dot(e, dd) > 0 else -1
            e = (sgn*e[0], sgn*e[1]); f = (sgn*f[0], sgn*f[1])
            df = dot(f, dd)
            lo = max(-0.5, df - 0.5); hi = min(0.5, df + 0.5)
            if hi - lo < mp.mpf(10)**-20:
                skipped.append((i, j, 'corner-corner', mp.nstr(hi-lo, 5))); nskip += 1; continue
            for s in (lo + (hi-lo)/1000, hi - (hi-lo)/1000):
                grad = merge(cgrad(j, e), cgrad(i, e, -1), {3+3*i: s, 3+3*j: df - s})
                add(grad, ('section', i, j, float(s))); npar += 1
print('constraints: walls', nw, 'corner-edge', nnon, 'sections', npar, 'skipped', nskip)
for sk in skipped[:10]: print('  skip', sk)
K = len(rows)
A = np.zeros((N, K))
for k, (g, lab) in enumerate(rows):
    for c, v in g.items(): A[c, k] += float(v)
b = np.zeros(N); b[0] = 1.0
used = [c for c in range(N) if np.any(np.abs(A[c]) > 1e-12)]
print('coordinates used', len(used), 'of', N)
Au = A[used]; bu = b[used]
res = linprog(np.zeros(K), A_eq=Au, b_eq=bu, bounds=[(0, None)]*K, method='highs')
print('LP feasible:', res.status == 0, res.message)
if res.status == 0:
    # maximal support
    supp = np.zeros(K); best = np.zeros(K)
    for k in range(K):
        c = np.zeros(K); c[k] = -1
        r = linprog(c, A_eq=Au, b_eq=bu, bounds=[(0, 10)]*K, method='highs')
        if r.status == 0 and r.x[k] > 1e-9:
            supp[k] = 1; best += r.x
    P = [k for k in range(K) if supp[k]]
    lam = best / max(1, len(P))
    print('support size', len(P), 'min lam on support', min(lam[k] for k in P) if P else None)
    GP = A[:, P]
    stressed = [c for c in range(N) if np.any(np.abs(GP[c]) > 1e-12)]
    M = GP[stressed]
    sv = np.linalg.svd(M.T, compute_uv=False)
    print('stressed coords', len(stressed), 'support', len(P), 'rank', np.linalg.matrix_rank(M, tol=1e-10), 'smallest sv', sv[-3:] if len(sv) >= 3 else sv)
    sqs = sorted(set((c-1)//3 for c in stressed if c > 0))
    print('stressed squares', len(sqs))
    # null space of M^T (flexes): coords x with M^T... flex d: G_P^T d = 0 i.e. M.T @ d = 0
    u_, s_, vt = np.linalg.svd(M.T)
    null = vt[np.sum(s_ > 1e-9):]
    print('flex dim', null.shape[0])
    for v in null[:6]:
        big = np.argsort(-np.abs(v))[:8]
        print('  flex comps', [(stressed[q], round(float(v[q]), 4)) for q in big])

# Farkas: find d with A^T d >= 0 (each constraint nondecreasing), b.d = -1 (L decreases), bounded
if res.status != 0:
    Nu = len(used)
    # variables d (free), minimize 0 s.t. -A^T d <= 0, b.d = -1, |d| <= 10
    r = linprog(np.zeros(Nu), A_ub=-Au.T, b_ub=np.zeros(K), A_eq=bu.reshape(1, -1), b_eq=[-1.0], bounds=[(-1e6, 1e6)]*Nu, method='highs')
    print('Farkas direction found:', r.status == 0)
    if r.status == 0:
        dvec = r.x
        big = np.argsort(-np.abs(dvec))[:30]
        for q in big:
            c = used[q]
            if abs(dvec[q]) < 1e-9: break
            if c == 0: print('  L', dvec[q]); continue
            i = (c-1)//3; kind = 'abt'[(c-1)%3]
            print('  sq', i, kind, round(float(dvec[q]), 5), 'frame', F[i])
from scipy.optimize import nnls
xx, rn = nnls(Au, bu, maxiter=100000)
print('NNLS residual', rn)
xl, *_ = np.linalg.lstsq(Au, bu, rcond=None)
print('unconstrained LSQ residual', np.linalg.norm(Au @ xl - bu))
if res.status != 0 and r.status == 0:
    dvec = r.x
    print('L comp', dvec[used.index(0)])
    vals_ = Au.T @ dvec
    order = np.argsort(-vals_)
    print('constraints with largest increase:')
    for k in order[:10]:
        print('  ', rows[k][1], vals_[k])
    print('min constraint change', vals_.min())
    # which squares move at all
    moved = sorted(set((used[q]-1)//3 for q in range(len(used)) if used[q] > 0 and abs(dvec[q]) > 1e-6))
    print('moved squares', len(moved), moved[:60])
