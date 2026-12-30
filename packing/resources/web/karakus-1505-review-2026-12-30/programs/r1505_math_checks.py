"""Clean-room mathematical, algebraic, and numerical checks for jlevy/squares#1505.

Independently checks every numerical constant, algebraic identity, exponent
relation, sawtooth/clipping inequality, staggered-contact inequality, jump-price
bound, sharp open-list inequality (O16), and four-wall AM-GM optimization (O23)
in Hakan Karakuş's manuscript `the-limiting-grid-deficiency-in-square-packing.tex`
and Lean modules `Wall.lean`, `WallSequence.lean`, `SharpLimit.lean`, and
`SharpLimit/Bounds.lean` at commit `fb098468dd0c894b28db1ca261bce46affb1d104`.

Standard library only. Run from `packing/` under Python 3.14 (`uv run --frozen ...`).
"""

from __future__ import annotations

import decimal
import json
import math
import random
import sys
from fractions import Fraction
from pathlib import Path
from typing import Any

decimal.getcontext().prec = 60


def frac_str(x: Fraction) -> str:
    return f"{x.numerator}/{x.denominator}" if x.denominator != 1 else str(x.numerator)


def check_constants() -> dict[str, Any]:
    """Verify exact eighth powers, Hosono equivalence, K(j) and gap-mean constants."""
    c_pow8 = Fraction(64**8, 18**3)
    expected_pow8 = Fraction(2**45, 3**6)
    assert c_pow8 == expected_pow8

    # Hosono coefficient: 64 * (sqrt(2) / 6)^(3/4)
    # Raise to 8th power: 64^8 * (2 / 36)^3 = 64^8 / 18^3
    hosono_pow8 = Fraction(64**8) * Fraction(2, 36) ** 3
    assert hosono_pow8 == c_pow8

    # Integer bracket 21 < C_* < 22 via exact 8th powers
    margin_21 = 2**45 - (21**8) * (3**6)
    margin_22 = (22**8) * (3**6) - 2**45
    assert margin_21 > 0
    assert margin_22 > 0

    # 50-digit Decimal value of C_* = 64 / 18^(3/8)
    d18 = decimal.Decimal(18)
    d_c_star = decimal.Decimal(64) / (d18 ** (decimal.Decimal(3) / decimal.Decimal(8)))
    d_hosono = decimal.Decimal(64) * (
        (decimal.Decimal(2).sqrt() / decimal.Decimal(6))
        ** (decimal.Decimal(3) / decimal.Decimal(4))
    )
    assert abs(d_c_star - d_hosono) < decimal.Decimal("1e-55")
    c_star_str = f"{d_c_star:.30f}"
    assert c_star_str.startswith("21.6497449580096469")

    # Hosono error exponent: 7/20 - 3/8 = -1/40
    hosono_err_exp = Fraction(7, 20) - Fraction(3, 8)
    assert hosono_err_exp == Fraction(-1, 40)

    # K(j) constant: C_*^(-8/3) = (2^45 / 3^6)^(-1/3) = 3^2 / 2^15 = 9 / 32768
    k_const = Fraction(3**2, 2**15)
    assert k_const == Fraction(9, 32768)
    assert k_const**3 * c_pow8 == 1

    # Cesaro mean gap constant: (8/3) * (9/32768) = 3/4096
    gap_const = Fraction(8, 3) * k_const
    assert gap_const == Fraction(3, 4096)

    # Open-list sharp constant c_open = (2/5) * (3/5)^(3/2)
    c_open_sq = Fraction(2, 5) ** 2 * Fraction(3, 5) ** 3
    assert c_open_sq == Fraction(108, 3125)
    d_c_open = (
        decimal.Decimal(2)
        / decimal.Decimal(5)
        * (
            (decimal.Decimal(3) / decimal.Decimal(5))
            * (decimal.Decimal(3) / decimal.Decimal(5)).sqrt()
        )
    )

    # Thresholds/Numerical.lean outward roundings
    sep_r = Fraction(54975581388800000, 2644666443)
    sep_b = Fraction("0.003636920")
    assert Fraction(1, 1) / sep_r < sep_b**3
    mid_r = Fraction(439804651110400000, 2644666443)
    mid_b = Fraction("0.001818460")
    assert Fraction(1, 1) / mid_r < mid_b**3

    # CompressionAngles/Four.lean rounding checks (18000 upper bound used for grid_bdd)
    assert Fraction(17000) * Fraction(101, 100) ** 3 <= 18000
    assert Fraction(2) * Fraction(101, 100) ** 13 <= 3
    assert Fraction(50) * Fraction(101, 100) ** 9 <= 55
    assert Fraction(21000) * Fraction(101, 100) ** 6 <= 23000

    # Negative controls: mutations that MUST fail
    controls = {
        "22_lt_c_star_rejected": not (22**8 * 3**6 < 2**45),
        "c_star_lt_21_rejected": not (2**45 < 21**8 * 3**6),
        "k_const_mutated_rejected": (Fraction(9, 32767) ** 3 * c_pow8 != 1),
    }
    assert all(controls.values())

    return {
        "critical_pow8": frac_str(c_pow8),
        "critical_decimal_30dp": c_star_str,
        "hosono_diff_abs": str(abs(d_c_star - d_hosono)),
        "margin_21_pow8_times_729": margin_21,
        "margin_22_pow8_times_729": margin_22,
        "hosono_normalized_error_exponent": frac_str(hosono_err_exp),
        "threshold_limit_constant": frac_str(k_const),
        "gap_mean_constant": frac_str(gap_const),
        "c_open_sq": frac_str(c_open_sq),
        "c_open_decimal_20dp": f"{d_c_open:.20f}",
        "separated_lower_c_approx": float(sep_r) ** (1 / 8),
        "middle_lower_c_approx": float(mid_r) ** (1 / 8),
        "controls": controls,
    }


