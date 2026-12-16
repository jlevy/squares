"""Bounds on the integer intermediates of the source's two side-nine checkers (control K6).

Written after reading nine/cover.cpp and nine/cross.cpp at the pin.  Each row bounds one
product or sum from the constants of the program and the ranges its own assertions and
loaders enforce (coordinates in [0, 9G], selector values within 22G, weights at most G,
slopes in [0, 1]).  Every bound has to fit its type: signed 64 bits or signed 128 bits.

Usage:  python -I r1309_overflow_bounds.py
"""

from __future__ import annotations

import json

G = 10**9
I64 = 2**63 - 1
I128 = 2**127 - 1
BOARD = 9 * G  # every coordinate of a centre, a line or a wall
REACH = BOARD + G // 2  # |1/2 + h - y| with h and y on the board
KNOT_GAP = 13  # the widest gap between knots, in twentieths
VALUE = 22 * G  # the loaders' bound on a selector value
LINE_TERMS = 2 * 181 * 180  # a generous count of line segments met by one box


def rows(scale: int, name: str) -> list[dict]:
    d = scale
    out = []

    def row(what, bound, limit):
        out.append({"program": name, "quantity": what, "bound": bound, "type_limit": limit, "fits": bound <= limit, "headroom_factor": limit // bound})

    row("G^2 t^2, the product under the square root, t <= D", G * G * d * d, I128)
    row("the radicand G^2 (D^2 + t^2) <= 2 G^2 D^2", 2 * G * G * d * d, I128)
    row("a bisection trial (2G)^2 D^2 = 4 G^2 D^2", 4 * G * G * d * d, I128)
    row("the 64-bit radicand G^2 + G^2 t^2 / D^2 <= 2 G^2 (cover.cpp only)", 2 * G * G, I64)
    row("G^2 (D + t), numerator of the wall reach", 2 * G * G * d, I128)
    row("4 G D (a + b), numerator of the tangent to 1/t", 8 * G * d * d, I128)
    tangent = 2 * G * d  # at the narrowest box, b = 1 or a + b = 2
    row("the tangent value itself, at the narrowest box", tangent, I64)
    row("(1/2 + h - y) times the tangent", REACH * tangent, I128)
    row("(1/2 + h - y) D, divided by t in 64 bits", REACH * d, I64)
    row("(y - h) t before the division by D", (REACH + G // 2) * d, I128 if name == "cross.cpp" else I64)
    row("curvature term (beta + 1/4) (b - a)^2", (G // 2 + G // 4) * d * d + 2**50, I128)
    chord = 2 * (REACH * d + BOARD) + BOARD  # a reversed chord under the secant bound of z / t, t >= 1/D
    row("one signed chord term, length times density", chord * 20 * G, I128)
    row("the sum of all line terms of a box", LINE_TERMS * chord * 20 * G, I128)
    row("moving test, selector side: 22G times 13 D", VALUE * KNOT_GAP * d, I64)
    row("moving test, centre side: 13 (9G D + D 9G)", KNOT_GAP * 2 * BOARD * d, I64)
    row("fixed test radius numerator G^2 (20D + 20D + 40D)", G * G * 80 * d, I128)
    s = G + G // 1000  # sqrt(1 + t^2) G on the first slope band, generously
    row("wall cut denominator 2 s (G + s) on the first slope band", 2 * s * (G + s), I64)
    row("wall cut numerator G^2 (G + s)", G * G * (G + s), I128)
    return out


def main() -> int:
    table = rows(2**24, "cover.cpp") + rows(40 * 2**18, "cross.cpp")
    res = {
        "scales": {"cover.cpp": 2**24, "cross.cpp": 40 * 2**18},
        "two_G2_D2": {"cover.cpp": 2 * G * G * 2**48, "cross.cpp": 2 * G * G * (40 * 2**18) ** 2},
        "four_G2_D2": {"cover.cpp": 4 * G * G * 2**48, "cross.cpp": 4 * G * G * (40 * 2**18) ** 2},
        "signed_128_limit": I128,
        "all_fit": all(r["fits"] for r in table),
        "least_headroom": min(table, key=lambda r: r["headroom_factor"]),
        "rows": table,
    }
    print(json.dumps(res, indent=1))
    return 0 if res["all_fit"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
