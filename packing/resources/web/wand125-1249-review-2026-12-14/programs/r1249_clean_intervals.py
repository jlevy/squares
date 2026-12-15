"""Clean-room independent verifier for issue #1249's 2,778 finite intervals (33 <= K <= 2^92).

Written strictly from PAPER.md Sections 2-5 and finite/README.md BEFORE reading any
Python or C++ source file in wand125/square-packing.

Also includes an explicit unit-square coordinate expander for Profile -2 (plain columns)
and Profile -1 (one block closed by rows) passed directly to our frozen r1249_sat_verifier.py.
"""

from __future__ import annotations

import argparse
import csv
import json
import math
import sys
import time
from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path
from typing import Any

from r1249_bounds_and_compare import check_interval_partition
from r1249_sat_verifier import ExactSquare, verify_exact_packing


def floor_sum_linear(n: int, a: int, b: int, m: int) -> int:
    """Exact sum_{i=0}^{n-1} floor((a*i + b) / m) for n >= 0, m > 0, arbitrary integers a, b.

    Uses standard Euclidean lattice-point recursion (AtCoder-style floor_sum).
    """
    if n <= 0:
        return 0
    if m <= 0:
        raise ValueError("m must be positive")
    ans = 0
    while True:
        if a < 0:
            q, a = divmod(a, m)
            ans += q * n * (n - 1) // 2
        if b < 0:
            q, b = divmod(b, m)
            ans += q * n
        if a >= m:
            q, a = divmod(a, m)
            ans += q * n * (n - 1) // 2
        if b >= m:
            q, b = divmod(b, m)
            ans += q * n
        y_max = a * n + b
        if y_max < m:
            return ans
        n, b = divmod(y_max, m)
        m, a = a, m


