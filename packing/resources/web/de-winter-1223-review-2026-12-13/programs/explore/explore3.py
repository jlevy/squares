"""Exploration only: refine the 175 root at high precision and test whether coordinates lie in Q(L)."""
import sys, json, time
import sympy as sp
import mpmath as mp
sys.path.insert(0, '/tmp/claude-0/s/612915221956/scratchpad/r1223/work')
from explore2 import build

d, red, X, rows = build('/tmp/claude-0/s/612915221956/scratchpad/r1223/x/main/algebraic/n175.json')
syms = [X[s] for s in red]
basis = [0, 1, 4, 5, 6, 7, 9]
G = [rows[i][2] for i in basis]
eta = sp.symbols('e0:%d' % len(basis))
stat = [sp.diff(sp.Symbol('dummy'), s) for s in syms]
eqs = list(G)
for k, s in enumerate(syms):
    e0 = 1 if k == 0 else 0
    eqs.append(sum(eta[r] * sp.diff(G[r], s) for r in range(len(basis))) - e0)
allv = syms + list(eta)
f = sp.lambdify(allv, eqs, 'mpmath')
Jm = sp.Matrix(eqs).jacobian(allv)
fJ = sp.lambdify(allv, Jm, 'mpmath')
mp.mp.dps = 120
S = d['scale']
x0 = [mp.mpf(d['root'][k]) / S for k in range(len(red))]
# solve for eta by least squares on the 8 stationarity equations at x0
Jg = mp.matrix([[mp.mpf(sp.diff(G[r], s).subs(dict(zip(syms, [sp.Float(str(v), 130) for v in x0])))) for r in range(len(basis))] for s in syms])
e0v = mp.matrix([1] + [0] * 7)
eta0 = mp.lu_solve(Jg[:7, :], e0v[:7]) if False else None
# least squares via normal equations
A = Jg
At = A.T
eta0 = mp.lu_solve(At * A, At * e0v)
print('eta0', [mp.nstr(v, 12) for v in eta0])
z = x0 + [eta0[i] for i in range(7)]
for dps in (240, 480, 960, 1920):
    mp.mp.dps = dps
    z = [mp.mpf(v) for v in z]
    for it in range(4):
        F = mp.matrix(f(*z))
        J = mp.matrix(fJ(*z))
        dz = mp.lu_solve(J, F)
        z = [z[i] - dz[i] for i in range(len(z))]
    print(dps, 'residual', mp.nstr(max(abs(v) for v in f(*z)), 5))
mp.mp.dps = 1900
L = z[0]
print('L', mp.nstr(L, 50))
t0 = time.time()
mpoly = mp.findpoly(L, 9, maxcoeff=10**60)
print('minpoly L', mpoly, time.time() - t0)
for k in range(1, 8):
    xv = z[k]
    vec = [xv] + [L ** j for j in range(9)]
    t0 = time.time()
    rel = mp.pslq(vec, maxcoeff=10**200, maxsteps=10**6)
    print('slot', red[k], 'relation', None if rel is None else [len(str(abs(c))) for c in rel], time.time() - t0)