def check_exponents() -> dict[str, Any]:
    """Verify every power-of-E and power-of-k scale relation across sections 1-13."""
    e = Fraction(-1, 3)
    d = 2 * e
    nu = Fraction(-5, 6)
    mu = Fraction(-1, 2)
    delta = Fraction(-1, 12)
    r_exp = 1 - e
    x_exp = 1 - d
    k_exp = Fraction(8, 3)  # E = C k^(3/8) => k ~ E^(8/3)

    assert d == Fraction(-2, 3)
    assert nu < d < mu < e < delta < 0
    assert r_exp == Fraction(4, 3)
    assert r_exp == -2 * d
    assert 2 * d + r_exp == 0  # d^2 R = 1
    assert x_exp == Fraction(5, 3)
    assert k_exp - (1 + x_exp) == 0  # Y = k / (E X) = C^(-8/3) = O(1)

    # Section 3.2-3.3 band bounds
    u_min = Fraction(-19, 10)
    u_max = Fraction(-1, 4)
    assert u_min < u_max
    assert u_max / 2 < delta  # h = sqrt(u) <= E^(-1/8) << delta
    assert 1 + u_min / 2 == Fraction(1, 20)  # E sqrt(u) -> infty
    assert 2 * k_exp + 2 * u_min - x_exp == Fraction(-2, 15)  # k^2 E^(-19/5) = o(X)
    assert 2 - nu / 2 < k_exp  # sum_{alpha > nu/2} alpha up to E^(-1/4) = o(E^(8/3))
    assert 2 - u_max < k_exp  # above E^(-1/4): E^(9/4) = o(E^(8/3))
    assert 2 * e + Fraction(1, 2) == Fraction(-1, 6)  # (smallq) above E^(-1/4)

    # Section 5.3 ordered-covering auxiliary scales
    lam = -x_exp
    h_strip = Fraction(5, 9)
    b = h_strip + lam
    t = lam - Fraction(19, 36)
    s5_small = {
        "sqrt_E_over_H": Fraction(1, 2) - h_strip,
        "lam_over_Ht": lam - h_strip - t,
        "t_sqrt_E_over_lam": t + Fraction(1, 2) - lam,
        "b_sq_over_lam": 2 * b - lam,
        "H_b_sqrt_E": h_strip + b + Fraction(1, 2),
    }
    expected_s5 = {
        "sqrt_E_over_H": Fraction(-1, 18),
        "lam_over_Ht": Fraction(-1, 36),
        "t_sqrt_E_over_lam": Fraction(-1, 36),
        "b_sq_over_lam": Fraction(-5, 9),
        "H_b_sqrt_E": Fraction(-1, 18),
    }
    assert s5_small == expected_s5
    assert b < nu  # b = -10/9 < nu = -5/6 (ratio E^(-5/18))
    assert k_exp + 2 * lam == Fraction(-2, 3)  # k lam^2 = o(1)
    # Lean OrderedCover.lean powers in k (since E ~ k^(3/8))
    assert Fraction(3, 8) * Fraction(-1, 36) == Fraction(-1, 96)
    assert Fraction(3, 8) * lam == Fraction(-5, 8)

    # Sections 7-11 moving windows and jump price
    u_width = Fraction(1, 9)
    t_width = Fraction(1, 8)
    tau = Fraction(-1, 10)
    b_short = e + u_width
    h_short = -2 * e  # h = lambda / e^2 = lambda / d
    assert -(u_width + tau) == Fraction(-1, 90)  # 1/(U tau)
    assert u_width - t_width == Fraction(-1, 72)  # U/T
    assert b_short - delta == Fraction(-5, 36)  # e U / delta -> 0
    assert Fraction(-1, 8) - delta == Fraction(-1, 24)  # beta / delta -> 0
    assert t_width + Fraction(9, 8) - r_exp == Fraction(-1, 12)  # discarded long width o(R)
    assert e + h_short + 1 - r_exp == 0  # e h E = lambda R
    assert e + t_width + 1 - r_exp == Fraction(-13, 24)  # e T E = o(R) in section 11.4
    assert max(t_width + 1, 2) < k_exp  # T E + E^2 = o(k) in (O18)
    assert t_width + 1 < d + r_exp + x_exp  # T E = o(d R X) in section 10.1
    assert d + r_exp + x_exp > 2  # E^2 = o(d R X)

    return {
        "sec1_scales": {
            "e": frac_str(e),
            "d": frac_str(d),
            "nu": frac_str(nu),
            "mu": frac_str(mu),
            "delta": frac_str(delta),
            "R": frac_str(r_exp),
            "X": frac_str(x_exp),
            "k": frac_str(k_exp),
        },
        "sec5_small_exponents": {name: frac_str(val) for name, val in s5_small.items()},
        "lean_ordered_cover_k_exponents": {"B_term": "-1/96", "K_term": "-5/8"},
        "sec7_to_11_checks": {
            "inv_U_tau": frac_str(-(u_width + tau)),
            "U_over_T": frac_str(u_width - t_width),
            "b_short_over_delta": frac_str(b_short - delta),
            "eTE_over_R": frac_str(e + t_width + 1 - r_exp),
            "ehE_over_lamR": frac_str(e + h_short + 1 - r_exp),
        },
    }


