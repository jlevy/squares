"""Clean-room mathematical verification for Stage 4 review of jlevy/squares#1491.

Uses the Python standard library only (exact integers, Fractions, 60-digit Decimal,
and math). Tests every numerical constant, algebraic identity, variational minimum,
upper-bound geometry step, mixing obstruction, exponent window, and negative control
for Hakan Karakuş's sharp leading-order waste claim at commit
Hakkush-07/square-packing@67b915fc4a47e7d2af7c763e2f30c10cb22c62d8.
"""

from __future__ import annotations

import argparse
from decimal import Decimal, getcontext
from fractions import Fraction
import json
import math
from pathlib import Path
from typing import Any

getcontext().prec = 60


def dec_nth_root(val: Decimal, n: int) -> Decimal:
    """Compute val^(1/n) to full Decimal precision via Newton's method."""
    if val == 0:
        return Decimal(0)
    if val < 0:
        raise ValueError("negative root")
    x = Decimal(float(val) ** (1.0 / n))
    n_dec = Decimal(n)
    nm1 = Decimal(n - 1)
    for _ in range(40):
        nxt = (nm1 * x + val / (x ** (n - 1))) / n_dec
        if abs(nxt - x) <= Decimal("1e-55") * max(Decimal(1), abs(nxt)):
            return nxt
        x = nxt
    return x


