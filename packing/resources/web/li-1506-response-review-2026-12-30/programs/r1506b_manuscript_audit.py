"""Clean-room recomputation of the explicit constants of paper/main.tex at a6a3603.

Every formula here is transcribed from the manuscript text (section and equation named
at each block); nothing is imported from the source and no source file is read. Values
are IEEE doubles from `math`; the receipt records every margin, and the smallest relative
margin of a passing check is about 6e-6, far above double rounding.

What is decided: the arithmetic of the displayed formulas, given the manuscript's own
inputs. What is not: the proofs that produce those formulas, and the constants the
manuscript states without a formula that fits in a table (C_{*,1}, C_{*,2}, c_add and
the four error groups of Proposition 5.4), which enter here as stated inputs.

Grids are samples: a "sampled" check is evidence, not a proof of the supremum.

Usage: python r1506b_manuscript_audit.py > manuscript-audit.json
"""

from __future__ import annotations

import json
import math
import sys

PI = math.pi
SQRT2 = math.sqrt(2.0)
RESULTS: list[dict[str, object]] = []


def record(group: str, name: str, value: float, relation: str, claimed: float, note: str = "") -> None:
    # "<=" and ">=" compare numbers that the text states as equal or as a closed bound, so they
    # carry a 1e-12 relative tolerance for double rounding; "~" is "the table's printed value,
    # to the last printed digit" (half a unit of the second decimal).
    scale = abs(claimed) if claimed else 1.0
    tol = 1e-12 * scale
    ok = {
        "<": value < claimed,
        "<=": value <= claimed + tol,
        ">": value > claimed,
        ">=": value >= claimed - tol,
        "~": abs(value - claimed) <= 0.005,
    }[relation]
    if relation == "~":
        margin = (0.005 - abs(value - claimed)) / scale
    elif relation in ("<", "<="):
        margin = (claimed - value) / scale
    else:
        margin = (value - claimed) / scale
    RESULTS.append(
        {
            "group": group,
            "name": name,
            "recomputed": value,
            "relation": relation,
            "manuscript": claimed,
            "relative_margin": margin,
            "holds": ok,
            "note": note,
        }
    )


# --------------------------------------------------------------------------------------
# Lemma 2.3 (Voronoi-ramp tilt-gradient bound), Steps 2 to 4.
# --------------------------------------------------------------------------------------
def c_theta(theta: float) -> float:
    return math.cos(theta) / (1.0 + math.cos(theta))


def c_sm(alpha: float, theta_cap: float) -> float:
    """Eq. (wedge-sm): c_sm = (1/2) c_theta_cap (t2 * y2minus - (1/2) alpha t1)."""
    u = math.tan(theta_cap)
    t1 = alpha / (1.0 - 0.5 * u)
    t2 = (1.0 - alpha - 0.5 * u) / (1.0 + 0.5 * u)
    y2 = 1.0 - 0.5 * alpha - 0.5 * u
    if not 0.5 * alpha < t1 < t2 < y2:
        msg = f"wedge ordering fails at alpha={alpha}, theta_cap={theta_cap}"
        raise ValueError(msg)
    return 0.5 * c_theta(theta_cap) * (t2 * y2 - 0.5 * alpha * t1)


def p_alpha(alpha: float, u: float) -> float:
    return (1.0 - alpha - 0.5 * u) * u * (0.5 - 0.25 * u)


def a_big(alpha: float, theta_s: float) -> float:
    """Eq. (wedge-lg)."""
    return min(
        c_sm(alpha, 0.45) * math.tan(theta_s),
        0.5 * (SQRT2 - 1.0) * min(p_alpha(alpha, math.tan(0.45)), p_alpha(alpha, 1.0)),
    )


