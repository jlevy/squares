"""Lane r1194: self-tests on synthetic inputs (controls K0a to K0d of controls-plan.json).

    python3 -I r1194_selftest.py WORKDIR OUT.json

The synthetic field is Q[t]/(t^2 + 2t - 1), t = sqrt(2) - 1 = tan(pi/8), so a square with
half-angle tangent t is tilted by 45 degrees and has half-extent H = sqrt(2)/2 = (t + 1)/2.
"""

from __future__ import annotations

import json
import os
import sys
from fractions import Fraction

# run with -I: the directory of this file is not on the path by default
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import r1194_check as C
import r1194_exact as X
import r1194_identity as I

TESTS = []


def test(name, ok, detail=None):
    TESTS.append({"name": name, "pass": bool(ok), "detail": detail})


def field2():
    nf = X.NumberField([-1, 2, 1])
    emb = X.Embedding(nf, Fraction(41, 100), Fraction(42, 100))
    return nf, emb


def packing0(nf):
    """Two diamonds corner to corner on the floor, a square resting in their notch, a
    square on top of it touching the ceiling."""
    h = nf.scale(nf.add(nf.t, nf.one), Fraction(1, 2))
    z, t = nf.zero, nf.t
    r = nf.rat
    squares = [
        (h, h, t),
        (nf.scale(h, 3), h, t),
        (nf.scale(h, 2), nf.add(h, r(1)), z),
        (nf.scale(h, 2), nf.add(h, r(2)), z),
    ]
    side = nf.add(h, r(Fraction(5, 2)))
    return squares, side


def packing1(nf):
    """A centre square and four diamonds, corner to side midpoint: four-fold symmetric."""
    h = nf.scale(nf.add(nf.t, nf.one), Fraction(1, 2))
    side = nf.add(nf.one, nf.scale(h, 4))
    c = nf.scale(side, Fraction(1, 2))
    off = nf.add(nf.half, h)
    squares = [
        (c, c, nf.zero),
        (nf.add(c, off), c, nf.t),
        (c, nf.add(c, off), nf.t),
        (nf.sub(c, off), c, nf.t),
        (c, nf.sub(c, off), nf.t),
    ]
    return squares, side


def run(nf, emb, squares, side):
    geo = X.Geometry(nf, emb, squares, side)
    res = geo.decide()
    sigma, sym = X.quarter_turn_permutation(nf, geo)
    return geo, res, sigma, sym


