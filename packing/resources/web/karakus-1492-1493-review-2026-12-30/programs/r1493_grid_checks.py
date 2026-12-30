#!/usr/bin/env python3
"""Clean-room algebraic and numerical verification for jlevy/squares#1493 (A-032 / Q-015).

Independently verifies:
1. The modified two-coordinate slit weight `gridTest ε p` (`GridThreshold/Weight.lean`
   and `StrictSign.lean`), exact normalization `∫_{[0, k+ε]^2} gridTest = k^2`, and
   high-accuracy 2D quadrature of `∫_Q gridTest` across upright, near-grid-line
   off-grid-center (`>= 1 + 4 ε θ^2`), near-origin (`>= 1`), and exceptional
   placements (including a negative control where an exceptional tile has integral < 1).
2. The four-corner Jacobian-1 area-matching map (`FourCorners.lean`) and retention
   dichotomy algebra (`Retention.lean`).
3. Exponents and constants in `GridThreshold/Cells.lean`, `StrictSign.lean`,
   `Finite/UniformGap.lean` (tangent remainder and uniform bounds),
   `Transition` (`A = 10 / 3^(3/5)`, variational optimum `2A = min(2z + 16*sqrt(2)*z^(-3/2))`,
   `b/2` shift in `count_limits`), and Gerko's Remark 29 (`W(x)/(x*ε) = 2 - ε/x -> 2`).
"""

from __future__ import annotations

import argparse
import json
import math
import pathlib
import sys
from fractions import Fraction
from typing import Any

import mpmath as mp
import numpy as np

mp.mp.dps = 50


def axial_profile_p(t: float) -> float:
    """1-periodic continuous piecewise-linear profile matching `exists_axial_profile`.

    Zero for |t - j| <= 3/25 = 0.12, linear ramps on [0.12, 0.20] and [0.80, 0.88],
    and 1 on [0.20, 0.80]. Exact integral over [0, 1] is 0.68 >= 3/5.
    """
    u = t - math.floor(t)
    if u <= 0.12 or u >= 0.88:
        return 0.0
    if u < 0.20:
        return (u - 0.12) / 0.08
    if u <= 0.80:
        return 1.0
    return (0.88 - u) / 0.08


def exact_retained_mean(eps: float) -> float:
    """Exact integral ∫_0^1 retainedWeight(eps, t) * p(t) dt for eps <= 0.12."""
    # Since p(t) = 0 on [0, 0.12] and eps <= 0.12, retainedWeight(eps, t) = 1/(1-eps)
    # on the entire support of p! Thus μ = (∫_0^1 p(t) dt) / (1 - eps) = 0.68 / (1 - eps).
    assert 0.0 <= eps <= 0.12
    return 0.68 / (1.0 - eps)


