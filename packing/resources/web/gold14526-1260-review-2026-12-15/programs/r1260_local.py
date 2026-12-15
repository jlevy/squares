#!/usr/bin/env python3
"""Clean-room exact rational interval & algebraic verifier for Claim B (local isolation).

Written strictly blind BEFORE downloading or inspecting squares28-proof.zip or any producer code.

Provides:
  - Exact rational interval arithmetic (RInterval over fractions.Fraction, zero unverified floats)
  - Exact polynomial root isolation via monotonic sign-change bisection
  - Exact 112-wall and 378-pair feasibility checker for N-square packings
  - Clean-room simultaneous local-isolation checker:
      1) Nonnegativity of all 6N dual multiplier rows
      2) Separating-axis persistence check over the full (r0, tau0) neighbourhood
      3) Exact first-order Jacobian & rigorous quadratic trigonometric remainder bounds
      4) Exact contraction iteration & tail-to-zero induction proof
"""

from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
import math
from typing import Sequence


@dataclass(frozen=True)
class RInterval:
    lo: Fraction
    hi: Fraction

    def __post_init__(self) -> None:
        if self.lo > self.hi:
            raise ValueError(f"Invalid RInterval: {self.lo} > {self.hi}")

    @classmethod
    def exact(cls, val: Fraction | int | str) -> RInterval:
        f = Fraction(val)
        return cls(f, f)

    @property
    def width(self) -> Fraction:
        return self.hi - self.lo

    @property
    def mid(self) -> Fraction:
        return (self.lo + self.hi) / 2

    def __add__(self, other: RInterval | Fraction | int) -> RInterval:
        o = other if isinstance(other, RInterval) else RInterval.exact(other)
        return RInterval(self.lo + o.lo, self.hi + o.hi)

    def __radd__(self, other: Fraction | int) -> RInterval:
        return RInterval.exact(other) + self

    def __sub__(self, other: RInterval | Fraction | int) -> RInterval:
        o = other if isinstance(other, RInterval) else RInterval.exact(other)
        return RInterval(self.lo - o.hi, self.hi - o.lo)

    def __rsub__(self, other: Fraction | int) -> RInterval:
        return RInterval.exact(other) - self

    def __neg__(self) -> RInterval:
        return RInterval(-self.hi, -self.lo)

    def __mul__(self, other: RInterval | Fraction | int) -> RInterval:
        o = other if isinstance(other, RInterval) else RInterval.exact(other)
        prods = (
            self.lo * o.lo,
            self.lo * o.hi,
            self.hi * o.lo,
            self.hi * o.hi,
        )
        return RInterval(min(prods), max(prods))

    def __rmul__(self, other: Fraction | int) -> RInterval:
        return RInterval.exact(other) * self

    def __truediv__(self, other: RInterval | Fraction | int) -> RInterval:
        o = other if isinstance(other, RInterval) else RInterval.exact(other)
        if o.lo <= 0 <= o.hi:
            raise ZeroDivisionError("Interval division across zero")
        return self * RInterval(Fraction(1) / o.hi, Fraction(1) / o.lo)

    def abs(self) -> RInterval:
        if self.lo >= 0:
            return self
        if self.hi <= 0:
            return -self
        return RInterval(Fraction(0), max(-self.lo, self.hi))

    def max_abs(self) -> Fraction:
        return max(abs(self.lo), abs(self.hi))

    def sqr(self) -> RInterval:
        if self.lo >= 0:
            return RInterval(self.lo * self.lo, self.hi * self.hi)
        if self.hi <= 0:
            return RInterval(self.hi * self.hi, self.lo * self.lo)
        m = max(-self.lo, self.hi)
        return RInterval(Fraction(0), m * m)

    def trim(self, denom_bits: int = 220) -> RInterval:
        """Outwardly round endpoints to binary fractions of denominator 2^denom_bits to prevent blow-up."""
        scale = 1 << denom_bits
        lo_n = (self.lo.numerator * scale) // self.lo.denominator
        hi_n = -((-self.hi.numerator * scale) // self.hi.denominator)
        return RInterval(Fraction(lo_n, scale), Fraction(hi_n, scale))


def sqrt_frac_interval(x: Fraction, bits: int = 220) -> RInterval:
    """Exact rational interval enclosing sqrt(x) for x >= 0, verified by squaring."""
    if x < 0:
        raise ValueError("sqrt of negative Fraction")
    if x == 0:
        return RInterval.exact(0)
    # Use integer isqrt on x * 4^bits = x * (2^bits)^2
    scale = 1 << bits
    num = x.numerator * (scale * scale)
    den = x.denominator
    # floor(sqrt(num / den)) = isqrt(num // den)
    q = num // den
    r_lo = math.isqrt(q)
    # Check exactness
    lo = Fraction(r_lo, scale)
    hi = Fraction(r_lo + 1, scale) if lo * lo < x else lo
    assert lo * lo <= x <= hi * hi
    return RInterval(lo, hi)


def sqrt_interval(iv: RInterval, bits: int = 220) -> RInterval:
    if iv.lo < 0:
        raise ValueError("sqrt_interval on negative lower bound")
    a = sqrt_frac_interval(iv.lo, bits=bits)
    b = sqrt_frac_interval(iv.hi, bits=bits)
    return RInterval(a.lo, b.hi)


def eval_poly_exact(coeffs: Sequence[Fraction | int], x: Fraction) -> Fraction:
    """Evaluate sum_k coeffs[k] * x^k (ascending order: coeffs[0] + coeffs[1]*x + ...)."""
    acc = Fraction(0)
    for c in reversed(coeffs):
        acc = acc * x + Fraction(c)
    return acc


def eval_poly_interval(coeffs: Sequence[Fraction | int], iv: RInterval) -> RInterval:
    acc = RInterval.exact(0)
    for c in reversed(coeffs):
        acc = acc * iv + Fraction(c)
    return acc


def poly_deriv(coeffs: Sequence[Fraction | int]) -> list[Fraction]:
    return [Fraction(k) * Fraction(coeffs[k]) for k in range(1, len(coeffs))]


def isolate_unique_root(
    coeffs: Sequence[Fraction | int],
    lo: Fraction,
    hi: Fraction,
    tol: Fraction = Fraction(1, 10**60),
) -> RInterval:
    """Certify existence and uniqueness of a root in (lo, hi) and bisect to width < tol."""
    dcoeffs = poly_deriv(coeffs)
    dp = eval_poly_interval(dcoeffs, RInterval(lo, hi))
    if dp.lo <= 0 <= dp.hi:
        raise ValueError(f"Derivative not strictly monotone on [{lo}, {hi}]: {dp}")
    flo = eval_poly_exact(coeffs, lo)
    fhi = eval_poly_exact(coeffs, hi)
    if flo == 0:
        return RInterval.exact(lo)
    if fhi == 0:
        return RInterval.exact(hi)
    if (flo > 0 and fhi > 0) or (flo < 0 and fhi < 0):
        raise ValueError(f"No sign change on [{lo}, {hi}]")
    a, b = lo, hi
    fa = flo
    while b - a > tol:
        m = (a + b) / 2
        fm = eval_poly_exact(coeffs, m)
        if fm == 0:
            return RInterval.exact(m)
        if (fa < 0 and fm < 0) or (fa > 0 and fm > 0):
            a, fa = m, fm
        else:
            b = m
    return RInterval(a, b)


@dataclass(frozen=True)
class SquarePoseIV:
    x: RInterval
    y: RInterval
    c: RInterval  # cos(theta)
    s: RInterval  # sin(theta)


def verify_packing_feasibility(
    side: RInterval,
    poses: Sequence[SquarePoseIV],
    active_tol: Fraction = Fraction(1, 10**20),
) -> dict[str, object]:
    """Verify exact wall containment (4N tests) and pair non-overlap (N(N-1)/2 tests)."""
    n = len(poses)
    unit_ok = True
    for i, p in enumerate(poses):
        norm2 = p.c.sqr() + p.s.sqr()
        if not (norm2.lo <= 1 <= norm2.hi):
            unit_ok = False

    wall_failures = []
    wall_active = []
    wall_slack_min = None
    for i, p in enumerate(poses):
        h = (p.c.abs() + p.s.abs()) * Fraction(1, 2)
        walls = [
            ("left", p.x - h),
            ("right", side - p.x - h),
            ("bottom", p.y - h),
            ("top", side - p.y - h),
        ]
        for wname, gap in walls:
            if gap.hi < 0:
                wall_failures.append({"sq": i, "wall": wname, "gap_hi": float(gap.hi)})
            elif gap.lo <= active_tol:
                wall_active.append({"sq": i, "wall": wname, "gap_lo": float(gap.lo), "gap_hi": float(gap.hi)})
            else:
                if wall_slack_min is None or gap.lo < wall_slack_min:
                    wall_slack_min = gap.lo

    pair_failures = []
    pair_active = []
    pair_slack_min = None
    for i in range(n):
        pi = poses[i]
        ui = (pi.c, pi.s)
        vi = (-pi.s, pi.c)
        for j in range(i + 1, n):
            pj = poses[j]
            uj = (pj.c, pj.s)
            vj = (-pj.s, pj.c)
            dx = pj.x - pi.x
            dy = pj.y - pi.y
            axes = [
                ("u_i", ui),
                ("v_i", vi),
                ("u_j", uj),
                ("v_j", vj),
            ]
            best_gap = None
            best_axis = None
            for aname, (nx, ny) in axes:
                proj = (dx * nx + dy * ny).abs()
                rad_i = ((ui[0] * nx + ui[1] * ny).abs() + (vi[0] * nx + vi[1] * ny).abs()) * Fraction(1, 2)
                rad_j = ((uj[0] * nx + uj[1] * ny).abs() + (vj[0] * nx + vj[1] * ny).abs()) * Fraction(1, 2)
                gap = proj - rad_i - rad_j
                if best_gap is None or gap.mid > best_gap.mid:
                    best_gap = gap
                    best_axis = aname
            assert best_gap is not None and best_axis is not None
            if best_gap.hi < 0:
                pair_failures.append({"i": i, "j": j, "axis": best_axis, "gap_hi": float(best_gap.hi)})
            elif best_gap.lo <= active_tol:
                pair_active.append({
                    "i": i, "j": j, "axis": best_axis,
                    "gap_lo": float(best_gap.lo), "gap_hi": float(best_gap.hi),
                })
            else:
                if pair_slack_min is None or best_gap.lo < pair_slack_min:
                    pair_slack_min = best_gap.lo

    return {
        "n": n,
        "unit_vectors_ok": unit_ok,
        "wall_tests": 4 * n,
        "wall_failures": wall_failures,
        "wall_active_count": len(wall_active),
        "wall_min_slack": float(wall_slack_min) if wall_slack_min is not None else None,
        "pair_tests": n * (n - 1) // 2,
        "pair_failures": pair_failures,
        "pair_active_count": len(pair_active),
        "pair_min_slack": float(pair_slack_min) if pair_slack_min is not None else None,
        "ok": unit_ok and not wall_failures and not pair_failures,
    }


def sin_cos_perturbation_bounds(tau: Fraction, bits: int = 120) -> tuple[Fraction, Fraction]:
    """For |tan(delta)| <= tau (tau >= 0, delta in (-pi/2, pi/2)):
    Returns exact upper bounds (s_ub, omc_ub) such that:
      |sin(delta)| <= s_ub = tau / sqrt(1 + tau^2) <= tau,
      0 <= 1 - cos(delta) <= omc_ub = 1 - 1/sqrt(1 + tau^2) <= tau^2 / 2.
    """
    if tau < 0:
        raise ValueError("tau must be >= 0")
    if tau == 0:
        return Fraction(0), Fraction(0)
    # Exact rational upper bounds (and tighter via sqrt_frac_interval):
    sq = sqrt_frac_interval(1 + tau * tau, bits=bits)
    # 1 / sqrt(1 + tau^2) >= 1 / sq.hi
    s_ub = tau / sq.lo
    omc_ub = 1 - Fraction(1) / sq.hi
    return s_ub, omc_ub


def check_axis_persistence(
    poses: Sequence[SquarePoseIV],
    active_pairs: Sequence[tuple[int, int, str | Sequence[str]]],
    r0: Fraction,
    tau0: Fraction,
) -> dict[str, object]:
    """For each active pair (i, j, allowed_axes), check whether EVERY OTHER candidate
    separating axis outside allowed_axes has gap strictly < 0 across the ENTIRE
    perturbation box |dx|, |dy| <= r0, |tan(delta)| <= tau0.

    Note: a vertex-edge contact has 1 allowed axis; a parallel edge-edge contact has
    2 parallel allowed axes (e.g. ('u_i', 'u_j') or ('v_i', 'v_j')).
    """
    s_ub, omc_ub = sin_cos_perturbation_bounds(tau0)
    # Perturbed cos(theta + delta) = c*cos(d) - s*sin(d) in c*[1-omc_ub, 1] - s*[-s_ub, s_ub]
    cos_d = RInterval(1 - omc_ub, Fraction(1))
    sin_d = RInterval(-s_ub, s_ub)
    dxy = RInterval(-r0, r0)

    pert: list[SquarePoseIV] = []
    for p in poses:
        pc = p.c * cos_d - p.s * sin_d
        ps = p.s * cos_d + p.c * sin_d
        pert.append(SquarePoseIV(p.x + dxy, p.y + dxy, pc, ps))

    failures = []
    worst_other_gap = None
    for i, j, allowed in active_pairs:
        allowed_set = {allowed} if isinstance(allowed, str) else set(allowed)
        pi = pert[i]
        pj = pert[j]
        ui = (pi.c, pi.s)
        vi = (-pi.s, pi.c)
        uj = (pj.c, pj.s)
        vj = (-pj.s, pj.c)
        dx = pj.x - pi.x
        dy = pj.y - pi.y
        for aname, (nx, ny) in (("u_i", ui), ("v_i", vi), ("u_j", uj), ("v_j", vj)):
            if aname in allowed_set:
                continue
            # Use exact unit-axis property: for axis of i, rad_i = 1/2 identically!
            if aname in ("u_i", "v_i"):
                rad_i = RInterval.exact(Fraction(1, 2))
                rad_j = ((uj[0] * nx + uj[1] * ny).abs() + (vj[0] * nx + vj[1] * ny).abs()) * Fraction(1, 2)
            else:
                rad_j = RInterval.exact(Fraction(1, 2))
                rad_i = ((ui[0] * nx + ui[1] * ny).abs() + (vi[0] * nx + vi[1] * ny).abs()) * Fraction(1, 2)
            proj = (dx * nx + dy * ny).abs()
            gap = proj - rad_i - rad_j
            if worst_other_gap is None or gap.hi > worst_other_gap:
                worst_other_gap = gap.hi
            if gap.hi >= 0:
                failures.append({
                    "i": i, "j": j, "allowed_axes": sorted(allowed_set),
                    "other_axis": aname, "gap_hi": float(gap.hi),
                })

    return {
        "checked_pairs": len(active_pairs),
        "all_other_axes_strictly_negative": len(failures) == 0,
        "worst_other_axis_gap_hi": float(worst_other_gap) if worst_other_gap is not None else None,
        "failures": failures,
    }


@dataclass(frozen=True)
class LinearConstraint:
    """Constraint g(z) = a^T z + rem(z) >= 0 with |rem(z)| (or upper bound rem(z)) <= q_rr*r^2 + q_rt*r*tau + q_tt*tau^2."""
    label: str
    coeffs: tuple[RInterval, ...]  # length 3*N for (dx_0, dy_0, sin_d0, ..., dx_{N-1}, dy_{N-1}, sin_d_{N-1})
    q_rr: Fraction
    q_rt: Fraction
    q_tt: Fraction


def verify_dual_contraction(
    n_squares: int,
    constraints: Sequence[LinearConstraint],
    dual_rows: Sequence[Sequence[Fraction]],
    r0: Fraction,
    tau0: Fraction,
    max_rounds: int = 30,
) -> dict[str, object]:
    """Verify exact nonnegative dual rows prove contraction to 0 on |dx|,|dy| <= r0, |sin(d)| <= s0.

    State variables z = (dx_0, dy_0, s_0, ..., dx_{N-1}, dy_{N-1}, s_{N-1}) where s_i = sin(delta_i).
    Dual row 2*k bounds +z_k <= ..., dual row 2*k+1 bounds -z_k <= ...
    Specifically, for each row idx in 0..6N-1:
      target coordinate k = idx // 2, sign sgn = +1 if idx % 2 == 0 else -1.
      Required: w_m >= 0 for all m, and sum_m w_m * a_{m, k} is strictly negative for +z_k (or positive for -z_k):
        i.e. let c = sum_m w_m * a_m; we need -sgn * c_k > 0!
      Then sgn * z_k <= (1 / (-sgn * c_k)) * ( sum_{l != k} |c_l| * b_l + sum_m w_m * rem_ub_m(r, tau) ).
    """
    dim = 3 * n_squares
    m_cnt = len(constraints)
    if len(dual_rows) != 2 * dim:
        return {"ok": False, "error": f"WRONG_DUAL_ROW_COUNT: got {len(dual_rows)}, expected {2 * dim}"}

    # 1. Check nonnegativity of all multipliers
    for ridx, row in enumerate(dual_rows):
        if len(row) != m_cnt:
            return {"ok": False, "error": f"WRONG_DUAL_COL_COUNT: row {ridx} has {len(row)} != {m_cnt}"}
        for midx, w in enumerate(row):
            if w < 0:
                return {"ok": False, "error": f"NEGATIVE_MULTIPLIER: row={ridx}, col={midx}"}

    # 2. Precompute exact linear cancellation & quadratic coefficient bounds per dual row
    row_specs: list[tuple[int, Fraction, list[Fraction], Fraction, Fraction, Fraction]] = []
    for ridx, row in enumerate(dual_rows):
        k = ridx // 2
        sgn = 1 if (ridx % 2 == 0) else -1
        c_vec = [RInterval.exact(0) for _ in range(dim)]
        q_rr = Fraction(0)
        q_rt = Fraction(0)
        q_tt = Fraction(0)
        for midx, w in enumerate(row):
            if w == 0:
                continue
            con = constraints[midx]
            for l in range(dim):
                if con.coeffs[l].lo != 0 or con.coeffs[l].hi != 0:
                    c_vec[l] = c_vec[l] + con.coeffs[l] * w
            q_rr += w * con.q_rr
            q_rt += w * con.q_rt
            q_tt += w * con.q_tt
        # Need -sgn * c_vec[k] strictly > 0
        diag_iv = (-c_vec[k]) if sgn == 1 else c_vec[k]
        if diag_iv.lo <= 0:
            return {
                "ok": False,
                "error": f"DUAL_DIAGONAL_NOT_POSITIVE: row={ridx}, diag_lo={float(diag_iv.lo)}",
            }
        inv_diag = Fraction(1) / diag_iv.lo
        off_abs = [
            Fraction(0) if l == k else c_vec[l].max_abs() * inv_diag
            for l in range(dim)
        ]
        row_specs.append((k, inv_diag, off_abs, q_rr * inv_diag, q_rt * inv_diag, q_tt * inv_diag))

    # 3. Iterate exact contraction on uniform bounds (r, tau)
    # Note |sin(delta)| <= |tan(delta)| <= tau, and if |sin(delta)| <= s < 1 then
    # |tan(delta)| = s / sqrt(1 - s^2).
    r_cur = r0
    tau_cur = tau0
    s_cur, _ = sin_cos_perturbation_bounds(tau_cur)
    rounds = []
    contracted_to_zero = False
    tail_factor = None

    for rnd in range(1, max_rounds + 1):
        b_vec = [r_cur if (l % 3 != 2) else s_cur for l in range(dim)]
        r_next = Fraction(0)
        s_next = Fraction(0)
        for k, _inv_d, off_abs, qrr, qrt, qtt in row_specs:
            val = sum((off_abs[l] * b_vec[l] for l in range(dim)), Fraction(0))
            val += qrr * r_cur * r_cur + qrt * r_cur * tau_cur + qtt * tau_cur * tau_cur
            if k % 3 != 2:
                if val > r_next:
                    r_next = val
            else:
                if val > s_next:
                    s_next = val
        if s_next >= 1:
            return {"ok": False, "error": f"SIN_BOUND_GE_1: round={rnd}, s_next={float(s_next)}", "rounds": rounds}
        # Convert s_next to exact upper bound on tau_next = s_next / sqrt(1 - s_next^2)
        if s_next == 0:
            tau_next = Fraction(0)
        else:
            sq = sqrt_frac_interval(1 - s_next * s_next, bits=120)
            tau_next = s_next / sq.lo

        ratio_r = (r_next / r_cur) if r_cur > 0 else Fraction(0)
        ratio_t = (tau_next / tau_cur) if tau_cur > 0 else Fraction(0)
        ratio = max(ratio_r, ratio_t)
        rounds.append({
            "round": rnd,
            "r_next": float(r_next),
            "s_next": float(s_next),
            "tau_next": float(tau_next),
            "ratio": float(ratio),
        })
        if ratio < 1:
            # Check rigorous tail-to-zero induction!
            # For any lambda in (0, 1], replacing (r, tau) -> (lambda*r, lambda*tau)
            # scales linear terms by lambda and quadratic terms by lambda^2 <= lambda,
            # and since 1/sqrt(1 - (lambda*s)^2) <= 1/sqrt(1 - s^2),
            # tau_next(lambda) <= lambda * tau_next(1) <= ratio * lambda * tau_cur!
            # Wait: check monotonicity of s_cur(lambda*tau) <= lambda*s_cur(tau)?
            # Careful: sin(atan(lambda*t)) = lambda*t / sqrt(1 + lambda^2 t^2) >= lambda * t / sqrt(1 + t^2)!
            # To make the induction 100% airtight without ANY gap, use the slightly looser
            # linear bound s <= tau in the tail-to-zero test!
            b_lin = [r_cur if (l % 3 != 2) else tau_cur for l in range(dim)]
            r_lin = Fraction(0)
            s_lin = Fraction(0)
            for k, _inv_d, off_abs, qrr, qrt, qtt in row_specs:
                val = sum((off_abs[l] * b_lin[l] for l in range(dim)), Fraction(0))
                val += qrr * r_cur * r_cur + qrt * r_cur * tau_cur + qtt * tau_cur * tau_cur
                if k % 3 != 2:
                    if val > r_lin:
                        r_lin = val
                else:
                    if val > s_lin:
                        s_lin = val
            if s_lin < 1:
                sq_lin = sqrt_frac_interval(1 - s_lin * s_lin, bits=120) if s_lin > 0 else RInterval.exact(1)
                tau_lin = s_lin / sq_lin.lo
                tail_rho = max(
                    (r_lin / r_cur) if r_cur > 0 else Fraction(0),
                    (tau_lin / tau_cur) if tau_cur > 0 else Fraction(0),
                )
                if tail_rho < 1:
                    contracted_to_zero = True
                    tail_factor = float(tail_rho)
                    break
        if r_next >= r_cur and tau_next >= tau_cur:
            return {"ok": False, "error": f"NO_CONTRACTION: round={rnd}", "rounds": rounds}
        r_cur = min(r_cur, r_next)
        tau_cur = min(tau_cur, tau_next)
        s_cur, _ = sin_cos_perturbation_bounds(tau_cur)

    return {
        "ok": contracted_to_zero,
        "rounds_to_tail_cert": len(rounds),
        "tail_contraction_factor": tail_factor,
        "rounds": rounds,
    }
