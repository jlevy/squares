"""Scratch diagnostic (decides nothing): the least l1 residual of the balance G^T lam = e_L
over lam >= 0 in lane r1223's model, and where the residual sits."""
import sys
from collections import defaultdict

import numpy as np
from scipy.optimize import linprog

sys.path.insert(0, "/home/user/squares/.claude/worktrees/agent-a34ec724f39c0d18b/packing/resources/web/de-winter-1223-review-2026-12-13/programs")
import r1223_foc as foc  # noqa: E402

inp = sys.argv[1]
cap = float(sys.argv[2]) if len(sys.argv) > 2 else 1e6
elim = sys.argv[3:]
ctx = foc.context(inp, elim, 1000)
cons = ctx["constraints"]
N = ctx["ncoords"]
K = len(cons)
A = np.zeros((N, K))
for k, c in enumerate(cons):
    for coord, val in c["grad"].items():
        A[coord, k] += float(val)
used = [c for c in range(N) if np.any(A[c] != 0)]
Au = A[used]
n = len(used)
b = np.zeros(n)
b[used.index(0)] = 1.0
# variables: lam (K), r+ (n), r- (n); Au lam + r+ - r- = b; minimise sum r
c = np.concatenate([np.zeros(K), np.ones(2 * n)])
Aeq = np.hstack([Au, np.eye(n), -np.eye(n)])
r = linprog(c, A_eq=Aeq, b_eq=b, bounds=[(0, cap)] * K + [(0, None)] * (2 * n), method="highs")
print("status", r.status, "least l1 residual", r.fun)
lam = r.x[:K]
res = r.x[K:K + n] - r.x[K + n:]
print("max weight", lam.max(), "weights > 1e-8:", int(np.sum(lam > 1e-8)))
big = np.argsort(-np.abs(res))[:12]
for q in big:
    coord = used[q]
    if abs(res[q]) < 1e-12:
        break
    sq = (coord - 1) // 3 if coord else None
    print("  residual", round(float(res[q]), 9), "at coord", coord, "square", sq, "abt"[(coord - 1) % 3] if coord else "L")
# which constraints touch the squares carrying residual
sqs = {(used[q] - 1) // 3 for q in big if abs(res[q]) > 1e-9 and used[q]}
per = defaultdict(list)
for k, cc in enumerate(cons):
    for s in sqs:
        if any(((co - 1) // 3) == s for co in cc["grad"] if co):
            per[s].append((cc["id"], cc["kind"], round(float(lam[k]), 6)))
for s in sorted(per):
    print("square", s, "constraints", per[s][:20])
