"""Exploration only: minimal polynomial of the 175 side and an exact Q(L) check of the rows."""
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
eqs = list(G)
for k, s in enumerate(syms):
    eqs.append(sum(eta[r] * sp.diff(G[r], s) for r in range(len(basis))) - (1 if k == 0 else 0))
allv = syms + list(eta)
f = sp.lambdify(allv, eqs, 'mpmath'); fJ = sp.lambdify(allv, sp.Matrix(eqs).jacobian(allv), 'mpmath')
mp.mp.dps = 3000
S = d['scale']
z = [mp.mpf(v) / S for v in d['root']]
for it in range(12):
    F = mp.matrix(f(*z)); J = mp.matrix(fJ(*z)); dz = mp.lu_solve(J, F)
    z = [z[i] - dz[i] for i in range(len(z))]
print('res', mp.nstr(max(abs(v) for v in f(*z)), 5))
L = z[0]
t0 = time.time()
rel = mp.pslq([L ** j for j in range(10)], maxcoeff=10**400, maxsteps=10**7)
print('minpoly rel', rel, time.time() - t0)