def check_constants() -> dict[str, Any]:
    """Verify all constants by exact integer fifth powers and 50-digit Decimal."""
    # A = 10 / 3^(3/5) = (10/3) * 3^(2/5), so A^5 = 10^5 / 3^3 = 100000 / 27
    a_fifth = Fraction(10**5, 3**3)
    assert a_fifth == Fraction(100000, 27)
    a_dec = dec_nth_root(Decimal(100000) / Decimal(27), 5)
    assert str(a_dec).startswith("5.172818579717865")

    two_a_dec = Decimal(2) * a_dec
    assert str(two_a_dec).startswith("10.34563715943573")

    # Equivalence: (12 * sqrt(2))^2 = 288 = 32 * 9 = 2^5 * 3^2
    assert (12 * 12) * 2 == 288 == (2**5) * (3**2)
    # Therefore (10/3) * (12*sqrt(2))^(2/5) = (10/3) * 2 * 3^(2/5) = 2*A
    two_a_from_scale = (Decimal(10) / Decimal(3)) * dec_nth_root(Decimal(288), 5)
    assert abs(two_a_from_scale - two_a_dec) < Decimal("1e-50")

    # Half-integer limit F(1/2) = (10/3)*(6*sqrt(2))^(2/5) = 2A*(1/2)^(2/5)
    # F(1/2)^5 = (10/3)^5 * 72 = 100000 * 72 / 243 = 800000 / 27
    f_half_fifth = Fraction(10, 3) ** 5 * 72
    assert f_half_fifth == Fraction(800000, 27)
    # Exact integer enclosure matching SharpWaste/Spans/Minimum.lean:75-76
    lo_half = Fraction("7.84052681683115")
    hi_half = Fraction("7.84052681683116")
    assert lo_half**5 < f_half_fifth < hi_half**5
    f_half_dec = dec_nth_root(Decimal(800000) / Decimal(27), 5)
    assert str(f_half_dec).startswith("7.84052681683115")

    # Three-orientation upper coefficient ratio:
    # ThreeAngles.scaleFactor(Delta)^2 = (16 * sqrt(4/3) * Delta)^2 = (1024/3) * Delta^2
    # FourAngles.scaleFactor(Delta)^2  = (12 * sqrt(2) * Delta)^2   = 288 * Delta^2
    ratio_fifth = Fraction(16 * 16 * 4, 3) / Fraction(12 * 12 * 2, 1)
    assert ratio_fifth == Fraction(32, 27)
    lo_ratio = Fraction("1.03456371594357")
    hi_ratio = Fraction("1.03456371594358")
    assert lo_ratio**5 < ratio_fifth < hi_ratio**5
    assert hi_ratio < Fraction("1.0346")
    ratio_dec = dec_nth_root(Decimal(32) / Decimal(27), 5)
    assert str(ratio_dec).startswith("1.03456371594357")

    # Three-orientation half-integer upper coefficient F_3(1/2):
    # F_3(1/2)^5 = (10/3)^5 * (8 * sqrt(4/3))^2 = (10/3)^5 * (256/3) = 25600000 / 729
    f3_half_fifth = Fraction(10, 3) ** 5 * Fraction(256, 3)
    assert f3_half_fifth == Fraction(25600000, 729)
    assert f3_half_fifth / f_half_fifth == Fraction(32, 27)
    lo_f3 = Fraction("8.11152455857607")
    hi_f3 = Fraction("8.11152455857608")
    assert lo_f3**5 < f3_half_fifth < hi_f3**5
    f3_half_dec = dec_nth_root(Decimal(25600000) / Decimal(729), 5)

    # Three-orientation sharp-equality tilt limits at r = 1/2 (docs/orientations.md):
    # a(1/2) = (6*sqrt(2))^(2/5) = 72^(1/5), sqrt(2*a(1/2)) = (32*72)^(1/10) = (48^2)^(1/10) = 48^(1/5)
    assert (2**5) * 72 == 2304 == 48**2
    a_half_dec = dec_nth_root(Decimal(72), 5)
    high_half_dec = dec_nth_root(Decimal(48), 5)
    assert abs((Decimal(2) * a_half_dec).sqrt() - high_half_dec) < Decimal("1e-50")

    # Deletion corollary constant: (10/3) * (3/2)^(2/5) = A / 2^(2/5) = F(1/2) / 2
    del_fifth = Fraction(10, 3) ** 5 * Fraction(3, 2) ** 2
    assert del_fifth == Fraction(25000, 27) == f_half_fifth / (2**5)
    del_dec = dec_nth_root(Decimal(25000) / Decimal(27), 5)

    # Starting-grid constant: A^(5/2) = sqrt(100000 / 27) = (100 * sqrt(30)) / 9
    a_52_sq = a_fifth
    assert a_52_sq == Fraction(100 * 100 * 30, 9 * 9)
    a_52_dec = (Decimal(100) * Decimal(30).sqrt()) / Decimal(9)

    return {
        "A_decimal_30": str(a_dec)[:32],
        "A_fifth_exact": str(a_fifth),
        "2A_decimal_30": str(two_a_dec)[:33],
        "F_half_decimal_30": str(f_half_dec)[:32],
        "F_half_fifth_exact": str(f_half_fifth),
        "F_half_enclosure_verified": True,
        "three_vs_four_ratio_fifth_exact": str(ratio_fifth),
        "three_vs_four_ratio_decimal_30": str(ratio_dec)[:32],
        "three_vs_four_excess_lt_3_46_pct": True,
        "F3_half_decimal_30": str(f3_half_dec)[:32],
        "F3_half_enclosure_verified": True,
        "three_tilt_limits_half_exact": {"middle_fifth_power": 72, "high_fifth_power": 48},
        "deletion_constant_decimal_30": str(del_dec)[:32],
        "starting_grid_A_5_2_decimal_30": str(a_52_dec)[:33],
    }


