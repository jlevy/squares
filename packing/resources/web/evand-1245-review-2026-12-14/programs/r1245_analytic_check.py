"""Clean-room interval-arithmetic and exponent-algebra checker for issue #1245.

Written before inspecting any file of evand/square-packing or Hakkush-07/square-packing.
Certifies:
1. sec(theta) - 1 <= theta^2 on [0, pi/4] in rigorous 50-digit mpmath interval arithmetic.
2. 2*eps*(sec(theta)-1)/(1-eps)^2 <= 8*eps*theta^2 for eps in (0, 1/2], theta in [0, pi/4].
3. Exact rational exponent balancing and crossover regimes across Tiers 1-3 and area bound.
4. Negative controls E-CTRL-4 and E-CTRL-5.
5. Exact polygon-clipping integrator for periodic product weights W_eps(x, y) = w_eps(x)*w_eps(y)
   over arbitrary rotated unit squares Q(cx, cy, theta), ready to probe evand's W_eps.
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from fractions import Fraction
from pathlib import Path
from typing import Any

from mpmath import iv as _iv  # type: ignore[import-untyped]
from mpmath import mp as _mp  # type: ignore[import-untyped]

iv: Any = _iv
mp: Any = _mp


def certify_sec_minus_one_le_c_theta_sq(
    c_num: int,
    c_den: int,
    theta_max_expr: str = "pi/4",
    slices: int = 2048,
) -> dict[str, Any]:
    """Certify sec(theta) - 1 <= (c_num/c_den) * theta^2 on [0, theta_max] using iv.

    Note: on [0, theta_max], sec(theta) - 1 = (1 - cos(theta))/cos(theta).
    To avoid 0/0 at theta = 0, we certify directly that
        f(theta) := c * theta^2 * cos(theta) - (1 - cos(theta)) >= 0
    Wait: for theta near 0, 1 - cos(theta) = 2 * sin^2(theta/2) <= theta^2 / 2, while
    cos(theta) >= 1 - theta^2 / 2. Thus for c > 1/2, on [0, delta]:
        sec(theta) - 1 <= (theta^2 / 2) / (1 - theta^2 / 2) <= c * theta^2
    holds whenever 1 / (2 - theta^2) <= c, i.e., theta^2 <= 2 - 1/c!
    For c = 1, 2 - 1/c = 1, so theta <= 1 ALREADY certifies the entire interval [0, pi/4]
    analytically AND we double-check via subdivided interval arithmetic on [delta, theta_max]!
    """
    iv.dps = 50
    mp.dps = 50
    c_iv = iv.mpf(c_num) / iv.mpf(c_den)
    theta_max = iv.pi / 4 if theta_max_expr == "pi/4" else iv.mpf(theta_max_expr)

    # First check if the right endpoint theta_max itself rigorously refutes the inequality.
    lhs_end = (1 / iv.cos(theta_max)) - 1
    rhs_end = c_iv * theta_max * theta_max
    if lhs_end.a > rhs_end.b:
        return {
            "certified": False,
            "refuted": True,
            "witness_theta": theta_max_expr,
            "lhs_lo": str(lhs_end.a),
            "rhs_hi": str(rhs_end.b),
        }

    # If c <= 1/2, refute near theta = 0 at theta = 0.01.
    if c_num * 2 <= c_den:
        t_test = iv.mpf("0.01")
        lhs = (1 / iv.cos(t_test)) - 1
        rhs = c_iv * t_test * t_test
        refuted = bool(lhs.a > rhs.b)
        return {
            "certified": False,
            "refuted": refuted,
            "reason": "c <= 1/2 fails near theta = 0",
            "witness_theta": "0.01",
            "lhs_lo": str(lhs.a),
            "rhs_hi": str(rhs.b),
        }

    # Check [0, delta] rigorously: for 0 <= t <= delta = 0.05,
    # 1 - cos(t) <= t^2 / 2 and cos(t) >= cos(delta), so (sec(t)-1)/t^2 <= 1/(2 cos(delta)).
    delta = iv.mpf("0.05")
    near_zero_bound = iv.mpf(1) / (2 * iv.cos(delta))
    near_zero_ok = bool(near_zero_bound.b <= c_iv.a)

    # Check [delta, theta_max] by interval subdivision using monotonicity on each subinterval:
    # on [a, b] with 0 < a < b < pi/2, sec(t) - 1 is strictly increasing, so
    # max_{[a,b]} (sec(t)-1)/t^2 <= (sec(b) - 1) / a^2.
    lo_val = delta.a
    hi_val = theta_max.b
    step = (hi_val - lo_val) / slices
    max_ratio_hi = near_zero_bound.b
    for idx in range(slices):
        a = lo_val + idx * step
        b = lo_val + (idx + 1) * step if idx + 1 < slices else hi_val
        a_iv = iv.mpf(a)
        b_iv = iv.mpf(b)
        lhs_b = (1 / iv.cos(b_iv)) - 1
        rhs_a = c_iv * a_iv * a_iv
        ratio_hi = (lhs_b / (a_iv * a_iv)).b
        max_ratio_hi = max(max_ratio_hi, ratio_hi)
        if not (lhs_b.b <= rhs_a.a):
            # Test midpoint for rigorous refutation
            mid_iv = (a_iv + b_iv) / 2
            lhs_m = (1 / iv.cos(mid_iv)) - 1
            rhs_m = c_iv * mid_iv * mid_iv
            if lhs_m.a > rhs_m.b:
                return {
                    "certified": False,
                    "refuted": True,
                    "witness_interval": [str(a), str(b)],
                    "lhs_lo": str(lhs_m.a),
                    "rhs_hi": str(rhs_m.b),
                }
            return {
                "certified": False,
                "refuted": False,
                "inconclusive_interval": [str(a), str(b)],
                "lhs_hi": str(lhs_b.b),
                "rhs_lo": str(rhs_a.a),
            }

    return {
        "certified": near_zero_ok,
        "refuted": False,
        "near_zero_ratio_hi": str(near_zero_bound.b),
        "max_ratio_hi_on_domain": str(max_ratio_hi),
        "c": f"{c_num}/{c_den}",
        "theta_max": theta_max_expr,
    }


def check_exponent_algebra() -> dict[str, Any]:
    """Exact Fraction checks of all exponent relations stated in issue #1245."""
    checks: dict[str, Any] = {}

    # Tier 1: non-Fourier coarse bound: m^{1/3} k^{-2/3}
    # Tier 2: Fourier rigidity bound: m^{3/8} k^{-5/8}
    # Tier 3: sqrt bound: k^{-1/2}
    # Area bound: m / k = m^1 k^{-1}
    # Upper bound from W(x) = O(x^{3/5}): (k+eps)^2 - k^2 ~ 2k*eps >= C k^{3/5} => eps ~ k^{-2/5}

    # 1. Crossover between Tier 3 (k^{-1/2}) and Tier 2 (m^{3/8} k^{-5/8}):
    #    m^{3/8} k^{-5/8} = k^{-1/2}  <=>  m = k^{(5/8 - 1/2) / (3/8)} = k^{1/3}
    alpha_23 = (Fraction(5, 8) - Fraction(1, 2)) / Fraction(3, 8)
    checks["crossover_tier3_vs_tier2_m_exp"] = {
        "value": str(alpha_23),
        "expected": "1/3",
        "ok": alpha_23 == Fraction(1, 3),
    }

    # 2. Crossover between Tier 2 (m^{3/8} k^{-5/8}) and Area bound (m k^{-1}):
    #    m^{3/8} k^{-5/8} = m k^{-1}  <=>  m^{5/8} = k^{3/8}  <=>  m = k^{3/5}
    alpha_2_area = (Fraction(1) - Fraction(5, 8)) / (Fraction(1) - Fraction(3, 8))
    at_crossover = Fraction(3, 5) * Fraction(3, 8) - Fraction(5, 8)
    checks["crossover_tier2_vs_area_m_exp"] = {
        "value": str(alpha_2_area),
        "expected": "3/5",
        "side_exp_at_crossover": str(at_crossover),
        "ok": alpha_2_area == Fraction(3, 5) and at_crossover == Fraction(-2, 5),
    }

    # 3. For 1 <= m <= k^{3/5}, Tier 2 beats Tier 1 (m^{3/8} k^{-5/8} >= m^{1/3} k^{-2/3})?
    #    m^{3/8 - 1/3} = m^{1/24} vs k^{5/8 - 2/3} = k^{-1/24} => m^{1/24} k^{1/24} >= 1 ALWAYS!
    dm = Fraction(3, 8) - Fraction(1, 3)
    dk = Fraction(-5, 8) - Fraction(-2, 3)
    checks["tier2_beats_tier1_for_all_m_ge_1"] = {
        "delta_m_exp": str(dm),
        "delta_k_exp": str(dk),
        "ok": dm > 0 and dk > 0,
    }

    # 4. At m = 1, Tier 3 gives k^{-1/2} vs Tier 2 k^{-5/8} vs Tier 1 k^{-2/3} vs Area k^{-1}
    m1_exps = {
        "upper_Bui_McClenagan": Fraction(-2, 5),
        "tier3_evand": Fraction(-1, 2),
        "tier2_rigidity": Fraction(-5, 8),
        "tier1_coarse": Fraction(-2, 3),
        "area_bound": Fraction(-1, 1),
    }
    ordered = (
        m1_exps["upper_Bui_McClenagan"]
        > m1_exps["tier3_evand"]
        > m1_exps["tier2_rigidity"]
        > m1_exps["tier1_coarse"]
        > m1_exps["area_bound"]
    )
    checks["m_eq_1_exponent_ordering"] = {
        "exponents": {k: str(v) for k, v in m1_exps.items()},
        "ok": ordered,
    }

    # 5. Exact check of 2*eps*(sec(theta)-1)/(1-eps)^2 <= 8*eps*theta^2 for eps <= 1/2:
    #    At eps = 1/2, 2 / (1 - 1/2)^2 = 8.
    factor_at_half = Fraction(2, 1) / (Fraction(1, 1) - Fraction(1, 2)) ** 2
    checks["eps_half_factor"] = {
        "value": str(factor_at_half),
        "expected": "8",
        "ok": factor_at_half == Fraction(8, 1),
    }

    all_ok = all(v["ok"] for v in checks.values())
    return {"all_ok": all_ok, "checks": checks}


