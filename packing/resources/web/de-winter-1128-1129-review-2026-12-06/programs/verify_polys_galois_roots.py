"""Clean-room verification of minimal polynomials, real root indices, and Galois groups.

Independently verifies the four side polynomials from GitHub issues #1128 and #1129
(n = 83 deg 672, n = 84 deg 640, n = 86 deg 258, n = 157 deg 734) plus the n = 157
auxiliary angle polynomial (deg 734):
  1. Archive SHA-256 provenance and direct parse of Allen Chang's n = 83 SVG Root[...].
  2. Degree, primitivity (content = 1), exact root isolation, and global real-root index
     via clean-room exact binary-splitting Mobius-Descartes sign variations (gmpy2).
  3. Exact comparison against standing main rational upper bounds (T-155, T-174, T-293).
  4. Rational irreducibility and Dedekind/Frobenius proofs of G = S_d using both author
     witness primes and independently discovered fresh primes via clean-room F_p[x]
     Kronecker arithmetic (gmpy2).
  5. Predeclared negative controls (non-primitive, reducible, mutated coefficient, bad
     prime, repeated factor, wrong interval).
"""

from __future__ import annotations

import hashlib
import json
import math
import re
import sys
import time
from fractions import Fraction
from pathlib import Path
from typing import Any

import gmpy2
import mpmath
import numpy as np
import yaml

IV: Any = mpmath.iv
GMP: Any = gmpy2

REPO_ROOT = Path("/Users/levy/wrk/github/squares")
SOURCE_REPO = Path("/Volumes/spud-ext3/squares-intake-2026-12-06/sources/joost-1206")
EXTRACT_ROOT = Path("/Volumes/spud-ext3/tmp/joost-1128-1129-extract")
OUT_PATH = Path(
    "/Volumes/spud-ext3/squares-intake-2026-12-06/staging/review-1128-1129/"
    "packing/resources/web/de-winter-1128-1129-review-2026-12-06/out/"
    "polys_galois_roots_receipt.json"
)


# ---------------------------------------------------------------------------
# Exact integer polynomial multiplication via Kronecker substitution (gmpy2)
# ---------------------------------------------------------------------------