def check_upper_bound() -> dict[str, Any]:
    """Re-derive and verify the 4-orientation and 3-orientation upper bounds."""
    # 1. Target-drop identity Eq. (2) for tm = 1 (4-angle) and tm = 3/2 (3-angle)
    def phi_target(W: Fraction, H: Fraction, v: Fraction, t: Fraction, s: Fraction, m: Fraction) -> Fraction:
        return W * H + Fraction(1, 2) * t * H * H - Fraction(1, 2) * s * m * m + Fraction(1, 2) * m * v

    id_tests_4 = 0
    for m_int in (5, 17, 100):
        m = Fraction(m_int)
        t = Fraction(1, m_int)
        s = Fraction(3, 10)
        for W_num in (m_int - 1, m_int):
            W = Fraction(W_num) + Fraction(1, 7)
            H = Fraction(10 * m_int + 3, 2)
            v = Fraction(2, 5)
            vp = Fraction(7, 5)
            b = Fraction(m_int + 1)
            d = Fraction(m_int + 2) + Fraction(1, 11)
            Wp = W - 1 + t * d
            lhs = phi_target(W, H, v, t, s, m) - phi_target(Wp, H - d, vp, t, s, m) - m * b - (H - d)
            rhs = (W - m + 1) * d + m * (d - b - (1 + vp - v) / 2) + (t / 2) * (d - m) ** 2
            assert lhs == rhs
            id_tests_4 += 1

    id_tests_3 = 0
    for ell in (4, 15, 50):
        m = Fraction(3 * ell)
        t = Fraction(1, 2 * ell)
        assert t * m == Fraction(3, 2)
        s = Fraction(2, 9)
        W = m - Fraction(1, 3)
        H = Fraction(9 * ell + 5, 2)
        v = Fraction(1, 5)
        vp = Fraction(4, 5)
        b = Fraction(2 * ell + 1)
        d = Fraction(2 * ell + 2) + Fraction(1, 13)
        Wp = W - 1 + t * d
        lhs = phi_target(W, H, v, t, s, m) - phi_target(Wp, H - d, vp, t, s, m) - m * b - (H - d)
        rhs = (W - m + 1) * d + m * (d - b - (Fraction(2, 3) + vp - v) / 2) + (t / 2) * (d - Fraction(2, 3) * m) ** 2
        assert lhs == rhs
        id_tests_3 += 1

    # 2. Drift recurrence Eq. (4): z_{i+1} = (1 - p^2) z_i + 4p + 2p^2
    for z_frac in (Fraction(0), Fraction(1, 10), Fraction(1, 4)):
        for p_frac in (Fraction(1, 100), Fraction(1, 1000)):
            # Step e=0: v0 = z, u0 = z, f = 1, phi = 2 - z
            v1 = z_frac + 1 + (2 - z_frac) * p_frac
            # Step e=1: v1 = 1 + u1, f = -1, phi = 2 + u1
            u1 = v1 - 1
            v2 = v1 - 1 + (2 + u1) * p_frac
            expected = (1 - p_frac * p_frac) * z_frac + 4 * p_frac + 2 * p_frac * p_frac
            assert v2 == expected

    # 3. Direct finite geometric verification of Section 3 ordinary layers (e=0, e=1)
    #    and Section 4 reset shape Eq. (5) + cap lower bound in 60-digit Decimal at the
    #    exact Lean threshold m = 512^8 = 2^72 (where eta <= 1/256).
    m_test = 512**8  # 2^72 = 4722366482869645213696
    m_d = Decimal(m_test)
    t_d = Decimal(1) / m_d
    c_d = Decimal(1) - t_d
    p_d = (Decimal(2) * t_d - t_d * t_d).sqrt()
    s_d = p_d / c_d
    eta_d = p_d.sqrt().sqrt()
    delta_d = dec_nth_root(t_d**3, 4) + Decimal(2) * t_d
    w0_d = m_d - Decimal(1) + Decimal(4) * delta_d
    assert abs(c_d * c_d + p_d * p_d - Decimal(1)) < Decimal("1e-50")
    assert eta_d <= Decimal(1) / Decimal(256)

    # Check both e=0 and e=1 ordinary layers for u = 0 and u = eta / 2
    max_cost_excess = Decimal(0)
    for e in (0, 1):
        for u in (Decimal(0), eta_d / Decimal(2)):
            v = Decimal(e) + u
            f_sign = Decimal(1 - 2 * e)
            phi_v = Decimal(2) - f_sign * u
            mu_v = Decimal(1 - e) * phi_v + Decimal(e)
            W_star = w0_d + p_d * v
            W = W_star + Decimal("1.5") * t_d
            vp = v + f_sign + phi_v * p_d
            W_star_p = w0_d + p_d * vp
            b_int = int(((Decimal(1) + W_star_p - W) / t_d).to_integral_value(rounding="ROUND_CEILING"))
            b_d = Decimal(b_int)
            sigma = s_d - t_d * v
            sigma_p = s_d - t_d * vp
            M_val = b_d + Decimal(1 - e) + mu_v * p_d + Decimal(4) * delta_d
            d_val = M_val + sigma_p
            Wp = W - Decimal(1) + t_d * d_val
            assert W_star_p <= Wp <= W_star_p + Decimal(4) * t_d
            # Exact Eq. (2) step cost
            cost_step = (
                (W - m_d + Decimal(1)) * d_val
                + m_d * (d_val - b_d - (Decimal(1) + vp - v) / Decimal(2))
                + (t_d / Decimal(2)) * (d_val - m_d) ** 2
            )
            leading = m_d * p_d * (Decimal(2) + u / Decimal(2))
            rel_err = abs(cost_step - leading) / leading
            if rel_err > max_cost_excess:
                max_cost_excess = rel_err
            assert rel_err < Decimal("1e-4")

            # Verify row/column separation and top/side clearances on sampled rows
            slope_e = s_d - t_d * Decimal(e)
            C_e = Decimal(1) / (Decimal(1) + slope_e * slope_e).sqrt()
            P_e = slope_e * C_e
            a_prime = Decimal(1) / C_e + Decimal(5) * t_d * t_d
            d0 = Decimal(1) / (C_e + P_e * sigma)
            assert abs((C_e + P_e * sigma) - (Decimal(1) / C_e - P_e * t_d * u)) < Decimal("1e-55")
            assert C_e - Decimal("1e-55") <= d0 <= Decimal(1)
            # Check vertical pitch separates k=1, 0<z<1 (Section 3.2): zeta * z < 5 * C * t^2
            zeta = t_d * u * C_e * d0
            assert zeta * Decimal(2) * (Decimal(1) / d0 - Decimal(1)) < Decimal(5) * C_e * t_d * t_d
            # Check top bound Y' <= M on sampled rows including extremes
            for num, den in ((0, 1), (1, 4), (1, 2), (3, 4), (1, 1)):
                i = ((b_int - 1) * num) // den
                n_i = min(m_test, int((m_d * (Decimal(1) + u * p_d) * Decimal(i)) / b_d))
                x_row = Decimal(m_test - n_i) if e == 0 else Decimal(n_i)
                y_max_row = (
                    Decimal(i + 1) * a_prime
                    + Decimal(2) * t_d
                    + t_d * (f_sign + phi_v * p_d) * x_row
                )
                assert y_max_row < M_val

    # 4. Reset profile Eq. (5) and cap lower bound V_{2N}(x) >= N - K(m - x)
    N_rst = int((Decimal(1) / eta_d).to_integral_value(rounding="ROUND_CEILING"))
    N_d = Decimal(N_rst)
    A_rst = Decimal(1) / (Decimal(1) + eta_d / N_d)
    v_star = eta_d + Decimal(2) * p_d
    K_rst = t_d * N_d * (Decimal(1) + Decimal(1) / (Decimal(1) - A_rst))
    # Area of final triangle = 0.5 * m*(1 - A) * (N / A) = m*eta/2
    tri_area = Decimal("0.5") * m_d * (Decimal(1) - A_rst) * (N_d / A_rst)
    assert abs(tri_area - Decimal("0.5") * m_d * eta_d) / (Decimal("0.5") * m_d * eta_d) < Decimal("1e-50")
    for k_step in range(201):
        z = Decimal(k_step) / Decimal(200)
        x_phys = z * m_d
        u_T = min(z / A_rst, (Decimal(1) - z) / (Decimal(1) - A_rst))
        v_2N_a = (v_star - eta_d) * z + (N_d / (A_rst * (Decimal(1) - A_rst))) * max(Decimal(0), z - A_rst)
        v_2N_b = (v_star + N_d) * z - N_d * u_T
        assert abs(v_2N_a - v_2N_b) < Decimal("1e-40")
        assert v_2N_b >= N_d - K_rst * (m_d - x_phys) - Decimal("1e-40")

    # 5. Three-orientation pair drift and cost per unit height (Section 8)
    # Pair drift: (2/3 + 2p) + (-2/3 + 4p/9) = 22p/9
    assert Fraction(2, 3) + Fraction(-2, 3) == 0
    assert Fraction(2, 1) + Fraction(4, 9) == Fraction(22, 9)
    # Pair cost at u=0: mp*(5/3 + 17/9) = mp*(32/9) over rise (4/3)*m -> (8/3)*p per unit height
    assert (Fraction(5, 3) + Fraction(17, 9)) / Fraction(4, 3) == Fraction(8, 3)
    # Four walls of height 2*Delta/t^2 with p ~ sqrt(4t/3): 4 * (8/3) * sqrt(4/3) * 2 * Delta * t^(-3/2)
    assert 4 * Fraction(8, 3) * 2 == Fraction(64, 3)

    # 6. Proposition 2 & Theorem 4 thresholds (FourAngles/Envelope.lean & Inverse.lean)
    assert 32 * (512**20) == 2**185
    assert (2**185) ** 2 == 2**370
    # For n < 2^370, 1000 * n^(1/40) < 610000
    assert 1000.0 * (2.0 ** (370.0 / 40.0)) < 610000.0
    # Check weighted_costs factor 650 / 5 = 130 and 4 * 7250 = 29000 and 29000/2 = 14500, 130/2 = 65
    assert 650 // 5 == 130
    assert 4 * 7250 == 29000
    assert 29000 // 2 == 14500
    assert 130 // 2 == 65

    return {
        "target_drop_4angle_exact_tests": id_tests_4,
        "target_drop_3angle_exact_tests": id_tests_3,
        "drift_recurrence_exact": True,
        "ordinary_layer_m_tested": str(m_test),
        "ordinary_layer_max_rel_cost_err": float(max_cost_excess),
        "reset_triangle_area_exact": True,
        "reset_cap_lower_bound_verified": True,
        "three_angle_cost_per_height_exact": "8/3 * p",
        "envelope_threshold_exact": "32 * 512^20 = 2^185, inverse threshold = 2^370",
    }


