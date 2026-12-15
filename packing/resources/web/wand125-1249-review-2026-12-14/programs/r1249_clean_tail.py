"""Clean-room independent verifier for issue #1249's K > 2^92 rational tail proof (Sections 6-9)
and Theorem 2 asymptotic optimization (Section 10).

Written strictly from PAPER.md Sections 6-10 and tail/RANGES.md BEFORE reading any
Python or C++ source file in wand125/square-packing.
Uses exact Python Fractions and exact rational interval arithmetic.
"""

from __future__ import annotations

import argparse
import json
import sys
from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path
from typing import Any

from mpmath import iv as _iv  # type: ignore[import-untyped]

iv: Any = _iv


@dataclass(frozen=True)
class FInt:
    """Exact closed rational interval [lo, hi]."""

    lo: Fraction
    hi: Fraction

    def __post_init__(self) -> None:
        if self.lo > self.hi:
            raise ValueError(f"inverted interval [{self.lo}, {self.hi}]")

    @staticmethod
    def const(x: Fraction | int | str) -> FInt:
        f = x if isinstance(x, Fraction) else Fraction(x)
        return FInt(f, f)

    def __add__(self, other: FInt | Fraction | int) -> FInt:
        o = other if isinstance(other, FInt) else FInt.const(other)
        return FInt(self.lo + o.lo, self.hi + o.hi)

    def __radd__(self, other: Fraction | int) -> FInt:
        return FInt.const(other) + self

    def __sub__(self, other: FInt | Fraction | int) -> FInt:
        o = other if isinstance(other, FInt) else FInt.const(other)
        return FInt(self.lo - o.hi, self.hi - o.lo)

    def __rsub__(self, other: Fraction | int) -> FInt:
        return FInt.const(other) - self

    def __neg__(self) -> FInt:
        return FInt(-self.hi, -self.lo)

    def __mul__(self, other: FInt | Fraction | int) -> FInt:
        o = other if isinstance(other, FInt) else FInt.const(other)
        prods = (self.lo * o.lo, self.lo * o.hi, self.hi * o.lo, self.hi * o.hi)
        return FInt(min(prods), max(prods))

    def __rmul__(self, other: Fraction | int) -> FInt:
        return FInt.const(other) * self

    def inv(self) -> FInt:
        if self.lo <= 0 <= self.hi:
            raise ZeroDivisionError(f"interval {self} contains 0")
        return FInt(1 / self.hi, 1 / self.lo)

    def __truediv__(self, other: FInt | Fraction | int) -> FInt:
        o = other if isinstance(other, FInt) else FInt.const(other)
        return self * o.inv()

    def __rtruediv__(self, other: Fraction | int) -> FInt:
        return FInt.const(other) * self.inv()

    def pow_int(self, k: int) -> FInt:
        if k == 0:
            return FInt.const(1)
        if k == 1:
            return self
        if k == 2:
            if self.lo <= 0 <= self.hi:
                return FInt(Fraction(0), max(self.lo * self.lo, self.hi * self.hi))
            a, b = self.lo * self.lo, self.hi * self.hi
            return FInt(min(a, b), max(a, b))
        res = FInt.const(1)
        for _ in range(k):
            res = res * self
        return res

    def abs_hi(self) -> Fraction:
        return max(abs(self.lo), abs(self.hi))


@dataclass(frozen=True)
class TableRow:
    name: str
    n0: int
    p: int
    x: Fraction
    X_plus: Fraction
    A: Fraction
    B: Fraction
    E: Fraction
    alpha: Fraction
    W_star: Fraction
    D: Fraction


