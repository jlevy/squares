"""Exact structure, mass and threshold arithmetic of a de Winter selector table (issue 1549).

Reads only the table (the text format that the source's verify.cpp reads, here re-read
by this program's own parser) and prints, in exact rationals: the header, the rows, the
mass M = 8 * sum of weight * (piece length), n * threshold, and the comparisons the
claim states in decimals. It imports nothing from the source and decides nothing about
coverage.

The format, as read here: five integers K U nh ns W; nh heights and ns + 1 piece ends,
in units of 1/U; the number of rows; for every row a height index, a piece index, a
weight in units of 1/W and 14 shift values in units of 1/128, at the vectors (8,1),
(4,1), (2,1), (1,1), (1,2), (1,4), (1,8) and then (-8,1), ..., (-1,8); and last n and
the threshold as numerator and denominator.

Run: python3 -I r1549_table.py TABLE.txt [STATED_M_UPPER STATED_N_THETA_LOWER STATED_THETA]
"""

import hashlib
import sys
from fractions import Fraction


def read(path):
    raw = open(path, "rb").read()
    text = raw.decode("ascii")
    tokens = text.split()
    for tok in tokens:
        body = tok[1:] if tok[:1] == "-" else tok
        if not body.isdigit():
            raise SystemExit("not an integer: %r" % tok)
    vals = [int(tok) for tok in tokens]
    pos = 0

    def take(count):
        nonlocal pos
        if pos + count > len(vals):
            raise SystemExit("the table ends early")
        out = vals[pos : pos + count]
        pos += count
        return out

    k, u, nh, ns, w = take(5)
    heights = take(nh)
    ends = take(ns + 1)
    (nrows,) = take(1)
    rows = []
    for _ in range(nrows):
        line, piece, weight = take(3)
        rows.append((line, piece, weight, tuple(take(14))))
    n, tn, td = take(3)
    if pos != len(vals):
        raise SystemExit("trailing numbers after the threshold")
    return raw, dict(K=k, U=u, nh=nh, ns=ns, W=w, heights=heights, ends=ends, rows=rows, n=n, tn=tn, td=td)


def main() -> int:
    raw, t = read(sys.argv[1])
    print("sha256", hashlib.sha256(raw).hexdigest())
    print("bytes", len(raw), "CR bytes", raw.count(b"\r"), "LF bytes", raw.count(b"\n"))
    k, u, w = t["K"], t["U"], t["W"]
    heights, ends, rows = t["heights"], t["ends"], t["rows"]
    print("side K", k, " position unit 1/U, U =", u, " heights", t["nh"], " pieces", t["ns"], " weight unit 1/W, W =", w, "= 2^%d" % (w.bit_length() - 1) if w & (w - 1) == 0 else "")
    print("n", t["n"], " threshold", "%d/%d" % (t["tn"], t["td"]), "=", Fraction(t["tn"], t["td"]))
    print("heights strictly increasing", all(a < b for a, b in zip(heights, heights[1:])), " first", Fraction(heights[0], u), " last", Fraction(heights[-1], u), " K/2 =", Fraction(k, 2))
    print("piece ends strictly increasing", all(a < b for a, b in zip(ends, ends[1:])), " first", Fraction(ends[0], u), " last", Fraction(ends[-1], u))
    print("piece lengths in units 1/U:", sorted({b - a for a, b in zip(ends, ends[1:])}))
    print("heights modulo U:", sorted({h % u for h in heights}), " piece ends modulo U:", sorted({e % u for e in ends}))
    print("rows", len(rows))
    print("all indices in range", all(0 <= r[0] < t["nh"] and 0 <= r[1] < t["ns"] for r in rows), " all weights > 0", all(r[2] > 0 for r in rows))
    zero = [r for r in rows if not any(r[3])]
    print("rows with all 14 shift values 0:", len(zero), " with a shift:", len(rows) - len(zero))
    print("largest |shift value|:", max(abs(x) for r in rows for x in r[3]), "/ 128", " largest weight:", max(r[2] for r in rows), "/ W =", float(Fraction(max(r[2] for r in rows), w)))
    keys = {}
    for r in rows:
        keys.setdefault((r[0], r[1], r[3]), []).append(r[2])
    print("distinct (height, piece, shift):", len(keys), " repeated:", sum(1 for v in keys.values() if len(v) > 1))
    classes = {(r[0], r[3]) for r in rows}
    print("distinct (height, shift) classes:", len(classes), " distinct shifts:", len({r[3] for r in rows}))
    print("heights used by rows:", len({r[0] for r in rows}), " pieces used by rows:", len({r[1] for r in rows}))
    raw_sum = sum(r[2] * (ends[r[1] + 1] - ends[r[1]]) for r in rows)
    mass = Fraction(8 * raw_sum, u * w)
    theta = Fraction(t["tn"], t["td"])
    ntheta = t["n"] * theta
    print("sum of weight * length, in units 1/(U W):", raw_sum)
    print("M = 8 * that / (U W) =", mass, "=", "%.12f" % float(mass))
    print("M as an exact decimal expansion to 15 places, rounded down:", dec(mass, 15, False), " rounded up:", dec(mass, 15, True))
    print("M rounded up to 6 places:", dec(mass, 6, True), " to 9 places:", dec(mass, 9, True))
    print("mass of the rows with no shift, eight images:", "%.9f" % float(Fraction(8 * sum(r[2] * (ends[r[1] + 1] - ends[r[1]]) for r in zero), u * w)))
    print("n * threshold =", ntheta, "=", dec(ntheta, 9, False), "(exact to 9 places:", ntheta * 10**9 == int(ntheta * 10**9), ")")
    print("n * threshold rounded down to 6 places:", dec(ntheta, 6, False))
    print("M < n * threshold (strict):", mass < ntheta, " the integer form 8 * sum * td < n * tn * U * W:", 8 * raw_sum * t["td"] < t["n"] * t["tn"] * u * w)
    print("n * threshold - M =", ntheta - mass, "=", "%.12g" % float(ntheta - mass))
    print("M / threshold =", "%.9f" % float(mass / theta), " n - M / threshold =", "%.12g" % float(t["n"] - mass / theta))
    print("(n - 1) * threshold < M:", (t["n"] - 1) * theta < mass, " so the table proves nothing for", t["n"] - 1, "squares" if (t["n"] - 1) * theta < mass else "")
    print("least threshold at which the mass check would still pass, M / n =", "%.12f" % float(mass / t["n"]), " threshold - M / n =", "%.6g" % float(theta - mass / t["n"]))
    start_boxes(t)
    if len(sys.argv) >= 5:
        m_up, nt_low, th = Fraction(sys.argv[2]), Fraction(sys.argv[3]), Fraction(sys.argv[4])
        print("stated: M below", m_up, ":", mass < m_up, " and M rounded up to 6 places equals it:", Fraction(dec(mass, 6, True)) == m_up)
        print("stated: n * threshold at least", nt_low, ":", ntheta >= nt_low, " and rounded down to 6 places equals it:", Fraction(dec(ntheta, 6, False)) == nt_low)
        print("stated threshold", th, "equals the table's:", th == theta)
        print("the chain M <", m_up, "<", nt_low, "<= n * threshold:", mass < m_up < nt_low <= ntheta)
    return 0