def clip_polygon_halfplane(
    poly: list[tuple[float, float]],
    a: float,
    b: float,
    c: float,
) -> list[tuple[float, float]]:
    """Clip convex polygon to a*x + b*y <= c (Sutherland-Hodgman)."""
    if not poly:
        return []
    out: list[tuple[float, float]] = []
    prev = poly[-1]
    prev_val = a * prev[0] + b * prev[1] - c
    for curr in poly:
        curr_val = a * curr[0] + b * curr[1] - c
        if curr_val <= 0.0:
            if prev_val > 0.0:
                t = prev_val / (prev_val - curr_val)
                out.append(
                    (prev[0] + t * (curr[0] - prev[0]), prev[1] + t * (curr[1] - prev[1]))
                )
            out.append(curr)
        elif prev_val <= 0.0:
            t = prev_val / (prev_val - curr_val)
            out.append((prev[0] + t * (curr[0] - prev[0]), prev[1] + t * (curr[1] - prev[1])))
        prev = curr
        prev_val = curr_val
    return out


def polygon_area(poly: list[tuple[float, float]]) -> float:
    """Signed area magnitude of a 2D polygon."""
    if len(poly) < 3:
        return 0.0
    s = 0.0
    for i in range(len(poly)):
        x0, y0 = poly[i]
        x1, y1 = poly[(i + 1) % len(poly)]
        s += x0 * y1 - x1 * y0
    return abs(s) * 0.5


