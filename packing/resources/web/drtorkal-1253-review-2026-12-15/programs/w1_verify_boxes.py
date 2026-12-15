#!/usr/bin/env python3
"""Clean-room bridge, witness-containment, and tamper-control verifier for W1 region tables.

Independently audits the three region tables produced by our clean-room C++17 reducer
(w1_boxes17.txt, w1_boxes16.txt, w1_boxeswide.txt), compares them against the submission's
regions/boxes*.txt tables, checks exact algebraic Bidwell witness containment (positions
AND angles), and runs five negative/tamper controls (all of which must be refused).

Standard library only + our existing clean-room modules (cleanroom_geometry, cleanroom_galois_s18).
"""

from __future__ import annotations

import argparse
from fractions import Fraction as F
import json
from pathlib import Path
import sys

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

import cleanroom_galois_s18 as gal  # noqa: E402
import cleanroom_geometry as geo  # noqa: E402
from cleanroom_geometry import Iv  # noqa: E402

REF_17: dict[str, tuple[int, int]] = {
    "SW": (50000, 50000),
    "SE": (417553, 50000),
    "U": (150000, 50000),
    "O": (317553, 50000),
    "V": (50000, 150000),
    "W": (417553, 150000),
    "NW": (50000, 417553),
    "NE": (417553, 417553),
    "A": (70420, 270420),
    "B": (143604, 338804),
    "C": (155674, 211294),
    "D": (228858, 279678),
    "E": (229529, 142668),
    "F": (302713, 211052),
    "P": (234732, 417553),
    "G": (324507, 337249),
    "Q": (417553, 261346),
}

PAIRS_SPEC: list[tuple[str, str, tuple[int, ...]]] = [
    ("SW", "U", (1, 3)),
    ("SW", "V", (2, 4)),
    ("SE", "W", (2, 4)),
    ("V", "A", (2,)),
    ("V", "C", (3,)),
    ("U", "E", (3,)),
    ("NW", "B", (-4,)),
    ("F", "W", (-2,)),
    ("G", "NE", (2,)),
    ("B", "P", (1,)),
    ("P", "G", (3,)),
    ("F", "Q", (1,)),
    ("G", "Q", (1,)),
    ("A", "B", (1, 3)),
    ("C", "D", (1, 3)),
    ("E", "F", (1, 3)),
    ("B", "D", (-2, -4)),
    ("D", "F", (-2, -4)),
    ("D", "G", (1,)),
]

FAM_TO_STRESS: dict[str, str] = {
    "A": "A",
    "B": "B",
    "D": "C",
    "C": "D",
    "E": "E",
    "F": "F",
    "G": "G",
    "n": "SW",
    "o": "U",
    "m": "V",
    "j": "NW",
    "i": "NE",
    "q": "P",
    "p": "Q",
    "b": "W",
    "a": "SE",
    "R": "O",
}


def load_boxes(path: Path) -> dict[str, list[int]]:
    rows: dict[str, list[int]] = {}
    for ln in path.read_text(encoding="ascii").splitlines():
        if ln.strip():
            parts = ln.split()
            assert len(parts) == 7, f"bad row: {ln}"
            rows[parts[0]] = [int(v) for v in parts[1:]]
    return rows


def ax_pt(tq: F) -> tuple[F, F]:
    return (1 - tq * tq) / (1 + tq * tq), (2 * tq) / (1 + tq * tq)


def dot_iv(p: tuple[Iv, Iv], q: tuple[Iv, Iv]) -> Iv:
    return p[0] * q[0] + p[1] * q[1]


def v_iv(p: tuple[Iv, Iv]) -> tuple[Iv, Iv]:
    return (-p[1], p[0])


def sub_iv(p: tuple[Iv, Iv], q: tuple[Iv, Iv]) -> tuple[Iv, Iv]:
    return (p[0] - q[0], p[1] - q[1])


