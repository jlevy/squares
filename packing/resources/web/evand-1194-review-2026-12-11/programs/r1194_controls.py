"""Lane r1194: controls K1 to K6 of controls-plan.json on the subject.

    python3 -I r1194_controls.py SUBJECT.minpoly.json BASELINE.json OUT.json

BASELINE.json is the receipt of r1194_check.py (its touching pairs and wall contacts
choose which squares are perturbed). Each control changes a valid input in one way and
records what the checker then says.
"""

from __future__ import annotations

import json
import os
import sys
import time
from fractions import Fraction

# run with -I: the directory of this file is not on the path by default
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import r1194_check as C
import r1194_exact as X

EPS = Fraction(1, 10**30)
OUT = []


def judge(nf, emb, squares, side, want_inc=False):
    try:
        geo = X.Geometry(nf, emb, squares, side)
        res = geo.decide(with_incidences=want_inc)
        sigma, why = X.quarter_turn_permutation(nf, geo)
    except X.Undecided as exc:
        return {"feasible": None, "undecided": str(exc)}
    return {
        "feasible": res["valid"],
        "walls_failing": res["walls"]["failing"][:6],
        "pairs_overlapping": res["pairs"]["overlap"][:6],
        "n_overlaps": len(res["pairs"]["overlap"]),
        "n_walls_failing": len(res["walls"]["failing"]),
        "wall_touching": len(res["walls"]["touching"]),
        "pairs_touching": len(res["pairs"]["touching"]),
        "symmetric": sigma is not None,
        "symmetry_reason": None if sigma is not None else why.get("reason"),
        "cycle_lengths": why.get("cycle_lengths") if sigma is not None else None,
    }


def record(cid, what, expected, got, ok):
    OUT.append({"id": cid, "what": what, "expected": expected, "outcome": got, "as_expected": bool(ok)})
    print(("ok   " if ok else "DIFF ") + cid + ": " + what, flush=True)