def corner_lock() -> float:
    """Step 3; returns 2 C_1 + 4 C_2."""
    rho = (0.38, 0.36)
    g = (0.030, 0.032)
    eps0 = (0.00110, 0.00168)
    hp = (0.095, 0.125)
    theta_s = (0.14, 0.18)
    claimed_csm = (0.17289, 0.15735)
    claimed_abig = (0.00156, 0.00172)
    claimed_cw = (47.22, 59.08)
    claimed_eta = (0.05194, 0.09924)
    claimed_c = (714.00, 467.50)
    big_c = []
    for i in range(2):
        ell = rho[i] - g[i]
        alpha = g[i] / ell
        csm = c_sm(alpha, theta_s[i])
        record("lemma-2.3-step-3", f"c_sm,{i + 1}", csm, ">", claimed_csm[i])
        abig = a_big(alpha, theta_s[i]) * ell * ell
        record("lemma-2.3-step-3", f"A_big,{i + 1} L_{i + 1}^2", abig, ">", claimed_abig[i])
        record("lemma-2.3-step-3", f"A_big,{i + 1} L_{i + 1}^2 vs eps_0,{i + 1}", abig, ">", eps0[i])
        cw = 1.0 / (csm * ell * ell)
        record("lemma-2.3-step-3", f"C_w,{i + 1}", cw, "<", claimed_cw[i])
        record("lemma-2.3-step-3", f"eta_{i + 1}", cw * eps0[i], "<", claimed_eta[i])
        probe = 0.5 * g[i] * hp[i] - 0.25 * g[i] * g[i]
        record("lemma-2.3-step-3", f"probe trapezoid {i + 1} area vs eps_0,{i + 1}", probe, ">", eps0[i])
        c_i = max(cw, (PI / 4.0) / eps0[i])
        record("lemma-2.3-step-3", f"C_{i + 1}", c_i, "<", claimed_c[i])
        big_c.append(c_i)
    total = 2.0 * big_c[0] + 4.0 * big_c[1]
    record("lemma-2.3-step-3", "2 C_1 + 4 C_2", total, "<", 3298.0)
    # Geometry constants quoted in Step 3.
    radius = 0.07 + SQRT2 / 2.0
    record("lemma-2.3-step-3", "R = delta_0 + sqrt(2)/2", radius, "<", 0.7772)
    gap1 = 2.0 * eps0[0] / g[0] + 0.5 * g[0]
    record("lemma-2.3-step-3", "gap_1", gap1, "<", 0.08834)
    eta1 = claimed_eta[0]
    record("lemma-2.3-step-3", "s_1 at eta_1 bound", 0.5 * (math.cos(eta1) - math.sin(eta1)), ">", 0.4733)
    e1 = 0.5 * (math.cos(eta1) + math.sin(eta1))
    record("lemma-2.3-step-3", "e_1 at eta_1 bound", e1, "<", 0.5253)
    dx = max(g[0] + e1 - 1.0 / (2.0 * SQRT2), radius - 0.4733)
    record("lemma-2.3-step-3", "|x - c_R,1| bound", dx, "<=", 0.3039)
    lo = rho[0] - e1 - math.sqrt(radius * radius - 0.25)
    record("lemma-2.3-step-3", "y - c_R,2 lower bound", lo, ">", -0.7404)
    hi = radius / SQRT2 + rho[0] + gap1 + e1
    record("lemma-2.3-step-3", "y - c_R,2 upper bound", hi, "<", 1.5433)
    record("lemma-2.3-step-3", "|u_0| bound", 0.3039 + 1.5433 * math.sin(eta1), "<", 0.3841)
    record("lemma-2.3-step-3", "v_0 lower bound", -0.7404 - 0.3039 * math.sin(eta1), ">", -0.7562)
    record("lemma-2.3-step-3", "v_0 upper bound", 1.5433 + 0.3039 * math.sin(eta1), "<", 1.5591)
    eta2 = claimed_eta[1]
    s2 = 0.5 * (math.cos(eta2) - math.sin(eta2))
    record("lemma-2.3-step-3", "s_2 at eta_2 bound", s2, ">", 0.4480)
    d_u = (0.3841 - 0.0775) + 0.0625 + math.sin(eta2)
    record("lemma-2.3-step-3", "d_u", d_u, "<", 0.4682)
    d_v = max(0.0, 1.5591 - (0.5 + 2.0 * 0.4480))
    record("lemma-2.3-step-3", "d_v", d_v, "<=", 0.1631)
    record("lemma-2.3-step-3", "dist(c_2, Q_U)", math.hypot(0.4682, 0.1631), "<", 0.4958)
    record("lemma-2.3-step-4", "2 R sin(pi/5)", 2.0 * radius * math.sin(PI / 5.0), "<", 0.914)
    return total


def c_pair(r0: float, theta_e: float, corner_total: float) -> float:
    """Step 4: C_pair(r0) = max(e_sm, e_lg) + C_corner(r0)."""
    delta0 = 0.07
    rho_e = delta0 - 2.0 * r0
    ell_min = rho_e - 3.0 * r0
    alpha_e = 2.0 * r0 / ell_min
    e_sm = (2.0 * (1.0 / ell_min - 1.0 / (0.5 - 3.0 * r0)) + r0 / ell_min**2) / (2.0 * c_sm(alpha_e, theta_e))
    e_lg = (2.0 + PI / 4.0 * (2.0 + SQRT2)) * r0 / (2.0 * a_big(alpha_e, theta_e) * ell_min**2)
    corner = 0.5 * (2.0 * rho_e + (PI / 8.0 + 3.0) * r0) * corner_total
    return max(e_sm, e_lg) + corner


# --------------------------------------------------------------------------------------
# Lemma 2.5 (sawtooth, waste floor).
# --------------------------------------------------------------------------------------
C_TAU = 3.0 / (4.0 * SQRT2)
C_D_SAW_EXACT = (1.0 + 1.0 / (4.0 * SQRT2 * 0.003)) / 0.505


def d_parts(k0: float, x_saw: float, c_sob: float, c_d_saw: float) -> tuple[float, float, float]:
    d_tau = 0.05 * (k0 - 0.5) / (C_TAU * x_saw)
    rhs = (2.0 / 3.0) / 0.505 * (k0 - 0.5) / (4.0 * k0)
    d_quad = (-c_d_saw + math.sqrt(c_d_saw**2 + 4.04 * c_sob * rhs)) / (2.02 * c_sob)
    return 0.5, d_tau, d_quad


# --------------------------------------------------------------------------------------
# Section 6 master formulas, evaluated from the rounded Table 2 inputs.
# --------------------------------------------------------------------------------------
X_PAIR, X_T4, X_SAW, X_THETA = 290.0, 338.0, 350.0, 586.0
C_SOB, C_D_SAW, C_FLUX = 42925.0, 119.0, 5100.0
A_Z, C_FL0, Z1_CAP = 454.0, 25300.0, 9600.0
C_FL_PRIME, C_SEC_H = 6.68, 3.35
C_STAR1, C_STAR2, C_ADD = 10520.0, 2.66e6, 0.102


def z_consts(eps: float) -> tuple[float, float, float]:
    b_z = C_SEC_H / eps * C_STAR2
    z53 = 3.0 * (A_Z / 4.0) ** (1.0 / 3.0) * b_z ** (2.0 / 3.0)
    z1 = (C_FL_PRIME + C_SEC_H * C_STAR1) / eps + C_FL0 + Z1_CAP
    z0 = C_SEC_H * C_ADD / eps
    return z53, z1, z0


def eps_p1(w: float, s_star: float) -> float:
    a_star = 0.5 * (s_star + 1.0 - math.sqrt(1.0 - s_star**2))
    return 2.0 * math.cos(PI * (w + a_star)) - 2.0 * PI * a_star