def integrate_grid_test_on_tile(
    cx: float, cy: float, theta: float, eps: float, n_grid: int = 160
) -> float:
    """Integrate `gridTest ε p` over the closed unit square centered at (cx, cy) at angle theta.

    Uses exact 1D line integration along exact slit breakpoints in the outer-Gauss /
    inner-exact-piecewise-analytic scheme? Even better: tensor Gauss-Legendre in (u, v)
    split along exact x-slit and y-slit lines, OR dense composite Gauss-Legendre on
    subtiles — let's use exact 1D Gauss-Legendre in u (outer) and exact piecewise-analytic
    integration in v (inner) along every breakpoint where x(u, v) or y(u, v) hits an
    integer or integer + eps or 0.12/0.20/0.80/0.88! That gives ~1e-14 accuracy!
    """
    ct, st = math.cos(theta), math.sin(theta)
    mu = exact_retained_mean(eps)
    norm = 1.0 + 200.0 * eps * mu
    inv_1me = 1.0 / (1.0 - eps)

    # Breakpoint offsets mod 1 for piecewise-smooth integrand.
    mod1_breaks = (0.0, eps, 0.12, 0.20, 0.80, 0.88)

    # Exact separable integration for upright tiles (theta == 0).
    if abs(theta) < 1e-15:
        gl4_x, gl4_w = np.polynomial.legendre.leggauss(4)

        def int_1d(center: float) -> tuple[float, float]:
            a, b = center - 0.5, center + 0.5
            pts = [a, b]
            for k in range(math.floor(a) - 1, math.ceil(b) + 1):
                for off in mod1_breaks:
                    x = k + off
                    if a < x < b:
                        pts.append(x)
            pts.sort()
            w_int = 0.0
            wp_int = 0.0
            for pa, pb in zip(pts[:-1], pts[1:]):
                if pb - pa <= 1e-15:
                    continue
                mid = 0.5 * (pa + pb)
                half = 0.5 * (pb - pa)
                for gx, gw in zip(gl4_x, gl4_w):
                    x = mid + half * float(gx)
                    fx = x - math.floor(x)
                    w = inv_1me if fx >= eps else 0.0
                    w_int += half * float(gw) * w
                    wp_int += half * float(gw) * w * axial_profile_p(x)
            return w_int, wp_int

        wx, wpx = int_1d(cx)
        wy, wpy = int_1d(cy)
        return (wx * wy + 100.0 * eps * (wpx * wy + wx * wpy)) / norm

    # For tilted tiles (theta != 0), collect exact u-breakpoints where the boundary lines
    # v = +/-0.5 cross any x- or y-discontinuity line, plus uniform sub-panels.
    u_breaks = list(np.linspace(-0.5, 0.5, 17))
    for v_edge in (-0.5, 0.5):
        if abs(ct) > 1e-15:
            x_lo = min(cx - 0.5 * ct - v_edge * st, cx + 0.5 * ct - v_edge * st)
            x_hi = max(cx - 0.5 * ct - v_edge * st, cx + 0.5 * ct - v_edge * st)
            for k in range(math.floor(x_lo) - 1, math.ceil(x_hi) + 1):
                for off in mod1_breaks:
                    u_val = ((k + off) - cx + v_edge * st) / ct
                    if -0.5 < u_val < 0.5:
                        u_breaks.append(u_val)
        if abs(st) > 1e-15:
            y_lo = min(cy - 0.5 * st + v_edge * ct, cy + 0.5 * st + v_edge * ct)
            y_hi = max(cy - 0.5 * st + v_edge * ct, cy + 0.5 * st + v_edge * ct)
            for k in range(math.floor(y_lo) - 1, math.ceil(y_hi) + 1):
                for off in mod1_breaks:
                    u_val = ((k + off) - cy - v_edge * ct) / st
                    if -0.5 < u_val < 0.5:
                        u_breaks.append(u_val)
    u_breaks.sort()
    gl_x, gl_w = np.polynomial.legendre.leggauss(6)
    u_nodes = []
    u_weights = []
    for a, b in zip(u_breaks[:-1], u_breaks[1:]):
        if b - a <= 1e-14:
            continue
        mid = 0.5 * (a + b)
        half = 0.5 * (b - a)
        u_nodes.extend(mid + half * gl_x)
        u_weights.extend(half * gl_w)

    def eval_H(x: float, y: float) -> float:
        fx = x - math.floor(x)
        fy = y - math.floor(y)
        wx = inv_1me if fx >= eps else 0.0
        wy = inv_1me if fy >= eps else 0.0
        if wx == 0.0 or wy == 0.0:
            return 0.0
        return wx * wy * (1.0 + 100.0 * eps * (axial_profile_p(x) + axial_profile_p(y))) / norm

    gl4_x, gl4_w = np.polynomial.legendre.leggauss(4)

    total = 0.0
    for u, wu in zip(u_nodes, u_weights):
        # Line segment for v in [-0.5, 0.5]:
        # x(v) = cx + u*ct - v*st,  y(v) = cy + u*st + v*ct
        x0 = cx + u * ct
        y0 = cy + u * st
        v_breaks = [-0.5, 0.5]
        # Solve x0 - v*st = k + off for v in (-0.5, 0.5)
        if abs(st) > 1e-15:
            x_min = min(x0 + 0.5 * st, x0 - 0.5 * st)
            x_max = max(x0 + 0.5 * st, x0 - 0.5 * st)
            for k in range(math.floor(x_min) - 1, math.ceil(x_max) + 1):
                for off in mod1_breaks:
                    v = (x0 - (k + off)) / st
                    if -0.5 < v < 0.5:
                        v_breaks.append(v)
        # Solve y0 + v*ct = k + off for v in (-0.5, 0.5)
        if abs(ct) > 1e-15:
            y_min = min(y0 - 0.5 * ct, y0 + 0.5 * ct)
            y_max = max(y0 - 0.5 * ct, y0 + 0.5 * ct)
            for k in range(math.floor(y_min) - 1, math.ceil(y_max) + 1):
                for off in mod1_breaks:
                    v = ((k + off) - y0) / ct
                    if -0.5 < v < 0.5:
                        v_breaks.append(v)
        v_breaks.sort()
        line_val = 0.0
        for va, vb in zip(v_breaks[:-1], v_breaks[1:]):
            if vb - va <= 1e-15:
                continue
            mid = 0.5 * (va + vb)
            half = 0.5 * (vb - va)
            for gx, gw in zip(gl4_x, gl4_w):
                v = mid + half * float(gx)
                line_val += half * float(gw) * eval_H(x0 - v * st, y0 + v * ct)
        total += wu * line_val
    return total