def eval_poly_f_iv(poly_f: list[F], x_iv: Iv) -> Iv:
    acc = Iv.const(0)
    for coeff in reversed(poly_f):
        acc = acc * x_iv + Iv.const(coeff)
    return acc


def check_bridge_table(
    rows: dict[str, list[int]],
    side_iv: Iv,
    is_wide: bool,
    a_iv: Iv,
    b_iv: Iv,
    witness_data: dict,
) -> dict:
    pos = {
        nm: (Iv(F(v[0], 100000), F(v[1], 100000)), Iv(F(v[2], 100000), F(v[3], 100000)))
        for nm, v in rows.items()
    }
    t_rng = {nm: (F(v[4], 32768), F(v[5], 32768)) for nm, v in rows.items()}

    u_rng: dict[str, tuple[Iv, Iv]] = {}
    for nm, (lo, hi) in t_rng.items():
        c0, s0 = ax_pt(lo)
        c1, s1 = ax_pt(hi)
        u_rng[nm] = (Iv(min(c0, c1), F(1) if lo <= 0 <= hi else max(c0, c1)), Iv(s0, s1))

    def h_pair(i: str, j: str) -> F:
        return (
            min(
                ax_pt(a)[0] * ax_pt(b)[0] + ax_pt(a)[1] * ax_pt(b)[1]
                for a in t_rng[i]
                for b in t_rng[j]
            )
            / 2
        )

    # 1. Angle-sign & steep-tilt bounds (stress/README.md §2)
    # A..F in [30 deg, 45 deg] (tan(theta/2) in [2 - sqrt(3), sqrt(2) - 1] ~ [0.26795, 0.41421])
    # G in [-45 deg, -30 deg]
    # Others in [-15 deg, +15 deg] (|tan(theta/2)| <= tan(7.5 deg) ~ 0.13165)
    angles_ok = True
    for nm in ("A", "B", "C", "D", "E", "F"):
        lo, hi = t_rng[nm]
        if not (F("0.268") < lo and hi < F("0.414")):
            angles_ok = False
    glo, ghi = t_rng["G"]
    if not (F("-0.414") < glo and ghi < F("-0.268")):
        angles_ok = False
    for nm in ("SW", "SE", "NW", "NE", "U", "V", "W", "P", "Q"):
        lo, hi = t_rng[nm]
        if not (F("-0.131") < lo and hi < F("0.131")):
            angles_ok = False

    # 2. All 125 competing signed normals rejected
    min_axis_margin: F | None = None
    worst_axis: str = ""
    axes_checked = 0
    for i, j, allowed in PAIRS_SPEC:
        if (t_rng[i][1] < t_rng[j][0] or t_rng[j][1] < t_rng[i][0]) and h_pair(i, j) > 0:
            width = min(
                (
                    1
                    + abs(ax_pt(a)[0] * ax_pt(b)[0] + ax_pt(a)[1] * ax_pt(b)[1])
                    + abs(-ax_pt(a)[1] * ax_pt(b)[0] + ax_pt(a)[0] * ax_pt(b)[1])
                )
                / 2
                for a in t_rng[i]
                for b in t_rng[j]
            )
        else:
            width = F(1)
        axes_4 = (u_rng[i], v_iv(u_rng[i]), u_rng[j], v_iv(u_rng[j]))
        for idx, nvec in enumerate(axes_4, 1):
            for sgn in (1, -1):
                if sgn * idx in allowed:
                    continue
                axes_checked += 1
                if (i, j, sgn * idx) == ("D", "G", 4):
                    a_g, b_g = t_rng["G"]
                    hi_list = []
                    for kk in range(32):
                        c0, s0 = ax_pt(a_g + (b_g - a_g) * kk / 32)
                        c1, s1 = ax_pt(a_g + (b_g - a_g) * (kk + 1) / 32)
                        nv = v_iv((Iv(min(c0, c1), max(c0, c1)), Iv(min(s0, s1), max(s0, s1))))
                        hi_list.append(dot_iv(nv, sub_iv(pos[j], pos[i])).hi)
                    proj_hi = max(hi_list)
                else:
                    proj_hi = (Iv.const(sgn) * dot_iv(nvec, sub_iv(pos[j], pos[i]))).hi
                margin = width - proj_hi
                if min_axis_margin is None or margin < min_axis_margin:
                    min_axis_margin = margin
                    worst_axis = f"{i}-{j}#{sgn * idx}"

    all_125_ok = axes_checked == 125 and min_axis_margin is not None and min_axis_margin > 0

    # 3. Stack transverse offsets (stress/README.md §2 lines 64-67)
    off_sw_v = (pos["SW"][0] - pos["V"][0]).abs().hi
    off_se_w = (pos["SE"][0] - pos["W"][0]).abs().hi
    off_sw_u = (pos["SW"][1] - pos["U"][1]).abs().hi
    off_va_sum = (
        (pos["V"][0] - pos["SW"][0]).abs()
        + (pos["A"][0] - (u_rng["A"][0] - u_rng["A"][1]) * Iv.const(F(1, 2)) - pos["V"][0]).abs()
    ).hi
    stacks_ok = (
        off_sw_v <= F("0.25")
        and off_se_w <= F("0.25")
        and off_sw_u <= F("0.25")
        and off_va_sum <= F("0.35")
    )

    # 4. All 5 transverse transfer-lemma intervals:
    #    - stress/README.md §2 requires strict interiority (eta = 0) for 16, 17, and wide.
    #    - stress/stability.md (Claim D) additionally requires eta = (0.35, 0.11, 0.29, 0.29, 0.19) on wide (and 17).
    one = Iv.const(1)
    eta_spec = [
        ("AB", v_iv(u_rng["B"]), (Iv.const(0), Iv.const(2)), 1, dot_iv(u_rng["A"], (u_rng["B"][0], -u_rng["B"][1])), F(0), F(0), F("0.35")),
        ("CD", v_iv(u_rng["D"]), (Iv.const(1), Iv.const(2)), 1, Iv.const(0), F(0), F(0), F("0.11")),
        ("EF", v_iv(u_rng["F"]), (Iv.const(2), Iv.const(1)), 1, Iv.const(0), F(0), F(0), F("0.29")),
        ("BD", u_rng["D"], (Iv.const(1), side_iv - one), 1, Iv.const(0), F("0.272"), F("0.264"), F("0.29")),
        ("DF", u_rng["D"], (side_iv - one, Iv.const(2)), -1, Iv.const(0), F("0.708"), F("0.690"), F("0.19")),
    ]
    sec2_transverse_ok = True
    min_sec2_slack: F | None = None
    eta_ok = True
    min_eta_slack: F | None = None
    for ij, nvec, pt, sgn, corr, lft, rgt, eta in eta_spec:
        hp = h_pair(ij[0], ij[1])
        for z_nm in ij:
            val = Iv.const(sgn) * dot_iv(nvec, sub_iv(pos[z_nm], pt)) - corr
            s2_lo = val.lo - (lft - hp)
            s2_hi = (rgt + hp) - val.hi
            s2 = min(s2_lo, s2_hi)
            if min_sec2_slack is None or s2 < min_sec2_slack:
                min_sec2_slack = s2
            if s2 <= 0:
                sec2_transverse_ok = False

            se_lo = val.lo - (lft - hp + eta)
            se_hi = (rgt + hp - eta) - val.hi
            se = min(se_lo, se_hi)
            if min_eta_slack is None or se < min_eta_slack:
                min_eta_slack = se
            if se <= 0:
                eta_ok = False

    # 4. Stability checks for wide (and D ceiling)
    D_a_hi = rows["D"][5]
    D_le_12744 = D_a_hi <= 12744

    G_a_lo, G_a_hi = rows["G"][4], rows["G"][5]
    tg_lo, tg_hi = F(-G_a_hi, 32768), F(-G_a_lo, 32768)
    two = Iv.const(2)
    c_e = (one - a_iv.sq()) / (one + a_iv.sq())
    s_e = (two * a_iv) / (one + a_iv.sq())
    root = gal.isolate_and_bisect_root(gal.BIDWELL_P_ASC, F(467, 100), F(468, 100), bits=200)
    L_iv = Iv(F(*root["bisected_lo_frac"]), F(*root["bisected_hi_frac"]))
    M_iv = L_iv - Iv.const(3)
    Y_e = M_iv - two / s_e + M_iv * c_e / s_e

    if tg_lo > 0 and tg_hi < 1:
        d_lo = (1 - tg_hi * tg_hi) / (1 + tg_hi * tg_hi)
        d_hi = (1 - tg_lo * tg_lo) / (1 + tg_lo * tg_lo)
        e_lo = (2 * tg_lo) / (1 + tg_lo * tg_lo)
        e_hi = (2 * tg_hi) / (1 + tg_hi * tg_hi)
        g_contains_phi = (tg_lo <= b_iv.lo) and (b_iv.hi <= tg_hi)
        k_g = Iv((c_e * Iv.const(d_lo) - s_e * Iv.const(e_hi)).lo, (c_e * Iv.const(d_hi) - s_e * Iv.const(e_lo)).hi)
        m_g = Iv((s_e * Iv.const(d_hi) + c_e * Iv.const(e_lo)).lo, min(F(1), (s_e * Iv.const(d_lo) + c_e * Iv.const(e_hi)).hi))
        dJg = m_g - k_g + (k_g * Iv(d_lo, d_hi) - m_g * Iv(e_lo, e_hi)) * Y_e
        G_stab_ok = (
            F("0.593") < e_lo
            and e_hi < F("0.64")
            and d_hi < F("0.806")
            and g_contains_phi
            and k_g.lo >= 0
            and k_g.hi < F("0.25")
            and m_g.lo > F("0.96")
            and dJg.lo > F("0.34")
        )
        dJg_lo = float(dJg.lo)
    else:
        G_stab_ok = False
        dJg_lo = -1.0

    # 5. Exact algebraic Bidwell witness containment (BOTH positions AND angles!)
    nf_w = geo.NumberField(
        witness_data["polynomial"],
        F(witness_data["root_interval"][0]),
        F(witness_data["root_interval"][1]),
    )
    side_poly_f = [F(s_c) for s_c in witness_data["side"]]
    witness_pos_ok = True
    witness_ang_ok = True
    for fam_nm, st_nm in FAM_TO_STRESS.items():
        if st_nm not in rows:
            continue
        row = witness_data["poses"][fam_nm]
        xf_p = [F(s_c) for s_c in row["x"]]
        yf_p = [F(s_c) for s_c in row["y"]]
        # Stress frame: (x, y)_stress = (L - y_fam, x_fam)
        xs_p = nf_w.sub(side_poly_f, yf_p)
        xs = eval_poly_f_iv(xs_p, a_iv)
        ys = eval_poly_f_iv(xf_p, a_iv)
        bx = rows[st_nm]
        if not (
            F(bx[0], 100000) <= xs.lo
            and xs.hi <= F(bx[1], 100000)
            and F(bx[2], 100000) <= ys.lo
            and ys.hi <= F(bx[3], 100000)
        ):
            witness_pos_ok = False
        # Exact angle in stress frame: rotation by +90 deg CCW sends axis (c, s) -> (-s, c).
        # Modulo pi/2, the unit-square orientation in stress frame has tan(theta/2) =
        # a_iv for A..F, -b_iv for G, 0 for axis-aligned squares.
        if st_nm in ("A", "B", "C", "D", "E", "F"):
            t_wit = a_iv
        elif st_nm == "G":
            t_wit = Iv(-b_iv.hi, -b_iv.lo)
        else:
            t_wit = Iv.const(0)
        if not (F(bx[4], 32768) <= t_wit.lo and t_wit.hi <= F(bx[5], 32768)):
            witness_ang_ok = False

    # 6. Coordinate error vs reference & discrete exchange-barrier disjointness
    max_err_1e5 = 0
    for nm, bx in rows.items():
        rx, ry = REF_17[nm]
        ex = max(abs(bx[0] - rx), abs(bx[1] - rx))
        ey = max(abs(bx[2] - ry), abs(bx[3] - ry))
        max_err_1e5 = max(max_err_1e5, ex, ey)

    # Check pairwise disjointness of all 17 boxes in L_inf (for exchange barrier)
    boxes_pairwise_disjoint = True
    min_box_gap_1e5 = 10**9
    nms = list(rows.keys())
    for ii in range(len(nms)):
        for jj in range(ii + 1, len(nms)):
            bi, bj = rows[nms[ii]], rows[nms[jj]]
            gx = max(bi[0] - bj[1], bj[0] - bi[1])
            gy = max(bi[2] - bj[3], bj[2] - bi[3])
            gap = max(gx, gy)
            if gap < min_box_gap_1e5:
                min_box_gap_1e5 = gap
            if gap <= 0:
                boxes_pairwise_disjoint = False

    passed = (
        angles_ok
        and stacks_ok
        and all_125_ok
        and sec2_transverse_ok
        and witness_pos_ok
        and witness_ang_ok
        and boxes_pairwise_disjoint
        and ((not is_wide) or (eta_ok and D_le_12744 and G_stab_ok))
    )
    return {
        "passed": passed,
        "angles_ok": angles_ok,
        "stacks_ok": stacks_ok,
        "stack_offsets_hi": {
            "SW_V": float(off_sw_v),
            "SE_W": float(off_se_w),
            "SW_U": float(off_sw_u),
            "V_A_sum": float(off_va_sum),
        },
        "axes_checked": axes_checked,
        "all_125_axes_rejected": all_125_ok,
        "min_axis_margin": float(min_axis_margin) if min_axis_margin is not None else None,
        "worst_axis": worst_axis,
        "sec2_transverse_ok": sec2_transverse_ok,
        "min_sec2_slack": float(min_sec2_slack) if min_sec2_slack is not None else None,
        "all_5_eta_margins_ok": eta_ok,
        "min_eta_slack": float(min_eta_slack) if min_eta_slack is not None else None,
        "D_a_hi": D_a_hi,
        "D_le_12744": D_le_12744,
        "G_stability_ok": G_stab_ok,
        "dJg_lo": dJg_lo,
        "exact_witness_pos_inside": witness_pos_ok,
        "exact_witness_ang_inside": witness_ang_ok,
        "max_ref_err_1e5": max_err_1e5,
        "boxes_pairwise_disjoint": boxes_pairwise_disjoint,
        "min_box_gap_1e5": min_box_gap_1e5,
    }


