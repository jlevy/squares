"""Lane r1223: decide H4 and the first-order part of H5 in this lane's own model.

Standard library only; run with `-I` from outside the source directory:

    python -I r1223_foc.py INPUT.json HINT.json [--eliminate M] [--qalpha Q.json]
                           [--offset-den 1000] [--radius-exp 60] [--out RECEIPT.json]
                           [--control K5|K6|K7]

**The model.** Coordinates are the side `L` and, for every square `i`, its centre
`c_i = a_i u_i* + b_i v_i*` in the fixed axes `u_i*, v_i*` of its reference orientation,
and its angle `th_i`. Every square moves and turns independently. The inequalities, each
necessary for a packing near the reference point and each zero there (by
`r1223_geometry`'s exact contacts):

- a wall corner: `p_x >= 0`, `L - p_x >= 0` (and in y) for every touching corner;
- a corner on an edge (a non-parallel contact whose other three axes are strictly
  overlapping, so its separating axis is forced nearby): `n_a.(p_b - c_a) - 1/2 >= 0` with
  `n_a` turning with square `a`;
- a face contact (parallel, overlap of positive length): two sections at rational offsets
  `s` strictly inside the overlap, `e_j.(c_j - c_i) - s e_j.f_i - (1 + e_j.e_i)/2 >= 0`,
  the line through `c_i + s f_i` crossing both interiors nearby;
- for an eliminated middle square `M` held by corners `P` (of `A`) and `Q` (of `B`) on
  opposite faces: `|P - Q| - 1 >= 0`, which follows from the two forced contacts; it is
  zero at the reference only if `|P* - Q*| = 1`, which `r1223_qalpha` decides exactly.
  Every other inequality involving `M` is dropped (a relaxation).

**The certificate.** From the proposer's hint (support `K`, positive binary64 weights,
a basis `B` of the stressed coordinates `S`): the weights off the basis are fixed as
rationals; the basis weights are enclosed by an interval solve of
`G_B^T lam_B = e_L - G_N^T lam_N` (preconditioned with a binary64 inverse; the solve
proves `G_B` nonsingular for every matrix in the enclosure, the exact gradient included)
and must be strictly positive. The unstressed coordinates must be exactly free: centre
coordinates whose every entry is an exact zero in inequalities affine in the centres
(walls, corners, sections), never an angle of a square that appears in `K`, never a
coordinate of a `|P - Q|` inequality.

**What that proves** (stated and proved in the review): with `h_k(y*) = 0`, exact
freeness, `G_S` injective and `lam > 0` balancing `e_L`, every packing in a neighbourhood
has `L - L* >= c |y_S - y_S*| >= 0`. It gives no size of the neighbourhood.
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from fractions import Fraction
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import r1223_geometry as geometry  # noqa: E402
import r1223_root as root  # noqa: E402
from r1223_model import PREC, Iv, Model, axis_dot, float_inverse, is_exact  # noqa: E402

HALF = Fraction(1, 2)


def A(i: int) -> int:
    return 1 + 3 * i


def B(i: int) -> int:
    return 2 + 3 * i


def T(i: int) -> int:
    return 3 + 3 * i


def _iv(x: object) -> Iv:
    return Iv.of(x)


def _neg(x: object) -> object:
    return -x


def _add(g: dict, c: int, v: object) -> None:
    if is_exact(v) and v == 0:
        return
    if c in g:
        old = g[c]
        if is_exact(old) and is_exact(v):
            nv = old + v
            if nv == 0:
                del g[c]
            else:
                g[c] = nv
        else:
            g[c] = _iv(old) + _iv(v)
    else:
        g[c] = v


def _rat_inside(lo: Iv, hi: Iv, frac: Fraction) -> Fraction | None:
    """A rational at `lo + frac (hi - lo)`, strictly inside (lo.hi, hi.lo)."""
    x = lo.mid() + frac * (hi.mid() - lo.mid())
    q = Fraction(round(x * 10**15), 10**15)
    if lo.hi_f() < q < hi.lo_f():
        return q
    return None


def build(model: Model, dec: geometry.Decider, eliminate: list[int], offset_den: int) -> tuple[list[dict], list[str]]:
    geo = dec.geo
    cons: list[dict] = []
    notes: list[str] = []
    elim = set(eliminate)

    def frame(i):
        return geo.frames[i]

    # walls
    for w in dec.walls:
        i, ax, side = w["square"], w["axis"], w["side"]
        if i in elim:
            continue
        fr = frame(i)
        uax, vax = fr.u[ax], fr.v[ax]
        sg = 1 if side == 0 else -1
        for kap in w["corners"]:
            g: dict = {}
            if side == 1:
                _add(g, 0, Fraction(1))
            _add(g, A(i), uax * sg if is_exact(uax) else _iv(uax) * sg)
            _add(g, B(i), vax * sg if is_exact(vax) else _iv(vax) * sg)
            # d/dth (k0 u + k1 v)_ax = (k0 v - k1 u)_ax
            if is_exact(uax) and is_exact(vax):
                dth = (kap[0] * vax - kap[1] * uax) * sg
            else:
                dth = (_iv(vax) * _iv(kap[0]) - _iv(uax) * _iv(kap[1])) * sg
            _add(g, T(i), dth)
            cons.append({"id": f"W{i}:{ax}{side}:{kap[0]},{kap[1]}", "kind": "wall", "grad": g, "squares": {i}, "affine": True})
    # corners on edges
    for ce in dec.corner_edge:
        a, k, s, b, kap = ce["owner"], ce["axis"], ce["sigma"], ce["other"], ce["corner"]
        if a in elim or b in elim:
            continue
        fa, fb = frame(a), frame(b)
        nu_b = axis_dot(fa, k, fb, 0)
        nv_b = axis_dot(fa, k, fb, 1)
        nu_b = nu_b * s if is_exact(nu_b) else _iv(nu_b) * s
        nv_b = nv_b * s if is_exact(nv_b) else _iv(nv_b) * s
        g = {}
        _add(g, A(b), nu_b)
        _add(g, B(b), nv_b)
        _add(g, A(a), Fraction(-s) if k == 0 else Fraction(0))
        _add(g, B(a), Fraction(-s) if k == 1 else Fraction(0))
        _add(g, T(b), _iv(nv_b) * _iv(kap[0]) - _iv(nu_b) * _iv(kap[1]))
        # (R90 n).(p_b - c_a): R90 u = v, R90 v = -u
        pb = geo.corner(b, kap)
        ca = geo.centre[a]
        rel = (pb[0] - ca[0], pb[1] - ca[1])
        if k == 0:
            vec = tuple(_iv(x) * s for x in fa.v)
        else:
            vec = tuple(_iv(x) * (-s) for x in fa.u)
        _add(g, T(a), vec[0] * rel[0] + vec[1] * rel[1])
        cons.append({"id": f"C{a}:{k}{'+' if s > 0 else '-'}:{b}", "kind": "corner", "grad": g, "squares": {a, b}, "affine": True})
    # sections
    frac = Fraction(1, offset_den)
    for fc in dec.faces:
        i, j, k, s, df, lo, hi = fc["i"], fc["j"], fc["axis"], fc["sigma"], fc["df"], fc["lo"], fc["hi"]
        if i in elim or j in elim:
            continue
        fi, fj = frame(i), frame(j)
        offs = [_rat_inside(lo, hi, frac), _rat_inside(lo, hi, 1 - frac)]
        if None in offs or not offs[0] < offs[1]:
            notes.append(f"face {i} {j}: no rational offsets strictly inside the overlap; not used")
            continue
        eu_j = axis_dot(fi, k, fj, 0) * s
        ev_j = axis_dot(fi, k, fj, 1) * s
        if not (is_exact(eu_j) and is_exact(ev_j)):
            notes.append(f"face {i} {j}: frames not exactly parallel; not used")
            continue
        for q, off in enumerate(offs):
            g = {}
            _add(g, A(j), eu_j)
            _add(g, B(j), ev_j)
            _add(g, A(i), Fraction(-s) if k == 0 else Fraction(0))
            _add(g, B(i), Fraction(-s) if k == 1 else Fraction(0))
            _add(g, T(i), off)
            _add(g, T(j), df - _iv(off))
            cons.append({"id": f"S{i}:{j}:{q}", "kind": "section", "grad": g, "squares": {i, j}, "affine": True, "offset": off})
    # eliminations
    for m in eliminate:
        held = [c for c in dec.corner_edge if c["owner"] == m]
        others = [c for c in dec.corner_edge if c["other"] == m]
        if len(held) != 2 or others or held[0]["axis"] != held[1]["axis"] or held[0]["sigma"] != -held[1]["sigma"]:
            raise SystemExit(f"square {m}: not held by exactly two corners on opposite faces")
        pos, negc = (held[0], held[1]) if held[0]["sigma"] > 0 else (held[1], held[0])
        k = pos["axis"]
        fm = frame(m)
        a_sq, ka = pos["other"], pos["corner"]
        b_sq, kb = negc["other"], negc["corner"]
        fa, fb = frame(a_sq), frame(b_sq)
        # n1 = +axis_k(m) points from m to a_sq; d = P - Q with P on a_sq, Q on b_sq
        g = {}
        nua = axis_dot(fm, k, fa, 0)
        nva = axis_dot(fm, k, fa, 1)
        nub = axis_dot(fm, k, fb, 0)
        nvb = axis_dot(fm, k, fb, 1)
        _add(g, A(a_sq), nua)
        _add(g, B(a_sq), nva)
        _add(g, T(a_sq), _iv(nva) * _iv(ka[0]) - _iv(nua) * _iv(ka[1]))
        _add(g, A(b_sq), _neg(nub) if is_exact(nub) else -_iv(nub))
        _add(g, B(b_sq), _neg(nvb) if is_exact(nvb) else -_iv(nvb))
        _add(g, T(b_sq), -(_iv(nvb) * _iv(kb[0]) - _iv(nub) * _iv(kb[1])))
        P = geo.corner(a_sq, ka)
        Q = geo.corner(b_sq, kb)
        d = (P[0] - Q[0], P[1] - Q[1])
        dd = d[0].sq() + d[1].sq() - 1
        deps = {A(a_sq), B(a_sq), T(a_sq), A(b_sq), B(b_sq), T(b_sq)}
        cons.append({
            "id": f"E{m}:{a_sq}:{b_sq}", "kind": "eliminated", "grad": g, "squares": {a_sq, b_sq},
            "affine": False, "deps": deps, "middle": m, "corner_a": ka, "corner_b": kb, "axis": k,
            "d2_minus_1": dd,
        })
        notes.append(f"square {m} eliminated: |P-Q|^2 - 1 enclosed in {dd!r} (exact zero decided by r1223_qalpha)")
    return cons, notes


def context(inp: str, eliminate: list, offset_den: int, root_hint: str | None = None, radius_exp: int = 60) -> dict:
    model = Model(inp)
    r = root.decide(model, None, Fraction(1, 10**radius_exp))
    if not r["krawczyk_ok"]:
        raise SystemExit("root not certified")
    dec = geometry.decide(model, r["box"])
    if dec.refusals:
        raise SystemExit(f"geometry refused: {dec.refusals[:3]}")
    elim = [int(str(e).split(":")[0]) for e in eliminate]
    cons, notes = build(model, dec, elim, offset_den)
    return {"model": model, "root": r, "dec": dec, "constraints": cons, "notes": notes, "ncoords": 1 + 3 * model.n}


def _pmul(y: int, a: Iv) -> Iv:
    if y >= 0:
        lo, hi = y * a.lo, y * a.hi
    else:
        lo, hi = y * a.hi, y * a.lo
    return Iv(lo >> PREC, -((-hi) >> PREC))


def certify(ctx: dict, hint: dict, target_sign: int = 1, drop: object = None) -> dict:
    t0 = time.process_time()
    model = ctx["model"]
    cons = [c for c in ctx["constraints"] if not (drop and drop(c))]
    by_id = {c["id"]: c for c in cons}
    out: dict = {"refusals": []}
    if "support" not in hint:
        # amendment of 13 December: the proposer found no positive stress; refuse cleanly
        out["refusals"].append("the proposer found no positive stress (its LP is infeasible)")
        out["certified"] = False
        return out
    support = [s for s in hint["support"] if s in by_id]
    missing = [s for s in hint["support"] if s not in by_id]
    if missing:
        out["refusals"].append(f"{len(missing)} support constraints absent from the model")
    K = [by_id[s] for s in support]
    weights = {s: Fraction(float(hint["weights"][s])) for s in support}
    S = {0}
    for c in K:
        S.update(c["grad"].keys())
    S = sorted(S)
    Sset = set(S)
    involved = set()
    for c in K:
        involved |= c["squares"]
    # exact freeness of the unstressed coordinates
    free_violations = []
    for i in range(model.n):
        if i in involved and T(i) not in Sset:
            free_violations.append(f"angle of square {i} unstressed")
    for c in K:
        if not c["affine"] and not c["deps"] <= Sset:
            free_violations.append(f"{c['id']}: coordinates {sorted(c['deps'] - Sset)} unstressed")
    if free_violations:
        out["refusals"].extend(free_violations)
    basis = [s for s in hint["basis"] if s in by_id and s in set(support)]
    if len(basis) != len(S):
        out["refusals"].append(f"basis of {len(basis)} constraints for {len(S)} stressed coordinates")
    out.update({"support": len(K), "stressed_coordinates": len(S), "stressed_squares": len(involved), "basis": len(basis)})
    if out["refusals"]:
        out["certified"] = False
        return out
    Bset = set(basis)
    nonbasic = [s for s in support if s not in Bset]
    pos = {c: r for r, c in enumerate(S)}
    n = len(S)
    # G_B^T: n x n, row = coordinate, column = basis constraint
    GT = [dict() for _ in range(n)]  # row r: {col: Iv}
    cols = []  # col -> list of (row, Iv)
    for col, s in enumerate(basis):
        entries = []
        for c, v in by_id[s]["grad"].items():
            entries.append((pos[c], _iv(v)))
            GT[pos[c]][col] = _iv(v)
        cols.append(entries)
    rhs = [Iv(0, 0) for _ in range(n)]
    rhs[pos[0]] = _iv(target_sign)
    for s in nonbasic:
        lam = weights[s]
        if lam <= 0:
            out["refusals"].append(f"non-basic weight {s} not positive")
        for c, v in by_id[s]["grad"].items():
            rhs[pos[c]] = rhs[pos[c]] - _iv(v) * _iv(lam)
    mid = [[0.0] * n for _ in range(n)]
    for r in range(n):
        for col, v in GT[r].items():
            mid[r][col] = float(v.mid())
    try:
        Y = float_inverse(mid)
    except ZeroDivisionError:
        out["refusals"].append("basis matrix singular in binary64")
        out["certified"] = False
        return out
    Yi = [[round(Fraction(v) * (1 << PREC)) for v in row] for row in Y]
    # C = I - Y G_B^T ; ||C||_inf
    norm = 0
    for r in range(n):
        yr = Yi[r]
        rowsum = 0
        for col in range(n):
            acc = Iv(0, 0)
            for (rr, v) in cols[col]:
                if yr[rr]:
                    acc = acc + _pmul(yr[rr], v)
            cij = (Iv.of(1) if r == col else Iv(0, 0)) - acc
            rowsum += cij.mag()
        norm = max(norm, rowsum)
    normf = Fraction(norm, 1 << PREC)
    # approximate solution and residual
    rhs_mid = [float(v.mid()) for v in rhs]
    lam_b = [Fraction(round(Fraction(sum(Y[r][q] * rhs_mid[q] for q in range(n))) * (1 << PREC)), 1 << PREC) for r in range(n)]
    res = list(rhs)
    for col in range(n):
        lb = _iv(lam_b[col])
        for (rr, v) in cols[col]:
            res[rr] = res[rr] - v * lb
    resid = 0
    for r in range(n):
        acc = Iv(0, 0)
        yr = Yi[r]
        for q in range(n):
            if yr[q]:
                acc = acc + _pmul(yr[q], res[q])
        resid = max(resid, acc.mag())
    residf = Fraction(resid, 1 << PREC)
    ok = normf < 1
    rho = residf / (1 - normf) if ok else None
    min_basic = min(lam_b) if lam_b else None
    min_nonbasic = min((weights[s] for s in nonbasic), default=None)
    if not ok:
        out["refusals"].append(f"preconditioned basis not contractive: ||I - Y G|| = {float(normf):.3g}")
    elif min_basic - rho <= 0:
        out["refusals"].append(f"a basic weight is not certified positive: min {float(min_basic):.3g}, radius {float(rho):.3g}")
    if min_nonbasic is not None and min_nonbasic <= 0:
        out["refusals"].append("a non-basic weight is not positive")
    out.update({
        "contraction_norm": float(normf),
        "solve_radius": float(rho) if rho is not None else None,
        "min_basic_weight": float(min_basic) if min_basic is not None else None,
        "min_nonbasic_weight": float(min_nonbasic) if min_nonbasic is not None else None,
        "kinds_in_support": {k: sum(1 for c in K if c["kind"] == k) for k in ("wall", "corner", "section", "eliminated")},
        "unstressed_squares": sorted(set(range(model.n)) - involved),
        "cpu_seconds": round(time.process_time() - t0, 2),
    })
    out["certified"] = not out["refusals"]
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("input")
    ap.add_argument("hint")
    ap.add_argument("--eliminate", action="append", default=[])
    ap.add_argument("--qalpha", default=None)
    ap.add_argument("--offset-den", type=int, default=1000)
    ap.add_argument("--radius-exp", type=int, default=60, help="root box radius 10^-E (amendment of 13 December)")
    ap.add_argument("--control", default=None)
    ap.add_argument("--out")
    a = ap.parse_args()
    t0 = time.process_time()
    ctx = context(a.input, a.eliminate, a.offset_den, None, a.radius_exp)
    hint = json.loads(Path(a.hint).read_text())
    rec: dict = {"input": Path(a.input).name, "hint": Path(a.hint).name, "eliminate": a.eliminate, "offset_den": a.offset_den, "radius_exp": a.radius_exp}
    if a.eliminate:
        if not a.qalpha:
            raise SystemExit("an elimination needs the exact receipt of r1223_qalpha")
        q = json.loads(Path(a.qalpha).read_text())
        for c in ctx["constraints"]:
            if c["kind"] == "eliminated":
                key = f"{c['middle']}"
                ok = q.get("unit_distance", {}).get(key) is True
                rec[f"exact_unit_distance_{key}"] = ok
                if not ok:
                    raise SystemExit(f"square {key}: |P* - Q*| = 1 not decided exactly")
    drop = None
    sign = 1
    if a.control == "K5":
        def drop(c):
            return c["kind"] == "wall" and c["id"].split(":")[1] == "01"
    elif a.control == "K6":
        sign = -1
    out = certify(ctx, hint, sign, drop)
    rec["control"] = a.control
    rec["notes"] = ctx["notes"]
    rec["model_constraints"] = {k: sum(1 for c in ctx["constraints"] if c["kind"] == k) for k in ("wall", "corner", "section", "eliminated")}
    rec.update(out)
    rec["total_cpu_seconds"] = round(time.process_time() - t0, 2)
    print(json.dumps(rec, indent=1, default=str))
    if a.out:
        Path(a.out).write_text(json.dumps(rec, indent=1, default=str) + "\n")
    sys.exit(0 if out["certified"] else 1)


if __name__ == "__main__":
    main()