def phi(k_thr: float, d: float, w: float, s_star: float) -> float:
    """Eq. (p1-master)."""
    x_p1 = min(s_star / 0.0005 + X_PAIR, X_T4)
    z53, z1, z0 = z_consts(eps_p1(w, s_star))
    den = (
        x_p1 / SQRT2 * (z53 + z1 / d ** (2.0 / 3.0) + z0 / d ** (5.0 / 3.0))
        + 2.0 * (SQRT2 + 1.0 / s_star) * C_SOB / d ** (2.0 / 3.0)
        + 2.0 / d ** (5.0 / 3.0)
    )
    return ((2.0 * w - w / k_thr) / den) ** 0.375


def bisect_root(f, lo: float, hi: float) -> float:
    """Largest c in [lo, hi] with f(c) <= 0, for f increasing; plain bisection."""
    for _ in range(200):
        mid = 0.5 * (lo + hi)
        if f(mid) <= 0.0:
            lo = mid
        else:
            hi = mid
    return lo


def lower_bound_section(x_pair_calc: float, x_saw_calc: float, x_theta_calc: float) -> None:
    grp = "section-6"
    # Phase I, instantiation 1.
    d16 = 0.00167
    c1 = 2.8e-4
    k_p1 = max(16.0, (d16 / c1) ** (8.0 / 3.0))
    record(grp, "K_P1 (instantiation 1)", k_p1, ">", 116.0)
    e1 = eps_p1(0.32, 0.015)
    record(grp, "eps_P1 at w=0.32", e1, ">", 0.9837)
    z53, z1, z0 = z_consts(0.9837)
    record(grp, "Z_5/3 at eps=0.9837", z53, "<", 6.312e5)
    record(grp, "Z_1 at eps=0.9837", z1, "<", 7.08e4)
    record(grp, "Z_0 at eps=0.9837", z0, "<", 0.348)
    record(grp, "Phi(K_P1, 0.00167) [c_1]", phi(k_p1, d16, 0.32, 0.015), ">", 2.919e-4)
    record(grp, "Phi(K_P1, 0.00167) vs stated c_1", phi(k_p1, d16, 0.32, 0.015), ">", 2.8e-4)
    large_branch = 16.0 * A_Z / (C_SEC_H / e1 * C_STAR2) * 0.75**3 * k_p1 ** (21.0 / 8.0)
    record(grp, "large-D escape branch >= c_1", large_branch, ">=", c1)
    # Small k, 2..15, as the text argues, and by direct minimisation over k.
    _, d_tau2, d_quad2 = d_parts(2.0, X_SAW, C_SOB, C_D_SAW)
    text_min = min(d_tau2 * 2.0 ** (-0.375), d_quad2 * 15.0 ** (-0.375), 0.5 * 15.0 ** (-0.375))
    record(grp, "small-k floor, as the text combines it", text_min, ">", 3.11e-4)
    direct = min(min(d_parts(float(k), X_SAW, C_SOB, C_D_SAW)) * k ** (-0.375) for k in range(2, 16))
    record(grp, "small-k floor, min over k=2..15 of d_all(k) k^(-3/8)", direct, ">", c1)
    # Phase I, instantiation 2 (uses the external theorem s(k^2-1)=k for the floor D >= 2).
    c1def = 7.0e-4
    k_p1_def = max(2.0, (2.0 / c1def) ** (8.0 / 3.0))
    e2 = eps_p1(0.31, 0.015)
    record(grp, "eps_P1 at w=0.31", e2, ">", 1.0371)
    z53b, z1b, z0b = z_consts(1.0371)
    record(grp, "Z_5/3 at eps=1.0371", z53b, "<", 6.094e5)
    record(grp, "Z_1 at eps=1.0371", z1b, "<", 6.89e4)
    record(grp, "Z_0 at eps=1.0371", z0b, "<", 0.330)
    record(grp, "Phi(K_P1, 2) [c_1,def]", phi(k_p1_def, 2.0, 0.31, 0.015), ">", 7.154e-4)
    record(grp, "Phi(K_P1, 2) vs stated 7e-4", phi(k_p1_def, 2.0, 0.31, 0.015), ">", 7.0e-4)
    # Phase II.
    k_big = 50000.0
    delta_bar = k_big ** (-3.0 / 7.0)
    record(grp, "delta_bar = 50000^(-3/7)", delta_bar, "<", 0.00969)
    alpha_k = (k_big - 0.5) / k_big
    c_pos = 0.96 * math.cos(2.0 * PI * (0.09 + 0.5 * delta_bar)) ** 2
    record(grp, "c_pos", c_pos, ">", 0.6575)
    eps2 = 2.0 * math.sin(PI * 0.09) - PI * (0.10 + 1.0 - math.sqrt(1.0 - 0.01))
    record(grp, "eps_P2", eps2, ">", 0.2280)
    c3_const = C_D_SAW + C_FLUX / 0.6575
    record(grp, "C_3", c3_const, "<", 7880.0)
    a_saw = 4.0 * C_TAU * X_SAW / alpha_k
    z53c, z1c, z0c = z_consts(0.2280)
    pref = 2.0 * (1.0 / 0.6575 + 0.25) * a_saw**2
    c53, c1_ii, c0_ii = pref * z53c, pref * z1c, pref * z0c
    record(grp, "C_53", c53, "<", 3.27e12)
    record(grp, "C_1,II", c1_ii, "<", 3.71e11)
    record(grp, "C_0,II", c0_ii, "<", 2.93e6)
    h_k = alpha_k * (2.0 / 3.0) / 0.505

    def p2_lhs(c: float) -> float:
        return (
            c3_const * c
            + c53 * c ** (11.0 / 3.0)
            + c1_ii * c**3 * k_big ** (-0.25)
            + c0_ii * c**2 * k_big ** (-0.625)
        )

    record(grp, "(p2-unsplit) LHS at c=1.3e-4", p2_lhs(1.3e-4), "<", 1.10)
    record(grp, "h_K", h_k, ">", 1.32)
    cap_a = alpha_k * 0.10 / (4.0 * C_TAU * X_SAW)
    record(grp, "Phase II cap alpha_K a_cap / (4 c_tau X_saw)", cap_a, ">", 1.3468e-4)
    record(grp, "Phase II small-k bridge c_1 K^(-3/56)", 2.8e-4 * k_big ** (-3.0 / 56.0), ">", 1.56e-4)
    root2 = bisect_root(lambda c: p2_lhs(c) - h_k, 1e-6, 1e-2)
    record(grp, "(p2-unsplit) root, before the cap", root2, ">", 1.3468e-4, "the cap, not the root, is what binds")
    # Phase III.
    record(grp, "5^(-3/7)", 5.0 ** (-3.0 / 7.0), ">", 0.501)
    record(grp, "5.5 * 6^(-3/7)", 5.5 * 6.0 ** (-3.0 / 7.0), ">", 2.55)
    record(grp, "2 c_tau X_saw L D at the floor", 2.0 * C_TAU * X_SAW * 5.5 * 4.03e-4, ">", 0.82)
    record(grp, "tau>0.05 branch (11/12) 0.05/(c_tau X_saw)", 11.0 / 12.0 * 0.05 / (C_TAU * X_SAW), ">", 2.46e-4)
    rhs3 = 11.0 / 12.0 * (2.0 / 3.0) / 0.505 - C_ADD / 2.55
    record(grp, "(p3-unsplit) RHS", rhs3, ">", 1.17)
    coef3 = C_STAR2 * math.sqrt(24.0 / 11.0 * C_TAU * X_SAW)

    def p3_lhs(c: float) -> float:
        return (C_D_SAW + C_STAR1) * 6.0 ** (-1.0 / 7.0) * c + coef3 * c**2.5

    record(grp, "(p3-unsplit) LHS at c=1.3e-4", p3_lhs(1.3e-4), "<", 1.09)
    record(grp, "(p3-unsplit) root [c_3]", bisect_root(lambda c: p3_lhs(c) - rhs3, 1e-6, 1e-2), ">", 1.405e-4)
    # Half-integers.
    c_half = 6.0e-4
    k_int = math.floor((4.0 * c_half) ** (-5.0 / 3.0))
    record(grp, "K_int", float(k_int), ">=", 23244.0, "manuscript states K_int = 23,244 exactly")
    record(grp, "K_int (upper)", float(k_int), "<=", 23244.0)
    record(grp, "integrality covers k <= K_int: c_half K_int^(3/5)", c_half * k_int**0.6, "<=", 0.25)
    record(grp, "tau cap 0.05/(c_tau X_saw) K_int^(2/5)", 0.05 / (C_TAU * X_SAW) * k_int**0.4, ">=", c_half)
    rhs_h = 0.5 * (2.0 / 3.0) / 0.505 - C_ADD / (0.5 * (k_int + 0.5))
    record(grp, "(half-unsplit) RHS", rhs_h, ">", 0.660)
    coef_h = C_STAR2 * math.sqrt(2.0 * C_TAU * X_SAW)

    def half_lhs(c: float) -> float:
        return (C_D_SAW + C_STAR1) * c * k_int ** (-0.4) + coef_h * c**2.5

    record(grp, "(half-unsplit) LHS at 6e-4", half_lhs(c_half), "<", 0.567)

    def half_gap(c: float) -> float:
        ki = math.floor((4.0 * c) ** (-5.0 / 3.0))
        return (C_D_SAW + C_STAR1) * c * ki ** (-0.4) + coef_h * c**2.5 - (
            0.5 * (2.0 / 3.0) / 0.505 - C_ADD / (0.5 * (ki + 0.5))
        )

    record(grp, "(half-unsplit) root [c_half]", bisect_root(half_gap, 1e-5, 1e-2), ">", 6.40e-4)
    # Corollary A.1 comparisons.
    record(grp, "6e-4 k^(3/5) / (sqrt(k)/28000) at k=1", 6.0e-4 * 28000.0, ">=", 16.8)
    cross = 24.0 * math.log10(0.06285 / 3.5e-4)
    record(grp, "log10 of the k where 3.5e-4 k^(3/8) meets 0.06285 k^(1/3)", cross, "<=", 54.11)
    # Table 2 rows that have closed forms.
    record("table-2", "X_pair = C_pair(0.0005)", x_pair_calc, "<", 290.0)
    record("table-2", "X_saw = C_pair(0.003)", x_saw_calc, "<", 350.0)
    record("table-2", "X_theta", x_theta_calc, "<", 586.0)
    record("table-2", "C_Sob = X_theta^2 / 8 at X_theta = 586", 586.0**2 / 8.0, "<", 42925.0)
    record("table-2", "c_tau", C_TAU, "<", 0.53034)
    record("table-2", "c_D,saw", C_D_SAW_EXACT, "<", 119.0)
    d2 = min(d_parts(2.0, X_SAW, C_SOB, C_D_SAW))
    d16v = min(d_parts(16.0, X_SAW, C_SOB, C_D_SAW))
    record("table-2", "d_all(2)", d2, ">", 4.03e-4)
    record("table-2", "d_all(16)", d16v, ">", 1.67e-3)
    k1 = 16.0 / 5.0
    m1d = 32.0 / (35.0 * PI)
    c_r = 7.0 / 4.0
    bracket = (
        8.0 * c_r * m1d
        + 1.0
        + k1 / PI * m1d
        + (0.5 + 3.0 / (4.0 * PI * PI * SQRT2)) * (1.0 + 2.0 / PI) * 2.0 * k1 / c_r
    )
    record("table-2", "C_flux at X_theta = 586", 1.0 + bracket * 586.0, "<", 5100.0)
    record("table-2", "C_flux at X_theta = 586 (stated value)", 1.0 + bracket * 586.0, "<=", 5090.5 + 0.05)
    e03 = math.exp(0.03)
    c_fl_inv = e03 / 0.999 * X_PAIR
    record("table-2", "A_z", 1.5 / 0.99 * c_fl_inv, "<", 454.0)
    record("table-2", "Z_1,cap", 32.0 * 0.99 / 1.5 * (1.5 / 0.99 * c_fl_inv), "<", 9600.0)
    c_v, l_f, c_h = 1.002, 2.004, 1.002
    d_s = X_PAIR + 2000.0 / 32.0
    d_f = l_f * X_PAIR + 2000.0 * c_v / 32.0
    c_fl0 = e03 / 0.999 * (2000.0 + c_v * d_s) + (e03 / 0.03 + 1.0) * d_f
    record("table-2", "C_fl,0", c_fl0, "<", 25300.0)
    record("table-2", "C_fl'(0.03)", 2.0 * PI * math.exp(0.06) * (1.0 + c_h / 1024.0), "<", 6.68)
    record("table-2", "c_sec,h(0.03)", PI * math.exp(0.06) * c_h, "<", 3.35)
    record("table-2", "C_*,2 from the four stated groups: 7.708 * 586^2", 7.708 * 586.0**2, "<", 2.66e6)
    record("table-2", "four stated groups sum", 1.502 + 3.411 + 1.189 + 1.606, "<=", 7.708 + 1e-12)
    record("table-2", "1.25 C_Sob", 1.25 * C_SOB, "<", 53657.0)
    record("table-2", "C_*,2 Lambda_0^(1/2)", C_STAR2 * math.sqrt(1.0 / 1600.0), ">=", 66500.0)
    record("table-2", "1/pi^2 (enters c_add)", 1.0 / PI**2, "<", 0.1014)


