#!/usr/bin/env python3
"""Independent clean-room audit of DrTorkal #1253 data and mathematical claims.

Imports ONLY our frozen Commit-2 clean-room modules (cleanroom_galois_s18, cleanroom_geometry)
and Python 3.14 standard library. Imports NOTHING from the submission.
"""

from __future__ import annotations

import argparse
import itertools
import json
import math
import subprocess
import sys
from fractions import Fraction as F
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cleanroom_galois_s18 as gal
import cleanroom_geometry as geo
from cleanroom_geometry import Iv


def audit_claim_g_and_upper(src: Path) -> dict:
    witness_path = src / "upper" / "witness.json"
    w = json.loads(witness_path.read_text(encoding="ascii"))
    p_wit = w["polynomial"]
    h255 = gal.verify_h255_to_bidwell_identity()
    q_ours = h255["Q_asc"]
    poly_match = (p_wit == q_ours)

    exact_text = (src / "exact_side.py").read_text(encoding="ascii")
    s_present = all(str(c) in exact_text for c in gal.BIDWELL_P_ASC)

    gal_p = gal.certify_galois_sn(p_wit, prime_limit=5000)
    gal_s = gal.certify_galois_sn(gal.BIDWELL_P_ASC, prime_limit=5000)

    lo_r = F(w["root_interval"][0])
    hi_r = F(w["root_interval"][1])
    nf = geo.NumberField(p_wit, lo_r, hi_r)
    side_nf = [F(x) for x in w["side"]]
    names = sorted(w["poses"].keys())
    poses_nf = []
    for name in names:
        row = w["poses"][name]
        poses_nf.append((
            [F(x) for x in row["x"]],
            [F(x) for x in row["y"]],
            [F(x) for x in row["ux"]],
            [F(x) for x in row["uy"]],
        ))
    v_upper = geo.verify_packing_nf(nf, side_nf, poses_nf)

    eps = F(1, 10**60)
    idx_a = names.index("a")
    idx_b = names.index("b")
    tamper_a = list(poses_nf)
    xa, ya, ca, sa = tamper_a[idx_a]
    xa_bad = list(xa)
    xa_bad[0] = xa_bad[0] - eps
    tamper_a[idx_a] = (xa_bad, ya, ca, sa)
    v_tamper_a = geo.verify_packing_nf(nf, side_nf, tamper_a)

    tamper_b = list(poses_nf)
    xb, yb, cb, sb = tamper_b[idx_b]
    xb_bad = list(xb)
    xb_bad[0] = xb_bad[0] - eps
    tamper_b[idx_b] = (xb_bad, yb, cb, sb)
    v_tamper_b = geo.verify_packing_nf(nf, side_nf, tamper_b)

    base_map = dict(zip(names, poses_nf))

    def move_pose(lam: F, mu: F, rho: F, zeta: F, delta: F, t_r: F) -> list:
        m = dict(base_map)
        for nm, dist in [("D", lam), ("E", lam + mu)]:
            x, y, c, s = m[nm]
            d_nf = [dist]
            m[nm] = (nf.sub(x, nf.mul(c, d_nf)), nf.sub(y, nf.mul(s, d_nf)), c, s)
        xa0, ya0, ca0, sa0 = m["a"]
        m["a"] = (xa0, nf.add(ya0, [delta]), ca0, sa0)
        cr = (1 - t_r * t_r) / (1 + t_r * t_r)
        sr = (2 * t_r) / (1 + t_r * t_r)
        hr = (cr + abs(sr)) / 2
        m["R"] = ([hr + rho], [1 + zeta + hr], [cr], [sr])
        return [m[nm] for nm in names]

    step = F(1, 200)
    base_params = dict(lam=2 * step, mu=2 * step, rho=2 * step, zeta=4 * step, delta=2 * step, t_r=F(0))
    motion_cases = [("interior_sample", dict(base_params))]
    for key in ["lam", "mu", "rho", "zeta", "delta", "t_r"]:
        for sgn in (-1, 1):
            p2 = dict(base_params)
            p2[key] += sgn * (F(1, 100) if key == "t_r" else step)
            motion_cases.append((f"{key}_{'+' if sgn > 0 else '-'}", p2))
    corner_p = dict(lam=F(0), mu=F(0), rho=F(1, 50), zeta=F(0), delta=F(1, 2000), t_r=F(-1, 40))
    tau = F(80, 1599) * (corner_p["rho"] + F(1599, 1601) - 1)
    motion_cases.append(("corner_strict_lift", dict(corner_p)))
    for z_val in (F(0), step):
        cp = dict(corner_p)
        cp["zeta"] = z_val
        cp["delta"] = z_val + tau
        motion_cases.append((f"corner_contact_zeta_{z_val}", cp))

    motion_results = []
    for label, prm in motion_cases:
        vr = geo.verify_packing_nf(nf, side_nf, move_pose(**prm))
        motion_results.append({
            "label": label,
            "valid": vr["valid"],
            "wall_contacts": vr["wall_exact_contacts"],
            "pair_contacts": vr["pair_exact_contacts"],
        })

    bad_lift = dict(corner_p)
    bad_lift["zeta"] = step
    bad_lift["delta"] = step + tau + eps
    v_bad_lift = geo.verify_packing_nf(nf, side_nf, move_pose(**bad_lift))
    bad_wall = dict(base_params)
    bad_wall["rho"] = -eps
    v_bad_wall = geo.verify_packing_nf(nf, side_nf, move_pose(**bad_wall))

    rivals_data = json.loads((src / "competitors" / "rivals.json").read_text(encoding="ascii"))
    rival_results = []
    for item in rivals_data:
        side_r = F(item["L"])
        poses_r = []
        for x_s, y_s, t_s in item["squares"]:
            x, y, t_q = F(x_s), F(y_s), F(t_s)
            c, s = (1 - t_q * t_q) / (1 + t_q * t_q), (2 * t_q) / (1 + t_q * t_q)
            poses_r.append((x + side_r / 2, y + side_r / 2, c, s))
        vr = geo.verify_packing_exact(side_r, poses_r)
        rival_results.append({
            "trial": item["trial"],
            "L": item["L"],
            "valid": vr["valid"],
            "above_bidwell_L": side_r > F("4.675530093604551"),
        })

    return {
        "polynomial_matches_h255_Q": poly_match,
        "exact_side_S_matches_n017": s_present,
        "galois_P_S18": gal_p["certified_galois_S_n"],
        "galois_S_S18": gal_s["certified_galois_S_n"],
        "galois_primes_S": {
            "18": gal_s["witness_n_cycle"],
            "1_17": gal_s["witness_1_and_n_minus_1"],
            "2_odd": gal_s["witness_transposition_from_cycle"],
        },
        "upper_witness_nf": v_upper,
        "upper_tamper_a_rejected": (not v_tamper_a["valid"]) and len(v_tamper_a["wall_violations"]) == 1,
        "upper_tamper_b_rejected": (not v_tamper_b["valid"]) and len(v_tamper_b["pair_violations"]) == 1,
        "motions_all_16_valid": all(r["valid"] for r in motion_results) and len(motion_results) == 16,
        "motions_detail": motion_results,
        "motion_tamper_lift_rejected": (not v_bad_lift["valid"]) and len(v_bad_lift["pair_violations"]) == 1,
        "motion_tamper_wall_rejected": (not v_bad_wall["valid"]) and len(v_bad_wall["wall_violations"]) == 1,
        "rivals_all_5_valid": all(r["valid"] and r["above_bidwell_L"] for r in rival_results),
        "rivals_detail": rival_results,
    }