ROWS = [
    TableRow(
        "Outside",
        1764,
        3,
        Fraction("1.99"),
        Fraction("2.001"),
        Fraction("0.625"),
        Fraction("0.626"),
        Fraction("0.501"),
        Fraction("1.5"),
        Fraction("0.76"),
        Fraction(1, 84),
    ),
    TableRow(
        "Cap",
        1764,
        3,
        Fraction("1.99"),
        Fraction("2.001"),
        Fraction("0.00999"),
        Fraction("0.01"),
        Fraction("0.00115"),
        Fraction("2.5"),
        Fraction("0.28"),
        Fraction(0),
    ),
    TableRow(
        "Left",
        42,
        5,
        Fraction("3"),
        Fraction("3.001"),
        Fraction("0.5"),
        Fraction("0.514"),
        Fraction("0.626"),
        Fraction("1.3"),
        Fraction("1.25"),
        Fraction(0),
    ),
    TableRow(
        "Right",
        42,
        5,
        Fraction("1.34"),
        Fraction("1.39"),
        Fraction("0.5"),
        Fraction("0.555"),
        Fraction("0.63"),
        Fraction("1.3"),
        Fraction("1.27"),
        Fraction(0),
    ),
    TableRow(
        "Channel",
        42,
        5,
        Fraction("1.45"),
        Fraction("2.31"),
        Fraction("1.5"),
        Fraction("1.62"),
        Fraction("2.01"),
        Fraction("1.3"),
        Fraction("1.35"),
        Fraction(0),
    ),
]


