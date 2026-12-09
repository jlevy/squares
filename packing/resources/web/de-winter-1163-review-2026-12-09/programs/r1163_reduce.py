"""Clean-room exact elimination and Krawczyk test for issue 1163 (lane r1163).

Part 1 (exact, in Q[S, slides, t]): a set of contact polynomials that are linear in the
slides is reduced by forward substitution: whenever a row holds exactly one slide, that
slide is solved from it and substituted into every other row, multiplying through by the
pivot.  Factors of the pivots and factors (1 + t_k^2), t_k are divided out when they divide
exactly, and are listed.  The rows left without slides are compared with the source's
reduced polynomials after the side has been substituted out through the one row that is
linear in it: each must be zero or an exact multiple of one of them by a product of
listed factors.  Input rows are either the polynomials of system.json or the reviewer's own
gap polynomials built from a signed contact set.

Part 2 (interval): Krawczyk test on the square system  f(S, t) = 0,  J(S, t)^T mu = e_S
(the side is stationary on the contact curve) built from reduced.json, or with
--kkt-from-targets from the side relation and the --targets polynomials, in a box of radius
1e-120 round the stored values; then the pivots are checked to exclude zero on that box and
the slides obtained by back-substitution are compared with the stored values.

Usage:
  r1163_reduce.py --system system.json --reduced reduced.json --out OUT.json
                  [--contacts contact-set.json --targets f0.json f1.json f2.json]
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from fractions import Fraction
from pathlib import Path

import mpmath
from sympy import QQ, factor_list

sys.path.insert(0, str(Path(__file__).resolve().parent))
import r1163_geom as geom  # noqa: E402

iv = mpmath.iv


def slide_vars(m: geom.Model, g) -> list[int]:
    return [i for i, name in enumerate(m.names) if name.startswith("p") and g.degree(m.gens[i]) > 0]


def coeff_of(m: geom.Model, g, i: int):
    """(A, B) with g = A * x_i + B, for g linear in x_i."""
    x = m.gens[i]
    assert g.degree(x) == 1
    a = g.diff(x)
    return a, g - a * x


def strip(g, factors: list, removed: dict) -> object:
    for name, f in factors:
        while g != 0:
            q, r = g.div(f)
            if r != 0:
                break
            g = q
            removed[name] = removed.get(name, 0) + 1
    return g


def eliminate(m: geom.Model, rows: list, avoid: str | None = None) -> dict:
    unit_factors = [(f"1+{m.names[idx]}^2", m.ring.one + m.gens[idx] ** 2) for idx in m.tindex.values()]
    unit_factors += [(m.names[idx], m.gens[idx]) for idx in m.tindex.values()]
    factors = list(unit_factors)
    removed: dict = {}
    pivots: list = []
    rows = [r for r in rows]
    solved: dict[int, tuple] = {}
    while True:
        # among the rows holding exactly one slide, take first one whose pivot is a product
        # of factors (1 + t_k^2), t_k and a constant, then the one in the fewest half-angle
        # tangents, then the shortest: short contact cycles are closed first.  With
        # --avoid tK, rows free of tK are used first, so a cycle that never meets class K
        # closes on its own and leaves a row free of tK.
        cands = []
        for k, r in enumerate(rows):
            sv = slide_vars(m, r)
            if len(sv) == 1:
                nt = sum(1 for idx in m.tindex.values() if r.degree(m.gens[idx]) > 0)
                late = bool(avoid) and r.degree(m.gens[m.names.index(avoid)]) > 0
                piv = strip(r.diff(m.gens[sv[0]]), unit_factors, {})
                cands.append((not piv.is_ground, late, nt, len(r), k, sv[0]))
        if not cands:
            break
        _, _, _, _, k, i = min(cands)
        a, b = coeff_of(m, rows[k], i)
        solved[i] = (a, b)  # x_i = -b / a
        pivots.append((i, a))
        for _, (fac, _mult) in enumerate(factor_list(a.as_expr())[1]):
            fr = m.ring.from_expr(fac)
            name = str(fac)
            if all(name != n for n, _ in factors):
                factors.append((name, fr))
        new = []
        for kk, r in enumerate(rows):
            if kk == k:
                continue
            if r.degree(m.gens[i]) > 0:
                c, rest = coeff_of(m, r, i)
                r = strip(a * rest - c * b, factors, removed)
            new.append(r)
        rows = new
    stalled = [k for k, r in enumerate(rows) if slide_vars(m, r)]
    # then the side: the shortest slide-free row that is linear in S gives S as a rational
    # function of the half-angle tangents, and S is substituted out of the other rows
    sgen = m.gens[0]
    cands = [k for k, r in enumerate(rows) if k not in stalled and r.degree(sgen) == 1]
    side_row = None
    if cands:
        k = min(cands, key=lambda q: len(rows[q]))
        side_row = rows[k]
        a, b = coeff_of(m, rows[k], 0)
        for fac, _mult in factor_list(a.as_expr())[1]:
            if all(str(fac) != n for n, _ in factors):
                factors.append((str(fac), m.ring.from_expr(fac)))
        new = []
        for kk, r in enumerate(rows):
            if kk != k and kk not in stalled and r.degree(sgen) > 0:
                d = r.degree(sgen)
                parts: dict[int, dict] = {}
                for mono, c in r.terms():
                    rest = (0,) + tuple(mono[1:])
                    parts.setdefault(mono[0], {})[rest] = c
                acc = m.ring.zero
                for e, terms in parts.items():
                    acc = acc + m.ring.from_dict(terms) * (-b) ** e * a ** (d - e)
                r = strip(acc, factors, removed)
            new.append(r)
        rows = new
    return {"rows": rows, "pivots": pivots, "solved": solved, "removed": removed, "factors": factors, "stalled": stalled, "side_row": side_row}


def compare(m: geom.Model, left: list, targets: dict, factors: list) -> list[dict]:
    out = []
    for k, g in enumerate(left):
        if g == 0:
            out.append({"row": k, "status": "zero"})
            continue
        hit = None
        for name, t in targets.items():
            q, r = g.div(t)
            if r == 0:
                rem: dict = {}
                q2 = strip(q, factors, rem)
                hit = {"row": k, "status": "multiple", "of": name, "cofactor_is_constant": q2.is_ground, "cofactor_factors": rem, "terms": len(g)}
                if q2.is_ground:
                    break
        out.append(hit or {"row": k, "status": "unmatched", "terms": len(g), "variables": sorted({m.names[i] for mono in g.monoms() for i, e in enumerate(mono) if e})})
    return out


def load_poly(m: geom.Model, path: str, varnames: list[str]):
    """A source polynomial given as [[exponents...], coefficient] or [[[var, exp]...], coef]."""
    terms = json.loads(Path(path).read_text())
    g = m.ring.zero
    for mono, coef in terms:
        fr = Fraction(coef)
        t = m.ring(QQ(fr.numerator, fr.denominator))
        if mono and isinstance(mono[0], list):
            for var, exp in mono:
                t = t * m.gens[m.names.index(varnames[var])] ** exp
        else:
            for var, exp in enumerate(mono):
                if exp:
                    t = t * m.gens[m.names.index(varnames[var])] ** exp
        g = g + t
    return g


def reduced_polys(m: geom.Model, red: dict) -> dict:
    out = {}
    for k, terms in enumerate(red["polynomials"]):
        g = m.ring.zero
        for mono, coef in terms:
            fr = Fraction(coef)
            t = m.ring(QQ(fr.numerator, fr.denominator))
            for var, exp in mono:
                t = t * m.gens[m.names.index(red["names"][var])] ** exp
            g = g + t
        out[f"reduced[{k}]"] = g
    return out


def ev(g, point: dict):
    """Interval value of a ring polynomial; point maps generator index to an interval."""
    total = iv.mpf(0)
    for mono, coef in g.terms():
        t = iv.mpf(int(coef.numerator)) / iv.mpf(int(coef.denominator))
        for i, e in enumerate(mono):
            if e:
                t = t * point[i] ** e
        total += t
    return total


def krawczyk(m: geom.Model, red: dict, polys: list) -> dict:
    iv.prec = 900
    mpmath.mp.prec = 900
    idx = [m.names.index(nm) for nm in red["names"]]
    gens = [m.gens[i] for i in idx]
    nv, nf = len(idx), len(polys)
    jac = [[f.diff(g) for g in gens] for f in polys]
    hess = [[[jac[a][b].diff(g) for g in gens] for b in range(nv)] for a in range(nf)]

    def point(vec) -> dict:
        return {idx[k]: vec[k] for k in range(nv)}

    def gfun(x, mu):
        pt = point(x)
        out = [ev(f, pt) for f in polys]
        for b in range(nv):
            s = iv.mpf(0)
            for a in range(nf):
                s += ev(jac[a][b], pt) * mu[a]
            out.append(s - (1 if b == 0 else 0))
        return out

    def gjac(x, mu):
        pt = point(x)
        n = nv + nf
        mat = [[iv.mpf(0)] * n for _ in range(n)]
        jv = [[ev(jac[a][b], pt) for b in range(nv)] for a in range(nf)]
        for a in range(nf):
            for b in range(nv):
                mat[a][b] = jv[a][b]
                mat[nf + b][nv + a] = jv[a][b]
        for b in range(nv):
            for c in range(nv):
                s = iv.mpf(0)
                for a in range(nf):
                    s += ev(hess[a][b][c], pt) * mu[a]
                mat[nf + b][c] = s
        return mat

    x0 = [mpmath.mpf(mpmath.mpf(Fraction(v).numerator) / Fraction(v).denominator) for v in red["values"]]
    # multipliers: least squares for J^T mu = e_S at the stored point, then Newton polish
    ptm = point([iv.mpf(v) for v in x0])
    jm = mpmath.matrix(nv, nf)
    for a in range(nf):
        for b in range(nv):
            jm[b, a] = mpmath.mpf(ev(jac[a][b], ptm).mid)
    rhs = mpmath.matrix(nv, 1)
    rhs[0] = 1
    mu0 = list(mpmath.lu_solve(jm, rhs))
    y = x0 + mu0
    n = nv + nf
    for _ in range(6):
        xi = [iv.mpf(v) for v in y[:nv]]
        mi = [iv.mpf(v) for v in y[nv:]]
        gv = mpmath.matrix([mpmath.mpf(v.mid) for v in gfun(xi, mi)])
        jv = mpmath.matrix(n, n)
        gj = gjac(xi, mi)
        for a in range(n):
            for b in range(n):
                jv[a, b] = mpmath.mpf(gj[a][b].mid)
        step = mpmath.lu_solve(jv, gv)
        y = [y[k] - step[k] for k in range(n)]
    rad = [mpmath.mpf(10) ** -120] * nv + [mpmath.mpf(10) ** -110] * nf
    box = [iv.mpf([y[k] - rad[k], y[k] + rad[k]]) for k in range(n)]
    yi = [iv.mpf(v) for v in y]
    gy = gfun(yi[:nv], yi[nv:])
    gj = gjac(box[:nv], box[nv:])
    gjm = gjac(yi[:nv], yi[nv:])
    cm = mpmath.matrix(n, n)
    for a in range(n):
        for b in range(n):
            cm[a, b] = mpmath.mpf(gjm[a][b].mid)
    cinv = mpmath.inverse(cm)
    ci = [[iv.mpf(cinv[a, b]) for b in range(n)] for a in range(n)]
    inside = True
    worst = mpmath.mpf(0)
    for a in range(n):
        k = yi[a]
        for b in range(n):
            k -= ci[a][b] * gy[b]
        for b in range(n):
            s = iv.mpf(1 if a == b else 0)
            for c in range(n):
                s -= ci[a][c] * gj[c][b]
            k += s * (box[b] - yi[b])
        ok = bool(k.a > box[a].a and k.b < box[a].b)
        inside = inside and ok
        worst = max(worst, mpmath.mpf(((k.b - k.a) / (box[a].b - box[a].a)).b))
    stored_inside = all(
        bool(box[k].a < mpmath.mpf(Fraction(red["values"][k]).numerator) / Fraction(red["values"][k]).denominator < box[k].b) for k in range(nv)
    )
    lam = red.get("lambda")
    res = {
        "unknowns": red["names"] + [f"mu{k}" for k in range(nf)],
        "box_radius": "1e-120 (side, half-angle tangents), 1e-110 (multipliers)",
        "krawczyk_image_inside_box": inside,
        "image_width_over_box_width_max": mpmath.nstr(worst, 5),
        "stored_values_inside_box": stored_inside,
        "multipliers": [mpmath.nstr(v, 20) for v in y[nv:]],
        "source_lambda": [s[:22] for s in lam] if lam else None,
    }
    return res, {idx[k]: box[k] for k in range(nv)}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--system", required=True)
    ap.add_argument("--reduced", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--contacts", nargs="*", default=[])
    ap.add_argument("--targets", nargs="*", default=[])
    ap.add_argument("--target-vars", default="t1,t2,t3,t4")
    ap.add_argument("--drop-record", type=int, help="control: leave one signed contact out")
    ap.add_argument("--skip-krawczyk", action="store_true")
    ap.add_argument("--rows-out", help="prefix: write the slide-free rows left from each contact set")
    ap.add_argument("--avoid", help="tK: use rows free of this half-angle tangent first")
    ap.add_argument("--kkt-from-targets", action="store_true", help="Krawczyk on the side relation and --targets")
    a = ap.parse_args()
    t0 = time.time()
    m = geom.Model(a.system)
    red = json.loads(Path(a.reduced).read_text())
    rpolys = reduced_polys(m, red)
    rec: dict = {"avoid": a.avoid}

    def report(tag: str, rows: list, targets: dict) -> dict:
        e = eliminate(m, rows, a.avoid)
        left = [r for r in e["rows"] if not slide_vars(m, r)]
        cmp_ = compare(m, left, targets, e["factors"])
        out = {
            "input_rows": len(rows),
            "slides_eliminated": len(e["pivots"]),
            "rows_left": len(e["rows"]),
            "rows_still_holding_slides": len(e["stalled"]),
            "pivot_factors": sorted({n for n, _ in e["factors"]}),
            "factors_divided_out": e["removed"],
            "comparison": cmp_,
            "targets_hit": sorted({c["of"] for c in cmp_ if c.get("status") == "multiple" and c["cofactor_is_constant"]}),
            "targets": sorted(targets),
        }
        out["every_left_row_explained"] = all(
            c["status"] == "zero" or (c["status"] == "multiple" and c["cofactor_is_constant"]) for c in cmp_
        ) and not e["stalled"]
        out["every_target_derived"] = out["targets_hit"] == out["targets"]
        out["targets_not_derived"] = sorted(set(out["targets"]) - set(out["targets_hit"]))
        rec[tag] = out
        if a.rows_out and tag.startswith("contacts:"):
            tn = [nm for nm in m.names if nm.startswith("t")]
            dump = {"names": tn, "polynomials": [], "divided_out": [], "divided_out_names": sorted(e["removed"])}
            for name, f in e["factors"]:
                if name in e["removed"]:
                    dump["divided_out"].append(
                        [[[[tn.index(m.names[i]), x] for i, x in enumerate(mono) if x], f"{c.numerator}/{c.denominator}"] for mono, c in f.terms()]
                    )
            for g in left:
                if g == 0 or g.degree(m.gens[0]) > 0:
                    continue
                terms = [
                    [[[tn.index(m.names[i]), e] for i, e in enumerate(mono) if e], f"{c.numerator}/{c.denominator}"]
                    for mono, c in g.terms()
                ]
                dump["polynomials"].append(terms)
            Path(f"{a.rows_out}-{tag.split(':')[1]}").write_text(json.dumps(dump) + "\n")
        return e

    tvars = a.target_vars.split(",")
    extra = {Path(tp).name: load_poly(m, tp, tvars) for tp in a.targets}
    e_full = report("system_to_reduced", m.syspolys, {**rpolys, **extra})
    for path in a.contacts:
        cs = json.loads(Path(path).read_text())
        rows = []
        for idx, (_, i, j, k, sg, sd, sc) in enumerate(cs["records"]):
            if a.drop_record == idx:
                continue
            rows.append(geom.pair_gap_poly(m, i, j, k, sg, sd, sc)[0])
        targets = {"side relation (reduced[0])": rpolys["reduced[0]"], **extra}
        report("contacts:" + Path(path).name, rows, targets)
    if a.skip_krawczyk:
        Path(a.out).write_text(json.dumps(rec, indent=1) + "\n")
        print(json.dumps(rec, indent=1))
        return
    kpolys = [rpolys["reduced[0]"], *extra.values()] if a.kkt_from_targets else list(rpolys.values())
    kr, box = krawczyk(m, red, kpolys)
    kr["equations"] = ["reduced[0]", *extra] if a.kkt_from_targets else list(rpolys)
    rec["krawczyk_reduced_stationary_system"] = kr
    # pivots and back-substituted slides on the certified box
    iv.prec = 900
    vals = dict(box)
    pivots_ok = True
    worst = mpmath.mpf(0)
    for i, apoly in e_full["pivots"]:
        aval = ev(apoly, vals)
        pivots_ok = pivots_ok and bool(aval > 0 or aval < 0)
        aa, bb = e_full["solved"][i]
        x = -ev(bb, vals) / ev(aa, vals)
        vals[i] = x
        stored = mpmath.mpf(m.vals[i].numerator) / m.vals[i].denominator
        worst = max(worst, mpmath.mpf(abs(x - stored).b))
    rec["back_substitution"] = {
        "slides": len(e_full["pivots"]),
        "all_pivots_exclude_zero_on_box": pivots_ok,
        "max_distance_enclosure_to_stored_value": mpmath.nstr(worst, 5),
        "all_slide_enclosures_within_1e-110_of_stored": bool(worst < mpmath.mpf(10) ** -110),
        "unknown_slides_in_model": len([i for i in m.unknown if m.names[i].startswith("p")]),
    }
    rec["seconds"] = round(time.time() - t0, 1)
    Path(a.out).write_text(json.dumps(rec, indent=1) + "\n")
    print(json.dumps(rec, indent=1))


if __name__ == "__main__":
    main()