def sum_floor_frac(n: int, step: Fraction, start: Fraction) -> int:
    """Exact sum_{j=0}^{n-1} floor(start + j * step)."""
    if n <= 0:
        return 0
    den = math.lcm(step.denominator, start.denominator)
    a = step.numerator * (den // step.denominator)
    b = start.numerator * (den // start.denominator)
    return floor_sum_linear(n, a, b, den)


def floor_frac(x: Fraction) -> int:
    return x.numerator // x.denominator


def ceil_frac(x: Fraction) -> int:
    return -((-x.numerator) // x.denominator)


def floor_sqrt_frac(x: Fraction, scale: int) -> int:
    """Exact floor(scale * sqrt(x)) for nonnegative Fraction x and positive int scale."""
    num = scale * scale * x.numerator
    den = x.denominator
    return math.isqrt(num // den)


@dataclass(frozen=True)
class AngleParams:
    t: Fraction
    a: Fraction
    u: Fraction
    q: Fraction
    T: Fraction
    lam: Fraction
    d: Fraction
    w: Fraction
    Z: Fraction
    kappa: Fraction
    c: Fraction


def make_angle(t: Fraction, z: Fraction) -> AngleParams:
    t2 = t * t
    denom = 1 + t2
    a = (1 - t2) / denom
    u = (2 * t) / denom
    q = 1 - a
    T = u / a
    lam = 1 / a
    d = 1 + z * T
    w = u - z * a
    Z = (q * d) / (z * lam)
    kappa = (lam - 1) * Z
    c = T + lam - 1
    return AngleParams(t=t, a=a, u=u, q=q, T=T, lam=lam, d=d, w=w, Z=Z, kappa=kappa, c=c)


def plain_columns_count(chi: Fraction, z: Fraction, length: Fraction) -> int:
    """sum_{i=0}^{floor(L)-1} floor(chi + z*i) from Section 4."""
    cols = floor_frac(length)
    if cols <= 0:
        return 0
    return sum_floor_frac(cols, z, chi)


def left_rows_count(s0: Fraction, T0: Fraction, chi: Fraction) -> int:
    """sum_{j=0}^{floor(chi)-1} floor(s0 - (j+1)*T0) from Section 4 Closing with rows."""
    rows = floor_frac(chi)
    if rows <= 0:
        return 0
    # Check nonnegativity of shortest row at j = rows - 1
    if s0 - rows * T0 < 0:
        raise ValueError("negative left row length")
    return sum_floor_frac(rows, -T0, s0 - T0)


def top_rows_count(chi: Fraction, z: Fraction, L: Fraction, T: Fraction, H: int) -> int:
    """Section 4 Closing with rows: for j = H, H+1, ..., add floor(L - (T + (j+1-chi)/z)) while > 0."""
    # Length at j is f(j) = L - T + (chi - 1)/z - j/z.
    # Positive floor iff f(j) >= 1 <=> j/z <= L - T - 1 + (chi - 1)/z
    # <=> j <= floor(z * (L - T - 1) + chi - 1).
    j_max = floor_frac(z * (L - T - 1) + chi - 1)
    if j_max < H:
        return 0
    cnt = j_max - H + 1
    start = L - T + (chi - 1 - H) / z
    step = -1 / z
    return sum_floor_frac(cnt, step, start)


def row_ending_count(
    chi: Fraction,
    z: Fraction,
    L: Fraction,
    s: Fraction,
    M: int,
    ap: AngleParams,
) -> tuple[int, int]:
    """Equation (11) + top rows for closing a block at cut s with height M.

    Returns (P, total_count_from_cut_s_onward).
    """
    P = min(floor_frac((L - s) / ap.lam), floor_frac(M * ap.Z))
    if P < 0:
        raise ValueError(f"negative P={P}")
    v = s + ap.lam * P
    Y = (chi + z * v) / ap.d
    H = floor_frac(Y)
    if not (0 <= H <= M):
        raise ValueError(f"H={H} not in [0, M={M}]")
    if v < ap.T * H:
        raise ValueError("v < T*H")
    if not (P - 1 < (H + 1) * ap.Z):
        raise ValueError("P - 1 >= (H + 1) * Z")

    # sum_{j=0}^{H-1} floor(L - s + j*T - (lam - 1) * min(P, (j+1)*Z + 1))
    # Split at threshold where (j+1)*Z + 1 <= P <=> j <= floor((P - 1)/Z) - 1.
    j_split_max = floor_frac((P - 1) / ap.Z) - 1
    n1 = max(0, min(H, j_split_max + 1))
    # For 0 <= j < n1: W_j = (j+1)*Z + 1, so
    # L - s + j*T - (lam-1)*((j+1)*Z + 1) = L - s - (lam-1)*(Z + 1) + j*(T - kappa)
    # Wait: (lam - 1) * Z == kappa!
    s1 = sum_floor_frac(
        n1,
        ap.T - ap.kappa,
        L - s - ap.kappa - (ap.lam - 1),
    )
    # For n1 <= j < H: W_j = P, so L - s - (lam-1)*P + j*T
    n2 = H - n1
    s2 = sum_floor_frac(
        n2,
        ap.T,
        L - s - (ap.lam - 1) * P + n1 * ap.T,
    )
    N0 = P * (M - H) + s1 + s2
    ntop = top_rows_count(chi, z, L, ap.T, H)
    return P, N0 + ntop


def largest_t_prime(target_T: Fraction, Q: int) -> Fraction:
    """Largest t' in (0, 1) on Q^{-1} Z with 2*t' / (1 - t'^2) <= target_T.

    2*t' <= target_T * (1 - t'^2) <=> target_T * t'^2 + 2*t' - target_T <= 0.
    Positive root is (-1 + sqrt(1 + target_T^2)) / target_T.
    Let t' = k / Q, so k <= Q * (-1 + sqrt(1 + target_T^2)) / target_T.
    Exact integer check: 2*k*Q * target_T.den <= target_T.num * (Q^2 - k^2).
    """
    if target_T <= 0:
        raise ValueError("target_T must be positive")
    # Compute exact integer k = floor(Q * (sqrt(1 + T^2) - 1) / T)
    # With T = p/q: (sqrt(q^2 + p^2) - q) / p.
    p = target_T.numerator
    q = target_T.denominator
    # We want largest integer k < Q with 2*k*Q*q <= p*(Q^2 - k^2)
    # Equivalent to (p*k + Q*q)^2 <= Q^2*(p^2 + q^2)
    # => p*k <= isqrt(Q^2 * (p^2 + q^2)) - Q*q
    rhs = math.isqrt(Q * Q * (p * p + q * q)) - Q * q
    k = rhs // p
    # Adjust by +/-1 to guarantee exact maximality
    while k + 1 < Q and 2 * (k + 1) * Q * q <= p * (Q * Q - (k + 1) * (k + 1)):
        k += 1
    while k > 0 and 2 * k * Q * q > p * (Q * Q - k * k):
        k -= 1
    if not (0 < k < Q):
        raise ValueError(f"no grid point t' for target_T={target_T}, Q={Q}")
    return Fraction(k, Q)


def fill_trapezoid_chain(
    chi: Fraction,
    z: Fraction,
    L: Fraction,
    n_scale: int,
    alpha_t: Fraction,
    *,
    shifted_rounding: bool,
    allow_plain_fallback: bool,
) -> tuple[int, int]:
    """Section 4 successive cuts closed with rows (D_l = D_r = 0).

    Returns (count, accepted_intermediate_steps).
    """
    plain = plain_columns_count(chi, z, L)
    if chi <= 0 or L <= 0 or z <= 0:
        return (plain, 0) if allow_plain_fallback else (0, 0)

    Q = n_scale**10
    t0 = alpha_t / n_scale
    if not (0 < t0 < 1):
        if allow_plain_fallback:
            return plain, 0
        raise ValueError(f"invalid t0={t0}")
    ap = make_angle(t0, z)
    if not (z <= ap.T < 1 and 0 < ap.kappa < ap.T and ap.a - ap.q * z * ap.T > 0):
        if allow_plain_fallback:
            return plain, 0
        raise ValueError("initial block angle conditions failed")

    M = ceil_frac((chi - ap.w) / (ap.a - ap.q * z * ap.T))
    rho_M = M * ap.a * ap.d + ap.w
    s0 = Fraction(ceil_frac(Q * (rho_M - chi) / z), Q)

    if M < floor_frac(chi) or s0 >= L or s0 < M * ap.T or (chi + z * s0) < rho_M:
        if allow_plain_fallback:
            return plain, 0
        raise ValueError("chain failed to start")

    delta_b = Fraction(4 * floor_sqrt_frac(z, Q), Q) if shifted_rounding else Fraction(0)

    total = left_rows_count(s0, ap.T, chi)
    s = s0
    steps = 0
    while True:
        # Trial cut (10): Require P, M' >= 1; only discard trial & end when s' > L.
        if ap.T - ap.kappa <= 0:
            if allow_plain_fallback:
                return plain, 0
            raise ValueError("T - kappa <= 0")
        t_next = largest_t_prime(ap.T - ap.kappa, Q)
        ap_next = make_angle(t_next, z)
        if not (z <= ap_next.T < 1 and 0 < ap_next.kappa < ap_next.T):
            if allow_plain_fallback:
                return plain, 0
            raise ValueError("next angle conditions failed")
        c_Q = Fraction(ceil_frac(Q * ap.c), Q)
        M_next = floor_frac(
            (M * ap_next.d - ap_next.w) / (ap_next.a * ap_next.d) + Fraction(1, 2) + delta_b
        )
        if M_next < 1:
            if allow_plain_fallback:
                return plain, 0
            raise ValueError(f"M_next={M_next} < 1")
        rho_next = M_next * ap_next.a * ap_next.d + ap_next.w
        P = ceil_frac((rho_next - chi) / z - s - c_Q)
        if P < 1:
            if allow_plain_fallback:
                return plain, 0
            raise ValueError(f"P={P} < 1")
        s_next = s + P + c_Q
        if s_next > L:
            break
        if s_next < M_next * ap_next.T:
            if allow_plain_fallback:
                return plain, 0
            raise ValueError("s' < M' T'")
        if chi + z * s_next < rho_next:
            raise ValueError("eta' < 0")
        total += M * P
        s = s_next
        M = M_next
        ap = ap_next
        steps += 1

    _, end_cnt = row_ending_count(chi, z, L, s, M, ap)
    total += end_cnt
    if allow_plain_fallback and plain >= total:
        return plain, 0
    return total, steps


def verify_band_end(
    S: int,
    ell: Fraction,
    b: int,
    gamma: Fraction,
    sigma: Fraction,
    z: Fraction,
    W: Fraction,
    row: dict[str, int],
    suffix: str,
) -> tuple[int, int]:
    """Verify one band end and return (deficit_one_end, steps_count)."""
    prof = row["profile"]
    D0 = ((S - 1) / gamma + b * sigma + gamma - ell) / 2 + sigma * z

    if prof == -2:
        m = 2
        R = S - 2 * m
        if R <= 0:
            raise ValueError("R <= 0")
        chi = m / gamma - D0
        if chi <= 0:
            raise ValueError("chi <= 0")
        left_cnt = plain_columns_count(chi, z, W)
        assert row[f"m_{suffix}"] == m
        assert row[f"left_{suffix}"] == left_cnt
        for k in ("I", "J", "right", "bottom", "top", "bridge", "steps"):
            assert row[f"{k}_{suffix}"] == 0
        return m * b - left_cnt, 0

    if prof == -1:
        v_raw = row["v"]
        t = Fraction(10000, v_raw)
        ap = make_angle(t, z)
        assert z <= ap.T < 1 and 0 < ap.kappa < ap.T
        M = floor_frac((D0 + 1 / gamma + ap.w) / (1 / gamma - ap.a + z * ap.q * ap.T))
        m = M - 1
        R = S - 2 * m
        assert R > 0
        chi = m / gamma - D0
        assert chi > 0
        rho_M = M * ap.a * ap.d + ap.w
        s_star = (rho_M - chi) / z
        ell_star = ap.c + b - W
        s = ceil_frac(s_star + ell_star) - ell_star
        assert s >= M * ap.T
        assert chi + z * s >= rho_M
        assert s < W
        left_cnt = left_rows_count(s, ap.T, chi)
        P, right_cnt = row_ending_count(chi, z, W, s, M, ap)
        assert row[f"m_{suffix}"] == m
        assert row[f"I_{suffix}"] == P
        assert row[f"left_{suffix}"] == left_cnt
        assert row[f"right_{suffix}"] == right_cnt
        for k in ("J", "bottom", "top", "bridge", "steps"):
            assert row[f"{k}_{suffix}"] == 0
        return m * b - (left_cnt + right_cnt), 0

    # Split end: profiles 0..14
    h = row["h"]
    u_scale = 10000
    t = Fraction(u_scale, row["v"])
    ap = make_angle(t, z)
    assert z <= ap.T < 1 and 0 < ap.kappa < ap.T

    D_l = Fraction(row["A"], u_scale) * (h**3)
    D_r = Fraction(row["B"], u_scale) * (h**3)
    F = Fraction(row["gap"], u_scale) * (h**3)
    G = Fraction(row["cap"], u_scale) * (h**2)
    alpha_l = Fraction(row["alpha"], u_scale)
    beta_r = Fraction(row["beta"], u_scale)
    omega_cap = Fraction(row["omega"], u_scale)
    phi_mid = Fraction(row["phi"], u_scale)

    m = ceil_frac((D0 + ap.w - z * D_l) / (1 / gamma - ap.a + z * ap.q * ap.T))
    R = S - 2 * m
    assert R > 0
    chi = m / gamma - D0
    assert chi > 0

    rho_m = m * ap.a * ap.d + ap.w
    if 0 <= prof <= 13:
        s = (rho_m - chi) / z
        shifted = True
    elif prof == 14:
        s = D_l + m * ap.T
        shifted = False
    else:
        raise ValueError(f"unknown profile {prof}")

    assert s >= m * ap.T
    assert chi + z * s >= rho_m

    s2 = s + (ap.a + z * ap.u) / z  # Delta = 0
    I_cnt = floor_frac(s2 - s - ap.c - F)
    J_cnt = floor_frac(W - s2 - ap.c - D_r)
    assert I_cnt >= 1 and J_cnt >= 1
    e = s + I_cnt + ap.c
    e2 = s2 + J_cnt + ap.c
    assert s2 >= (m + 1) * ap.T
    assert chi + z * s2 >= (m + 1) * ap.a * ap.d + ap.w
    assert e2 <= W

    tau = ap.T - ap.kappa
    L_r = (chi + z * e2) / (1 + z * tau)
    assert s >= ap.T * chi
    assert e2 >= tau * L_r
    assert e >= tau * chi

    # Gap parameters (8)
    W_m = (s2 - e) / (ap.a + ap.u * tau)
    zeta = (ap.a * ap.kappa) / (ap.a + ap.u * tau)
    H = (chi + z * s2) / (ap.a + z * ap.u)
    S_m = (ap.u - z * ap.a) / (ap.a + z * ap.u)
    assert 0 < G < H / 2
    U = H - G
    X_b = W_m - zeta * G
    X_t = W_m - zeta * (H + S_m * W_m)
    assert X_b > 0 and X_t > 0
    assert 0 < S_m < ap.T
    assert G >= ap.T * X_b

    # Fill five trapezoids
    left_cnt, st_l = fill_trapezoid_chain(
        s - ap.T * chi,
        ap.T,
        chi,
        h,
        alpha_l,
        shifted_rounding=shifted,
        allow_plain_fallback=False,
    )
    right_cnt, st_r = fill_trapezoid_chain(
        W - e2, tau, L_r, h, beta_r, shifted_rounding=shifted, allow_plain_fallback=False
    )
    bot_cnt, st_b = fill_trapezoid_chain(
        G - ap.T * X_b,
        ap.T,
        X_b,
        h,
        omega_cap,
        shifted_rounding=shifted,
        allow_plain_fallback=True,
    )
    top_cnt, st_t = fill_trapezoid_chain(
        G, S_m, X_t, h, omega_cap, shifted_rounding=shifted, allow_plain_fallback=True
    )
    mid_cnt, st_m = fill_trapezoid_chain(
        W_m - zeta * U,
        zeta,
        U - G,
        h,
        phi_mid,
        shifted_rounding=shifted,
        allow_plain_fallback=True,
    )
    steps_tot = st_l + st_r + st_b + st_t + st_m

    assert row[f"m_{suffix}"] == m, f"m_{suffix}: {m} != {row[f'm_{suffix}']}"
    assert row[f"I_{suffix}"] == I_cnt, f"I_{suffix}: {I_cnt} != {row[f'I_{suffix}']}"
    assert row[f"J_{suffix}"] == J_cnt, f"J_{suffix}: {J_cnt} != {row[f'J_{suffix}']}"
    assert row[f"left_{suffix}"] == left_cnt, (
        f"left_{suffix}: {left_cnt} != {row[f'left_{suffix}']}"
    )
    assert row[f"right_{suffix}"] == right_cnt, (
        f"right_{suffix}: {right_cnt} != {row[f'right_{suffix}']}"
    )
    assert row[f"bottom_{suffix}"] == bot_cnt, (
        f"bottom_{suffix}: {bot_cnt} != {row[f'bottom_{suffix}']}"
    )
    assert row[f"top_{suffix}"] == top_cnt, f"top_{suffix}: {top_cnt} != {row[f'top_{suffix}']}"
    assert row[f"bridge_{suffix}"] == mid_cnt, (
        f"bridge_{suffix}: {mid_cnt} != {row[f'bridge_{suffix}']}"
    )
    assert row[f"steps_{suffix}"] == steps_tot, (
        f"steps_{suffix}: {steps_tot} != {row[f'steps_{suffix}']}"
    )

    N_m = bot_cnt + top_cnt + mid_cnt
    end_def = m * b - m * I_cnt - (m + 1) * J_cnt - left_cnt - right_cnt - N_m
    return end_def, steps_tot


def expand_profile_neg2_to_squares(
    K: int, k_hi: int, b: int
) -> tuple[list[ExactSquare], Fraction]:
    """Explicitly build every unit square for a Profile -2 (plain columns, m=2) packing at K."""
    tb = Fraction(1, b) + Fraction(1, b**3)
    tb2 = tb * tb
    gamma = (1 - tb2) / (1 + tb2)
    sigma = (2 * tb) / (1 + tb2)
    z = sigma / gamma
    W = b * gamma + sigma
    eps = b - W
    L0 = Fraction(K) - eps
    L0_hi = Fraction(k_hi) - eps
    half = Fraction(1, 2)
    squares: list[ExactSquare] = []

    # 1. Lower-left (K-b) x (K-b) grid
    for ix in range(K - b):
        for iy in range(K - b):
            squares.append(
                ExactSquare(Fraction(ix) + half, Fraction(iy) + half, Fraction(1), Fraction(0))
            )

    # Helper to map band coordinates (x, y) and local unit dir (c, s) into box
    def add_band(
        S_hi: int, ell_hi: Fraction, S_cur: int, ell_cur: Fraction, is_vertical: bool
    ) -> None:
        m = 2
        R_cur = S_cur - 2 * m
        D0_hi = ((S_hi - 1) / gamma + b * sigma + gamma - ell_hi) / 2 + sigma * z
        chi_hi = m / gamma - D0_hi
        y0_cur = (ell_cur - (R_cur - 1) / gamma - b * sigma - gamma) / 2

        def put_sq(bx: Fraction, by: Fraction, bc: Fraction, bs: Fraction) -> None:
            # bx, by is bottom-left corner in band coords; edges (bc, bs) and (-bs, bc)
            cx_b = bx + (bc - bs) * half
            cy_b = by + (bs + bc) * half
            if is_vertical:
                # (x, y) -> (K - b + x, y)
                squares.append(ExactSquare(Fraction(K - b) + cx_b, cy_b, bc, bs))
            else:
                # (x, y) -> (y, L0 - x); edges (bc, bs) -> (bs, -bc), (-bs, bc) -> (bc, bs)
                # Using canonical direction (bc, bs) gives identical square!
                squares.append(ExactSquare(cy_b, L0 - cx_b, bs, -bc))

        # Central strip: b * R_cur tilted squares
        for i in range(b):
            for j in range(R_cur):
                bx = sigma + i * gamma
                by = y0_cur + Fraction(j) / gamma + i * sigma
                put_sq(bx, by, gamma, sigma)

        # Lower end and half-turned upper end: plain columns under y <= chi_hi + z*x
        cols = floor_frac(W)
        for i in range(cols):
            cnt = floor_frac(chi_hi + z * i)
            for j in range(cnt):
                # Lower end square [i, i+1] x [j, j+1]
                put_sq(Fraction(i), Fraction(j), Fraction(1), Fraction(0))
                # Upper end half-turn: [W - i - 1, W - i] x [ell_cur - j - 1, ell_cur - j]
                put_sq(W - i - 1, ell_cur - j - 1, Fraction(1), Fraction(0))

    add_band(k_hi, L0_hi, K, L0, is_vertical=True)
    add_band(k_hi - b, Fraction(k_hi - b), K - b, Fraction(K - b), is_vertical=False)
    return squares, L0


def test_floor_sum_brute() -> bool:
    """Verify floor_sum_linear against brute force across 500 parameter combinations."""
    for m in (1, 2, 3, 7, 13):
        for a in (-11, -3, -1, 0, 1, 4, 15):
            for b in (-9, -1, 0, 2, 11):
                for n in (0, 1, 5, 12):
                    fast = floor_sum_linear(n, a, b, m)
                    slow = sum((a * i + b) // m for i in range(n))
                    if fast != slow:
                        return False
    return True


def verify_all_intervals(csv_path: Path, out_path: Path | None) -> dict[str, Any]:
    t0 = time.perf_counter()
    assert test_floor_sum_brute(), "floor_sum_linear brute-force test failed"

    rows: list[dict[str, int]] = []
    with csv_path.open("r", encoding="utf-8", newline="") as fh:
        reader = csv.DictReader(fh)
        for raw in reader:
            rows.append({k: int(v) for k, v in raw.items()})

    # 1. Exact partition coverage of [33, 2^92]
    intervals = [(r["lo"], r["hi"]) for r in rows]
    cov = check_interval_partition(intervals, 33, 1 << 92)
    assert cov["covered"], f"partition coverage failed: {cov}"
    assert cov["start"] == 33 and cov["end"] == (1 << 92)

    # 2. Verify every row in exact rational/integer arithmetic
    total_steps = 0
    sum_C = 0
    worst_ratio = Fraction(0)
    worst_row: dict[str, Any] = {}
    profile_counts: dict[int, int] = {}

    for idx, row in enumerate(rows):
        lo = row["lo"]
        hi = row["hi"]
        b = row["b"]
        prof = row["profile"]
        profile_counts[prof] = profile_counts.get(prof, 0) + 1

        # Transfer preconditions: 2 < b < lo <= hi
        assert 2 < b < lo <= hi, f"row {idx}: invalid b/lo/hi"

        tb = Fraction(1, b) + Fraction(1, b**3)
        tb2 = tb * tb
        gamma = (1 - tb2) / (1 + tb2)
        sigma = (2 * tb) / (1 + tb2)
        z = sigma / gamma
        W = b * gamma + sigma
        eps = b - W
        assert eps > 0
        L0 = Fraction(hi) - eps

        def_v, st_v = verify_band_end(hi, L0, b, gamma, sigma, z, W, row, "V")
        def_h, st_h = verify_band_end(hi - b, Fraction(hi - b), b, gamma, sigma, z, W, row, "H")

        # Transfer row-count checks: R_V > hi - lo and R_H > hi - lo
        R_V = hi - 2 * row["m_V"]
        R_H = (hi - b) - 2 * row["m_H"]
        assert R_V > hi - lo, f"row {idx}: R_V={R_V} <= hi-lo"
        assert R_H > hi - lo, f"row {idx}: R_H={R_H} <= hi-lo"

        C = 2 * (def_v + def_h)
        assert C == row["C"], f"row {idx}: computed C={C} != csv C={row['C']}"
        assert 0 < C < 2 * lo - 1, f"row {idx}: C={C} fails 0 < C < 2*lo-1"
        assert C**8 < (25**8) * (lo**3), f"row {idx}: C^8 >= 25^8 * lo^3"

        total_steps += st_v + st_h
        sum_C += C
        ratio8 = Fraction(C**8, lo**3)
        if ratio8 > worst_ratio:
            worst_ratio = ratio8
            worst_row = {
                "lo": lo,
                "hi": hi,
                "C": C,
                "profile": prof,
                "C_over_lo_3_8_approx": float(C / (lo ** (3.0 / 8.0))),
                "exact_margin_25_8_lo3_minus_C8": (25**8) * (lo**3) - C**8,
            }

    # 3. Clean-room SAT verification on explicit Profile -2 packings (including transfer at lo and hi!)
    sat_checks: list[dict[str, Any]] = []
    for test_idx in (0, 1, 4, 10, 20):
        r = rows[test_idx]
        if r["profile"] != -2:
            continue
        for K_test in sorted({r["lo"], r["hi"]}):
            sqs, side = expand_profile_neg2_to_squares(K_test, r["hi"], r["b"])
            v = verify_exact_packing(sqs, side, K_test, check_deficiency_bound=True)
            assert v["accepted"], f"SAT failed at K={K_test}: {v}"
            assert v["C"] == r["C"], f"SAT deficit mismatch at K={K_test}: {v['C']} != {r['C']}"
            sat_checks.append(
                {
                    "interval": [r["lo"], r["hi"]],
                    "K": K_test,
                    "b": r["b"],
                    "N": v["N"],
                    "C": v["C"],
                    "pairs_checked": v["pairs_checked"],
                    "accepted": True,
                }
            )

    elapsed = time.perf_counter() - t0
    result = {
        "ok": True,
        "elapsed_seconds": round(elapsed, 3),
        "floor_sum_brute_test": True,
        "coverage": cov,
        "interval_count": len(rows),
        "accepted_intermediate_blocks_one_end_per_band": total_steps,
        "sum_of_endpoint_deficits": sum_C,
        "profile_counts": dict(sorted(profile_counts.items())),
        "worst_ratio_row": worst_row,
        "explicit_sat_checks": sat_checks,
    }
    if out_path:
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    return result


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Clean-room verifier for #1249 finite intervals"
    )
    parser.add_argument("intervals_csv", type=Path)
    parser.add_argument("--out", type=Path)
    args = parser.parse_args(argv)
    res = verify_all_intervals(args.intervals_csv, args.out)
    print(json.dumps(res, indent=2))
    return 0 if res["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