def audit_23_cell_cover_and_orbits(src: Path) -> dict:
    U = F(1169, 250)
    M = U / 2
    A_c = F(135, 100)
    B_w = F(1455, 1000)
    D_in = M - B_w

    def rot90_ccw(pt: tuple[F, F]) -> tuple[F, F]:
        dx, dy = pt[0] - M, pt[1] - M
        return (M - dy, M + dx)

    def rect(x0: F, y0: F, x1: F, y1: F) -> geo.Polygon:
        return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]

    w_strip = (U - 2 * A_c) / 3
    base_4 = [
        rect(F(1, 2), F(1, 2), A_c, A_c),
        rect(A_c, F(1, 2), A_c + w_strip, B_w),
        rect(A_c + w_strip, F(1, 2), A_c + 2 * w_strip, B_w),
        rect(A_c + 2 * w_strip, F(1, 2), U - A_c, B_w),
    ]
    outer_cells: list[geo.Polygon] = []
    for k in range(4):
        for poly in base_4:
            p = list(poly)
            for _ in range(k):
                p = [rot90_ccw(pt) for pt in p]
            outer_cells.append(geo.poly_ensure_ccw(p))

    def shift(pts: list[tuple[F, F]]) -> geo.Polygon:
        return geo.poly_ensure_ccw([(M + x, M + y) for x, y in pts])

    inner_rel = [
        [(F(0), F(44, 100)), (F(375, 1000), F(30, 100)), (F(375, 1000), F(-30, 100)),
         (F(0), F(-44, 100)), (F(-375, 1000), F(-30, 100)), (F(-375, 1000), F(30, 100))],
        [(F(375, 1000), F(30, 100)), (D_in, F(44, 100)), (D_in, F(-44, 100)), (F(375, 1000), F(-30, 100))],
        [(-F(375, 1000), F(30, 100)), (-D_in, F(44, 100)), (-D_in, F(-44, 100)), (-F(375, 1000), F(-30, 100))],
        [(F(0), D_in), (D_in, D_in), (D_in, F(44, 100)), (F(375, 1000), F(30, 100)), (F(0), F(44, 100))],
        [(F(0), D_in), (-D_in, D_in), (-D_in, F(44, 100)), (-F(375, 1000), F(30, 100)), (F(0), F(44, 100))],
        [(F(0), -D_in), (D_in, -D_in), (D_in, F(-44, 100)), (F(375, 1000), F(-30, 100)), (F(0), F(-44, 100))],
        [(F(0), -D_in), (-D_in, -D_in), (-D_in, F(-44, 100)), (-F(375, 1000), F(-30, 100)), (F(0), F(-44, 100))],
    ]
    inner_cells = [shift(pts) for pts in inner_rel]
    all_23 = outer_cells + inner_cells

    centre_box = (F(1, 2), F(1, 2), U - F(1, 2), U - F(1, 2))
    cov_res = geo.verify_cover_exact(centre_box, all_23)

    # Exact open-disk radius < 1/2 check for all 7 inner cells (at both D=0.883 and D=0.8835)
    inner_diam_lt_1 = all(geo.poly_diameter_sq(p) < 1 for p in inner_cells)
    D_six = F(8835, 10000)
    six_inner_rel = [
        inner_rel[0],
        [(F(375, 1000), F(30, 100)), (D_six, F(44, 100)), (D_six, F(-44, 100)), (F(375, 1000), F(-30, 100))],
        [(F(0), D_six), (D_six, D_six), (D_six, F(44, 100)), (F(375, 1000), F(30, 100)), (F(0), F(44, 100))],
    ]
    # Also check cover.md's exact disks: upper cell around (0.444, 0.665), central (0,0), right (0.75, 0)
    disks = [(F(0), F(0)), (F(75, 100), F(0)), (F(444, 1000), F(665, 1000))]
    six_disks_ok = all(
        all((x - cx) ** 2 + (y - cy) ** 2 < F(1, 4) for x, y in poly)
        for poly, (cx, cy) in zip(six_inner_rel, disks)
    )

    # Exact algebraic check of outer corner capacity (A = 1.35 < 1 + 1/(2*sqrt(2)))
    # and outer side cell capacity (global/cover.md eq. (87) for B=1.455, w = 1.976/3 < 0.659)
    corner_alg_ok = (A_c - 1) ** 2 * 8 < 1  # (0.35)^2 * 8 = 0.98 < 1 => A < 1 + 1/(2*sqrt(2))
    side_width_ok = w_strip < F(659, 1000)
    # Verify exact polynomial identity for 1000*(1+t^2)^2*(1 + s*(a/2 - B) - 0.659*c) vs
    # 15/16 - 13*u + u^2*(623.5 - 592*u + 1659*u^2) at u = t - 1/2 (check at 6 points => exact deg-4 identity)
    side_poly_identity_ok = True
    for k in range(6):
        t = F(k, 5)
        u = t - F(1, 2)
        c = (1 - t * t) / (1 + t * t)
        s = (2 * t) / (1 + t * t)
        lhs = F(1000) * (1 + t * t) ** 2 * (1 + s * ((c + s) / 2 - B_w) - F(659, 1000) * c)
        rhs = F(15, 16) - 13 * u + u * u * (F(1247, 2) - 592 * u + 1659 * u * u)
        if lhs != rhs:
            side_poly_identity_ok = False
    # Check inner quadratic 623.5 - 592*u + 1659*u^2 >= 327.5 for all u in [-1/2, 1/2] (actually all R: min at u=592/3318)
    min_inner_q = F(1247, 2) - F(592 * 592, 4 * 1659)
    disc_outer_q = F(13 * 13) - 4 * F(15, 16) * F(655, 2)  # 169 - 1228.125 < 0
    side_alg_ok = side_width_ok and side_poly_identity_ok and (min_inner_q >= F(655, 2)) and (disc_outer_q < 0)

    # 6-center feasible example at 5*sqrt(2)/4
    nf2 = geo.NumberField([-2, 0, 1], F(14, 10), F(15, 10))
    pts_6 = [(-5, 1), (-3, -5), (5, -5), (5, 3), (-1, 5), (1, -1)]
    c45 = [F(0), F(1, 2)]
    poses_6 = [([F(5), F(px, 8)], [F(5), F(py, 8)], c45, c45) for px, py in pts_6]
    v6_ex = geo.verify_packing_nf(nf2, [F(10)], poses_6)

    # Independent orbit census verification
    uniform_lines = (src / "certificates" / "uniform.txt").read_text(encoding="ascii").splitlines()
    cert_masks = [tuple(ln.split()[:2]) for ln in uniform_lines]
    inner_coords = [(0, 0), (1, 0), (-1, 0), (1, 1), (-1, 1), (1, -1), (-1, -1)]
    v4_outer_inner = [
        (lambda i: i, lambda x, y: (x, y)),
        (lambda i: (4 - i) % 16, lambda x, y: (-x, y)),
        (lambda i: (12 - i) % 16, lambda x, y: (x, -y)),
        (lambda i: (8 + i) % 16, lambda x, y: (-x, -y)),
    ]
    d4_outer = [(lambda i, t=t, s=s: (4 * t + s * i) % 16) for t in range(4) for s in (1, -1)]

    my_masks: list[tuple[str, str]] = []
    counts_by_m = {}
    for m in range(1, 6):
        m_cnt = 0
        for holes in itertools.combinations(range(16), m - 1):
            imgs = [tuple(sorted(g(i) for i in holes)) for g in d4_outer]
            if min(imgs) != holes:
                continue
            stab_v4 = [
                fin for fout, fin in v4_outer_inner
                if tuple(sorted(fout(i) for i in holes)) == holes
            ]
            for inn in itertools.combinations(range(7), m):
                inn_imgs = [
                    tuple(sorted(inner_coords.index(fin(*inner_coords[j])) for j in inn))
                    for fin in stab_v4
                ]
                if min(inn_imgs) == inn:
                    o_str = "".join("0" if i in holes else "1" for i in range(16))
                    i_str = "".join("1" if j in inn else "0" for j in range(7))
                    my_masks.append((o_str, i_str))
                    m_cnt += 1
        counts_by_m[m] = m_cnt

    masks_match_exact = (set(my_masks) == set(cert_masks)) and (len(my_masks) == len(cert_masks) == 8206)

    return {
        "cover_exact": cov_res,
        "inner_7_diam_lt_1": inner_diam_lt_1,
        "six_inner_7_disks_lt_half_at_1767": six_disks_ok,
        "outer_4_corners_cap1_exact": corner_alg_ok,
        "outer_12_sides_cap1_exact": side_alg_ok,
        "six_center_feasible_example_valid": v6_ex["valid"],
        "orbit_counts_by_m": counts_by_m,
        "total_masks": len(my_masks),
        "cert_masks_exact_match": masks_match_exact,
    }


