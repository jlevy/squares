"""Writes altered copies of a de Winter selector table (issue 1549) and records why each is not a certificate.

For a copy that damages coverage, the program records a tile in the domain (centre in
[R(t), side/2]^2, slope in (0, 1]) whose exact claim on the altered table, computed by
r1549_claim.py, is below the table's threshold. Such a table is not a certificate of the
claim, so a sound checker must refuse it. For a copy that breaks the mass inequality it
records the exact mass against n times the threshold. Malformed copies are not tables.

Three tiles are used. Tile A is the tile of least exact claim that r1549_scan.py found
(SCAN.json), which lies against a wall at a slope near zero. Tiles B and C are the tiles
of least claim among 400 random tiles with slope in (0.05, 0.5] and in (0.5, 1], so that
the controls damage coverage in three different ranges of slope.
The copies are written in the layout of the original, which the writer reproduces byte
for byte from the parsed table (checked before anything else).

Run: python3 -I r1549_mutate.py TABLE.txt SCAN.json OUT_DIR
Writes OUT_DIR/NAME.txt for every control and OUT_DIR/controls.json; prints a summary.
"""

from __future__ import annotations

import copy
import hashlib
import json
import math
import os
import random
import sys
from fractions import Fraction

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import r1549_claim as rc  # noqa: E402
import r1549_table as rt  # noqa: E402


def text(t) -> str:
    out = ["%d %d %d %d %d" % (t["K"], t["U"], t["nh"], t["ns"], t["W"])]
    out.append(" ".join(str(v) for v in t["heights"]))
    out.append(" ".join(str(v) for v in t["ends"]))
    out.append(str(len(t["rows"])))
    for line, piece, weight, f in t["rows"]:
        out.append("%d %d %d %s" % (line, piece, weight, " ".join(str(v) for v in f)))
    out.append("%d %d %d" % (t["n"], t["tn"], t["td"]))
    return "\n".join(out) + "\n"


def mass(t) -> Fraction:
    ends = t["ends"]
    return Fraction(8 * sum(r[2] * (ends[r[1] + 1] - ends[r[1]]) for r in t["rows"]), t["U"] * t["W"])


def tile_record(tab, x, y, s):
    x, y, s = Fraction(x), Fraction(y), Fraction(s)
    _c, n1, _n2 = rc.tile(Fraction(0), Fraction(0), s)
    wall = (n1[0] + n1[1]) / 2
    t = 2 * s / (1 - s * s)
    assert 0 < t <= 1 and wall <= x <= tab.side / 2 and wall <= y <= tab.side / 2, "the tile is not in the domain"
    claim = rc.claim_exact(tab, x, y, s)
    return {"x": str(x), "y": str(y), "s": str(s), "t": float(t), "claim": str(claim), "claim_float": float(claim),
            "below_threshold": claim < tab.theta, "threshold_minus_claim": float(tab.theta - claim)}