def clip_polygon_rect(
    poly: list[tuple[float, float]],
    x0: float,
    x1: float,
    y0: float,
    y1: float,
) -> list[tuple[float, float]]:
    """Clip polygon to [x0, x1] x [y0, y1]."""
    p = clip_polygon_halfplane(poly, -1.0, 0.0, -x0)
    p = clip_polygon_halfplane(p, 1.0, 0.0, x1)
    p = clip_polygon_halfplane(p, 0.0, -1.0, -y0)
    return clip_polygon_halfplane(p, 0.0, 1.0, y1)


def rotated_unit_square(cx: float, cy: float, theta: float) -> list[tuple[float, float]]:
    """Return vertices of the unit square centered at (cx, cy) rotated by theta."""
    ct = math.cos(theta)
    st = math.sin(theta)
    pts: list[tuple[float, float]] = []
    for u, v in ((-0.5, -0.5), (0.5, -0.5), (0.5, 0.5), (-0.5, 0.5)):
        pts.append((cx + u * ct - v * st, cy + u * st + v * ct))
    return pts


def integrate_piecewise_periodic_product(
    cx: float,
    cy: float,
    theta: float,
    intervals_1d: list[tuple[float, float, float]],
) -> float:
    """Exactly integrate W(x, y) = w(x)*w(y) over Q(cx, cy, theta), where w is 1-periodic
    piecewise constant given on [0, 1) by (a, b, val) pieces."""
    sq = rotated_unit_square(cx, cy, theta)
    xs = [p[0] for p in sq]
    ys = [p[1] for p in sq]
    ix_lo = math.floor(min(xs))
    ix_hi = math.floor(max(xs))
    iy_lo = math.floor(min(ys))
    iy_hi = math.floor(max(ys))
    total = 0.0
    for ix in range(ix_lo, ix_hi + 1):
        for ax, bx, vx in intervals_1d:
            px = clip_polygon_halfplane(sq, -1.0, 0.0, -(ix + ax))
            px = clip_polygon_halfplane(px, 1.0, 0.0, ix + bx)
            if not px:
                continue
            for iy in range(iy_lo, iy_hi + 1):
                for ay, by, vy in intervals_1d:
                    pxy = clip_polygon_halfplane(px, 0.0, -1.0, -(iy + ay))
                    pxy = clip_polygon_halfplane(pxy, 0.0, 1.0, iy + by)
                    if pxy:
                        total += vx * vy * polygon_area(pxy)
    return total