# --------------------------------------------------------------------------------------
# Section 3: closed-form pieces, and sampled evaluations of the displayed bounds.
# --------------------------------------------------------------------------------------
def weier(b: int, delta: float) -> tuple[float, float, float, float]:
    """Lemma 3.3(1): t, c, s, z for width b - delta."""
    t = (1.0 + math.sqrt(1.0 + delta * (2.0 * b - delta))) / (2.0 * b - delta)
    return t, (1.0 - t * t) / (1.0 + t * t), 2.0 * t / (1.0 + t * t), 2.0 * t / (1.0 - t * t)


def zero_level(k: int, delta: float, b: int) -> float | None:
    """Eq. (zero-level); None when a hypothesis of Lemma 3.3(4) fails."""
    if b < 2 or b >= k or b - delta <= 1.0:
        return None
    _, c, s, z = weier(b, delta)
    if z > 1.0 or z * (b - delta) + 1.0 / c > k - b:
        return None
    return 2.0 * k * s + 2.0 * b + 1.0 / (2.0 * z) + 8.0 * z * b + 4.0 + 2.0 / c


def envelope(k: float, delta: float) -> float:
    return max(k**0.375, k ** (6.0 / 11.0) * delta ** (3.0 / 11.0), k**0.6 * delta**0.4)


