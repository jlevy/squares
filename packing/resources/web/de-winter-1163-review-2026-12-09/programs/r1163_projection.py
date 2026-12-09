"""Clean-room checks M5 and the sampled part of M6 for issue 1163 (lane r1163).

The source's two-angle projection P(t1, t2) is read as data.  "outer" is the half-angle
tangent the side depends on (146: t1, 293: t2); "inner" is the other one.

lift    (sampled) for small primes p and outer values a0 in F_p, every inner value b0 in
        F_p is tested: do the three reduced angular equations have a common zero
        (t3, t4) in F_p^2 above (a0, b0)?  Every such b0 must be a root of P(a0, .) mod p.
        Points where 1 + t^2 = 0 mod p for one of the four tangents are left out: the
        source divides such factors out of P, and they have no real zero.
euclid  (interval) at the isolated outer root, the remainder sequence of P and dP/d(inner)
        in the inner variable: every leading coefficient must exclude zero down to a
        linear remainder, whose root must be the stored inner value.  Then the inner
        half-angle tangent is a rational function of the outer one over Q, given that P
        and dP/d(inner) vanish at the point.
scan    (sampled) exact counts of real inner roots of P(a0, .) at rational a0 spread over
        an outer interval.  The count is the exact Descartes subdivision of the project's
        earlier clean-room review of issues 1128 and 1129 (its program is imported from
        the neighbouring packet; it is not the source's code).

--solve FILE replaces the reduced angular equations in "lift" by another list in the same
format (the rows the reviewer's own elimination left from a signed contact set).  Its
"divided_out" polynomials are the pivot factors that elimination divided out; points where
one of them vanishes are left out of "lift", since the rows are consequences of the
contacts only away from them.

Where the scan finds real inner roots, "real lifts" looks numerically (mpmath, 60 digits)
for real (t3, t4) above each of them: a polynomial in t3 alone gives the candidates for
t3, the lowest-degree remaining polynomial gives t4, and the largest remaining residual
is reported.

Usage:
  r1163_projection.py --projection P.json --reduced reduced.json --outer t1|t2
        --angle-coeffs FILE --out OUT.json --scan-lo 3/16 [--scan-points 200]
"""

from __future__ import annotations

import argparse
import json
import math
import random
import sys
import time
from fractions import Fraction
from pathlib import Path

import mpmath
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "de-winter-1128-1129-review-2026-12-06" / "programs"))
import verify_polys_galois_roots as earlier  # noqa: E402
import r1163_modp as modp  # noqa: E402
import r1163_poly as rp  # noqa: E402

iv = mpmath.iv


def load_projection(path: str, outer_is_first: bool) -> dict[int, dict[int, int]]:
    """P as {inner exponent: {outer exponent: coefficient}}."""
    out: dict[int, dict[int, int]] = {}
    for (e1, e2), c in json.loads(Path(path).read_text()):
        eo, ei = (e1, e2) if outer_is_first else (e2, e1)
        out.setdefault(ei, {})[eo] = int(c)
    return out


def specialise(p: dict[int, dict[int, int]], a0: Fraction) -> list[Fraction]:
    deg = max(p)
    powers = [Fraction(1)]
    top = max(max(row) for row in p.values())
    for _ in range(top):
        powers.append(powers[-1] * a0)
    return [sum((c * powers[e] for e, c in p.get(k, {}).items()), Fraction(0)) for k in range(deg + 1)]


def real_root_count(coeffs: list[Fraction]) -> int:
    while coeffs and coeffs[-1] == 0:
        coeffs = coeffs[:-1]
    den = math.lcm(*[c.denominator for c in coeffs])
    return len(earlier.isolate_all_real_roots_descartes([int(c * den) for c in coeffs]))