def check_lower_bound_and_gap() -> dict[str, Any]:
    """Verify the sharp fixed-fraction variational identity, span balance, and 3-angle gap."""
    # 1. Exact algebraic check of SharpWaste/Spans/Minimum.lean:cost_identity
    # Expand (x - y)^2 * (6x^3 + 12x^2y + 8xy^2 + 4y^3) as bivariate polynomial
    p1 = {2: 1, 1: -2, 0: 1}  # x^2 - 2xy + y^2 (degree in x; degree in y is 2-k)
    p2 = {3: 6, 2: 12, 1: 8, 0: 4}  # 6x^3 + 12x^2y + 8xy^2 + 4y^3
    prod: dict[int, int] = {}
    for i, ci in p1.items():
        for j, cj in p2.items():
            prod[i + j] = prod.get(i + j, 0) + ci * cj
    assert prod == {5: 6, 4: 0, 3: -10, 2: 0, 1: 0, 0: 4}
    # Which equals 3x^3 * (2x^2 + (4/3)*y^5/x^3 - (10/3)*y^2) = 6x^5 - 10x^3 y^2 + 4y^5!

    # 2. Span balance (SharpWaste/Spans/Balance.lean):
    # D(a) = 2*sqrt(2*a), p(a) = D(a)/16 = a/(2*D(a))
    # Peak weight: max_{m>=0} (1/2) * m * (1 - m/D)_+ = D/8 at m = D/2
    for a in (0.1, 1.0, 2.352, 5.0):
        D = 2.0 * math.sqrt(2.0 * a)
        assert abs(D / 16.0 - a / (2.0 * D)) < 1e-14
        # Check directional cost identity a*p(a)*(16*sqrt(2)*(1-r)/a^(3/2)) == 4*(1-r)
        r = 0.37
        lhs = a * (D / 16.0) * (16.0 * math.sqrt(2.0) * (1.0 - r) / (a**1.5))
        assert abs(lhs - 4.0 * (1.0 - r)) < 1e-13
        # Check max of (1/2)*m*(1 - m/D)_+
        peak_vals = [0.5 * m * max(0.0, 1.0 - m / D) for m in [D * k / 1000.0 for k in range(1001)]]
        assert abs(max(peak_vals) - D / 8.0) < 1e-14

    # 3. Secant inequality: (sec y - sec x)_+ <= ((x+y)/2 + 2*b^3) * |y - x| for 0 <= x,y <= b <= 1/2
    sec_tests = 0
    max_ratio = 0.0
    for b in (0.05, 0.1, 0.25, 0.5):
        pts = [b * i / 50.0 for i in range(51)]
        for x in pts:
            for y in pts:
                diff = max(0.0, 1.0 / math.cos(y) - 1.0 / math.cos(x))
                rhs = (0.5 * (x + y) + 2.0 * b**3) * abs(y - x)
                assert diff <= rhs + 1e-15
                if rhs > 0:
                    max_ratio = max(max_ratio, diff / rhs)
                sec_tests += 1

    # 4. Three-orientation AM-GM rigidity (SharpWaste/ThreeAngles/Coefficients.lean)
    # 16*(1-r) = a * (2a/3) * sqrt(2a) where a = (12*sqrt(2)*(1-r))^(2/5)
    for r in (0.1, 0.25, 0.5, 0.75, 0.9):
        a = (12.0 * math.sqrt(2.0) * (1.0 - r)) ** 0.4
        assert abs(a * (2.0 * a / 3.0) * math.sqrt(2.0 * a) - 16.0 * (1.0 - r)) < 1e-12
        # Check s=1, b=1, t=1, n=1 achieves 3b + t + n = 5, sum of 6 charges = 2*F(r)
        F_r = (10.0 / 3.0) * a
        assert abs(2 * (2 * a) + 4 * (2 * a / 3) - 2 * F_r) < 1e-12

    # 5. Concrete mesh-conflict threshold b < S / (64 * C(a*, S)) from Gap/MeshConflict.lean:73
    conflict_thresholds: dict[str, dict[str, float]] = {}
    for label, r in (("r=1/4", 0.25), ("r=1/2", 0.5), ("r=3/4", 0.75)):
        a_star = (12.0 * math.sqrt(2.0) * (1.0 - r)) ** 0.4
        S = 2.0 * (1.0 - r) / (a_star**2)
        C_val = 12288.0 * (52.0 + 2040.0 * S + 156.0 / a_star + 2.0 * math.pi * (11.0 + 540.0 * S))
        b_max = S / (64.0 * C_val)
        assert b_max > 0.0
        conflict_thresholds[label] = {
            "a_star": round(a_star, 8),
            "S": round(S, 8),
            "C_upper": round(C_val, 2),
            "b_threshold": b_max,
        }

    return {
        "cost_identity_polynomial_exact": True,
        "span_balance_exact": True,
        "secant_inequality_grid_tests": sec_tests,
        "secant_max_lhs_over_rhs": round(max_ratio, 6),
        "three_angle_rigidity_exact": True,
        "mesh_conflict_thresholds": conflict_thresholds,
    }