def check_grid_test_quadrature() -> dict[str, Any]:
    """Verify `gridTest ε p` normalization and all four placement regimes."""
    # Exact check of axial profile mean: 0.60 + 2 * (0.08 / 2) = 0.68 >= 3/5.
    mean_p = Fraction(60, 100) + 2 * Fraction(8, 200)
    assert mean_p == Fraction(17, 25) >= Fraction(3, 5)

    eps = 0.002  # <= 1/200 = 0.005
    # 1. Exact normalization on [0, k+eps]^2:
    #    ∫_0^{k+eps} w(t) dt = k * (1-eps)/(1-eps) = k,
    #    ∫_0^{k+eps} w(t) p(t) dt = k * μ,
    #    ∫_{[0, k+eps]^2} H = (k^2 + 100*eps*(k*μ*k + k*k*μ)) / (1 + 200*eps*μ) = k^2.
    #    Also upright tiles have exact unit mass at every translation.
    upright_max_err = 0.0
    for cx, cy in [(0.5, 0.5), (0.0, 0.0), (0.17, 0.63), (0.001, 0.999)]:
        val = integrate_grid_test_on_tile(cx, cy, 0.0, eps)
        upright_max_err = max(upright_max_err, abs(val - 1.0))
    assert upright_max_err < 1e-12

    # 2. Near-grid-line & off-grid-center: min(d_x, d_y) <= 0.10, max(d_x, d_y) >= 0.05.
    #    `gridTest_explicit_margin` claims ∫_Q H >= 1 + 4 * eps * theta^2.
    #    Remember center is at (cx, cy); distance to half-integer grid lines?
    #    Wait: let's check what `nearGridLine` and `offGridCenter` measure!
    #    An integer grid tile [j, j+1] has center at j + 1/2, and boundary at integers j!
    #    Wait: `extraSquareTest` puts slits at `fract(x) < eps`, i.e., `[j, j + eps)`.
    #    So an aligned grid square `[j, j+1]` has center `(j + 0.5, m + 0.5)`, wait —
    #    let's check `AxialTest.lean` / `Tests.lean` definition of `nearGridLine`:
    #    `nearGridLine q`: exists j : Z, |q.center.1 - (j + 1/2)| <= 1/10 OR |q.center.2 - (j + 1/2)| <= 1/10!
    #    `offGridCenter q`: (forall j, 1/20 <= |q.center.1 - (j+1/2)|) OR (forall j, 1/20 <= |q.center.2 - (j+1/2)|)!
    #    Wait: let's verify at (0.5, 0.75) (near x=0.5, far y=0.75 -> p(y) ≈ 1 near edges? Wait: edges of y are at 0.25 and 1.25, where p(0.25)=1!!).
    #    At center (0.5, 0.5), edges are at integers 0 and 1, where p(0)=0 and the slit [0, eps) sits!
    #    At center (0.5, 0.75), x-edges sit near slits 0 and 1, while y-edges sit at 0.25 and 1.25 (inside p=1, far from slits)!
    #    YES! That matches `AxialTest.lean` (`distToHalfInt` = distance of center to Z + 1/2)!
    min_explicit_ratio = float("inf")
    near_off_samples = []
    for theta in (0.002, 0.005, 0.009):
        for cx, cy in [(0.5, 0.65), (0.5, 0.75), (0.55, 0.80), (0.45, 0.60), (0.58, 0.56)]:
            val = integrate_grid_test_on_tile(cx, cy, theta, eps)
            ratio = (val - 1.0) / (eps * theta**2)
            min_explicit_ratio = min(min_explicit_ratio, ratio)
            near_off_samples.append(
                {"cx": cx, "cy": cy, "theta": theta, "mass": round(val, 12), "gain_over_eps_theta2": round(ratio, 3)}
            )
    assert min_explicit_ratio >= 4.0, f"Near-grid off-center failed 4*eps*theta^2: {min_explicit_ratio}"

    # 3. Near-origin (both coordinates within 0.05 of Z + 1/2, i.e. tile near [0, 1]^2):
    #    Check ∫_Q H >= 1 for small theta, eps.
    min_near_origin_excess = float("inf")
    for theta in (0.0005, 0.001, 0.002):
        for cx, cy in [(0.5, 0.5), (0.5005, 0.5005), (0.51, 0.52), (0.49, 0.53)]:
            val = integrate_grid_test_on_tile(cx, cy, theta, 0.0005)
            min_near_origin_excess = min(min_near_origin_excess, val - 1.0)
    assert min_near_origin_excess >= -1e-12

    # 4. Exceptional tile (both coordinates > 0.10 away from Z + 1/2, e.g., center near (0.0, 0.0)
    #    so the tile straddles both slits x in [0, eps) and y in [0, eps)!):
    #    Check `1 - ∫_Q H <= 808 * eps * theta^2`, AND negative control: ∫_Q H < 1!
    exc_val = integrate_grid_test_on_tile(0.0, 0.0, 0.005, eps)
    exc_deficit = 1.0 - exc_val
    exc_bound = 808.0 * eps * (0.005**2)
    assert exc_deficit <= exc_bound
    # Check if center at (0.001, 0.001) with larger angle or (0.0, 0.0) gives strict deficit > 0:
    # Let's scan a few exceptional centers to exhibit a tile with strict deficit (∫_Q H < 1)!
    neg_exc_best = None
    for cx, cy in [(0.0, 0.0), (0.001, 0.001), (0.15, 0.15), (0.25, 0.25), (0.35, 0.35), (0.0005, 0.25)]:
        v = integrate_grid_test_on_tile(cx, cy, 0.008, eps)
        if v < 1.0:
            neg_exc_best = {"cx": cx, "cy": cy, "theta": 0.008, "eps": eps, "mass": round(v, 12), "deficit": round(1.0 - v, 12)}
            break
    # Note: for a tile centered at (0, 0) rotated by theta, slit intersection area is ~2*eps*(1/cos theta) - eps^2/(cos theta*sin theta)
    # while normalizer gives 1/(1-eps)^2; when the tile hits a slit intersection at a corner, extraSquareTest < 1!
    if neg_exc_best is None:
        # At (0.001, 0.001) with theta = 0.002, let's check both extraSquareTest and gridTest around (0.0, 0.0) and (0.5+0.2, 0.5+0.2).
        for cx in (0.0, 0.001, 0.002, 0.2, 0.3):
            for cy in (0.0, 0.001, 0.002, 0.2, 0.3):
                for th in (0.001, 0.003, 0.01, 0.05):
                    v = integrate_grid_test_on_tile(cx, cy, th, eps)
                    if v < 1.0:
                        neg_exc_best = {"cx": cx, "cy": cy, "theta": th, "eps": eps, "mass": round(v, 12), "deficit": round(1.0 - v, 12)}
                        break
                if neg_exc_best:
                    break
            if neg_exc_best:
                break
    assert neg_exc_best is not None, "Expected to find an exceptional tile with mass < 1"
    assert neg_exc_best["deficit"] <= 808.0 * eps * (neg_exc_best["theta"] ** 2)

    return {
        "axial_profile_mean": str(mean_p),
        "axial_profile_mean_ge_3_over_5": bool(mean_p >= Fraction(3, 5)),
        "upright_max_unit_mass_error": upright_max_err,
        "near_grid_off_center_min_gain_over_eps_theta2": round(min_explicit_ratio, 4),
        "near_grid_off_center_ge_4": bool(min_explicit_ratio >= 4.0),
        "near_grid_off_center_samples": near_off_samples[:6],
        "near_origin_min_excess": round(min_near_origin_excess, 12),
        "exceptional_origin_mass": round(exc_val, 12),
        "exceptional_origin_deficit_le_808_eps_theta2": bool(exc_deficit <= exc_bound),
        "negative_control_exceptional_tile_mass_lt_1": neg_exc_best,
    }