def algebra_tests():
    ok, rec = X.irreducible_by_patterns([2, 0, 0, 0, 3, 0, 0, 0, 1])  # (x^4+1)(x^4+2)
    test("K0c reducible (x^4+1)(x^4+2) not reported irreducible", not ok, rec)
    ok, rec = X.irreducible_by_patterns([16, 0, -32, 0, 24, 0, -8, 0, 1])  # (x^2-2)^4
    test("K0c (x^2-2)^4 not reported irreducible", not ok, rec)
    ok, rec = X.irreducible_by_patterns([-16, 0, 0, 0, 0, 0, 0, 0, 1])  # x^8-16
    test("K0c x^8-16 not reported irreducible", not ok, rec)
    ok, rec = X.irreducible_by_patterns([1, 1, 1, 1, 1])  # 5th cyclotomic
    test("cyclotomic Phi_5 reported irreducible", ok, rec)
    ok, rec = X.irreducible_by_patterns([-1, -1, 0, 0, 0, 0, 0, 0, 1])  # x^8 - x - 1, Galois S_8
    test("x^8 - x - 1 reported irreducible", ok, rec)
    ok, rec = X.irreducible_by_patterns([1, 0, 0, 0, 1])  # x^4+1: irreducible, reducible mod every p
    test("x^4 + 1: the pattern method does not decide (honest failure)", not ok, rec)
    test("factor degrees of x^2+1 mod 5 are [1,1]", X.factor_degrees_mod([1, 0, 1], 5) == [1, 1])
    test("factor degrees of x^2+1 mod 7 are [2]", X.factor_degrees_mod([1, 0, 1], 7) == [2])
    test("factor degrees refuse a non-squarefree reduction", X.factor_degrees_mod([1, 2, 1], 7) is None)
    test("x^5-x-1 mod 2 has degrees [2,3]", X.factor_degrees_mod([-1, -1, 0, 0, 0, 1], 2) == [2, 3])
    # Sturm
    ch = X.sturm_chain([-6, 11, -6, 1])  # (x-1)(x-2)(x-3)
    test("Sturm: three real roots", X.count_real_roots(ch) == 3)
    test("Sturm: one root in (3/2, 5/2]", X.count_roots(ch, Fraction(3, 2), Fraction(5, 2)) == 1)
    test("Sturm: isolation gives three intervals", len(X.isolate_real_roots([-6, 11, -6, 1])) == 3)
    ch = X.sturm_chain([1, 0, 1])
    test("Sturm: x^2+1 has no real root", X.count_real_roots(ch) == 0)
    try:
        X.sturm_chain([1, -2, 1])
        test("Sturm refuses a double root", False)
    except ValueError:
        test("Sturm refuses a double root", True)
    ch = X.sturm_chain([-2, 0, 0, 0, 0, 1])
    test("Sturm: x^5-2 has one real root", X.count_real_roots(ch) == 1)
    # resultant, discriminant
    test("disc(x^2+bx+c) = b^2-4c", X.discriminant([3, 5, 1]) == 13)
    test("disc(x^3-2) = -108", X.discriminant([-2, 0, 0, 1]) == -108)
    test("is_square_rational", X.is_square_rational(Fraction(49, 4)) and not X.is_square_rational(Fraction(50, 4)))
    # field arithmetic
    nf, emb = field2()
    root2 = nf.add(nf.t, nf.one)
    test("(t+1)^2 = 2 in K", nf.mul(root2, root2) == nf.rat(2))
    test("inverse of sqrt 2", nf.mul(nf.inv(root2), root2) == nf.one)
    test("charpoly of sqrt 2 is x^2 - 2", nf.charpoly(root2) == [-2, 0, 1])
    test("charpoly of a rational is (x-3)^2", nf.charpoly(nf.rat(3)) == [9, -6, 1])
    test("power rank: sqrt 2 has degree 2, 3 has degree 1", nf.power_rank(root2) == 2 and nf.power_rank(nf.rat(3)) == 1)
    unreduced = nf.elem([-1, 2, 1, 0, 0])  # f itself
    test("K0c zero written unreduced has sign 0", emb.sign(unreduced) == 0)
    tiny = nf.add(nf.rat(Fraction(1, 10**60)), nf.elem([-3, 6, 3]))
    test("K0c a nonzero element of size 1e-60 is positive", emb.sign(tiny) == 1)
    test("K0c and its negative is negative", emb.sign(nf.neg(tiny)) == -1)
    test("sign of sqrt 2 - 1.41421356 is positive", emb.sign(nf.sub(root2, nf.rat(Fraction(141421356, 10**8)))) == 1)
    test("sign of sqrt 2 - 1.41421357 is negative", emb.sign(nf.sub(root2, nf.rat(Fraction(141421357, 10**8)))) == -1)
    lo, hi = emb.enclosure(root2, 256)
    test("enclosure of sqrt 2 squares around 2", lo * lo < 2 < hi * hi and hi - lo < Fraction(1, 2**240))
    test("decimal truncation of sqrt 2", X.decimal_trunc(lo, hi, 20) == "1.41421356237309504880")
    al, ah = C.atan_enclosure(*emb.enclosure(nf.t, 256))
    pl, ph = C.pi_enclosure()
    test("pi enclosure", X.decimal_trunc(pl, ph, 30) == "3.141592653589793238462643383279")
    test("8 arctan(sqrt 2 - 1) = pi", 8 * al < ph and pl < 8 * ah and 8 * (ah - al) < Fraction(1, 10**60))
    test("matches_decimal: rounding and truncation", C.matches_decimal(lo, hi, "1.4142")["is_truncation"] and C.matches_decimal(lo, hi, "1.41421356237310")["is_rounding"] and not C.matches_decimal(lo, hi, "1.41421356237310")["is_truncation"])
    test("rank mod p", C.rank_mod_p([{0: 1, 1: 2}, {0: 2, 1: 4}, {1: 5, 2: 1}], 101) == 2)


