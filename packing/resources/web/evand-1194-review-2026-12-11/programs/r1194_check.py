"""Lane r1194: decide the claims of issue 1194 on the subject's data file.

    python3 -I r1194_check.py SUBJECT.minpoly.json OUT.json

Parts (a) field and side, (b) feasibility of every wall and pair, (c) the quarter turn,
(e) the side claims. Clean-room, standard library only, exact arithmetic throughout.
The file's `equations`, `symmetry`, `classes`, `stats` and decimal strings are compared
with what was found, after it was found; they are inputs of no decision.
"""

from __future__ import annotations

import hashlib
import json
import os
import sys
import time
from fractions import Fraction

# run with -I: the directory of this file is not on the path by default
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import r1194_exact as X

T347_SIDE = Fraction(3735330610314825174168345231607, 25 * 10**28)
ISSUE = {
    "S_decimals": "14.94132244125930069652396770201498663914846",
    "t_approx": "-0.157251017108632",
    "theta_deg": "-17.873275533647834",
    "gap_approx": "1.5e-19",
    "counts": {"touching_incidences": 1236, "strict_by_intervals": 4860, "pairs_by_discs": 21048},
    "orbits": {"4": 52, "1": 1},
    "tilted": 97,
    "axis_parallel": 112,
}


def matches_decimal(lo, hi, claim):
    """How a decimal string relates to a value enclosed in [lo, hi]."""
    digits = len(claim.split(".")[1])
    c = Fraction(claim)
    tr = X.decimal_trunc(lo, hi, digits)
    half = Fraction(1, 2 * 10**digits)
    return {
        "claim": claim,
        "is_truncation": tr == claim,
        "is_rounding": abs(lo - c) <= half and abs(hi - c) <= half,
        "truncation_found": tr,
    }


def atan_enclosure(lo, hi, terms=80):
    """Enclosure of arctan on [lo, hi], |x| < 1/2, by the alternating series."""

    def one(x):
        s = Fraction(0)
        pw = x
        x2 = x * x
        for k in range(terms):
            s += pw / (2 * k + 1) if k % 2 == 0 else -pw / (2 * k + 1)
            pw *= x2
        err = abs(pw) / (2 * terms + 1)
        return s - err, s + err

    return one(lo)[0], one(hi)[1]


def pi_enclosure():
    a = atan_enclosure(Fraction(1, 5), Fraction(1, 5))
    b = atan_enclosure(Fraction(1, 239), Fraction(1, 239))
    return 16 * a[0] - 4 * b[1], 16 * a[1] - 4 * b[0]


