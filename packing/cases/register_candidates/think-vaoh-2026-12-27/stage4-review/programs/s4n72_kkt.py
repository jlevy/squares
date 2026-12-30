"""A first-order check of the run's KKT point at 72, in multiprecision floating point.

Decides nothing about the bound. The register's claim says the adoption run solved
T-532's witness "to a certified KKT local minimum, strict modulo 15 exact flat motions";
this program checks the first-order half of that statement numerically, at 80 digits, on
the retained point ``solve/witness.exact.txt`` (side, then ``x y degrees`` per square):

1. it finds the active constraints: corner-on-wall contacts, and for each pair whose
   largest separation over its four edge normals is within ``TOL`` of zero, the corners of
   one square that lie within ``TOL`` of the binding edge line of the other;
2. it writes each active constraint ``g >= 0`` and its gradient in the 217 variables
   ``(x_i, y_i, theta_i)`` and ``S``, from the mathematics (a corner ``v`` of square ``j``
   against the edge of square ``i`` with outer unit normal ``u``: ``g = u . (v - c_i) - 1/2``;
   a corner against a wall: ``g = v_x``, ``v_y``, ``S - v_x`` or ``S - v_y``);
3. it asks for multipliers ``mu >= 0`` with ``grad S = sum mu_k grad g_k`` (minimising ``S``
   subject to ``g >= 0``): non-negative least squares in binary64 picks the support, and
   a least-squares solve on that support at 80 digits gives the residual.

It does not check second-order conditions, the "15 exact flat motions", or that the
solver's gate is a certification of anything.

Usage::

    packing/.venv/bin/python -I s4n72_kkt.py WITNESS_EXACT_TXT --out OUT.json
"""

from __future__ import annotations

import argparse
import hashlib
import json
import time
from pathlib import Path

import mpmath as mp
import numpy as np
from scipy.optimize import nnls

mp.mp.dps = 80
TOL = mp.mpf(10) ** -40
OFFS = ((-1, -1), (1, -1), (1, 1), (-1, 1))


def read(path: str):
    lines = [ln for ln in Path(path).read_text(encoding="ascii").splitlines() if ln.strip()]
    n, side = lines[0].split()
    sq = []
    for ln in lines[1:]:
        x, y, a = ln.split()
        th = mp.mpf(a) * mp.pi / 180
        sq.append((mp.mpf(x), mp.mpf(y), th, mp.cos(th), mp.sin(th)))
    assert len(sq) == int(n)
    return mp.mpf(side), sq


def corner(q, a, b):
    x, y, _th, c, s = q
    # p + (a e + b f)/2 with e = (c, s), f = (-s, c)
    return (x + (a * c - b * s) / 2, y + (a * s + b * c) / 2)


def normals(q):
    _x, _y, _th, c, s = q
    return [(c, s), (-s, c), (-c, -s), (s, -c)]


