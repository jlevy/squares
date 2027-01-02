"""Altered copies of one table of issue 1550, each with a reason it must be refused.

    python3 -I r1550_mutate.py TABLE.dat TREE SCAN.json OUTDIR

For an alteration that damages coverage, the reason is a tile, found with the point
evaluator r1550_claim.py, whose exact claim from the altered table is below the
table's threshold: the altered table is then not a certificate, and a sound checker
refuses it. For an alteration of the mass, the reason is the exact mass. A malformed
file must be refused when read.

Each control NAME is written as NAME.dat (the author's format) and, where this
lane's reader accepts it, NAME.json (for r1550_cover; the threshold there is the
least fraction above the stated one that the reader of r1550_cover accepts, as for
the unaltered tables). OUTDIR/controls.json says what each is, which tile refutes
it, and which tree file goes with it.

Controls:

  weight-lowered    the tile of least claim that r1550_scan.py found, and the weight of
                    the row that gives it most lowered until that tile's exact claim is
                    between 2/10000 and 1/10000 below the threshold.
  weights-scaled    every weight multiplied by one factor below 1 (rounded down), so that
                    the same tile falls at least 1/10000 below the threshold.
  rows-removed      the rows that give that tile most, removed one after another until
                    its exact claim is below the threshold.
  shift-altered     one of the 14 values of one shifted row changed, so that a known tile
                    falls below the threshold.
  height-moved      one height moved by a few units of 1/U, rows unchanged, so that a
                    known tile falls below the threshold. The author's starting boxes
                    depend on the heights, so his tree no longer fits.
  threshold-raised  the threshold set 1/10000 above the least claim found. The mass
                    inequality still holds.
  side-raised-1     the side raised by 1/1024 with the rows where they were. In the
                    author's format the half side must be a multiple of 1/U, so U is
                    doubled to 2048, every height and end is doubled, and one piece
                    without rows is added from the old half side to the new.
  side-raised-4     the side raised by 4/1024, U unchanged, one piece without rows added.
                    For both, a tile below the threshold is searched for; if none is
                    found the control says so and is a probe, not a control.
  mass-above        one weight raised until the mass is above n times the threshold.
  mass-equal        the threshold raised to the next multiple of 2^-19 for which weights
                    can be raised to make the mass exactly n times it. Every claim only
                    grows, so only the strictness of the mass inequality refuses it.
  threshold-overflow  n = 1 and the threshold 2^38: "one unit square does not fit" is
                    false, and the mass inequality holds trivially. A test of the bounds
                    a reader puts on the threshold.
  malformed-*       a negative weight, a piece index out of range, heights that do not
                    increase, an odd SIDE, a U that is not a power of two, a file cut
                    short, a token that is not an integer, numbers after the end.
  rows-reversed     the rows in reverse order: the same table, which should be accepted.
  tree-done, tree-empty   the unaltered table with a tree that says "done" at every box,
                    and with an empty tree: controls on what the author's program does
                    with a tree that is wrong. Not for r1550_cover, which reads no tree.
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

import numpy as np
from scipy.optimize import minimize

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import r1550_claim as rc  # noqa: E402
from r1550_convert import convert  # noqa: E402
from r1550_mass import facts, read  # noqa: E402

Q40 = 2**40


def tab_of(t: dict) -> rc.Table:
    u, wden = t["u"], t["wden"]
    rows = []
    for line, piece, w, f in t["rows"]:
        fpos = tuple(Fraction(v, 128) for v in f[:7])
        fneg = tuple(Fraction(v, 128) for v in f[7:])
        rows.append((Fraction(t["heights"][line], u), Fraction(t["ends"][piece], u), Fraction(t["ends"][piece + 1], u), fpos, fneg, Fraction(w, wden), not any(f)))
    return rc.Table(t["n"], Fraction(t["side"], u), Fraction(t["tn"], t["td"]), rows)


def dat_text(t: dict) -> str:
    out = [f"{t['side']} {t['u']} {len(t['heights'])} {len(t['ends']) - 1} {t['wden']}", " ".join(map(str, t["heights"])), " ".join(map(str, t["ends"])), str(len(t["rows"]))]
    for line, piece, w, f in t["rows"]:
        out.append(f"{line} {piece} {w} " + " ".join(map(str, f)))
    out.append(f"{t['n']} {t['tn']} {t['td']}")
    return "\n".join(out) + "\n"


def mass_of(t: dict) -> Fraction:
    return Fraction(8 * sum(w * (t["ends"][p + 1] - t["ends"][p]) for _l, p, w, _f in t["rows"]), t["wden"] * t["u"])


def slope(s):
    return 2 * s / (1 - s * s)


def big_r_exact(s):
    _c, n1, _n2 = rc.tile(Fraction(0), Fraction(0), s)
    return (n1[0] + n1[1]) / 2


def grid_tile(side: Fraction, x: float, y: float, t: float):
    """The tile on the 2^-40 grid nearest (x, y, t), moved into the domain."""
    s = Fraction(round(math.tan(math.atan(t) / 2) * Q40), Q40)
    s = min(max(s, Fraction(1, Q40)), Fraction(math.floor((math.sqrt(2) - 1) * Q40), Q40))
    rr = big_r_exact(s)
    xe = min(max(Fraction(round(x * Q40), Q40), rr), side / 2)
    ye = min(max(Fraction(round(y * Q40), Q40), rr), side / 2)
    return xe, ye, s


def per_row(tab, x, y, s):
    total, parts = rc.claim_exact(tab, x, y, s, detail=True)
    length: dict = {}
    for _g, ri, ln, _wl in parts:
        length[ri] = length.get(ri, Fraction(0)) + ln
    return total, length


def tile_record(tab, x, y, s, original=None):
    val = rc.claim_exact(tab, x, y, s)
    rr = big_r_exact(s)
    assert 0 < slope(s) <= 1 and rr <= x <= tab.side / 2 and rr <= y <= tab.side / 2
    rec = {
        "x": str(x), "y": str(y), "s": str(s),
        "at": ["%.15f" % float(x), "%.15f" % float(y), "%.15g" % float(slope(s))],
        "claim": str(val), "claim_float": float(val), "threshold_minus_claim": float(tab.theta - val),
        "below_threshold": val < tab.theta,
    }
    if original is not None:
        rec["claim_from_the_unaltered_table"] = float(original)
    return rec


def low_tiles(tab: rc.Table, seeds, count: int, rng: np.random.Generator, near_middle: bool):
    """Binary64 search for low tiles of a table: the seeds, random tiles, and descents from the lowest."""
    ft = rc.to_float(tab)
    half = float(tab.side) / 2

    def big_r(t):
        return (1 + t) / (2 * math.hypot(1.0, t))

    def clip(p):
        t = min(max(math.exp(p[2]), 2.0**-30), 1.0)
        r = big_r(t)
        return min(max(p[0], r), half), min(max(p[1], r), half), t

    cand = [(rc.claim_float(ft, x, y, t), x, y, t) for x, y, t in seeds]
    for _ in range(count):
        t = rng.uniform(0, 1) if rng.random() < 0.5 else 2.0 ** rng.uniform(-20, 0)
        r = big_r(t)
        x, y = rng.uniform(r, half), rng.uniform(r, half)
        u = rng.random()
        if near_middle:
            if u < 0.4:
                x = half - rng.uniform(0, 0.75)
            elif u < 0.8:
                y = half - rng.uniform(0, 0.75)
            if u > 0.6:
                x = half - rng.uniform(0, 0.75)
        elif u < 0.2:
            x = r
        elif u < 0.4:
            y = r
        cand.append((rc.claim_float(ft, x, y, t), x, y, t))
    cand.sort()
    starts = []
    for p in cand:
        if all(abs(p[1] - q[1]) + abs(p[2] - q[2]) + abs(math.log(p[3] / q[3])) > 0.02 for q in starts):
            starts.append(p)
        if len(starts) == 24:
            break
    found = []
    for _v, x, y, t in starts:
        res = minimize(lambda p: rc.claim_float(ft, *clip(p)), np.array([x, y, math.log(t)]), method="Nelder-Mead", options={"xatol": 1e-9, "fatol": 1e-12, "maxiter": 500})
        found.append((float(res.fun), *clip(res.x)))
    found.sort()
    return found


def main() -> int:
    dpath, tree, spath, outdir = sys.argv[1:5]
    os.makedirs(outdir, exist_ok=True)
    orig = read(dpath)
    assert not facts(orig)["problems"]
    with open(spath) as fh:
        scan = json.load(fh)
    tab = tab_of(orig)
    n, theta = orig["n"], Fraction(orig["tn"], orig["td"])
    rng = np.random.default_rng(1550 * 1000 + n)
    prng = random.Random(1550 * 1000 + n)
    controls: dict = {}

    def write(name, t, why, kind, tile=None, raw=None, tree_file=tree, probe=False):
        text = raw if raw is not None else dat_text(t)
        with open(os.path.join(outdir, name + ".dat"), "w", newline="") as fh:
            fh.write(text)
        rec = {"why": why, "kind": kind, "dat_sha256": hashlib.sha256(text.encode()).hexdigest(), "tree": tree_file, "probe": probe}
        if tile is not None:
            rec["deficient_tile"] = tile
        controls[name] = rec
        print(name, "|", kind, "|", why, "|", "" if tile is None else "claim %.9f, threshold minus claim %.3e" % (tile["claim_float"], tile["threshold_minus_claim"]))

    tiles = sorted((v, *grid_tile(tab.side, x, y, t)) for v, x, y, t in scan["descents"])
    exact = sorted((rc.claim_exact(tab, x, y, s), x, y, s) for _v, x, y, s in tiles[:12])
    least, x, y, s = exact[0]
    assert least >= theta, "the unaltered table has a tile below its threshold"
    total, length = per_row(tab, x, y, s)
    by_gift = sorted(length, key=lambda i: -tab.rows[i][5] * length[i])
    ri = by_gift[0]

    # weight-lowered
    target = theta - Fraction(1, 10000)
    dnum = math.ceil((total - target) * orig["wden"] / length[ri])
    t = copy.deepcopy(orig)
    k = 0
    left = dnum
    changed = []
    while left > 0:  # one row may not hold enough weight: go on to the next
        i = by_gift[k]
        line, piece, w, f = t["rows"][i]
        need = math.ceil((rc.claim_exact(tab_of(t), x, y, s) - target) * orig["wden"] / length[i])
        take = min(need, w - 1)
        t["rows"][i] = (line, piece, w - take, f)
        changed.append((i, take))
        left = 0 if take == need else 1
        k += 1
    rec = tile_record(tab_of(t), x, y, s, total)
    assert rec["below_threshold"]
    write("weight-lowered", t, "weights lowered: " + ", ".join(f"row {i} by {d}/{orig['wden']}" for i, d in changed), "coverage", rec)

    # weights-scaled
    factor = target / total
    t = copy.deepcopy(orig)
    t["rows"] = [(line, piece, max(1, math.floor(w * factor)), f) for line, piece, w, f in orig["rows"]]
    rec = tile_record(tab_of(t), x, y, s, total)
    assert rec["below_threshold"]
    write("weights-scaled", t, f"every weight multiplied by {float(factor):.9f} and rounded down", "coverage", rec)

    # rows-removed
    t = copy.deepcopy(orig)
    gone = []
    for i in by_gift:
        gone.append(i)
        t["rows"] = [r for j, r in enumerate(orig["rows"]) if j not in gone]
        if rc.claim_exact(tab_of(t), x, y, s) < theta:
            break
    rec = tile_record(tab_of(t), x, y, s, total)
    assert rec["below_threshold"]
    write("rows-removed", t, f"rows removed: {gone}", "coverage", rec)

    # threshold-raised
    t = copy.deepcopy(orig)
    t["tn"], t["td"] = math.ceil((least + Fraction(1, 10000)) * 10**9), 10**9
    rec = tile_record(tab_of(t), x, y, s, total)
    assert rec["below_threshold"] and mass_of(t) < n * Fraction(t["tn"], t["td"])
    write("threshold-raised", t, f"threshold {t['tn']}/{t['td']} in place of {orig['tn']}/{orig['td']}", "coverage", rec)

    # shift-altered and height-moved: try alterations against the low tiles, in binary64, and confirm exactly
    def first_deficient(make, options, what):
        for opt in options:
            t2 = make(opt)
            if t2 is None:
                continue
            ft2 = rc.to_float(tab_of(t2))
            for _v, tx, ty, ts in tiles[:40]:
                if rc.claim_float(ft2, float(tx), float(ty), float(slope(ts))) < float(theta) - 2e-5:
                    r2 = tile_record(tab_of(t2), tx, ty, ts, rc.claim_exact(tab, tx, ty, ts))
                    if r2["below_threshold"]:
                        return t2, opt, r2
        print(what, "| no alteration tried brought a known tile below the threshold; not written")
        return None, None, None

    shifted = []
    for _v, tx, ty, ts in tiles[:6]:
        _tot, ln = per_row(tab, tx, ty, ts)
        shifted += [i for i in sorted(ln, key=lambda i: -tab.rows[i][5] * ln[i]) if any(orig["rows"][i][3])][:4]
    opts = [(i, q, d) for i in dict.fromkeys(shifted) for q in range(14) for d in (64, -64, 128, -128)]
    prng.shuffle(opts)

    def alter_shift(opt):
        i, q, d = opt
        line, piece, w, f = orig["rows"][i]
        if abs(f[q] + d) > 256:
            return None
        t2 = copy.deepcopy(orig)
        g = list(f)
        g[q] += d
        t2["rows"][i] = (line, piece, w, tuple(g))
        return t2

    t2, opt, r2 = first_deficient(alter_shift, opts[:400], "shift-altered")
    if t2 is not None:
        write("shift-altered", t2, f"row {opt[0]}: value {opt[1]} of its 14 changed by {opt[2]}/128", "coverage", r2)

    hopts = [(i, d) for d in (4, -4, 8, -8, 2, -2, 16, -16, 1, -1) for i in range(len(orig["heights"]))]

    def move_height(opt):
        i, d = opt
        h = list(orig["heights"])
        h[i] += d
        if h[i] <= 0 or 2 * h[i] > orig["side"] or (i and h[i] <= h[i - 1]) or (i + 1 < len(h) and h[i] >= h[i + 1]):
            return None
        t2 = copy.deepcopy(orig)
        t2["heights"] = h
        return t2

    t2, opt, r2 = first_deficient(move_height, hopts, "height-moved")
    if t2 is not None:
        write("height-moved", t2, f"height {opt[0]} moved by {opt[1]}/{orig['u']}", "coverage", r2, tree_file=tree)

    # side raised
    seeds = [(float(tx), float(ty), float(slope(ts))) for _v, tx, ty, ts in tiles[:40]]
    for name, mult, add in (("side-raised-1", 2, 2), ("side-raised-4", 1, 4)):
        t2 = copy.deepcopy(orig)
        t2["u"] = orig["u"] * mult
        t2["side"] = orig["side"] * mult + add
        t2["heights"] = [h * mult for h in orig["heights"]]
        t2["ends"] = [e * mult for e in orig["ends"]] + [t2["side"] // 2]
        assert Fraction(t2["side"], t2["u"]) - Fraction(orig["side"], orig["u"]) == Fraction(add, 1024 * mult) * (1 if mult == 1 else 1)
        tb = tab_of(t2)
        assert mass_of(t2) == mass_of(orig)
        found = low_tiles(tb, [p for p in seeds if p[0] <= float(tb.side) / 2 and p[1] <= float(tb.side) / 2], 6000, rng, near_middle=True)
        best = None
        for v, fx, fy, ft_ in found[:8]:
            gx, gy, gs = grid_tile(tb.side, fx, fy, ft_)
            val = rc.claim_exact(tb, gx, gy, gs)
            if best is None or val < best[0]:
                best = (val, gx, gy, gs)
        rec = tile_record(tb, best[1], best[2], best[3])
        raised = Fraction(t2["side"], t2["u"]) - Fraction(orig["side"], orig["u"])
        if rec["below_threshold"]:
            write(name, t2, f"side {t2['side']}/{t2['u']}, raised by {raised}; rows where they were, one piece without rows added", "coverage", rec)
        else:
            write(name, t2, f"side {t2['side']}/{t2['u']}, raised by {raised}; rows where they were; NO tile below the threshold was found (least exact claim found {float(best[0]):.9f})", "probe", rec, probe=True)

    # mass-above
    m = mass_of(orig)
    i = max(range(len(orig["rows"])), key=lambda j: orig["ends"][orig["rows"][j][1] + 1] - orig["ends"][orig["rows"][j][1]])
    line, piece, w, f = orig["rows"][i]
    ln = orig["ends"][piece + 1] - orig["ends"][piece]
    d = math.floor((n * theta - m) * orig["wden"] * orig["u"] / (8 * ln)) + 1
    t = copy.deepcopy(orig)
    t["rows"][i] = (line, piece, w + d, f)
    assert mass_of(t) > n * theta and mass_of(t) - n * theta < Fraction(8 * ln, orig["wden"] * orig["u"]) + Fraction(1, 10**12)
    write("mass-above", t, f"row {i} weight raised by {d}/{orig['wden']}: mass minus n times the threshold is {float(mass_of(t) - n * theta):.3e}", "mass")

    # mass-equal
    lens = sorted({orig["ends"][p + 1] - orig["ends"][p] for _l, p, _w, _f in orig["rows"]})
    g = 0
    for v in lens:
        g = math.gcd(g, v)
    pair = next(((a, b) for a in lens for b in lens if a < b and math.gcd(a, b) == g), None)
    kk = math.ceil(theta * 2**19)
    done = False
    while pair and not done and kk < math.ceil(theta * 2**19) + 4096:
        th2 = Fraction(kk, 2**19)
        dd = (n * th2 - m) * orig["wden"] * orig["u"] / 8  # the sum of weight times length still to add
        if dd.denominator == 1 and dd.numerator % g == 0:
            a, b = pair
            dq, aq, bq = dd.numerator // g, a // g, b // g
            inv = pow(aq, -1, bq) if bq > 1 else 0
            ua = (dq * inv) % bq if bq > 1 else 0
            ub = (dq - ua * aq) // bq
            if ub >= 0 and ua * aq + ub * bq == dq:
                ia = next(j for j, r in enumerate(orig["rows"]) if orig["ends"][r[1] + 1] - orig["ends"][r[1]] == a)
                ib = next(j for j, r in enumerate(orig["rows"]) if orig["ends"][r[1] + 1] - orig["ends"][r[1]] == b)
                t = copy.deepcopy(orig)
                for j, du in ((ia, ua), (ib, ub)):
                    line, piece, w, f = t["rows"][j]
                    t["rows"][j] = (line, piece, w + du, f)
                t["tn"], t["td"] = th2.numerator, th2.denominator
                if mass_of(t) == n * th2 and max(r[2] for r in t["rows"]) <= 8 * orig["wden"]:
                    write("mass-equal", t, f"threshold {t['tn']}/{t['td']} (stated plus {float(th2 - theta):.3e}); rows {ia} and {ib} raised by {ua} and {ub} over {orig['wden']}: the mass is exactly n times the threshold", "mass")
                    done = True
        kk += 1
    if not done:
        print("mass-equal | no threshold tried gave an exact equality; not written")

    # threshold-overflow
    t = copy.deepcopy(orig)
    t["n"], t["tn"], t["td"] = 1, 2**38, 1
    write("threshold-overflow", t, "n = 1, threshold 2^38/1: the statement that one unit square does not fit is false", "false statement")

    # malformed
    def raw_of(t2):
        return dat_text(t2)

    t = copy.deepcopy(orig)
    line, piece, w, f = t["rows"][3]
    t["rows"][3] = (line, piece, -w, f)
    write("malformed-negative-weight", t, "the weight of row 3 negated", "malformed")
    t = copy.deepcopy(orig)
    line, piece, w, f = t["rows"][3]
    t["rows"][3] = (line, len(orig["ends"]) - 1, w, f)
    write("malformed-piece-out-of-range", t, "row 3 names a piece that does not exist", "malformed")
    t = copy.deepcopy(orig)
    t["heights"][5], t["heights"][6] = t["heights"][6], t["heights"][5]
    write("malformed-heights-not-increasing", t, "heights 5 and 6 exchanged", "malformed")
    t = copy.deepcopy(orig)
    t["side"] += 1
    write("malformed-odd-side", t, "SIDE raised by 1 with nothing else changed: odd, and not twice the last piece end", "malformed")
    t = copy.deepcopy(orig)
    t["u"] = 1000
    write("malformed-u-not-power-of-two", t, "U = 1000", "malformed")
    text = raw_of(orig)
    write("malformed-cut-short", None, "the last line (n and the threshold) cut off", "malformed", raw=text[: text.rstrip("\n").rfind("\n") + 1])
    write("malformed-not-an-integer", None, "the weight of the first row given a fractional part, .5", "malformed", raw=text.replace(f" {orig['rows'][0][2]} ", f" {orig['rows'][0][2]}.5 ", 1))
    write("malformed-trailing", None, "three integers after the threshold", "strictness probe", raw=text + "1 2 3\n", probe=True)

    # rows-reversed
    t = copy.deepcopy(orig)
    t["rows"] = list(reversed(orig["rows"]))
    write("rows-reversed", t, "the rows in reverse order; the same table", "should be accepted", probe=True)

    # tree controls
    with open(tree, "rb") as fh:
        size = len(fh.read())
    for name, data, why in (("tree-done", b"\xff" * size, "a tree of the same length that says done at every box"), ("tree-empty", b"", "an empty tree")):
        tp = os.path.join(outdir, name + ".tree")
        with open(tp, "wb") as fh:
            fh.write(data)
        write(name, orig, why, "tree", tree_file=tp)

    # the converted copies for r1550_cover
    for name, rec in controls.items():
        if rec["kind"] == "tree":
            rec["json"] = None
            continue
        try:
            t2 = read(os.path.join(outdir, name + ".dat"))
            problems = facts(t2)["problems"]
            if problems:
                raise ValueError("; ".join(problems))
            w = convert(t2)
            with open(os.path.join(outdir, name + ".json"), "w") as fh:
                json.dump(w, fh, indent=0)
                fh.write("\n")
            rec["json"] = name + ".json"
            rec["json_threshold"] = f"{w['threshold_num']}/{w['threshold_den']}"
        except (ValueError, IndexError, ZeroDivisionError, AssertionError) as e:
            rec["json"] = None
            rec["refused_by_this_lane_reader"] = str(e)[:200] or type(e).__name__
    with open(os.path.join(outdir, "controls.json"), "w") as fh:
        json.dump({"table": os.path.basename(dpath), "table_sha256": orig["sha256"], "least_tile_of_the_unaltered_table": tile_record(tab, x, y, s), "controls": controls}, fh, indent=1)
        fh.write("\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