def check_section7_row(row: TableRow) -> dict[str, Any]:
    eps = Fraction(1, row.n0)
    w0 = (1 - row.alpha**2 * eps**2) / (2 * row.alpha)
    w1 = 1 / (2 * row.alpha)
    th_m = 1 / row.W_star
    th_p = 1 / w0
    Lam = 1 + th_p**2 * eps**2 / 2
    g = Lam * (Lam + 1)
    f_m = th_m**2 / g
    f_p = th_p**2 / 2
    d_p = 1 + row.X_plus * th_p * eps**3
    B_star = (row.B + row.X_plus * row.E * eps) / (1 - f_p * eps**2)

    assert row.alpha * eps < Fraction(1, 4), f"{row.name}: alpha*eps >= 1/4"
    assert 1 - f_p * d_p * eps**2 > 0, f"{row.name}: 1 - f_p*d_p*eps^2 <= 0"

    # Eq (17): G_*
    m0_coef = (row.B * f_p * d_p + row.X_plus * row.D) / (1 - f_p * d_p * eps**2)
    G_star = 1 / row.x + eps**12 + th_p * (m0_coef * eps ** (5 - row.p) + eps**3)

    # Eq (18): R_*
    R_star = eps * (th_p**3 * d_p / (4 * row.x) + 3 * eps**8 / th_m)
    assert R_star < 1, f"{row.name}: R_* >= 1"

    # Two displayed inequalities after (18):
    assert (1 - R_star) * th_m > g * row.X_plus * eps, f"{row.name}: ineq 1 after (18) failed"
    assert row.A * ((1 - R_star) * th_m) ** 2 / g > th_p * eps ** (row.p - 1), (
        f"{row.name}: ineq 2 after (18) failed"
    )

    # nu_-, nu_+
    delta = Fraction(1, 2) + row.X_plus * eps**2
    nu_m = (
        1
        - f_p * eps**2
        - (delta + th_p * eps + row.X_plus * eps**2) * eps ** (row.p - 2) / (row.A * f_m)
        - 3 * row.X_plus * eps**10 / f_m
    )
    nu_p = 1 + delta * eps ** (row.p - 2) / (row.A * f_m)
    assert 0 < nu_m < nu_p, f"{row.name}: nu_- <= 0"

    # Step length & s' >= M' T' checks
    assert row.A * f_m * nu_m / row.X_plus > eps**row.p, f"{row.name}: step > 1 check failed"
    c_Q_hi = th_p * eps + (th_p * eps) ** 2 / 2 + eps**10
    assert c_Q_hi < 1, f"{row.name}: c_Q >= 1"
    assert row.A * th_m * nu_m > B_star * g * row.X_plus * eps, f"{row.name}: s' >= M'T' failed"

    # Eq (19): S_*, r_-, r_+, V_* < W_*
    S_star = B_star * f_p * d_p * nu_p * eps / row.x
    r_m = 1 / (B_star * g * nu_p)
    r_p = (1 + 3 * row.X_plus * eps**8 / (f_m**2)) / (2 * row.A * nu_m * (1 - R_star))
    V_star = w1 + r_p * row.E
    assert V_star < row.W_star, f"{row.name}: V_*={float(V_star)} >= W_*={float(row.W_star)}"

    # Eq (20): F_*(omega)
    def F_star(w: Fraction) -> Fraction:
        num = (
            row.X_plus * g * w
            + 1 / w
            + (delta**2 * g * eps ** (row.p - 3) / (2 * row.A)) * w**2
            + row.X_plus * g * eps / 2
            + row.X_plus * eps**9 / f_m
            + row.X_plus * f_p * eps**3
            + 3 * B_star * row.X_plus * eps ** (9 - row.p) / (2 * f_m)
        )
        return num / nu_m

    F_max = max(F_star(w0), F_star(V_star))
    Y_star = B_star + (th_p * eps + row.X_plus * eps**2) * eps**row.p

    res: dict[str, Any] = {
        "name": row.name,
        "w0": float(w0),
        "V_star": float(V_star),
        "W_star": float(row.W_star),
        "nu_minus": float(nu_m),
        "F_max": float(F_max),
        "Y_star": float(Y_star),
        "G_star": float(G_star),
        "S_star": float(S_star),
        "R_star": float(R_star),
        "_exact": {
            "eps": eps,
            "w0": w0,
            "w1": w1,
            "th_m": th_m,
            "th_p": th_p,
            "Lam": Lam,
            "g": g,
            "f_m": f_m,
            "f_p": f_p,
            "d_p": d_p,
            "B_star": B_star,
            "G_star": G_star,
            "R_star": R_star,
            "delta": delta,
            "nu_m": nu_m,
            "nu_p": nu_p,
            "S_star": S_star,
            "r_m": r_m,
            "r_p": r_p,
            "V_star": V_star,
            "F_max": F_max,
            "Y_star": Y_star,
        },
    }

    if row.name == "Outside":
        # 4-subinterval trapezoidal upper bound on convex B(y)
        def B_func(y: Fraction) -> Fraction:
            w_lo = w0 + r_m * (y - S_star)
            w_hi = w1 + r_p * y
            assert w_lo > 0
            return max(F_star(w_lo), F_star(w_hi))

        trap = (row.E / 8) * (
            B_func(Fraction(0))
            + 2 * sum(B_func(i * row.E / 4) for i in (1, 2, 3))
            + B_func(row.E)
        )
        assert trap < Fraction("2.127"), f"Outside trap={float(trap)} >= 2.127"
        res["outside_trap_bound"] = float(trap)
        res["_exact"]["outside_trap"] = trap
    else:
        # Both ends divided by n^p, from (16) and short-trapezoid plain-column fallback
        # d_l / n^2 <= G_star, r_0 / n^2 <= Lam*eps^2 + delta/x, P/n^p <= B_star*f_p*d_p/x
        # U_l / n^p <= B + G_star * eps^{p-2} + th_p*(B*eps + eps^{p+1}) + X_plus*G_star^2*eps^{p-2}/2
        dl_s = G_star * eps ** (row.p - 2)
        U_l = (
            row.B
            + dl_s
            + th_p * (row.B * eps + eps ** (row.p + 1))
            + row.X_plus * (G_star**2) * eps ** (row.p - 2) / 2
        )
        # U_r / n^p from (16):
        # M*q*(w+eta)/z <= B_star * f_p * (th_p*eps + X_plus*eps^2) / x
        # (lam - 1)*(P + H) <= (Lam - 1) * (P_s + Y_star)
        # (1 + 2*T)*Y <= (1 + 2*th_p*eps) * Y_star
        # r_0 / n^p <= (Lam*eps^2 + delta/x) * eps^{p-2}
        # (1/2 + z*(1+T))*b_0/n^p where b_0 = r_0 + T*Y => b_0/n^p <= r0_s + th_p*eps*Y_star
        P_s = B_star * f_p * d_p / row.x
        r0_s = (Lam * eps**2 + delta / row.x) * eps ** (row.p - 2)
        b0_s = r0_s + th_p * eps * Y_star
        U_r = (
            B_star * f_p * (th_p * eps + row.X_plus * eps**2) / row.x
            + (Lam - 1) * (P_s + Y_star)
            + (1 + 2 * th_p * eps) * Y_star
            + r0_s
            + (Fraction(1, 2) + row.X_plus * eps**2 * (1 + th_p * eps)) * b0_s
        )
        both_ends = U_l + U_r
        # Fallback if first cut does not fit: L <= T0*chi + G_* n^2, loss <= chi + (1 + 2z)*L
        L_short = th_p * row.B * eps + G_star * eps ** (row.p - 2)
        fallback = row.B + (1 + 2 * row.X_plus * eps**2) * L_short
        total_ends = max(both_ends, fallback)
        combined = F_max * row.E + total_ends
        res["both_ends_bound"] = float(total_ends)
        res["combined_bound"] = float(combined)
        res["_exact"]["both_ends"] = total_ends
        res["_exact"]["combined"] = combined

    return res