def geometry_tests(workdir):
    nf, emb = field2()
    squares, side = packing0(nf)
    geo, res, sigma, sym = run(nf, emb, squares, side)
    summ = C.feasibility_summary(res)
    test("K0a packing0 is VALID", res["valid"], summ)
    test("K0a walls: 4 touching, 12 strict", summ["walls"]["touching"] == 4 and summ["walls"]["strict"] == 12)
    test("K0a wall contacts are the expected ones", sorted(res["walls"]["touching"]) == [(0, "B"), (0, "L"), (1, "B"), (3, "T")])
    test("K0a pairs: 4 touching, 2 strict", summ["pairs"]["touching"] == 4 and summ["pairs"]["strict"] == 2)
    test("K0a touching pairs are the expected ones", sorted(res["pairs"]["touching"]) == [(0, 1), (0, 2), (1, 2), (2, 3)])
    test("K0a 14 corner-on-side incidences, 5 corner-on-wall", summ["corner_on_side_incidences"] == 14 and summ["walls"]["corner_on_wall_incidences"] == 5, summ)
    test("K0a no corner strictly inside another square", not res["corners_strictly_inside"])
    test("K0a packing0 is not four-fold symmetric", sigma is None, sym)
    det = C.determinacy(nf, geo, res, None, n_primes=2, start=101)
    test("determinacy runs at two primes with a root of f", len(det["primes"]) == 2, det)
    # the notch square has one contact axis with each diamond; the diamonds touch corner to corner
    test("determinacy: 3 one-axis pairs and 1 two-axis pair", det["touching_pairs_one_axis"] == 3 and det["touching_pairs_two_axes"] == 1, det)

    eps = Fraction(1, 10**40)
    moved = list(squares)
    x, y, u = moved[2]
    moved[2] = (x, nf.sub(y, nf.rat(eps)), u)
    _, res2, _, _ = run(nf, emb, moved, side)
    test("K0b square moved 1e-40 into its neighbours is refused", not res2["valid"] and (0, 2) in res2["pairs"]["overlap"] and (1, 2) in res2["pairs"]["overlap"], res2["pairs"]["overlap"])
    test("K0b and a corner is then strictly inside", len(res2["corners_strictly_inside"]) >= 2)
    _, res3, _, _ = run(nf, emb, squares, nf.sub(side, nf.rat(eps)))
    test("K0b side lowered by 1e-40 is refused at the ceiling", not res3["valid"] and res3["walls"]["failing"] == [(3, "T")], res3["walls"]["failing"])
    _, res4, _, _ = run(nf, emb, squares + [squares[3]], side)
    test("K0b a duplicated square is refused", not res4["valid"] and (3, 4) in res4["pairs"]["overlap"])
    other = X.Embedding(nf, Fraction(-25, 10), Fraction(-24, 10))
    _, res5, _, _ = run(nf, other, squares, side)
    test("K0b the other real root is refused", not res5["valid"], C.feasibility_summary(res5))
    x, y, u = squares[2]
    up = list(squares)
    up[2] = (x, nf.add(y, nf.rat(eps)), u)
    _, res6, _, _ = run(nf, emb, up, side)
    test("a square moved 1e-40 into the square above is refused", not res6["valid"] and res6["pairs"]["overlap"] == [(2, 3)])
    wide = nf.add(side, nf.rat(eps))
    _, res7, _, _ = run(nf, emb, squares, wide)
    test("side raised by 1e-40 stays VALID with one wall contact fewer", res7["valid"] and len(res7["walls"]["touching"]) == 3)

    # symmetric packing
    sq1, side1 = packing1(nf)
    geo1, r1, sigma1, sym1 = run(nf, emb, sq1, side1)
    test("K0d packing1 is VALID", r1["valid"], C.feasibility_summary(r1))
    test("K0d packing1: 4 touching pairs, 6 strict, 4 wall contacts", len(r1["pairs"]["touching"]) == 4 and r1["pairs"]["strict"] == 6 and len(r1["walls"]["touching"]) == 4)
    test("K0d packing1 is SYMMETRIC with one orbit of four and one fixed square", sigma1 is not None and sym1["cycle_lengths"] == {1: 1, 4: 1} and sym1["fixed_at_centre"], sym1 if sigma1 is None else sym1["cycle_lengths"])
    test("K0d sigma is the expected permutation", sigma1 == [0, 2, 3, 4, 1], sigma1)
    det1 = C.determinacy(nf, geo1, r1, sigma1, n_primes=1, start=101)
    rec = det1["primes"][0]
    test("determinacy of packing1: rank 7 without (two chains of four equations share the side) and 10 of 11 with the quarter turn (the pinwheel slide is the one flat direction)", rec["A_single_axis_and_walls"]["rank_with_quarter_turn"] == 10 and rec["A_single_axis_and_walls"]["rank"] == 7, rec)
    mv = list(sq1)
    x, y, u = mv[1]
    mv[1] = (x, nf.add(y, nf.rat(eps)), u)
    _, _, s2, why = run(nf, emb, mv, side1)
    test("K0d one square moved by 1e-40: symmetry refused", s2 is None, why)
    ch = list(sq1)
    x, y, u = ch[1]
    ch[1] = (x, y, nf.zero)
    _, _, s3, why = run(nf, emb, ch, side1)
    test("K0d one orientation changed: symmetry refused", s3 is None and why["reason"] == "image orientation differs", why)
    _, _, s4, why = run(nf, emb, sq1[:-1], side1)
    test("K0d one square removed: symmetry refused", s4 is None, why)
    neg = [(x, y, nf.neg(u)) for x, y, u in sq1]
    _, r5, s5, _ = run(nf, emb, neg, side1)
    test("diamonds at -45 degrees are the same squares: VALID and SYMMETRIC", r5["valid"] and s5 is not None)

    # identity against rational approximations of packing0
    os.makedirs(workdir, exist_ok=True)
    geo0 = X.Geometry(nf, emb, squares, side)
    r0 = geo0.decide(with_incidences=False)
    q = 10**30

    def rnd(e):
        lo, _ = emb.enclosure(e, 256)
        return Fraction(round(lo * q), q)

    pad = Fraction(10**20 + 1, 10**20)
    path = os.path.join(workdir, "synthetic.cert")
    with open(path, "w") as fh:
        fh.write("# synthetic\n%d %s\n" % (len(squares), rnd(side) * pad))
        for x, y, u in squares:
            fh.write("%s %s %s\n" % (rnd(x) * pad, rnd(y) * pad, rnd(u)))
    rec = I.compare(nf, emb, geo0, r0["pairs"]["touching"], r0["walls"]["touching"], emb.enclosure(side, 256), "synthetic", path)
    test("identity: bijection by index", rec["bijection"] and rec["matching_is_index_identity"], rec.get("board_symmetry"))
    test("identity: centres within 1e-15, none beyond", rec["centre_distance"]["beyond_1e-15_count"] == 0, rec["centre_distance"])
    test("identity: the four contacts and four wall contacts are shared", rec["contacts"]["shared"] == 4 and rec["contacts"]["only_exact_count"] == 0 and rec["contacts"]["only_rational_count"] == 0 and rec["walls"]["shared"] == 4, rec["contacts"])
    # the same certificate turned a quarter: the comparison must find the turn
    side_r, sq_r = I.read_cert(path)
    turned = I.d4(side_r, sq_r, 1, 0)
    path2 = os.path.join(workdir, "synthetic-turned.cert")
    with open(path2, "w") as fh:
        fh.write("%d %s\n" % (len(turned), side_r))
        for x, y, c, s in turned:
            # half-angle tangent of the turned frame: s / (1 + c)
            fh.write("%s %s %s\n" % (x, y, s / (1 + c)))
    rec2 = I.compare(nf, emb, geo0, r0["pairs"]["touching"], r0["walls"]["touching"], emb.enclosure(side, 256), "turned", path2)
    test("identity: a turned copy is matched through a board symmetry", rec2["bijection"] and rec2["board_symmetry"]["quarter_turns"] == 3 and rec2["contacts"]["shared"] == 4 and rec2["walls"]["shared"] == 4, rec2.get("board_symmetry"))
    test("decade", I.decade(Fraction(1, 1000)) == -3 and I.decade(Fraction(999, 10**6)) == -4 and I.decade(Fraction(15)) == 1)


