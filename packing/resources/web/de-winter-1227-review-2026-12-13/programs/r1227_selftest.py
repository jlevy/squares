"""Lane r1227: the controls of controls-plan.json and unit checks of the lane's checkers.

Every control is run against an expectation written before it was run (controls-plan.json,
frozen with the plan).  A control that does not come out as planned is reported as such,
not re-labelled.  Unit checks test the lemmas the checkers rest on at exact rational
sample points: the row-chord radius, the midpoint-frame shrinking, and strip coverage.

Usage: python3 -I r1227_selftest.py SOURCE_DIR OUT.json
  SOURCE_DIR is the s20_proof folder (read as data: results/decisions.json, enclosures/).
"""

from __future__ import annotations

import json
import os
import sys
import time
from fractions import Fraction as Q

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import r1227_cover as rc  # noqa: E402
import r1227_orbits as ro  # noqa: E402
import r1227_paths as rpth  # noqa: E402


def record(rows, cid, expect, got, ok, **extra):
    rows.append({"id": cid, "expect": expect, "got": got, "as_planned": bool(ok), **extra})


def orbit_controls(rows):
    red = ro.red_marks()
    blue = ro.blue_marks(red)
    res, _ = ro.census(red, blue, "all")
    want_sizes = {"1": 3, "2": 11, "4": 212, "8": 6561}
    record(rows, "K-O0", "53361 pairs, 6787 orbits, sizes {1: 3, 2: 11, 4: 212, 8: 6561}",
           f"{res['pairs']} pairs, {res['orbits_explicit']} orbits, sizes {res['orbit_sizes']}",
           res["pairs"] == 53361 and res["orbits_explicit"] == 6787 and res["orbit_sizes"] == want_sizes)
    record(rows, "K-O1", "Burnside equals explicit enumeration", f"burnside {res['orbits_burnside']}", res["agree"])
    pres, _ = ro.census(red, blue, "preserving")
    record(rows, "K-O2", "orbit count differs from 6787", f"{pres['orbits_explicit']} orbits",
           pres["orbits_explicit"] != 6787)
    asym_red = ro.red_marks([Q(9, 10), Q(17, 10), Q(25, 10), Q(33, 10), Q(42, 10)])
    asym, _ = ro.census(asym_red, ro.blue_marks(asym_red), "all")
    acting = sorted(k for k, v in asym["isometry_action"].items() if v is not None)
    record(rows, "K-O3", "not every isometry maps the 44 points onto themselves; only those that do are used",
           f"usable {asym['usable_isometries']} ({acting}), {asym['orbits_explicit']} orbits",
           asym["usable_isometries"] < 8 and asym["agree"], usable=acting)


def first_witness(marks, side=Q(1), board=rc.B5, n=64):
    for k in range(n + 1):
        t = Q(k, n)
        ok, wit = rc.exact_angle_cover(t, marks, side=side, board=board)
        if not ok and wit is not None and rc.witness_valid(wit, t, marks, side=side, board=board):
            return {"t": str(t), "centre": [str(wit[0]), str(wit[1])]}
    return None


def cover_controls(rows):
    red = rc.red_marks()
    base = rc.certify(red)
    record(rows, "K-C0", "covered, decided", f"covered={base['covered']} leaves={base['middle_leaves']}",
           base["covered"])
    blue = [rc.quarter(p) for p in red]
    back = [(p[1], rc.B5 - p[0]) for p in blue]
    record(rows, "K-C0b", "blue is the exact quarter-turn of red", f"inverse map recovers red: {back == red}",
           back == red)
    removed = []
    for i in range(len(red)):
        marks = red[:i] + red[i + 1:]
        cert = rc.certify(marks, maxdepth=2)
        wit = first_witness(marks)
        removed.append({"mark": [str(red[i][0]), str(red[i][1])], "certified": cert["covered"], "witness": wit})
    n_ref = sum(1 for r in removed if not r["certified"] and r["witness"] is not None)
    record(rows, "K-C1", "refused 22 of 22, each with an exact uncovered witness square",
           f"refused with witness {n_ref} of {len(red)}", n_ref == len(red), detail=removed)
    small = Q(999, 1000)
    ok0, wit0 = rc.exact_angle_cover(Q(0), red, side=small)
    v0 = wit0 is not None and rc.witness_valid(wit0, Q(0), red, side=small)
    record(rows, "K-C2", "tile side 999/1000 refused with an exact witness at theta = 0",
           f"covered_at_0={ok0} witness={None if wit0 is None else [str(wit0[0]), str(wit0[1])]} valid={v0}",
           (not ok0) and v0)
    big = Q(5001, 1000)
    certb = rc.certify(red, board=big, maxdepth=2)
    witb = first_witness(red, board=big)
    record(rows, "K-C3", "board side 5001/1000 refused with an exact witness",
           f"certified={certb['covered']} witness={witb}", (not certb["covered"]) and witb is not None)
    moved = [(Q(22, 10), y) if (x, y) == (Q(2), Q(9, 10)) else (x, y) for x, y in red]
    assert moved != red
    certm = rc.certify(moved, maxdepth=2)
    witm = first_witness(moved)
    record(rows, "K-C4", "mark (2, 0.9) moved to (2.2, 0.9) refused with an exact witness",
           f"certified={certm['covered']} witness={witm}", (not certm["covered"]) and witm is not None)