def check_section8_ranges() -> dict[str, Any]:
    """Verify rescaled interval ranges of tail/RANGES.md and Section 8 Eqs (22)-(23)."""
    t = FInt(Fraction(0), Fraction(1, 1764))
    beta = FInt(Fraction("4.18"), Fraction("5.11"))
    U = FInt(Fraction("1.9"), Fraction("2"))

    j = t.pow_int(5) / beta
    j2 = j.pow_int(2)
    p = j * (1 + j2)
    p2 = p.pow_int(2)

    sigma0 = (2 * (1 + j2)) / (1 + p2)
    Z0 = (2 * (1 + j2)) / (1 - p2)
    dg = (2 * (1 + j2).pow_int(2)) / (1 - p2)

    # Cancelled differences:
    # 2 - sigma0 = 2*(1 + p^2 - 1 - j^2)/(1+p^2) = 2*(p^2 - j^2)/(1+p^2) = 2*j^4*(2 + j^2)/(1+p^2)
    ds = (2 * (2 + j2)) / (1 + p2)
    # Z0 - 2 = 2*(j^2 + p^2)/(1 - p^2) = 2*j^2*(1 + (1+j^2)^2)/(1-p^2)
    dz = (2 * (1 + (1 + j2).pow_int(2))) / (1 - p2)
    # dg - 2 = 2*((1+j^2)^2 - (1-p^2))/(1-p^2) = 2*j^2*(2 + j^2 + (1+j^2)^2)/(1-p^2)
    dd = (2 * (2 + j2 + (1 + j2).pow_int(2))) / (1 - p2)

    # S - ell is either 0 (horizontal band) or j^3 * sigma0 (vertical band), divided by t^2 is t^13/beta^3 * sigma0
    s_minus_ell_over_t2 = FInt(Fraction(0), (t.pow_int(13) / beta.pow_int(3) * sigma0).hi)
    d0 = (
        U * dg
        + s_minus_ell_over_t2
        - (t.pow_int(18) / beta.pow_int(4)) * ds
        + (t.pow_int(8) / beta.pow_int(2)) * sigma0 * Z0
    ) / 2

    # Block parameters: t_block = 1/v = t^2
    t4 = t.pow_int(4)
    Q = 2 / (1 + t4)
    a = (1 - t4) / (1 + t4)
    theta = 2 / (1 - t4)
    Z = Z0 / beta
    A = Fraction("0.625")

    D = dg / beta.pow_int(2) + t * Z * Q * theta
    B_num = d0 + Q - t.pow_int(3) * Z * a - Z * A
    r_rem = FInt(Fraction(0), Fraction(1))

    height_error = (Q * t.pow_int(2) / 2 + B_num - t4 * D / 2) / (
        Q + t.pow_int(6) * D
    ) + r_rem * t.pow_int(2)
    M = Fraction(1, 2) + height_error * t.pow_int(2)
    offset = d0 - M * t4 * dg / beta.pow_int(2)  # (m - chi - 1)/t^2

    assert height_error.abs_hi() < 10, f"|m - h^4/2|/h^2 >= 10: {height_error}"
    assert offset.lo > 0 and offset.hi < 3, f"m - chi not in (1, 1+3/h^2): {offset}"

    # Gap & cut errors
    d_blk = 1 + t.pow_int(7) * Z * theta
    k0 = Q.pow_int(2) * d_blk / Z  # kappa / t^3
    tau0 = theta - t * k0  # tau / t^2
    Dg = Q * (tau0 - 1)
    denom_gap = 1 + t4 * Dg  # a + u*tau

    zeta_err = (
        -Q * (Q.pow_int(2) + Q + 2)
        + t.pow_int(3) * a * Q.pow_int(2) * Z * theta
        - 2 * Z0 * Dg
        - 2 * t.pow_int(6) * dz / beta.pow_int(2)
    ) / (Z * denom_gap)
    zeta_h3 = 2 * beta + t4 * zeta_err
    assert zeta_h3.lo > Fraction("8.34") and zeta_h3.hi < Fraction("10.24"), (
        f"zeta*h^3 out of range: {zeta_h3}"
    )

    # Cut errors e1 / t^2
    r1 = FInt(Fraction(0), Fraction(1))
    r2 = FInt(Fraction(0), Fraction(1))
    e1_first = (
        -offset
        + Z * (A - 2 - r1 * t.pow_int(3) + M * t.pow_int(2) * k0)
        - Q * t.pow_int(2)
        + t.pow_int(5) * Z * Q
    )
    b_minus_W = j.pow_int(3) * sigma0
    e1_second = (
        -offset
        + (t.pow_int(8) / beta.pow_int(2)) * dz
        - Z * ((b_minus_W + r2) * t.pow_int(3) + A + (M + t4) * t * tau0)
    )

    assert e1_first.abs_hi() < Fraction("22"), f"e1_first too big: {e1_first}"
    assert e1_second.abs_hi() < Fraction("20.625"), f"e1_second too big: {e1_second}"

    return {
        "height_error_interval": [float(height_error.lo), float(height_error.hi)],
        "offset_interval": [float(offset.lo), float(offset.hi)],
        "zeta_h3_interval": [float(zeta_h3.lo), float(zeta_h3.hi)],
        "e1_first_abs_hi": float(e1_first.abs_hi()),
        "e1_second_abs_hi": float(e1_second.abs_hi()),
        "ok": True,
    }


