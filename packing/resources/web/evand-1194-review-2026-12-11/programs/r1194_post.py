"""Lane r1194: what was computed after the checker freeze and after the source's
checkers were read. Not part of the frozen checker.

    python3 -I r1194_post.py SUBJECT.minpoly.json CONTRACTION.json SOLVER_REPORT.json OUT.json [POINT.exact.txt]

1. The source checker's three counts, rebuilt from this lane's own decisions under the
   rule read in verify_exact.py (16 corner-wall conditions a square; a pair is `disc`
   when its centre distance squared exceeds 3; otherwise four corner conditions on one
   separating side line).
2. The file's `equations` against this lane's corner incidences, entry by entry
   (symview.py and minpoly.py write ('C', j, a, i, k) for corner a of square j on side k
   of square i, in the corner and side order this lane happens to share).
3. The exact side against T-347 shrunk to first contact (the contracted side measured by
   devtools.contraction_margin), by exact comparison.
4. The exact side against the decimal string of the source's solver report.
5. Which squares can translate alone by 1e-30 in one of eight directions with the
   packing staying valid.
"""

from __future__ import annotations

import json
import os
import sys
import time
from fractions import Fraction

# run with -I: the directory of this file is not on the path by default
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import r1194_exact as X


def main():
    subj, contraction, solver, outpath = sys.argv[1:5]
    t0 = time.process_time()
    doc = json.load(open(subj))
    nf, squares, side, meta = X.load_subject(doc)
    emb = X.Embedding(nf, *meta["t_interval"])
    geo = X.Geometry(nf, emb, squares, side)
    res = geo.decide()
    n = geo.n
    out = {"lane": "r1194", "written": "after the checker freeze and after the source's checkers were read"}

    # 1. the source's counts
    three = nf.rat(3)
    disc = 0
    for i in range(n):
        for j in range(i + 1, n):
            dx, dy = nf.sub(squares[j][0], squares[i][0]), nf.sub(squares[j][1], squares[i][1])
            if emb.sign(nf.sub(nf.add(nf.mul(dx, dx), nf.mul(dy, dy)), three)) > 0:
                disc += 1
    same = sum(1 for i, j in res["pairs"]["touching"] if geo.cls[i] == geo.cls[j])
    mixed = len(res["pairs"]["touching"]) - same
    cw = len(res["walls"]["corner_incidences"])
    near = n * (n - 1) // 2 - disc
    eq = cw + 2 * same + mixed
    total = 16 * n + 4 * near
    out["source_counts_rebuilt"] = {
        "pairs_with_centre_distance_squared_above_3": disc,
        "other_pairs": near,
        "touching_pairs_same_class": same,
        "touching_pairs_mixed_class": mixed,
        "corner_on_wall_identities": cw,
        "identities": eq,
        "conditions": total,
        "strict": total - eq,
        "source": {"identities": 1236, "strict": 4860, "discs": 21048},
        "agree": [eq, total - eq, disc] == [1236, 4860, 21048],
    }

    # 2. the file's equations
    mine_c = {(i, k, j, s) for i, k, j, s in res["incidences"]}
    mine_w = {(i, k, w) for i, k, w in res["walls"]["corner_incidences"]}
    file_c = {(e[1], e[2], e[3], e[4]) for e in doc["equations"] if e[0] == "C"}
    file_w = {(e[1], e[2], e[3]) for e in doc["equations"] if e[0] == "W"}
    out["equations_against_incidences"] = {
        "file_C": len(file_c),
        "mine_C": len(mine_c),
        "C_equal_as_sets": file_c == mine_c,
        "file_W": len(file_w),
        "mine_W": len(mine_w),
        "W_equal_as_sets": file_w == mine_w,
        "C_only_file": len(file_c - mine_c),
        "C_only_mine": len(mine_c - file_c),
    }

    # 3. option D facts: the exact side against T-347 shrunk to first contact
    con = json.load(open(contraction))
    lprime = Fraction(con["contracted_side"])
    r = Fraction(con["side"])
    sl, sh = emb.enclosure(side, 1024)
    p = [Fraction(c) for c in meta["p"]]
    chain = X.sturm_chain(p)
    lo_iv = meta["S_interval"][0]
    out["against_T347_contracted"] = {
        "T347_side_R": str(r),
        "T347_contracted_side": con["contracted_side"],
        "T347_margin": X.sci(r - lprime, 20),
        "p_of_contracted_side_sign": X.sgn(X.peval(p, lprime)),
        "roots_of_p_between_interval_floor_and_contracted_side": X.count_roots(chain, lo_iv, lprime),
        "S_star_minus_contracted_side": [X.sci(sl - lprime, 12), X.sci(sh - lprime, 12)],
        "S_star_below_contracted_side": sh < lprime,
        "S_star_above_contracted_side": sl > lprime,
        "R_minus_S_star": [X.sci(r - sh, 20), X.sci(r - sl, 20)],
    }

    # 4. the solver report's decimal string
    rep = json.load(open(solver))
    dec = rep.get("S_exact")
    if dec:
        v = Fraction(dec)
        digits = len(dec.split(".")[1])
        out["solver_report"] = {
            "S_exact": dec,
            "decimals": digits,
            "abs_difference_upper_bound": X.sci(max(abs(v - sl), abs(v - sh)), 6),
            "is_rounding_of_S_star": max(abs(v - sl), abs(v - sh)) <= Fraction(1, 2 * 10**digits),
            "free_squares": rep.get("free_squares"),
            "second_order_status": (rep.get("second_order") or {}).get("status"),
            "dim_null": (rep.get("second_order") or {}).get("dim_null"),
        }

    # 4b. the side printed in the source's 70-digit point file, if given
    if len(sys.argv) > 5:
        first = open(sys.argv[5]).readline().split()
        v = Fraction(first[1])
        digits = len(first[1].split(".")[1])
        out["point_file_side"] = {
            "side": first[1],
            "decimals": digits,
            "abs_difference_upper_bound": X.sci(max(abs(v - sl), abs(v - sh)), 6),
            "is_rounding_of_S_star": max(abs(v - sl), abs(v - sh)) <= Fraction(1, 2 * 10**digits),
        }

    # 5. squares that can translate alone
    eps = Fraction(1, 10**30)
    dirs = [(1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1)]
    movable = {}
    base_proj = geo.proj
    for i in range(n):
        x, y, u = squares[i]
        free = []
        for dx, dy in dirs:
            nx, ny = nf.add(x, nf.rat(dx * eps)), nf.add(y, nf.rat(dy * eps))
            row = []
            for b in range(len(geo.us)):
                (c, s), (ms, c2) = geo.frames[b]
                row.append((nf.add(nf.mul(nx, c), nf.mul(ny, s)), nf.add(nf.mul(nx, ms), nf.mul(ny, c2))))
            geo.proj = base_proj[:i] + [row] + base_proj[i + 1 :]
            geo.squares = squares[:i] + [(nx, ny, u)] + squares[i + 1 :]
            ok = True
            hx, hy = geo.axis_half[geo.cls[i]]
            for sl_ in (nf.sub(nx, hx), nf.sub(nf.sub(side, nx), hx), nf.sub(ny, hy), nf.sub(nf.sub(side, ny), hy)):
                if emb.sign(sl_) < 0:
                    ok = False
                    break
            if ok:
                for j in range(n):
                    if j != i and geo.pair_status(min(i, j), max(i, j))[0] == "overlap":
                        ok = False
                        break
            if ok:
                free.append([dx, dy])
        if free:
            movable[i] = free
    geo.proj, geo.squares = base_proj, squares
    sigma, _ = X.quarter_turn_permutation(nf, geo)
    out["squares_that_can_translate_alone_by_1e-30"] = {
        "directions_tried": dirs,
        "count": len(movable),
        "squares": {str(k): v for k, v in movable.items()},
        "closed_under_the_quarter_turn": sigma is not None and {sigma[i] for i in movable} == set(movable),
    }
    out["cpu_seconds"] = round(time.process_time() - t0, 1)
    with open(outpath, "w") as fh:
        json.dump(out, fh, indent=1)
        fh.write("\n")
    for k in ("source_counts_rebuilt", "equations_against_incidences", "against_T347_contracted", "solver_report", "point_file_side"):
        print(k, json.dumps(out.get(k)))
    print("movable", out["squares_that_can_translate_alone_by_1e-30"]["count"], sorted(movable))


if __name__ == "__main__":
    main()
