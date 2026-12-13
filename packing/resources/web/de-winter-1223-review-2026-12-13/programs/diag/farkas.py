"""Scratch diagnostic (decides nothing): a first-order motion that lowers L and keeps every
inequality of lane r1223's model, when its LP is infeasible (the Farkas alternative)."""
import sys
from collections import defaultdict

import numpy as np
from scipy.optimize import linprog

sys.path.insert(0, "/home/user/squares/.claude/worktrees/agent-a34ec724f39c0d18b/packing/resources/web/de-winter-1223-review-2026-12-13/programs")
import r1223_foc as foc  # noqa: E402

inp = sys.argv[1]
elim = sys.argv[2:]
ctx = foc.context(inp, elim, 1000)
cons = ctx["constraints"]
N = ctx["ncoords"]
K = len(cons)
G = np.zeros((K, N))
for k, c in enumerate(cons):
    for coord, val in c["grad"].items():
        G[k, coord] += float(val)
used = [c for c in range(N) if np.any(G[:, c] != 0)]
Gu = G[:, used]
n = len(used)
i0 = used.index(0)
# variables d = p - m, p, m >= 0; minimise sum(p + m) subject to G d >= 0, d_L = -1
c = np.ones(2 * n)
A_ub = np.hstack([-Gu, Gu])
b_ub = np.zeros(K)
A_eq = np.zeros((1, 2 * n))
A_eq[0, i0] = 1
A_eq[0, n + i0] = -1
r = linprog(c, A_ub=A_ub, b_ub=b_ub, A_eq=A_eq, b_eq=[-1.0], bounds=[(0, 100)] * (2 * n), method="highs")
print("Farkas LP status", r.status, r.message)
if r.status != 0:
    sys.exit(0)
d = r.x[:n] - r.x[n:]
moves = defaultdict(dict)
for q, coord in enumerate(used):
    if abs(d[q]) > 1e-9 and coord:
        sq = (coord - 1) // 3
        moves[sq]["abt"[(coord - 1) % 3]] = round(float(d[q]), 6)
print("L moves by", d[i0])
print("squares moved", len(moves))
for sq in sorted(moves, key=lambda s: -max(abs(v) for v in moves[s].values()))[:40]:
    print("  square", sq, moves[sq])
slack = Gu @ d
tight = [k for k in range(K) if abs(slack[k]) < 1e-9]
print("tight constraints", len(tight), "of", K)
kinds = defaultdict(int)
for k in range(K):
    kinds[(cons[k]["kind"], abs(slack[k]) < 1e-9)] += 1
print(dict(kinds))
# which constraints involve the moved squares and are tight
for k in tight[:0]:
    print(cons[k]["id"])
