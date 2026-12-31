"""Damaged copies of the witness of issue 1526, each with a reason it must be refused.

For the controls that damage coverage, the reason is a tile, found by the clean-room
evaluator r1526_claim.py, whose exact claim from the damaged table is below the
threshold: the table is then not a certificate, and a sound verifier refuses it.

Controls written (OUTDIR/NAME.json, and OUTDIR/controls.json with what each is):

  slab-K    for each of the eight ranges of slope the verifier treats apart, the tile
            of least claim found there by r1526_scan.py, and the weight of the row
            that gives it most lowered until that tile's exact claim is between
            1 - 2/10000 and 1 - 1/10000.
  row-removed      the row that gives the least tile most, removed.
  shift-altered    one of the 14 values of one shifted row changed, chosen so that a
                   known tile falls below 1.
  side-raised      the side raised by 1/512 (and by 1/256), rows unchanged.
  threshold-raised the threshold set to 1001/1000, above the least claim of r1526_scan.py.
  threshold-sharp  the threshold set to 5001/5000, still above it.
  chirality        the values at (a, b) and (-a, b) exchanged in every shifted row.
  mass-above       one weight raised until eight times the mass is at least 57.
  mass-equal       one weight raised until eight times the mass is exactly 57, if the
                   arithmetic allows; otherwise not written.
  malformed-*      a negative weight, an empty interval, a fractional coordinate, a
                   missing field: refused when read.
  unknown-field    one extra field at the top and one in a row; a strictness probe,
                   not a soundness control: the table is otherwise the original.
  tightest         only if LOCAL.json, the output of r1526_local.py, is given: the tile
                   of least claim it found, and the weight of the row that gives it most
                   lowered until that tile's exact claim is between 1 - 2/100000 and
                   1 - 1/100000.

Run: python3 -I r1526_mutate.py WITNESS.json SCAN.json OUTDIR [LOCAL.json]
"""

from __future__ import annotations

import copy
import hashlib
import json
import math
import os
import sys
from fractions import Fraction

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import r1526_claim as rc  # noqa: E402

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
        if not cand:
            print("slab", k, "no tile from the scan")
            continue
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
        write(f"slab-{k}", w, f"row {ri} weight lowered by {dnum}/{orig['weight_denom']}; a tile with slope in ({t0}, {t1}] claims less than 1", rec)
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

    # side raised: look for a deficient tile among the low tiles, moved with the middle of the board
    for name, num, den in (("side-raised-512", 2 * orig["side_num"] + 1, 2 * orig["side_den"]),
                           ("side-raised-256", orig["side_num"] + 1, orig["side_den"])):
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
    assert Fraction(rec["claim"]) < Fraction(1001, 1000)
    write("threshold-raised", w, "threshold 1001/1000; 57 * 1001/1000 is above the mass, and a known tile claims less than 1001/1000", rec)
    w = copy.deepcopy(orig)
    w["threshold_num"], w["threshold_den"] = 5001, 5000
    assert Fraction(rec["claim"]) < Fraction(5001, 5000)
    write("threshold-sharp", w, "threshold 5001/5000 = 1.0002, above the least claim of r1526_scan.py, 1.000156", rec)

    # chirality
    w = copy.deepcopy(orig)
    for sg in w["segments"]:
        sg["f_pos"], sg["f_neg"] = sg["f_neg"], sg["f_pos"]
    mt = table_of(w)
    best = min(((rc.claim_exact(mt, tx, ty, ts), tx, ty, ts) for _v, tx, ty, ts in tiles[:120]), key=lambda r: r[0])
    rec = tile_record(mt, *best[1:]) if best[0] < 1 else None
    write("chirality", w, "f_pos and f_neg exchanged in every row" + ("" if rec else "; no deficient tile found among the tiles tried, least " + str(float(best[0]))), rec)

    # mass
    m8 = 8 * sum(Fraction(sg["weight_num"], orig["weight_denom"]) * Fraction(sg["b_num"] - sg["a_num"], orig["coord_denom"]) for sg in orig["segments"])
    gap = 57 - m8
    i0 = max(range(len(orig["segments"])), key=lambda i: orig["segments"][i]["b_num"] - orig["segments"][i]["a_num"])
    unit = 8 * Fraction(1, orig["weight_denom"]) * Fraction(orig["segments"][i0]["b_num"] - orig["segments"][i0]["a_num"], orig["coord_denom"])
    d_above = math.floor(gap / unit) + 1
    w = copy.deepcopy(orig)
    w["segments"][i0]["weight_num"] += d_above
    write("mass-above", w, f"row {i0} weight raised by {d_above}/{orig['weight_denom']}: eight times the mass is 57 + {m8 + d_above * unit - 57}")
    # exactly 57: find a row whose unit divides the gap
    for i, sg in enumerate(orig["segments"]):
        u = 8 * Fraction(1, orig["weight_denom"]) * Fraction(sg["b_num"] - sg["a_num"], orig["coord_denom"])
        if (gap / u).denominator == 1:
            w = copy.deepcopy(orig)
            w["segments"][i]["weight_num"] += int(gap / u)
            write("mass-equal", w, f"row {i} weight raised by {int(gap / u)}/{orig['weight_denom']}: eight times the mass is exactly 57")
            break
    else:
        print("mass-equal: no row's weight unit divides the gap; not written")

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
        write("tightest", w, f"row {ri} weight lowered by {dnum}/{orig['weight_denom']}; the least tile found by r1526_local.py claims less than 1", rec)

    with open(os.path.join(outdir, "controls.json"), "w") as fh:
        json.dump(controls, fh, indent=1)
        fh.write("\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