def sawtooth(v: float, z: float) -> float:
    return ((v - z) % 1.0) - 0.5


def clip(t: float, x: float) -> float:
    return max(x - t, 0.0) - max(-x - t, 0.0)


def gap_price(p: float, a: float, b: float) -> float:
    if p == 0.0:
        return abs(a - b)
    q = 1.0 - p
    return max(q * abs(a - b) + p * (a + b), p * abs(a - b) - q * (a + b))


def check_ordered_covering() -> dict[str, Any]:
    """Test (O2), clipping, (O3), Lean's dominant/price_estimate, and (O4)->(O5)."""
    rng = random.Random(1505)

    # 1. Verify (O2) against direct supremum over z on 2,000 random (p, a, b) triples
    max_o2_err = 0.0
    for idx in range(2000):
        p = 0.0 if idx < 50 else (10.0 ** rng.uniform(-9, -1) if idx < 300 else rng.random())
        a = rng.uniform(-10.0, 10.0)
        b = rng.uniform(-10.0, 10.0)
        v = rng.random()
        w = (v + p) % 1.0
        # Exact critical points of F_z(w), F_z(v) are one-sided limits at z = v and z = w
        eps = 1e-12
        cand_z = [
            v,
            (v + eps) % 1.0,
            (v - eps) % 1.0,
            w,
            (w + eps) % 1.0,
            (w - eps) % 1.0,
        ]
        cand_z.extend(k / 37.0 for k in range(37))
        num_sup = max(2.0 * (a * sawtooth(w, z) - b * sawtooth(v, z)) for z in cand_z)
        exact = gap_price(p, a, b)
        err = abs(num_sup - exact)
        assert err < 1e-8, (p, a, b, num_sup, exact, err)
        max_o2_err = max(max_o2_err, err)

    # 2. Verify clipping monotonicity and Lean's dominant/absorption bound on 10,000 cases
    for idx in range(10000):
        p = 0.0 if idx < 100 else (10.0 ** rng.uniform(-12, -1) if idx < 2000 else rng.random())
        q = 1.0 - p
        a = rng.uniform(-5.0, 5.0)
        b = rng.uniform(-5.0, 5.0)
        t = rng.uniform(0.0, 3.0)
        gp = gap_price(p, a, b)
        gpc = gap_price(p, clip(t, a), clip(t, b))
        assert gpc <= gp + 1e-12
        assert abs(abs(a) - abs(b)) <= gp + 1e-12
        if p > 0.0:
            assert 2.0 * min(p, q) * max(abs(a), abs(b)) <= gp + 1e-12
            if a * b < 0:
                assert (p * p + q * q) * abs(a - b) <= gp + 1e-12
            # Lean Ordered/Price.lean dominant property:
            b1 = q * abs(a - b) + p * (a + b)
            b2 = p * abs(a - b) - q * (a + b)
            mx = max(abs(a), abs(b))
            if b1 >= b2:
                assert p * mx <= b1 + 1e-12
            else:
                assert q * mx <= b2 + 1e-12

    # 3. Verify (O3): |F_{z_-}(v) - F_{z_+}(v)| <= 1 - dist(z_- - z_+, Z)
    for _ in range(5000):
        z1, z2, v = rng.random(), rng.random(), rng.random()
        d = min((z1 - z2) % 1.0, (z2 - z1) % 1.0)
        assert abs(sawtooth(v, z1) - sawtooth(v, z2)) <= 1.0 - d + 1e-12

    # 4. Synthetic end-to-end test of single-cut balancing (O4) -> (O5)
    k = 350
    tilts = [0.0]
    for i in range(1, k + 1):
        if i <= 50:
            tilts.append(0.01 * (i / 50.0))
        elif i <= 300:
            tilts.append(0.01)
        else:
            tilts.append(0.01 * ((k + 1 - i) / 51.0))
    tilts.append(0.0)
    starts = [0.0]
    for i in range(1, k + 1):
        starts.append(starts[-1] + tilts[i])
    g_star = sum(gap_price(0.0, tilts[i], tilts[i + 1]) for i in range(k + 1))
    q_energy = sum(a * a for a in tilts[1 : k + 1])
    m_star = max(abs(a) for a in tilts)
    eta_star = max(0.0, (g_star / 2.0 + m_star - q_energy) / m_star)
    assert eta_star == 0.0

    grid_n = 2000
    pts = [(m + 0.5) / grid_n for m in range(grid_n)]

    def missed_frac(start_idx: int, end_idx: int) -> float:
        miss = 0
        for z in pts:
            hit = False
            for i in range(start_idx, end_idx):
                a_i = tilts[i]
                if a_i <= 0:
                    continue
                vi = starts[i - 1]
                if ((z - vi) % 1.0) <= a_i:
                    hit = True
                    break
            if not hit:
                miss += 1
        return miss / grid_n

    split_j: tuple[int, float, float] | None = None
    for j in range(k + 1):
        m_left = missed_frac(1, j + 1)
        m_right = missed_frac(j + 1, k + 1)
        if m_left <= m_right:
            split_j = (j, m_left, m_right)
            break
    assert split_j is not None
    assert split_j[1] == 0.0
    assert split_j[2] == 0.0

    return {
        "o2_trials": 2000,
        "o2_max_abs_error": max_o2_err,
        "clip_and_dominant_trials": 10000,
        "o3_trials": 5000,
        "synthetic_single_cut": {
            "k": k,
            "G_star": round(g_star, 6),
            "Q": round(q_energy, 6),
            "M_star": m_star,
            "eta_star": eta_star,
            "split_j": split_j[0],
            "missed_left": split_j[1],
            "missed_right": split_j[2],
        },
    }