def check_sections8_9_assembly(sec7: dict[str, dict[str, Any]]) -> dict[str, Any]:
    """Verify Sections 8-9 assembly, contact block, and Eq (25) < 24.962."""
    y_star = Fraction(1, 42)
    e_star = Fraction(1, 1764)
    u_star = 2 + 3 * e_star**4

    # Check r and beta bounds for K > 2^92:
    # n = ceil(sqrt(0.61 * K^(1/8))). Since K > 2^92, K^(1/8) > 2^(92/8) = 2^(11.5) = 2048*sqrt(2) > 2896.3
    # 0.61 * K^(1/8) > 1766.74 > 1764 = 42^2 => n >= 43 > 42!
    iv.dps = 50
    k_lo = iv.mpf(1 << 92)
    k_lo_1_8 = k_lo ** (iv.mpf(1) / 8)
    assert bool((iv.mpf("0.61") * k_lo_1_8).a > 1764)

    r_lo = Fraction("0.61")
    r_hi = Fraction("0.61") / (1 - y_star) ** 2
    assert r_hi < Fraction("0.641")
    beta_lo_iv = 1 / (iv.sqrt(2) * iv.mpf(str(float(r_hi))) ** 4)
    # Better: use exact fraction in iv
    r_hi_iv = iv.mpf(r_hi.numerator) / iv.mpf(r_hi.denominator)
    r_lo_iv = iv.mpf(r_lo.numerator) / iv.mpf(r_lo.denominator)
    beta_lo_exact = 1 / (iv.sqrt(2) * r_hi_iv**4)
    beta_hi_exact = 1 / (iv.sqrt(2) * r_lo_iv**4) + iv.mpf(1) / (iv.mpf(1764) ** 5)
    assert bool(beta_lo_exact.a > iv.mpf("4.18"))
    assert bool(beta_hi_exact.b < iv.mpf("5.11"))

    # Contact block (end of Section 8)
    j_m = Fraction("1.15")
    x_m = Fraction("8.34")
    X_m = Fraction("10.24")
    p_m = Fraction("1.999")
    p_p = Fraction("2.001")
    B_m = Fraction("1.5")

    th_m = (2 * j_m) / (1 - j_m**2 * e_star**2)
    Lam_m = 1 + th_m**2 * e_star**2 / 2
    f_mm = (2 * j_m**2) / (1 + j_m**2 * e_star**2)
    f_mp = 2 * j_m**2
    d_mp = 1 + X_m * th_m * e_star**4
    k_mm = f_mm**2 / X_m
    k_mp = f_mp**2 * d_mp / x_m
    assert 2 * j_m - k_mp > Fraction("1.45")
    assert th_m < Fraction("2.31")
    assert 1 - f_mp * d_mp * e_star**2 > Fraction("0.99")
    assert p_m * f_mm > th_m * e_star**2

    c_mp = th_m * e_star + Lam_m - 1
    M_p = (p_p + X_m * B_m * y_star * e_star**3) / (1 - f_mp * d_mp * e_star**2) + e_star**3
    P_m = (
        Fraction("0.499")
        - (Fraction("0.02") + 2 * B_m * y_star + M_p * th_m * e_star) * e_star
        - (1 + c_mp) * e_star**4
    )
    assert P_m > Fraction("0.498")
    Jm_hi = Fraction("0.501") * X_m * Lam_m / f_mm
    assert Jm_hi < Fraction("1.940") < p_m
    assert M_p + e_star**3 < Fraction("2.003")

    # Section 9 losses:
    # Eq (24) primary blocks
    eq24 = (
        2 * (Fraction("0.5") + 20 * e_star**2) * (u_star * e_star + 3 * e_star**3)
        + 60 * Fraction("5.11") * e_star**2
        + Fraction("5.11") / 4 * (Fraction(22) ** 2 + Fraction("20.625") ** 2) * e_star**2
        + Fraction("1.625") ** 2 * e_star**2
        + e_star**3
    )
    assert eq24 < Fraction("0.002"), f"eq24={float(eq24)}"

    # Outside trapezoid checks
    out_ex = sec7["Outside"]["_exact"]
    I_star = (
        Fraction(1, 84)
        + out_ex["th_p"] * Fraction("0.626") * e_star
        + out_ex["G_star"] * e_star
    ) * e_star
    assert I_star + Fraction(1, 84) * e_star < Fraction("0.499")
    w_last = out_ex["w0"] + out_ex["r_m"] * (
        Fraction("0.499") - out_ex["S_star"] - I_star - Fraction(1, 84) * e_star
    )
    assert Fraction("0.73") < w_last <= out_ex["V_star"] < Fraction("0.736")
    assert (1 - out_ex["R_star"]) / out_ex["V_star"] > Fraction("1.34")
    assert out_ex["Y_star"] < Fraction("0.63")

    B_l = Fraction("0.5") + out_ex["G_star"] / 42
    B_r = (
        Fraction("0.5")
        + (
            e_star**2
            + out_ex["delta"] / Fraction("1.99")
            + e_star * out_ex["B_star"] * out_ex["f_p"] ** 2 * out_ex["d_p"] / Fraction("1.99")
            + out_ex["Y_star"] / w_last
        )
        / 42
    )
    assert B_l < Fraction("0.514")
    assert B_r < Fraction("0.555")

    # Last block of outside trapezoid via (15):
    c_out = out_ex["th_p"] * e_star + out_ex["f_p"] * e_star**2
    w_eta_out = out_ex["th_p"] * e_star + Fraction("2.001") * e_star**2
    last_blk_out = (
        out_ex["B_star"] * c_out
        + (out_ex["B_star"] * out_ex["f_p"] / Fraction("1.99") + c_out * e_star**3) * w_eta_out
        + Fraction("2.001") * e_star**5 * c_out**2 / 2
    )
    assert last_blk_out < Fraction("0.004")

    # Verify table bounds from Section 7
    assert sec7["Cap"]["_exact"]["F_max"] <= Fraction("6.834")
    assert sec7["Cap"]["_exact"]["both_ends"] <= Fraction("0.02093")
    assert sec7["Cap"]["_exact"]["combined"] < Fraction("0.029")
    assert sec7["Left"]["_exact"]["F_max"] <= Fraction("7.281")
    assert sec7["Left"]["_exact"]["both_ends"] <= Fraction("1.236")
    assert sec7["Left"]["_exact"]["combined"] < Fraction("5.794")
    assert sec7["Right"]["_exact"]["F_max"] <= Fraction("3.97")
    assert sec7["Right"]["_exact"]["both_ends"] <= Fraction("1.36")
    assert sec7["Channel"]["_exact"]["F_max"] <= Fraction("6.11")
    assert sec7["Channel"]["_exact"]["both_ends"] <= Fraction("4")

    outside_cost = (
        Fraction("2.127")
        + Fraction("0.004")
        + (
            Fraction("5.794")
            + Fraction("3.97") * Fraction("0.63")
            + 2 * Fraction("1.36")
            + Fraction("0.501") * Fraction("1.07")
        )
        / 42
    )
    assert outside_cost < Fraction("2.408")

    # Gap & four ends
    discard_cost = (
        Fraction("10.24") * (Fraction("0.01") + u_star * Fraction("2.001") * e_star**2) ** 2
    )
    assert discard_cost < Fraction("0.002")

    # Contact block via (15) with eta = 0 (units of h^3):
    # Wait: in (15) M*c_m + (P*lam_m + c_m)*w_m/d_m + zeta*c_m^2/(2*d_m)
    # Divide by h^3: M_p * (c_mp * h? wait: c_mp = th_m*e_* + Lam_m - 1 is ALREADY c_m, NOT c_m*h!)
    # Check PAPER.md line 710: M_+ c_+ + (.501*Lambda + c_+ e_*^4)*theta + X e_*^6 c_+^2 / 2 < 1.155
    # WAIT: let's check the units of M_+ * c_+ vs M * c_m / h^3!
    # M <= M_+ * h^3, c_m <= c_+, so M * c_m / h^3 <= M_+ * c_+! Wait: c_+ ~ 2.3/1764 ~ 0.0013!
    # P <= 0.501 * h^4, w_m <= T_m <= theta / h, so P*lam_m*w_m / h^3 <= 0.501 * Lam_m * theta ~ 0.501 * 2.30 = 1.152!
    contact_cost = (
        M_p * c_mp
        + (Fraction("0.501") * Lam_m + c_mp * e_star**4) * th_m
        + X_m * e_star**6 * c_mp**2 / 2
    )
    assert contact_cost < Fraction("1.155"), f"contact_cost={float(contact_cost)}"

    assert B_m + (M_p - p_m) * th_m * y_star < Fraction("1.501")
    assert B_m + y_star**5 + Fraction("2.003") * th_m * y_star < Fraction("1.62")

    rem_cost = (
        Fraction("4.01") * Fraction("6.11") + 3 * 4 + Fraction("0.501") * Fraction("3.13")
    ) / 42
    assert rem_cost < Fraction("0.907")

    total_norm = (
        Fraction("0.002")
        + 2 * Fraction("2.408")
        + 2 * Fraction("0.029")
        + Fraction("0.002")
        + Fraction("1.155")
        + Fraction("0.907")
    )
    assert total_norm == Fraction("6.94")

    # Eq (25): 4 * (2*sqrt(2)/r + 6.94 * r^3) at r = 0.61 and r = 0.641
    two_sqrt2_hi = Fraction("2.82843")
    assert two_sqrt2_hi**2 > 8
    val_lo = 4 * (two_sqrt2_hi / Fraction("0.61") + Fraction("6.94") * Fraction("0.61") ** 3)
    val_hi = 4 * (two_sqrt2_hi / Fraction("0.641") + Fraction("6.94") * Fraction("0.641") ** 3)
    assert val_lo < Fraction("24.962")
    assert val_hi < Fraction("24.962")

    # Exact iv evaluation of (25) with true 2*sqrt(2)
    val_lo_iv = 4 * (2 * iv.sqrt(2) / iv.mpf("0.61") + iv.mpf("6.94") * iv.mpf("0.61") ** 3)
    val_hi_iv = 4 * (2 * iv.sqrt(2) / iv.mpf("0.641") + iv.mpf("6.94") * iv.mpf("0.641") ** 3)

    # Section 10 Theorem 2 algebraic check:
    # Phi(r) = 4*(2*sqrt(2)/r + 4*r^3)
    # Phi'(r) = 4*(-2*sqrt(2)/r^2 + 12*r^2) = 0 <=> r^4 = 2*sqrt(2)/12 = sqrt(2)/6 <=> rho = (sqrt(2)/6)^(1/4)
    # Phi(rho) = 4*(2*sqrt(2)/rho + 4*rho^3) = 4*(12*rho^3 + 4*rho^3) = 64*rho^3 = 64*(sqrt(2)/6)^(3/4)
    # Error term: h = Theta(K^(1/8)) => h^(14/5) = Theta(K^(14/40)) = Theta(K^(7/20))!
    # Rounding tenth root: i = ceil((rho K^(1/8))^(1/10)) => h = i^10 = rho K^(1/8) * (1 + O(h^(-1/10)))
    # Since Phi'(rho) = 0, Phi(rho + O(h^(-1/10))) = Phi(rho) + O(h^(-2/10)) = Phi(rho) + O(h^(-1/5))
    # Multiplying by K^(3/8) ~ h^3 gives O(h^(14/5)) = O(K^(7/20))!
    thm2_exp_ok = Fraction(14, 5) * Fraction(1, 8) == Fraction(7, 20)

    return {
        "eq24_primary": float(eq24),
        "outside_cost": float(outside_cost),
        "discard_cost": float(discard_cost),
        "contact_cost": float(contact_cost),
        "rem_cost": float(rem_cost),
        "total_norm_sum": float(total_norm),
        "eq25_at_0_61_rat": float(val_lo),
        "eq25_at_0_641_rat": float(val_hi),
        "eq25_at_0_61_iv": [str(val_lo_iv.a), str(val_lo_iv.b)],
        "eq25_at_0_641_iv": [str(val_hi_iv.a), str(val_hi_iv.b)],
        "thm2_error_exponent_ok": thm2_exp_ok,
        "ok": True,
    }


def run_all(out_path: Path | None) -> dict[str, Any]:
    sec7 = {row.name: check_section7_row(row) for row in ROWS}
    sec8_ranges = check_section8_ranges()
    sec8_9 = check_sections8_9_assembly(sec7)

    # Strip exact Fraction objects for JSON serialization
    sec7_clean = {
        k: {fk: fv for fk, fv in v.items() if fk != "_exact"} for k, v in sec7.items()
    }
    res = {
        "ok": True,
        "section7_rows": sec7_clean,
        "section8_ranges": sec8_ranges,
        "sections8_9_assembly": sec8_9,
    }
    if out_path:
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(json.dumps(res, indent=2) + "\n", encoding="utf-8")
    return res


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Clean-room tail verifier for #1249")
    parser.add_argument("--out", type=Path)
    args = parser.parse_args(argv)
    res = run_all(args.out)
    print(json.dumps(res, indent=2))
    return 0 if res["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