def compare_tables(w1_rows: dict[str, list[int]], sub_rows: dict[str, list[int]]) -> dict:
    assert set(w1_rows.keys()) == set(sub_rows.keys())
    strict_subset = True
    max_tighter_pos = 0
    max_tighter_ang = 0
    wider_entries: list[str] = []
    for nm, wb in w1_rows.items():
        sb = sub_rows[nm]
        # wb subset sb iff wb[0]>=sb[0], wb[1]<=sb[1], wb[2]>=sb[2], wb[3]<=sb[3], wb[4]>=sb[4], wb[5]<=sb[5]
        checks = [
            ("xmin", wb[0] - sb[0]),
            ("xmax", sb[1] - wb[1]),
            ("ymin", wb[2] - sb[2]),
            ("ymax", sb[3] - wb[3]),
            ("amin", wb[4] - sb[4]),
            ("amax", sb[5] - wb[5]),
        ]
        for k, diff in checks:
            if diff < 0:
                strict_subset = False
                wider_entries.append(f"{nm}.{k}:{diff}")
            else:
                if k in ("amin", "amax"):
                    max_tighter_ang = max(max_tighter_ang, diff)
                else:
                    max_tighter_pos = max(max_tighter_pos, diff)
    return {
        "w1_subset_of_submission": strict_subset,
        "wider_entries": wider_entries,
        "max_pos_tightening_1e5": max_tighter_pos,
        "max_ang_tightening_1_32768": max_tighter_ang,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("source_dir", help="Path to unpacked submission source/")
    parser.add_argument("out_dir", help="Path to W1 out/ directory containing w1_boxes*.txt")
    parser.add_argument("--receipt", required=True, help="Output JSON receipt path")
    args = parser.parse_args(argv)

    src = Path(args.source_dir)
    out_dir = Path(args.out_dir)

    # Compute exact algebraic Bidwell endpoint parameters (a_iv, b_iv)
    h255 = gal.verify_h255_to_bidwell_identity()
    t_iso = gal.isolate_and_bisect_root(h255["Q_asc"], F(35, 100), F(38, 100), bits=200)
    a_iv = Iv(F(*t_iso["bisected_lo_frac"]), F(*t_iso["bisected_hi_frac"]))
    witness_data = json.loads((src / "upper" / "witness.json").read_text(encoding="ascii"))
    b_poly = [F(x) for x in witness_data["b"]]
    b_iv = eval_poly_f_iv(b_poly, a_iv)

    L_exact = Iv(F("4.675530093"), F("4.675530094"))
    L_wide = Iv(F("4.67553"), F("4.676"))

    w1_17 = load_boxes(out_dir / "w1_boxes17.txt")
    w1_16 = load_boxes(out_dir / "w1_boxes16.txt")
    w1_w = load_boxes(out_dir / "w1_boxeswide.txt")
    w1_nc5 = load_boxes(out_dir / "w1_boxes_nc5_4690.txt")

    sub_17 = load_boxes(src / "regions" / "boxes17.txt")
    sub_16 = load_boxes(src / "regions" / "boxes16.txt")
    sub_w = load_boxes(src / "regions" / "boxeswide.txt")

    res_17 = check_bridge_table(w1_17, L_exact, False, a_iv, b_iv, witness_data)
    res_16 = check_bridge_table(w1_16, L_exact, False, a_iv, b_iv, witness_data)
    res_w = check_bridge_table(w1_w, L_wide, True, a_iv, b_iv, witness_data)

    cmp_17 = compare_tables(w1_17, sub_17)
    cmp_16 = compare_tables(w1_16, sub_16)
    cmp_w = compare_tables(w1_w, sub_w)

    # Negative / tamper controls (ALL must fail!)
    # TC1: enlarged side 4.690 boxes
    tc1 = check_bridge_table(w1_nc5, Iv(F("4.67553"), F("4.690")), True, a_iv, b_iv, witness_data)

    # TC2: widen B to include zero tilt in w1_boxeswide
    t_b0 = {k: list(v) for k, v in w1_w.items()}
    t_b0["B"][4] = 0
    tc2 = check_bridge_table(t_b0, L_wide, True, a_iv, b_iv, witness_data)

    # TC3: widen G to include zero tilt in w1_boxeswide
    t_g0 = {k: list(v) for k, v in w1_w.items()}
    t_g0["G"][5] = 0
    tc3 = check_bridge_table(t_g0, L_wide, True, a_iv, b_iv, witness_data)

    # TC4: push D upper angle past 12744 in w1_boxeswide
    t_d = {k: list(v) for k, v in w1_w.items()}
    t_d["D"][5] = 12900
    tc4 = check_bridge_table(t_d, L_wide, True, a_iv, b_iv, witness_data)

    # TC5: shift F box by +0.20 in x in w1_boxes17 (breaches axes, transverse & witness!)
    t_f = {k: list(v) for k, v in w1_17.items()}
    t_f["F"][0] += 20000
    t_f["F"][1] += 20000
    tc5 = check_bridge_table(t_f, L_exact, False, a_iv, b_iv, witness_data)

    def failed_keys(r: dict, wide_mode: bool) -> list[str]:
        keys = [
            "angles_ok",
            "stacks_ok",
            "all_125_axes_rejected",
            "sec2_transverse_ok",
            "exact_witness_pos_inside",
            "exact_witness_ang_inside",
            "boxes_pairwise_disjoint",
        ]
        if wide_mode:
            keys.extend(["all_5_eta_margins_ok", "D_le_12744", "G_stability_ok"])
        return [k for k in keys if not r[k]]

    all_pos_ok = res_17["passed"] and res_16["passed"] and res_w["passed"]
    all_neg_refused = (
        (not tc1["passed"])
        and (not tc2["passed"])
        and (not tc3["passed"])
        and (not tc4["passed"])
        and (not tc5["passed"])
    )

    report = {
        "all_positive_tables_passed": all_pos_ok,
        "all_5_tamper_controls_refused": all_neg_refused,
        "w1_boxes17": res_17,
        "w1_boxes16": res_16,
        "w1_boxeswide": res_w,
        "comparison_vs_submission": {
            "boxes17": cmp_17,
            "boxes16": cmp_16,
            "boxeswide": cmp_w,
        },
        "tamper_controls": {
            "tc1_side_4690_refused": not tc1["passed"],
            "tc1_failed_checks": failed_keys(tc1, True),
            "tc1_min_axis_margin": tc1["min_axis_margin"],
            "tc2_widen_B_to_zero_refused": not tc2["passed"],
            "tc2_failed_checks": failed_keys(tc2, True),
            "tc3_widen_G_to_zero_refused": not tc3["passed"],
            "tc3_failed_checks": failed_keys(tc3, True),
            "tc4_push_D_past_12744_refused": not tc4["passed"],
            "tc4_failed_checks": failed_keys(tc4, True),
            "tc5_shift_F_plus_020_refused": not tc5["passed"],
            "tc5_failed_checks": failed_keys(tc5, False),
            "tc5_min_axis_margin": tc5["min_axis_margin"],
        },
    }

    Path(args.receipt).write_text(json.dumps(report, indent=2) + "\n", encoding="ascii")
    print("W1_BRIDGE_17:", res_17["passed"], "min_axis=", f"{res_17['min_axis_margin']:.6f}",
          "min_eta=", f"{res_17['min_eta_slack']:.6f}",
          "wit_pos=", res_17["exact_witness_pos_inside"],
          "wit_ang=", res_17["exact_witness_ang_inside"],
          "subset=", cmp_17["w1_subset_of_submission"])
    print("W1_BRIDGE_16:", res_16["passed"], "min_axis=", f"{res_16['min_axis_margin']:.6f}",
          "min_eta=", f"{res_16['min_eta_slack']:.6f}",
          "wit_pos=", res_16["exact_witness_pos_inside"],
          "wit_ang=", res_16["exact_witness_ang_inside"],
          "subset=", cmp_16["w1_subset_of_submission"])
    print("W1_BRIDGE_WIDE:", res_w["passed"], "min_axis=", f"{res_w['min_axis_margin']:.6f}",
          "min_eta=", f"{res_w['min_eta_slack']:.6f}",
          "D_hi=", res_w["D_a_hi"], "dJg_lo=", f"{res_w['dJg_lo']:.6f}",
          "wit_pos=", res_w["exact_witness_pos_inside"],
          "wit_ang=", res_w["exact_witness_ang_inside"],
          "subset=", cmp_w["w1_subset_of_submission"])
    print("TAMPER_CONTROLS_ALL_REFUSED:", all_neg_refused,
          [not tc1["passed"], not tc2["passed"], not tc3["passed"], not tc4["passed"], not tc5["passed"]])

    assert all_pos_ok, "One or more W1 region tables failed bridge verification!"
    assert all_neg_refused, "One or more tamper controls failed to refuse!"
    return 0


if __name__ == "__main__":
    sys.exit(main())