def main() -> int:
    path, scan_path, out_dir = sys.argv[1], sys.argv[2], sys.argv[3]
    os.makedirs(out_dir, exist_ok=True)
    raw, t0 = rt.read(path)
    assert text(t0).encode("ascii") == raw, "the writer does not reproduce the original"
    tab0 = rc.load(path)
    theta = tab0.theta
    with open(scan_path) as fh:
        scan = json.load(fh)
    best = min(scan["exact"], key=lambda e: Fraction(e["claim"]))
    bx, by, bs = Fraction(best["x"]), Fraction(best["y"]), Fraction(best["s"])
    rng = random.Random(1549)
    q40 = 2**40
    ft0 = rc.to_float(tab0)
    half0 = float(tab0.side) / 2

    class Ctx:
        def __init__(self, label, x, y, s):
            self.label, self.tile = label, (x, y, s)
            self.claim, parts = rc.claim_exact(tab0, x, y, s, detail=True)
            self.by_row: dict[int, Fraction] = {}
            self.len_row: dict[int, Fraction] = {}
            for _g, ri, length, weight in parts:
                self.by_row[ri] = self.by_row.get(ri, 0) + weight
                self.len_row[ri] = self.len_row.get(ri, 0) + length
            self.ranked = sorted(self.by_row, key=lambda ri: -self.by_row[ri])
            print("tile %s: x %.9f y %.9f t %.9f, exact claim %.12f (threshold %.9f); rows claimed %d, largest shares %s" % (
                label, float(x), float(y), float(2 * s / (1 - s * s)), float(self.claim), float(theta), len(self.by_row),
                [(ri + 1, round(float(self.by_row[ri]), 6)) for ri in self.ranked[:4]]), flush=True)

    def sampled(lo_t, hi_t):
        low = None
        for _ in range(400):
            tt = rng.uniform(lo_t, hi_t)
            wall = (1 + tt) / (2 * math.hypot(1.0, tt))
            x, y = rng.uniform(wall, half0), rng.uniform(wall, half0)
            v = rc.claim_float(ft0, x, y, tt)
            if low is None or v < low[0]:
                low = (v, x, y, tt)
        return Fraction(round(low[1] * q40), q40), Fraction(round(low[2] * q40), q40), Fraction(round(math.tan(math.atan(low[3]) / 2) * q40), q40)

    A = Ctx("A", bx, by, bs)
    B = Ctx("B", *sampled(0.05, 0.5))
    C = Ctx("C", *sampled(0.5, 1.0))
    controls: dict[str, dict] = {}
    def emit(name, t, what, expect, tile=None, side=None, note=None, body=None):
        data = (text(t) if body is None else body).encode("ascii")
        fn = os.path.join(out_dir, name + ".txt")
        with open(fn, "wb") as fh:
            fh.write(data)
        rec = {"what": what, "expect": expect, "sha256": hashlib.sha256(data).hexdigest(), "bytes": len(data)}
        if side is not None:
            rec["side"] = str(side)
        if note:
            rec["note"] = note
        if body is None:
            m = mass(t)
            nth = t["n"] * Fraction(t["tn"], t["td"]) if t["td"] else None
            rec["mass"] = str(m)
            rec["mass_float"] = float(m)
            if nth is not None:
                rec["n_threshold_minus_mass"] = str(nth - m)
                rec["mass_below"] = m < nth
        if tile is not None:
            tab = rc.load(fn, side)
            rec["deficient_tile"] = tile_record(tab, *tile)
            assert rec["deficient_tile"]["below_threshold"], (name, rec["deficient_tile"])
        controls[name] = rec
        line = "%-28s %s" % (name, what)
        if tile is not None:
            line += " | tile claims %.9f" % rec["deficient_tile"]["claim_float"]
        if body is None:
            line += " | M %.9f, below n * threshold: %s" % (rec["mass_float"], rec.get("mass_below"))
        print(line, flush=True)

    ends, u, w = t0["ends"], t0["U"], t0["W"]

    # ---- the mass and the threshold ----
    t = copy.deepcopy(t0)
    gap = t["n"] * Fraction(t["tn"], t["td"]) - mass(t)  # to be closed
    line, piece, weight, f = t["rows"][0]
    step = Fraction(8 * (ends[piece + 1] - ends[piece]), u * w)  # what one unit of this weight adds to M
    add = math.floor(gap / step) + 1
    t["rows"][0] = (line, piece, weight + add, f)
    emit("mass-above", t, "the weight of row 1 raised by %d/W, the least that brings M above n * threshold" % add, "refused at the mass check")
    t = copy.deepcopy(t0)
    m0 = mass(t0) / t0["n"]
    t["tn"], t["td"] = m0.numerator, m0.denominator
    emit("threshold-equal", t, "threshold set to M / n = %d/%d exactly, so that M = n * threshold" % (m0.numerator, m0.denominator), "refused at the mass check: the inequality is strict")
    t = copy.deepcopy(t0)
    t["n"] = t0["n"] - 1
    emit("n-187", t, "n lowered to %d, table unchanged" % t["n"], "refused at the mass check")
    t = copy.deepcopy(t0)
    t["tn"], t["td"] = 9985, 10000
    emit("threshold-lowered", t, "threshold 0.9985, table unchanged", "refused at the mass check")

    # ---- coverage ----
    top = C.ranked[0]
    t = copy.deepcopy(t0)
    del t["rows"][top]
    emit("row-removed", t, "row %d (counted from 1) removed; tile C" % (top + 1), "refused: coverage", tile=C.tile)

    def lowered(ctx, margin, name):
        need = ctx.claim - theta + margin
        for ri in ctx.ranked:
            line, piece, weight, f = t0["rows"][ri]
            cut = math.ceil(need / ctx.len_row[ri] * w)
            if cut < weight:
                t = copy.deepcopy(t0)
                t["rows"][ri] = (line, piece, weight - cut, f)
                emit(name, t, "the weight of row %d lowered by %d/W, so that tile %s claims about %.0e less than the threshold" % (ri + 1, cut, ctx.label, float(margin)), "refused: coverage", tile=ctx.tile)
                return
        raise AssertionError("no row can be lowered enough")

    lowered(A, Fraction(1, 10**4), "weight-lowered")
    lowered(B, Fraction(1, 10**6), "weight-lowered-sharp")
    lowered(C, Fraction(1, 10**5), "weight-lowered-steep")

    def try_rows(ctx, name, what, change, expect="refused: coverage"):
        """The first of the rows claimed most by the tile whose change leaves the tile below the threshold."""
        bx, by, bs = ctx.tile
        for ri in ctx.ranked[:40]:
            for variant in change(ri):
                t = copy.deepcopy(t0)
                label = variant(t, ri)
                if label is None:
                    continue
                fn = os.path.join(out_dir, "_try.txt")
                with open(fn, "w") as fh:
                    fh.write(text(t))
                tab = rc.load(fn)
                if rc.claim_exact(tab, bx, by, bs) < theta:
                    os.remove(fn)
                    emit(name, t, what % ((ri + 1,) + label) + "; tile " + ctx.label, expect, tile=ctx.tile)
                    return
        os.remove(os.path.join(out_dir, "_try.txt"))
        raise AssertionError("no change found for " + name)

    def shift_variants(ri):
        out = []
        for k in range(14):
            for d in (32, -32):
                def v(t, ri, k=k, d=d):
                    line, piece, weight, f = t["rows"][ri]
                    if not any(f) or abs(f[k] + d) > 256:
                        return None
                    g = list(f)
                    g[k] += d
                    t["rows"][ri] = (line, piece, weight, tuple(g))
                    return (k + 1, d)
                out.append(v)
        return out

    try_rows(B, "shift-altered", "row %d: shift value %d of 14 changed by %d/128", shift_variants)

    def piece_variants(ri):
        out = []
        for d in (1, -1):
            def v(t, ri, d=d):
                line, piece, weight, f = t["rows"][ri]
                q = piece + d
                if not (0 <= q < t["ns"]) or ends[q + 1] - ends[q] != ends[piece + 1] - ends[piece]:
                    return None
                t["rows"][ri] = (line, q, weight, f)
                return (d,)
            out.append(v)
        return out

    try_rows(C, "piece-moved", "row %d moved by %d piece of the same length; the mass is the original's", piece_variants)

    def height_variants(ri):
        out = []
        for d in (1, -1):
            def v(t, ri, d=d):
                line, piece, weight, f = t["rows"][ri]
                if not (0 <= line + d < t["nh"]):
                    return None
                t["rows"][ri] = (line + d, piece, weight, f)
                return (d,)
            out.append(v)
        return out

    try_rows(A, "height-moved", "row %d moved by %d in the list of heights; the mass is the original's", height_variants)

    t = copy.deepcopy(t0)
    t["rows"] = [(line, piece, weight, tuple(f[7:]) + tuple(f[:7])) for line, piece, weight, f in t0["rows"]]
    fn = os.path.join(out_dir, "chirality-all.txt")
    with open(fn, "w") as fh:
        fh.write(text(t))
    tabc = rc.load(fn)
    ftc = rc.to_float(tabc)
    half = float(tabc.side) / 2
    low = None
    for _ in range(400):
        tt = rng.uniform(0.05, 1.0)
        wall = (1 + tt) / (2 * math.hypot(1.0, tt))
        x, y = rng.uniform(wall, half), rng.uniform(wall, half)
        v = rc.claim_float(ftc, x, y, tt)
        if low is None or v < low[0]:
            low = (v, x, y, tt)
    s = Fraction(round(math.tan(math.atan(low[3]) / 2) * q40), q40)
    emit("chirality-all", t, "the two lists of seven shift values exchanged in every row; the mass is the original's", "refused: coverage",
         tile=(Fraction(round(low[1] * q40), q40), Fraction(round(low[2] * q40), q40), s))

    t = copy.deepcopy(t0)
    t["tn"], t["td"] = 1001, 1000
    emit("threshold-raised", t, "threshold 1.001, table unchanged; tile A", "refused: coverage", tile=A.tile)

    # ---- malformed ----
    def malformed(name, what, edit):
        t = copy.deepcopy(t0)
        body = edit(t)
        emit(name, t, what, "refused when read", body=body if isinstance(body, str) else text(t))

    def neg(t):
        line, piece, weight, f = t["rows"][5]
        t["rows"][5] = (line, piece, -weight, f)
    malformed("malformed-negative-weight", "the weight of row 6 negated", neg)

    def zero(t):
        line, piece, weight, f = t["rows"][5]
        t["rows"][5] = (line, piece, 0, f)
    malformed("malformed-zero-weight", "the weight of row 6 set to 0", zero)

    def badpiece(t):
        line, piece, weight, f = t["rows"][5]
        t["rows"][5] = (line, t["ns"], weight, f)
    malformed("malformed-piece-index", "row 6 names piece %d, one past the last" % t0["ns"], badpiece)

    def bigshift(t):
        line, piece, weight, f = t["rows"][300]
        t["rows"][300] = (line, piece, weight, (257,) + tuple(f[1:]))
    malformed("malformed-shift-large", "row 301: a shift value of 257/128, above the format's limit of 2", bigshift)

    def zeroden(t):
        t["td"] = 0
    malformed("malformed-zero-denominator", "threshold denominator 0", zeroden)

    def side13(t):
        t["K"] = 13
    malformed("malformed-side-13", "K = 13 in the header, pieces still ending at 7", side13)

    def side15(t):
        t["K"] = 15
    malformed("malformed-side-15", "K = 15 in the header, pieces still ending at 7", side15)
    malformed("malformed-truncated", "the file cut in the middle of row 4,000", lambda t: "\n".join(text(t).split("\n")[:4003]) + "\n12 3")
    def fraction(t):
        lines = text(t).split("\n")
        tokens = lines[4 + 5].split(" ")
        tokens[2] += ".5"
        lines[4 + 5] = " ".join(tokens)
        return "\n".join(lines)
    malformed("malformed-fraction", "the weight of row 6 written with a decimal point", fraction)

    # ---- the side, for a checker that takes one on its command line: the file is the original ----
    for name, side, xs in (("side-1401", Fraction(1401, 100), None), ("side-15", Fraction(15), None)):
        tabs = rc.load(path, side)
        fts = rc.to_float(tabs)
        half = float(side) / 2
        low = None
        for _ in range(300):
            tt = rng.uniform(0.05, 1.0)
            wall = (1 + tt) / (2 * math.hypot(1.0, tt))
            x, y = half, rng.uniform(wall, half)
            v = rc.claim_float(fts, x, y, tt)
            if low is None or v < low[0]:
                low = (v, x, y, tt)
        s = Fraction(round(math.tan(math.atan(low[3]) / 2) * q40), q40)
        emit(name, t0, "side %s in place of 14, table unchanged (the source's format cannot state it)" % side, "refused: coverage",
             tile=(side / 2, Fraction(round(low[2] * q40), q40), s), side=side)

    # ---- the directions of one row: the two lists of seven shift values exchanged, so that the row's shift
    # is the mirror image of the one written. Made after everything that draws random numbers, so that the
    # tables above do not depend on it.
    def mirror_variants(ri):
        def v(t, ri):
            line, piece, weight, f = t["rows"][ri]
            g = tuple(f[7:]) + tuple(f[:7])
            if g == tuple(f):
                return None
            t["rows"][ri] = (line, piece, weight, g)
            return ()
        return [v]

    try_rows(A, "chirality", "row %d: the two lists of seven shift values exchanged; the mass is the original's", mirror_variants)

    # ---- further tables that fail at the mass or when read; they draw no random numbers ----
    t = copy.deepcopy(t0)
    t["rows"].insert(1, t["rows"][0])
    emit("mass-row-added", t, "row 1 written twice", "refused at the mass check")
    t = copy.deepcopy(t0)
    t["rows"] = [(line, piece, weight + (weight + 9999) // 10000, f) for line, piece, weight, f in t["rows"]]
    emit("mass-weights-raised", t, "every weight raised by one part in 10,000, rounded up", "refused at the mass check")

    def unordered(t):
        t["heights"][10], t["heights"][11] = t["heights"][11], t["heights"][10]
    malformed("malformed-heights-unordered", "two neighbouring heights exchanged in the list of heights", unordered)

    def more_rows(t):
        lines = text(t).split("\n")
        assert lines[3] == str(len(t["rows"]))
        lines[3] = str(len(t["rows"]) + 1)
        return "\n".join(lines)

    malformed("malformed-row-count", "the number of rows given as one more than there are", more_rows)

    def odd_unit(t):
        t["U"] = 21
    malformed("malformed-odd-unit", "U = 21 in the header, the positions unchanged", odd_unit)

    # ---- a smaller side: not a control. The rows keep their distances from the walls and their images
    # overlap more at the middle, so the table may well remain a certificate, of a weaker statement. The
    # evaluator looks for a tile below the threshold and the result is recorded, whatever it is.
    side = Fraction(1399, 100)
    tabs = rc.load(path, side)
    fts = rc.to_float(tabs)
    half = float(side) / 2
    low = None
    for i in range(2000):
        tt = rng.uniform(1e-4, 1.0)
        wall = (1 + tt) / (2 * math.hypot(1.0, tt))
        x = rng.uniform(half - 1.0, half) if i % 2 else rng.uniform(wall, half)
        y = rng.uniform(half - 1.0, half) if i % 4 < 2 else rng.uniform(wall, half)
        v = rc.claim_float(fts, x, y, tt)
        if low is None or v < low[0]:
            low = (v, x, y, tt)
    controls["side-1399"] = {
        "what": "side 1399/100 in place of 14, table unchanged (the source's format cannot state it)",
        "expect": "none: not shown to be a non-certificate",
        "side": str(side),
        "tiles_sampled": 2000,
        "least_claim_float": low[0],
        "least_at": {"x": low[1], "y": low[2], "t": low[3]},
        "below_threshold_found": low[0] < float(theta),
    }
    print("%-28s side 1399/100: least claim of 2000 sampled tiles %.9f at x %.6f y %.6f t %.6f; below the threshold: %s" % (
        "side-1399", low[0], low[1], low[2], low[3], low[0] < float(theta)))

    with open(os.path.join(out_dir, "controls.json"), "w") as fh:
        json.dump(controls, fh, indent=1)
        fh.write("\n")
    print("controls written:", len(controls))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