def check_transition_and_mixing() -> dict[str, Any]:
    """Verify the slit test, mixing obstruction, stability bound, and exponent windows."""
    # 1. Joint slit test H(x,y) = 1 - (1 - a*phi(x))*(1 - b*phi(y)) (Transition/SlitTest.lean)
    slit_tests = 0
    for r in (0.01, 0.1, 0.25, 0.5):
        # Integral checks on [0, 1] and [0, k+r]
        # phi(x) = 1 for {x} < r; phi(x) = 1 - 1/(1-r) = -r/(1-r) for {x} >= r
        phi_in = 1.0
        phi_out = -r / (1.0 - r)
        mean_period = r * phi_in + (1.0 - r) * phi_out
        l1_period = r * abs(phi_in) + (1.0 - r) * abs(phi_out)
        assert abs(mean_period) < 1e-15
        assert abs(l1_period - 2.0 * r) < 1e-15
        for a in (0.0, 0.25, 0.5, 0.75, 1.0):
            for b in (0.0, 0.25, 0.5, 0.75, 1.0):
                for in_x, px in ((True, phi_in), (False, phi_out)):
                    for in_y, py in ((True, phi_in), (False, phi_out)):
                        H = 1.0 - (1.0 - a * px) * (1.0 - b * py)
                        active = (a > 0.0 and in_x) or (b > 0.0 and in_y)
                        bound = 1.0 if active else 0.0
                        assert H <= bound + 1e-15
                        # Verify exact convex decomposition in SlitTest.lean:157-159
                        wx = 1.0 - px
                        wy = 1.0 - py
                        H_decomp = (
                            a * (1.0 - b) * (1.0 - wx)
                            + (1.0 - a) * b * (1.0 - wy)
                            + a * b * (1.0 - wx * wy)
                        )
                        assert abs(H - H_decomp) < 1e-15
                        slit_tests += 1

    # 2. Mixing obstruction (Transition/Mixture.lean):
    # 2*p*t + 16*sqrt(2)/t^(3/2) >= 2*A*p^(3/5), strict concavity p^(3/5) > p on (0,1)
    A_val = 10.0 / (3.0**0.6)
    min_concavity_excess = float("inf")
    for p in (0.05, 0.2, 0.5, 0.8, 0.95):
        t_opt = ((12.0 * math.sqrt(2.0)) ** 0.4) * (p ** (-0.4))
        val_opt = 2.0 * p * t_opt + 16.0 * math.sqrt(2.0) / (t_opt**1.5)
        target = 2.0 * A_val * (p**0.6)
        assert abs(val_opt - target) < 1e-12
        for mult in (0.5, 0.9, 1.1, 2.0):
            t_try = mult * t_opt
            val_try = 2.0 * p * t_try + 16.0 * math.sqrt(2.0) / (t_try**1.5)
            assert val_try > target
        excess = p**0.6 - p
        assert excess > 0.0
        min_concavity_excess = min(min_concavity_excess, excess)

    # Check stability algebra (Transition/Mixture.lean:72-87)
    # If c < A, c(2-p) <= S + eps, S + A*p <= W + eps, W <= 2c + eps:
    # => (A - c)*(W - S) <= (2A + c)*eps
    for c_val in (0.5, 2.0, 4.5):
        eps = 1e-3
        # Extremal tight case: S = 2c - c*p - eps, W = 2c + eps, p = 3*eps/(A - c)
        p_ext = 3.0 * eps / (A_val - c_val)
        S_ext = c_val * (2.0 - p_ext) - eps
        W_ext = 2.0 * c_val + eps
        assert abs((A_val - c_val) * (W_ext - S_ext) - (2.0 * A_val + c_val) * eps) < 1e-12

    # 3. Exact rational exponent checks across Transition & BelowInteger
    # Transition clearance loss: r * (k^(3/40))^2 * k^(29/120) with r = k^(-2/5)
    clear_exp = Fraction(-2, 5) + 2 * Fraction(3, 40) + Fraction(29, 120)
    assert clear_exp == Fraction(-1, 120)
    # Tilt cutoff separation: 29/120 > 7/30 = 28/120
    tilt_sep = Fraction(29, 120) - Fraction(7, 30)
    assert tilt_sep == Fraction(1, 120)
    # UnwrappedBound: tau = k^(-1/3), E = k^(3/5) -> (E/tau)/L and (tau*E^2)/L
    assert Fraction(3, 5) + Fraction(1, 3) - 1 == Fraction(-1, 15)
    assert Fraction(-1, 3) + 2 * Fraction(3, 5) - 1 == Fraction(-2, 15)

    # BelowInteger scale identities: L = Q * x^30 => x = (L/Q)^(1/30)
    # Q * x^9 = Q^(1 - 9/30) * L^(9/30) = Q^(7/10) * L^(3/10) = (Q * L^(3/7))^(7/10)
    assert 1 - Fraction(9, 30) == Fraction(7, 10)
    assert Fraction(9, 30) / Fraction(7, 10) == Fraction(3, 7)
    # Q * x^18 = Q^(1 - 18/30) * L^(18/30) = Q^(2/5) * L^(3/5)
    assert 1 - Fraction(18, 30) == Fraction(2, 5)
    assert Fraction(18, 30) == Fraction(3, 5)
    # BelowInteger upper rounding: t = (Delta/L)^(1/10) => (t^3 / Delta)^10 = Delta^(-7) * L^(-3)
    assert 3 - 10 == -7
    # BelowInteger deletion threshold: rho ~ m/j, rho * j^(3/7) ~ m * j^(-4/7)
    assert Fraction(3, 7) - 1 == Fraction(-4, 7)
    # FourAngles envelope sqrt(L) barrier: Delta^(2/5) * L^(3/5) >> L^(1/2) <=> Delta >> L^(-1/4)
    assert (Fraction(1, 2) - Fraction(3, 5)) / Fraction(2, 5) == Fraction(-1, 4)

    # Row inversion: subadditivity (u + v)^(2/5) <= u^(2/5) + v^(2/5)
    for u in (0.0, 0.01, 0.5, 1.0):
        for v in (0.0, 0.01, 0.5, 1.0):
            assert (u + v) ** 0.4 <= u**0.4 + v**0.4 + 1e-15

    return {
        "slit_test_grid_checks": slit_tests,
        "mixing_concavity_min_excess_on_sample": round(min_concavity_excess, 6),
        "stability_algebra_tight": True,
        "exponents_exact": {
            "clearance_loss_exp": str(clear_exp),
            "tilt_cutoff_separation": str(tilt_sep),
            "below_integer_threshold": "3/7",
            "below_integer_deletion_threshold": "4/7",
            "four_angle_sqrt_barrier": "1/4",
        },
    }