def check_staggered_and_jump_price() -> dict[str, Any]:
    """Verify (W11), (W18), and exact Lean WallPrice.priced_jump coefficients."""
    rng = random.Random(15051)
    # 1. Staggered contact inequality (W11)
    for _ in range(5000):
        rho = rng.uniform(0.01, 0.49)
        p = rng.uniform(rho, 1.0 - rho)
        q = 1.0 - p
        u = rng.uniform(-5.0, 5.0)
        v = rng.uniform(-5.0, 5.0)
        x0 = abs(u - v)
        y0 = u + v
        lhs = max(p * x0 - q * y0, q * x0 + p * y0)
        assert lhs >= min(x0, abs(y0)) - 1e-12
        assert lhs >= rho * (x0 + abs(y0)) - 1e-12
        assert abs(min(x0, abs(y0)) - abs(abs(u) - abs(v))) < 1e-12
        assert abs((x0 + abs(y0)) - 2.0 * max(abs(u), abs(v))) < 1e-12

    # 2. Exact WallPrice/Price.lean coefficients under:
    #    0 < s, 3s <= 1, s^2 <= z, z s^2 <= 1, d_opt^2 = 8z
    max_normal_ratio = 0.0
    max_coarse_ratio = 0.0
    for _ in range(5000):
        s = rng.uniform(1e-4, 1.0 / 3.0)
        z = 10.0 ** rng.uniform(math.log10(s * s), math.log10(1.0 / (s * s)))
        d_opt = math.sqrt(8.0 * z)
        e_scale = 10.0 ** rng.uniform(-6, -1)
        e_tot = 10.0 ** rng.uniform(2, 8)
        r_strip = e_tot / e_scale
        lam = s**4
        h_shift = lam / (e_scale * e_scale)
        h_cap = e_scale / (s * s)
        b_floor = s * s * e_scale
        p_gain = z * lam
        mult = 32.0 / (d_opt * lam)
        assert abs(mult * p_gain - 4.0 * d_opt) <= 1e-10 * (4.0 * d_opt)
        assert abs(mult * (p_gain / (d_opt * e_scale) * (e_tot / 2.0)) - 2.0 * r_strip) <= (
            1e-10 * (2.0 * r_strip)
        )
        norm_c = mult * ((d_opt * e_scale / 8.0 + b_floor / 2.0) * (h_shift * e_tot / 4.0))
        assert norm_c <= (1.0 + 2.0 * s) * r_strip * (1.0 + 1e-12)
        max_normal_ratio = max(max_normal_ratio, norm_c / ((1.0 + 2.0 * s) * r_strip))
        coarse_c = mult * (
            p_gain * (e_tot / h_cap)
            + (2.0 * b_floor + 4.0 * p_gain * h_cap) * (h_shift * e_tot)
        )
        assert coarse_c <= 104.0 * s * r_strip * (1.0 + 1e-12)
        max_coarse_ratio = max(max_coarse_ratio, coarse_c / (104.0 * s * r_strip))

    return {
        "w11_trials": 5000,
        "priced_jump_trials": 5000,
        "priced_jump_max_normal_ratio": max_normal_ratio,
        "priced_jump_max_coarse_ratio": max_coarse_ratio,
    }


