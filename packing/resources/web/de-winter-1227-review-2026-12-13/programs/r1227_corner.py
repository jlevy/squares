"""Lane r1227: numeric premises of the corner argument (assignment 26), clean room.

Decides two things and nothing more (it does not decide the corner closure):

1. The numeric inequalities that `corner/Proof.md` and pages 12-14 of the PDF state,
   each in exact rationals, with square roots, sines, cosines and arctangents replaced by
   rigorous rational bounds (integer square roots; alternating Taylor partial sums).
2. The untransposed table of upper bounds for Y and for the absolute slope a of tiles
   2, 7, 9, 14, 19 against an enclosure (arms (2, 7) with Y = 2.5 - y and (19, 14, 9)
   with Y = y - 1.5), and the bound Y_2 > -0.016.  The transposed version needs the
   source's relabelling, which this lane has not read; it is not checked.

Usage: python3 -I r1227_corner.py ENCLOSURE OUT.json
"""

from __future__ import annotations

import json
import math
import os
import sys
from fractions import Fraction as Q

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import r1227_paths as rp  # noqa: E402  (this lane's own reader and bin bounds)

D = 10**30


def sqrt_lo(x: Q) -> Q:
    return Q(math.isqrt(x.numerator * D * D // x.denominator), D)


def sqrt_hi(x: Q) -> Q:
    r = math.isqrt(-(-x.numerator * D * D // x.denominator))
    v = Q(r, D)
    return v if v * v >= x else Q(r + 1, D)


def sin_lo(u: Q) -> Q:  # 0 <= u <= 1
    return u - u**3 / 6 + u**5 / 120 - u**7 / 5040


def sin_hi(u: Q) -> Q:
    return u - u**3 / 6 + u**5 / 120


def cos_lo(u: Q) -> Q:
    return 1 - u**2 / 2 + u**4 / 24 - u**6 / 720


def cos_hi(u: Q) -> Q:
    return 1 - u**2 / 2 + u**4 / 24 - u**6 / 720 + u**8 / 40320


def atan_hi(x: Q) -> Q:  # 0 <= x <= 1
    return x - x**3 / 3 + x**5 / 5


def c_lo(a: Q) -> Q:  # c = (1 + a^2)^(-1/2)
    return 1 / sqrt_hi(1 + a * a)


def c_hi(a: Q) -> Q:
    return 1 / sqrt_lo(1 + a * a)


def f_lo(a: Q) -> Q:  # f(a) = ((1 + a)c - 1)/2
    return ((1 + a) * c_lo(a) - 1) / 2


def F_lo(a: Q) -> Q:  # F(a) = 1/c - 1 = sqrt(1 + a^2) - 1
    return sqrt_lo(1 + a * a) - 1


def zmin_bin(k: int, g: int) -> Q:
    """Least absolute side slope in bin k: 2t/(1 - t^2) below sqrt2 - 1, (1 - t^2)/(2t) above."""
    t0, t1 = Q(k, g), Q(k + 1, g)
    if rp.below_tstar(t1):
        return 2 * t0 / (1 - t0 * t0)
    if rp.above_tstar(t0):
        return (1 - t1 * t1) / (2 * t1)
    return min(2 * t0 / (1 - t0 * t0), (1 - t1 * t1) / (2 * t1))


def claims():
    out = []

    def add(name, ok, value=None):
        out.append({"claim": name, "ok": bool(ok), "value": None if value is None else float(value)})

    a = Q(23, 100)
    # f(.23) > .09, F(.23)/2 > .012
    add("f(.23) > .09", f_lo(a) > Q(9, 100), f_lo(a))
    add("F(.23)/2 > .012", F_lo(a) / 2 > Q(12, 1000), F_lo(a) / 2)
    # derivative of F/2 at .23 exceeds .11: F'(t)/2 = t/(2 sqrt(1+t^2)), increasing
    add("F'(.23)/2 > .11", a / (2 * sqrt_hi(1 + a * a)) > Q(11, 100), a / (2 * sqrt_hi(1 + a * a)))
    # above one: F'(t)/2 >= 1/(2 sqrt 2) > .35
    add("1/(2 sqrt 2) > .35", 1 / (2 * sqrt_hi(Q(2))) > Q(35, 100))
    # max over [0,1] of u^2 (1 - u)/2 = 2/27 < .075
    add("max u^2(1-u)/2 on [0,1] = 2/27 < .075", Q(2, 27) < Q(75, 1000), Q(2, 27))
    # h(z9, +-.23) >= (1 - .063*.23 + .23 - .063)/sqrt(1 + .063^2); B(+-.23) > .04 with |D| <= .522
    z, t = Q(63, 1000), Q(23, 100)
    hlow = (1 - z * t + t - z) / sqrt_hi(1 + z * z)
    B = Q(9, 100) + Q(12, 1000) + (hlow - 1) / 2 - t * Q(522, 1000)
    add("B(+-.23) > .04 from the stated bounds", B > Q(4, 100), B)
    # every angle below .227: arctan(.23) < .227
    add("arctan(.23) < .227", atan_hi(Q(23, 100)) < Q(227, 1000), atan_hi(Q(23, 100)))
    # secant slope of phi from .063 to .454 exceeds .705
    u1, u2 = Q(63, 1000), Q(454, 1000)
    phi2_lo = sin_lo(u2) + cos_lo(u2) - 1
    phi1_hi = sin_hi(u1) + cos_hi(u1) - 1
    sec = (phi2_lo - phi1_hi) / (u2 - u1)
    add("secant of phi on [.063, .454] > .705", sec > Q(705, 1000), sec)
    # f(a)/a >= .482 for a <= .063 (f(a)/a decreasing): check at .063 with c >= 1 - a^2/2
    a6 = Q(63, 1000)
    fa = ((1 + a6) * (1 - a6 * a6 / 2) - 1) / 2
    add("f(a) >= .482 a at a = .063 (c >= 1 - a^2/2)", fa >= Q(482, 1000) * a6, fa / a6)
    # (.482 - .433) a >= a^2/2 for a <= .063, and .482 - .702 >= -.25
    add("(.482 - .433) a >= a^2/2 for a <= .063", Q(482 - 433, 1000) >= a6 / 2)
    add(".482 - .702 >= -.25", Q(482 - 702, 1000) >= Q(-25, 100))
    # arm potential, inner tiles: a <= .16
    a16 = Q(16, 100)
    add("H <= .54a for a <= .16 (a/2 + a^2/4)", Q(1, 2) + a16 / 4 <= Q(54, 100))
    add(".54 * .16 < .19", Q(54, 100) * a16 < Q(19, 100))
    add("f(.16) <= .08", ((1 + a16) * c_hi(a16) - 1) / 2 <= Q(8, 100), ((1 + a16) * c_hi(a16) - 1) / 2)
    add(".701 + .08 + .19 < c(.16)", Q(701, 1000) + Q(8, 100) + Q(19, 100) < c_lo(a16), c_lo(a16))
    add("1 - .54*.16 - .701 - .19 > 0", 1 - Q(54, 100) * a16 - Q(701, 1000) - Q(19, 100) > 0)
    add("F(a) >= .496 a^2 for a <= .16", 1 / (sqrt_hi(1 + a16 * a16) + 1) >= Q(496, 1000))
    # .496a^2 - .79a(.16 + a) + .19a >= 0 on [0, .16]: a(.0636 - .294a) >= 0
    add(".0636 - .294 * .16 >= 0", Q(636, 10000) - Q(294, 1000) * a16 >= 0)
    # end tiles
    add("2f(r) + F(r) >= r/sqrt2 >= .70r: 1/(2 sqrt 2) >= .35", 1 / (2 * sqrt_hi(Q(2))) >= Q(35, 100))
    add("q <= 0 case: .35 + (.5 - .52) >= .19", Q(35, 100) + Q(5, 10) - Q(52, 100) >= Q(19, 100))
    c75 = Q(4, 5)
    add("s >= 3(1 - c) at a = .75 (equality)", Q(3, 4) * c75 >= 3 * (1 - c75))
    add(".964a - .79a >= 0", Q(964, 1000) - Q(79, 100) >= 0)
    a63 = Q(63, 1000)
    add("2f >= .964a at a = .063", ((1 + a63) * c_lo(a63) - 1) >= Q(964, 1000) * a63,
        ((1 + a63) * c_lo(a63) - 1) / a63)
    # slope beyond one: .35 - .075 + (1 - .16)/(2 sqrt(1 + .16^2)) - .522 > 0
    v = Q(35, 100) - Q(75, 1000) + (1 - a16) / (2 * sqrt_hi(1 + a16 * a16)) - Q(522, 1000)
    add(".35 - .075 + (1 - .16)/(2 sqrt(1 + .16^2)) - .522 > 0", v > 0, v)
    # virtual wall term
    f1F1 = sqrt_lo(Q(2)) - 1  # f(1) + F(1)/2 = (sqrt2 - 1)/2 + (sqrt2 - 1)/2
    add("p = -1: f(1) + F(1)/2 + (.5 - .52) > .19", f1F1 + Q(5, 10) - Q(52, 100) > Q(19, 100), f1F1 - Q(2, 100))
    add("p = 1: sqrt2 - 3/2 - .016 > -.102", sqrt_lo(Q(2)) - Q(3, 2) - Q(16, 1000) > Q(-102, 1000),
        sqrt_lo(Q(2)) - Q(3, 2) - Q(16, 1000))
    add("1 - .087 - .092 > .8", 1 - Q(87, 1000) - Q(92, 1000) > Q(8, 10))
    add(".8 (1 - .16) >= .102", Q(8, 10) * (1 - a16) >= Q(102, 1000))
    add("H(.16) <= .087 (H <= .54a)", Q(54, 100) * a16 <= Q(87, 1000))
    # 2f >= H iff s >= 3(1 - c); s/(1 - c) = (sqrt(1 + a^2) + 1)/a decreases, equal to 3 at .75
    add("(sqrt(1 + .75^2) + 1)/.75 = 3", (Q(5, 4) + 1) / Q(3, 4) == 3)
    # bin 26 of 64 straddles sqrt2 - 1 and has absolute slope above .9 throughout
    t0, t1 = Q(26, 64), Q(27, 64)
    add("bin 26 straddles sqrt2 - 1", t0 < sqrt_lo(Q(2)) - 1 and sqrt_hi(Q(2)) - 1 < t1)
    add("bin 26 slope > .9 on both charts", 2 * t0 / (1 - t0 * t0) > Q(9, 10) and (1 - t1 * t1) / (2 * t1) > Q(9, 10))
    # B increases in |t| beyond .23: .11 + (1 - zn)/(2 sqrt(1 + zn^2)) - |D| > 0, and beyond one with .35 - .075
    for zn, dd in ((Q(23, 100), Q(433, 1000)), (Q(63, 1000), Q(522, 1000))):
        half = (1 - zn) / (2 * sqrt_hi(1 + zn * zn))
        add(f"B increasing on [.23, 1] with z_next <= {float(zn)}, |D| <= {float(dd)}", Q(11, 100) + half - dd > 0,
            Q(11, 100) + half - dd)
        add(f"B increasing beyond 1 with z_next <= {float(zn)}, |D| <= {float(dd)}",
            Q(35, 100) - Q(75, 1000) + half - dd > 0, Q(35, 100) - Q(75, 1000) + half - dd)
    # exception at x6 < 2.070: wall excess f(.23) + F(.23)/2 > .09 against a loss of at most .522 * .063
    add("f(.23) > .522 * .063", f_lo(Q(23, 100)) > Q(522, 1000) * Q(63, 1000))
    # K(a) <= a^2/2 and (.482 - .702) a >= -.25 a; K(.063) small enough for (.482 - .433) a
    add("K(a) <= a^2/2 at a = .063 (1 - c <= a^2/2, 1 + a - 1/c <= a)",
        (1 - c_lo(a6)) * (1 + a6 - 1 / c_hi(a6)) / a6 <= a6 * a6 / 2)
    return out


def table(enc_path):
    g, m, tiles = rp.read_enclosure(enc_path)
    stated = {2: (Q(520, 1000), Q(1)), 7: (Q(92, 1000), Q(160, 1000)), 9: (Q(701, 1000), Q(160, 1000)),
              14: (Q(92, 1000), Q(130, 1000)), 19: (Q(432, 1000), Q(230, 1000))}
    rows = []
    y2_min = None
    for j, (yb, ab) in stated.items():
        live = [k for k in range(g) if tiles[j]["bins"][k]]
        ys = [p[1] for k in live for p in tiles[j]["bins"][k]]
        if j in (2, 7):
            ymax, ymin = Q(5, 2) - min(ys), Q(5, 2) - max(ys)
        else:
            ymax, ymin = max(ys) - Q(3, 2), min(ys) - Q(3, 2)
        amax = max(rp.zmax_bin(k, g) for k in live)
        if j == 2:
            y2_min = ymin
            # when Y < .15, a <= .75
            low_bins = [k for k in live if Q(5, 2) - max(p[1] for p in tiles[j]["bins"][k]) < Q(15, 100)]
            a_low = max(rp.zmax_bin(k, g) for k in low_bins) if low_bins else Q(0)
        rows.append({"tile": j, "Y_max": float(ymax), "Y_bound": float(yb), "Y_ok": ymax <= yb,
                     "a_max": float(amax), "a_bound": float(ab), "a_ok": amax <= ab})
    six = [p[0] for k in range(g) if tiles[6]["bins"][k] for p in tiles[6]["bins"][k]]
    x6_min = min(six)
    narrow = [k for k in range(g) if tiles[6]["bins"][k] and min(p[0] for p in tiles[6]["bins"][k]) < Q(207, 100)]
    x6_rule = all(zmin_bin(k, g) > Q(23, 100) for k in narrow) if narrow else True
    return {"rows": rows, "Y2_min": float(y2_min), "x6_min": float(x6_min), "x6_bins_below_2.070": narrow,
            "x6_below_2.070_implies_a6_gt_.23": x6_rule, "Y2_gt_-.016": y2_min > Q(-16, 1000),
            "tile2_a_when_Y_lt_.15": float(a_low), "tile2_a_le_.75_when_Y_lt_.15": a_low <= Q(3, 4),
            "all_ok": all(r["Y_ok"] and r["a_ok"] for r in rows) and y2_min > Q(-16, 1000) and a_low <= Q(3, 4)}


def main(argv):
    enc, out = argv[1], argv[2]
    cl = claims()
    tb = table(enc)
    res = {"numeric_claims": cl, "numeric_all_ok": all(c["ok"] for c in cl), "table_untransposed": tb}
    with open(out, "w") as fh:
        json.dump(res, fh, indent=1, sort_keys=True)
    bad = [c["claim"] for c in cl if not c["ok"]]
    print(f"CORNER numeric={sum(c['ok'] for c in cl)}/{len(cl)} table_untransposed_ok={tb['all_ok']} failed={bad}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
