"""Lane r1223: decide H1 exactly at 175, and the unit distances the elimination needs.

Standard library only; run with `-I` from outside the source directory:

    python -I r1223_qalpha.py INPUT.json DATA.json [--middle 97 --middle 142] [--out R.json]

`DATA.json` is the proposer's hint: an integer polynomial `p` for the side and, for each
unknown of `r1223_root`'s stationary square system (the reduced variables, then the
multipliers), rational coefficients of a polynomial of degree below `deg p` in the side.
Writing `alpha` for a root of `p`, this program decides:

1. `p` changes sign on a rational interval inside the Krawczyk box of the side, so it has a
   root `alpha` there;
2. every equation of the square system (independent rows and stationarity), and every one
   of the input's rows, is the zero element of `Q[L]/(p)` after the substitution, so it
   vanishes at every root of `p`, `alpha` included;
3. the substituted point lies in the Krawczyk box, so it is the box's unique zero: the
   configuration `r1223_geometry` and `r1223_foc` examine;
4. for each middle square `M` held by a corner `P` of `A` and a corner `Q` of `B` on
   opposite faces, `|P - Q|^2 - 1`, times the square of the positive denominators, is the
   zero element; and (the author's claim, information only) `d_1 = d_2`.

Irreducibility of `p` is not needed and not claimed.
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from fractions import Fraction
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import r1223_geometry as geometry  # noqa: E402
import r1223_root as root  # noqa: E402
from r1223_model import QA, Iv, Model, Poly, upoly_eval  # noqa: E402


def corner_D(model: Model, i: int, kap: tuple[Fraction, Fraction]) -> tuple[Poly, Poly, Poly]:
    """(D, D px, D py) for corner kap of square i."""
    D, u1, u2, v1, v2 = model.frame_hat(i)
    cx, cy = model.centre_D(i)
    return D, cx + u1 * kap[0] + v1 * kap[1], cy + u2 * kap[0] + v2 * kap[1]


def held_pair(dec: geometry.Decider, m: int) -> dict:
    held = [c for c in dec.corner_edge if c["owner"] == m]
    if len(held) != 2 or held[0]["axis"] != held[1]["axis"] or held[0]["sigma"] != -held[1]["sigma"]:
        raise SystemExit(f"square {m} is not held by two corners on opposite faces")
    pos, neg = (held[0], held[1]) if held[0]["sigma"] > 0 else (held[1], held[0])
    return {"axis": pos["axis"], "A": pos["other"], "ka": pos["corner"], "B": neg["other"], "kb": neg["corner"]}


def diff_poly(model: Model, hp: dict) -> tuple[Poly, Poly, Poly]:
    """(DD, DD (P - Q)_x, DD (P - Q)_y) with DD = D_A D_B."""
    Da, pax, pay = corner_D(model, hp["A"], hp["ka"])
    Db, qbx, qby = corner_D(model, hp["B"], hp["kb"])
    return Da * Db, pax * Db - qbx * Da, pay * Db - qby * Da


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("input")
    ap.add_argument("data")
    ap.add_argument("--middle", type=int, action="append", default=[])
    ap.add_argument("--control", default=None, help="K4: perturb one coefficient by 1e-12")
    ap.add_argument("--out")
    a = ap.parse_args()
    t0 = time.process_time()
    model = Model(a.input)
    data = json.loads(Path(a.data).read_text())
    p = [Fraction(c) for c in data["side_polynomial_low_first"]]
    r = root.decide(model, True)
    if not r["krawczyk_ok"]:
        raise SystemExit("root not certified")
    eqs, indep, span, m = root.square_system(model, True)
    nvar = len(eqs)
    reps = data["representations"]
    lvar = model.var[0]
    vals: dict = {}
    for k in range(nvar):
        if k == lvar:
            vals[k] = QA([0, 1], p)
            continue
        coeffs = [Fraction(c) for c in reps[str(k)]]
        vals[k] = QA(coeffs, p)
    if a.control == "K4":
        k0 = next(k for k in range(nvar) if k != lvar)
        c = list(vals[k0].c)
        idx = next(i for i, x in enumerate(c) if x)
        c[idx] += Fraction(1, 10**12)
        vals[k0] = QA(c, p)
    rec: dict = {"input": Path(a.input).name, "control": a.control, "degree": len(p) - 1}
    # 1. a root of p in the Krawczyk box of the side
    box = r["box"]
    Lb = box[lvar]
    lo, hi = Lb.lo_f(), Lb.hi_f()
    plo, phi = upoly_eval(p, lo), upoly_eval(p, hi)
    rec["sign_change_in_side_box"] = (plo > 0) != (phi > 0) and plo != 0 and phi != 0
    # tighten alpha by bisection
    for _ in range(300):
        mid = (lo + hi) / 2
        pm = upoly_eval(p, mid)
        if pm == 0:
            lo = hi = mid
            break
        if (pm > 0) == (plo > 0):
            lo, plo = mid, pm
        else:
            hi = mid
    alpha = Iv.span(lo, hi)
    # 2. every equation and every row is zero in Q[L]/(p)
    one = QA([1], p)
    nonzero_eq = [i for i, e in enumerate(eqs) if not e.eval(vals, one=one).is_zero()]
    rows = model.row_polys()
    nonzero_rows = [i for i, (_, _, g) in enumerate(rows) if not g.eval(vals, one=one).is_zero()]
    rec["square_system_equations"] = nvar
    rec["equations_not_identically_zero"] = nonzero_eq
    rec["rows_not_identically_zero"] = nonzero_rows
    # 3. the point lies in the Krawczyk box
    outside = []
    for k in range(nvar):
        v = vals[k].eval_iv(alpha)
        if not (box[k].lo <= v.lo and v.hi <= box[k].hi):
            outside.append(k)
    rec["coordinates_outside_box"] = outside
    # 4. unit distances
    dec = geometry.decide(model, box)
    unit = {}
    dvecs = {}
    for mid_sq in a.middle:
        hp = held_pair(dec, mid_sq)
        DD, dx, dy = diff_poly(model, hp)
        N = dx * dx + dy * dy - DD * DD
        unit[str(mid_sq)] = N.eval(vals, one=one).is_zero()
        dvecs[mid_sq] = (hp, DD, dx, dy)
        rec[f"held_{mid_sq}"] = {"axis": hp["axis"], "A": hp["A"], "B": hp["B"], "corner_A": [str(x) for x in hp["ka"]], "corner_B": [str(x) for x in hp["kb"]]}
    rec["unit_distance"] = unit
    if len(a.middle) == 2:
        (h1, D1, x1, y1), (h2, D2, x2, y2) = dvecs[a.middle[0]], dvecs[a.middle[1]]
        # d_j = R_j^T (P - Q) with R_j the rotation taking axis 0 to the held axis
        def rot_back(h, x, y):
            return (x, y) if h["axis"] == 0 else (y, -x)
        r1 = rot_back(h1, x1, y1)
        r2 = rot_back(h2, x2, y2)
        e1 = (r1[0] * D2 - r2[0] * D1).eval(vals, one=one).is_zero()
        e2 = (r1[1] * D2 - r2[1] * D1).eval(vals, one=one).is_zero()
        rec["d1_equals_d2"] = e1 and e2
    rec["decided"] = (
        rec["sign_change_in_side_box"] and not nonzero_eq and not nonzero_rows and not outside and all(unit.values())
    )
    rec["cpu_seconds"] = round(time.process_time() - t0, 2)
    print(json.dumps(rec, indent=1))
    if a.out:
        Path(a.out).write_text(json.dumps(rec, indent=1) + "\n")
    sys.exit(0 if rec["decided"] else 1)


if __name__ == "__main__":
    main()
