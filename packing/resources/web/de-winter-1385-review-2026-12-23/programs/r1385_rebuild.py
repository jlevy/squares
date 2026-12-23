#!/usr/bin/env python3
"""Lane r1385: rebuild a house witness's contact system and decide it rigorously.

Usage (project interpreter, -I):

    python -I r1385_rebuild.py WITNESS.yaml --out RECEIPT.json [--state STATE.json]
        [--angle-tol 1e-15] [--contact-tol T] [--radii 1e-6,1e-8,1e-10,1e-12]
        [--bits 512]

Steps, each written to the receipt:

1. read the witness, group the angle classes, measure all clearances and separations
   exactly, and choose the contact threshold from the spectrum (`r1385_system`);
2. build one row per contact and per class circle; choose a maximal independent set of
   rows by pivoted QR of the binary64 Jacobian at the witness (a proposal, not a
   decision); every row left out must be an exact rational combination of chosen rows,
   which is decided as a polynomial identity over Q, or it is reported `unproved`;
3. pin the variables the chosen rows leave free at the witness's values; the side L is
   never pinned, and the run refuses when the free directions move L;
4. refine a zero by chord iteration and decide existence and uniqueness by the
   Krawczyk test (`r1385_krawczyk`) on the largest listed radius that passes, then on a
   tight radius about the same point;
5. on the tight box decide feasibility: each contact row's separating axis and corner
   are forced by strict sign conditions, every other near pair and wall has a strictly
   positive separation, and every remaining pair has centres more than sqrt(2) apart;
6. enclose the multipliers lambda^T = e_L^T J^{-1} of the rows and report their signs.

Nothing here reads the source's files.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import sys
import time
from fractions import Fraction as F

import os

import numpy as np
import scipy.linalg

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # -I drops the script's folder

import r1385_fixed as fx
import r1385_krawczyk as K
import r1385_system as S
import r1385_witness as W


def float_jac(rows, jac, z):
    out = np.zeros((len(rows), len(z)))
    for a, d in enumerate(jac):
        for b, dp in d.items():
            out[a, b] = float(S.peval(dp, z))
    return out


def candidates(model, contact_tol):
    walls, pairs = S.measure(model)
    values = [w[0] for w in walls] + [p[0] for p in pairs]
    if min(values) < 0:
        raise SystemExit("the witness overlaps or leaves its container")
    if contact_tol is None:
        tol, low, high = S.spectrum_threshold(values)
    else:
        tol, low, high = contact_tol, None, None
    contacts = []
    near = []
    for cl, i, j in walls:
        if cl < tol:
            contacts.append({"kind": "wall", "i": i, "j": j, "gap": cl})
        elif cl < F(1, 10**6):
            near.append(("wall", i, j, cl))
    flags = []
    for gap, a, b, m, sigma, tau, second, degenerate in pairs:
        if gap < tol:
            if second is not None and second > -tol * 10**6 and second > -F(1, 10**9):
                flags.append(f"pair {model.sq[a][0]}-{model.sq[b][0]}: a second axis is within reach "
                             f"({fx.sci(second)})")
            if degenerate and model.cls[a] != model.cls[b]:
                flags.append(f"pair {model.sq[a][0]}-{model.sq[b][0]}: degenerate corner")
            contacts.append({"kind": "pair", "a": a, "b": b, "m": m, "sigma": sigma, "tau": tau,
                             "gap": gap})
        elif gap < F(1, 10**6):
            near.append(("pair", a, b, gap))
    return contacts, near, (tol, low, high), flags


def contact_row(model, c):
    if c["kind"] == "wall":
        return model.wall_row(c["i"], c["j"])
    return model.pair_row(c["a"], c["b"], c["m"], c["sigma"], c["tau"])


def label(model, c):
    if c["kind"] == "wall":
        return f"wall{c['j']}:{model.sq[c['i']][0]}"
    return f"pair:{model.sq[c['a']][0]}>{model.sq[c['b']][0]}:m{c['m']}"


def propose_support(jf, ncircle):
    """A proposal only: contact rows carrying a nonnegative multiplier field (HiGHS).

    Solves, in binary64, J^T (lambda, mu) = e_L with lambda >= 0 on the contact rows and
    mu free on the circle rows, by the dual simplex, and returns the contact rows with
    lambda > 1e-9, or None when the linear program is infeasible. It decides nothing.
    """
    import scipy.optimize

    m, n = jf.shape
    ncont = m - ncircle
    if ncont == 0:
        return None
    rhs = np.zeros(n)
    rhs[0] = 1.0
    cost = np.concatenate([np.ones(ncont), np.zeros(ncircle)])
    bounds = [(0, None)] * ncont + [(None, None)] * ncircle
    try:
        sol = scipy.optimize.linprog(cost, A_eq=jf.T, b_eq=rhs, bounds=bounds, method="highs-ds")
    except ValueError:
        return None
    if sol.status != 0:
        return None
    return [j for j in range(ncont) if sol.x[j] > 1e-9]


def select_rows(model, rows, ncircle, z0f, stages):
    """Circle rows first, then each stage's rows in turn, each by pivoted QR.

    `stages` is a list of lists of contact-row indices; a final stage takes whatever
    is left. Returns (chosen, left, pivots). The choice is a proposal: what it leaves
    out must be proved implied, and the chosen system is decided by the Krawczyk test.
    """
    jac = K.jacobian(rows)
    jf = float_jac(rows, jac, z0f)
    circ = list(range(len(rows) - ncircle, len(rows)))
    cont = list(range(len(rows) - ncircle))
    if not cont:
        return circ, [], (None, None)
    work = jf.copy()

    def project(vecs):
        for g in vecs:
            work[cont] -= np.outer(work[cont] @ g, g)

    project([jf[k] / np.linalg.norm(jf[k]) for k in circ])
    chosen, accepted, rejected = [], None, 0.0
    for stage in [sorted(s) for s in stages if s] + [None]:
        pool = [k for k in (cont if stage is None else stage) if k not in chosen]
        if not pool:
            continue
        qmat, r, piv = scipy.linalg.qr(work[pool].T, mode="economic", pivoting=True)
        diag = np.abs(np.diag(r))
        rank = int(np.sum(diag > 1e-8))
        if rank:
            accepted = float(diag[rank - 1]) if accepted is None else min(accepted, float(diag[rank - 1]))
        if rank < len(diag):
            rejected = max(rejected, float(diag[rank]))
        chosen += [pool[p] for p in piv[:rank]]
        project([qmat[:, c] for c in range(rank)])
    left = sorted(k for k in cont if k not in chosen)
    return sorted(chosen) + circ, left, (accepted, rejected)


def simplicity_stages(model, contacts):
    """Walls, then pairs of the axis class, then pairs within a class, then the rest."""
    walls = [k for k, c in enumerate(contacts) if c["kind"] == "wall"]
    axis = [k for k, c in enumerate(contacts) if c["kind"] == "pair" and model.axis
            and model.cls[c["a"]] == 0 and model.cls[c["b"]] == 0]
    same = [k for k, c in enumerate(contacts) if c["kind"] == "pair"
            and model.cls[c["a"]] == model.cls[c["b"]] and k not in axis]
    return [walls, axis, same]


def reduce_circles(poly, model):
    """The normal form of a polynomial modulo s_k^2 = 1 - c_k^2 for every class k."""
    svars = {model.cv(k) + 1: model.cv(k) for k in range(model.first_var_class, model.nclass)}
    work = dict(poly)
    changed = True
    while changed:
        changed = False
        for mono in list(work):
            hit = next((v for v in svars if mono.count(v) >= 2), None)
            if hit is None:
                continue
            coef = work.pop(mono)
            rest = list(mono)
            rest.remove(hit)
            rest.remove(hit)
            for extra, sign in (((), 1), ((svars[hit], svars[hit]), -1)):
                m2 = tuple(sorted(rest + list(extra)))
                nv = work.get(m2, 0) + sign * coef
                if nv:
                    work[m2] = nv
                else:
                    work.pop(m2, None)
            changed = True
    return work


def weight_table(dirs):
    """Candidate multipliers over the involved classes: (values, polynomials), by cost.

    The candidates are a + b c_k + d s_k with a, b, d in {0, +-1/2, +-1, +-2} and the
    monomials +-c s', +-c c', +-s s' (and their halves) over pairs of involved
    directions. A proposal only: the identity a candidate enters is decided exactly.
    """
    small = (F(0), F(1), F(-1), F(1, 2), F(-1, 2), F(2), F(-2))
    cands = [(0, float(a), S.const(a)) for a in small]
    for _k, (cvar, cf, sf) in sorted(dirs.items()):
        for a in small:
            for b in small:
                for d in small:
                    if b == 0 and d == 0:
                        continue
                    poly = S.padd(S.padd(S.const(a), S.pscale(S.var(cvar), b)), S.pscale(S.var(cvar + 1), d))
                    cands.append(((a != 0) + (b != 0) + (d != 0), float(a) + float(b) * cf + float(d) * sf, poly))
    items = []
    for _k, (cvar, cf, sf) in sorted(dirs.items()):
        items += [(cvar, cf), (cvar + 1, sf)]
    for i, (v1, f1) in enumerate(items):
        for v2, f2 in items[i:]:
            for a in (F(1), F(-1), F(1, 2), F(-1, 2), F(2), F(-2)):
                cands.append((4, float(a) * f1 * f2, S.pscale(S.pmul(S.var(v1), S.var(v2)), a)))
    cands.sort(key=lambda t: t[0])
    return np.array([c[1] for c in cands]), [c[2] for c in cands]


def prove_implied(model, rows, chosen, left, jf, z0f):
    """Decide each left-out row d as an exact consequence of the chosen rows.

    The binary64 weights w of d's gradient on the chosen gradients propose an identity

        g * d  =  sum_i m_i * row_i   (modulo the circle relations),

    with g one of 1, c_k, s_k or a product of two of them, and each m_i a candidate of
    `weight_table` within 1e-9 of g * w_i. The identity is decided exactly, as a
    polynomial reduced by s_k^2 = 1 - c_k^2; the circle rows are chosen rows, and the
    feasibility step proves every c_k and s_k positive on the enclosure, so g is not
    zero there and d vanishes at the zero of the chosen system.
    Returns {row: (proved, rows used, g as text)}.
    """
    out = {}
    if not left:
        return out
    ncont = len(rows) - (model.nclass - model.first_var_class)
    alldirs = {k: (model.cv(k), z0f[model.cv(k)], z0f[model.cv(k) + 1])
               for k in range(model.first_var_class, model.nclass)}

    def attempt(d, support):
        involved = {v for k, _w in support for mono in rows[k] for v in mono}
        involved |= {v for mono in rows[d] for v in mono}
        dirs = {k: t for k, t in alldirs.items() if t[0] in involved or t[0] + 1 in involved}
        values, polys = weight_table(dirs)
        gs = [("1", 1.0, S.const(1))]
        items = []
        for k, (cvar, cf, sf) in sorted(dirs.items()):
            items += [(f"c{k}", cf, S.var(cvar)), (f"s{k}", sf, S.var(cvar + 1))]
        gs += items
        for i, (n1, f1, p1) in enumerate(items):
            for n2, f2, p2 in items[i:]:
                gs.append((f"{n1}*{n2}", f1 * f2, S.pmul(p1, p2)))
        for name, gf, gpoly in gs:
            combo = S.pmul(gpoly, rows[d])
            ok = True
            for k, w in support:
                hits = np.nonzero(np.abs(values - gf * w) < 1e-9)[0]
                if len(hits) == 0:
                    ok = False
                    break
                combo = S.padd(combo, S.pmul(polys[int(hits[0])], rows[k]), F(-1))
            if ok and not reduce_circles(combo, model):
                return name
        return None

    # pass 1: the unique weights on the chosen rows
    basis = jf[chosen].T
    for d in left:
        q, *_ = np.linalg.lstsq(basis, jf[d], rcond=None)
        support = [(k, float(w)) for k, w in zip(chosen, q) if abs(w) > 1e-9 and k < ncont]
        g = attempt(d, support)
        out[d] = (g is not None, len(support), g)
    # pass 2: sparse weights (least l1 norm, HiGHS) on the chosen contact rows and the
    # rows already proved, repeated while a round proves a row; a row proved here rests
    # on rows that vanish at the zero, so the order of the proofs has no cycle
    import scipy.optimize

    progress = True
    while progress and any(not v[0] for v in out.values()):
        progress = False
        pool = [k for k in chosen if k < ncont] + [k for k in left if out[k][0]]
        amat = jf[pool].T
        aeq = np.hstack([amat, -amat])
        for d in left:
            if out[d][0]:
                continue
            try:
                sol = scipy.optimize.linprog(np.ones(2 * len(pool)), A_eq=aeq, b_eq=jf[d],
                                             bounds=(0, None), method="highs")
            except ValueError:
                continue
            if sol.status != 0:
                continue
            w = sol.x[: len(pool)] - sol.x[len(pool):]
            support = [(k, float(v)) for k, v in zip(pool, w) if abs(v) > 1e-9]
            g = attempt(d, support)
            if g is not None:
                out[d] = (True, len(support), g + " (l1)")
                progress = True
    return out


def choose_pins(model, jf_chosen):
    """Variables to pin: a nonsingular minor of the null space of the chosen rows."""
    n = jf_chosen.shape[1]
    _u, sv, vt = np.linalg.svd(jf_chosen, full_matrices=True)
    rank = int(np.sum(sv > 1e-8 * sv[0]))
    null = vt[rank:]  # (n - rank) x n
    if null.shape[0] == 0:
        return [], 0.0, rank
    l_motion = float(np.max(np.abs(null[:, 0])))
    work = null.copy()
    work[:, 0] = 0.0  # never pin L
    _q, r, piv = scipy.linalg.qr(work, mode="economic", pivoting=True)
    diag = np.abs(np.diag(r))
    if diag[-1] < 1e-8 * diag[0]:
        raise SystemExit("refused: the free directions cannot be pinned without the side")
    return sorted(int(p) for p in piv[: null.shape[0]]), l_motion, rank


def square_geometry(model, box):
    """Per square: intervals (x, y, c, s) from the box."""
    out = []
    for i in range(model.n):
        k = model.cls[i]
        if model.axis and k == 0:
            c, s = fx.from_int(1), fx.from_int(0)
        else:
            c, s = box[model.cv(k)], box[model.cv(k) + 1]
        out.append((box[model.xv(i)], box[model.yv(i)], c, s))
    return out


def sep_intervals(ga, gb):
    """The four separations with the axis owned by ga, as intervals."""
    xa, ya, ca, sa = ga
    xb, yb, cb, sb = gb
    dx, dy = fx.sub(xb, xa), fx.sub(yb, ya)
    out = []
    for nx, ny in ((ca, sa), (fx.neg(sa), ca), (fx.neg(ca), fx.neg(sa)), (sa, fx.neg(ca))):
        nu = fx.add(fx.mul(nx, cb), fx.mul(ny, sb))
        nv = fx.sub(fx.mul(ny, cb), fx.mul(nx, sb))
        reach = fx.scale(fx.add(fx.absval(nu), fx.absval(nv)), F(1, 2))
        val = fx.sub(fx.sub(fx.add(fx.mul(nx, dx), fx.mul(ny, dy)), reach), fx.from_fraction(F(1, 2)))
        out.append((val, nu, nv))
    return out


def feasibility(model, box, contacts, status):
    """Decide every wall and pair on the box. `status[k]` is row/implied/unproved."""
    geo = square_geometry(model, box)
    n = model.n
    res = {"wall_contacts": 0, "pair_contacts": 0, "undecided": [], "violated": [],
           "sign_failures": [], "unproved_found_apart": []}
    wall_contact = {}
    pair_contact = {}
    for k, c in enumerate(contacts):
        if c["kind"] == "wall":
            wall_contact[c["i"], c["j"]] = k
        else:
            pair_contact[min(c["a"], c["b"]), max(c["a"], c["b"])] = k
    half = F(1, 2)
    min_wall = None
    side = box[0]
    for i in range(n):
        x, y, c, s = geo[i]
        k = model.cls[i]
        if not (model.axis and k == 0):
            if not (fx.positive(c) and fx.positive(s)):
                res["sign_failures"].append(f"class of square {model.sq[i][0]}: direction not in the open first quadrant")
        h = fx.scale(fx.add(c, s), half)
        clear = (fx.sub(x, h), fx.sub(fx.sub(side, x), h), fx.sub(y, h), fx.sub(fx.sub(side, y), h))
        for j in range(4):
            unproved = False
            if (i, j) in wall_contact:
                if status[wall_contact[i, j]] != "unproved":
                    res["wall_contacts"] += 1
                    continue
                unproved = True
            if fx.positive(clear[j]):
                if unproved:
                    res["unproved_found_apart"].append([f"wall{j}:{model.sq[i][0]}", fx.sci(F(clear[j][0], fx.ONE))])
                if min_wall is None or clear[j][0] < min_wall[0]:
                    min_wall = (clear[j][0], f"wall{j}:{model.sq[i][0]}")
            elif fx.negative(clear[j]):
                res["violated"].append(f"wall{j}:{model.sq[i][0]}")
            else:
                res["undecided"].append(f"wall{j}:{model.sq[i][0]}" + (" (contact not proved exact)" if unproved else ""))
    # pairs
    mids = [((g[0][0] + g[0][1]) / 2 / fx.ONE, (g[1][0] + g[1][1]) / 2 / fx.ONE) for g in geo]
    near = set()
    cells = {}
    for k, (x, y) in enumerate(mids):
        cells.setdefault((math.floor(x / 1.5), math.floor(y / 1.5)), []).append(k)
    for (cx, cy), members in cells.items():
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                for j in cells.get((cx + dx, cy + dy), ()):
                    for i in members:
                        if i < j and math.hypot(mids[i][0] - mids[j][0], mids[i][1] - mids[j][1]) < 1.45:
                            near.add((i, j))
    two = fx.from_int(2)
    min_pair = None
    far = 0
    for i in range(n):
        for j in range(i + 1, n):
            if (i, j) in near or (i, j) in pair_contact:
                continue
            dx, dy = fx.sub(geo[j][0], geo[i][0]), fx.sub(geo[j][1], geo[i][1])
            d2 = fx.add(fx.mul(dx, dx), fx.mul(dy, dy))
            # lower bound of dx^2 + dy^2 using |dx|, |dy|
            ax, ay = fx.absval(dx), fx.absval(dy)
            lo = (ax[0] * ax[0] + ay[0] * ay[0]) >> fx.P
            if lo > two[1]:
                far += 1
            else:
                near.add((i, j))
            del d2
    for (i, j) in sorted(near | set(pair_contact)):
        name = f"{model.sq[i][0]}-{model.sq[j][0]}"
        unproved = False
        if (i, j) in pair_contact and status[pair_contact[i, j]] == "unproved":
            unproved = True
        elif (i, j) in pair_contact:
            k = pair_contact[i, j]
            c = contacts[k]
            if model.cls[c["a"]] != model.cls[c["b"]]:
                val, nu, nv = sep_intervals(geo[c["a"]], geo[c["b"]])[c["m"]]
                ok_u = fx.negative(nu) if c["sigma"] == 1 else fx.positive(nu)
                ok_v = fx.negative(nv) if c["tau"] == 1 else fx.positive(nv)
                if not (ok_u and ok_v):
                    res["sign_failures"].append(f"pair {name}: corner not forced")
                    continue
            res["pair_contacts"] += 1
            continue
        best = None
        allneg = True
        for ga, gb in ((geo[i], geo[j]), (geo[j], geo[i])):
            for val, _nu, _nv in sep_intervals(ga, gb):
                if best is None or val[0] > best:
                    best = val[0]
                if not fx.negative(val):
                    allneg = False
        if best > 0:
            if unproved:
                res["unproved_found_apart"].append([f"pair {name}", fx.sci(F(best, fx.ONE))])
            if min_pair is None or best < min_pair[0]:
                min_pair = (best, f"pair {name}")
        elif allneg:
            res["violated"].append(f"pair {name}")
        else:
            res["undecided"].append(f"pair {name}" + (" (contact not proved exact)" if unproved else ""))
    res["far_pairs"] = far
    res["near_pairs_checked"] = len(near | set(pair_contact))
    res["min_wall_clearance"] = None if min_wall is None else [fx.sci(F(min_wall[0], fx.ONE)), min_wall[1]]
    res["min_pair_gap"] = None if min_pair is None else [fx.sci(F(min_pair[0], fx.ONE)), min_pair[1]]
    lows = [v[0] for v in (min_wall, min_pair) if v is not None]
    res["min_noncontact_lower_bound"] = fx.sci(F(min(lows), fx.ONE)) if lows else None
    res["feasible"] = not (res["undecided"] or res["violated"] or res["sign_failures"])
    return res


def multipliers(model, contacts, rows, ncircle, z0f, support, status, pins, x, tight_rad, chosen,
                cmat, sys_rows, jac, tight, state):
    """Enclose lambda^T = e_L^T J^{-1} for a basis that prefers the proposed support.

    With M = I - C J(z*) and q >= ||M||_inf on the box, lambda_j lies within
    eps * max_a |C_aj| of C_0j, where eps = (row sum of |M| at row L) / (1 - q). The
    basis is the proposed support completed by pivoted QR; its rows vanish at the zero
    z* of the main system when every contact row is chosen or proved implied, and then
    z* is the one zero of the basis system in its box as well. A positive enclosure is
    a strictly positive multiplier; an enclosure about zero is not decided.
    """
    if any(v == "unproved" for v in status.values()):
        return {"computed": False, "reason": "a contact row is not proved exact"}
    lam_chosen, _left, _piv = select_rows(model, rows, ncircle, z0f, [support] if support else [])
    if sorted(lam_chosen) == sorted(chosen):
        lam_rows, lam_jac, lam_c, lam_q, rad = sys_rows, jac, cmat, tight["q"], tight_rad
    else:
        lam_rows = [rows[k] for k in lam_chosen] + [model.pin_row(v) for v in pins]
        if len(lam_rows) != model.nvar:
            return {"computed": False, "reason": "the support basis is not square"}
        lam_jac = K.jacobian(lam_rows)
        lam_c = K.to_scaled(np.linalg.inv(float_jac(lam_rows, lam_jac, z0f)))
        out = None
        for rad in (tight_rad * 4, fx.from_fraction(F(1, 10**30))[1], fx.from_fraction(F(1, 10**12))[1]):
            out = K.test(lam_rows, lam_jac, x, lam_c, rad)
            if out["passed"]:
                break
        if not out["passed"]:
            return {"computed": False, "reason": "the support basis fails the Krawczyk test"}
        lam_q = out["q"]
    q0 = F(K.row_abs_sum(lam_rows, lam_jac, x, lam_c, rad, 0), fx.ONE)
    eps = q0 / (1 - lam_q)
    nrow = len(lam_rows)
    ncont = len(lam_chosen) - ncircle
    signs = {"positive": 0, "negative": 0, "zero_or_undecided": 0}
    lam = []
    smallest_pos = None
    for j in range(ncont):
        centre = F(int(lam_c[0, j]), fx.ONE)
        colmax = max(abs(int(lam_c[a, j])) for a in range(nrow))
        err = eps * F(colmax, fx.ONE)
        name = label(model, contacts[lam_chosen[j]])
        if centre - err > 0:
            signs["positive"] += 1
            smallest_pos = centre - err if smallest_pos is None else min(smallest_pos, centre - err)
            lam.append((name, "+", float(centre)))
        elif centre + err < 0:
            signs["negative"] += 1
            lam.append((name, "-", float(centre)))
        else:
            signs["zero_or_undecided"] += 1
            lam.append((name, "0", float(centre)))
    state["lam"] = lam
    return {"computed": True, **signs, "proposed_support_rows": None if support is None else len(support),
            "basis_is_main_basis": sorted(lam_chosen) == sorted(chosen),
            "box_radius": fx.sci(F(rad, fx.ONE)), "error_bound_factor": fx.sci(eps),
            "smallest_positive_lower_bound": None if smallest_pos is None else fx.sci(smallest_pos),
            "negative_rows": [u for u in lam if u[1] == "-"]}


def analyse(wit, *, angle_tol=F(1, 10**15), contact_tol=None, radii=None, bits=512,
            mutate=None, log=lambda *_a: None):
    """The whole pipeline on one witness. `mutate` is for the controls only."""
    t0 = time.process_time()
    fx.set_precision(bits)
    radii = radii or [F(1, 10**6), F(1, 10**8), F(1, 10**10), F(1, 10**12), F(1, 10**15), F(1, 10**20)]
    model = S.Model(wit, angle_tol)
    contacts, near, (tol, low, high), flags = candidates(model, contact_tol)
    if mutate and mutate.get("contacts"):
        contacts = mutate["contacts"](model, contacts)
    rows = [contact_row(model, c) for c in contacts]
    ncircle = model.nclass - model.first_var_class
    rows += [model.circle_row(k) for k in range(model.first_var_class, model.nclass)]
    z0f = [float(v) for v in model.z0]
    jac_all = K.jacobian(rows)
    jf = float_jac(rows, jac_all, z0f)
    support = propose_support(jf, ncircle)
    chosen, left, pivots = select_rows(model, rows, ncircle, z0f, simplicity_stages(model, contacts))
    if mutate and mutate.get("chosen"):
        chosen, left = mutate["chosen"](model, contacts, chosen, left)
    implied = prove_implied(model, rows, chosen, left, jf, z0f)
    status = {}
    for k in range(len(contacts)):
        if k in chosen:
            status[k] = "row"
        else:
            status[k] = "implied" if implied.get(k, (False, 0))[0] else "unproved"
    if mutate and mutate.get("pins") is not None:
        pins, l_motion, rank = mutate["pins"], 0.0, None
    else:
        pins, l_motion, rank = choose_pins(model, jf[chosen])
    rec = {
        "witness": wit["id"], "n": model.n,
        "witness_side": fx.sci(wit["side"]) if False else str(float(wit["side"])),
        "angle_classes": model.nclass, "axis_class": model.axis,
        "class_distance_apart": None if model.apart is None else fx.sci(model.apart),
        "class_distance_joined": fx.sci(model.joined),
        "contact_threshold": fx.sci(tol),
        "spectrum_neighbours": [None if low is None else fx.sci(low), None if high is None else fx.sci(high)],
        "near_contacts_left_out": [[kind, model.sq[a][0], (b if kind == "wall" else model.sq[b][0]), fx.sci(g)]
                                   for kind, a, b, g in near],
        "flags": flags,
        "contacts": {"wall": sum(c["kind"] == "wall" for c in contacts),
                     "pair": sum(c["kind"] == "pair" for c in contacts)},
        "variables": model.nvar, "circle_rows": ncircle,
        "chosen_contact_rows": len(chosen) - ncircle,
        "implied_rows_proved": sum(1 for k in left if status[k] == "implied"),
        "unproved_rows": [label(model, contacts[k]) for k in left if status[k] == "unproved"],
        "pivot_accepted_rejected": list(pivots),
        "proposed_support_rows": None if support is None else len(support),
        "pins": [model.names[v] for v in pins],
        "side_motion_in_free_directions": l_motion,
    }
    state = {"model": model, "contacts": contacts, "status": status, "rows_all": rows,
             "chosen": chosen, "left": left, "pins": pins}
    if l_motion > 1e-7:
        rec["verdict"] = "refused: the chosen contacts leave the side free"
        rec["cpu_seconds"] = round(time.process_time() - t0, 2)
        return rec, state
    sys_rows = [rows[k] for k in chosen] + [model.pin_row(v) for v in pins]
    if mutate and mutate.get("rows"):
        sys_rows = mutate["rows"](model, sys_rows, chosen, pins)
    if len(sys_rows) != model.nvar:
        rec["verdict"] = f"refused: {len(sys_rows)} rows for {model.nvar} variables"
        rec["cpu_seconds"] = round(time.process_time() - t0, 2)
        return rec, state
    jac = K.jacobian(sys_rows)
    jsq = float_jac(sys_rows, jac, z0f)
    rec["condition_binary64"] = float(np.linalg.cond(jsq))
    cmat = K.to_scaled(np.linalg.inv(jsq))
    x0 = [fx.from_fraction(v)[0] for v in model.z0]
    x = K.refine(sys_rows, x0, cmat)
    log("refined")
    unique = None
    for r in radii:
        rad = fx.from_fraction(r)[1]
        out = K.test(sys_rows, jac, x, cmat, rad)
        log("krawczyk", fx.sci(r), out["passed"], float(out["q"]))
        if out["passed"]:
            unique = (r, out)
            break
    if unique is None:
        rec["verdict"] = "failed: no listed radius passes the Krawczyk test"
        rec["cpu_seconds"] = round(time.process_time() - t0, 2)
        state.update(x=x, cmat=cmat, sys_rows=sys_rows, jac=jac)
        return rec, state
    # tight box: from the first test's K(X) radius, then once more from its own
    tight_rad = unique[1]["krad"] * 2 + 1
    tight = K.test(sys_rows, jac, x, cmat, tight_rad)
    if tight["passed"]:
        again_rad = max(tight["cf"] * 4, 4)
        again = K.test(sys_rows, jac, x, cmat, again_rad)
        if again["passed"]:
            tight_rad, tight = again_rad, again
    else:
        tight_rad, tight = fx.from_fraction(unique[0])[1], unique[1]
    box = [(v - tight_rad, v + tight_rad) for v in x]
    rec["uniqueness_radius"] = fx.sci(unique[0])
    rec["uniqueness_q"] = fx.sci(unique[1]["q"])
    rec["enclosure_radius"] = fx.sci(F(tight_rad, fx.ONE))
    rec["enclosure_width"] = fx.sci(F(2 * tight_rad, fx.ONE))
    rec["enclosure_q"] = fx.sci(tight["q"])
    rec["side_low"] = fx.decimal(box[0][0], 100)
    rec["side_high"] = fx.decimal(box[0][1] + 0, 100)
    side_lo, side_hi = fx.to_fractions(box[0])
    rec["witness_side_minus_side"] = [fx.sci(wit["side"] - side_hi), fx.sci(wit["side"] - side_lo)]
    rec["witness_side_is_upper_bound"] = bool(wit["side"] - side_hi >= 0)
    dev = max(abs(F(v, fx.ONE) - z) for v, z in zip(x, model.z0))
    rec["largest_move_from_witness"] = fx.sci(dev)
    feas = feasibility(model, box, contacts, status)
    rec["feasibility"] = feas
    log("feasibility", feas["feasible"])
    state.update(x=x, cmat=cmat, sys_rows=sys_rows, jac=jac, box=box, tight_rad=tight_rad)
    rec["multipliers"] = multipliers(model, contacts, rows, ncircle, z0f, support, status, pins, x,
                                     tight_rad, chosen, cmat, sys_rows, jac, tight, state)
    rec["verdict"] = "unique zero enclosed" + ("; feasible" if feas["feasible"] else "; feasibility NOT decided")
    rec["cpu_seconds"] = round(time.process_time() - t0, 2)
    return rec, state


def dump_state(state, path):
    """The enclosure, by variable name, for the later comparisons."""
    model = state["model"]
    out = {"bits": fx.P, "radius": str(state["tight_rad"]),
           "centre": {model.names[i]: str(v) for i, v in enumerate(state["x"])},
           "classes": {str(model.sq[i][0]): model.cls[i] for i in range(model.n)},
           "axis_class": model.axis,
           "contacts": [label(model, c) + ":" + state["status"][k] for k, c in enumerate(state["contacts"])],
           "multiplier_signs": state.get("lam", [])}
    with open(path, "w", encoding="utf-8") as handle:
        json.dump(out, handle, indent=1)
        handle.write("\n")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("witness")
    ap.add_argument("--out", required=True)
    ap.add_argument("--state")
    ap.add_argument("--angle-tol", default="1e-15")
    ap.add_argument("--contact-tol")
    ap.add_argument("--radii")
    ap.add_argument("--bits", type=int, default=512)
    args = ap.parse_args()
    wit = W.read_witness(args.witness)
    with open(args.witness, "rb") as handle:
        digest = hashlib.sha256(handle.read()).hexdigest()
    radii = [F(r) for r in args.radii.split(",")] if args.radii else None
    rec, state = analyse(wit, angle_tol=F(args.angle_tol),
                         contact_tol=F(args.contact_tol) if args.contact_tol else None,
                         radii=radii, bits=args.bits,
                         log=lambda *a: print(*a, file=sys.stderr, flush=True))
    rec["witness_sha256"] = digest
    rec["options"] = {"angle_tol": args.angle_tol, "contact_tol": args.contact_tol, "bits": args.bits}
    with open(args.out, "w", encoding="utf-8") as handle:
        json.dump(rec, handle, indent=1)
        handle.write("\n")
    if args.state and "box" in state:
        dump_state(state, args.state)
    print(rec["witness"], rec["verdict"], rec.get("side_low", "")[:40], "width", rec.get("enclosure_width"),
          "cpu", rec["cpu_seconds"])


if __name__ == "__main__":
    main()