def real_lifts(src: dict, outer: str, a0: Fraction, coeffs: list[Fraction]) -> list[dict]:
    """Numerical search for real (t3, t4) above each real inner root at outer = a0."""
    mp = mpmath.mp
    mp.dps = 60
    names = src["names"]
    inner = "t2" if outer == "t1" else "t1"
    roots = mpmath.polyroots([mpmath.mpf(c.numerator) / c.denominator for c in reversed(coeffs)], maxsteps=5000, extraprec=4000)
    out = []
    for z in roots:
        if abs(mpmath.im(z)) > mpmath.mpf(10) ** -25:
            continue
        val = {outer: mpmath.mpf(a0.numerator) / a0.denominator, inner: mpmath.re(z)}
        if "S" in names:
            lin = next(q for q in src["polynomials"] if all(names[v] in ("S", outer) for mono, _ in q for v, _e in mono))
            num = den = mpmath.mpf(0)
            for mono, coef in lin:
                c = mpmath.mpf(Fraction(coef).numerator) / Fraction(coef).denominator
                es = 0
                for var, exp in mono:
                    if names[var] == "S":
                        es = exp
                    else:
                        c *= val[outer] ** exp
                if es:
                    den += c
                else:
                    num += c
            val["S"] = -num / den
        tabs = []
        for q in src["polynomials"]:
            tab: dict[tuple[int, int], object] = {}
            for mono, coef in q:
                c = mpmath.mpf(Fraction(coef).numerator) / Fraction(coef).denominator
                e3 = e4 = 0
                for var, exp in mono:
                    nm = names[var]
                    if nm == "t3":
                        e3 = exp
                    elif nm == "t4":
                        e4 = exp
                    else:
                        c *= val[nm] ** exp
                tab[(e3, e4)] = tab.get((e3, e4), 0) + c
            if any(e3 or e4 for e3, e4 in tab):
                tabs.append(tab)

        def uni(tab, var: int, other=None):
            deg = max(k[var] for k in tab)
            u = [mpmath.mpf(0)] * (deg + 1)
            for k, c in tab.items():
                u[k[var]] += c * (other ** k[1 - var] if other is not None else 1)
            while len(u) > 1 and abs(u[-1]) < mpmath.mpf(10) ** -40 * max(abs(x) for x in u):
                u.pop()
            return u

        def real_roots(u):
            if len(u) < 2:
                return []
            return [mpmath.re(r) for r in mpmath.polyroots(list(reversed(u)), maxsteps=2000, extraprec=1000) if abs(mpmath.im(r)) < mpmath.mpf(10) ** -25]

        only3 = [t for t in tabs if all(e4 == 0 for _, e4 in t)]
        item = {"inner_root": mpmath.nstr(val[inner], 12)}
        if not only3:
            item["outcome"] = "not examined: no polynomial in t3 alone"
            out.append(item)
            continue
        c3 = real_roots(uni(only3[0], 0))
        if not c3:
            item["outcome"] = "no real t3"
            out.append(item)
            continue
        best = None
        for t3 in c3:
            rest = [uni(t, 1, t3) for t in tabs if t is not only3[0]]
            rest = [u for u in rest if len(u) > 1]
            if not rest:
                continue
            rest.sort(key=len)
            for t4 in real_roots(rest[0]):
                scale = [max(abs(x) for x in u) for u in rest[1:]]
                resid = max((abs(sum(x * t4**k for k, x in enumerate(u))) / sc for u, sc in zip(rest[1:], scale)), default=mpmath.mpf(0))
                cand = (resid, t3, t4)
                if best is None or cand[0] < best[0]:
                    best = cand
        if best is None:
            item["outcome"] = "no real t4"
        else:
            item["outcome"] = "real t3 and t4, smallest relative residual of the remaining equations"
            item["residual"] = mpmath.nstr(best[0], 5)
            item["t3_t4"] = [mpmath.nstr(best[1], 10), mpmath.nstr(best[2], 10)]
            item["common_zero"] = bool(best[0] < mpmath.mpf(10) ** -20)
            item["all_tangents_in_0_1"] = all(0 <= v <= 1 for v in (val[outer], val[inner], best[1], best[2]))
        out.append(item)
    return out


def scan(p, lo: Fraction, hi: Fraction, points: int, src: dict | None = None, outer: str = "") -> dict:
    counts: dict[int, int] = {}
    nonzero: list = []
    outcomes: dict[str, int] = {}
    smallest = None
    found: list = []
    tally = {"real common zeros": 0, "of which all four tangents in [0, 1]": 0}
    for k in range(1, points + 1):
        a0 = lo + (hi - lo) * Fraction(k, points + 1)
        a0 = Fraction(round(a0 * 2**40), 2**40)
        coeffs = specialise(p, a0)
        c = real_root_count(coeffs)
        counts[c] = counts.get(c, 0) + 1
        if c:
            nonzero.append([float(a0), c])
            if src is not None:
                items = real_lifts(src, outer, a0, coeffs)
                if len(items) != c:
                    outcomes["numerical root count differs from the exact count"] = outcomes.get("numerical root count differs from the exact count", 0) + 1
                for it in items:
                    outcomes[it["outcome"]] = outcomes.get(it["outcome"], 0) + 1
                    if "residual" in it:
                        r = float(it["residual"])
                        smallest = r if smallest is None else min(smallest, r)
                        if it["common_zero"]:
                            tally["real common zeros"] += 1
                            tally["of which all four tangents in [0, 1]"] += it["all_tangents_in_0_1"]
                            if it["all_tangents_in_0_1"] or len(found) < 6:
                                found.append({"outer": float(a0), **it})
    extra = {}
    if src is not None:
        extra = {"real_lift_outcomes": outcomes, "smallest_residual": smallest, **tally, "examples": found[:12]}
    return {**extra, "interval": [f"{float(lo):.18f}", f"{float(hi):.18f}"], "points": points, "real_inner_root_counts": counts, "abscissae_with_real_roots": nonzero[:40]}