def geometric(lo: float, hi: float, n: int) -> list[float]:
    return [lo * (hi / lo) ** (i / (n - 1)) for i in range(n)]


def k_grid(lo: int, hi: int, n: int) -> list[int]:
    dense = list(range(lo, min(hi, lo + 400) + 1))
    return sorted({*dense, *(round(v) for v in geometric(float(lo), float(hi), n)), hi})


def chain_constants(t0: float, r: float, z: float, chi_w: float, c_w: float, b_w_fn) -> dict[str, float] | None:
    """Lemma 3.4, eq. (chain-explicit); None when a hypothesis fails."""
    lam = math.sqrt(1.0 + t0 * t0)
    q_c = 1.0 / (lam * (lam + 1.0))
    d0 = 1.0 + z * t0
    rho0 = t0**3 * d0 / (4.0 * z)
    sig = 1.0 - rho0
    r_end = r * (1.0 - r * rho0)
    beta_c = 1.0 + 0.5 * t0 + rho0
    nu_lo = 2.0 - (z * beta_c * t0 + rho0 * t0 + 0.5 * t0 * t0 * d0)
    q0 = q_c * t0 * t0
    hyp = (
        rho0 < min(0.20, 1.0 - r)
        and r_end > 1.2 * z / t0
        and nu_lo > 1.75
        and z * chi_w < 0.55 / q0 - 3.0
        and z * lam < nu_lo / 15.0
    )
    if not hyp:
        return None
    b_w = b_w_fn(r_end)
    nu_hi = 2.0 + z
    w_eta = 1.0 + 0.5 * t0 * d0
    c_dq = 2.0 + (2.0 + t0 * t0) / lam
    phi4 = 3.0 * sig**3 / (1.0 + sig + sig * sig)
    i_p = {p: (r_end ** (1 - p) - 1.0) / (p - 1) for p in (3, 4, 5, 6)}
    s_c = 0.5 + t0
    p_frac = 1.0 - z * lam / nu_lo
    p_lo = p_frac * nu_lo / lam
    p_adv = p_lo - 2.0 * z * t0
    p_hi = (nu_hi + 0.5 * t0 * t0) * d0
    c_p = p_hi / q_c**2
    beta_hi = beta_c * t0
    m0 = 1.55 / (q_c * t0 * t0) + 1.0
    m1 = nu_hi / (q_c * sig * sig * t0 * t0) + 1.0
    mk = nu_hi / (q_c * r_end * r_end * t0 * t0) + 1.0
    l_min = 4.0 * p_adv / (3.0 * d0) * phi4 * (r**-3 - sig**-3) * t0**-3 - 1.0
    e_r = max(z / (r * t0), w_eta + z * beta_c)
    c_blk_t = lam * w_eta / p_frac + e_r * e_r * t0 / (2.0 * p_lo)
    c_blk_z = lam * beta_c / (p_frac * q_c)
    c_sm_t = s_c * d0 * t0 / (2.0 * sig**4 * p_lo)
    c_sm_z = 1.0 / (8.0 * p_lo)
    c_sm_2 = s_c * (1.0 + beta_c * t0) / (q_c * p_lo)
    c_sm_1 = (1.0 + s_c * (d0 / sig**2 + 3.0)) / p_lo
    w_wall = c_w * (m1 + mk + 4.0) + 4.0 * b_w
    w_lcap = chi_w + 1.0
    w_term = rho0 * t0 / 2.0
    w_rcap = chi_w + 1.0 + beta_hi + t0 * (mk + 2.0)
    w_drift = 2.0 * s_c * (1.0 / (q_c * r_end * r_end) - 2.0) * t0**-2
    w_cap = w_lcap * (1.0 + z * w_lcap) + w_rcap * (1.0 + z * w_rcap)
    w_blk0 = m0 * beta_hi + (1.55 + 0.5 * t0 * t0) * w_eta * t0 / z + e_r * e_r * t0 * t0 / (2.0 * z)
    w_blk0_ex = lam * w_eta * t0 + beta_c * z * lam / (q_c * t0) + e_r * e_r * t0 * t0 / (2.0 * z) + w_term
    w_fb = (1.0 + z / 2.0) * (2.0 * chi_w + t0 * m0 + beta_hi + 1.0)
    w_fix = max(w_blk0_ex + w_wall + w_cap, w_fb)
    w_slab = (
        w_blk0
        + w_term
        + w_drift
        + w_wall
        + w_cap
        + (c_blk_t + c_sm_t) * c_p * i_p[3] * t0**-2
        + (c_blk_z + c_sm_z) * c_p * i_p[5] * z * t0**-4
        + c_sm_2 * c_p * i_p[6] * z * z * t0**-5
        + c_sm_1 * c_p * i_p[4] * z * t0**-3
    )
    c_part = (
        (c_blk_t + c_sm_t + s_c * c_dq * d0 / (2.0 * sig**3 * p_lo)) * t0
        + (c_blk_z + c_sm_z) / r * z / t0
        + c_sm_2 / (r * r) * z * z / (t0 * t0)
        + c_sm_1 * z
    )
    return {
        "rho0": rho0,
        "r_end": r_end,
        "l_min": l_min,
        "c_full": w_slab / l_min,
        "c_part": c_part,
        "w_fix": w_fix,
        "w_fb": w_fb,
        "chi_need": ((2.0 + z) / (q_c * r_end * r_end * t0 * t0) + 5.0) * d0,
    }


