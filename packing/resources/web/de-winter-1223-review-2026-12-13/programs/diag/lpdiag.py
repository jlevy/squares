"""Scratch diagnostic (decides nothing): LP support structure of the first-order model."""
import sys, json
import numpy as np
from scipy.optimize import linprog
sys.path.insert(0, '/home/user/squares/.claude/worktrees/agent-a34ec724f39c0d18b/packing/resources/web/de-winter-1223-review-2026-12-13/programs')
import r1223_foc as foc
inp = sys.argv[1]; elim = sys.argv[2:]
ctx = foc.context(inp, elim, 1000)
cons = ctx['constraints']; N = ctx['ncoords']; K = len(cons)
A = np.zeros((N, K))
for k, c in enumerate(cons):
    for coord, val in c['grad'].items():
        A[coord, k] += float(val)
b = np.zeros(N); b[0] = 1
used = [c for c in range(N) if np.any(A[c] != 0)]
Au = A[used]; bu = b[used]
opts = dict(primal_feasibility_tolerance=1e-10, dual_feasibility_tolerance=1e-10)
best = np.zeros(K)
for k in range(K):
    c = np.zeros(K); c[k] = -1
    r = linprog(c, A_eq=Au, b_eq=bu, bounds=[(0, None)] * K, method='highs', options=opts)
    if r.status == 0:
        best[k] = r.x[k]
    elif r.status == 3:
        best[k] = np.inf
print('unbounded weights:', int(np.sum(np.isinf(best))))
vals = np.sort(best[np.isfinite(best) & (best > 0)])
print('max individual weights: count>0', len(vals), 'smallest', vals[:12])
for th in (1e-12, 1e-10, 1e-8, 1e-6, 1e-4):
    print(th, int(np.sum(best > th)))
kinds = {}
for k in range(K):
    if 0 < best[k] < 1e-6:
        kinds.setdefault(cons[k]['kind'], []).append((cons[k]['id'], float(best[k])))
for kk, v in kinds.items(): print(kk, len(v), v[:10])