def euclid(p, outer_root: Fraction, stored_inner: str, shift: Fraction = Fraction(0)) -> dict:
    iv.prec = 30000
    a = iv.mpf(outer_root.numerator) / iv.mpf(outer_root.denominator)
    a = a + iv.mpf([-1, 1]) / iv.mpf(10**rp.TIGHT_DIGITS) + iv.mpf(shift.numerator) / iv.mpf(shift.denominator)
    deg = max(p)
    top = max(max(row) for row in p.values())
    powers = [iv.mpf(1)]
    for _ in range(top):
        powers.append(powers[-1] * a)
    f = [sum((c * powers[e] for e, c in p.get(k, {}).items()), iv.mpf(0)) for k in range(deg + 1)]
    g = [k * f[k] for k in range(1, deg + 1)]
    pivots_ok = True
    steps = 0
    while len(g) > 2:
        lead = g[-1]
        if not (lead > 0 or lead < 0):
            pivots_ok = False
            break
        r = list(f)
        while len(r) >= len(g):
            q = r[-1] / lead
            off = len(r) - len(g)
            for k in range(len(g) - 1):
                r[off + k] = r[off + k] - q * g[k]
            r.pop()
        f, g = g, r
        steps += 1
    res = {"steps": steps, "final_remainder_degree": len(g) - 1, "all_pivots_exclude_zero": pivots_ok}
    if pivots_ok and len(g) == 2 and (g[1] > 0 or g[1] < 0):
        root = -g[0] / g[1]
        fr = Fraction(stored_inner)
        st = iv.mpf(fr.numerator) / iv.mpf(fr.denominator)
        res["linear_remainder_leading_coefficient_excludes_zero"] = True
        res["linear_root_minus_stored_inner_abs"] = mpmath.nstr(mpmath.mpf(abs(root - st).b), 5)
        res["linear_root_within_1e-100_of_stored_inner"] = bool(abs(root - st) < iv.mpf(10) ** -100)
        res["linear_root_enclosure_width"] = mpmath.nstr(mpmath.mpf((root.b - root.a).b), 5)
    return res