def audit_stress_and_stability_and_family(src: Path) -> dict:
    pi = geo.pi_iv(terms=24)
    ang_lo = (pi * Iv.const(F(1, 6))).lo
    ang_hi = (pi * Iv.const(F(1, 4))).hi
    root = gal.isolate_and_bisect_root(gal.BIDWELL_P_ASC, F(467, 100), F(468, 100), bits=200)
    L_iv = Iv(F(*root["bisected_lo_frac"]), F(*root["bisected_hi_frac"]))
    M_iv = L_iv - Iv.const(3)

    h255 = gal.verify_h255_to_bidwell_identity()
    t_iso = gal.isolate_and_bisect_root(h255["Q_asc"], F(35, 100), F(38, 100), bits=200)
    a_iv = Iv(F(*t_iso["bisected_lo_frac"]), F(*t_iso["bisected_hi_frac"]))
    w = json.loads((src / "upper" / "witness.json").read_text(encoding="ascii"))
    b_poly = [F(x) for x in w["b"]]
    b_iv = Iv.const(0)
    for coeff in reversed(b_poly):
        b_iv = b_iv * a_iv + Iv.const(coeff)

    one, two = Iv.const(1), Iv.const(2)
    c_e = (one - a_iv.sq()) / (one + a_iv.sq())
    s_e = (two * a_iv) / (one + a_iv.sq())
    d_e = (one - b_iv.sq()) / (one + b_iv.sq())
    e_e = (two * b_iv) / (one + b_iv.sq())
    k_e = c_e * d_e - s_e * e_e
    m_e = s_e * d_e + c_e * e_e
    X_e = M_iv + one - two / c_e - s_e + M_iv * s_e / c_e
    Y_e = M_iv - two / s_e + M_iv * c_e / s_e
    Xp_e = (M_iv - two * s_e) / c_e.sq() - c_e
    Yp_e = (two * c_e - M_iv) / s_e.sq()
    Hg_e = -e_e * X_e + d_e * Y_e
    Jg_e = m_e - k_e + (k_e * d_e - m_e * e_e) * Y_e
    Jt_e = -(M_iv + one) * s_e + M_iv * c_e + m_e - k_e - m_e * e_e * Y_e
    Kt_e = (M_iv + one) * c_e - M_iv * s_e
    z_e = -Hg_e / Jg_e
    alpha_e = -(d_e * Xp_e + e_e * (one + z_e * k_e) * Yp_e + z_e * Jt_e) / Kt_e
    pB_e = -d_e * Xp_e / alpha_e
    pF_e = -e_e * (one + z_e * k_e) * Yp_e / alpha_e

    mult_ok = (
        F("0.51") < Jg_e.lo and Jg_e.hi < F("0.52")
        and F("0.98") < Kt_e.lo and Kt_e.hi < F("0.99")
        and F("0.083") < z_e.lo and z_e.hi < F("0.084")
        and F("0.291") < alpha_e.lo and alpha_e.hi < F("0.292")
        and F("0.271") < pB_e.lo and pB_e.hi < F("0.272")
        and F("0.707") < pF_e.lo and pF_e.hi < F("0.708")
    )

    # 1D bounds over [pi/6, pi/4] in 512 radian subintervals
    N_sub = 512
    hess_1d_ok = True
    max_Xpp = F(-10)
    max_Ypp = F(-10)
    for idx in range(N_sub):
        u0 = ang_lo + (ang_hi - ang_lo) * idx / N_sub
        u1 = ang_lo + (ang_hi - ang_lo) * (idx + 1) / N_sub
        th = Iv(u0, u1)
        c = th.cos(terms=16).tighten_bits(64)
        s = th.sin(terms=16).tighten_bits(64)
        X = M_iv + one - two / c - s + M_iv * s / c
        Y = M_iv - two / s + M_iv * c / s
        Xp = (M_iv - two * s) / c.sq() - c
        Yp = (two * c - M_iv) / s.sq()
        Xpp = s - two * (one + s.sq() - M_iv * s) / (c.sq() * c)
        Ypp = -two * (one + c.sq() - M_iv * c) / (s.sq() * s)
        dK = -(M_iv + one) * s + M_iv * c
        if Xpp.hi > max_Xpp:
            max_Xpp = Xpp.hi
        if Ypp.hi > max_Ypp:
            max_Ypp = Ypp.hi
        if not (
            X.lo > F("0.81")
            and Xp.abs().hi < F("0.19")
            and Xpp.hi < F("-0.24")
            and F("0.52") < Y.lo and Y.hi < F("1")
            and Yp.abs().hi < F("0.524")
            and Ypp.hi < F("-1.66")
            and F("-0.72") < dK.lo and dK.hi < F("0.12")
        ):
            hess_1d_ok = False
            break

    c_box = Iv(ang_lo, ang_hi).cos(terms=16).tighten_bits(48)
    s_box = Iv(ang_lo, ang_hi).sin(terms=16).tighten_bits(48)
    tg_box = Iv(2 * ang_lo, 2 * ang_hi)
    k_box = Iv(max(F(0), tg_box.cos(terms=16).lo), tg_box.cos(terms=16).hi)
    m_box = tg_box.sin(terms=16).tighten_bits(48)
    t2g_box = Iv(3 * ang_lo, 3 * ang_hi)
    c_t2g = Iv(t2g_box.cos(terms=16).lo, min(F(0), t2g_box.cos(terms=16).hi))
    km_sum = Iv(F("0.866"), F("1.415"))
    ek_dm = Iv(max(F(0), t2g_box.sin(terms=16).lo), min(F(1), t2g_box.sin(terms=16).hi))
    Y_box = Iv(F("0.52"), F(1))
    R_box = (M_iv + one) * c_box + M_iv * s_box
    S_box = (M_iv + one) * s_box + M_iv * c_box

    Trr_hi = (c_box * Iv.const(max_Xpp)).hi
    Tff_hi = (s_box * (one + z_e * k_box) * Iv.const(max_Ypp)).hi
    Ttt_hi = (-alpha_e * S_box + z_e * (-R_box + km_sum - k_box * s_box * Y_box)).hi
    Tgg_hi = (-c_box * Iv.const(F("0.81")) - s_box * Y_box + z_e * (km_sum - two * ek_dm * Y_box)).hi
    Trg_hi = (s_box * Iv.const(F("0.19"))).hi
    Tfg_hi = ((c_box + z_e * c_t2g) * Iv.const(F("0.524"))).abs().hi
    Tft_hi = (z_e * s_box * m_box * Iv.const(F("0.524"))).hi
    Ttg_hi = (z_e * (km_sum - ek_dm * Y_box)).abs().hi

    hess_bounds_ok = (
        Trr_hi < F("-0.169")
        and Tff_hi < F("-0.83")
        and Ttt_hi < F("-0.70")
        and Tgg_hi < F("-0.71")
        and Trg_hi < F("0.135")
        and Tfg_hi < F("0.455")
        and Tft_hi < F("0.032")
        and Ttg_hi < F("0.119")
    )

    ws = [F(1), F("0.65"), F("0.4"), F(1)]
    diags = [F("0.169"), F("0.83"), F("0.70"), F("0.71")]
    offs = {(0, 3): F("0.135"), (1, 3): F("0.455"), (1, 2): F("0.032"), (2, 3): F("0.119")}
    slacks = [w * w * (d - F("0.03")) for w, d in zip(ws, diags)]
    for (i, j), v in offs.items():
        slacks[i] -= ws[i] * ws[j] * v
        slacks[j] -= ws[i] * ws[j] * v
    sdd_ok = all(s > 0 for s in slacks)

    # Check boxeswide.txt & boxes17.txt
    wide_rows = {}
    for ln in (src / "regions" / "boxeswide.txt").read_text(encoding="ascii").splitlines():
        if ln.strip():
            parts = ln.split()
            wide_rows[parts[0]] = [int(v) for v in parts[1:]]

    D_a_hi = wide_rows["D"][5]
    D_tan_le_12744 = (D_a_hi <= 12744)
    td = F(12744, 32768)
    cos_td = (1 - td * td) / (1 + td * td)
    sin_td = (2 * td) / (1 + td * td)
    D_trig_ok = (cos_td > F("0.737")) and (sin_td < F("0.676")) and (c_e.lo > F("0.737")) and (s_e.hi < F("0.676"))

    G_a_lo, G_a_hi = wide_rows["G"][4], wide_rows["G"][5]
    tg_lo, tg_hi = F(-G_a_hi, 32768), F(-G_a_lo, 32768)
    d_lo = (1 - tg_hi * tg_hi) / (1 + tg_hi * tg_hi)
    d_hi = (1 - tg_lo * tg_lo) / (1 + tg_lo * tg_lo)
    e_lo = (2 * tg_lo) / (1 + tg_lo * tg_lo)
    e_hi = (2 * tg_hi) / (1 + tg_hi * tg_hi)
    g_contains_phi = (tg_lo <= b_iv.lo) and (b_iv.hi <= tg_hi)
    # Exact monotonic bounds for k = cos(theta* + g) and m = sin(theta* + g) since theta* + g in (75, 81) deg subset [0, 90] deg
    k_lo_exact = (c_e * Iv.const(d_lo) - s_e * Iv.const(e_hi)).lo
    k_hi_exact = (c_e * Iv.const(d_hi) - s_e * Iv.const(e_lo)).hi
    m_lo_exact = (s_e * Iv.const(d_hi) + c_e * Iv.const(e_lo)).lo
    m_hi_exact = min(F(1), (s_e * Iv.const(d_lo) + c_e * Iv.const(e_hi)).hi)
    k_g = Iv(k_lo_exact, k_hi_exact)
    m_g = Iv(m_lo_exact, m_hi_exact)
    dJg = m_g - k_g + (k_g * Iv(d_lo, d_hi) - m_g * Iv(e_lo, e_hi)) * Y_e
    G_stab_ok = (
        F("0.593") < e_lo and e_hi < F("0.64")
        and d_hi < F("0.806")
        and g_contains_phi
        and k_g.lo >= 0 and k_g.hi < F("0.25")
        and m_g.lo > F("0.96")
        and Y_e.hi < F("0.57")
        and dJg.lo > F("0.34")
    )

    # Check 125 axes & 5 eta margins on boxeswide.txt
    L_wide = Iv(F("4.67553"), F("4.676"))
    pos_w = {
        nm: (Iv(F(v[0], 100000), F(v[1], 100000)), Iv(F(v[2], 100000), F(v[3], 100000)))
        for nm, v in wide_rows.items()
    }
    t_w = {nm: (F(v[4], 32768), F(v[5], 32768)) for nm, v in wide_rows.items()}

    def ax_pt(tq: F) -> tuple[F, F]:
        return (1 - tq * tq) / (1 + tq * tq), (2 * tq) / (1 + tq * tq)

    u_w = {}
    for nm, (lo, hi) in t_w.items():
        c0, s0 = ax_pt(lo)
        c1, s1 = ax_pt(hi)
        u_w[nm] = (Iv(min(c0, c1), F(1) if lo <= 0 <= hi else max(c0, c1)), Iv(s0, s1))

    def dot_iv(p: tuple[Iv, Iv], q: tuple[Iv, Iv]) -> Iv:
        return p[0] * q[0] + p[1] * q[1]

    def v_iv(p: tuple[Iv, Iv]) -> tuple[Iv, Iv]:
        return (-p[1], p[0])

    def sub_iv(p: tuple[Iv, Iv], q: tuple[Iv, Iv]) -> tuple[Iv, Iv]:
        return (p[0] - q[0], p[1] - q[1])

    def h_pair(i: str, j: str) -> F:
        return min(
            ax_pt(a)[0] * ax_pt(b)[0] + ax_pt(a)[1] * ax_pt(b)[1]
            for a in t_w[i] for b in t_w[j]
        ) / 2

    pairs_spec = [
        ("SW", "U", (1, 3)), ("SW", "V", (2, 4)), ("SE", "W", (2, 4)),
        ("V", "A", (2,)), ("V", "C", (3,)), ("U", "E", (3,)),
        ("NW", "B", (-4,)), ("F", "W", (-2,)), ("G", "NE", (2,)),
        ("B", "P", (1,)), ("P", "G", (3,)), ("F", "Q", (1,)), ("G", "Q", (1,)),
        ("A", "B", (1, 3)), ("C", "D", (1, 3)), ("E", "F", (1, 3)),
        ("B", "D", (-2, -4)), ("D", "F", (-2, -4)), ("D", "G", (1,)),
    ]
    min_axis_margin: F | None = None
    axes_checked = 0
    for i, j, allowed in pairs_spec:
        if (t_w[i][1] < t_w[j][0] or t_w[j][1] < t_w[i][0]) and h_pair(i, j) > 0:
            width = min(
                (1 + abs(ax_pt(a)[0] * ax_pt(b)[0] + ax_pt(a)[1] * ax_pt(b)[1])
                 + abs(-ax_pt(a)[1] * ax_pt(b)[0] + ax_pt(a)[0] * ax_pt(b)[1])) / 2
                for a in t_w[i] for b in t_w[j]
            )
        else:
            width = F(1)
        axes_4 = (u_w[i], v_iv(u_w[i]), u_w[j], v_iv(u_w[j]))
        for idx, nvec in enumerate(axes_4, 1):
            for sgn in (1, -1):
                if sgn * idx in allowed:
                    continue
                axes_checked += 1
                if (i, j, sgn * idx) == ("D", "G", 4):
                    a_g, b_g = t_w["G"]
                    hi_list = []
                    for kk in range(32):
                        c0, s0 = ax_pt(a_g + (b_g - a_g) * kk / 32)
                        c1, s1 = ax_pt(a_g + (b_g - a_g) * (kk + 1) / 32)
                        nv = v_iv((Iv(c0, c1), Iv(s0, s1)))
                        hi_list.append(dot_iv(nv, sub_iv(pos_w[j], pos_w[i])).hi)
                    proj_hi = max(hi_list)
                else:
                    proj_hi = (Iv.const(sgn) * dot_iv(nvec, sub_iv(pos_w[j], pos_w[i]))).hi
                margin = width - proj_hi
                if min_axis_margin is None or margin < min_axis_margin:
                    min_axis_margin = margin

    eta_spec = [
        ("AB", v_iv(u_w["B"]), (Iv.const(0), Iv.const(2)), 1, dot_iv(u_w["A"], (u_w["B"][0], -u_w["B"][1])), F(0), F(0), F("0.35")),
        ("CD", v_iv(u_w["D"]), (Iv.const(1), Iv.const(2)), 1, Iv.const(0), F(0), F(0), F("0.11")),
        ("EF", v_iv(u_w["F"]), (Iv.const(2), Iv.const(1)), 1, Iv.const(0), F(0), F(0), F("0.29")),
        ("BD", u_w["D"], (Iv.const(1), L_wide - one), 1, Iv.const(0), F("0.272"), F("0.264"), F("0.29")),
        ("DF", u_w["D"], (L_wide - one, Iv.const(2)), -1, Iv.const(0), F("0.708"), F("0.690"), F("0.19")),
    ]
    eta_ok = True
    for ij, nvec, pt, sgn, corr, lft, rgt, eta in eta_spec:
        hp = h_pair(ij[0], ij[1])
        for z_nm in ij:
            val = Iv.const(sgn) * dot_iv(nvec, sub_iv(pos_w[z_nm], pt)) - corr
            if not (lft - hp + eta < val.lo and val.hi < rgt + hp - eta):
                eta_ok = False

    # Verify true Bidwell exact upper witness (rotated into stress frame: (x, y)_stress = (L - y_fam, x_fam))
    # actually lies inside boxes17.txt and boxeswide.txt (using exact NF subtraction so L - L cancels)!
    fam_to_stress = {
        "A": "A", "B": "B", "D": "C", "C": "D", "E": "E", "F": "F", "G": "G",
        "n": "SW", "o": "U", "m": "V", "j": "NW", "i": "NE", "q": "P", "p": "Q",
        "b": "W", "a": "SE", "R": "O",
    }
    nf_w = geo.NumberField(w["polynomial"], F(w["root_interval"][0]), F(w["root_interval"][1]))
    side_poly_f = [F(s_c) for s_c in w["side"]]

    def eval_poly_f_iv(poly_f: list[F], x_iv: Iv) -> Iv:
        acc = Iv.const(0)
        for c_f in reversed(poly_f):
            acc = acc * x_iv + Iv.const(c_f)
        return acc

    boxes17 = {}
    for ln in (src / "regions" / "boxes17.txt").read_text(encoding="ascii").splitlines():
        if ln.strip():
            parts = ln.split()
            boxes17[parts[0]] = [int(v) for v in parts[1:]]

    witness_in_boxes17 = True
    witness_in_boxeswide = True
    for fam_nm, st_nm in fam_to_stress.items():
        row = w["poses"][fam_nm]
        xf_p = [F(s_c) for s_c in row["x"]]
        yf_p = [F(s_c) for s_c in row["y"]]
        xs_p = nf_w.sub(side_poly_f, yf_p)
        xs = eval_poly_f_iv(xs_p, a_iv)
        ys = eval_poly_f_iv(xf_p, a_iv)
        b17 = boxes17[st_nm]
        bw = wide_rows[st_nm]
        if not (F(b17[0], 100000) <= xs.lo and xs.hi <= F(b17[1], 100000)
                and F(b17[2], 100000) <= ys.lo and ys.hi <= F(b17[3], 100000)):
            witness_in_boxes17 = False
        if not (F(bw[0], 100000) <= xs.lo and xs.hi <= F(bw[1], 100000)
                and F(bw[2], 100000) <= ys.lo and ys.hi <= F(bw[3], 100000)):
            witness_in_boxeswide = False

    # Claim C corner lift max & completion.md yE bound
    M0_iv = (c_e * (two + (c_e + s_e) / two) + s_e * (L_iv - (c_e + s_e) / two)) - Iv.const(F(5, 2)) - c_e - two * s_e
    z_lift = Iv(F("0.02393012"), F("0.02393015"))
    def dsign(zq: F) -> Iv:
        cv = (1 - zq * zq) / (1 + zq * zq)
        sv = (2 * zq) / (1 + zq * zq)
        return M0_iv + s_e * Iv.const(1 - cv**3) - c_e * Iv.const(sv * (1 + cv**2))
    lift_root_ok = dsign(z_lift.lo).lo > 0 and dsign(z_lift.hi).hi < 0
    cv_z = (one - z_lift.sq()) / (one + z_lift.sq())
    sv_z = (two * z_lift) / (one + z_lift.sq())
    max_lift_iv = (sv_z / cv_z / c_e) * (M0_iv + s_e * (one - cv_z) - c_e * sv_z)
    lift_val_ok = F("0.00219415") < max_lift_iv.lo and max_lift_iv.hi < F("0.00219418")

    vE_iv = c_e * (L_iv - two) - s_e - Iv.const(F(1, 2))
    yE_at_12 = (vE_iv + s_e * Iv.const(F(12, 10))) / c_e
    yE_12_ok = yE_at_12.hi < F("2.195")

    return {
        "multipliers_in_stated_boxes": mult_ok,
        "hessian_1d_bounds_512_radian_bins": hess_1d_ok,
        "max_Xpp_certified": float(max_Xpp),
        "max_Ypp_certified": float(max_Ypp),
        "hessian_entry_bounds_ok": hess_bounds_ok,
        "scaled_diag_dominance_plus_003I": sdd_ok,
        "sdd_slacks": [float(s) for s in slacks],
        "wide_D_a_hi": D_a_hi,
        "wide_D_tan_le_12744": D_tan_le_12744,
        "wide_D_trig_ok": D_trig_ok,
        "wide_G_stability_ok": G_stab_ok,
        "wide_125_axes_checked": axes_checked,
        "wide_min_axis_margin": float(min_axis_margin) if min_axis_margin is not None else None,
        "wide_all_125_axes_rejected": axes_checked == 125 and min_axis_margin is not None and min_axis_margin > 0,
        "wide_all_5_eta_margins_ok": eta_ok,
        "exact_bidwell_witness_inside_boxes17": witness_in_boxes17,
        "exact_bidwell_witness_inside_boxeswide": witness_in_boxeswide,
        "completion_max_lift_ok": lift_root_ok and lift_val_ok,
        "completion_max_lift_bounds": [float(max_lift_iv.lo), float(max_lift_iv.hi)],
        "completion_yE_at_12_lt_2195": yE_12_ok,
        "completion_yE_at_12_hi": float(yE_at_12.hi),
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("source_dir")
    parser.add_argument("--out", required=True)
    args = parser.parse_args(argv)
    src = Path(args.source_dir)

    res_g_u = audit_claim_g_and_upper(src)
    res_cov = audit_23_cell_cover_and_orbits(src)
    res_ana = audit_stress_and_stability_and_family(src)

    report = {
        "lane": "r1253",
        "claim_g_and_upper_and_motions": res_g_u,
        "cover_23_and_orbits": res_cov,
        "stress_stability_completion": res_ana,
    }
    with open(args.out, "w", encoding="utf-8") as fh:
        json.dump(report, fh, indent=2)
        fh.write("\n")

    print("AUDIT_G_UPPER:", res_g_u["galois_S_S18"], res_g_u["upper_witness_nf"]["valid"],
          "motions16=", res_g_u["motions_all_16_valid"], "rivals5=", res_g_u["rivals_all_5_valid"])
    print("AUDIT_COVER:", res_cov["cover_exact"]["covered"],
          "inner7=", res_cov["inner_7_diam_lt_1"],
          "corners4=", res_cov["outer_4_corners_cap1_exact"],
          "sides12=", res_cov["outer_12_sides_cap1_exact"],
          "masks8206=", res_cov["cert_masks_exact_match"],
          "six_ex=", res_cov["six_center_feasible_example_valid"])
    print("AUDIT_ANALYTIC:", "mult=", res_ana["multipliers_in_stated_boxes"],
          "hess1d=", res_ana["hessian_1d_bounds_512_radian_bins"],
          "hess=", res_ana["hessian_entry_bounds_ok"],
          "sdd=", res_ana["scaled_diag_dominance_plus_003I"],
          "D12744=", res_ana["wide_D_tan_le_12744"],
          "Gstab=", res_ana["wide_G_stability_ok"],
          "axes125=", res_ana["wide_all_125_axes_rejected"],
          "eta5=", res_ana["wide_all_5_eta_margins_ok"],
          "wit17=", res_ana["exact_bidwell_witness_inside_boxes17"],
          "witW=", res_ana["exact_bidwell_witness_inside_boxeswide"],
          "lift=", res_ana["completion_max_lift_ok"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
