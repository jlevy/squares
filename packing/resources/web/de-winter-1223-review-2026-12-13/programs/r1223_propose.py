"""Lane r1223: the proposer. It uses mpmath, NumPy and SciPy and decides nothing.

Two jobs, each writing a hint file that a standard-library decider checks:

    python -I r1223_propose.py qalpha INPUT.json OUT.json [--dps 2500]
        Refine the stationary root of `r1223_root`'s square system at high precision, find
        an integer polynomial for the side (degree at most 9) and, for every reduced
        variable and multiplier, rational coefficients of a polynomial of degree at most
        8 in the side (PSLQ). `r1223_qalpha` verifies these identities exactly.

    python -I r1223_propose.py stress INPUT.json OUT.json [--eliminate M:A:B ...]
        Build this lane's full-coordinate first-order model (`r1223_foc.build`) at the
        Krawczyk box, and find in binary64 a nonnegative stress balancing the side with
        maximal support (one LP per constraint), and a nonsingular basis of the stressed
        coordinates. `r1223_foc` certifies it in interval arithmetic or refuses it.
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from fractions import Fraction
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))


def qalpha(inp: str, out: str, dps: int) -> None:
    import mpmath as mp

    import r1223_root as root
    from r1223_model import Model

    model = Model(inp)
    eqs, indep, span, m = root.square_system(model, True)
    nvar = len(eqs)
    J = root.jacobian(eqs, nvar)
    x0 = root.initial_centre(model, eqs[: len(indep)], True)
    mp.mp.dps = 60
    z = [mp.mpf(v.numerator) / v.denominator for v in x0]

    def F(z):
        vals = dict(enumerate(z))
        return [p.eval(vals, one=mp.mpf(1)) if p.t else mp.mpf(0) for p in eqs]

    def JJ(z):
        vals = dict(enumerate(z))
        return [[p.eval(vals, one=mp.mpf(1)) if p.t else mp.mpf(0) for p in row] for row in J]

    t0 = time.time()
    for prec in (120, 240, 480, 960, 1920, dps):
        mp.mp.dps = prec
        z = [mp.mpf(v) for v in z]
        for _ in range(3):
            Fz = mp.matrix(F(z))
            dz = mp.lu_solve(mp.matrix(JJ(z)), Fz)
            z = [z[i] - dz[i] for i in range(nvar)]
    res = max(abs(v) for v in F(z))
    print("refined residual", mp.nstr(res, 5), "in", round(time.time() - t0, 1), "s")
    L = z[model.var[0]]
    rel = mp.pslq([L**j for j in range(10)], maxcoeff=10**60, maxsteps=10**6)
    print("side polynomial", rel)
    reps = {}
    for k in range(nvar):
        if k == model.var[0]:
            continue
        t1 = time.time()
        vec = [z[k]] + [L**j for j in range(9)]
        r = mp.pslq(vec, maxcoeff=10**400, maxsteps=10**7)
        if r is None:
            print("no relation for variable", k)
            reps[k] = None
            continue
        coeffs = [str(Fraction(-int(c), int(r[0]))) for c in r[1:]]
        reps[k] = coeffs
        print("variable", k, "digits", max(len(str(abs(int(c)))) for c in r), round(time.time() - t1, 1), "s")
    data = {
        "input": Path(inp).name,
        "note": "PSLQ proposals of lane r1223; decided by r1223_qalpha, not here",
        "side_polynomial_low_first": [int(c) for c in rel] if rel else None,
        "reduced_slots": model.red,
        "independent_rows": indep,
        "variables": m,
        "representations": {str(k): v for k, v in reps.items()},
        "dps": dps,
    }
    Path(out).write_text(json.dumps(data, indent=1) + "\n")


def stress(inp: str, out: str, eliminate: list[str], offset_den: int, root_hint: str | None, control: str | None = None, radius_exp: int = 60) -> None:
    import numpy as np
    from scipy.optimize import linprog

    import r1223_foc as foc

    t0 = time.time()
    ctx = foc.context(inp, eliminate, offset_den, root_hint, radius_exp)
    cons = ctx["constraints"]
    if control == "K5":
        cons = [c for c in cons if not (c["kind"] == "wall" and c["id"].split(":")[1] == "01")]
    N = ctx["ncoords"]
    K = len(cons)
    A = np.zeros((N, K))
    for k, c in enumerate(cons):
        for coord, val in c["grad"].items():
            A[coord, k] += float(val)
    b = np.zeros(N)
    b[0] = 1.0
    used = [c for c in range(N) if np.any(np.abs(A[c]) > 0)]
    Au = A[used]
    bu = b[used]
    opts = {"primal_feasibility_tolerance": 1e-10, "dual_feasibility_tolerance": 1e-10}
    res = linprog(np.zeros(K), A_eq=Au, b_eq=bu, bounds=[(0, None)] * K, method="highs", options=opts)
    print("constraints", K, "coords used", len(used), "LP feasible", res.status == 0, round(time.time() - t0, 1), "s")
    if res.status != 0:
        Path(out).write_text(json.dumps({"input": Path(inp).name, "feasible": False}) + "\n")
        return
    tol = 1e-8
    supp = np.zeros(K, dtype=bool)
    acc = np.zeros(K)
    nlp = 0
    for k in range(K):
        if supp[k]:
            continue
        c = np.zeros(K)
        c[k] = -1
        r = linprog(c, A_eq=Au, b_eq=bu, bounds=[(0, 10)] * K, method="highs", options=opts)
        nlp += 1
        if r.status == 0 and r.x[k] > tol:
            x = np.clip(r.x, 0, None)
            supp |= x > tol
            acc += x
    P = [k for k in range(K) if supp[k]]
    # one more LP: the most balanced positive stress on the support (maximize the least weight)
    nP = len(P)
    cvec = np.zeros(nP + 1)
    cvec[-1] = -1
    Aeq = np.hstack([Au[:, P], np.zeros((Au.shape[0], 1))])
    Aub = np.hstack([-np.eye(nP), np.ones((nP, 1))])
    r = linprog(cvec, A_ub=Aub, b_ub=np.zeros(nP), A_eq=Aeq, b_eq=bu, bounds=[(0, 10)] * nP + [(0, 1)], method="highs", options=opts)
    lam = np.zeros(K)
    if r.status == 0:
        lam[P] = r.x[:nP]
        print("max-min weight on the support", float(r.x[-1]))
    else:
        lam = acc / max(1, nlp)
    lam_P = lam[P]
    print("support", len(P), "LPs", nlp, "min weight", float(lam_P.min()), round(time.time() - t0, 1), "s")
    GP = A[:, P]
    stressed = [c for c in range(N) if np.any(np.abs(GP[c]) > 0)]
    M = GP[stressed].T  # rows: support constraints, cols: stressed coords
    sv = np.linalg.svd(M, compute_uv=False)
    rank = int(np.sum(sv > 1e-10 * sv[0]))
    print("stressed coordinates", len(stressed), "rank", rank, "smallest singular values", sv[-3:])
    if rank < len(stressed):
        _, _, vt = np.linalg.svd(M)
        for v in vt[rank:]:
            big = np.argsort(-np.abs(v))[:8]
            print("  kernel", [(int(stressed[q]), (int(stressed[q]) - 1) // 3, "abt"[(int(stressed[q]) - 1) % 3] if stressed[q] else "L", round(float(v[q]), 4)) for q in big])
    from scipy.linalg import qr

    _, _, piv = qr(M.T, pivoting=True, mode="economic")
    basis = sorted(int(P[i]) for i in piv[: len(stressed)])
    data = {
        "input": Path(inp).name,
        "note": "binary64 proposal of lane r1223; decided by r1223_foc, not here",
        "feasible": True,
        "eliminate": eliminate,
        "offset_den": offset_den,
        "support": [cons[k]["id"] for k in P],
        "weights": {cons[k]["id"]: repr(float(lam[k])) for k in P},
        "basis": [cons[k]["id"] for k in basis],
        "stressed": len(stressed),
        "rank_binary64": int(rank),
    }
    Path(out).write_text(json.dumps(data, indent=1) + "\n")


def main() -> None:
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    q = sub.add_parser("qalpha")
    q.add_argument("input")
    q.add_argument("out")
    q.add_argument("--dps", type=int, default=2500)
    s = sub.add_parser("stress")
    s.add_argument("input")
    s.add_argument("out")
    s.add_argument("--eliminate", action="append", default=[])
    s.add_argument("--offset-den", type=int, default=1000)
    s.add_argument("--root", default=None)
    s.add_argument("--control", default=None)
    s.add_argument("--radius-exp", type=int, default=60)
    a = ap.parse_args()
    if a.cmd == "qalpha":
        qalpha(a.input, a.out, a.dps)
    else:
        stress(a.input, a.out, a.eliminate, a.offset_den, a.root, a.control, a.radius_exp)


if __name__ == "__main__":
    main()