def path_runs(src, kinds):
    with open(os.path.join(src, "results", "decisions.json")) as fh:
        dec = json.load(fh)
    out = {}
    for kind in kinds:
        cache = {}
        tot = okc = 0
        per_branch = {}
        for key, recs in dec.items():
            concl = [s for s in recs if s[0] == "conclusion"][-1][1]
            steps = [s for s in recs if s[0] == "path"]
            if not steps:
                continue
            flags = []
            for s in steps:
                g, _, tiles = rpth.read_enclosure(os.path.join(src, "enclosures", s[2]))
                paths = s[3]
                if kind is not None:
                    tiles, paths = rpth.mutate(tiles, paths, kind, g)
                ok, _, _ = rpth.decide_record(paths, g, tiles, cache)
                tot += 1
                okc += 1 if ok else 0
                flags.append(ok)
            per_branch[key] = (concl, all(flags))
        pb = [v for v in per_branch.values() if v[0] == "path"]
        out[kind] = {"steps": tot, "steps_decided": okc, "path_branches": len(pb),
                     "path_branches_decided": sum(1 for v in pb if v[1])}
    return out


def path_controls(rows, src):
    runs = path_runs(src, [None, "stretch", "shift", "drop", "m", "diag", "swap"])
    r0 = runs[None]
    record(rows, "K-P0", "41 decided", f"{r0['path_branches_decided']}/{r0['path_branches']} path branches, "
           f"{r0['steps_decided']}/{r0['steps']} path steps", r0["path_branches_decided"] == 41 and r0["steps_decided"] == r0["steps"])
    sh = runs["shift"]
    record(rows, "K-P1", "one non-switch tile of arm 1 shifted 0.3 across the path in every bin: refused",
           f"{sh['steps_decided']}/{sh['steps']} steps still decided", sh["steps_decided"] == 0,
           note="not a sharp control: a shifted tile can still satisfy every hypothesis of the lemma; see K-P1s")
    st = runs["stretch"]
    record(rows, "K-P1s", "(added after K-P1, before any source program was read) one arm-1 tile's centre polygons "
           "extended 1/2 each way across the path in every live bin: refused",
           f"{st['steps_decided']}/{st['steps']} steps decided", st["steps_decided"] == 0)
    for cid, kind, what in (("K-P2", "drop", "one tile dropped from each path"), ("K-P3", "m", "M raised by one"),
                            ("K-P4", "diag", "one path tile given a live bin straddling theta = pi/4 (bin 26 of 64)"),
                            ("K-P5", "swap", "the two arms exchanged")):
        r = runs[kind]
        record(rows, cid, f"{what}: refused", f"{r['steps_decided']}/{r['steps']} steps decided",
               r["steps_decided"] == 0)
    return runs


def chord_length(t, d):
    c, s = rc.cs(t)
    lo = max((-Q(1, 2) - s * d) / c, (c * d - Q(1, 2)) / s)
    hi = min((Q(1, 2) - s * d) / c, (c * d + Q(1, 2)) / s)
    return hi - lo