def critical_numbers(t):
    """The critical numbers in [1/2, K/2], in units of 1/U, by the rule of the source's makeStart."""
    k, u = t["K"], t["U"]
    crit = {u // 2, k * u // 2}
    for v in t["heights"] + t["ends"]:
        for sign in (-1, 1):
            for c in (v + sign * u // 2, k * u - v - sign * u // 2):
                if u <= 2 * c <= k * u:
                    crit.add(c)
    return sorted(crit)


def start_boxes(t):
    """The critical numbers of Step 6 and the number of starting boxes, recounted from the table.

    The rule is the one read in the source's makeStart: a coordinate c in [1/2, K/2] is critical when
    c - 1/2 or c + 1/2 is a height or a piece end of the table or the mirror image of one, or c is 1/2 or
    K/2. Slopes from 1/128 to 1 are cut where the ratio 1.12 and the marks 1/8, 1/4, 1/2 and 1 put the cuts,
    with 64 boxes on each range; below 1/128 there are 21 short ranges for the boxes next to a wall and one
    range for all the others.
    """
    u = t["U"]
    crit = critical_numbers(t)
    gaps = [b - a for a, b in zip(crit, crit[1:])]
    one = 1 << 40
    cand = []
    s = 1.0 / 128
    while s < 1 - 1e-12:
        cand.append(round(s * 1048576) * (one >> 20))
        s *= 1.12
    marks = [one // 8, one // 4, one // 2, one]
    cut = []
    for s in sorted(cand + marks):
        m = s in marks
        if not cut or (s - cut[-1]) * 50 > s or m:
            if cut and m and (s - cut[-1]) * 50 < s:
                cut[-1] = s
            else:
                cut.append(s)
    nc, ranges = len(crit), len(cut) - 1
    charts = 2 * nc - 1
    beside, rest = charts * charts - (charts - 1) * (charts - 1), (charts - 1) * (charts - 1)
    print("critical numbers in [1/2, K/2]:", nc, " least gap", Fraction(min(gaps), u), " greatest", Fraction(max(gaps), u), " (Step 6 needs at least 1/32)")
    print("starting boxes, recounted: %d ranges of slope above 1/128 with 64 boxes each, 21 ranges with %d boxes beside a wall, and %d others: %d" % (
        ranges, beside, rest, 64 * ranges + 21 * beside + rest))


def dec(x, places, up):
    scaled = x * 10**places
    whole = scaled.numerator // scaled.denominator
    if up and whole != scaled:
        whole += 1
    text = str(whole).rjust(places + 1, "0")
    return text[:-places] + "." + text[-places:]


if __name__ == "__main__":
    raise SystemExit(main())