def one_level_cases() -> None:
    grp = "corollary-3.5"
    worst = {"coef": -1e9, "wfix": -1e9, "chi": -1e9, "rho0": -1e9, "lmin": 1e9, "r_end": 1e9}
    fails = 0
    for t0 in [0.084 * f for f in geometric(1e-6, 1.0, 400)]:
        for alpha in [0.95 + 0.11 * i / 44 for i in range(45)]:
            z = alpha * t0 * t0
            out = chain_constants(t0, 0.54, z, 2.0, 0.5 + t0, lambda r_end, t=t0: 1.0 + 1.0 / (8.0 * r_end * t))
            if out is None:
                fails += 1
                continue
            bound = 2.35 * t0 + 4.21 * z / t0
            worst["coef"] = max(worst["coef"], max(out["c_full"], out["c_part"]) / bound)
            worst["wfix"] = max(worst["wfix"], out["w_fix"] * t0 * t0)
            worst["chi"] = max(worst["chi"], out["chi_need"] * t0 * t0)
            worst["rho0"] = max(worst["rho0"], out["rho0"])
            worst["lmin"] = min(worst["lmin"], out["l_min"] * t0**3)
            worst["r_end"] = min(worst["r_end"], out["r_end"])
    record(grp, "(1) hypothesis failures on the sampled grid (18,000 points)", float(fails), "<=", 0.0, "sampled")
    record(grp, "(1) max(c_full, c_part) / (2.35 T0 + 4.21 z/T0), sampled sup", worst["coef"], "<=", 1.0, "sampled")
    record(grp, "(1) w_fix T0^2, sampled sup", worst["wfix"], "<", 14.0, "sampled")
    record(grp, "(1) chi_need T0^2, sampled sup", worst["chi"], "<", 14.3, "sampled")
    record(grp, "(1) rho_0, sampled sup", worst["rho0"], "<=", 0.02212 + 5e-6, "sampled")
    record(grp, "(1) L_min T0^3, sampled inf", worst["lmin"], ">=", 13.309 - 5e-4, "sampled")
    record(grp, "(1) r_end, sampled inf", worst["r_end"], ">=", 0.53355 - 5e-6, "sampled")
    worst = {"coef": -1e9, "wfix": -1e9, "chi": -1e9, "rho0": -1e9, "lmin": 1e9, "r_end": 1e9}
    fails = 0
    for zw in [6.5e-4 * f for f in geometric(1e-12, 1.0, 2000)]:
        t1 = 1.45 * math.sqrt(zw)
        out = chain_constants(t1, 0.52, zw, 2.0, 0.5 + t1, lambda r_end, t=t1: 1.0 + 1.0 / (8.0 * r_end * t))
        if out is None:
            fails += 1
            continue
        worst["coef"] = max(worst["coef"], max(out["c_full"], out["c_part"]) / math.sqrt(zw))
        worst["wfix"] = max(worst["wfix"], out["w_fix"] * zw)
        worst["chi"] = max(worst["chi"], out["chi_need"] * zw)
        worst["rho0"] = max(worst["rho0"], out["rho0"])
        worst["lmin"] = min(worst["lmin"], out["l_min"] * t1**3)
        worst["r_end"] = min(worst["r_end"], out["r_end"])
    record(grp, "(2) hypothesis failures on the sampled grid (2,000 points)", float(fails), "<=", 0.0, "sampled")
    record(grp, "(2) max(c_full, c_part) / sqrt(z_w), sampled sup", worst["coef"], "<", 5.31, "sampled")
    record(grp, "(2) w_fix z_w, sampled sup", worst["wfix"], "<", 5.32, "sampled")
    record(grp, "(2) chi_need z_w, sampled sup", worst["chi"], "<", 7.20, "sampled")
    record(grp, "(2) T_1 at z_w = 6.5e-4", 1.45 * math.sqrt(6.5e-4), "<=", 0.037)
    record(grp, "(2) rho_0, sampled sup", worst["rho0"], "<=", 0.01945 + 5e-6, "sampled")
    record(grp, "(2) L_min T1^3, sampled inf", worst["lmin"], ">=", 15.485 - 5e-4, "sampled")
    record(grp, "(2) r_end, sampled inf", worst["r_end"], ">=", 0.51474 - 5e-6, "sampled")