def clip_area(a, b):
    """Area and vertex count of the intersection of two closed unit squares given as
    (x, y, cos, sin) in rationals, by Sutherland-Hodgman clipping: an independent route."""
    ax, ay, ac, as_ = a
    poly = [(ax + (sa * ac - sb * as_) / 2, ay + (sa * as_ + sb * ac) / 2) for sa, sb in X.CORNERS]
    bx, by, bc, bs = b
    half = Fraction(1, 2)
    for nx, ny in ((bc, bs), (-bs, bc), (-bc, -bs), (bs, -bc)):
        out = []
        for k in range(len(poly)):
            p, q = poly[k], poly[(k + 1) % len(poly)]
            dp = nx * (p[0] - bx) + ny * (p[1] - by) - half
            dq = nx * (q[0] - bx) + ny * (q[1] - by) - half
            if dp <= 0:
                out.append(p)
            if (dp < 0 < dq) or (dq < 0 < dp):
                lam = dp / (dp - dq)
                out.append((p[0] + lam * (q[0] - p[0]), p[1] + lam * (q[1] - p[1])))
        poly = out
        if not poly:
            return Fraction(0), 0
    area = sum(poly[k][0] * poly[(k + 1) % len(poly)][1] - poly[(k + 1) % len(poly)][0] * poly[k][1] for k in range(len(poly))) / 2
    return abs(area), len(poly)


