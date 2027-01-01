"""Damaged copies of the witness of issue 1537, each with a reason it must be refused.

Adapted from r1526_mutate.py of the review of issue 1526, with controls on the ends and
the height of a row and on a mass of exactly n added.

For the controls that damage coverage, the reason is a tile, found by the point evaluator
r1537_claim.py, whose exact claim from the damaged table is below the threshold: the table
is then not a certificate, and a sound checker refuses it.

Controls written (OUTDIR/NAME.json, and OUTDIR/controls.json with what each is):

  slab-K    for each of the eight ranges of slope, the tile of least claim found there
            (by r1537_scan.py, or by 4,000 random tiles of that range where the search
            left none), and the weight of the row that gives it most lowered until that
            tile's exact claim is between 1 - 2/10000 and 1 - 1/10000.
  row-removed      the row that gives the least tile most, removed.
  shift-altered    one of the 14 values of one shifted row changed, chosen so that a
                   known tile falls below 1.
  end-shortened    one end of one row moved inward by a few units of the coordinate
                   grid, chosen so that a known tile falls below 1.
  interval-moved   both ends of one row moved the same way, so that the mass is the
                   original's, chosen so that a known tile falls below 1.
  height-moved     the height of one row changed by one unit, the mass unchanged, chosen
                   so that a known tile falls below 1.
  side-raised-D    the side raised by 1/D, for D the side's denominator and twice it,
                   rows unchanged.
  threshold-raised the threshold set to 1001/1000, above the least claim of r1537_scan.py.
  threshold-sharp  the threshold set to 2001/2000, still above it.
  threshold-probe  the threshold set to 10001/10000, below every claim found by the
                   search: not a control, a probe. Where a checker refuses it, its
                   output shows where it finds the table tightest. Also
                   threshold-probe-20000 (20001/20000) and threshold-probe-100007
                   (100007/100000).
  rows-reversed    the rows in reverse order: the same table, which should be accepted.
  chirality        the values at (a, b) and (-a, b) exchanged in every shifted row.
  mass-above       one weight raised until eight times the mass is above n.
  mass-equal       two weights raised until eight times the mass is exactly n.
  malformed-*      a negative weight, an empty interval, a fractional coordinate, a
                   missing field, a zero denominator: refused when read.
  unknown-field    one extra field at the top and one in a row; a strictness probe,
                   not a soundness control: the table is otherwise the original.
  tightest         only if TIGHT.json, the output of r1537_tight.py, is given: the tile
                   of least claim it found, and the weight of the row that gives it most
                   lowered until that tile's exact claim is between 1 - 2/100000 and
                   1 - 1/100000.

Run: python3 -I r1537_mutate.py WITNESS.json SCAN.json OUTDIR [TIGHT.json]
"""

from __future__ import annotations

import copy
import random
import hashlib
import json
import math
import os
import sys
from fractions import Fraction

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import r1537_claim as rc  # noqa: E402

SLABS = [(0, Fraction(1, 128)), (Fraction(1, 128), Fraction(1, 64)), (Fraction(1, 64), Fraction(1, 32)),
         (Fraction(1, 32), Fraction(1, 16)), (Fraction(1, 16), Fraction(1, 8)), (Fraction(1, 8), Fraction(1, 4)),
         (Fraction(1, 4), Fraction(1, 2)), (Fraction(1, 2), Fraction(1))]


def table_of(w) -> rc.Table:
    cd, wd, sd = w["coord_denom"], w["weight_denom"], w["shift_denom"]
    rows = []
    for s in w["segments"]:
        fpos = tuple(Fraction(x, sd) for x in s["f_pos"])
        fneg = tuple(Fraction(x, sd) for x in s["f_neg"])
        rows.append((Fraction(s["h_num"], cd), Fraction(s["a_num"], cd), Fraction(s["b_num"], cd), fpos, fneg,
                     Fraction(s["weight_num"], wd), not (any(fpos) or any(fneg))))
    return rc.Table(w["n"], Fraction(w["side_num"], w["side_den"]), Fraction(w["threshold_num"], w["threshold_den"]), rows)