def half_width(q, u):
    _x, _y, _th, c, s = q
    return (abs(u[0] * c + u[1] * s) + abs(-u[0] * s + u[1] * c)) / 2


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("kkt")
    ap.add_argument("--out")
    args = ap.parse_args()
    t0 = time.process_time()
    side, sq = read(args.kkt)
    n = len(sq)
    nv = 3 * n + 1
    rows = []  # (label, g value, gradient dict index->value)
    wall_count = 0
    min_wall = None
    for i, q in enumerate(sq):
        for a, b in OFFS:
            vx, vy = corner(q, a, b)
            rel = (vx - q[0], vy - q[1])
            jrel = (-rel[1], rel[0])  # d v / d theta
            for label, g, grad in (
                ("left", vx, {3 * i: 1, 3 * i + 2: jrel[0]}),
                ("bottom", vy, {3 * i + 1: 1, 3 * i + 2: jrel[1]}),
                ("right", side - vx, {3 * i: -1, 3 * i + 2: -jrel[0], nv - 1: 1}),
                ("top", side - vy, {3 * i + 1: -1, 3 * i + 2: -jrel[1], nv - 1: 1}),
            ):
                min_wall = g if min_wall is None or g < min_wall else min_wall
                if abs(g) < TOL:
                    rows.append((f"wall {label} sq{i}", g, grad))
                    wall_count += 1
    pair_count = 0
    seps = []
    worst_active = mp.mpf(0)
    for i in range(n):
        for j in range(i + 1, n):
            p, q = sq[i], sq[j]
            d = (q[0] - p[0], q[1] - p[1])
            best = None
            for owner, other, sgn in ((p, q, 1), (q, p, -1)):
                for u in normals(owner):
                    # u is an outer normal of `owner`; separation of `other` beyond that edge
                    dd = (sgn * d[0], sgn * d[1])
                    sep = u[0] * dd[0] + u[1] * dd[1] - mp.mpf(1) / 2 - half_width(other, u)
                    if best is None or sep > best[0]:
                        best = (sep, owner, other, u)
            assert best is not None
            seps.append(best[0])
            if abs(best[0]) < TOL:
                pair_count += 1
                worst_active = max(worst_active, abs(best[0]))
                sep, owner, other, u = best
                io = i if owner is p else j
                jo = j if owner is p else i
                for a, b in OFFS:
                    vx, vy = corner(other, a, b)
                    g = u[0] * (vx - owner[0]) + u[1] * (vy - owner[1]) - mp.mpf(1) / 2
                    if abs(g) < TOL:
                        ju = (-u[1], u[0])
                        rel_o = (vx - owner[0], vy - owner[1])
                        rel_v = (vx - other[0], vy - other[1])
                        grad = {
                            3 * io: -u[0], 3 * io + 1: -u[1],
                            3 * io + 2: ju[0] * rel_o[0] + ju[1] * rel_o[1],
                            3 * jo: u[0], 3 * jo + 1: u[1],
                            3 * jo + 2: u[0] * (-rel_v[1]) + u[1] * rel_v[0],
                        }
                        rows.append((f"pair sq{io} edge / sq{jo} corner", g, grad))
    inactive = sorted(s for s in seps if abs(s) >= TOL)
    a_mp = mp.zeros(nv, len(rows))
    for k, (_lab, _g, grad) in enumerate(rows):
        for idx, val in grad.items():
            a_mp[idx, k] = val
    b_mp = mp.zeros(nv, 1)
    b_mp[nv - 1, 0] = 1
    a_np = np.array([[float(a_mp[r, k]) for k in range(len(rows))] for r in range(nv)])
    b_np = np.zeros(nv)
    b_np[-1] = 1.0
    mu, res = nnls(a_np, b_np, maxiter=50 * len(rows))
    support = [k for k in range(len(rows)) if mu[k] > 1e-12]
    # least squares on the support at 80 digits: normal equations via QR of the support columns
    a_s = mp.matrix(nv, len(support))
    for c, k in enumerate(support):
        for r in range(nv):
            a_s[r, c] = a_mp[r, k]
    q_mat, r_mat = mp.qr(a_s)
    rhs = q_mat.T * b_mp
    mu_s = mp.lu_solve(r_mat[: len(support), : len(support)], rhs[: len(support), 0])
    resid = b_mp - a_s * mu_s
    resid_norm = mp.norm(resid)
    touched = sorted({int(lab.split("sq")[1].split()[0]) for lab, _g, _gr in rows if "wall" in lab}
                     | {int(x) for lab, _g, _gr in rows if "pair" in lab for x in
                        [lab.split("sq")[1].split()[0], lab.split("sq")[2].split()[0]]})
    result = {
        "file": args.kkt,
        "sha256": hashlib.sha256(Path(args.kkt).read_bytes()).hexdigest(),
        "side": mp.nstr(side, 40),
        "tolerance": "1e-40",
        "least_wall_value": mp.nstr(min_wall, 5),
        "least_pair_separation": mp.nstr(min(seps), 5),
        "largest_active_pair_separation": mp.nstr(worst_active, 5),
        "least_inactive_pair_separation": mp.nstr(inactive[0], 5) if inactive else None,
        "active_wall_constraints": wall_count,
        "touching_pairs": pair_count,
        "active_constraints": len(rows),
        "variables": nv,
        "squares_with_no_active_constraint": [i for i in range(n) if i not in touched],
        "nnls_residual_binary64": float(res),
        "nnls_support": len(support),
        "least_squares_residual_80_digits_on_support": mp.nstr(resid_norm, 5),
        "multipliers_on_support_min": mp.nstr(min(mu_s), 8),
        "multipliers_on_support_max": mp.nstr(max(mu_s), 8),
        "multipliers_all_positive": bool(all(m > 0 for m in mu_s)),
    }
    result["cpu_seconds"] = round(time.process_time() - t0, 2)
    text = json.dumps(result, indent=1)
    if args.out:
        Path(args.out).write_text(text + "\n", encoding="utf-8")
    print(text)


if __name__ == "__main__":
    main()