def zz_mul(a: list[int], b: list[int]) -> list[int]:
    """Exact multiplication in Z[x] using signed Kronecker substitution with gmpy2."""
    if not a or not b:
        return []
    if len(a) < 8 or len(b) < 8:
        res = [0] * (len(a) + len(b) - 1)
        for i, ai in enumerate(a):
            if ai:
                for j, bj in enumerate(b):
                    res[i + j] += ai * bj
        return res

    max_a = max(abs(x) for x in a)
    max_b = max(abs(x) for x in b)
    if max_a == 0 or max_b == 0:
        return [0] * (len(a) + len(b) - 1)
    bound = min(len(a), len(b)) * max_a * max_b
    # Signed balanced encoding needs values in (-B/2, B/2) where B = 2^bits.
    bits = bound.bit_length() + 2
    width = (bits + 7) // 8
    base = 1 << (8 * width)
    half = base >> 1

    def pack(poly: list[int]) -> Any:
        # Balanced radix-base packing with borrow propagation in O(n).
        digits = [0] * (len(poly) + 1)
        carry = 0
        for i, c in enumerate(poly):
            v = c + carry
            if v < 0:
                q, r = divmod(v, base)
                digits[i] = r
                carry = q
            else:
                q, r = divmod(v, base)
                digits[i] = r
                carry = q
        if carry < 0:
            # Negate the polynomial and remember sign.
            return -pack([-c for c in poly])
        digits[-1] = carry
        buf = bytearray(len(digits) * width)
        for i, d in enumerate(digits):
            buf[i * width : (i + 1) * width] = d.to_bytes(width, "little")
        return gmpy2.mpz(int.from_bytes(buf, "little"))

    pa = pack(a)
    pb = pack(b)
    prod = GMP.mul(pa, pb)
    neg = prod < 0
    if neg:
        prod = -prod
    n_out = len(a) + len(b) - 1
    prod_int = int(prod)
    need_bytes = (n_out + 2) * width
    raw = prod_int.to_bytes(max(need_bytes, (prod_int.bit_length() + 7) // 8 + width), "little")

    out = [0] * n_out
    carry = 0
    for i in range(n_out):
        chunk = int.from_bytes(raw[i * width : (i + 1) * width], "little") + carry
        if chunk >= half:
            out[i] = chunk - base
            carry = 1
        else:
            out[i] = chunk
            carry = 0
    if neg:
        out = [-c for c in out]
    return out


def zz_pow_linear(c0: int, c1: int, exp: int) -> list[int]:
    """Compute (c0 + c1*x)^exp in Z[x] exactly via binomial coefficients."""
    if exp == 0:
        return [1]
    res = [0] * (exp + 1)
    # Binomial recurrence: C(exp, k) * c0^(exp-k) * c1^k
    # Precompute powers for speed.
    p0 = [1] * (exp + 1)
    p1 = [1] * (exp + 1)
    for k in range(1, exp + 1):
        p0[k] = p0[k - 1] * c0
        p1[k] = p1[k - 1] * c1
    binom = 1
    for k in range(exp + 1):
        res[k] = binom * p0[exp - k] * p1[k]
        binom = (binom * (exp - k)) // (k + 1)
    return res


def mobius_transform_poly(coeffs: list[int], a: Fraction, b: Fraction) -> list[int]:
    """Compute Q(x) = (D*(1+x))^d * P((a + b*x) / (1 + x)) in Z[x].

    Here D = lcm(a.denominator, b.denominator) > 0, so A(x) = n1 + n2*x with
    a = n1/D, b = n2/D, and B(x) = D + D*x. Positive roots of Q correspond
    bijectively to roots of P in the open interval (a, b) when a < b.
    """
    denom = math.lcm(a.denominator, b.denominator)
    n1 = a.numerator * (denom // a.denominator)
    n2 = b.numerator * (denom // b.denominator)

    pow_a_cache: dict[int, list[int]] = {}
    pow_b_cache: dict[int, list[int]] = {}

    def get_pow_a(e: int) -> list[int]:
        if e not in pow_a_cache:
            pow_a_cache[e] = zz_pow_linear(n1, n2, e)
        return pow_a_cache[e]

    def get_pow_b(e: int) -> list[int]:
        if e not in pow_b_cache:
            pow_b_cache[e] = zz_pow_linear(denom, denom, e)
        return pow_b_cache[e]

    def build(lo: int, hi: int) -> list[int]:
        if hi - lo == 1:
            return [coeffs[lo]]
        mid = (lo + hi) // 2
        left = build(lo, mid)
        right = build(mid, hi)
        left_scaled = zz_mul(left, get_pow_b(hi - mid))
        right_scaled = zz_mul(right, get_pow_a(mid - lo))
        out_len = max(len(left_scaled), len(right_scaled))
        out = [0] * out_len
        for i, v in enumerate(left_scaled):
            out[i] += v
        for i, v in enumerate(right_scaled):
            out[i] += v
        return out

    return build(0, len(coeffs))


def sign_variations(coeffs: list[int]) -> int:
    """Count Descartes sign variations in a list of integer coefficients."""
    prev = 0
    variations = 0
    for c in coeffs:
        if c == 0:
            continue
        s = 1 if c > 0 else -1
        if prev not in (0, s):
            variations += 1
        prev = s
    return variations


def eval_poly_sign_rational(coeffs: list[int], r: Fraction) -> int:
    """Return exact sign (-1, 0, +1) of P(r) for rational r = num / den (den > 0)."""
    num = r.numerator
    den = r.denominator
    # Homogeneous Horner: sum c_k num^k den^(d-k) has same sign as P(num/den) since den > 0.
    acc = gmpy2.mpz(coeffs[-1])
    den_pow = gmpy2.mpz(1)
    mpz_num = gmpy2.mpz(num)
    mpz_den = gmpy2.mpz(den)
    for k in range(len(coeffs) - 2, -1, -1):
        den_pow *= mpz_den
        acc = acc * mpz_num + gmpy2.mpz(coeffs[k]) * den_pow
    if acc > 0:
        return 1
    if acc < 0:
        return -1
    return 0


def exact_power_of_two_root_bound(coeffs: list[int]) -> int:
    """Return smallest power of two B such that |a_d| B^d > sum_{k=0}^{d-1} |a_k| B^k.

    By the triangle inequality, every complex (hence real) root satisfies |z| < B.
    """
    deg = len(coeffs) - 1
    lead = abs(coeffs[-1])
    abs_rest = [abs(c) for c in coeffs[:-1]]
    m = 0
    while True:
        b = 1 << m
        # Exact integer comparison: lead * b^deg > sum abs_rest[k] * b^k
        lhs = lead << (m * deg)
        rhs = 0
        for k, ak in enumerate(abs_rest):
            if ak:
                rhs += ak << (m * k)
        if lhs > rhs:
            return b
        m += 1


def isolate_all_real_roots_descartes(coeffs: list[int]) -> list[tuple[Fraction, Fraction]]:
    """Clean-room exact real root isolation via exact triangle bound and Mobius-Descartes.

    Assumes P is square-free and has no rational roots (or handles exact midpoint hits).
    Returns sorted disjoint open intervals (lo, hi) each containing exactly one real root
    with Descartes sign variations == 1, plus guaranteed zero variations on all gaps.
    """
    bound_int = exact_power_of_two_root_bound(coeffs)
    bound = Fraction(bound_int, 1)
    lo_init = -bound
    hi_init = bound

    roots: list[tuple[Fraction, Fraction]] = []
    stack: list[tuple[Fraction, Fraction]] = [(lo_init, hi_init)]
    while stack:
        lo, hi = stack.pop()
        q = mobius_transform_poly(coeffs, lo, hi)
        v = sign_variations(q)
        if v == 0:
            continue
        if v == 1:
            # Verify endpoint signs are strictly opposite (double check no root at endpoint).
            s_lo = eval_poly_sign_rational(coeffs, lo)
            s_hi = eval_poly_sign_rational(coeffs, hi)
            if s_lo == 0 or s_hi in (0, s_lo):
                msg = f"Unexpected endpoint signs on Descartes-1 interval ({lo}, {hi})"
                raise RuntimeError(msg)
            roots.append((lo, hi))
            continue
        mid = (lo + hi) / 2
        if eval_poly_sign_rational(coeffs, mid) == 0:
            # Rational root hit (only possible on synthetic negative controls).
            roots.append((mid, mid))
            # Split away from exact root if needed.
            msg = f"Exact rational root encountered at {mid}"
            raise ValueError(msg)
        stack.append((mid, hi))
        stack.append((lo, mid))
    roots.sort(key=lambda iv: iv[0])
    return roots


# ---------------------------------------------------------------------------
# Clean-room F_p[x] arithmetic via Kronecker packing (gmpy2) + Barrett rem
# ---------------------------------------------------------------------------


def fp_trim(a: list[int], p: int) -> list[int]:
    out = [c % p for c in a]
    while out and out[-1] == 0:
        out.pop()
    return out


def fp_mul(a: list[int], b: list[int], p: int) -> list[int]:
    """Multiply two polynomials in F_p[x] using exact int64 convolution (or gmpy2 fallback)."""
    if not a or not b:
        return []
    max_coeff = min(len(a), len(b)) * (p - 1) * (p - 1)
    if max_coeff < (1 << 62):
        prod_arr = np.convolve(np.array(a, dtype=np.int64), np.array(b, dtype=np.int64)) % p
        out = [int(v) for v in prod_arr.tolist()]
        while out and out[-1] == 0:
            out.pop()
        return out
    width = (max_coeff.bit_length() + 7) // 8
    buf_a = bytearray(len(a) * width)
    for i, c in enumerate(a):
        buf_a[i * width : (i + 1) * width] = c.to_bytes(width, "little")
    buf_b = bytearray(len(b) * width)
    for i, c in enumerate(b):
        buf_b[i * width : (i + 1) * width] = c.to_bytes(width, "little")
    prod = int(
        GMP.mul(
            gmpy2.mpz(int.from_bytes(buf_a, "little")),
            gmpy2.mpz(int.from_bytes(buf_b, "little")),
        )
    )
    n_out = len(a) + len(b) - 1
    raw = prod.to_bytes(max(n_out * width, (prod.bit_length() + 7) // 8), "little")
    out = [int.from_bytes(raw[i * width : (i + 1) * width], "little") % p for i in range(n_out)]
    while out and out[-1] == 0:
        out.pop()
    return out


def fp_add(a: list[int], b: list[int], p: int) -> list[int]:
    n = max(len(a), len(b))
    out = [0] * n
    for i in range(n):
        va = a[i] if i < len(a) else 0
        vb = b[i] if i < len(b) else 0
        out[i] = (va + vb) % p
    while out and out[-1] == 0:
        out.pop()
    return out


def fp_sub(a: list[int], b: list[int], p: int) -> list[int]:
    n = max(len(a), len(b))
    out = [0] * n
    for i in range(n):
        va = a[i] if i < len(a) else 0
        vb = b[i] if i < len(b) else 0
        out[i] = (va - vb) % p
    while out and out[-1] == 0:
        out.pop()
    return out


def fp_divmod_schoolbook(a: list[int], b: list[int], p: int) -> tuple[list[int], list[int]]:
    if not b:
        raise ZeroDivisionError
    db = len(b) - 1
    if len(a) - 1 < db:
        return [], list(a)
    inv_lead = pow(b[-1], -1, p)
    q_len = len(a) - db
    if p < 1_000_000_000 and db >= 8:
        rem_arr = np.array(a, dtype=np.int64)
        b_arr = np.array(b, dtype=np.int64)
        q_arr = np.zeros(q_len, dtype=np.int64)
        for i in range(q_len - 1, -1, -1):
            coeff = int(rem_arr[i + db]) % p
            if coeff:
                factor = (coeff * inv_lead) % p
                q_arr[i] = factor
                rem_arr[i : i + db + 1] = (rem_arr[i : i + db + 1] - factor * b_arr) % p
        q = [int(v) for v in q_arr.tolist()]
        rem = [int(v) for v in rem_arr[:db].tolist()]
    else:
        rem = list(a)
        q = [0] * q_len
        for i in range(q_len - 1, -1, -1):
            coeff = rem[i + db] % p
            if coeff:
                factor = (coeff * inv_lead) % p
                q[i] = factor
                for j in range(db + 1):
                    rem[i + j] = (rem[i + j] - factor * b[j]) % p
    while q and q[-1] == 0:
        q.pop()
    while rem and rem[-1] == 0:
        rem.pop()
    return q, rem


def fp_inv_mod_xk(f: list[int], k: int, p: int) -> list[int]:
    """Compute f^{-1} mod x^k in F_p[x] via Newton iteration (requires f[0] != 0)."""
    g = [pow(f[0], -1, p)]
    m = 1
    while m < k:
        m2 = min(2 * m, k)
        fg = fp_mul(f[:m2], g, p)[:m2]
        # 2 - fg
        two_minus = [(p - c) % p for c in fg]
        if two_minus:
            two_minus[0] = (two_minus[0] + 2) % p
        else:
            two_minus = [2 % p]
        g = fp_mul(g, two_minus, p)[:m2]
        m = m2
    while g and g[-1] == 0:
        g.pop()
    return g


class FpModContext:
    """Fast Barrett modular reduction modulo a monic polynomial h in F_p[x]."""

    def __init__(self, h: list[int], p: int) -> None:
        self.p = p
        self.h = list(h)
        self.deg = len(h) - 1
        if self.deg >= 24:
            rev_h = list(reversed(self.h))
            self.inv_rev = fp_inv_mod_xk(rev_h, self.deg + 1, p)
        else:
            self.inv_rev = []

    def rem(self, a: list[int]) -> list[int]:
        if len(a) - 1 < self.deg:
            return a
        if self.deg < 24 or len(a) - 1 > 2 * self.deg:
            _, r = fp_divmod_schoolbook(a, self.h, self.p)
            return r
        da = len(a) - 1
        m = da - self.deg + 1
        rev_a = list(reversed(a))[:m]
        rev_q = fp_mul(rev_a, self.inv_rev[:m], self.p)[:m]
        if len(rev_q) < m:
            rev_q.extend([0] * (m - len(rev_q)))
        q = list(reversed(rev_q))
        while q and q[-1] == 0:
            q.pop()
        qh = fp_mul(q, self.h, self.p)
        return fp_sub(a, qh, self.p)

    def pow_poly(self, base: list[int], exp: int) -> list[int]:
        res = [1]
        cur = self.rem(base)
        e = exp
        while e > 0:
            if e & 1:
                res = self.rem(fp_mul(res, cur, self.p))
            e >>= 1
            if e > 0:
                cur = self.rem(fp_mul(cur, cur, self.p))
        return res


def fp_make_monic(a: list[int], p: int) -> list[int]:
    if not a:
        return []
    inv = pow(a[-1], -1, p)
    return [(c * inv) % p for c in a]


def fp_gcd(a: list[int], b: list[int], p: int) -> list[int]:
    x = a
    y = b
    while y:
        _, r = fp_divmod_schoolbook(x, y, p)
        x, y = y, r
    return fp_make_monic(x, p)


def fp_deriv(a: list[int], p: int) -> list[int]:
    if len(a) <= 1:
        return []
    return fp_trim([(i * a[i]) % p for i in range(1, len(a))], p)


def build_frobenius_matrix(h: list[int], p: int) -> Any:
    """Build exact int64 matrix M where column j is (x^p)^j mod h in F_p[x]."""
    d = len(h) - 1
    if d * (p - 1) * (p - 1) >= (1 << 62):
        msg = f"int64 overflow risk in Frobenius matrix for d={d}, p={p}"
        raise ValueError(msg)
    ctx = FpModContext(h, p)
    xp = ctx.pow_poly([0, 1], p)
    mat = np.zeros((d, d), dtype=np.int64)
    cur = [1]
    for j in range(d):
        if cur:
            mat[: len(cur), j] = cur
        if j + 1 < d:
            cur = ctx.rem(fp_mul(cur, xp, p))
    return mat


def apply_frobenius(mat: Any, poly: list[int], d: int, p: int) -> list[int]:
    """Compute poly(x^p) mod h via exact int64 matrix-vector multiplication mod p."""
    vec = np.zeros(d, dtype=np.int64)
    if poly:
        vec[: len(poly)] = poly
    out_arr = (mat @ vec) % p
    out = [int(v) for v in out_arr.tolist()]
    while out and out[-1] == 0:
        out.pop()
    return out


def ddf_mod_p(coeffs: list[int], p: int) -> dict[str, Any]:
    """Run square-free check and exact distinct-degree factorization in F_p[x]."""
    if not GMP.is_prime(p):
        return {"ok": False, "reason": "not_prime", "prime": p}
    if coeffs[-1] % p == 0:
        return {"ok": False, "reason": "divides_leading_coeff", "prime": p}

    f = fp_make_monic(fp_trim(coeffs, p), p)
    deg = len(f) - 1
    if deg != len(coeffs) - 1:
        return {"ok": False, "reason": "degree_drop", "prime": p}

    fp = fp_deriv(f, p)
    g_sf = fp_gcd(f, fp, p)
    if len(g_sf) != 1:
        return {
            "ok": False,
            "reason": "not_squarefree_mod_p",
            "prime": p,
            "gcd_degree": len(g_sf) - 1,
        }

    h = f
    ctx = FpModContext(h, p)
    frob_mat = build_frobenius_matrix(f, p)
    x_poly = [0, 1]
    g_full = [0, 1]  # Always x^{p^k} mod f; reducing mod h gives x^{p^k} mod h since h | f
    degrees: list[int] = []
    k = 1
    batch_size = 16
    while len(h) - 1 >= 2 * k:
        d_h = len(h) - 1
        max_k_batch = min(k + batch_size - 1, d_h // 2)
        prod = [1]
        g_cur = g_full
        batch_gs: list[tuple[int, list[int]]] = []
        for kj in range(k, max_k_batch + 1):
            g_cur = apply_frobenius(frob_mat, g_cur, deg, p)
            batch_gs.append((kj, g_cur))
            g_mod_h = ctx.rem(g_cur)
            diff = fp_sub(g_mod_h, x_poly, p)
            prod = ctx.rem(fp_mul(prod, diff, p))
        g_batch = fp_gcd(prod, h, p)
        if len(g_batch) == 1:
            g_full = g_cur
            k = max_k_batch + 1
            continue
        for kj, g_step in batch_gs:
            g_full = g_step
            if len(h) - 1 < 2 * kj:
                k = kj + 1
                break
            g_mod_h = ctx.rem(g_step)
            diff = fp_sub(g_mod_h, x_poly, p)
            dk = fp_gcd(diff, h, p)
            if len(dk) > 1:
                dk_deg = len(dk) - 1
                if dk_deg % kj != 0:
                    msg = f"DDF invariant violated at p={p}, k={kj}, dk_deg={dk_deg}"
                    raise RuntimeError(msg)
                mult = dk_deg // kj
                degrees.extend([kj] * mult)
                h, rem = fp_divmod_schoolbook(h, dk, p)
                if rem:
                    msg = f"Nonzero division remainder in DDF at p={p}, k={kj}"
                    raise RuntimeError(msg)
                h = fp_make_monic(h, p)
                if len(h) > 1:
                    ctx = FpModContext(h, p)
            k = kj + 1
    if len(h) > 1:
        degrees.append(len(h) - 1)
    degrees.sort()
    if sum(degrees) != deg:
        msg = f"Degree sum mismatch at p={p}: {sum(degrees)} != {deg}"
        raise RuntimeError(msg)

    # Subset-sum bitmask of possible rational factor degrees.
    mask = 1
    for d_i in degrees:
        mask |= mask << d_i

    # Check if there is a prime cycle > deg/2 and <= deg - 3.
    long_prime_cycles = [
        d_i for d_i in degrees if d_i * 2 > deg and d_i <= deg - 3 and bool(GMP.is_prime(d_i))
    ]
    parity = (deg - len(degrees)) % 2

    return {
        "ok": True,
        "prime": p,
        "degree": deg,
        "factor_degrees": degrees,
        "factor_count": len(degrees),
        "subset_mask": mask,
        "odd_permutation": parity == 1,
        "long_prime_cycle": long_prime_cycles[0] if long_prime_cycles else None,
    }


def check_polynomial_case(
    label: str,
    coeffs: list[int],
    *,
    center_str: str,
    radius_str: str,
    claimed_real_roots: int,
    claimed_root_index: int,
    author_primes: list[int],
    house_exact_str: str | None,
    fresh_start_prime: int = 2003,
) -> dict[str, Any]:
    """Complete clean-room verification of one polynomial."""
    t0 = time.perf_counter()
    deg = len(coeffs) - 1
    content = math.gcd(*coeffs)
    is_primitive = content == 1
    leading_sign = 1 if coeffs[-1] > 0 else -1
    height_digits = max(len(str(abs(c))) for c in coeffs)

    # 1. Local root isolation on claimed interval [center - radius, center + radius]
    center = Fraction(center_str)
    radius = Fraction(radius_str)
    lo = center - radius
    hi = center + radius
    s_lo = eval_poly_sign_rational(coeffs, lo)
    s_hi = eval_poly_sign_rational(coeffs, hi)
    local_q = mobius_transform_poly(coeffs, lo, hi)
    local_var = sign_variations(local_q)

    # Also prove P'(x) != 0 on [lo, hi] via rigorous mpmath.iv interval arithmetic.
    mpmath.mp.dps = 180
    IV.dps = 180
    iv_lo = IV.mpf(lo.numerator) / IV.mpf(lo.denominator)
    iv_hi = IV.mpf(hi.numerator) / IV.mpf(hi.denominator)
    iv_box = IV.mpf([iv_lo.a, iv_hi.b])
    deriv_coeffs = [i * coeffs[i] for i in range(1, len(coeffs))]
    iv_dp = IV.mpf(deriv_coeffs[-1])
    for k in range(len(deriv_coeffs) - 2, -1, -1):
        iv_dp = iv_dp * iv_box + IV.mpf(deriv_coeffs[k])
    deriv_excludes_zero = bool((iv_dp.a > 0) or (iv_dp.b < 0))

    # 2. Global exact real-root enumeration via clean-room Mobius-Descartes
    t_iso0 = time.perf_counter()
    all_intervals = isolate_all_real_roots_descartes(coeffs)
    t_iso = time.perf_counter() - t_iso0
    found_root_indices = [
        idx + 1 for idx, (a_i, b_i) in enumerate(all_intervals) if not (b_i <= lo or hi <= a_i)
    ]
    # Narrow overlapping interval if needed to confirm unique match inside (lo, hi).
    # Since local_var == 1 and global intervals cover all roots disjointly, check exact match:
    exact_match_index: int | None = None
    if len(found_root_indices) == 1:
        idx = found_root_indices[0]
        a_i, b_i = all_intervals[idx - 1]
        # Verify intersection (max(a_i, lo), min(b_i, hi)) has sign change.
        inter_lo = max(a_i, lo)
        inter_hi = min(b_i, hi)
        if (
            eval_poly_sign_rational(coeffs, inter_lo)
            * eval_poly_sign_rational(coeffs, inter_hi)
            < 0
        ):
            exact_match_index = idx
    elif len(found_root_indices) > 1:
        # Refine overlapping intervals until only one overlaps [lo, hi].
        matched: list[int] = []
        for idx in found_root_indices:
            a_i, b_i = all_intervals[idx - 1]
            inter_lo = max(a_i, lo)
            inter_hi = min(b_i, hi)
            if (
                inter_lo < inter_hi
                and sign_variations(mobius_transform_poly(coeffs, inter_lo, inter_hi)) == 1
            ):
                matched.append(idx)
        if len(matched) == 1:
            exact_match_index = matched[0]

    # 3. Comparison with standing main rational upper bound (if provided)
    house_cmp: dict[str, Any] | None = None
    if house_exact_str is not None:
        r_house = Fraction(house_exact_str)
        # Rigorous comparison: is r_house > hi, or inside [lo, hi], or < lo?
        if r_house > hi:
            relation = "house_strictly_above_root"
        elif r_house < lo:
            relation = "house_strictly_below_root"
        else:
            s_r = eval_poly_sign_rational(coeffs, r_house)
            if s_r == 0:
                relation = "house_equals_root"
            elif s_r == s_hi:
                relation = "house_strictly_above_root"
            else:
                relation = "house_strictly_below_root"
        # Compute gap r_house - root to high precision using interval Newton on P
        iv_root = iv_box
        for _ in range(4):
            mid_pt = mpmath.mpf(iv_root.mid)
            iv_p_mid = IV.mpf(coeffs[-1])
            for k in range(len(coeffs) - 2, -1, -1):
                iv_p_mid = iv_p_mid * IV.mpf(mid_pt) + IV.mpf(coeffs[k])
            iv_dp_cur = IV.mpf(deriv_coeffs[-1])
            for k in range(len(deriv_coeffs) - 2, -1, -1):
                iv_dp_cur = iv_dp_cur * iv_root + IV.mpf(deriv_coeffs[k])
            newton = IV.mpf(mid_pt) - iv_p_mid / iv_dp_cur
            iv_root = IV.mpf([max(iv_root.a, newton.a), min(iv_root.b, newton.b)])
        iv_house = IV.mpf(r_house.numerator) / IV.mpf(r_house.denominator)
        iv_gap = iv_house - iv_root
        house_cmp = {
            "relation": relation,
            "root_80_digits": mpmath.nstr(mpmath.mpf(iv_root.mid), 80),
            "root_interval_width": mpmath.nstr(mpmath.mpf(iv_root.delta), 10),
            "gap_house_minus_root": mpmath.nstr(mpmath.mpf(iv_gap.mid), 20),
            "gap_interval_width": mpmath.nstr(mpmath.mpf(iv_gap.delta), 10),
            "gap_strictly_positive": bool(iv_gap.a > 0),
        }

    # 4. Author witness primes check (irreducibility + Galois S_d)
    t_gal0 = time.perf_counter()
    author_results: list[dict[str, Any]] = []
    author_mask = (1 << (deg + 1)) - 1
    author_long_cycle: dict[str, Any] | None = None
    author_odd: dict[str, Any] | None = None
    for p in sorted(set(author_primes)):
        r = ddf_mod_p(coeffs, p)
        if not r["ok"]:
            msg = f"Author witness prime {p} failed for {label}: {r}"
            raise RuntimeError(msg)
        author_mask &= r["subset_mask"]
        rec = {
            "prime": p,
            "factor_degrees": r["factor_degrees"],
            "factor_count": r["factor_count"],
            "odd_permutation": r["odd_permutation"],
            "long_prime_cycle": r["long_prime_cycle"],
        }
        author_results.append(rec)
        if r["long_prime_cycle"] is not None and author_long_cycle is None:
            author_long_cycle = rec
        if r["odd_permutation"] and author_odd is None:
            author_odd = rec

    target_irred_mask = 1 | (1 << deg)
    author_irred_proved = author_mask == target_irred_mask
    author_galois_sd = (
        author_irred_proved and (author_long_cycle is not None) and (author_odd is not None)
    )

    # 5. Independently discovered fresh primes (disjoint from author primes)
    author_set = set(author_primes)
    fresh_results: list[dict[str, Any]] = []
    fresh_mask = (1 << (deg + 1)) - 1
    fresh_long_cycle: dict[str, Any] | None = None
    fresh_odd: dict[str, Any] | None = None
    cand = fresh_start_prime
    scanned = 0
    while (
        fresh_mask != target_irred_mask or fresh_long_cycle is None or fresh_odd is None
    ) and scanned < 80:
        cand = int(GMP.next_prime(cand))
        if cand in author_set:
            continue
        r = ddf_mod_p(coeffs, cand)
        if not r["ok"]:
            continue
        scanned += 1
        useful = False
        new_mask = fresh_mask & r["subset_mask"]
        if new_mask != fresh_mask:
            fresh_mask = new_mask
            useful = True
        if fresh_long_cycle is None and r["long_prime_cycle"] is not None:
            fresh_long_cycle = {
                "prime": cand,
                "factor_degrees": r["factor_degrees"],
                "long_prime_cycle": r["long_prime_cycle"],
            }
            useful = True
        if fresh_odd is None and r["odd_permutation"]:
            fresh_odd = {
                "prime": cand,
                "factor_degrees": r["factor_degrees"],
                "factor_count": r["factor_count"],
            }
            useful = True
        if useful:
            fresh_results.append(
                {
                    "prime": cand,
                    "factor_degrees": r["factor_degrees"],
                    "factor_count": r["factor_count"],
                    "odd_permutation": r["odd_permutation"],
                    "long_prime_cycle": r["long_prime_cycle"],
                }
            )
    t_gal = time.perf_counter() - t_gal0

    fresh_irred_proved = fresh_mask == target_irred_mask
    fresh_galois_sd = (
        fresh_irred_proved and (fresh_long_cycle is not None) and (fresh_odd is not None)
    )

    elapsed = time.perf_counter() - t0
    return {
        "label": label,
        "degree": deg,
        "coefficients_count": len(coeffs),
        "content": content,
        "is_primitive": is_primitive,
        "leading_sign": leading_sign,
        "height_digits": height_digits,
        "local_isolation": {
            "center_prefix": center_str[:50],
            "radius": radius_str,
            "endpoint_signs": [s_lo, s_hi],
            "descartes_sign_variations": local_var,
            "derivative_excludes_zero_on_interval": deriv_excludes_zero,
            "unique_simple_root_proved": (s_lo * s_hi < 0)
            and (local_var == 1)
            and deriv_excludes_zero,
        },
        "global_real_roots": {
            "claimed_total": claimed_real_roots,
            "verified_total": len(all_intervals),
            "claimed_index": claimed_root_index,
            "verified_index": exact_match_index,
            "matches_claim": (len(all_intervals) == claimed_real_roots)
            and (exact_match_index == claimed_root_index),
            "isolation_seconds": round(t_iso, 3),
        },
        "house_comparison": house_cmp,
        "author_primes_check": {
            "irreducible_over_Q": author_irred_proved,
            "galois_group_S_d": author_galois_sd,
            "long_prime_cycle": author_long_cycle,
            "odd_permutation": author_odd,
            "primes": author_results,
        },
        "fresh_primes_check": {
            "primes_scanned": scanned,
            "irreducible_over_Q": fresh_irred_proved,
            "galois_group_S_d": fresh_galois_sd,
            "long_prime_cycle": fresh_long_cycle,
            "odd_permutation": fresh_odd,
            "witness_primes": fresh_results,
        },
        "galois_seconds": round(t_gal, 3),
        "total_seconds": round(elapsed, 3),
    }


def parse_chang_svg_polynomial(svg_path: Path) -> list[int]:
    """Parse Allen Chang's Mathematica Root[...] polynomial directly from original.svg."""
    text = svg_path.read_text(encoding="utf-8")
    m = re.search(r"s\s*=\s*Root\[(.*?)\s*,\s*(\d+)\]", text, re.DOTALL)
    if not m:
        msg = "Could not locate s = Root[..., k] in original.svg"
        raise ValueError(msg)
    expr = re.sub(r"\s+", "", m.group(1)).rstrip("&")
    # Parse sum of terms like +123*#1^45 or -456#1^2 or +789#1 or -123
    terms = re.findall(r"[+-]?[^+-]+", expr)
    coeff_map: dict[int, int] = {}
    for term in terms:
        if "#1^" in term:
            c_str, exp_str = term.split("#1^")
            exp = int(exp_str)
        elif "#1" in term:
            c_str = term.split("#1")[0]
            exp = 1
        else:
            c_str = term
            exp = 0
        c_str = c_str.rstrip("*")
        if c_str in ("", "+"):
            c_val = 1
        elif c_str == "-":
            c_val = -1
        else:
            c_val = int(c_str)
        coeff_map[exp] = coeff_map.get(exp, 0) + c_val
    max_deg = max(coeff_map)
    return [coeff_map.get(i, 0) for i in range(max_deg + 1)]


def load_house_exact_side(n: int) -> str:
    """Read standing verified_upper_bound.exact_form from packing/frontier/n-{n:03d}.md."""
    case_path = REPO_ROOT / "packing" / "frontier" / f"n-{n:03d}.md"
    raw = case_path.read_text(encoding="utf-8")
    parts = raw.split("---", 2)
    fm = yaml.safe_load(parts[1])
    return str(fm["packing"]["verified_upper_bound"]["exact_form"])


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def run_negative_controls(
    sample_coeffs: list[int], center_str: str, radius_str: str
) -> dict[str, Any]:
    """Run adversarial negative controls against the exact same clean-room checkers."""
    controls: dict[str, Any] = {}

    # 1. Non-primitive control: 2 * P(x)
    doubled = [2 * c for c in sample_coeffs]
    controls["non_primitive_2P_rejected"] = math.gcd(*doubled) != 1

    # 2. Mutated coefficient control: shift a_0 by ~10^-60 of |a_0| (large enough to
    # move the root outside radius 1e-70 despite ~300-digit coefficient height).
    mutated = list(sample_coeffs)
    delta_c0 = max(1, abs(sample_coeffs[0]) // (10**60))
    mutated[0] += delta_c0
    c_frac = Fraction(center_str)
    r_frac = Fraction(radius_str)
    s_lo = eval_poly_sign_rational(mutated, c_frac - r_frac)
    s_hi = eval_poly_sign_rational(mutated, c_frac + r_frac)
    mut_var = sign_variations(mobius_transform_poly(mutated, c_frac - r_frac, c_frac + r_frac))
    controls["mutated_coeff_fails_isolation"] = (s_lo * s_hi >= 0) and (mut_var == 0)

    # 3. Reducible control: (x + 1) * P(x) must NOT be proved irreducible
    reducible = zz_mul([1, 1], sample_coeffs)
    deg_red = len(reducible) - 1
    mask = (1 << (deg_red + 1)) - 1
    for p in (2003, 2011, 2017, 2027, 2029):
        r = ddf_mod_p(reducible, p)
        if r["ok"]:
            mask &= r["subset_mask"]
    controls["reducible_x_plus_1_times_P_refused"] = (mask != (1 | (1 << deg_red))) and bool(
        mask & (1 << 1)
    )

    # 4. Bad prime dividing leading coefficient must be rejected.
    # Scale leading coeff by 1009 so p=1009 divides the leading coefficient.
    scaled_lead = list(sample_coeffs)
    scaled_lead[-1] *= 1009
    bad_lead_res = ddf_mod_p(scaled_lead, 1009)
    controls["prime_dividing_leading_coeff_refused"] = (not bad_lead_res["ok"]) and (
        bad_lead_res["reason"] == "divides_leading_coeff"
    )

    # 5. Repeated-factor polynomial (x^2 + 3x + 5)^2 must be rejected as non-squarefree mod p
    sq_poly = zz_mul([5, 3, 1], [5, 3, 1])
    bad_sf = ddf_mod_p(sq_poly, 2003)
    controls["non_squarefree_mod_p_refused"] = (not bad_sf["ok"]) and (
        bad_sf["reason"] == "not_squarefree_mod_p"
    )

    # 6. Wrong shifted interval must be rejected (zero roots)
    shift = Fraction(1, 10**50)
    wrong_lo = c_frac + shift
    wrong_hi = c_frac + 2 * shift
    w_s_lo = eval_poly_sign_rational(sample_coeffs, wrong_lo)
    w_s_hi = eval_poly_sign_rational(sample_coeffs, wrong_hi)
    w_var = sign_variations(mobius_transform_poly(sample_coeffs, wrong_lo, wrong_hi))
    controls["wrong_interval_refused"] = (w_s_lo * w_s_hi > 0) and (w_var == 0)

    controls["all_controls_passed"] = all(controls.values())
    return controls


def main() -> None:
    t_start = time.perf_counter()

    # Provenance checks
    zip1 = SOURCE_REPO / "attachments" / "exact-83-84-86.zip"
    zip2 = SOURCE_REPO / "attachments" / "exact-157-degree-734.zip"
    svg83 = EXTRACT_ROOT / "zip1128" / "n83" / "original.svg"
    kingbird_pin_sha = "8f3274fa8ddd2c348eda4dc50e4c298438cc95afbd8d94b70bf693e53bb5020c"

    provenance: dict[str, Any] = {
        "exact_83_84_86_zip": {
            "bytes": zip1.stat().st_size,
            "sha256": sha256_file(zip1),
            "matches_source_sha256sums": sha256_file(zip1)
            == "dc1e456c7e1ecb9e970c24752a7a6e0c443c6f42f922c35680b05c313bb20d19",
        },
        "exact_157_degree_734_zip": {
            "bytes": zip2.stat().st_size,
            "sha256": sha256_file(zip2),
            "matches_source_sha256sums": sha256_file(zip2)
            == "6d7dd304b79fb2291593f54092c66427bed67bcabba92a898a0243a00e5f1f51",
        },
        "n83_original_svg": {
            "bytes": svg83.stat().st_size,
            "sha256": sha256_file(svg83),
            "matches_repo_kingbird_pin": sha256_file(svg83) == kingbird_pin_sha,
        },
    }

    # Load all polynomials and cross-check n=83 against SVG and n=157 candidate-S.json.
    p83 = json.loads((EXTRACT_ROOT / "zip1128/n83/side-polynomial.json").read_text())
    p83_coeffs = [int(c) for c in p83["coefficients_ascending"]]
    svg83_coeffs = parse_chang_svg_polynomial(svg83)
    svg83_match_exact = p83_coeffs == svg83_coeffs or p83_coeffs == [-c for c in svg83_coeffs]
    svg83_sign = (
        1
        if p83_coeffs == svg83_coeffs
        else (-1 if p83_coeffs == [-c for c in svg83_coeffs] else 0)
    )
    provenance["n83_svg_polynomial_matches_side_json"] = svg83_match_exact
    provenance["n83_svg_sign_relation"] = svg83_sign

    p84 = json.loads((EXTRACT_ROOT / "zip1128/n84_n86/84/side-polynomial.json").read_text())
    p84_coeffs = [int(c) for c in p84["coefficients_ascending"]]

    p86 = json.loads((EXTRACT_ROOT / "zip1128/n84_n86/86/side-polynomial.json").read_text())
    p86_coeffs = [int(c) for c in p86["coefficients_ascending"]]

    p157 = json.loads((EXTRACT_ROOT / "zip1129/side-polynomial.json").read_text())
    p157_coeffs = [int(c) for c in p157["coefficients_ascending"]]
    cand_s = json.loads((EXTRACT_ROOT / "zip1129/single-side/candidate-S.json").read_text())
    cand_s_coeffs = [int(c) for c in cand_s["num"]]
    provenance["n157_candidate_S_matches_side_json"] = p157_coeffs == cand_s_coeffs

    p157_ang = json.loads((EXTRACT_ROOT / "zip1129/angle-polynomial.json").read_text())
    p157_ang_coeffs = [int(c) for c in p157_ang["coefficients_ascending"]]

    # Author witness primes extracted from the data JSONs
    def collect_primes(mod_json: dict[str, Any]) -> list[int]:
        ps = [int(x["prime"]) for x in mod_json["irreducibility"]]
        ps.append(int(mod_json["large_prime_cycle"]["prime"]))
        ps.append(int(mod_json["odd_permutation"]["prime"]))
        return ps

    m83 = json.loads((EXTRACT_ROOT / "zip1128/n83/83-modular.json").read_text())
    m84 = json.loads((EXTRACT_ROOT / "zip1128/n84_n86/84/galois-witness.json").read_text())
    m86 = json.loads((EXTRACT_ROOT / "zip1128/n84_n86/86/galois-witness.json").read_text())
    m157 = json.loads((EXTRACT_ROOT / "zip1129/side-group.json").read_text())
    m157_ang = json.loads((EXTRACT_ROOT / "zip1129/angle-group.json").read_text())

    cases_spec = [
        (
            "n83_side",
            p83_coeffs,
            p83["center"],
            p83["radius"],
            52,
            27,
            collect_primes(m83),
            load_house_exact_side(83),
        ),
        (
            "n84_side",
            p84_coeffs,
            p84["center"],
            p84["radius"],
            18,
            5,
            collect_primes(m84),
            load_house_exact_side(84),
        ),
        (
            "n86_side",
            p86_coeffs,
            p86["center"],
            p86["radius"],
            20,
            4,
            collect_primes(m86),
            load_house_exact_side(86),
        ),
        (
            "n157_side",
            p157_coeffs,
            p157["center"],
            p157["radius"],
            44,
            27,
            collect_primes(m157),
            load_house_exact_side(157),
        ),
        (
            "n157_angle_u",
            p157_ang_coeffs,
            p157_ang["center"],
            p157_ang["radius"],
            44,
            25,
            collect_primes(m157_ang),
            None,
        ),
    ]

    results: dict[str, Any] = {}
    for label, coeffs, ctr, rad, n_real, idx, aprimes, house in cases_spec:
        sys.stdout.write(f"Verifying {label} (deg {len(coeffs) - 1})...\n")
        sys.stdout.flush()
        res = check_polynomial_case(
            label,
            coeffs,
            center_str=ctr,
            radius_str=rad,
            claimed_real_roots=n_real,
            claimed_root_index=idx,
            author_primes=aprimes,
            house_exact_str=house,
        )
        results[label] = res
        gr = res["global_real_roots"]
        sys.stdout.write(
            f"  done in {res['total_seconds']}s: "
            f"primitive={res['is_primitive']}, "
            f"roots={gr['verified_index']}/{gr['verified_total']}, "
            f"author_Sd={res['author_primes_check']['galois_group_S_d']}, "
            f"fresh_Sd={res['fresh_primes_check']['galois_group_S_d']}\n"
        )
        sys.stdout.flush()

    sys.stdout.write("Running negative controls on n86_side...\n")
    controls = run_negative_controls(p86_coeffs, p86["center"], p86["radius"])
    sys.stdout.write(f"  negative controls: {controls}\n")

    receipt = {
        "schema": "clean-room-poly-galois-roots-v1",
        "elapsed_seconds": round(time.perf_counter() - t_start, 3),
        "provenance": provenance,
        "cases": results,
        "negative_controls": controls,
    }
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    sys.stdout.write(f"Wrote receipt to {OUT_PATH} in {receipt['elapsed_seconds']}s\n")


if __name__ == "__main__":
    main()
