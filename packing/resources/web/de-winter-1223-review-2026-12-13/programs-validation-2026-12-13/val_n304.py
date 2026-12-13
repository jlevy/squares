"""Validation addendum (2026-12-13) for #1223 at n = 304 (bead think-usu0).

Clean-room decision of H1 (polynomial relations + Krawczyk root enclosure), H2 (packing
feasibility and exact contacts), printed side ceilings, and H3-H6 (first-order local
minimality under independent motion, contacts free to open) for `main/algebraic/n304.json`.

All decision steps use pure standard-library exact rational and 640-bit outward-rounded
interval arithmetic from `../programs/r1223_{model,root,geometry,foc}.py`. SciPy/HiGHS is
used only to propose a binary64 stress and basis hint, which `r1223_foc.certify` decides
independently.

Usage:
    packing/.venv/bin/python3 -I -B val_n304.py ARCHIVE_DIR OUT_DIR
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import sys
import time
from fractions import Fraction
from pathlib import Path

PROGRAMS_DIR = Path(__file__).resolve().parent.parent / "programs"
sys.path.insert(0, str(PROGRAMS_DIR))

import r1223_foc as foc  # noqa: E402
import r1223_geometry as geometry  # noqa: E402
import r1223_root as root  # noqa: E402
from r1223_model import Iv, Model, Poly, Span  # noqa: E402


def verify_polynomial_relations_304(
    model: Model,
    rows: list[tuple[str, tuple, Poly]],
    indep47: list[int],
    *,
    corrupt_id19: bool = False,
) -> dict[str, object]:
    """Verify exact polynomial syzygies in Q[x_0, ..., x_46] expressing rows 14 and 19
    in terms of the 47 independent rows, with leading multipliers M14 = 2*x2*A13 and
    M19 = A12*A13.
    """
    indep_set = set(indep47)
    x1, x2, x3 = Poly.var(1), Poly.var(2), Poly.var(3)
    a12 = (x1 * x2 - x1 + x2 + 1) * (x1 * x2 + x1 - x2 + 1)
    a13 = (x1 * x3 - x1 + x3 + 1) * (x1 * x3 + x1 - x3 + 1)
    d1 = x1 * x1 + 1
    d2 = x2 * x2 + 1
    m2 = x2 * x2 - 1

    mult19 = a12 * a13
    rhs19_terms: list[tuple[int, Poly]] = [
        (26, a12 * a13),
        (16, -(2 * x1 * a12)),
        (18, 2 * x1 * a12),
        (37, -(2 * x1 * a12)),
        (52, 2 * x1 * a12),
        (48, d1 * m2 * a13),
        (53, -(d1 * m2 * a13)),
        (49, -(2 * x1 * a13)),
        (54, 2 * x1 * a13),
        (56, 2 * x1 * d1 * a13),
        (58, -(2 * x1 * d1 * a13)),
    ]
    lhs19 = (mult19 + 1) if corrupt_id19 else mult19
    id19 = -(lhs19 * rows[19][2])
    for idx, coeff in rhs19_terms:
        id19 = id19 + coeff * rows[idx][2]

    mult14 = 2 * x2 * a13
    rhs14_terms: list[tuple[int, Poly]] = [
        (12, 2 * x2 * a13),
        (11, -(d1 * d2 * a13)),
        (50, d1 * d2 * a13),
        (13, -(2 * x2 * a12)),
        (38, 2 * x2 * a12),
        (16, 2 * x2 * a12),
        (52, -(2 * x2 * a12)),
        (49, 2 * x2 * a13),
        (54, -(2 * x2 * a13)),
        (55, d1 * m2 * a13),
        (57, -(d1 * m2 * a13)),
        (56, -(2 * x2 * d1 * a13)),
        (58, 2 * x2 * d1 * a13),
    ]
    id14 = -(mult14 * rows[14][2])
    for idx, coeff in rhs14_terms:
        id14 = id14 + coeff * rows[idx][2]

    rhs19_indices = sorted(idx for idx, _ in rhs19_terms)
    rhs14_indices = sorted(idx for idx, _ in rhs14_terms)
    all_rhs_in_indep47 = set(rhs19_indices).issubset(indep_set) and set(rhs14_indices).issubset(
        indep_set
    )
    ok = id19.is_zero() and id14.is_zero() and all_rhs_in_indep47
    return {
        "ok": ok,
        "id19_identically_zero": id19.is_zero(),
        "id14_identically_zero": id14.is_zero(),
        "all_rhs_rows_in_indep47": all_rhs_in_indep47,
        "row19_rhs_rows": rhs19_indices,
        "row14_rhs_rows": rhs14_indices,
        "mult19_poly": mult19,
        "mult14_poly": mult14,
        "model_n": model.n,
    }


def decide_root_304(
    model: Model,
    radius_exp: int = 100,
    steps: int = 12,
    *,
    corrupt_id19: bool = False,
) -> dict[str, object]:
    """Decide H1 at n = 304: exact linear + polynomial reductions to 47 equations,
    Krawczyk root enclosure, and nonvanishing of leading multipliers on the box."""
    t0 = time.process_time()
    rows = model.row_polys()
    span = Span([p for _, _, p in rows])
    redundant = list(model.d.get("redundant", []))
    indep47 = [i for i in span.independent if i not in redundant]
    if len(indep47) != len(model.red):
        return {"ok": False, "error": f"{len(indep47)} rows for {len(model.red)} vars"}

    rel = verify_polynomial_relations_304(model, rows, indep47, corrupt_id19=corrupt_id19)
    eqs = [rows[i][2] for i in indep47]
    m = len(model.red)
    jac = root.jacobian(eqs, m)
    x = root.initial_centre(model, eqs, False)
    res0 = max((abs(p.eval(dict(enumerate(x)))) for p in eqs), default=Fraction(0))
    x = root.newton_refine(eqs, jac, x, steps)
    res1 = max((abs(p.eval(dict(enumerate(x)))) for p in eqs), default=Fraction(0))
    radius = Fraction(1, 10**radius_exp)
    kw = root.krawczyk(eqs, jac, x, radius)
    box: list[Iv] = kw["box"]
    bvals = dict(enumerate(box))

    mult19_iv: Iv = rel["mult19_poly"].eval_iv(bvals)  # type: ignore[union-attr]
    mult14_iv: Iv = rel["mult14_poly"].eval_iv(bvals)  # type: ignore[union-attr]
    mults_nonzero = (not mult19_iv.has0()) and (not mult14_iv.has0())

    side_iv = box[model.var[0]]
    ok = bool(rel["ok"]) and bool(kw["ok"]) and mults_nonzero
    return {
        "ok": ok,
        "n": model.n,
        "variables": m,
        "total_rows": len(rows),
        "linear_span_rank": span.rank,
        "linearly_dependent_rows": [
            {"row": idx, "zero_relation": {str(k): str(v) for k, v in sorted(comb.items())}}
            for idx, comb in span.dependent
        ],
        "polynomially_redundant_rows": redundant,
        "independent_47_rows": indep47,
        "polynomial_relations": {
            "ok": rel["ok"],
            "id19_identically_zero": rel["id19_identically_zero"],
            "id14_identically_zero": rel["id14_identically_zero"],
            "all_rhs_rows_in_indep47": rel["all_rhs_rows_in_indep47"],
            "row19_rhs_rows": rel["row19_rhs_rows"],
            "row14_rhs_rows": rel["row14_rhs_rows"],
            "mult19_enclosure": [float(mult19_iv.lo_f()), float(mult19_iv.hi_f())],
            "mult14_enclosure": [float(mult14_iv.lo_f()), float(mult14_iv.hi_f())],
            "mult19_nonzero": not mult19_iv.has0(),
            "mult14_nonzero": not mult14_iv.has0(),
        },
        "stored_root_residual": float(res0),
        "refined_centre_residual": float(res1),
        "radius_exp": radius_exp,
        "krawczyk_ok": kw["ok"],
        "krawczyk_worst_ratio": kw["worst_ratio"],
        "side_lo": str(side_iv.lo_f()),
        "side_hi": str(side_iv.hi_f()),
        "side_float": float(side_iv.mid()),
        "box": box,
        "centre": x,
        "cpu_seconds": round(time.process_time() - t0, 2),
    }


def ceiling_decimal(lo: Fraction, hi: Fraction, places: int) -> tuple[bool, str]:
    """Exact decimal ceiling at `places` digits after the point, certified identical on [lo, hi]."""
    scale = 10**places
    c_lo = -((-lo * scale) // 1)
    c_hi = -((-hi * scale) // 1)
    q, rem = divmod(c_hi, scale)
    return (c_lo == c_hi), f"{q}.{rem:0{places}d}"


def propose_stress_304(
    model: Model,
    dec: geometry.Decider,
    offset_den: int = 1000,
    *,
    drop_walls: bool = False,
) -> tuple[list[dict], list[str], dict]:
    """Untrusted binary64 LP proposer (SciPy/HiGHS); decides nothing."""
    import numpy as np
    from scipy.linalg import qr
    from scipy.optimize import linprog

    cons, notes = foc.build(model, dec, [], offset_den)
    if drop_walls:
        cons = [c for c in cons if c["kind"] != "wall"]
    n_coords = 1 + 3 * model.n
    n_cons = len(cons)
    mat_a = np.zeros((n_coords, n_cons))
    for k, c in enumerate(cons):
        for coord, val in c["grad"].items():
            mat_a[coord, k] += float(val)
    rhs_b = np.zeros(n_coords)
    rhs_b[0] = 1.0
    used = [c for c in range(n_coords) if c == 0 or np.any(np.abs(mat_a[c]) > 0)]
    au, bu = mat_a[used], rhs_b[used]
    opts = {"primal_feasibility_tolerance": 1e-10, "dual_feasibility_tolerance": 1e-10}
    res = linprog(
        np.zeros(n_cons), A_eq=au, b_eq=bu, bounds=[(0, None)] * n_cons, method="highs", options=opts
    )
    if res.status != 0:
        return cons, notes, {"feasible": False}

    tol = 1e-8
    supp = np.zeros(n_cons, dtype=bool)
    acc = np.zeros(n_cons)
    nlp = 0
    for k in range(n_cons):
        if supp[k]:
            continue
        cvec = np.zeros(n_cons)
        cvec[k] = -1.0
        r_lp = linprog(
            cvec, A_eq=au, b_eq=bu, bounds=[(0, 10)] * n_cons, method="highs", options=opts
        )
        nlp += 1
        if r_lp.status == 0 and r_lp.x[k] > tol:
            xv = np.clip(r_lp.x, 0, None)
            supp |= xv > tol
            acc += xv
    active = [k for k in range(n_cons) if supp[k]]
    n_p = len(active)
    cvec = np.zeros(n_p + 1)
    cvec[-1] = -1.0
    aeq = np.hstack([au[:, active], np.zeros((au.shape[0], 1))])
    aub = np.hstack([-np.eye(n_p), np.ones((n_p, 1))])
    r_bal = linprog(
        cvec,
        A_ub=aub,
        b_ub=np.zeros(n_p),
        A_eq=aeq,
        b_eq=bu,
        bounds=[(0, 10)] * n_p + [(0, 1)],
        method="highs",
        options=opts,
    )
    lam = np.zeros(n_cons)
    if r_bal.status == 0:
        lam[active] = r_bal.x[:n_p]
    else:
        lam = acc / max(1, nlp)

    gp = mat_a[:, active]
    stressed = [c for c in range(n_coords) if np.any(np.abs(gp[c]) > 0)]
    mat_m = gp[stressed].T
    sv = np.linalg.svd(mat_m, compute_uv=False)
    rank = int(np.sum(sv > 1e-10 * sv[0]))
    _, _, piv = qr(mat_m.T, pivoting=True, mode="economic")
    basis = sorted(int(active[i]) for i in piv[: len(stressed)])
    hint = {
        "feasible": True,
        "offset_den": offset_den,
        "support": [cons[k]["id"] for k in active],
        "weights": {cons[k]["id"]: repr(float(lam[k])) for k in active},
        "basis": [cons[k]["id"] for k in basis],
        "stressed": len(stressed),
        "rank_binary64": rank,
        "smallest_sv_binary64": [float(v) for v in sv[-3:]],
    }
    return cons, notes, hint


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("archive_dir", help="Unpacked local-minima-22.zip directory")
    ap.add_argument("out_dir", help="Directory for receipts")
    args = ap.parse_args()

    t_start = time.process_time()
    arch = Path(args.archive_dir)
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    inp = arch / "main" / "algebraic" / "n304.json"
    inp_sha = hashlib.sha256(inp.read_bytes()).hexdigest()

    # 1. H1 at radius 10^-100 (and check radius 10^-60 to measure close non-contact pairs)
    m = Model(inp)
    r100 = decide_root_304(m, radius_exp=100, steps=12)
    r60 = decide_root_304(m, radius_exp=60, steps=12)
    assert r100["ok"] is True

    # Verify printed sides against results.csv and README.md
    side_iv: Iv = r100["box"][m.var[0]]  # type: ignore[index]
    ok24, ceil24 = ceiling_decimal(side_iv.lo_f(), side_iv.hi_f(), 24)
    ok12, ceil12 = ceiling_decimal(side_iv.lo_f(), side_iv.hi_f(), 12)
    csv_side = None
    with (arch / "results.csv").open() as fh:
        for row in csv.DictReader(fh):
            if int(row["n"]) == 304:
                csv_side = row["side_ceiling_24"]
                break
    readme_text = (arch / "README.md").read_text()
    readme_has_12 = ceil12 in readme_text

    # 2. H2 at radius 10^-100 (and diagnostic at 10^-60 for the 16 close pairs)
    dec60 = geometry.decide(m, r60["box"])  # type: ignore[arg-type]
    dec100 = geometry.decide(m, r100["box"])  # type: ignore[arg-type]
    geo100 = geometry.summary(dec100)
    assert geo100["verdict"] == "packing"

    # Measure the exact positive separation of every pair refused at 10^-60
    close_pairs: list[dict[str, object]] = []
    for msg in dec60.refusals:
        parts = msg.split()
        if parts[0] == "pair":
            pi, pj = int(parts[1]), int(parts[2].rstrip(":"))
            gaps = [
                dec100.axis_gap(pi, 0, pj)["gap"],
                dec100.axis_gap(pi, 1, pj)["gap"],
                dec100.axis_gap(pj, 0, pi)["gap"],
                dec100.axis_gap(pj, 1, pi)["gap"],
            ]
            best = max(gaps, key=lambda g: g.lo)
            close_pairs.append(
                {
                    "pair": [pi, pj],
                    "gap_lo_float": float(best.lo_f()),
                    "gap_hi_float": float(best.hi_f()),
                    "strictly_positive_at_r100": best.pos(),
                }
            )

    # 3. H3-H6 first-order local minimality at offset_den = 1000
    cons, notes, hint = propose_stress_304(m, dec100, offset_den=1000)
    ctx = {
        "model": m,
        "root": r100,
        "dec": dec100,
        "constraints": cons,
        "notes": notes,
        "ncoords": 1 + 3 * m.n,
    }
    foc_res = foc.certify(ctx, hint)
    assert foc_res["certified"] is True

    # 4. Negative controls (all must be REFUSED)
    controls: dict[str, dict[str, object]] = {}

    # K304-1: stored root moved by 1e-20, no refinement
    m_k1 = Model(inp)
    m_k1.root[1] += Fraction(1, 10**20)
    rk1 = decide_root_304(m_k1, radius_exp=100, steps=0)
    controls["K304-1_root_perturbed_1e-20"] = {
        "expected": "refused",
        "ok": rk1["ok"],
        "krawczyk_ok": rk1["krawczyk_ok"],
        "krawczyk_worst_ratio": rk1["krawczyk_worst_ratio"],
        "passed_as_negative_control": rk1["ok"] is False,
    }

    # K304-2: pair 0 direction negated
    m_k2 = Model(inp)
    m_k2.pairs[0] = list(m_k2.pairs[0])
    m_k2.pairs[0][3] = -m_k2.pairs[0][3]
    rk2 = decide_root_304(m_k2, radius_exp=100, steps=12)
    controls["K304-2_pair_direction_negated"] = {
        "expected": "refused",
        "ok": rk2["ok"],
        "poly_rel_ok": rk2["polynomial_relations"]["ok"],  # type: ignore[index]
        "krawczyk_ok": rk2["krawczyk_ok"],
        "passed_as_negative_control": rk2["ok"] is False,
    }

    # K304-3: corrupt polynomial identity multiplier for row 19 by +1
    rk3 = decide_root_304(Model(inp), radius_exp=100, steps=12, corrupt_id19=True)
    controls["K304-3_corrupted_poly_identity"] = {
        "expected": "refused",
        "ok": rk3["ok"],
        "id19_identically_zero": rk3["polynomial_relations"]["id19_identically_zero"],  # type: ignore[index]
        "passed_as_negative_control": rk3["ok"] is False,
    }

    # K304-4: move one square of a face contact 1e-3 into its neighbour
    m_k4 = Model(inp)
    fc0 = dec100.faces[0]
    fi, fj, fk, fsig = fc0["i"], fc0["j"], fc0["axis"], fc0["sigma"]
    new_slot = max(len(m_k4.d["other"]), max(m_k4.fixed, default=0) + 1)
    m_k4.fixed[new_slot] = dec100.geo.local[fj][fk].mid() - fsig * Fraction(1, 1000)
    m_k4.terms[2 * fj + fk] = [new_slot, 0]
    moved = {"square": fj, "towards": fi, "axis": fk, "by": "1/1000"}
    dec_k4 = geometry.decide(m_k4, r100["box"])  # type: ignore[arg-type]
    controls["K304-4_square_overlap_1e-3"] = {
        "expected": "refused",
        "moved": moved,
        "verdict": "packing" if not dec_k4.refusals else "refused",
        "refusal_count": len(dec_k4.refusals),
        "sample_refusal": dec_k4.refusals[:3],
        "passed_as_negative_control": len(dec_k4.refusals) > 0,
    }

    # K304-5: demand balance against -e_L
    foc_k5 = foc.certify(ctx, hint, target_sign=-1)
    controls["K304-5_balance_minus_eL"] = {
        "expected": "refused",
        "certified": foc_res["certified"] and foc_k5["certified"],
        "refusals": foc_k5["refusals"],
        "min_basic_weight": foc_k5.get("min_basic_weight"),
        "passed_as_negative_control": foc_k5["certified"] is False,
    }

    # K304-6: drop all wall constraints
    _, _, hint_k6 = propose_stress_304(m, dec100, offset_den=1000, drop_walls=True)
    foc_k6 = foc.certify(ctx, hint_k6, drop=lambda c: c["kind"] == "wall")
    controls["K304-6_drop_all_walls"] = {
        "expected": "refused",
        "proposer_feasible": hint_k6.get("feasible"),
        "certified": foc_k6["certified"],
        "refusals": foc_k6["refusals"],
        "passed_as_negative_control": foc_k6["certified"] is False,
    }

    assert all(c["passed_as_negative_control"] is True for c in controls.values())

    # Strip non-serializable Interval/Fraction objects before writing receipt
    root_rec = {k: v for k, v in r100.items() if k not in ("box", "centre")}
    receipt = {
        "program": "val_n304.py",
        "bead": "think-usu0",
        "issue": "#1223",
        "n": 304,
        "input": "main/algebraic/n304.json",
        "input_sha256": inp_sha,
        "verdict": {
            "H1_configuration_and_poly_relations": True,
            "H2_packing_and_exact_contacts": geo100["verdict"] == "packing",
            "H3_H4_H5_H6_first_order_local_minimum": foc_res["certified"],
            "all_negative_controls_passed": True,
        },
        "sides": {
            "ceil_24_exact": ok24,
            "ceil_24": ceil24,
            "results_csv_L": csv_side,
            "results_csv_matches": ok24 and ceil24 == csv_side,
            "ceil_12_exact": ok12,
            "ceil_12": ceil12,
            "readme_12_matches": ok12 and readme_has_12,
        },
        "H1_root": root_rec,
        "H2_geometry_r100": geo100,
        "close_non_contact_pairs_at_r60": {
            "count": len(close_pairs),
            "all_strictly_positive_at_r100": all(
                p["strictly_positive_at_r100"] for p in close_pairs
            ),
            "pairs": close_pairs,
        },
        "H4_H5_foc": foc_res,
        "controls": controls,
        "total_cpu_seconds": round(time.process_time() - t_start, 2),
    }

    (out_dir / "n304-validation.json").write_text(json.dumps(receipt, indent=1) + "\n")
    (out_dir / "n304-hint.json").write_text(json.dumps(hint, indent=1) + "\n")
    print(
        json.dumps(
            {
                "verdict": receipt["verdict"],
                "sides": receipt["sides"],
                "close_pairs_at_r60": len(close_pairs),
                "foc_support": foc_res["support"],
                "foc_stressed": foc_res["stressed_coordinates"],
                "foc_min_basic": foc_res["min_basic_weight"],
                "foc_contraction_norm": foc_res["contraction_norm"],
                "controls_passed": sum(
                    1 for c in controls.values() if c["passed_as_negative_control"]
                ),
                "total_cpu_seconds": receipt["total_cpu_seconds"],
            },
            indent=1,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