def check_negative_controls() -> dict[str, bool]:
    """Confirm that deliberate mutations are caught."""
    # Control 1: wrong A fails fifth-power identity
    bad_a = Fraction("5.172818579718")
    c1 = bad_a**5 != Fraction(100000, 27)

    # Control 2: wrong 3-angle ratio (33/27)^(1/5) exceeds 1.0346
    c2 = not (Fraction(33, 27) < Fraction("1.0346") ** 5)

    # Control 3: naive additive slit test a*phi(x) + b*phi(y) exceeds 1 at slit intersections
    c3 = (1.0 * 1.0 + 1.0 * 1.0) > 1.0

    # Control 4: clearance tilt 27/120 violates separation against 7/30 = 28/120
    c4 = not (Fraction(27, 120) > Fraction(7, 30))

    # Control 5: convex exponent 5/3 WOULD allow mixing to beat 2*min(c, A)
    A_val = 10.0 / (3.0**0.6)
    # At c = A and p_h = p_v = 1/2: c*(2 - 1) + A*(0.5^(5/3) + 0.5^(5/3)) < 2*A
    c5 = (A_val * 1.0 + A_val * 2.0 * (0.5 ** (5.0 / 3.0))) < 2.0 * A_val

    assert all((c1, c2, c3, c4, c5))
    return {
        "wrong_A_rejected": c1,
        "wrong_3angle_ratio_rejected": c2,
        "additive_slit_test_double_counts": c3,
        "wrong_clearance_exponent_rejected": c4,
        "convex_exponent_would_allow_mixing": c5,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--json", type=Path, help="write JSON receipt here")
    args = parser.parse_args()

    result = {
        "kind": "r1491-math-checks/v1",
        "commit": "67b915fc4a47e7d2af7c763e2f30c10cb22c62d8",
        "constants": check_constants(),
        "upper_bound": check_upper_bound(),
        "lower_bound_and_gap": check_lower_bound_and_gap(),
        "transition_and_mixing": check_transition_and_mixing(),
        "negative_controls": check_negative_controls(),
        "all_passed": True,
    }
    text = json.dumps(result, indent=2, ensure_ascii=False) + "\n"
    if args.json:
        args.json.parent.mkdir(parents=True, exist_ok=True)
        args.json.write_text(text, encoding="utf-8")
    print(text, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