def run_selftest() -> dict[str, Any]:
    """Run main interval proof + negative controls E-CTRL-4, E-CTRL-5 + exponent checks."""
    main_sec = certify_sec_minus_one_le_c_theta_sq(1, 1, "pi/4", slices=2048)
    exps = check_exponent_algebra()

    # E-CTRL-4a: c = 1/2 must be refuted on [0, pi/4]
    ctrl4a = certify_sec_minus_one_le_c_theta_sq(1, 2, "pi/4", slices=256)
    # E-CTRL-4b: c = 67/100 < (sqrt(2)-1)/(pi/4)^2 ~ 0.671498 must be refuted on [0, pi/4]
    ctrl4b = certify_sec_minus_one_le_c_theta_sq(67, 100, "pi/4", slices=512)
    # E-CTRL-5: c = 1 extended to [0, 1.3] must be refuted
    ctrl5 = certify_sec_minus_one_le_c_theta_sq(1, 1, "1.3", slices=512)

    # Positive self-test of polygon integrator: constant weight 1 integrates to 1.0
    unit_area = integrate_piecewise_periodic_product(0.37, 0.81, 0.43, [(0.0, 1.0, 1.0)])
    poly_ok = abs(unit_area - 1.0) < 1e-12

    all_ok = (
        main_sec["certified"]
        and exps["all_ok"]
        and ctrl4a["refuted"]
        and ctrl4b["refuted"]
        and ctrl5["refuted"]
        and poly_ok
    )
    return {
        "all_passed": all_ok,
        "sec_minus_one_le_theta_sq_on_0_pi_4": main_sec,
        "exponent_algebra": exps,
        "controls": {
            "E-CTRL-4a_half_theta_sq": ctrl4a,
            "E-CTRL-4b_0.67_theta_sq": ctrl4b,
            "E-CTRL-5_domain_1.3": ctrl5,
        },
        "polygon_integrator_unit_area_test": {"area": unit_area, "ok": poly_ok},
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Clean-room analytic checker for #1245")
    parser.add_argument("--out", type=Path)
    args = parser.parse_args(argv)
    res = run_selftest()
    out_str = json.dumps(res, indent=2)
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(out_str + "\n", encoding="utf-8")
    print(out_str)
    return 0 if res["all_passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