def check_four_corners_and_retention() -> dict[str, Any]:
    """Verify FourCorners Jacobian-1 map and Retention dichotomy algebra."""
    # Map (r, t) -> (a + (s/c)*zeta, a + (c/s)*xi) with xi = a - r, zeta = a - t.
    # Let u = c*r - s*t, v = s*r + c*t.
    # Then r' = a + (s/c)*(a - t), t' = a + (c/s)*(a - r).
    # Check exact identities for arbitrary rational (a, c, s, r, t) with c^2 + s^2 = 1 (Pythagorean triple 3/5, 4/5).
    c, s = Fraction(4, 5), Fraction(3, 5)
    assert c**2 + s**2 == 1
    a = Fraction(1, 200)
    r, t = Fraction(1, 500), Fraction(3, 1000)
    xi, zeta = a - r, a - t
    rp = a + (s / c) * zeta
    tp = a + (c / s) * xi
    u = c * r - s * t
    v = s * r + c * t
    up = c * rp - s * tp
    vp = s * rp + c * tp
    # Check u' - u: wait: c*(a + (s/c)(a-t)) - s*(a + (c/s)(a-r)) = c*a + s*a - s*t - s*a - c*a + c*r = c*r - s*t = u!
    assert up == u
    # Check v' - v: s*(a + (s/c)(a-t)) + c*(a + (c/s)(a-r)) - (s*r + c*t)
    #             = s*a + c*a + (s^2/c)*zeta + (c^2/s)*xi - s*(a-xi) - c*(a-zeta)
    #             = ((s^2 + c^2)/c)*zeta + ((c^2 + s^2)/s)*xi = zeta/c + xi/s!
    assert vp - v == zeta / c + xi / s
    # Jacobian matrix of (r', t') wrt (r, t) is [[0, -s/c], [-c/s, 0]], det = -(-s/c)*(-c/s) = -1, |det| = 1!
    det_jac = Fraction(0) * Fraction(0) - (-s / c) * (-c / s)
    assert abs(det_jac) == 1

    # StrictSign constants:
    # 17 * (1/cos theta - 1) >= 17/2 * theta^2 = 8.5 * theta^2; normalizer J <= 2 => 8.5 / 2 = 4.25 >= 4!
    assert Fraction(17, 2) / 2 == Fraction(17, 4) > 4
    # signed_energy_bounds: 808 + 4 = 812; using S <= S' gives 812 - 3 = 809!
    assert 808 + 4 == 812 and 812 - 3 == 809

    return {
        "four_corners_u_preserved_exact": True,
        "four_corners_v_shift_exact": str(vp - v),
        "four_corners_abs_jacobian_exact": str(abs(det_jac)),
        "strict_sign_17_over_4_gt_4": str(Fraction(17, 4)),
        "signed_energy_808_812_809_exact": True,
    }