def unit_checks(rows):
    # row chord: at distance r = (c + s)/2 - cs the chord of the closed unit tile has length >= 1,
    # and strictly beyond it the chord is shorter (the radius is not loose)
    bad, tight = [], 0
    for k in range(1, 64):
        t = Q(k, 64)
        c, s = rc.cs(t)
        r = (c + s) / 2 - c * s
        if chord_length(t, r) < 1:
            bad.append(str(t))
        if chord_length(t, r + Q(1, 10**6)) < 1:
            tight += 1
    record(rows, "U-chord", "chord >= 1 at distance r for t = k/64, 1 <= k <= 63; < 1 just beyond",
           f"failures={bad} tight={tight}/63", not bad and tight == 63)
    # chord_ok's radius bound: r as a function of w = c + s is (w - (w^2 - 1))/2
    eq = all((lambda c, s: (c + s) / 2 - c * s == ((c + s) - ((c + s) ** 2 - 1)) / 2)(*rc.cs(Q(k, 64)))
             for k in range(65))
    record(rows, "U-chord-w", "r = (w - (w^2 - 1))/2 with w = c + s", f"identity holds at 65 points: {eq}", eq)
    # midpoint frame: for t in [t0, t1] the square of half-side (1/2)/(1 + (t1 - t0)) in the midpoint frame
    # lies in the unit tile of angle t (same centre)
    fails = 0
    tried = 0
    for t0n, t1n in ((0, 1), (5, 6), (31, 33), (60, 64), (97, 105)):
        t0, t1 = Q(t0n, 128), Q(t1n, 128)
        tm = (t0 + t1) / 2
        rho = Q(1, 2) / (1 + (t1 - t0))
        cm, sm = rc.cs(tm)
        for j in range(9):
            t = t0 + (t1 - t0) * j / 8
            c, s = rc.cs(t)
            for a, b in ((rho, rho), (rho, -rho), (-rho, rho), (-rho, -rho)):
                x, y = cm * a - sm * b, sm * a + cm * b  # corner in board frame
                u, v = c * x + s * y, -s * x + c * y  # in the frame of angle t
                tried += 1
                if abs(u) > Q(1, 2) or abs(v) > Q(1, 2):
                    fails += 1
    record(rows, "U-midpoint", "shrunken midpoint-frame square inside every tile of the interval",
           f"{tried - fails}/{tried} corners inside", fails == 0)
    # strips: a box polygon inside one box is covered; two boxes with a gap leave a witness in the gap
    poly = [(Q(0), Q(0)), (Q(2), Q(0)), (Q(2), Q(1)), (Q(0), Q(1))]
    ok1, _ = rc.strips_cover(poly, [(Q(-1), Q(3), Q(-1), Q(2))], want_witness=True)
    ok2, w2 = rc.strips_cover(poly, [(Q(-1), Q(9, 10), Q(-1), Q(2)), (Q(11, 10), Q(3), Q(-1), Q(2))],
                              want_witness=True)
    gap_ok = w2 is not None and Q(9, 10) < w2[0] < Q(11, 10)
    ok3, _ = rc.strips_cover(poly, [(Q(-1), Q(1), Q(-1), Q(2)), (Q(1), Q(3), Q(-1), Q(2))], want_witness=True)
    record(rows, "U-strips", "covered / gap found with witness inside the gap / touching boxes cover",
           f"{ok1} / {not ok2} witness {w2} / {ok3}", ok1 and (not ok2) and gap_ok and ok3)
    ivs = rc.intervals_cover(Q(0), Q(1), [(Q(0), Q(1, 2)), (Q(1, 2), Q(1))]) and not rc.intervals_cover(
        Q(0), Q(1), [(Q(0), Q(1, 2)), (Q(501, 1000), Q(1))])
    record(rows, "U-intervals", "closed intervals touching cover; a gap does not", f"{ivs}", ivs)
    # the lemma's G(e) at the perpendicular-arm cap e = 0.44 and the transverse-impossibility test
    g44 = rpth.G(Q(44, 100))
    record(rows, "U-G", "G(0.44) > 0", f"G(0.44) = {float(g44):.6f}", g44 > 0)


def main(argv):
    src, out = argv[1], argv[2]
    t0 = time.process_time()
    rows = []
    orbit_controls(rows)
    cover_controls(rows)
    runs = path_controls(rows, src)
    unit_checks(rows)
    res = {"rows": rows, "all_as_planned": all(r["as_planned"] for r in rows),
           "not_as_planned": [r["id"] for r in rows if not r["as_planned"]],
           "path_runs": {str(k): v for k, v in runs.items()},
           "cpu_seconds": round(time.process_time() - t0, 1)}
    with open(out, "w") as fh:
        json.dump(res, fh, indent=1, sort_keys=True)
    for r in rows:
        print(f"{r['id']:<12} {'as planned' if r['as_planned'] else 'NOT AS PLANNED':<15} {r['got']}")
    print(f"SELFTEST rows={len(rows)} not_as_planned={res['not_as_planned']} cpu={res['cpu_seconds']}s")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