def lift_check(p, red: dict, outer: str, primes: list[int], trials: int) -> dict:
    names = red["names"]
    inner = "t2" if outer == "t1" else "t1"
    polys = [q for q in red["polynomials"] if any(names[v] in ("t3", "t4") for mono, _ in q for v, _e in mono)]
    excluded = red.get("divided_out", [])

    def nonzero_factors(point: dict, prime: int) -> bool:
        for q in excluded:
            tot = 0
            for mono, coef in q:
                fr = Fraction(coef)
                c = fr.numerator * pow(fr.denominator, -1, prime) % prime
                for var, exp in mono:
                    c = c * pow(point[names[var]], exp, prime) % prime
                tot = (tot + c) % prime
            if tot == 0:
                return False
        return True
    rnd = random.Random(1163)
    rows = []
    violations = 0
    for prime in primes:
        for _ in range(trials):
            a0 = rnd.randrange(2, prime - 1)
            while (1 + a0 * a0) % prime == 0:
                a0 = rnd.randrange(2, prime - 1)
            pvals = np.zeros(prime, dtype=np.int64)
            bs = np.arange(prime, dtype=np.int64)
            for ei, row in p.items():
                c = sum(cc % prime * pow(a0, eo, prime) for eo, cc in row.items()) % prime
                pvals = (pvals + c * np.array([pow(int(b), ei, prime) for b in bs], dtype=np.int64)) % prime
            proots = {int(b) for b in bs[pvals == 0]}
            sval = None
            if "S" in names:  # the side from the one polynomial that is linear in it
                lin = next(q for q in red["polynomials"] if all(names[v] in ("S", outer) for mono, _ in q for v, _e in mono))
                num = den = 0
                for mono, coef in lin:
                    fr = Fraction(coef)
                    c = fr.numerator * pow(fr.denominator, -1, prime) % prime
                    es = 0
                    for var, exp in mono:
                        if names[var] == "S":
                            es = exp
                        else:
                            c = c * pow(a0, exp, prime) % prime
                    if es:
                        den = (den + c) % prime
                    else:
                        num = (num + c) % prime
                if den == 0:
                    continue
                sval = -num * pow(den, -1, prime) % prime
            lifts = set()
            for b0 in range(prime):
                if (1 + b0 * b0) % prime == 0:
                    continue
                val = {outer: a0, inner: b0, "S": sval}
                # each polynomial as a table over (t3, t4)
                tabs = []
                for terms in polys:
                    tab: dict[tuple[int, int], int] = {}
                    for mono, coef in terms:
                        fr = Fraction(coef)
                        c = fr.numerator * pow(fr.denominator, -1, prime) % prime
                        e3 = e4 = 0
                        for var, exp in mono:
                            nm = names[var]
                            if nm == "t3":
                                e3 = exp
                            elif nm == "t4":
                                e4 = exp
                            else:
                                c = c * pow(val[nm], exp, prime) % prime
                        tab[(e3, e4)] = (tab.get((e3, e4), 0) + c) % prime
                    tabs.append(tab)
                found = False
                for t3 in range(prime):
                    if (1 + t3 * t3) % prime == 0:
                        continue
                    gcd = None
                    dead = False
                    for tab in tabs:
                        d4 = max(e4 for _, e4 in tab)
                        u = [0] * (d4 + 1)
                        for (e3, e4), c in tab.items():
                            u[e4] = (u[e4] + c * pow(t3, e3, prime)) % prime
                        arr = modp.trim(np.array(u, dtype=np.int64))
                        if len(arr) == 0:
                            continue  # vanishes identically at this t3
                        if len(arr) == 1:
                            dead = True
                            break
                        gcd = arr if gcd is None else modp.polygcd(gcd, arr, prime)
                        if len(gcd) == 1:
                            dead = True
                            break
                    if dead or gcd is None:
                        continue
                    if any(
                        (1 + t4 * t4) % prime
                        and int(sum(int(cc) * pow(t4, k, prime) for k, cc in enumerate(gcd)) % prime) == 0
                        and nonzero_factors({outer: a0, inner: b0, "t3": t3, "t4": t4}, prime)
                        for t4 in range(prime)
                    ):
                        found = True
                        break
                if found:
                    lifts.add(b0)
            bad = sorted(lifts - proots)
            violations += len(bad)
            rows.append({"p": prime, "outer": a0, "roots_of_P": len(proots), "inner_values_with_a_lift": len(lifts), "lifts_that_are_not_roots": bad})
    return {"trials": rows, "violations": violations, "total_lifts": sum(r["inner_values_with_a_lift"] for r in rows)}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--projection", required=True)
    ap.add_argument("--reduced", required=True)
    ap.add_argument("--outer", required=True, choices=["t1", "t2"])
    ap.add_argument("--angle-coeffs", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--scan-lo", default="3/16")
    ap.add_argument("--scan-points", type=int, default=200)
    ap.add_argument("--primes", default="53,59,61,67")
    ap.add_argument("--trials", type=int, default=3)
    ap.add_argument("--skip", default="")
    ap.add_argument("--solve", help="another polynomial list for the lift check, reduced.json format")
    a = ap.parse_args()
    t0 = time.time()
    red = json.loads(Path(a.reduced).read_text())
    p = load_projection(a.projection, a.outer == "t1")
    inner = "t2" if a.outer == "t1" else "t1"
    stored_outer = red["values"][red["names"].index(a.outer)]
    stored_inner = red["values"][red["names"].index(inner)]
    f = rp.load_coeffs(a.angle_coeffs)
    _, root = rp.root_check(f, stored_outer[:100], None, None)
    rec: dict = {"outer": a.outer, "inner": inner, "projection_terms": sum(len(r) for r in p.values()), "degree_inner": max(p), "degree_outer": max(max(r) for r in p.values())}
    skip = set(a.skip.split(","))
    if "euclid" not in skip:
        rec["euclid_at_root"] = euclid(p, root, stored_inner)
        rec["euclid_control_root_plus_1e-30"] = euclid(p, root, stored_inner, Fraction(1, 10**30))
        rec["seconds_euclid"] = round(time.time() - t0, 1)
    if "scan" not in skip:
        t1 = time.time()
        src = json.loads(Path(a.solve).read_text()) if a.solve else red
        rec["scan_below_root"] = scan(p, Fraction(a.scan_lo), root - Fraction(1, 10**6), a.scan_points, src, a.outer)
        rec["scan_control_across_root"] = scan(p, root - Fraction(1, 10**3), root + Fraction(1, 10**3), 8, src, a.outer)
        rec["seconds_scan"] = round(time.time() - t1, 1)
    if "lift" not in skip:
        t1 = time.time()
        src = json.loads(Path(a.solve).read_text()) if a.solve else red
        rec["lift_polynomials"] = Path(a.solve).name if a.solve else "reduced.json"
        rec["lift"] = lift_check(p, src, a.outer, [int(s) for s in a.primes.split(",")], a.trials)
        rec["seconds_lift"] = round(time.time() - t1, 1)
    rec["seconds"] = round(time.time() - t0, 1)
    Path(a.out).write_text(json.dumps(rec, indent=1) + "\n")
    print(json.dumps(rec, indent=1))


if __name__ == "__main__":
    main()