def one_level_bound(k: float, delta: float) -> float | None:
    """Theorem 3.7 interval 4 and Table 1 row 7: b = floor(0.11 k^(4/5) delta^(1/5)), T0 = 2.1 (delta/k)^(1/5)."""
    b = math.floor(0.11 * k**0.8 * delta**0.2)
    t0 = 2.1 * (delta / k) ** 0.2
    if b < 2 or t0 > 0.084:
        return None
    _, c, s, z = weier(b, delta)
    chi0 = 14.3 / (t0 * t0)
    if not 0.95 <= z / (t0 * t0) <= 1.06:
        return None
    if 2.0 * chi0 + z * (b - delta) + 1.0 / c > k - b:
        return None
    chi = chi0 + 1.0 / (2.0 * c)
    sliver = (1.0 - delta) * (chi + z * (b - 1)) + 0.5 * z * (1.0 - delta) ** 2
    trap = (2.35 * t0 + 4.21 * z / t0) * (b - 1) + 14.0 / (t0 * t0)
    return 2.0 * k * s + 4.0 * (sliver + trap)


def upper_bound_section() -> None:
    grp = "section-3"
    record(grp, "Thm 3.7 interval 1: 2 * 170^(2/5)", 2.0 * 170.0**0.4, "<", 15.61)
    record(grp, "Table 1 row 1: 2 * 119^(5/8)", 2.0 * 119.0**0.625, "<", 39.66)
    # Theorem 3.7, intervals 2 and 3 (zero-level), sampled.
    for label, k_lo, k_hi, c_sw, claim_a, claim_b in (
        ("interval 2", 171, 10**4, 10.0, 10.85, 13.93),
        ("interval 3", 10**4, 10**7, 35.0, 8.01, 15.71),
    ):
        sup_a = sup_b = -1.0
        bad = 0
        for k in k_grid(k_lo, k_hi, 400):
            thr = c_sw / math.sqrt(k)
            for delta in geometric(1e-12, min(thr, 0.999999), 120):
                v = zero_level(k, delta, math.floor(1.35 * math.sqrt(k)))
                if v is None:
                    bad += 1
                else:
                    sup_a = max(sup_a, v / (k - delta) ** 0.6)
            if thr < 1.0:
                for delta in geometric(thr, 0.999999, 120):
                    v = zero_level(k, delta, math.floor(0.79 * (k * k * delta) ** (1.0 / 3.0)))
                    if v is None:
                        bad += 1
                    else:
                        sup_b = max(sup_b, v / (k - delta) ** 0.6)
        record(grp, f"Thm 3.7 {label}: hypothesis failures on the grid", float(bad), "<=", 0.0, "sampled")
        record(grp, f"Thm 3.7 {label}, small delta: sup ratio to x^(3/5)", sup_a, "<=", claim_a, "sampled")
        record(grp, f"Thm 3.7 {label}, large delta: sup ratio to x^(3/5)", sup_b, "<=", claim_b, "sampled")
        record(grp, f"Thm 3.7 {label}: both below 16", max(sup_a, sup_b), "<", 16.0, "sampled")
    # Interval 4, k >= 10^7.
    sup_a = sup_b = sup_c = -1.0
    bad = 0
    for k in [round(v) for v in geometric(1e7, 1e40, 500)]:
        kf = float(k)
        for delta in geometric(1e-30, 16.0 / math.sqrt(kf), 80):
            v = zero_level(k, delta, math.floor(1.4 * math.sqrt(kf)))
            if v is None:
                bad += 1
            else:
                sup_a = max(sup_a, v / (kf - delta) ** 0.6)
        for delta in geometric(16.0 / math.sqrt(kf), min(16.0 * kf**-0.2, 0.999999), 80):
            v = zero_level(k, delta, math.floor(0.79 * (kf * kf * delta) ** (1.0 / 3.0)))
            if v is None:
                bad += 1
            else:
                sup_b = max(sup_b, v / (kf - delta) ** 0.6)
        if 16.0 * kf**-0.2 < 1.0:
            for delta in geometric(16.0 * kf**-0.2, 0.999999, 80):
                v = one_level_bound(kf, delta)
                if v is None:
                    bad += 1
                else:
                    sup_c = max(sup_c, v / (kf - delta) ** 0.6)
    record(grp, "Thm 3.7 interval 4: hypothesis failures on the grid", float(bad), "<=", 0.0, "sampled")
    record(grp, "Thm 3.7 interval 4, delta <= 16 k^(-1/2): sup ratio", sup_a, "<=", 2.85, "sampled")
    record(grp, "Thm 3.7 interval 4, middle range: sup ratio", sup_b, "<=", 13.23, "sampled")
    record(grp, "Thm 3.7 interval 4, one-level range: sup ratio", sup_c, "<=", 15.815, "sampled")
    # Table 1 row 2 (zero-level, 120 <= k < 10^6) against the three-phase envelope.
    for label, k_lo, k_hi, claim_a, claim_b in (
        ("[120, 5000]", 120, 5000, 28.69, 19.16),
        ("[5000, 10^6]", 5000, 10**6, 39.03, 24.46),
    ):
        sup_a = sup_b = -1.0
        bad = 0
        for k in k_grid(k_lo, k_hi, 400):
            kf = float(k)
            thr = min(4.0 / math.sqrt(kf), 0.5)
            for delta in geometric(1e-12, thr, 150):
                v = zero_level(k, delta, math.floor(1.33 * math.sqrt(kf)))
                if v is None:
                    bad += 1
                else:
                    sup_a = max(sup_a, v / envelope(kf, delta))
            if thr < 0.5:
                for delta in geometric(thr, 0.5, 150):
                    v = zero_level(k, delta, math.floor(0.79 * (kf * kf * delta) ** (1.0 / 3.0)))
                    if v is None:
                        bad += 1
                    else:
                        sup_b = max(sup_b, v / envelope(kf, delta))
        record(grp, f"Table 1 row 2 {label}: hypothesis failures on the grid", float(bad), "<=", 0.0, "sampled")
        record(grp, f"Table 1 row 2 {label}, delta <= 4 k^(-1/2): sup ratio to M", sup_a, "<=", claim_a, "sampled")
        record(grp, f"Table 1 row 2 {label}, delta >= 4 k^(-1/2): sup ratio to M", sup_b, "<=", claim_b, "sampled")
    sup = -1.0
    bad = 0
    for k in k_grid(10**6, 10**7, 300):
        kf = float(k)
        for delta in geometric(kf ** (-3.0 / 7.0), 0.5, 150):
            v = zero_level(k, delta, math.floor(0.79 * (kf * kf * delta) ** (1.0 / 3.0)))
            if v is None:
                bad += 1
            else:
                sup = max(sup, v / envelope(kf, delta))
    record(grp, "Table 1 note, [10^6, 10^7] x [k^(-3/7), 1/2]: failures", float(bad), "<=", 0.0, "sampled")
    record(grp, "Table 1 note, [10^6, 10^7] x [k^(-3/7), 1/2]: sup ratio to M", sup, "<=", 31.27, "sampled")
    # Table 1 row 7 (one-level, k >= 10^7, delta in [2 k^(-1/4), 1/2]).
    sup = -1.0
    bad = 0
    for k in [round(v) for v in geometric(1e7, 1e40, 500)]:
        kf = float(k)
        for delta in geometric(2.0 * kf**-0.25, 0.5, 120):
            v = one_level_bound(kf, delta)
            if v is None:
                bad += 1
            else:
                sup = max(sup, v / (kf**0.6 * delta**0.4))
    record(grp, "Table 1 row 7: hypothesis failures on the grid", float(bad), "<=", 0.0, "sampled")
    record(grp, "Table 1 row 7: sup ratio to k^(3/5) delta^(2/5)", sup, "<=", 29.59, "sampled")
    record(grp, "Table 1 row 7: T0 at k=10^7, delta=1/2", 2.1 * (0.5 / 1e7) ** 0.2, "<=", 0.0729)