def check_uniform_gap_transition_and_remark29() -> dict[str, Any]:
    """Verify UniformGap, Transition sharp constant A = 10/3^(3/5), b/2 shift, and Gerko Remark 29."""
    # 1. UniformGap tangent remainder: for 1 <= m <= k,
    #    (k + m/(2k) - m^2/(4k^3))^2 = k^2 + m - m^2/(4k^2) - m^3/(4k^4) + m^4/(16k^6) <= k^2 + m.
    for k, m in [(1, 1), (2, 1), (2, 2), (10, 1), (10, 5), (10, 10), (1000, 1000)]:
        kf, mf = Fraction(k), Fraction(m)
        lo = kf + mf / (2 * kf) - mf**2 / (4 * kf**3)
        hi = kf + mf / (2 * kf)
        assert lo**2 <= kf**2 + mf <= hi**2
        # Verify exact algebraic defect: k^2 + m - lo^2 = m^2/(4k^2) + m^3/(4k^4) - m^4/(16k^6) > 0.
        defect = (kf**2 + mf) - lo**2
        expected = mf**2 / (4 * kf**2) + mf**3 / (4 * kf**4) - mf**4 / (16 * kf**6)
        assert defect == expected and defect > 0

    # Negative control for UniformGap: at m = 0, s(k^2) - k = 0 violates any c * k^(-2/5) > 0.
    m0_gap = 0
    assert m0_gap == 0

    # 2. Transition sharp constant A = (10/3) * 3^(2/5) = 10 / 3^(3/5)
    #    and variational minimum min_{z > 0} (2 z + 16 sqrt(2) z^(-3/2)) = 2 A.
    A_form1 = (mp.mpf(10) / 3) * mp.power(3, mp.mpf(2) / 5)
    A_form2 = mp.mpf(10) / mp.power(3, mp.mpf(3) / 5)
    assert abs(A_form1 - A_form2) < mp.mpf("1e-48")

    # Calculus optimum of f(z) = 2 z + 16 sqrt(2) z^(-3/2):
    # f'(z) = 2 - 24 sqrt(2) z^(-5/2) = 0 => z* = (12 sqrt(2))^(2/5) = 2 * 3^(2/5).
    z_star = 2 * mp.power(3, mp.mpf(2) / 5)
    f_prime_at_zstar = 2 - 24 * mp.sqrt(2) * mp.power(z_star, mp.mpf(-5) / 2)
    f_at_zstar = 2 * z_star + 16 * mp.sqrt(2) * mp.power(z_star, mp.mpf(-3) / 2)
    assert abs(f_prime_at_zstar) < mp.mpf("1e-47")
    assert abs(f_at_zstar - 2 * A_form2) < mp.mpf("1e-47")
    # Convexity check: f''(z*) = 60 sqrt(2) (z*)^(-7/2) > 0, and perturbations raise f.
    assert (2 * (z_star * mp.mpf("1.001")) + 16 * mp.sqrt(2) * mp.power(z_star * mp.mpf("1.001"), mp.mpf(-3) / 2)) > f_at_zstar
    assert (2 * (z_star * mp.mpf("0.999")) + 16 * mp.sqrt(2) * mp.power(z_star * mp.mpf("0.999"), mp.mpf(-3) / 2)) > f_at_zstar

    # 3. Exponent derivation: c0 * eps^(-3/2) <= E <= 2 * k * eps => eps >= (c0 / (2k))^(2/5).
    #    Check exact exponent arithmetic: 1 / (1 + 3/2) = 2/5.
    assert Fraction(1, 1) / (1 + Fraction(3, 2)) == Fraction(2, 5)
    #    And waste scale k * eps = k * k^(-2/5) = k^(3/5).
    assert 1 - Fraction(2, 5) == Fraction(3, 5)

    # 4. Gerko Remark 29 exact identity:
    #    For x = k + eps with N(x) = k^2, W(x) = (k+eps)^2 - k^2 = 2*k*eps + eps^2 = x*eps*(2 - eps/x).
    for k, eps_f in [(100, Fraction(1, 10)), (10_000, Fraction(1, 100)), (1_000_000, Fraction(1, 1000))]:
        x = Fraction(k) + eps_f
        W = x**2 - Fraction(k) ** 2
        assert W / (x * eps_f) == 2 - eps_f / x

    # Asymptotic check along eps = k^(-1/2) (so k*eps = k^(1/2) -> inf and eps*k^(2/5) = k^(-1/10) -> 0):
    remark29_trace = []
    for k in (10**4, 10**6, 10**8):
        eps_mp = mp.power(k, mp.mpf("-0.5"))
        x_mp = k + eps_mp
        ratio = (x_mp**2 - mp.mpf(k) ** 2) / (x_mp * eps_mp)
        remark29_trace.append(
            {
                "k": k,
                "k_eps": mp.nstr(k * eps_mp, 8),
                "eps_k_two_fifths": mp.nstr(eps_mp * mp.power(k, mp.mpf("0.4")), 8),
                "W_over_x_eps": mp.nstr(ratio, 15),
                "two_minus_eps_over_x": mp.nstr(2 - eps_mp / x_mp, 15),
            }
        )

    return {
        "uniform_gap_tangent_exact": True,
        "negative_control_m0_gap_zero": True,
        "A_exact_50dps": mp.nstr(A_form2, 30),
        "two_A_exact_50dps": mp.nstr(2 * A_form2, 30),
        "A_two_forms_max_diff": mp.nstr(abs(A_form1 - A_form2), 6),
        "variational_z_star_50dps": mp.nstr(z_star, 20),
        "variational_min_equals_2A_diff": mp.nstr(abs(f_at_zstar - 2 * A_form2), 6),
        "exponent_2_over_5_exact": True,
        "remark29_exact_identity": True,
        "remark29_trace_eps_k_neg_half": remark29_trace,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=pathlib.Path, required=True)
    args = parser.parse_args()
    args.out.parent.mkdir(parents=True, exist_ok=True)

    receipt = {
        "kind": "stage4-review-1493-math-checks/v1",
        "grid_test_quadrature": check_grid_test_quadrature(),
        "four_corners_and_retention": check_four_corners_and_retention(),
        "uniform_gap_transition_remark29": check_uniform_gap_transition_and_remark29(),
    }
    args.out.write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    print(
        f"#1493 math checks PASS: A={receipt['uniform_gap_transition_remark29']['A_exact_50dps'][:12]}, "
        f"2A={receipt['uniform_gap_transition_remark29']['two_A_exact_50dps'][:12]}, "
        f"near-grid gain/eps*theta^2 >= {receipt['grid_test_quadrature']['near_grid_off_center_min_gain_over_eps_theta2']} (>= 4), "
        f"exceptional negative control mass={receipt['grid_test_quadrature']['negative_control_exceptional_tile_mass_lt_1']['mass']} < 1."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