def open_list_area(p: list[float]) -> float:
    """Exact integral int_0^1 M_p(z)^2 dz for signed list p (implicit leading 0)."""
    levels = sorted({min(abs(x), 1.0) for x in p} | {0.0})
    total = 0.0
    for i in range(len(levels) - 1):
        total += (levels[i] ** 2) * (levels[i + 1] - levels[i])
    total += (levels[-1] ** 2) * (1.0 - levels[-1])
    return total


def open_list_cost(p: list[float]) -> float:
    prev = 0.0
    total = 0.0
    for x in p:
        total += math.sqrt(abs(x - prev))
        prev = x
    return total


def closed_list_cost(p: list[float]) -> float:
    return open_list_cost([*p, 0.0])


def check_open_list_and_four_walls() -> dict[str, Any]:
    """Verify (O16), two-term inequality, extremizer, (O23), and AM-GM uniqueness."""
    rng = random.Random(15052)
    c_open = (2.0 / 5.0) * (3.0 / 5.0) ** 1.5

    # 1. Scalar maximum r^3(1 - r^2) <= c_open and Lean's polynomial certificate:
    #    (r - s)^2 * (3 r^3 + 6 r^2 s + 4 r s^2 + 2 s^3) / 3 == c_open - r^3(1 - r^2)
    s = math.sqrt(3.0 / 5.0)
    for k in range(10001):
        r = 2.0 * k / 10000.0
        val = (r**3) * (1.0 - r**2)
        assert val <= c_open + 1e-15
        diff = c_open - val
        cert = ((r - s) ** 2) * (3 * r**3 + 6 * r**2 * s + 4 * r * s**2 + 2 * s**3) / 3.0
        assert abs(diff - cert) < 1e-13

    # 2. Two-term inequality a^(4/3) + b^(4/3) + a^2 b <= 1 (strict for a, b > 0)
    min_strict_slack = 1.0
    for k in range(1, 10000):
        b = k / 10000.0
        a = 1.0 - b
        lhs = a ** (4.0 / 3.0) + b ** (4.0 / 3.0) + (a**2) * b
        assert lhs < 1.0
        min_strict_slack = min(min_strict_slack, 1.0 - lhs)
    slack_at_eighth = 1.0 - ((7 / 8) ** (4 / 3) + (1 / 8) ** (4 / 3) + (7 / 8) ** 2 * (1 / 8))
    assert slack_at_eighth > 0.0

    # 3. Exact extremizer p = [3/5]
    ext_area = Fraction(3, 5) ** 2 * (1 - Fraction(3, 5))
    ext_rhs_sq = Fraction(108, 3125) * Fraction(3, 5)
    assert ext_area == Fraction(18, 125)
    assert ext_area**2 == ext_rhs_sq

    # 4. Random + adversarial stress test of (O16) and both_sides (20,000 lists)
    max_ratio_open = 0.0
    max_ratio_both = 0.0
    for idx in range(20000):
        m = rng.randint(1, 12)
        if idx < 2000:
            p = [0.6 + rng.uniform(-0.15, 0.15) for _ in range(rng.randint(1, 4))]
        else:
            p = [rng.uniform(-1.5, 1.5) for _ in range(m)]
        area = open_list_area(p)
        cost = open_list_cost(p)
        if cost > 0:
            ratio = area / (c_open * cost)
            assert ratio <= 1.0 + 1e-12, (p, area, cost, ratio)
            max_ratio_open = max(max_ratio_open, ratio)
        q = [rng.uniform(-1.5, 1.5) for _ in range(rng.randint(0, 6))]
        comb_area = open_list_area(p) + open_list_area(list(reversed(q)))
        comb_cost = closed_list_cost(p + q)
        if comb_cost > 0:
            ratio2 = comb_area / (c_open * comb_cost)
            assert ratio2 <= 1.0 + 1e-12
            max_ratio_both = max(max_ratio_both, ratio2)

    # 5. Four-wall optimization (O23) and AM-GM + Lean's H = 1/4 certificate
    o23_factor = (
        Fraction(64) * Fraction(27, 125) * Fraction(32**2 * 8, 25) / Fraction(108, 3125)
    )
    assert o23_factor == 2**17

    amgm_upper = Fraction(3, 16) ** 6 * Fraction(1, 4) ** 2
    assert amgm_upper == Fraction(3**6, 2**28)
    assert Fraction(2**17) / amgm_upper == Fraction(2**45, 3**6)

    # Lean's unit_equality polynomial certificate:
    # 27/256 - h*(1 - h)^3 == (4h - 1)^2 * ((4h - 5)^2 + 2) / 256
    for k in range(1001):
        h_val = Fraction(k, 1000)
        lhs = Fraction(27, 256) - h_val * (1 - h_val) ** 3
        rhs = (4 * h_val - 1) ** 2 * ((4 * h_val - 5) ** 2 + 2) / 256
        assert lhs == rhs
        assert lhs >= 0
        if h_val != Fraction(1, 4):
            assert lhs > 0

    # Negative control: shrinking c_open by 0.1% fails on [3/5]
    control_c_open_tight = open_list_area([0.6]) > 0.999 * c_open * open_list_cost([0.6])
    assert control_c_open_tight

    return {
        "scalar_max_checked_points": 10001,
        "two_term_checked_points": 9999,
        "two_term_min_strict_slack": min_strict_slack,
        "two_term_slack_at_b_one_eighth": slack_at_eighth,
        "extremizer_area": frac_str(ext_area),
        "open_list_trials": 20000,
        "open_list_max_ratio_to_bound": max_ratio_open,
        "both_sides_max_ratio_to_bound": max_ratio_both,
        "o23_exact_factor": int(o23_factor),
        "amgm_exact_upper": frac_str(amgm_upper),
        "unit_equality_poly_checked_points": 1001,
        "negative_control_c_open_tight": control_c_open_tight,
    }


def main() -> int:
    report = {
        "kind": "r1505-math-checks/v1",
        "commit": "fb098468dd0c894b28db1ca261bce46affb1d104",
        "constants": check_constants(),
        "exponents": check_exponents(),
        "ordered_covering": check_ordered_covering(),
        "staggered_and_jump_price": check_staggered_and_jump_price(),
        "open_list_and_four_walls": check_open_list_and_four_walls(),
    }
    text = json.dumps(report, indent=2) + "\n"
    if len(sys.argv) >= 2:
        out = Path(sys.argv[1])
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(text, encoding="utf-8")
    else:
        sys.stdout.write(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
