"""Exact structure and mass of the witness of issue 1537, by rational arithmetic.

Reads the witness JSON (path argument) with the standard library only and prints:
the header, the number of rows and of rows with a non-zero shift, the ranges of the
coordinates, the mass of the rows, eight times it (the mass after the board's eight
symmetries), 55 less that mass, and 997/128 less 48649389/6250000. It imports nothing from
the source and decides nothing about coverage.

Run: python3 -I r1537_mass.py WITNESS.json
"""

import hashlib
import json
import sys
from fractions import Fraction


def main() -> int:
    path = sys.argv[1]
    raw = open(path, "rb").read()
    print("sha256", hashlib.sha256(raw).hexdigest())
    print("bytes", len(raw), "CR bytes", raw.count(b"\r"), "LF bytes", raw.count(b"\n"))
    w = json.loads(raw)
    keys = sorted(w)
    print("top-level keys", keys)
    seg_keys = {tuple(sorted(s)) for s in w["segments"]}
    print("row key sets", sorted(seg_keys))
    n = w["n"]
    side = Fraction(w["side_num"], w["side_den"])
    theta = Fraction(w["threshold_num"], w["threshold_den"])
    cd, wd, sd = w["coord_denom"], w["weight_denom"], w["shift_denom"]
    print("n", n, "side", side, "threshold", theta, "coord_denom", cd, "weight_denom", wd, "shift_denom", sd)
    rows = w["segments"]
    nonzero = sum(1 for s in rows if any(s["f_pos"]) or any(s["f_neg"]))
    print("rows", len(rows), "zero-shift", len(rows) - nonzero, "non-zero-shift", nonzero)
    assert all(isinstance(s[k], int) for s in rows for k in ("h_num", "a_num", "b_num", "weight_num"))
    assert all(len(s["f_pos"]) == 7 and len(s["f_neg"]) == 7 for s in rows)
    assert all(isinstance(x, int) for s in rows for x in s["f_pos"] + s["f_neg"])
    print("all a < b", all(s["a_num"] < s["b_num"] for s in rows))
    print("all weight > 0", all(s["weight_num"] > 0 for s in rows))
    hs = sorted({s["h_num"] for s in rows})
    print("distinct heights", len(hs), "min", Fraction(hs[0], cd), "max", Fraction(hs[-1], cd))
    print("a min", Fraction(min(s["a_num"] for s in rows), cd), "b max", Fraction(max(s["b_num"] for s in rows), cd))
    half = side / 2
    print("half side", half, "=", half.numerator * cd // half.denominator, "/", cd)
    print("rows with h > L/2", sum(1 for s in rows if Fraction(s["h_num"], cd) > half))
    print("rows with b > L/2", sum(1 for s in rows if Fraction(s["b_num"], cd) > half))
    print("rows with a < 0 or h < 0", sum(1 for s in rows if s["a_num"] < 0 or s["h_num"] < 0))
    print("max |shift numerator|", max(abs(x) for s in rows for x in s["f_pos"] + s["f_neg"]), "over", sd)
    print("max weight", Fraction(max(s["weight_num"] for s in rows), wd))
    print("row lengths (units 1/%d)" % cd, sorted({s["b_num"] - s["a_num"] for s in rows}))
    keyed = {}
    for s in rows:
        keyed.setdefault((s["h_num"], tuple(s["f_pos"]), tuple(s["f_neg"])), []).append((s["a_num"], s["b_num"]))
    overlaps = 0
    for ivs in keyed.values():
        ivs.sort()
        overlaps += sum(1 for p, q in zip(ivs, ivs[1:]) if q[0] < p[1])
    print("distinct (height, shift) classes", len(keyed), "overlapping pieces within a class", overlaps)
    m1 = sum(Fraction(s["weight_num"], wd) * Fraction(s["b_num"] - s["a_num"], cd) for s in rows)
    m8 = 8 * m1
    print("mass of the rows", m1, "=", float(m1))
    print("mass of zero-shift rows x8", 8 * sum(Fraction(s["weight_num"], wd) * Fraction(s["b_num"] - s["a_num"], cd) for s in rows if not (any(s["f_pos"]) or any(s["f_neg"]))))
    shifted = [s for s in rows if any(s["f_pos"]) or any(s["f_neg"])]
    ms = 8 * sum(Fraction(s["weight_num"], wd) * Fraction(s["b_num"] - s["a_num"], cd) for s in shifted)
    print("mass of non-zero-shift rows x8", ms, "=", float(ms))
    # The shift lists are on (8,1), (4,1), (2,1), (1,1), (1,2), (1,4), (1,8). A shift that used only the
    # ray parameters 1, 2 and 8 would have its values on the parameter-4 rays interpolate their neighbours:
    # (4,1) = (8,1)/3 + 2 (2,1)/3 and (1,4) = (1,8)/3 + 2 (1,2)/3.
    def interp(f):
        return 3 * f[1] == f[0] + 2 * f[2] and 3 * f[5] == f[6] + 2 * f[4]
    print("non-zero-shift rows whose parameter-4 values interpolate, on both sides:", sum(1 for s in shifted if interp(s["f_pos"]) and interp(s["f_neg"])))
    print("non-zero-shift rows with f_pos == f_neg:", sum(1 for s in shifted if s["f_pos"] == s["f_neg"]),
          " with f_pos == -f_neg:", sum(1 for s in shifted if s["f_pos"] == [-x for x in s["f_neg"]]))
    print("distinct shifts:", len({(tuple(s["f_pos"]), tuple(s["f_neg"])) for s in shifted}),
          " heights of non-zero-shift rows:", len({s["h_num"] for s in shifted}),
          "from", Fraction(min(s["h_num"] for s in shifted), cd), "to", Fraction(max(s["h_num"] for s in shifted), cd))
    print("eight times", m8, "=", float(m8))
    print("as a fraction over 2^32:", m8 * 2**32)
    print("n * threshold - mass", n * theta - m8, "=", float(n * theta - m8))
    print("mass < n * threshold", m8 < n * theta)
    print("stated mass equal", m8 == Fraction(118104096225, 2147483648))
    print("stated margin equal", n * theta - m8 == Fraction(7504415, 2147483648))
    prior = Fraction(48649389, 6250000)
    print("997/128 - 48649389/6250000 =", side - prior, "equal to 258013/50000000:", side - prior == Fraction(258013, 50000000))
    upper = Fraction(7945771007503912979037467248603, 10**30)  # the verified upper bound of packing/frontier/n-055.md
    print("997/128 =", float(side), " 48649389/6250000 =", float(prior), " side below the verified upper bound", float(upper), ":", side < upper,
          " room left:", float(upper - side))
    crit = set()
    for h in hs:
        for c in (Fraction(h, cd) - Fraction(1, 2), Fraction(h, cd) + Fraction(1, 2)):
            for u in (c, side - c):
                if Fraction(1, 2) <= u <= half:
                    crit.add(u)
    cs = sorted(crit)
    gaps = sorted({q - p for p, q in zip(cs, cs[1:])})
    print("critical coordinates in [1/2, L/2]:", len(cs), "least", cs[0], "greatest", cs[-1], "least gap", gaps[0], "greatest gap", gaps[-1])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