def random_pairs_test():
    """K0e (added before the checker freeze): the separating-axis decision against exact
    polygon clipping on random rational pairs, many of them touching by construction."""
    import random

    rng = random.Random(1194)
    nf = X.NumberField([0, 1])  # K = Q, t = 0
    emb = X.Embedding(nf, Fraction(-1), Fraction(2))  # bisection never lands on the root 0
    tans = [Fraction(0), Fraction(1, 2), Fraction(-1, 3), Fraction(1, 5), Fraction(3, 4), Fraction(-2, 7), Fraction(1)]
    counts = {"strict": 0, "touching": 0, "overlap": 0}
    bad = []
    for trial in range(600):
        ua, ub = rng.choice(tans), rng.choice(tans)
        if trial % 3 == 0:
            ub = ua
        ax, ay = Fraction(rng.randint(0, 8), 4), Fraction(rng.randint(0, 8), 4)
        bx, by = ax + Fraction(rng.randint(-8, 8), 4), ay + Fraction(rng.randint(-8, 8), 4)

        def frame(u):
            return (1 - u * u) / (1 + u * u), 2 * u / (1 + u * u)

        ca, sa = frame(ua)
        cb, sb = frame(ub)
        if trial % 3 == 1:
            # slide b along a's first axis until the projections on it touch exactly
            hb = (abs(ca * cb + sa * sb) + abs(-ca * sb + sa * cb)) / 2
            cur = ca * (bx - ax) + sa * (by - ay)
            want = Fraction(1, 2) + hb
            bx, by = bx + (want - cur) * ca, by + (want - cur) * sa
        sq = [(nf.rat(ax), nf.rat(ay), nf.rat(ua)), (nf.rat(bx), nf.rat(by), nf.rat(ub))]
        geo = X.Geometry(nf, emb, sq, nf.rat(100))
        st, _ = geo.pair_status(0, 1)
        counts[st] += 1
        area, nv = clip_area((ax, ay, ca, sa), (bx, by, cb, sb))
        inc, inside = geo.incidences(0, 1)
        inc2, inside2 = geo.incidences(1, 0)
        ok = (st == "overlap") == (area > 0)
        if st == "strict":
            ok = ok and nv == 0 and not inc and not inc2
        if st == "touching":
            ok = ok and nv > 0 and area == 0 and (len(inc) + len(inc2)) > 0
        if st != "overlap":
            ok = ok and not inside and not inside2
        if not ok:
            bad.append((trial, st, str(area), nv))
    test("K0e separating axes agree with exact clipping on 600 random rational pairs", not bad, {"counts": counts, "bad": bad[:5]})
    test("K0e the random pairs include each kind", all(v >= 30 for v in counts.values()), counts)


def main():
    workdir, outpath = sys.argv[1], sys.argv[2]
    algebra_tests()
    geometry_tests(workdir)
    random_pairs_test()
    passed = sum(1 for t in TESTS if t["pass"])
    with open(outpath, "w") as fh:
        json.dump({"lane": "r1194", "passed": passed, "total": len(TESTS), "tests": TESTS}, fh, indent=1, default=str)
        fh.write("\n")
    for t in TESTS:
        if not t["pass"]:
            print("FAIL", t["name"], t["detail"])
    print("%d of %d self-tests pass" % (passed, len(TESTS)))
    sys.exit(0 if passed == len(TESTS) else 1)


if __name__ == "__main__":
    main()