def emit(value: dict[str, object]) -> None:
    """One record per line: a list one element per line, an object of objects one key per line."""
    parts = []
    for key, item in value.items():
        head = json.dumps(key) + ": "
        if isinstance(item, list) and item and all(isinstance(e, dict) for e in item):
            body = ",\n".join("  " + json.dumps(e, ensure_ascii=False) for e in item)
            parts.append(f"{head}[\n{body}\n ]")
        elif isinstance(item, dict) and item and all(isinstance(e, dict) for e in item.values()):
            body = ",\n".join(
                f"  {json.dumps(k, ensure_ascii=False)}: {json.dumps(e, ensure_ascii=False)}" for k, e in item.items()
            )
            parts.append(f"{head}{{\n{body}\n }}")
        else:
            parts.append(head + json.dumps(item, ensure_ascii=False))
    sys.stdout.write("{" + ",\n ".join(parts) + "}\n")


def main() -> int:
    corner_total = corner_lock()
    cp1 = c_pair(0.0005, 0.08, corner_total)
    cp2 = c_pair(0.0015, 0.12, corner_total)
    cp3 = c_pair(0.003, 0.22, corner_total)
    grp = "lemma-2.3-step-4"
    record(grp, "C_pair(0.0005), text", cp1, "<", 289.92)
    record(grp, "C_pair(0.0005), Table 2 printed value", cp1, "~", 289.91)
    record(grp, "C_pair(0.0015), text", cp2, "<", 304.50)
    record(grp, "X_t4 = 0.05/0.0015 + C_pair(0.0015), text", 0.05 / 0.0015 + cp2, "<", 337.84)
    record(grp, "X_t4, Table 2 printed value", 0.05 / 0.0015 + cp2, "~", 337.83)
    record(grp, "C_pair(0.003), text", cp3, "<", 349.47)
    record(grp, "C_pair(0.003), Table 2 printed value", cp3, "~", 349.46)
    x_theta = 1.0 / (SQRT2 * 0.003) + cp3
    record(grp, "X_theta, text", x_theta, "<", 585.17)
    record(grp, "X_theta, Table 2 printed value", x_theta, "~", 585.16)
    lower_bound_section(cp1, cp3, x_theta)
    one_level_cases()
    upper_bound_section()
    failed = [r for r in RESULTS if not r["holds"]]
    out = {
        "source": "lixc21/square-packing paper/main.tex at a6a3603ede7bb017d347fc2098c80bb73d2e2c48",
        "arithmetic": "IEEE double (math); grids are samples",
        "checks": len(RESULTS),
        "failed": len(failed),
        "failed_names": [f"{r['group']}: {r['name']}" for r in failed],
        "smallest_relative_margin_among_passing": min(
            (r["relative_margin"] for r in RESULTS if r["holds"] and r["relation"] in ("<", ">")),
            default=None,
        ),
        "results": RESULTS,
    }
    emit(out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
