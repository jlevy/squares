"""Clean-room mathematical and constant audit of Xingchen Li's manuscript (#1506).

Independently recomputes every explicit constant in ``paper/main.tex`` (Appendix A
Table 1 and Corollary A.1(1)-(4)) at commit ``4070f3cc76f126a5db341c4f28f7589e13ab83e0``,
verifies exact area/quadrature/IBP identities numerically, stress-tests all three
upper-bound regimes across ``delta in (0, 1)``, checks Corollary A.1(2)'s ``2^(-2/5)``
factor and Corollary A.1(3)'s ``c*(k)`` off-by-one discrepancy, and executes negative
controls.

Usage (from ``packing/``)::

    uv run --frozen --all-extras --group dev python \
        resources/web/li-1506-review-2026-12-30/programs/r1506_manuscript_audit.py \
        [--out receipts/manuscript-audit.json]
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from fractions import Fraction
from pathlib import Path
from typing import Any

PINNED_COMMIT = "4070f3cc76f126a5db341c4f28f7589e13ab83e0"
SOURCE_URL = "https://github.com/lixc21/square-packing"


def _sinc(t: float) -> float:
    return 1.0 if abs(t) < 1e-15 else math.sin(math.pi * t) / (math.pi * t)


def _solve_theta1(b: int, delta: float) -> float:
    """Solve b * cos(theta) + sin(theta) = b - delta on (atan(1/b), pi/4)."""
    lo = math.atan(1.0 / b)
    hi = math.pi / 4.0
    for _ in range(100):
        mid = 0.5 * (lo + hi)
        if b * math.cos(mid) + math.sin(mid) > b - delta:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def audit_mollifier_and_poincare() -> dict[str, Any]:
    """Verify Appendix A.1 mollifier norms K_1, K_2 and 2D L^1 Poincare constants."""
    i_k1 = Fraction(1, 3) - Fraction(3, 5) + Fraction(3, 7) - Fraction(1, 9)
    k1_exact = 80 * i_k1
    assert k1_exact == Fraction(256, 63)

    def f_antideriv(u: Fraction) -> Fraction:
        return u - Fraction(9, 2) * u**2 + 5 * u**3 - Fraction(7, 4) * u**4

    f_zero = f_antideriv(Fraction(0))
    f_one = f_antideriv(Fraction(1))
    f_one_seventh = f_antideriv(Fraction(1, 7))
    assert f_zero == 0
    assert f_one == Fraction(-1, 4)
    assert f_one_seventh == Fraction(89, 1372)

    k2_paper_bound = 10 + 40 * (2 * f_one_seventh + Fraction(1, 4))
    assert k2_paper_bound == Fraction(8640, 343)

    # Direct quadrature of true K_2 = 2*pi * int_0^1 r * sqrt(f''(r)^2 + (f'(r)/r)^2) dr
    steps = 100_000
    k2_true = 0.0
    for i in range(steps):
        r = (i + 0.5) / steps
        u = r * r
        fp_r = -40.0 / math.pi * ((1.0 - u) ** 3)
        fpp = -40.0 / math.pi * ((1.0 - u) ** 2) * (1.0 - 7.0 * u)
        k2_true += 2.0 * math.pi * r * math.hypot(fpp, fp_r) / steps

    # 2D L^1 Poincare: 2*sqrt(2)/sqrt(|B|)
    cp_bq = 2.0 * math.sqrt(2.0) / math.sqrt(0.16)
    cp_disk = 2.0 * math.sqrt(2.0) / math.sqrt(0.16 * math.pi)
    k2_bound_float = float(k2_paper_bound)
    return {
        "K1_exact_fraction": str(k1_exact),
        "K1_exact_float": round(float(k1_exact), 10),
        "K1_lt_4_1": k1_exact < Fraction(41, 10),
        "F_1_7_exact": str(f_one_seventh),
        "K2_bound_fraction": str(k2_paper_bound),
        "K2_bound_float": round(k2_bound_float, 10),
        "K2_true_numerical": round(k2_true, 6),
        "K2_bound_lt_25_19": k2_bound_float < 25.19,
        "K2_bound_lt_26": k2_bound_float < 26.0,
        "C_P_BQ_5sqrt2": round(cp_bq, 8),
        "C_P_BQ_lt_7_1": cp_bq < 7.1,
        "C_P_prime_disk": round(cp_disk, 8),
        "C_P_prime_lt_4": cp_disk < 4.0,
    }


def audit_table1_and_corollaries() -> dict[str, Any]:
    """Recompute every entry of Appendix A Table 1 and Corollary A.1(1)-(4)."""
    k1_exact = float(Fraction(256, 63))
    k2_exact_bd = float(Fraction(8640, 343))
    k1_hi = 4.1
    k2_hi = 26.0
    c_loc = 2e7

    # Lemma 2.3 wedge and circle chain
    rho = 0.003
    wedge_coeff = 0.5 * (0.34**2 - 0.06**2)
    c_loc_needed = 9.0 / (wedge_coeff * rho**2)
    c_con_exact = 20.0 * k1_exact * (math.pi / 2.0 + 4.0 * math.pi * c_loc)
    c_con_k1hi = 20.0 * k1_hi * (math.pi / 2.0 + 4.0 * math.pi * c_loc)
    c_con_tab = 2.1e10

    c_sob_exact = (25.0 / 64.0) * c_con_exact**2
    c_sob_tab_input = (25.0 / 64.0) * c_con_tab**2
    c_sob_tab = 1.73e20

    c0_exact = 3.0 / (800.0 * c_con_exact)
    c0_from_tab = 3.0 / (800.0 * c_con_tab)
    c0_tab = 1.78e-13

    # Prop 4.3 C_flux
    flux_k1_coeff = (4.0 + 3.0 / (4.0 * math.pi**2)) * (40.0 / 3.0) + 128.0 / 3.0
    c_flux_over_ccon = 2176.0 + 98.0 * k1_hi
    c_flux_from_tab = 1.0 + c_flux_over_ccon * c_con_tab
    c_flux_tab = 5.46e13

    # Lemma 5.2 C_fl, C_fl', C_sec, C_pred
    e = math.e
    sqrt_e = math.sqrt(e)
    c_fl_over_ccon = 2.2 * sqrt_e + (24.0 * sqrt_e + 6.0 * sqrt_e + 12.0) / 32.0
    c_flp_over_ccon = (160.0 + 17.0 / 32.0 + 34.0) * e
    c_sec_d_over_ccon = 0.25 * 6.0 + (1.0 / 32.0) * 540.0
    c_sec_sum_coeff = 2.1 * math.pi * e
    c_pred_over_ccon2 = 2.0 * 4.0 * (2.0 * 6.0 + (1.0 / 32.0) * 540.0)

    # Lemma 5.3 C_mode (with K1 = 4.1 and exact K1 = 256/63)
    def _c_mode_coeff(k1_val: float) -> float:
        ta1 = 4.0 * math.pi * k1_val * (25.0 / 64.0)
        ta2 = 240.0 * math.pi * k1_val / 32.0
        ta_c1 = 40.0 * math.pi * (800.0 / 3.0)
        ta_c2 = 240.0 * math.pi * k1_val / 32.0
        ta_c3 = 4.0 * (math.pi**2) * 400.0 / 32.0
        ta_c4 = 800.0 * (math.pi**2) / 32.0
        ta_c5 = (3.0 / 32.0) * (ta_c4 + (3.0 / 32.0) * ta_c3)
        return ta1 + ta2 + ta_c1 + ta_c2 + ta_c3 + ta_c4 + ta_c5

    c_mode_coeff_hi = _c_mode_coeff(k1_hi)
    c_mode_coeff_ex = _c_mode_coeff(k1_exact)
    c_mode_tab_coeff = 35_000.0

    # Prop 5.4 C_{*,1} and C_{*,2} term by term
    def _prop54_coeffs(k1_val: float, k2_val: float, cmode_c: float) -> dict[str, float]:
        cp = 5.0 * math.sqrt(2.0)
        d2g = (40.0 / 3.0) * k1_val
        d3g = (68.0 / 15.0) * (k1_val**2) + (24.0 / 5.0) * k2_val
        m2_w2 = 512.0
        m2_w1 = 64.0 + (64.0 / 3.0) * k1_val
        tau_max = 1e-2

        a11 = (
            (1.0 / 4.0) * (800.0 / 3.0)
            + 0.5 * d2g
            + 2.0 * 40.0 * math.pi * 0.5 * tau_max
            + d2g
            + 2.0 * 4.0 * math.pi
        )
        a12 = (
            2.0 * 2.0 * math.pi * (2.0 * (25.0 / 64.0) + 120.0 * tau_max)
            + cmode_c
            + 2.0 * 20.0 * math.pi * d2g
            + 2.0 * (2.0 / 3.0) * k1_val * 2.0 * math.pi * 120.0
        )
        a21 = 4.0 * m2_w2 + (7.0 * math.sqrt(2.0) / 2.0) * m2_w1 + 4.0 * d2g
        m_slice = 0.5 * d2g + 2.0 * d3g
        t3_const = 2.0 * ((7.0 * math.sqrt(2.0) / 2.0) * m2_w1 + 4.0 * d2g)
        a31 = t3_const + cp * 4.0 * (8.0 * math.pi)
        a32 = cp * 4.0 * (40.0 * math.pi * m_slice + (2.0 / 3.0) * k1_val * 240.0 * math.pi)
        a41 = 4096.0 + 2.0 * 256.0 * math.pi
        a42 = (
            1.2 * k1_val * (25.0 / 64.0)
            + 11.0 * cmode_c
            + 2.0 * (28.0 / 0.16) * 2.0 * math.pi * 0.5 * 20.0
            + 2.0 * (28.0 / 0.16) * 2.0 * math.pi * 120.0
            + 2.0 * (28.0 / 0.16) * (128.0 * tau_max) * math.pi * 4.0 * (25.0 / 64.0)
        )
        bound_c = 4.0 * (2.0 * math.pi * 40.0 + 4.0 * math.pi * (50.0 / 64.0 + 120.0 / 32.0))
        a1err_cmode = (
            4.0 * (0.40 * k1_val + 100.0) * 1.01 * (25.0 / 64.0)
            + 4.4 * cmode_c
            + 4.4 * 240.0 * 8.0
        )
        a1err_tight = (
            4.0 * (0.40 * k1_val + 100.0) * 1.01 * (25.0 / 64.0)
            + 4.4 * bound_c
            + 4.4 * 240.0 * 8.0
        )
        return {
            "C_star1_over_Ccon": 2.0 * (a11 + a21 + a31 + a41 + 0.01),
            "C_star2_over_Ccon2_using_Cmode": 2.0 * (a12 + a32 + a42 + a1err_cmode),
            "C_star2_over_Ccon2_using_BoundC": 2.0 * (a12 + a32 + a42 + a1err_tight),
            "M_j_L1_at_Lambda_1e_4": 0.5 / 1e-4 + 8.0 * d2g + 16.0 * d3g,
        }

    p54_tab = _prop54_coeffs(k1_hi, k2_hi, c_mode_tab_coeff)
    p54_ex = _prop54_coeffs(k1_exact, k2_exact_bd, c_mode_coeff_ex)

    # C_def, C_A, c_1, c_2, k_0, c_3
    c_star1_tab = 3.0e4 * c_con_tab
    c_star2_tab = 5.0e6 * c_con_tab**2
    c_def_num_tab = (20.0 * c_con_tab) * (
        (1e4 / 0.45 + c_star1_tab) * (c0_tab ** (-2.0 / 3.0))
        + c_star2_tab * (c0_tab ** (1.0 / 3.0))
    )
    c_def_num_ex = (20.0 * c_con_exact) * (
        (1e4 / 0.45 + 3.0e4 * c_con_exact) * (c0_exact ** (-2.0 / 3.0))
        + (5.0e6 * c_con_exact**2) * (c0_exact ** (1.0 / 3.0))
    )
    c_def_tab = 2.0e35
    c_a_tab = 4.0 * c_def_tab / 0.10

    # Phase I: c_1
    c_vert_p_tab = 8.0 * c_def_tab + 200.0 * c_con_tab * (c0_tab ** (-2.0 / 3.0))
    c1_main_tab = (32.0 * c_vert_p_tab * c_con_tab) ** (-3.0 / 8.0)
    c_vert_p_ex = 8.0 * c_def_num_ex + 200.0 * c_con_exact * (c0_exact ** (-2.0 / 3.0))
    c1_main_ex = (32.0 * c_vert_p_ex * c_con_exact) ** (-3.0 / 8.0)
    c1_tab = 5e-19

    # Phase II: c_2
    c3_p2 = 1.0 + (c_flux_tab + 0.001 * c_con_tab) / 0.06
    c4_p2 = (4.0 / 0.06 + 4.0 / 1024.0) * ((1280.0 * c_con_tab) ** 2) * c_a_tab
    c2_main_tab = ((3.0 / 16.0) / c4_p2) ** (3.0 / 11.0)
    c2_lin_tab = (3.0 / 16.0) / c3_p2
    c2_abig_tab = 3e-3 / (2560.0 * c_con_tab)

    # Phase III: k_0 and c_3
    k0_from_exact_ccon = math.ceil((120.0 * c_con_exact * c1_tab) ** (-8.0 / 11.0))
    k0_from_tab_ccon = math.ceil((120.0 * c_con_tab * c1_tab) ** (-8.0 / 11.0))
    assert k0_from_exact_ccon == 19_926
    c3_small_k = c1_tab * (19_926 ** (-9.0 / 40.0))
    c3_lambda_big = 3e-4 / (160.0 * c_con_tab)
    c3_lin = (3.0 / 16.0) / (1.0 + c_star1_tab)
    c3_main = ((3.0 / 16.0) / (c_star2_tab * math.sqrt(80.0 * c_con_tab))) ** (2.0 / 5.0)

    # Corollary A.1(2) checks: half-integer factor 2^(-2/5) * (k + 1)^(3/5) / k^(3/5)
    two_neg_2_5 = 2.0 ** (-2.0 / 5.0)
    ratio_k1 = two_neg_2_5 * ((2.0 / 1.0) ** (3.0 / 5.0))
    ratio_k2 = two_neg_2_5 * ((3.0 / 2.0) ** (3.0 / 5.0))
    half_int_from_c_rounded = 1e-20 * two_neg_2_5
    half_int_from_c3_unrounded = c3_small_k * two_neg_2_5
    half_int_large_k = min(c3_lambda_big, c3_lin, c3_main) * two_neg_2_5

    # Corollary A.1(3) checks: c*_std(k) + 1 = lim W_2(k - delta)
    cstar_uncond_pos_k = (1.0 / c1_tab) ** (8.0 / 3.0)
    cstar_uncond_half_k = (2.0 / c1_tab) ** (8.0 / 3.0)

    cstar2_margin = 100.0 * (1.0 - p54_tab["C_star2_over_Ccon2_using_Cmode"] / 5_000_000.0)
    return {
        "lemma_2_3": {
            "wedge_coeff": wedge_coeff,
            "C_loc_needed": round(c_loc_needed, 2),
            "C_loc_paper": c_loc,
            "passes": c_loc_needed <= c_loc,
        },
        "table_1": {
            "C_con_exact": f"{c_con_exact:.8e}",
            "C_con_K1_4_1": f"{c_con_k1hi:.8e}",
            "C_con_table1_bound": f"{c_con_tab:.2e}",
            "C_Sob_exact": f"{c_sob_exact:.6e}",
            "C_Sob_from_2_1e10": f"{c_sob_tab_input:.6e}",
            "C_Sob_table1_bound": f"{c_sob_tab:.2e}",
            "c_0_exact": f"{c0_exact:.6e}",
            "c_0_from_2_1e10": f"{c0_from_tab:.6e}",
            "c_0_table1_bound": f"{c0_tab:.2e}",
            "C_flux_K1_coeff": round(flux_k1_coeff, 6),
            "C_flux_over_Ccon": round(c_flux_over_ccon, 4),
            "C_flux_from_2_1e10": f"{c_flux_from_tab:.6e}",
            "C_flux_table1_bound": f"{c_flux_tab:.2e}",
            "C_fl_over_Ccon": round(c_fl_over_ccon, 6),
            "C_fl_prime_over_Ccon": round(c_flp_over_ccon, 4),
            "C_sec_D_over_Ccon": round(c_sec_d_over_ccon, 4),
            "C_sec_sum_coeff": round(c_sec_sum_coeff, 4),
            "C_pred_over_Ccon2": round(c_pred_over_ccon2, 4),
            "C_mode_over_Ccon2_K1_4_1": round(c_mode_coeff_hi, 2),
            "C_mode_over_Ccon2_exact": round(c_mode_coeff_ex, 2),
            "C_mode_table1_bound_over_Ccon2": c_mode_tab_coeff,
            "Prop54_rounded_inputs": {k: round(v, 2) for k, v in p54_tab.items()},
            "Prop54_exact_inputs": {k: round(v, 2) for k, v in p54_ex.items()},
            "C_star1_table1_over_Ccon": 30_000.0,
            "C_star2_table1_over_Ccon2": 5_000_000.0,
            "C_star2_margin_rounded_pct": round(cstar2_margin, 3),
            "C_def_eps_from_table1_inputs": f"{c_def_num_tab:.6e}",
            "C_def_eps_from_exact_Ccon": f"{c_def_num_ex:.6e}",
            "C_def_eps_table1_bound": f"{c_def_tab:.2e}",
            "C_A_table1_bound": f"{c_a_tab:.2e}",
            "c_1_main_from_table1_inputs": f"{c1_main_tab:.6e}",
            "c_1_main_from_exact_inputs": f"{c1_main_ex:.6e}",
            "c_1_table1_bound": f"{c1_tab:.2e}",
            "c_2_main_from_table1_inputs": f"{c2_main_tab:.6e}",
            "c_2_lin": f"{c2_lin_tab:.6e}",
            "c_2_a_big": f"{c2_abig_tab:.6e}",
            "c_2_table1_bound": "5.00e-19",
            "k_0_exact_Ccon": k0_from_exact_ccon,
            "k_0_upper_Ccon_2_1e10": k0_from_tab_ccon,
            "k_0_table1": 19_926,
            "c_3_small_k_unrounded": f"{c3_small_k:.6e}",
            "c_3_Lambda_big": f"{c3_lambda_big:.6e}",
            "c_3_lin": f"{c3_lin:.6e}",
            "c_3_main": f"{c3_main:.6e}",
            "c_3_table1_bound": "1.00e-20",
            "all_table1_inequalities_hold": (
                c_con_exact < c_con_tab
                and c_sob_tab_input <= c_sob_tab
                and c0_from_tab >= c0_tab
                and c_flux_from_tab <= c_flux_tab
                and c_fl_over_ccon <= 6.0
                and c_flp_over_ccon <= 540.0
                and c_sec_d_over_ccon <= 20.0
                and c_pred_over_ccon2 <= 240.0
                and c_mode_coeff_hi <= 35_000.0
                and p54_tab["C_star1_over_Ccon"] <= 30_000.0
                and p54_tab["C_star2_over_Ccon2_using_Cmode"] <= 5_000_000.0
                and c_def_num_tab <= c_def_tab
                and c1_main_tab >= c1_tab
                and min(c2_main_tab, c2_lin_tab, c2_abig_tab) >= 5e-19
                and min(c3_small_k, c3_lambda_big, c3_lin, c3_main) >= 1e-20
            ),
        },
        "corollary_A1_2_half_integer": {
            "two_neg_2_5": round(two_neg_2_5, 8),
            "ratio_at_k1": round(ratio_k1, 6),
            "ratio_at_k2": round(ratio_k2, 6),
            "naive_from_c_1e_20_gives": f"{half_int_from_c_rounded:.6e}",
            "naive_from_c_1e_20_fails_for_k_ge_2": ratio_k2 < 1.0,
            "true_from_unrounded_c3_5_39e_20": f"{half_int_from_c3_unrounded:.6e}",
            "true_exceeds_1e_20": half_int_from_c3_unrounded >= 1e-20,
            "large_k_ge_20000_true_coeff": f"{half_int_large_k:.6e}",
            "large_k_ge_20000_exceeds_5e_18": half_int_large_k >= 5e-18,
        },
        "corollary_A1_3_cstar_off_by_one": {
            "paper_defines_cstar_as_lim_W2": True,
            "standard_identity": "lim_{delta->0+} W_2(k - delta) = k^2 - M(k) = c*_std(k) + 1",
            "k2_check": {"cstar_std_2": 2, "lim_W2_2_minus": 3, "difference": 1},
            "unconditional_positive_threshold_k_for_5e_19": f"{cstar_uncond_pos_k:.6e}",
            "unconditional_half_coeff_threshold_k_for_5e_19": f"{cstar_uncond_half_k:.6e}",
            "half_c1_from_table1_rounded": f"{0.5 * c1_main_tab:.6e}",
            "half_c1_from_table1_ge_5e_19": 0.5 * c1_main_tab >= 5e-19,
            "half_c1_from_exact_unrounded": f"{0.5 * c1_main_ex:.6e}",
            "half_c1_from_exact_ge_5e_19": 0.5 * c1_main_ex >= 5e-19,
        },
    }


def _block_polygon_area_diff(
    t_slope: float, z: float, m_height: int, p_cols: int, eta: float
) -> tuple[float, float]:
    """Compute exact polygon area vs Lemma 3.1 formula (3.2) for a full bent-cut block."""
    lam = math.sqrt(1.0 + t_slope * t_slope)
    c_t = 1.0 / lam
    s_t = t_slope * c_t
    q = 1.0 - c_t
    d = 1.0 + z * t_slope
    w = max(s_t - z * c_t, 0.0)
    z_step = q * d / (z * lam)
    kappa = q * q * d / z
    t_prime = t_slope - kappa
    d_prime = 1.0 + z * t_prime
    beta0 = t_slope + (lam - 1.0) + kappa
    r_tilde = m_height * c_t * d + w + eta
    y_l = r_tilde / d
    y_r = (r_tilde + z * (p_cols + beta0)) / d_prime
    pts = [
        (0.0, 0.0),
        (p_cols + beta0, 0.0),
        (p_cols + beta0 - t_prime * y_r, y_r),
        (-t_slope * y_l, y_l),
    ]
    shoelace = 0.5 * sum(
        pts[i][0] * pts[(i + 1) % 4][1] - pts[(i + 1) % 4][0] * pts[i][1] for i in range(4)
    )
    e_r = z * (p_cols - m_height * z_step) + w + eta + z * beta0
    formula = (
        m_height * p_cols
        + m_height * beta0
        + (m_height * q / z) * (w + eta)
        - ((w + eta) ** 2) / (2.0 * z * d)
        + (e_r**2) / (2.0 * z * d_prime)
    )
    return shoelace, formula


def audit_upper_bound_section3() -> dict[str, Any]:
    """Verify Lemma 3.1 exact area identity (3.2), Lemmas 3.2-3.3, and Corollary A.1(4)."""
    max_area_err = 0.0
    area_cases = 0
    for t_slope in [0.05, 0.02, 0.01, 0.005, 0.001]:
        lam = math.sqrt(1.0 + t_slope * t_slope)
        q = 1.0 - 1.0 / lam
        for fz in [0.0, 0.25, 0.75, 1.0]:
            z = (4.0 * t_slope**3) * (1.0 - fz) + t_slope * fz
            d = 1.0 + z * t_slope
            z_step = q * d / (z * lam)
            for m_mult in [0.6, 1.5, 3.0]:
                m_height = max(1, round(m_mult / q))
                if not (0.5 / q <= m_height <= 4.0 / q):
                    continue
                p_cols = math.floor(m_height * z_step)
                if p_cols < 1:
                    continue
                for eta_frac in [0.0, 0.5, 1.8]:
                    shoelace, formula = _block_polygon_area_diff(
                        t_slope, z, m_height, p_cols, eta_frac * q * d
                    )
                    rel_err = abs(shoelace - formula) / max(1.0, abs(shoelace))
                    max_area_err = max(max_area_err, rel_err)
                    area_cases += 1

    failures: list[str] = []
    max_c_over_env = 0.0
    max_x_coeff_all = 0.0
    c1_prime = 20_000.0
    tested_points = 0

    for k in [10_000, 10_001, 10_100, 20_000, 100_000, 10**8]:
        # Phase I
        for delta in [1e-12, 0.5 * k ** (-5.0 / 8.0), k ** (-5.0 / 8.0)]:
            tested_points += 1
            b = math.floor(k ** (5.0 / 8.0))
            t_slope = k ** (-1.0 / 4.0)
            width = b - delta
            z = math.tan(_solve_theta1(b, delta))
            q = 1.0 - 1.0 / math.sqrt(1.0 + t_slope * t_slope)
            chi0 = math.ceil(5.0 * (1.0 + z * t_slope) / q) + 2
            if not (
                4.0 * t_slope**3 <= z <= min(t_slope, 4.0 * t_slope**2)
                and chi0 + 1 <= 12.0 / t_slope**2
            ):
                failures.append(f"P1 k={k} d={delta}")
            if not (2.0 * (chi0 + 1) + z * width <= 0.5 * (k - b)):
                failures.append(f"P1 H_tot k={k} d={delta}")
            ub = 2.0 * k * z + 4.0 * c1_prime * (
                width * t_slope
                + width * z / t_slope
                + (1.0 + width * t_slope**3) * t_slope ** (-1.5)
            )
            env = k ** (3.0 / 8.0)
            max_c_over_env = max(max_c_over_env, ub / env)

        # Phase II
        for frac in [0.0, 0.25, 0.5, 0.75, 1.0]:
            tested_points += 1
            delta = (k ** (-5.0 / 8.0)) ** (1.0 - frac) * (k ** (-3.0 / 7.0)) ** frac
            b = math.floor((k ** (10.0 / 11.0)) * (delta ** (5.0 / 11.0)))
            t_slope = (k ** (-4.0 / 11.0)) * (delta ** (-2.0 / 11.0))
            width = b - delta
            z = math.tan(_solve_theta1(b, delta))
            q = 1.0 - 1.0 / math.sqrt(1.0 + t_slope * t_slope)
            chi0 = math.ceil(5.0 * (1.0 + z * t_slope) / q) + 2
            if not (
                4.0 * t_slope**3 <= z <= min(t_slope, 4.0 * t_slope**2)
                and chi0 + 1 <= 12.0 / t_slope**2
                and b >= 300
            ):
                failures.append(f"P2 k={k} d={delta}")
            if not (2.0 * (chi0 + 1) + z * width <= 0.5 * (k - b)):
                failures.append(f"P2 H_tot k={k} d={delta}")
            ub = 2.0 * k * z + 4.0 * c1_prime * (
                width * t_slope
                + width * z / t_slope
                + (1.0 + width * t_slope**3) * t_slope ** (-1.5)
            )
            env = (k ** (6.0 / 11.0)) * (delta ** (3.0 / 11.0))
            max_c_over_env = max(max_c_over_env, ub / env)

        # Phase III across delta in [k^(-3/7), 1)
        for delta in [k ** (-3.0 / 7.0), 0.1, 0.5, 0.75, 0.95, 0.999999]:
            tested_points += 1
            b = math.floor((k ** (4.0 / 5.0)) * (delta ** (1.0 / 5.0)))
            t_slope = (k ** (-1.0 / 5.0)) * (delta ** (1.0 / 5.0))
            width = b - delta
            z = math.tan(_solve_theta1(b, delta))
            q = 1.0 - 1.0 / math.sqrt(1.0 + t_slope * t_slope)
            chi0 = math.ceil(5.0 * (1.0 + z * t_slope) / q) + 2
            m_s = math.ceil(1.0 / t_slope)
            th_s = _solve_theta1(m_s, delta)
            if not (
                t_slope <= 1.0 / 6.0
                and 4.0 * t_slope**3 <= z <= min(t_slope, 4.0 * t_slope**2)
                and chi0 + 1 <= 12.0 / t_slope**2
                and 2.0 * (chi0 + 1) + z * width <= 0.5 * (k - b)
                and 0.5 * (t_slope ** (-1.5)) >= 4.0
                and m_s <= 1.25 / t_slope
                and math.sin(th_s) <= 2.6 * math.sqrt(t_slope)
            ):
                failures.append(f"P3 k={k} d={delta}")
            ub = 2.0 * k * z + 4.0 * c1_prime * (
                width * t_slope
                + width * z / t_slope
                + (1.0 + width * t_slope**3) * t_slope ** (-1.5)
            )
            env = (k ** (3.0 / 5.0)) * (delta ** (2.0 / 5.0))
            max_c_over_env = max(max_c_over_env, ub / env)
            x = k - delta
            max_x_coeff_all = max(max_x_coeff_all, ub / (x ** (3.0 / 5.0)))

    small_x_grid_coeff = 2.0 * ((10_000.0) ** (2.0 / 5.0))
    return {
        "lemma_3_1_exact_area_cases": area_cases,
        "lemma_3_1_max_rel_err": max_area_err,
        "lemma_3_1_exact_area_passes": max_area_err < 1e-11,
        "section_3_3_tested_points": tested_points,
        "section_3_3_failures": failures,
        "max_C_over_envelope": round(max_c_over_env, 2),
        "max_C_over_x_3_5_all_delta_in_0_1": round(max_x_coeff_all, 2),
        "small_x_le_10000_grid_coeff": round(small_x_grid_coeff, 4),
        "all_below_1e6": (
            max_c_over_env < 1e6 and max_x_coeff_all < 1e6 and small_x_grid_coeff < 1e6
        ),
    }


def audit_quadrature_and_ibp() -> dict[str, Any]:
    """Verify Lemma 4.2 square moments and four-corner IBP identity numerically."""
    max_m_ratio = 0.0
    min_neg_m_small = 1e9
    for i in range(1, 10_001):
        th = (math.pi / 4.0) * i / 10_000.0
        s = math.sin(th)
        c = math.cos(th)
        m = _sinc(c + s) * _sinc(c - s)
        max_m_ratio = max(max_m_ratio, abs(m) / (s * s))
        if th <= 0.01:
            min_neg_m_small = min(min_neg_m_small, -m / (th * th))

    k_val, delta = 5, 0.3
    side_l = k_val - delta

    def g_fn(x: float, y: float) -> float:
        return 1.0 - 0.5 * math.exp(-0.5 * ((x - 2.1) ** 2 + (y - 1.7) ** 2))

    def d1_g(x: float, y: float) -> float:
        return 0.5 * (x - 2.1) * math.exp(-0.5 * ((x - 2.1) ** 2 + (y - 1.7) ** 2))

    def d2_g(x: float, y: float) -> float:
        return 0.5 * (y - 1.7) * math.exp(-0.5 * ((x - 2.1) ** 2 + (y - 1.7) ** 2))

    def d12_g(x: float, y: float) -> float:
        return -0.5 * (x - 2.1) * (y - 1.7) * math.exp(-0.5 * ((x - 2.1) ** 2 + (y - 1.7) ** 2))

    def psi_fn(x: float, y: float) -> float:
        s1 = math.sin(2.0 * math.pi * (x + delta / 2.0))
        s2 = math.sin(2.0 * math.pi * (y + delta / 2.0))
        return s1 * s2 / (4.0 * math.pi**2)

    def h12_fn(x: float, y: float) -> float:
        c1 = math.cos(2.0 * math.pi * (x + delta / 2.0))
        c2 = math.cos(2.0 * math.pi * (y + delta / 2.0))
        return c1 * c2

    n_grid = 250
    step = side_l / n_grid
    lhs = 0.0
    int_d12 = 0.0
    for ix in range(n_grid):
        x = (ix + 0.5) * step
        for iy in range(n_grid):
            y = (iy + 0.5) * step
            lhs += g_fn(x, y) * h12_fn(x, y) * step * step
            int_d12 += d12_g(x, y) * psi_fn(x, y) * step * step
    corners = (math.sin(math.pi * delta) ** 2 / (4.0 * math.pi**2)) * (
        g_fn(0.0, 0.0) + g_fn(side_l, 0.0) + g_fn(0.0, side_l) + g_fn(side_l, side_l)
    )
    edge_y = 0.0
    edge_x = 0.0
    for i in range(n_grid):
        t = (i + 0.5) * step
        edge_y += (
            (math.sin(math.pi * delta) / (4.0 * math.pi**2))
            * (d2_g(side_l, t) + d2_g(0.0, t))
            * math.sin(2.0 * math.pi * (t + delta / 2.0))
            * step
        )
        edge_x -= (d1_g(t, side_l) * psi_fn(t, side_l) - d1_g(t, 0.0) * psi_fn(t, 0.0)) * step
    rhs = corners + int_d12 + edge_y + edge_x
    ibp_diff = abs(lhs - rhs)
    near_lat = 0.993 * (math.cos(0.42 * math.pi) ** 2)

    return {
        "max_abs_m_over_sin2": round(max_m_ratio, 6),
        "min_neg_m_over_theta2_le_0_01": round(min_neg_m_small, 6),
        "near_lattice_cos_sq_0_42pi_times_0_993": round(near_lat, 6),
        "four_corner_ibp_lhs": round(lhs, 8),
        "four_corner_ibp_rhs": round(rhs, 8),
        "four_corner_ibp_abs_diff": round(ibp_diff, 8),
        "four_corner_ibp_matches": ibp_diff < 1e-4,
    }


def run_negative_controls() -> dict[str, bool]:
    """Negative controls verifying that mutated formulas fail our checks as expected."""
    # Control 1: naive Corollary A.1(2) bound from rounded c = 1e-20 fails at k = 2
    lhs_c1 = 1e-20 * (3.0 ** (3.0 / 5.0)) * (0.5 ** (2.0 / 5.0))
    rhs_c1 = 1e-20 * (2.0 ** (3.0 / 5.0))
    ctrl_half_int_fails = lhs_c1 < rhs_c1

    # Control 2: standard c*(2) = 2 differs from lim_{delta->0+} W_2(2 - delta) = 4 - 1 = 3
    cstar_std_2 = 2
    lim_w2_2 = 4 - 1
    ctrl_cstar_diff = cstar_std_2 != lim_w2_2

    # Control 3: mutating Lemma 3.1 exact area formula (flipping sign of (w+eta)^2/(2zd))
    t_slope = 0.05
    z = 4.0 * t_slope**3
    lam = math.sqrt(1.0 + t_slope * t_slope)
    q = 1.0 - 1.0 / lam
    d = 1.0 + z * t_slope
    w = max(t_slope / lam - z / lam, 0.0)
    z_step = q * d / (z * lam)
    m_height = math.ceil(1.0 / q)
    p_cols = math.floor(m_height * z_step)
    eta = 0.5 * q * d
    shoelace, formula = _block_polygon_area_diff(t_slope, z, m_height, p_cols, eta)
    mutated_formula = formula + ((w + eta) ** 2) / (z * d)
    ctrl_bad_area_detected = (
        abs(shoelace - formula) < 1e-9 and abs(shoelace - mutated_formula) > 1.0
    )

    # Control 4: using Table 1 upper bound C_con = 2.1e10 instead of exact C_con changes k_0
    k0_wrong = math.ceil((120.0 * 2.1e10 * 5e-19) ** (-8.0 / 11.0))
    ctrl_k0_sensitive = k0_wrong != 19_926

    return {
        "ctrl1_naive_c_1e_20_fails_at_k2": ctrl_half_int_fails,
        "ctrl2_cstar_std_differs_from_lim_W2_at_k2": ctrl_cstar_diff,
        "ctrl3_mutated_lemma_3_1_detected": ctrl_bad_area_detected,
        "ctrl4_k0_sensitive_to_Ccon_rounding": ctrl_k0_sensitive,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    parser.add_argument("--out", type=Path, help="Write JSON receipt to this path")
    args = parser.parse_args(argv)

    report: dict[str, Any] = {
        "kind": "stage4-r1506-manuscript-audit/v1",
        "source_url": SOURCE_URL,
        "pinned_commit": PINNED_COMMIT,
        "mollifier_and_poincare": audit_mollifier_and_poincare(),
        "table1_and_corollaries": audit_table1_and_corollaries(),
        "upper_bound_section3": audit_upper_bound_section3(),
        "quadrature_and_ibp": audit_quadrature_and_ibp(),
        "negative_controls": run_negative_controls(),
    }
    text = json.dumps(report, indent=2, ensure_ascii=False) + "\n"
    if args.out is not None:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(text, encoding="utf-8")
    else:
        sys.stdout.write(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