def pick3(items):
    if not items:
        return []
    idx = sorted({0, len(items) // 2, len(items) - 1})
    return [items[i] for i in idx]


def main():
    subj, basepath, outpath = sys.argv[1:4]
    t0 = time.process_time()
    doc = json.load(open(subj))
    base = json.load(open(basepath))
    nf, squares, side, meta = X.load_subject(doc)
    emb = X.Embedding(nf, *meta["t_interval"])
    geo = X.Geometry(nf, emb, squares, side)
    n = len(squares)
    eps = nf.rat(EPS)
    touching = [tuple(p) for p in base["touching_pairs"]]
    wall_touch = [tuple(w) for w in base["wall_touching"]]

    b = judge(nf, emb, squares, side)
    record("K-base", "the subject unchanged", "feasible and symmetric", b, b["feasible"] and b["symmetric"])

    # K1: a coordinate changed by 1e-30
    left = pick3([i for i, w in wall_touch if w == "L"])
    for i in left:
        sq = list(squares)
        x, y, u = sq[i]
        sq[i] = (nf.sub(x, eps), y, u)
        r = judge(nf, emb, sq, side)
        record("K1", "square %d (touching the left wall): x lowered by 1e-30" % i, "refused at the wall; symmetry refused", r,
               r["feasible"] is False and [i, "L"] in [list(w) for w in r["walls_failing"]] and not r["symmetric"])
    zero_u = [k for k, u in enumerate(geo.us) if u == nf.zero]
    right_pairs = []
    for i, j in touching:
        _, detail = geo.pair_status(i, j)
        zero = [(c, k) for c, k, s in detail if s == 0]
        if len(zero) == 1 and zero[0][0] in zero_u and zero[0][1] == 0:
            d = emb.sign(nf.sub(squares[j][0], squares[i][0]))
            right_pairs.append((i, j) if d > 0 else (j, i))
    for i, j in pick3(right_pairs):
        sq = list(squares)
        x, y, u = sq[i]
        sq[i] = (nf.add(x, eps), y, u)
        r = judge(nf, emb, sq, side)
        pair = [min(i, j), max(i, j)]
        record("K1", "square %d (touching square %d on its right along the x axis): x raised by 1e-30" % (i, j),
               "refused at that pair; symmetry refused", r,
               r["feasible"] is False and pair in [list(p) for p in r["pairs_overlapping"]] and not r["symmetric"])
    # K1b: squares with no contact on the right
    blocked = {i for i, _ in right_pairs} | {i for i, w in wall_touch if w == "R"}
    free_right = []
    for i in range(n):
        if i in blocked:
            continue
        sq = list(squares)
        x, y, u = sq[i]
        sq[i] = (nf.add(x, eps), y, u)
        g2 = X.Geometry(nf, emb, sq, side)
        if all(g2.pair_status(min(i, j), max(i, j))[0] != "overlap" for j in range(n) if j != i):
            free_right.append(i)
    for i in pick3(free_right):
        sq = list(squares)
        x, y, u = sq[i]
        sq[i] = (nf.add(x, eps), y, u)
        r = judge(nf, emb, sq, side)
        record("K1b", "square %d (free to move right by 1e-30): x raised by 1e-30" % i, "probe: feasibility reported; symmetry refused", r, not r["symmetric"])
    OUT.append({"id": "K1b-count", "what": "squares that can move right by 1e-30 without any overlap or wall crossing", "outcome": {"count": len(free_right), "squares": free_right}})

    # K2: the other real roots of f
    roots = X.isolate_real_roots(nf.f_int)
    tl, th = emb.enclosure(nf.t, 128)
    for lo, hi in roots:
        if lo < tl and th < hi:
            continue
        other = X.Embedding(nf, lo, hi)
        r = judge(nf, other, squares, side)
        sl, sh = other.enclosure(side, 256)
        r["side_at_this_root"] = X.decimal_trunc(sl, sh, 20)
        r["root"] = X.decimal_trunc(*other.enclosure(nf.t, 256), 20)
        r["side_in_S_interval"] = meta["S_interval"][0] < sl and sh < meta["S_interval"][1]
        record("K2", "the same field data at the real root t = %s" % r["root"], "refused", r, r["feasible"] is False and not r["side_in_S_interval"])
    OUT.append({"id": "K2-count", "what": "real roots of f other than t*", "outcome": len(roots) - 1})

    # K3: the side
    for label, s2 in (("S* - 1e-30", nf.sub(side, eps)), ("S* (1 - 1e-30)", nf.scale(side, 1 - EPS))):
        r = judge(nf, emb, squares, s2)
        record("K3", "container side " + label, "refused at the far walls", r, r["feasible"] is False and r["n_walls_failing"] > 0 and r["n_overlaps"] == 0)
    rside = nf.rat(C.T347_SIDE)
    r = judge(nf, emb, squares, rside)
    r["p_of_R"] = str(X.peval([Fraction(c) for c in meta["p"]], C.T347_SIDE) != 0)
    record("K3", "container side R (T-347's rational side), squares unchanged", "feasible, fewer wall contacts, not symmetric about the new centre, p(R) != 0", r,
           r["feasible"] is True and r["wall_touching"] < b["wall_touching"] and r["p_of_R"] == "True")

    # K4: flipped angles
    tilted = [i for i in range(n) if squares[i][2] != nf.zero]
    for i in pick3(tilted):
        sq = list(squares)
        x, y, u = sq[i]
        sq[i] = (x, y, nf.neg(u))
        r = judge(nf, emb, sq, side)
        record("K4", "tilted square %d: u negated" % i, "refused with a named pair; symmetry refused", r, r["feasible"] is False and r["n_overlaps"] > 0 and not r["symmetric"])
    sq = [(x, y, nf.neg(u)) for x, y, u in squares]
    r = judge(nf, emb, sq, side)
    record("K4", "every tilted square: u negated, centres unchanged", "refused with named pairs", r, r["feasible"] is False and r["n_overlaps"] > 0)

    # K5: algebra
    p = [Fraction(c) for c in meta["p"]]
    p2 = [int(c) for c in meta["p"]]
    p2[0] += 1
    acc = nf.zero
    for c in reversed(p2):
        acc = nf.add(nf.mul(acc, side), nf.rat(c))
    record("K5", "p with its constant term raised by 1", "p(s) != 0 in K", {"p_of_s_is_zero": acc == nf.zero}, acc != nf.zero)
    lo, hi = meta["S_interval"]
    w = hi - lo
    cnt = X.count_roots(X.sturm_chain(p), lo + w, hi + w)
    cnt2 = X.count_roots(X.sturm_chain(p), lo - w, hi - w)
    record("K5", "S.interval shifted up and down by its own width", "no root of p in either", {"roots_up": cnt, "roots_down": cnt2}, cnt == 0 and cnt2 == 0)
    doc2 = json.loads(json.dumps(doc))
    doc2["field"]["f"][1] += 1
    nf2, sq2, side2, meta2 = X.load_subject(doc2)
    irr, rec = X.irreducible_by_patterns(nf2.f_int)
    acc = nf2.zero
    for c in reversed(meta2["p"]):
        acc = nf2.add(nf2.mul(acc, side2), nf2.rat(c))
    roots2 = X.isolate_real_roots(nf2.f_int)
    runs = []
    for lo2, hi2 in roots2:
        e2 = X.Embedding(nf2, lo2, hi2)
        try:
            j2 = judge(nf2, e2, sq2, side2)
        except (ValueError, ZeroDivisionError) as exc:
            j2 = {"feasible": False, "error": str(exc)}
        j2["root"] = X.decimal_trunc(*e2.enclosure(nf2.t, 256), 12)
        runs.append(j2)
    got = {"f_changed_irreducible_by_patterns": irr, "p_of_s_is_zero_in_changed_field": acc == nf2.zero, "real_roots": len(roots2), "runs": runs}
    record("K5", "f with its linear coefficient raised by 1; the stored centres read in the changed field", "refused: p(s) != 0 and no real root gives a packing", got,
           acc != nf2.zero and all(r_["feasible"] is False for r_ in runs))

    # K6: relabelling and reflections
    sigma = base["sigma"]
    orbit0 = {0, sigma[0], sigma[sigma[0]], sigma[sigma[sigma[0]]]}
    j = next(k for k in range(n) if k not in orbit0 and sigma[k] != k)
    sq = list(squares)
    sq[0], sq[j] = sq[j], sq[0]
    r = judge(nf, emb, sq, side)
    record("K6", "squares 0 and %d (different orbits) exchanged in the list" % j, "feasible and symmetric, same orbit structure", r,
           r["feasible"] and r["symmetric"] and r["cycle_lengths"] == b["cycle_lengths"])
    two = nf.rat(2)
    off = next(i for i in range(n) if nf.mul(two, squares[i][0]) != side and squares[i][2] != nf.zero)
    sq = list(squares)
    x, y, u = sq[off]
    sq[off] = (nf.sub(side, x), y, nf.neg(u))
    r = judge(nf, emb, sq, side)
    record("K6", "square %d alone reflected in the vertical mid-line" % off, "symmetry refused (feasibility reported)", r, not r["symmetric"])
    sq = [(nf.sub(side, x), y, nf.neg(u)) for x, y, u in squares]
    r = judge(nf, emb, sq, side)
    record("K6", "the whole configuration reflected in the vertical mid-line", "feasible and symmetric: the mirror image, tilt +theta", r,
           r["feasible"] and r["symmetric"] and r["cycle_lengths"] == b["cycle_lengths"] and r["pairs_touching"] == b["pairs_touching"])

    diffs = [o for o in OUT if o.get("as_expected") is False]
    with open(outpath, "w") as fh:
        json.dump({"lane": "r1194", "controls": OUT, "not_as_expected": len(diffs), "cpu_seconds": round(time.process_time() - t0, 1)}, fh, indent=1, default=str)
        fh.write("\n")
    print("%d records, %d not as expected" % (len(OUT), len(diffs)))


if __name__ == "__main__":
    main()