def coarsen(lo, hi, bits=400):
    one = 1 << bits
    return Fraction(lo.numerator * one // lo.denominator, one), Fraction(
        -((-hi.numerator * one) // hi.denominator), one
    )


def galois_report(f_int, bound=2000):
    counts, first = X.frobenius_types(f_int, bound)
    n = len(f_int) - 1
    disc = X.discriminant(f_int)
    square = X.is_square_rational(disc)
    types = sorted(counts.items(), key=lambda kv: (-kv[1], kv[0]))
    has5 = [t for t in counts if 5 in t]
    has7 = [t for t in counts if 7 in t]
    odd = [t for t in counts if sum(d - 1 for d in t) % 2 == 1]
    out = {
        "primes_below": bound,
        "primes_used": sum(counts.values()),
        "cycle_types": [{"type": list(t), "count": c, "first_prime": first[t]} for t, c in types],
        "discriminant": str(disc),
        "discriminant_is_square": square,
    }
    if n == 8 and has5:
        # transitive (f irreducible, decided elsewhere) with an element having a 5-cycle and
        # the other cycles of length <= 3: a power is a single 5-cycle, 5 > 8/2 gives
        # primitivity, and Jordan's theorem (prime cycle of length <= n - 3) gives A_8 <= G.
        t5 = min(has5, key=lambda t: first[t])
        if square:
            out["group"] = "A_8"
        elif odd:
            out["group"] = "S_8"
        else:
            out["group"] = "A_8 <= G, parity not witnessed"
        out["argument"] = {
            "five_cycle_type": list(t5),
            "prime": first[t5],
            "odd_type": list(min(odd, key=lambda t: first[t])) if odd else None,
            "odd_prime": first[min(odd, key=lambda t: first[t])] if odd else None,
            "seven_cycle_seen": bool(has7),
        }
    else:
        out["group"] = "not decided"
    return out


def algebra(nf, meta, side):
    out = {}
    f = nf.f_int
    dec, rec = X.irreducible_by_patterns(f)
    out["f"] = f
    out["f_irreducible"] = {"decided": dec, **rec}
    chain_f = X.sturm_chain(f)
    roots_f = X.isolate_real_roots(f)
    out["f_real_roots"] = {
        "count": X.count_real_roots(chain_f),
        "isolating": [[str(a), str(b)] for a, b in roots_f],
        "in_t_interval": X.count_roots(chain_f, *meta["t_interval"]),
    }
    emb = X.Embedding(nf, *meta["t_interval"])
    tl, th = emb.enclosure(nf.t, 512)
    out["t_star"] = {
        "decimals_40": X.decimal_trunc(tl, th, 40),
        "issue": matches_decimal(tl, th, ISSUE["t_approx"]),
        "index_among_real_roots": 1 + sum(1 for a, b in roots_f if b < tl),
    }
    p = meta["p"]
    out["p"] = p
    acc = nf.zero
    for c in reversed(p):
        acc = nf.add(nf.mul(acc, side), nf.rat(c))
    out["p_of_s_is_zero_in_K"] = acc == nf.zero
    cp = nf.charpoly(side)
    out["charpoly_of_s_equals_p"] = [Fraction(c) for c in p] == cp
    out["power_rank_of_s"] = nf.power_rank(side)
    decp, recp = X.irreducible_by_patterns(p)
    out["p_irreducible_by_patterns"] = {"decided": decp, **recp}
    out["p_is_minimal_polynomial_of_s"] = bool(
        dec and out["p_of_s_is_zero_in_K"] and out["charpoly_of_s_equals_p"] and out["power_rank_of_s"] == nf.n
    )
    chain_p = X.sturm_chain(p)
    roots_p = X.isolate_real_roots(p)
    sl, sh = emb.enclosure(side, 512)
    out["p_real_roots"] = {
        "count": X.count_real_roots(chain_p),
        "isolating": [[X.sci(a, 12), X.sci(b, 12)] for a, b in roots_p],
        "in_S_interval": X.count_roots(chain_p, *meta["S_interval"]),
        "s_enclosure_inside_S_interval": meta["S_interval"][0] < sl and sh < meta["S_interval"][1],
        "index_of_S_star": 1 + sum(1 for a, b in roots_p if b < sl),
        "S_interval_width": X.sci(meta["S_interval"][1] - meta["S_interval"][0]),
    }
    out["S_star"] = {
        "decimals_60": X.decimal_trunc(sl, sh, 60),
        "issue": matches_decimal(sl, sh, ISSUE["S_decimals"]),
    }
    gl, gh = T347_SIDE - sh, T347_SIDE - sl
    rl, rh = T347_SIDE / sh - 1, T347_SIDE / sl - 1
    out["gap_to_T347"] = {
        "R": str(T347_SIDE),
        "R_minus_S_sign": X.sgn(gl) if X.sgn(gl) == X.sgn(gh) else None,
        "R_minus_S": [X.sci(gl, 30), X.sci(gh, 30)],
        "R_over_S_minus_1": [X.sci(rl, 30), X.sci(rh, 30)],
        "R_over_S_minus_1_minus_1e-20": [X.sci(rl - Fraction(1, 10**20), 12), X.sci(rh - Fraction(1, 10**20), 12)],
        "p_of_R_is_zero": X.peval([Fraction(c) for c in p], T347_SIDE) == 0,
    }
    # the tilt angle, 2 arctan t*, in degrees
    cl, ch = coarsen(tl, th)
    al, ah = atan_enclosure(cl, ch)
    pl, ph = pi_enclosure()
    lo = 2 * al * 180 / (pl if al < 0 else ph)
    hi = 2 * ah * 180 / (ph if ah < 0 else pl)
    out["theta_deg"] = {"decimals_30": X.decimal_trunc(lo, hi, 30), "issue": matches_decimal(lo, hi, ISSUE["theta_deg"])}
    return out, emb


def subfields(nf, geo):
    """Degrees over Q of a few elements of K (rank of their powers)."""
    out = {}
    tilted = [k for k, u in enumerate(geo.us) if u != nf.zero]
    if len(tilted) == 1:
        (cos, sin), _ = geo.frames[tilted[0]]
        out["cos_theta"] = nf.power_rank(cos)
        out["sin_theta"] = nf.power_rank(sin)
        out["tan_theta"] = nf.power_rank(nf.mul(sin, nf.inv(cos)))
        out["sin_2theta"] = nf.power_rank(nf.scale(nf.mul(sin, cos), 2))
        c2 = nf.sub(nf.mul(cos, cos), nf.mul(sin, sin))
        out["cos_4theta"] = nf.power_rank(nf.sub(nf.scale(nf.mul(c2, c2), 2), nf.one))
        out["cos_plus_sin"] = nf.power_rank(nf.add(cos, sin))
    out["t"] = nf.power_rank(nf.t)
    out["S"] = nf.power_rank(geo.side)
    return out


def to_mod(e, r, p):
    v = 0
    for c in reversed(e):
        if c.denominator % p == 0:
            raise ZeroDivisionError
        v = (v * r + c.numerator * pow(c.denominator, -1, p)) % p
    return v


def rank_mod_p(rows, p):
    pivots = {}
    rank = 0
    for row in rows:
        row = {c: v % p for c, v in row.items() if v % p}
        while row:
            c = min(row)
            if c in pivots:
                fac = row[c]
                for cc, vv in pivots[c].items():
                    nv = (row.get(cc, 0) - fac * vv) % p
                    if nv:
                        row[cc] = nv
                    else:
                        row.pop(cc, None)
            else:
                inv = pow(row[c], -1, p)
                pivots[c] = {cc: vv * inv % p for cc, vv in row.items()}
                rank += 1
                break
    return rank


def roots_mod(f_int, p):
    return [r for r in range(p) if sum(c * pow(r, k, p) for k, c in enumerate(f_int)) % p == 0]


def determinacy(nf, geo, res, sigma, n_primes=3, start=10007):
    """Rank, over K, of the linear systems the contacts impose on (centres, side), the
    orientations fixed. Unknown 2i is x_i, 2i + 1 is y_i, 2n is the side."""
    n = geo.n
    touching = res["pairs"]["touching"]
    single, double = [], []
    for i, j in touching:
        _, detail = geo.pair_status(i, j)
        zero = [(c, k) for c, k, s in detail if s == 0]
        (single if len(zero) == 1 else double).append((i, j, zero))
    wall_rows_def = {"L": (0, 0), "R": (0, 1), "B": (1, 0), "T": (1, 1)}
    out = {
        "unknowns": 2 * n + 1,
        "touching_pairs_one_axis": len(single),
        "touching_pairs_two_axes": len(double),
        "wall_contacts": len(res["walls"]["touching"]),
        "corner_incidences": len(res["incidences"]),
        "corner_wall_incidences": len(res["walls"]["corner_incidences"]),
        "primes": [],
    }
    primes = [q for q in X.primes_upto(start + 4000) if q >= start]
    for p in primes:
        if len(out["primes"]) >= n_primes:
            break
        if X.factor_degrees_mod(nf.f_int, p) is None:
            continue
        rts = roots_mod(nf.f_int, p)
        if not rts:
            continue
        r = rts[0]
        try:
            fr = [[(to_mod(e[0], r, p), to_mod(e[1], r, p)) for e in frame] for frame in geo.frames]
        except ZeroDivisionError:
            continue

        def axis_rows(items):
            rows = []
            for i, j, zero in items:
                for c, k in zero:
                    ex, ey = fr[c][k]
                    rows.append({2 * j: ex, 2 * j + 1: ey, 2 * i: -ex, 2 * i + 1: -ey})
            return rows

        def wall_rows(items):
            rows = []
            for i, w in items:
                coord, far = wall_rows_def[w]
                row = {2 * i + coord: 1}
                if far:
                    row[2 * n] = -1
                rows.append(row)
            return rows

        corner_rows = []
        for i, _k, j, s in res["incidences"]:
            ex, ey = fr[geo.cls[j]][s % 2]
            corner_rows.append({2 * i: ex, 2 * i + 1: ey, 2 * j: -ex, 2 * j + 1: -ey})
        cw_rows = wall_rows([(i, w) for i, _k, w in res["walls"]["corner_incidences"]])
        sym_rows = []
        if sigma is not None:
            for i, j in enumerate(sigma):
                sym_rows.append({2 * j: 1, 2 * i + 1: 1, 2 * n: -1})
                sym_rows.append({2 * j + 1: 1, 2 * i: -1})
        a_rows = axis_rows(single) + wall_rows(res["walls"]["touching"])
        b_rows = a_rows + axis_rows(double)
        c_rows = corner_rows + cw_rows
        rec = {"p": p, "root": r}
        for name, rows in (("A_single_axis_and_walls", a_rows), ("B_with_two_axis_pairs", b_rows), ("C_corner_incidences", c_rows)):
            rec[name] = {"equations": len(rows), "rank": rank_mod_p(rows, p)}
            if sigma is not None:
                rec[name]["rank_with_quarter_turn"] = rank_mod_p(rows + sym_rows, p)
        if sigma is not None:
            rec["quarter_turn_alone"] = {"equations": len(sym_rows), "rank": rank_mod_p(sym_rows, p)}
        out["primes"].append(rec)
    return out


def side_claims(nf, geo, res, doc):
    cls_count = {}
    for c in geo.cls:
        cls_count[c] = cls_count.get(c, 0) + 1
    labels = []
    for k, u in enumerate(geo.us):
        lab = "0" if u == nf.zero else ("t" if u == nf.t else "other")
        labels.append({"u": lab, "squares": cls_count[k]})
    maxden = 1
    for sq in doc["squares"]:
        for s in sq["x"] + sq["y"]:
            maxden = max(maxden, Fraction(s).denominator)
    contact = set()
    for i, j in res["pairs"]["touching"]:
        contact.add(i)
        contact.add(j)
    wallc = {i for i, _ in res["walls"]["touching"]}
    deg = {}
    for i, j in res["pairs"]["touching"]:
        deg[i] = deg.get(i, 0) + 1
        deg[j] = deg.get(j, 0) + 1
    for i, _ in res["walls"]["touching"]:
        deg[i] = deg.get(i, 0) + 1
    hist = {}
    for i in range(geo.n):
        hist[deg.get(i, 0)] = hist.get(deg.get(i, 0), 0) + 1
    return {
        "orientation_classes": labels,
        "max_coordinate_denominator": maxden,
        "squares_without_any_contact": sorted(set(range(geo.n)) - contact - wallc),
        "contact_degree_histogram": {str(k): hist[k] for k in sorted(hist)},
        "file_pins": doc.get("pins"),
        "file_stats": doc.get("stats"),
        "file_stationary": doc.get("stationary"),
    }


def feasibility_summary(res):
    w = res["walls"]
    per_pair = {}
    for i, _k, j, _s in res["incidences"]:
        key = (min(i, j), max(i, j))
        per_pair[key] = per_pair.get(key, 0) + 1
    hist = {}
    for v in per_pair.values():
        hist[v] = hist.get(v, 0) + 1
    return {
        "valid": res["valid"],
        "walls": {
            "conditions": 4 * (len(w["touching"]) + w["strict"] + len(w["failing"])) // 4,
            "touching": len(w["touching"]),
            "strict": w["strict"],
            "failing": w["failing"],
            "corner_on_wall_incidences": len(w["corner_incidences"]),
        },
        "pairs": {
            "total": res["pairs"]["strict"] + len(res["pairs"]["touching"]) + len(res["pairs"]["overlap"]),
            "strict": res["pairs"]["strict"],
            "touching": len(res["pairs"]["touching"]),
            "overlap": res["pairs"]["overlap"],
        },
        "corner_on_side_incidences": len(res["incidences"]),
        "corner_incidences_per_touching_pair_histogram": {str(k): hist[k] for k in sorted(hist)},
        "touching_pairs_without_corner_incidence": len(res["pairs"]["touching"]) - len(per_pair),
        "corners_strictly_inside": res["corners_strictly_inside"],
    }


def compare_with_file(doc, res, sigma, geo):
    """After the decisions: the file's own lists against what was found."""
    out = {}
    eq = doc.get("equations", [])
    out["file_equations"] = {"C": sum(1 for e in eq if e[0] == "C"), "W": sum(1 for e in eq if e[0] == "W")}
    file_pairs = {(min(e[1], e[3]), max(e[1], e[3])) for e in eq if e[0] == "C"}
    mine = set(res["pairs"]["touching"])
    out["file_C_pairs"] = len(file_pairs)
    out["file_C_pairs_not_touching_here"] = sorted(file_pairs - mine)[:20]
    out["touching_here_not_in_file_C"] = len(mine - file_pairs)
    file_w = {(e[1], e[3]) for e in eq if e[0] == "W"}
    mine_w = set(res["walls"]["touching"])
    out["file_W_square_walls"] = len(file_w)
    out["file_W_not_touching_here"] = sorted(file_w - mine_w)[:20]
    out["wall_touching_here_not_in_file_W"] = sorted(mine_w - file_w)[:20]
    sym = doc.get("symmetry", {})
    out["sigma_equals_file_sigma"] = sigma is not None and sym.get("sigma") == sigma
    out["file_classes"] = doc.get("classes")
    return out


def main():
    path, outpath = sys.argv[1], sys.argv[2]
    t0 = time.process_time()
    raw = open(path, "rb").read()
    doc = json.loads(raw)
    nf, squares, side, meta = X.load_subject(doc)
    report = {"lane": "r1194", "subject_sha256": hashlib.sha256(raw).hexdigest(), "n": len(squares)}
    alg, emb = algebra(nf, meta, side)
    report["a_field_and_side"] = alg
    report["a_galois_f"] = galois_report(nf.f_int)
    report["a_galois_p"] = galois_report(meta["p"])
    geo = X.Geometry(nf, emb, squares, side)
    try:
        res = geo.decide()
        report["b_feasibility"] = feasibility_summary(res)
        sigma, sym = X.quarter_turn_permutation(nf, geo)
        if sigma is not None:
            sym = {k: v for k, v in sym.items() if k != "cycles"}
        report["c_symmetry"] = {"symmetric": sigma is not None, **sym}
        report["e_side_claims"] = side_claims(nf, geo, res, doc)
        report["e_subfield_degrees"] = subfields(nf, geo)
        report["e_determinacy"] = determinacy(nf, geo, res, sigma)
        report["file_comparison"] = compare_with_file(doc, res, sigma, geo)
        report["touching_pairs"] = res["pairs"]["touching"]
        report["wall_touching"] = res["walls"]["touching"]
        report["sigma"] = sigma
        verdict = "VALID" if res["valid"] else "REFUSED"
    except X.Undecided as exc:
        verdict = "UNDECIDED"
        report["undecided"] = str(exc)
    report["verdict_feasibility"] = verdict
    report["issue_claims"] = ISSUE
    report["sign_calls"] = emb.sign_calls
    report["deepest_precision_bits"] = emb.deepest
    report["cpu_seconds"] = round(time.process_time() - t0, 2)
    with open(outpath, "w") as fh:
        json.dump(report, fh, indent=1, default=str)
        fh.write("\n")
    b = report.get("b_feasibility", {})
    print(
        "%s  n=%d  walls touching/strict %s/%s  pairs touching/strict/overlap %s/%s/%s  corner incidences %s  symmetric %s %s  cpu %.1fs"
        % (
            verdict,
            report["n"],
            b.get("walls", {}).get("touching"),
            b.get("walls", {}).get("strict"),
            b.get("pairs", {}).get("touching"),
            b.get("pairs", {}).get("strict"),
            len(b.get("pairs", {}).get("overlap", [])),
            b.get("corner_on_side_incidences"),
            report.get("c_symmetry", {}).get("symmetric"),
            report.get("c_symmetry", {}).get("cycle_lengths"),
            report["cpu_seconds"],
        )
    )


if __name__ == "__main__":
    main()