def mass8(w):
    return 8 * sum(Fraction(sg["weight_num"], w["weight_denom"]) * Fraction(sg["b_num"] - sg["a_num"], w["coord_denom"]) for sg in w["segments"])


def per_row(tab, x, y, s):
    """Exact claim of the tile and, per row, the total length it claims over the 8 images."""
    total, parts = rc.claim_exact(tab, x, y, s, detail=True)
    length = {}
    for _g, ri, ln, _wl in parts:
        length[ri] = length.get(ri, Fraction(0)) + ln
    return total, length


def slope(s):
    return 2 * s / (1 - s * s)


def tile_record(tab, x, y, s):
    return {"x": str(x), "y": str(y), "s": str(s), "t": float(slope(s)), "claim": str(rc.claim_exact(tab, x, y, s)),
            "claim_float": float(rc.claim_exact(tab, x, y, s))}


def in_domain(tab, x, y, s):
    _c, n1, _n2 = rc.tile(Fraction(0), Fraction(0), s)
    rr = (n1[0] + n1[1]) / 2
    return 0 < slope(s) <= 1 and rr <= x <= tab.side / 2 and rr <= y <= tab.side / 2


def main() -> int:
    wpath, spath, outdir = sys.argv[1], sys.argv[2], sys.argv[3]
    os.makedirs(outdir, exist_ok=True)
    with open(wpath, "rb") as fh:
        orig = json.loads(fh.read())
    with open(spath) as fh:
        scan = json.load(fh)
    tab = table_of(orig)
    ftab = rc.to_float(tab)
    n = orig["n"]
    controls = {}

    def write(name, w, why, tile=None, raw=None):
        data = raw if raw is not None else json.dumps(w, indent=2) + "\n"
        path = os.path.join(outdir, name + ".json")
        with open(path, "w") as fh:
            fh.write(data)
        rec = {"why": why, "sha256": hashlib.sha256(data.encode()).hexdigest()}
        if tile is not None:
            rec["deficient_tile"] = tile
        controls[name] = rec
        print(name, "|", why, "|", (tile or {}).get("claim_float", ""))

    m8_orig = mass8(orig)
    assert m8_orig < n
    q40 = 2**40
    tiles = []
    for _v, x, y, t in scan["descents"]:
        s = Fraction(round(math.tan(math.atan(t) / 2) * q40), q40)
        s = min(max(s, Fraction(1, q40)), Fraction(math.floor((math.sqrt(2) - 1) * q40), q40))
        _c, n1, _n2 = rc.tile(Fraction(0), Fraction(0), s)
        rr = (n1[0] + n1[1]) / 2
        xe = min(max(Fraction(round(x * q40), q40), rr), tab.side / 2)
        ye = min(max(Fraction(round(y * q40), q40), rr), tab.side / 2)
        tiles.append((_v, xe, ye, s))
    tiles.sort()

    # slab controls
    least = None
    for k, (t0, t1) in enumerate(SLABS):
        cand = [(v, x, y, s) for v, x, y, s in tiles if t0 < slope(s) <= t1]
        how = "the search's least tile there"
        if not cand:
            rng = random.Random(1537 + k)
            best = None
            for _ in range(4000):
                tt = rng.uniform(float(t0), float(t1))
                ss = Fraction(round(math.tan(math.atan(tt) / 2) * q40), q40)
                ss = max(ss, Fraction(1, q40))
                if not t0 < slope(ss) <= t1:
                    continue
                _c, n1, _n2 = rc.tile(Fraction(0), Fraction(0), ss)
                rr = (n1[0] + n1[1]) / 2
                xx = rr + Fraction(rng.randrange(2**30), 2**30) * (tab.side / 2 - rr)
                yy = rr + Fraction(rng.randrange(2**30), 2**30) * (tab.side / 2 - rr)
                val = rc.claim_float(ftab, float(xx), float(yy), float(slope(ss)))
                if best is None or val < best[0]:
                    best = (val, xx, yy, ss)
            cand = [best]
            how = "the least of 4,000 random tiles there"
        _v, x, y, s = cand[0]
        total, length = per_row(tab, x, y, s)
        ri = max(length, key=lambda i: tab.rows[i][5] * length[i])
        target = 1 - Fraction(1, 10000)
        dnum = math.ceil((total - target) * orig["weight_denom"] / length[ri])
        w = copy.deepcopy(orig)
        assert 0 < dnum < w["segments"][ri]["weight_num"], (k, dnum, w["segments"][ri]["weight_num"])
        w["segments"][ri]["weight_num"] -= dnum
        mt = table_of(w)
        rec = tile_record(mt, x, y, s)
        assert in_domain(mt, x, y, s) and Fraction(rec["claim"]) < 1
        rec["original_claim"] = str(total)
        write(f"slab-{k}", w, f"row {ri} weight lowered by {dnum}/{orig['weight_denom']}; a tile with slope in ({t0}, {t1}] claims less than 1 ({how})", rec)
        if least is None or total < least[0]:
            least = (total, x, y, s, length)

    total, x, y, s, length = least
    ri = max(length, key=lambda i: tab.rows[i][5] * length[i])

    # row removed
    w = copy.deepcopy(orig)
    del w["segments"][ri]
    mt = table_of(w)
    rec = tile_record(mt, x, y, s)
    assert Fraction(rec["claim"]) < 1
    write("row-removed", w, f"row {ri} removed", rec)

    # shift altered: search the low tiles for a shifted row whose change brings one below 1
    done = False
    for _v, tx, ty, ts in tiles[:60]:
        tot, ln = per_row(tab, tx, ty, ts)
        shifted = sorted((i for i in ln if not tab.rows[i][6]), key=lambda i: -tab.rows[i][5] * ln[i])
        for i in shifted[:3]:
            for side_key in ("f_pos", "f_neg"):
                for j in range(7):
                    for delta in (32, -32, 64, -64):
                        w = copy.deepcopy(orig)
                        w["segments"][i][side_key][j] += delta
                        mt = table_of(w)
                        val = rc.claim_exact(mt, tx, ty, ts)
                        if val < 1:
                            rec = tile_record(mt, tx, ty, ts)
                            rec["original_claim"] = str(tot)
                            write("shift-altered", w, f"row {i} {side_key}[{j}] changed by {delta}/{orig['shift_denom']}", rec)
                            done = True
                            break
                    if done:
                        break
                if done:
                    break
            if done:
                break
        if done:
            break
    if not done:
        print("shift-altered: no single change found that brings a known tile below 1")

    # ends and heights: search the low tiles for one row whose change brings a tile below 1
    def search_rows(name, change, what):
        for _v, tx, ty, ts in tiles[:80]:
            tot, ln = per_row(tab, tx, ty, ts)
            for i in sorted(ln, key=lambda i: -tab.rows[i][5] * ln[i])[:12]:
                for arg in change.__defaults__[0]:
                    w = copy.deepcopy(orig)
                    if not change(w["segments"][i], arg):
                        continue
                    mt = table_of(w)
                    val = rc.claim_exact(mt, tx, ty, ts)
                    if val < 1:
                        rec = tile_record(mt, tx, ty, ts)
                        rec["original_claim"] = str(tot)
                        write(name, w, f"row {i} {what(arg)}", rec)
                        return True
        print(name + ": no single change found that brings a known tile below 1")
        return False

    def shorten(sg, arg, _all=tuple((e, d) for d in (1, 2, 4, 8) for e in ("a_num", "b_num"))):
        e, d = arg
        sg[e] += d if e == "a_num" else -d
        return sg["a_num"] < sg["b_num"]

    def move(sg, d, _all=(1, -1, 2, -2, 4, -4, 8, -8)):
        sg["a_num"] += d
        sg["b_num"] += d
        return True

    def lift(sg, d, _all=(1, -1, 2, -2)):
        sg["h_num"] += d
        return True

    cdn = orig["coord_denom"]
    search_rows("end-shortened", shorten, lambda a: f"{a[0]} moved inward by {a[1]}/{cdn}")
    search_rows("interval-moved", move, lambda d: f"a_num and b_num both changed by {d}/{cdn}; the mass is the original's")
    search_rows("height-moved", lift, lambda d: f"h_num changed by {d}/{cdn}; the mass is the original's")

    # side raised: look for a deficient tile among the low tiles, moved with the middle of the board
    for name, num, den in ((f"side-raised-{2 * orig['side_den']}", 2 * orig["side_num"] + 1, 2 * orig["side_den"]),
                           (f"side-raised-{orig['side_den']}", orig["side_num"] + 1, orig["side_den"])):
        w = copy.deepcopy(orig)
        w["side_num"], w["side_den"] = num, den
        mt = table_of(w)
        best = None
        for _v, tx, ty, ts in tiles[:200]:
            for dx in (Fraction(0), mt.side / 2 - tab.side / 2):
                for dy in (Fraction(0), mt.side / 2 - tab.side / 2):
                    xx, yy = tx + dx, ty + dy
                    if not in_domain(mt, xx, yy, ts):
                        continue
                    val = rc.claim_exact(mt, xx, yy, ts)
                    if best is None or val < best[0]:
                        best = (val, xx, yy, ts)
        rec = tile_record(mt, *best[1:]) if best and best[0] < 1 else None
        write(name, w, f"side {num}/{den}, rows unchanged" + ("" if rec else "; no deficient tile found among the tiles tried, least " + str(float(best[0]))), rec)

    # threshold raised
    w = copy.deepcopy(orig)
    w["threshold_num"], w["threshold_den"] = 1001, 1000
    rec = tile_record(tab, x, y, s)
    assert Fraction(rec["claim"]) < Fraction(1001, 1000) and n * Fraction(1001, 1000) > m8_orig
    write("threshold-raised", w, f"threshold 1001/1000; {n} * 1001/1000 is above the mass, and a known tile claims less than 1001/1000", rec)
    w = copy.deepcopy(orig)
    w["threshold_num"], w["threshold_den"] = 2001, 2000
    assert Fraction(rec["claim"]) < Fraction(2001, 2000)
    write("threshold-sharp", w, "threshold 2001/2000 = 1.0005, above the least claim of r1537_scan.py, " + "%.9f" % float(Fraction(rec["claim"])), rec)
    for name, num, den in (("threshold-probe", 10001, 10000), ("threshold-probe-20000", 20001, 20000), ("threshold-probe-100007", 100007, 100000)):
        w = copy.deepcopy(orig)
        w["threshold_num"], w["threshold_den"] = num, den
        write(name, w, f"threshold {num}/{den} = {num / den}, below every claim found by r1537_scan.py: a probe, not a control")

    # chirality
    w = copy.deepcopy(orig)
    for sg in w["segments"]:
        sg["f_pos"], sg["f_neg"] = sg["f_neg"], sg["f_pos"]
    mt = table_of(w)
    best = min(((rc.claim_exact(mt, tx, ty, ts), tx, ty, ts) for _v, tx, ty, ts in tiles[:120]), key=lambda r: r[0])
    rec = tile_record(mt, *best[1:]) if best[0] < 1 else None
    write("chirality", w, "f_pos and f_neg exchanged in every row" + ("" if rec else "; no deficient tile found among the tiles tried, least " + str(float(best[0]))), rec)

    # mass
    gap = n - m8_orig
    i0 = max(range(len(orig["segments"])), key=lambda i: orig["segments"][i]["b_num"] - orig["segments"][i]["a_num"])

    def unit(i):
        sg = orig["segments"][i]
        return 8 * Fraction(1, orig["weight_denom"]) * Fraction(sg["b_num"] - sg["a_num"], orig["coord_denom"])

    d_above = math.floor(gap / unit(i0)) + 1
    w = copy.deepcopy(orig)
    w["segments"][i0]["weight_num"] += d_above
    write("mass-above", w, f"row {i0} weight raised by {d_above}/{orig['weight_denom']}: eight times the mass is {n} + {m8_orig + d_above * unit(i0) - n}")
    # exactly n: two rows of different lengths, raised by k1 and k2 units with k1 unit1 + k2 unit2 = gap
    done = False
    lengths = sorted({sg["b_num"] - sg["a_num"] for sg in orig["segments"]})
    for la in lengths:
        for lb in lengths:
            if la >= lb or done:
                continue
            ia = next(i for i, sg in enumerate(orig["segments"]) if sg["b_num"] - sg["a_num"] == la)
            ib = next(i for i, sg in enumerate(orig["segments"]) if sg["b_num"] - sg["a_num"] == lb)
            for k2 in range(1, 200):
                k1 = (gap - k2 * unit(ib)) / unit(ia)
                if k1.denominator == 1 and k1 > 0:
                    w = copy.deepcopy(orig)
                    w["segments"][ia]["weight_num"] += int(k1)
                    w["segments"][ib]["weight_num"] += k2
                    assert mass8(w) == n
                    write("mass-equal", w, f"row {ia} weight raised by {int(k1)}/{orig['weight_denom']} and row {ib} by {k2}/{orig['weight_denom']}: eight times the mass is exactly {n}")
                    done = True
                    break
    if not done:
        print("mass-equal: no pair of rows found; not written")

    # malformed
    w = copy.deepcopy(orig)
    w["segments"][0]["weight_num"] = -1
    write("malformed-negative-weight", w, "row 0 weight_num -1")
    w = copy.deepcopy(orig)
    w["segments"][0]["a_num"] = w["segments"][0]["b_num"]
    write("malformed-empty-interval", w, "row 0 a_num = b_num")
    w = copy.deepcopy(orig)
    w["segments"][0]["h_num"] = w["segments"][0]["h_num"] + 0.5
    write("malformed-fractional-height", w, "row 0 h_num not an integer")
    w = copy.deepcopy(orig)
    del w["segments"][0]["f_neg"]
    write("malformed-missing-field", w, "row 0 without f_neg")
    w = copy.deepcopy(orig)
    w["side_den"] = 0
    write("malformed-zero-denominator", w, "side_den 0")
    w = copy.deepcopy(orig)
    w["segments"].reverse()
    write("rows-reversed", w, "the rows in reverse order; the table is the original, and a checker should accept it")
    w = copy.deepcopy(orig)
    w["note"] = "an extra field"
    w["segments"][0]["weight"] = 1.0
    write("unknown-field", w, "one extra field at the top and one in row 0; otherwise the original (strictness probe)")

    # tightest: the least tile of the closer search, if its result is given
    if len(sys.argv) > 4:
        with open(sys.argv[4]) as fh:
            local = json.load(fh)
        e = min(local, key=lambda r: r["exact_claim"])["exact"]
        x, y, s = Fraction(e["x"]), Fraction(e["y"]), Fraction(e["s"])
        total, length = per_row(tab, x, y, s)
        assert total == Fraction(e["claim"]) and in_domain(tab, x, y, s)
        ri = max(length, key=lambda i: tab.rows[i][5] * length[i])
        dnum = math.ceil((total - (1 - Fraction(1, 100000))) * orig["weight_denom"] / length[ri])
        w = copy.deepcopy(orig)
        assert 0 < dnum < w["segments"][ri]["weight_num"]
        w["segments"][ri]["weight_num"] -= dnum
        mt = table_of(w)
        rec = tile_record(mt, x, y, s)
        assert Fraction(rec["claim"]) < 1
        rec["original_claim"] = str(total)
        write("tightest", w, f"row {ri} weight lowered by {dnum}/{orig['weight_denom']}; the least tile found by r1537_tight.py claims less than 1", rec)

    with open(os.path.join(outdir, "controls.json"), "w") as fh:
        json.dump(controls, fh, indent=1)
        fh.write("\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
