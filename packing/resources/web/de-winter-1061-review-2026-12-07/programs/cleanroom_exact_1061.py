"""Clean-room exact number-field and side-relation verifier for #1061 (think-l9fk).

Independent clean-room implementation (no imports from sqpack or devtools).
Verifies directly from the retained gzipped JSON files under
packing/resources/web/de-winter-1060-1063-2026-11-21/algebraic/:

1. SHA-256 custody against acquisition.json for all 12 files (11 requested counts
   109, 129, 172, 175, 199, 237, 262, 268, 269, 292, 295 plus dependency-only 259).
2. Exact synthetic self-tests (Q(sqrt(2)) geometry, irreducibility, root isolation,
   shifted-polynomial identity and negative controls).
3. For all 12 counts, including degree-44 n = 109 (read directly without the
   maintained reader's 8 MB decompressed ceiling):
   - Primitive polynomial check and irreducibility over Q via modular prime
     certificates (sympy.polys.galoistools.gf_irreducible_p) for both field.f and S.poly.
   - Exact rational endpoint sign change + 1000-bit outward-rounded derivative sign
     constancy proving unique real roots of field.f on field.t_interval and S.poly on
     S.interval.
   - Exact rational bisection of field.t_interval to width < 1e-120.
   - Exact composition identity S.poly(S.in_K) == 0 mod field.f in Q[t]/(f) and strict
     containment S.in_K(t_refined) subset S.interval.
   - Exact unit-norm check cos^2 + sin^2 == 1 mod f and 1 + u^2 > 0 for every distinct
     orientation u.
   - Full zero-tolerance, no-distance-filter geometry check over all 4N wall inequalities
     and all N*(N-1)/2 unordered pairs using outward-rounded mpmath.iv corner projections
     escalated to exact Q[t]/(f) arithmetic proving every wall contact and every pair
     contact identically zero mod f.
   - Five whole-configuration negative controls on every full N-square configuration:
     side_shrunk_1e-30, duplicate_square, outside_wall_1e-30,
     contact_pair_overlap_1e-30, and reversed_tilt_sense.
4. Exact algebraic verification of the three construction-side relations
   L199 = L172 + 1, L268 = L129 + 5, and L292 = L259 + 1 (exact shifted minimal
   polynomial equality + unique-root isolating interval containment), plus negative
   controls.
"""

from __future__ import annotations

import gzip
import hashlib
import json
import math
import pathlib
import sys
import time
from contextlib import contextmanager
from typing import Any, Iterator

import gmpy2
from gmpy2 import mpq, mpz
import mpmath
from sympy import QQ, ZZ, Poly, Symbol, nextprime
from sympy.polys.galoistools import gf_irreducible_p


@contextmanager
def iv_workprec(prec: int) -> Iterator[None]:
    prev = mpmath.iv.prec
    mpmath.iv.prec = prec
    try:
        yield
    finally:
        mpmath.iv.prec = prev

COUNTS_ALL: tuple[int, ...] = (109, 129, 172, 175, 199, 237, 259, 262, 268, 269, 292, 295)
DEPENDENCY_ONLY: frozenset[int] = frozenset({259})
RELATIONS: tuple[tuple[int, int, int], ...] = (
    (172, 199, 1),
    (129, 268, 5),
    (259, 292, 1),
)

# Exact element of Q[t]/(f): (coeffs_asc, denom) representing (sum_k coeffs[k] t^k) / denom
# with len(coeffs) <= deg(f), denom > 0, and gcd(denom, *coeffs) == 1 (or ([], 1) for 0).
FieldElem = tuple[list[Any], Any]


def log(msg: str) -> None:
    sys.stdout.write(msg + "\n")
    sys.stdout.flush()


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def poly_trim_z(coeffs: list[Any]) -> list[Any]:
    end = len(coeffs)
    while end > 0 and coeffs[end - 1] == 0:
        end -= 1
    return coeffs[:end]


def poly_gcd_list(vals: list[Any], init: Any = None) -> Any:
    g = mpz(0) if init is None else mpz(abs(init))
    for v in vals:
        if v:
            g = gmpy2.gcd(g, abs(v))
            if g == 1:
                return mpz(1)
    return g


def poly_primitive_sign(coeffs_asc: list[Any]) -> tuple[list[Any], Any]:
    c = poly_trim_z([mpz(x) for x in coeffs_asc])
    if not c:
        return [], mpz(0)
    g = poly_gcd_list(c)
    if c[-1] < 0:
        g = -g
    return [x // g for x in c], g


def find_irreducibility_prime(coeffs_asc: list[Any], max_primes: int = 300) -> int | None:
    """Return a prime p with p not dividing lc(f) such that f mod p is irreducible."""
    c = poly_trim_z([int(x) for x in coeffs_asc])
    if len(c) <= 1:
        return None
    if len(c) == 2:
        return 2 if c[1] % 2 != 0 else 3
    # Content must be 1 for Gauss's lemma to lift irreducibility from F_p to Z[t] -> Q[t].
    g = 0
    for v in c:
        g = math.gcd(g, abs(v))
    if g != 1:
        return None
    desc = list(reversed(c))
    p = 2
    for _ in range(max_primes):
        if desc[0] % p != 0:
            mod_desc = [v % p for v in desc]
            if gf_irreducible_p(mod_desc, p, ZZ):
                return int(p)
        p = int(nextprime(p))
    return None


def eval_zpoly_at_mpq_sign(coeffs_asc: list[Any], x: Any) -> int:
    """Exact sign of f(p/q) = (sum c_k p^k q^(d-k)) / q^d using pure mpz Horner."""
    p = x.numerator
    q = x.denominator
    acc = mpz(0)
    q_pow = mpz(1)
    # Reverse Horner with homogenization: acc = acc * p + c_k * q^(d-k)
    d = len(coeffs_asc) - 1
    acc = coeffs_asc[d]
    for k in range(d - 1, -1, -1):
        q_pow *= q
        acc = acc * p + coeffs_asc[k] * q_pow
    # Since q > 0, q^d > 0, sign(f(p/q)) == sign(acc)
    if acc > 0:
        return 1
    if acc < 0:
        return -1
    return 0


def mpq_to_iv(x: Any, iv_ctx: Any) -> Any:
    """Convert exact mpq to a rigorous outward-rounded mpmath.iv interval."""
    return iv_ctx.mpf(int(x.numerator)) / iv_ctx.mpf(int(x.denominator))


def zpoly_deriv(coeffs_asc: list[Any]) -> list[Any]:
    return [coeffs_asc[k] * k for k in range(1, len(coeffs_asc))]


def eval_zpoly_iv(coeffs_asc: list[Any], x_iv: Any, iv_ctx: Any) -> Any:
    """Horner evaluation of integer polynomial over outward-rounded mpmath.iv."""
    acc = iv_ctx.mpf(0)
    for c in reversed(coeffs_asc):
        acc = acc * x_iv + iv_ctx.mpf(int(c))
    return acc


def eval_deriv_enclosure_iv(
    coeffs_asc: list[Any],
    lo: Any,
    hi: Any,
    prec: int = 1200,
) -> tuple[int, tuple[str, str], str]:
    """Prove f'(x) != 0 on [lo, hi] via outward-rounded mpmath.iv (direct or centered Taylor)."""
    d1 = zpoly_deriv(coeffs_asc)
    d2 = zpoly_deriv(d1)
    d3 = zpoly_deriv(d2)
    mid = (lo + hi) / 2
    half_w = (hi - lo) / 2

    with iv_workprec(prec):
        lo_iv = mpq_to_iv(lo, mpmath.iv)
        hi_iv = mpq_to_iv(hi, mpmath.iv)
        bracket_iv = mpmath.iv.mpf([lo_iv.a, hi_iv.b])
        mid_iv = mpq_to_iv(mid, mpmath.iv)
        hw_iv = mpq_to_iv(half_w, mpmath.iv)
        delta_iv = mpmath.iv.mpf([-hw_iv.b, hw_iv.b])

        # Method 1: direct Horner on [lo, hi]
        e1 = eval_zpoly_iv(d1, bracket_iv, mpmath.iv)
        if e1.a > 0:
            return 1, (f"{float(e1.a):.6e}", f"{float(e1.b):.6e}"), "direct-horner"
        if e1.b < 0:
            return -1, (f"{float(e1.a):.6e}", f"{float(e1.b):.6e}"), "direct-horner"

        # Method 2: 1st-order centered Taylor f'(x) in f'(m) + f''([lo, hi]) * [-h, h]
        e2 = eval_zpoly_iv(d1, mid_iv, mpmath.iv) + eval_zpoly_iv(d2, bracket_iv, mpmath.iv) * delta_iv
        if e2.a > 0:
            return 1, (f"{float(e2.a):.6e}", f"{float(e2.b):.6e}"), "centered-taylor-1"
        if e2.b < 0:
            return -1, (f"{float(e2.a):.6e}", f"{float(e2.b):.6e}"), "centered-taylor-1"

        # Method 3: 2nd-order centered Taylor
        e3 = (
            eval_zpoly_iv(d1, mid_iv, mpmath.iv)
            + eval_zpoly_iv(d2, mid_iv, mpmath.iv) * delta_iv
            + mpmath.iv.mpf("0.5") * eval_zpoly_iv(d3, bracket_iv, mpmath.iv) * (delta_iv ** 2)
        )
        if e3.a > 0:
            return 1, (f"{float(e3.a):.6e}", f"{float(e3.b):.6e}"), "centered-taylor-2"
        if e3.b < 0:
            return -1, (f"{float(e3.a):.6e}", f"{float(e3.b):.6e}"), "centered-taylor-2"

        raise ValueError(f"derivative interval contains zero even with 2nd-order Taylor: {e3}")


def isolate_and_refine_root(
    coeffs_asc: list[Any],
    lo_str: str,
    hi_str: str,
    target_bits: int = 420,
    deriv_prec: int = 1200,
) -> dict[str, Any]:
    """Prove unique real root in (lo, hi) and refine via exact mpz bisection."""
    lo = mpq(lo_str)
    hi = mpq(hi_str)
    if lo >= hi:
        raise ValueError(f"invalid interval [{lo_str}, {hi_str}]")

    s_lo = eval_zpoly_at_mpq_sign(coeffs_asc, lo)
    s_hi = eval_zpoly_at_mpq_sign(coeffs_asc, hi)
    if s_lo == 0 or s_hi == 0 or s_lo * s_hi >= 0:
        raise ValueError(f"no strict sign change on interval: signs=({s_lo}, {s_hi})")

    deriv_sign, deriv_bounds, deriv_method = eval_deriv_enclosure_iv(
        coeffs_asc, lo, hi, prec=deriv_prec
    )

    # Refine via exact rational bisection keeping sign(f(lo)) == s_lo and sign(f(hi)) == s_hi.
    cur_lo = lo
    cur_hi = hi
    width_target = mpq(1, mpz(1) << target_bits)
    steps = 0
    while (cur_hi - cur_lo) > width_target:
        mid = (cur_lo + cur_hi) / 2
        s_mid = eval_zpoly_at_mpq_sign(coeffs_asc, mid)
        if s_mid == 0:
            raise ValueError("unexpected rational root of irreducible polynomial")
        if s_mid == s_lo:
            cur_lo = mid
        else:
            cur_hi = mid
        steps += 1

    return {
        "orig_lo": lo,
        "orig_hi": hi,
        "endpoint_signs": [s_lo, s_hi],
        "deriv_sign": deriv_sign,
        "deriv_method": deriv_method,
        "deriv_approx_bounds": list(deriv_bounds),
        "refined_lo": cur_lo,
        "refined_hi": cur_hi,
        "bisection_steps": steps,
    }


class NumberField:
    """Exact arithmetic in K = Q[t] / (f(t)) using common-denominator mpz polynomials."""

    def __init__(self, f_asc: list[Any]) -> None:
        self.f: list[Any] = [mpz(c) for c in poly_trim_z(f_asc)]
        self.deg: int = len(self.f) - 1
        if self.deg < 1:
            raise ValueError("field polynomial must have degree >= 1")
        self.lc: Any = self.f[-1]
        self._sym_t = Symbol("t")
        self._sym_f = Poly(list(reversed([int(c) for c in self.f])), self._sym_t, domain=QQ)

    def zero(self) -> FieldElem:
        return ([], mpz(1))

    def one(self) -> FieldElem:
        return ([mpz(1)], mpz(1))

    def from_mpq(self, q: Any) -> FieldElem:
        if q == 0:
            return ([], mpz(1))
        return ([mpz(q.numerator)], mpz(q.denominator))

    def normalize(self, coeffs: list[Any], denom: Any) -> FieldElem:
        c = poly_trim_z(coeffs)
        if not c:
            return ([], mpz(1))
        if denom < 0:
            denom = -denom
            c = [-x for x in c]
        g = poly_gcd_list(c, denom)
        if g > 1:
            denom = denom // g
            c = [x // g for x in c]
        return (c, denom)

    def parse_json_elem(self, raw: list[str]) -> FieldElem:
        qs = [mpq(s) for s in raw]
        # Reduce degree if needed
        while qs and qs[-1] == 0:
            qs.pop()
        if not qs:
            return ([], mpz(1))
        # Compute common denominator (LCM)
        denom = mpz(1)
        for q in qs:
            d = q.denominator
            if d != 1:
                denom = gmpy2.lcm(denom, d)
        coeffs = [q.numerator * (denom // q.denominator) for q in qs]
        return self.reduce(coeffs, denom)

    def reduce(self, coeffs: list[Any], denom: Any) -> FieldElem:
        """Reduce (sum coeffs[k] t^k) / denom modulo self.f exactly."""
        c = poly_trim_z([mpz(x) for x in coeffs])
        d_f = self.deg
        if len(c) <= d_f:
            return self.normalize(c, denom)
        lc = self.lc
        f = self.f
        cur_denom = mpz(denom)
        # Pseudo-division from highest term down to d_f
        while len(c) > d_f:
            top = c[-1]
            if top == 0:
                c.pop()
                continue
            shift = len(c) - 1 - d_f
            g = gmpy2.gcd(abs(top), abs(lc))
            mult_c = lc // g
            mult_f = top // g
            # Multiply c by mult_c, subtract mult_f * t^shift * f
            cur_denom *= mult_c
            if mult_c != 1:
                for i in range(len(c) - 1):
                    c[i] *= mult_c
            for j in range(d_f):
                c[shift + j] -= mult_f * f[j]
            c.pop()
            # Periodic gcd trim to keep numbers small
            while c and c[-1] == 0:
                c.pop()
            if c and (len(c) - d_f) % 4 == 0:
                gg = poly_gcd_list(c, cur_denom)
                if gg > 1:
                    cur_denom //= gg
                    c = [x // gg for x in c]
        return self.normalize(c, cur_denom)

    def add(self, a: FieldElem, b: FieldElem) -> FieldElem:
        ac, ad = a
        bc, bd = b
        if not ac:
            return b
        if not bc:
            return a
        g = gmpy2.gcd(ad, bd)
        ma = bd // g
        mb = ad // g
        nd = ad * ma
        n = max(len(ac), len(bc))
        out = [mpz(0)] * n
        for i in range(len(ac)):
            out[i] += ac[i] * ma
        for i in range(len(bc)):
            out[i] += bc[i] * mb
        return self.normalize(out, nd)

    def sub(self, a: FieldElem, b: FieldElem) -> FieldElem:
        bc, bd = b
        return self.add(a, ([-x for x in bc], bd))

    def neg(self, a: FieldElem) -> FieldElem:
        ac, ad = a
        return ([-x for x in ac], ad)

    def scale_mpq(self, a: FieldElem, q: Any) -> FieldElem:
        ac, ad = a
        if not ac or q == 0:
            return ([], mpz(1))
        num = q.numerator
        den = q.denominator
        return self.normalize([x * num for x in ac], ad * den)

    def mul(self, a: FieldElem, b: FieldElem) -> FieldElem:
        ac, ad = a
        bc, bd = b
        if not ac or not bc:
            return ([], mpz(1))
        na, nb = len(ac), len(bc)
        prod = [mpz(0)] * (na + nb - 1)
        for i, ai in enumerate(ac):
            if ai:
                for j, bj in enumerate(bc):
                    if bj:
                        prod[i + j] += ai * bj
        return self.reduce(prod, ad * bd)

    def inv(self, a: FieldElem) -> FieldElem:
        """Compute exact multiplicative inverse in Q[t]/(f) and verify a * a^-1 == 1."""
        ac, ad = a
        if not ac:
            raise ZeroDivisionError("cannot invert zero in number field")
        if len(ac) == 1:
            return self.normalize([ad], ac[0])
        # Use SymPy's exact QQ extended Euclidean algorithm
        a_poly = Poly(
            [QQ(int(c), int(ad)) for c in reversed(ac)],
            self._sym_t,
            domain=QQ,
        )
        inv_poly, _, g_poly = a_poly.gcdex(self._sym_f)
        if g_poly.degree() != 0:
            raise ZeroDivisionError("element not invertible modulo f")
        g0 = g_poly.nth(0)
        inv_poly = inv_poly.quo(Poly([g0], self._sym_t, domain=QQ))
        # Convert ascending coefficients back to FieldElem
        deg_inv = inv_poly.degree()
        raw_qs = [str(inv_poly.nth(k)) for k in range(deg_inv + 1)]
        res = self.parse_json_elem(raw_qs)
        # Explicit clean-room self-check: a * res == 1
        check = self.mul(a, res)
        if check != self.one():
            raise ValueError("inverse verification failed")
        return res

    def eval_zpoly_on_elem(self, poly_asc: list[Any], x: FieldElem) -> FieldElem:
        """Evaluate integer polynomial poly_asc at x in K using Horner's method."""
        acc = self.zero()
        for c in reversed(poly_asc):
            acc = self.mul(acc, x)
            if c != 0:
                acc = self.add(acc, ([mpz(c)], mpz(1)))
        return acc

    def eval_iv(self, a: FieldElem, t_powers_iv: list[Any], iv_ctx: Any) -> Any:
        """Evaluate FieldElem using precomputed outward-rounded powers of t_iv."""
        ac, ad = a
        if not ac:
            return iv_ctx.mpf(0)
        acc = iv_ctx.mpf(0)
        for k, c in enumerate(ac):
            if c != 0:
                acc += iv_ctx.mpf(int(c)) * t_powers_iv[k]
        return acc / iv_ctx.mpf(int(ad))


def precompute_t_powers(t_iv: Any, deg: int, iv_ctx: Any) -> list[Any]:
    powers = [iv_ctx.mpf(1)]
    for _ in range(1, deg):
        powers.append(powers[-1] * t_iv)
    return powers


def make_t_iv(lo: Any, hi: Any, prec: int) -> Any:
    with iv_workprec(prec):
        a = mpq_to_iv(lo, mpmath.iv)
        b = mpq_to_iv(hi, mpmath.iv)
        return mpmath.iv.mpf([a.a, b.b])


def compute_orientations(
    K: NumberField,
    squares_raw: list[dict[str, Any]],
    t_powers_hi: list[Any],
    hi_prec: int,
) -> tuple[list[tuple[FieldElem, FieldElem]], dict[str, Any]]:
    """Compute exact (cos_i, sin_i) in K for every square, verifying cos^2+sin^2 == 1."""
    cache: dict[tuple[str, ...], tuple[FieldElem, FieldElem]] = {}
    unique_nonrational_u = 0
    unique_rational_u = 0
    m_nonzero = 0

    for sq in squares_raw:
        u_key = tuple(sq["u"])
        if u_key not in cache:
            u_elem = K.parse_json_elem(sq["u"])
            if len(u_elem[0]) <= 1:
                unique_rational_u += 1
            else:
                unique_nonrational_u += 1
            u2 = K.mul(u_elem, u_elem)
            one = K.one()
            denom = K.add(one, u2)
            # Check 1 + u^2 > 0 rigorously
            with iv_workprec(hi_prec):
                d_iv = K.eval_iv(denom, t_powers_hi, mpmath.iv)
                if not (d_iv.a > 0):
                    raise ValueError(f"1 + u^2 not strictly positive: {d_iv}")
            inv_denom = K.inv(denom)
            c0 = K.mul(K.sub(one, u2), inv_denom)
            s0 = K.mul(K.scale_mpq(u_elem, mpq(2)), inv_denom)
            # Explicit exact unit-norm check: c0^2 + s0^2 == 1 mod f
            norm = K.add(K.mul(c0, c0), K.mul(s0, s0))
            if norm != one:
                raise ValueError("unit-norm identity cos^2 + sin^2 == 1 failed mod f")
            cache[u_key] = (c0, s0)

    out: list[tuple[FieldElem, FieldElem]] = []
    for sq in squares_raw:
        c0, s0 = cache[tuple(sq["u"])]
        m = int(sq["m"])
        if m != 0:
            m_nonzero += 1
        r = m % 4
        if r == 0:
            out.append((c0, s0))
        elif r == 1:
            out.append((K.neg(s0), c0))
        elif r == 2:
            out.append((K.neg(c0), K.neg(s0)))
        else:
            out.append((s0, K.neg(c0)))

    stats = {
        "distinct_u_total": len(cache),
        "distinct_u_rational": unique_rational_u,
        "distinct_u_nonrational": unique_nonrational_u,
        "m_nonzero_count": m_nonzero,
        "all_unit_norms_exact_mod_f": True,
    }
    return out, stats


def build_square_corners_exact(
    K: NumberField,
    x: FieldElem,
    y: FieldElem,
    c: FieldElem,
    s: FieldElem,
) -> list[tuple[FieldElem, FieldElem]]:
    """Return the 4 exact corners (cx, cy) of unit square centered at (x, y) with (c, s)."""
    half = mpq(1, 2)
    hc = K.scale_mpq(c, half)
    hs = K.scale_mpq(s, half)
    # e1/2 = (hc, hs), e2/2 = (-hs, hc)
    # 4 corners: center + s1 * e1/2 + s2 * e2/2 for s1, s2 in {-1, +1}
    corners: list[tuple[FieldElem, FieldElem]] = []
    for s1 in (-1, 1):
        for s2 in (-1, 1):
            dx = K.add(hc if s1 == 1 else K.neg(hc), K.neg(hs) if s2 == 1 else hs)
            dy = K.add(hs if s1 == 1 else K.neg(hs), hc if s2 == 1 else K.neg(hc))
            corners.append((K.add(x, dx), K.add(y, dy)))
    return corners


def narrow_iv(val_hi: Any, low_prec: int) -> Any:
    with iv_workprec(low_prec):
        return mpmath.iv.mpf([val_hi.a, val_hi.b])


def check_geometry_exact(
    K: NumberField,
    S_elem: FieldElem,
    squares_exact: list[tuple[FieldElem, FieldElem, FieldElem, FieldElem]],
    t_lo: Any,
    t_hi: Any,
    lo_prec: int = 90,
    hi_prec: int = 500,
    stop_on_violation: bool = False,
) -> dict[str, Any]:
    """Full zero-tolerance, no-distance-filter exact geometry verification in K = Q[t]/(f).

    Checks all 4N walls and all N*(N-1)/2 unordered pairs.
    Every non-contact wall/pair is proved strictly positive in outward-rounded mpmath.iv.
    Every contact wall/pair is proved identically zero mod f in exact Q[t]/(f) arithmetic.
    """
    n = len(squares_exact)
    t_iv_hi = make_t_iv(t_lo, t_hi, hi_prec)
    with iv_workprec(hi_prec):
        t_pow_hi = precompute_t_powers(t_iv_hi, K.deg, mpmath.iv)
        S_iv_hi = K.eval_iv(S_elem, t_pow_hi, mpmath.iv)
        S_iv_lo = narrow_iv(S_iv_hi, lo_prec)

        # Precompute high-precision and low-precision enclosures of centers, axes, and 4 corners.
        cx_hi: list[Any] = []
        cy_hi: list[Any] = []
        c_hi: list[Any] = []
        s_hi: list[Any] = []
        corners_hi: list[list[tuple[Any, Any]]] = []
        corners_lo: list[list[tuple[Any, Any]]] = []
        axes_lo: list[tuple[Any, Any]] = []

        half_hi = mpmath.iv.mpf("0.5")
        for x_e, y_e, c_e, s_e in squares_exact:
            xv = K.eval_iv(x_e, t_pow_hi, mpmath.iv)
            yv = K.eval_iv(y_e, t_pow_hi, mpmath.iv)
            cv = K.eval_iv(c_e, t_pow_hi, mpmath.iv)
            sv = K.eval_iv(s_e, t_pow_hi, mpmath.iv)
            cx_hi.append(xv)
            cy_hi.append(yv)
            c_hi.append(cv)
            s_hi.append(sv)
            hc = cv * half_hi
            hs = sv * half_hi
            ch: list[tuple[Any, Any]] = []
            cl: list[tuple[Any, Any]] = []
            for s1 in (-1, 1):
                for s2 in (-1, 1):
                    px = xv + (hc if s1 == 1 else -hc) + (-hs if s2 == 1 else hs)
                    py = yv + (hs if s1 == 1 else -hs) + (hc if s2 == 1 else -hc)
                    ch.append((px, py))
                    cl.append((narrow_iv(px, lo_prec), narrow_iv(py, lo_prec)))
            corners_hi.append(ch)
            corners_lo.append(cl)
            axes_lo.append((narrow_iv(cv, lo_prec), narrow_iv(sv, lo_prec)))

    # Lazily compute exact corners only for squares involved in exact contacts.
    exact_corners_cache: dict[int, list[tuple[FieldElem, FieldElem]]] = {}

    def get_exact_corners(idx: int) -> list[tuple[FieldElem, FieldElem]]:
        if idx not in exact_corners_cache:
            x_e, y_e, c_e, s_e = squares_exact[idx]
            exact_corners_cache[idx] = build_square_corners_exact(K, x_e, y_e, c_e, s_e)
        return exact_corners_cache[idx]

    # --- 1. WALL CHECKS (4N inequalities) ---
    walls_strict = 0
    walls_contact_exact = 0
    wall_violations = 0
    first_wall_contact: tuple[int, str] | None = None
    first_wall_violation: dict[str, Any] | None = None

    wall_names = ("left", "right", "bottom", "top")
    for i in range(n):
        ch = corners_hi[i]
        # Compute 4 margins for each corner at hi_prec
        with iv_workprec(hi_prec):
            wall_corner_margins = [
                [p[0] for p in ch],  # left: px >= 0
                [S_iv_hi - p[0] for p in ch],  # right: S - px >= 0
                [p[1] for p in ch],  # bottom: py >= 0
                [S_iv_hi - p[1] for p in ch],  # top: S - py >= 0
            ]
        for w_idx, w_name in enumerate(wall_names):
            ms = wall_corner_margins[w_idx]
            # Check if any corner is strictly negative -> violation
            if any(m.b < 0 for m in ms):
                wall_violations += 1
                if first_wall_violation is None:
                    first_wall_violation = {"square": i, "wall": w_name}
                if stop_on_violation:
                    return {
                        "valid": False,
                        "reason": "wall_violation",
                        "wall_violations": wall_violations,
                        "pair_overlaps": 0,
                        "first_wall_violation": first_wall_violation,
                    }
                continue
            # Check if all 4 corners are strictly positive -> strict non-contact
            if all(m.a > 0 for m in ms):
                walls_strict += 1
                continue
            # At least one corner straddles 0: verify exact Q[t]/(f) value for all straddling corners!
            ec = get_exact_corners(i)
            straddling_zero = False
            violated_exact = False
            for c_idx, m in enumerate(ms):
                if m.a > 0:
                    continue
                px_e, py_e = ec[c_idx]
                if w_idx == 0:
                    margin_e = px_e
                elif w_idx == 1:
                    margin_e = K.sub(S_elem, px_e)
                elif w_idx == 2:
                    margin_e = py_e
                else:
                    margin_e = K.sub(S_elem, py_e)
                if margin_e == K.zero():
                    straddling_zero = True
                else:
                    # Nonzero element of irreducible field K: refine precision to decide sign!
                    with iv_workprec(hi_prec * 2):
                        t_iv_2 = make_t_iv(t_lo, t_hi, hi_prec * 2)
                        t_pow_2 = precompute_t_powers(t_iv_2, K.deg, mpmath.iv)
                        m2 = K.eval_iv(margin_e, t_pow_2, mpmath.iv)
                        if m2.b < 0:
                            violated_exact = True
                        elif m2.a > 0:
                            pass
                        else:
                            raise ValueError(
                                f"undecided nonzero wall margin at square {i} wall {w_name}"
                            )
            if violated_exact:
                wall_violations += 1
                if first_wall_violation is None:
                    first_wall_violation = {"square": i, "wall": w_name}
                if stop_on_violation:
                    return {
                        "valid": False,
                        "reason": "wall_violation",
                        "wall_violations": wall_violations,
                        "pair_overlaps": 0,
                        "first_wall_violation": first_wall_violation,
                    }
            elif straddling_zero:
                walls_contact_exact += 1
                if first_wall_contact is None:
                    first_wall_contact = (i, w_name)
            else:
                walls_strict += 1

    # --- 2. PAIRWISE NON-OVERLAP CHECKS (all N*(N-1)/2 pairs, NO distance filter) ---
    # Precompute axis-aligned bounding boxes at lo_prec for fast exact X/Y separation check
    # (still checking EVERY pair explicitly in the double loop — no spatial index/filter!).
    min_x_lo = [min(p[0].a for p in corners_lo[i]) for i in range(n)]
    max_x_lo = [max(p[0].b for p in corners_lo[i]) for i in range(n)]
    min_y_lo = [min(p[1].a for p in corners_lo[i]) for i in range(n)]
    max_y_lo = [max(p[1].b for p in corners_lo[i]) for i in range(n)]

    # Note: min_x_lo[i] is an exact lower bound on all 4 corners' x-coordinates,
    # and max_x_lo[i] is an exact upper bound on all 4 corners' x-coordinates (since
    # corners_lo are outward-rounded mpmath.iv enclosures!).
    # Therefore min_x_lo[j] > max_x_lo[i] or min_x_lo[i] > max_x_lo[j] is a RIGOROUS proof
    # that coordinate axis (1, 0) separates squares i and j strictly!

    pairs_sep_coord_strict = 0
    pairs_sep_edge_strict = 0
    pairs_contact_exact = 0
    pair_overlaps = 0
    first_contact_pair: tuple[int, int] | None = None
    first_overlap_pair: tuple[int, int] | None = None
    total_pairs = 0

    def proj_gap_iv(
        ci: list[tuple[Any, Any]],
        cj: list[tuple[Any, Any]],
        vx: Any,
        vy: Any,
    ) -> tuple[Any, int]:
        """Return (gap_iv, direction) where direction=+1 means j above i, -1 means i above j."""
        pi = [p[0] * vx + p[1] * vy for p in ci]
        pj = [q[0] * vx + q[1] * vy for q in cj]
        # gap_pos = min(pj) - max(pi)
        max_pi = pi[0]
        min_pi = pi[0]
        for v in pi[1:]:
            if v.b > max_pi.b:
                max_pi = v
            if v.a < min_pi.a:
                min_pi = v
        # Careful: outward-rounded max of intervals is [max_a, max_b], min is [min_a, min_b]!
        max_pi_iv = mpmath.iv.mpf([max(v.a for v in pi), max(v.b for v in pi)])
        min_pi_iv = mpmath.iv.mpf([min(v.a for v in pi), min(v.b for v in pi)])
        max_pj_iv = mpmath.iv.mpf([max(v.a for v in pj), max(v.b for v in pj)])
        min_pj_iv = mpmath.iv.mpf([min(v.a for v in pj), min(v.b for v in pj)])
        g_pos = min_pj_iv - max_pi_iv
        g_neg = min_pi_iv - max_pj_iv
        if g_pos.b >= g_neg.b:
            return g_pos, 1
        return g_neg, -1

    def check_pair_exact_contact(
        i: int,
        j: int,
        axis_specs: list[tuple[FieldElem, FieldElem, Any, Any]],
    ) -> str:
        """Decide a tight pair using exact Q[t]/(f) corner projections.

        Returns 'contact_exact', 'strict_edge', or 'overlap'.
        """
        eci = get_exact_corners(i)
        ecj = get_exact_corners(j)
        chi = corners_hi[i]
        chj = corners_hi[j]

        has_strict_overlap_all_axes = True
        for vx_e, vy_e, vx_iv, vy_iv in axis_specs:
            with iv_workprec(hi_prec):
                pi = [p[0] * vx_iv + p[1] * vy_iv for p in chi]
                pj = [q[0] * vx_iv + q[1] * vy_iv for q in chj]
                max_pi_iv = mpmath.iv.mpf([max(v.a for v in pi), max(v.b for v in pi)])
                min_pi_iv = mpmath.iv.mpf([min(v.a for v in pi), min(v.b for v in pi)])
                max_pj_iv = mpmath.iv.mpf([max(v.a for v in pj), max(v.b for v in pj)])
                min_pj_iv = mpmath.iv.mpf([min(v.a for v in pj), min(v.b for v in pj)])
                g_pos = min_pj_iv - max_pi_iv
                g_neg = min_pi_iv - max_pj_iv

            if g_pos.a > 0 or g_neg.a > 0:
                return "strict_edge"
            if g_pos.b < 0 and g_neg.b < 0:
                continue
            has_strict_overlap_all_axes = False

            # Test whichever direction(s) straddle 0 in exact Q[t]/(f) arithmetic!
            for direction, g_iv in ((1, g_pos), (-1, g_neg)):
                if g_iv.b < 0:
                    continue
                # Compute exact projections of all 4 corners of i and j onto (vx_e, vy_e)
                pi_e = [K.add(K.mul(p[0], vx_e), K.mul(p[1], vy_e)) for p in eci]
                pj_e = [K.add(K.mul(q[0], vx_e), K.mul(q[1], vy_e)) for q in ecj]

                if direction == 1:
                    # We need min_b (pj_e[b]) - max_a (pi_e[a]) >= 0, i.e. pj_e[b] - pi_e[a] >= 0
                    # for ALL pairs (a, b) with a in argmax(pi), b in argmin(pj) — in fact
                    # it suffices to verify pj_e[b] >= pi_e[a] for ALL 16 pairs (a, b) where
                    # the hi_prec interval doesn't already prove pj[b] > pi[a]!
                    # Wait: that's EVEN BETTER and needs ZERO argmax/argmin tie logic!
                    # Because min(pj) >= max(pi) iff FOR ALL a in 0..3 and b in 0..3: pj[b] >= pi[a]!
                    all_ge = True
                    any_exact_zero = False
                    for a_idx in range(4):
                        for b_idx in range(4):
                            with iv_workprec(hi_prec):
                                diff_iv = pj[b_idx] - pi[a_idx]
                            if diff_iv.a > 0:
                                continue
                            if diff_iv.b < 0:
                                all_ge = False
                                break
                            diff_e = K.sub(pj_e[b_idx], pi_e[a_idx])
                            if diff_e == K.zero():
                                any_exact_zero = True
                            else:
                                # Nonzero in irreducible field: escalate precision
                                with iv_workprec(hi_prec * 2):
                                    t_iv_2 = make_t_iv(t_lo, t_hi, hi_prec * 2)
                                    t_pow_2 = precompute_t_powers(t_iv_2, K.deg, mpmath.iv)
                                    d2 = K.eval_iv(diff_e, t_pow_2, mpmath.iv)
                                    if d2.b < 0:
                                        all_ge = False
                                        break
                                    if not (d2.a > 0):
                                        raise ValueError(
                                            f"undecided pair ({i},{j}) exact diff"
                                        )
                        if not all_ge:
                            break
                    if all_ge:
                        return "contact_exact" if any_exact_zero else "strict_edge"
                else:
                    # direction == -1: min(pi) >= max(pj) iff FOR ALL a, b: pi[a] >= pj[b]!
                    all_ge = True
                    any_exact_zero = False
                    for a_idx in range(4):
                        for b_idx in range(4):
                            with iv_workprec(hi_prec):
                                diff_iv = pi[a_idx] - pj[b_idx]
                            if diff_iv.a > 0:
                                continue
                            if diff_iv.b < 0:
                                all_ge = False
                                break
                            diff_e = K.sub(pi_e[a_idx], pj_e[b_idx])
                            if diff_e == K.zero():
                                any_exact_zero = True
                            else:
                                with iv_workprec(hi_prec * 2):
                                    t_iv_2 = make_t_iv(t_lo, t_hi, hi_prec * 2)
                                    t_pow_2 = precompute_t_powers(t_iv_2, K.deg, mpmath.iv)
                                    d2 = K.eval_iv(diff_e, t_pow_2, mpmath.iv)
                                    if d2.b < 0:
                                        all_ge = False
                                        break
                                    if not (d2.a > 0):
                                        raise ValueError(
                                            f"undecided pair ({i},{j}) exact diff"
                                        )
                        if not all_ge:
                            break
                    if all_ge:
                        return "contact_exact" if any_exact_zero else "strict_edge"

        if has_strict_overlap_all_axes:
            return "overlap"
        return "overlap"

    for i in range(n):
        mxi_lo = min_x_lo[i]
        Mxi_lo = max_x_lo[i]
        myi_lo = min_y_lo[i]
        Myi_lo = max_y_lo[i]
        cli = corners_lo[i]
        ci_lo, si_lo = axes_lo[i]
        for j in range(i + 1, n):
            total_pairs += 1
            # Rigorous outward-rounded coordinate-axis separation (all pairs checked, no filter!)
            if (
                min_x_lo[j] > Mxi_lo
                or mxi_lo > max_x_lo[j]
                or min_y_lo[j] > Myi_lo
                or myi_lo > max_y_lo[j]
            ):
                pairs_sep_coord_strict += 1
                continue

            # Stage A: 4 square-edge axes at lo_prec outward-rounded mpmath.iv
            clj = corners_lo[j]
            cj_lo, sj_lo = axes_lo[j]
            sep_lo = False
            all_neg_lo = True
            with iv_workprec(lo_prec):
                for vx_l, vy_l in (
                    (ci_lo, si_lo),
                    (-si_lo, ci_lo),
                    (cj_lo, sj_lo),
                    (-sj_lo, cj_lo),
                ):
                    g_iv, _ = proj_gap_iv(cli, clj, vx_l, vy_l)
                    if g_iv.a > 0:
                        sep_lo = True
                        break
                    if not (g_iv.b < 0):
                        all_neg_lo = False
            if sep_lo:
                pairs_sep_edge_strict += 1
                continue
            if all_neg_lo:
                pair_overlaps += 1
                if first_overlap_pair is None:
                    first_overlap_pair = (i, j)
                if stop_on_violation:
                    return {
                        "valid": False,
                        "reason": "pair_overlap",
                        "wall_violations": wall_violations,
                        "pair_overlaps": pair_overlaps,
                        "first_overlap_pair": list(first_overlap_pair),
                    }
                continue

            # Stage B & C: hi_prec + exact Q[t]/(f) arithmetic on the 4 square-edge axes
            _, _, ci_e, si_e = squares_exact[i]
            _, _, cj_e, sj_e = squares_exact[j]
            axis_specs = [
                (ci_e, si_e, c_hi[i], s_hi[i]),
                (K.neg(si_e), ci_e, -s_hi[i], c_hi[i]),
                (cj_e, sj_e, c_hi[j], s_hi[j]),
                (K.neg(sj_e), cj_e, -s_hi[j], c_hi[j]),
            ]
            verdict = check_pair_exact_contact(i, j, axis_specs)
            if verdict == "strict_edge":
                pairs_sep_edge_strict += 1
            elif verdict == "contact_exact":
                pairs_contact_exact += 1
                if first_contact_pair is None:
                    first_contact_pair = (i, j)
            else:
                pair_overlaps += 1
                if first_overlap_pair is None:
                    first_overlap_pair = (i, j)
                if stop_on_violation:
                    return {
                        "valid": False,
                        "reason": "pair_overlap",
                        "wall_violations": wall_violations,
                        "pair_overlaps": pair_overlaps,
                        "first_overlap_pair": list(first_overlap_pair),
                    }

    expected_pairs = n * (n - 1) // 2
    assert total_pairs == expected_pairs
    assert walls_strict + walls_contact_exact + wall_violations == 4 * n
    assert (
        pairs_sep_coord_strict
        + pairs_sep_edge_strict
        + pairs_contact_exact
        + pair_overlaps
        == expected_pairs
    )

    return {
        "valid": (wall_violations == 0 and pair_overlaps == 0),
        "n": n,
        "walls_total": 4 * n,
        "walls_strict_positive": walls_strict,
        "walls_exact_zero_mod_f": walls_contact_exact,
        "wall_violations": wall_violations,
        "pairs_total": expected_pairs,
        "pairs_sep_coord_strict": pairs_sep_coord_strict,
        "pairs_sep_edge_strict": pairs_sep_edge_strict,
        "pairs_exact_zero_mod_f": pairs_contact_exact,
        "pair_overlaps": pair_overlaps,
        "first_wall_contact": list(first_wall_contact) if first_wall_contact else None,
        "first_contact_pair": list(first_contact_pair) if first_contact_pair else None,
        "first_wall_violation": first_wall_violation,
        "first_overlap_pair": list(first_overlap_pair) if first_overlap_pair else None,
    }


def run_whole_config_controls(
    K: NumberField,
    S_elem: FieldElem,
    squares_exact: list[tuple[FieldElem, FieldElem, FieldElem, FieldElem]],
    squares_raw: list[dict[str, Any]],
    t_lo: Any,
    t_hi: Any,
    first_wall_contact: tuple[int, str] | None,
    first_contact_pair: tuple[int, int] | None,
    hi_prec: int = 500,
) -> dict[str, Any]:
    """Run 5 whole-configuration negative controls on the complete N-square layout."""
    eps = mpq(1, 10**30)
    eps_elem = K.from_mpq(eps)
    controls: dict[str, Any] = {}

    # 1. Whole-config side shrunk by 1e-30 (check ALL walls to count violations)
    S_shrunk = K.sub(S_elem, eps_elem)
    r1 = check_geometry_exact(
        K, S_shrunk, squares_exact, t_lo, t_hi, stop_on_violation=True
    )
    controls["side_shrunk_1e-30"] = {
        "rejected": not r1["valid"],
        "reason": r1.get("reason"),
        "detail": r1.get("first_wall_violation"),
    }

    # 2. Whole-config duplicate square (replace square 1 with copy of square 0)
    sq_dup = list(squares_exact)
    sq_dup[1] = sq_dup[0]
    r2 = check_geometry_exact(
        K, S_elem, sq_dup, t_lo, t_hi, stop_on_violation=True
    )
    controls["duplicate_square"] = {
        "rejected": not r2["valid"],
        "reason": r2.get("reason"),
        "detail": r2.get("first_overlap_pair"),
    }

    # 3. Whole-config outside wall (shift contacting square 1e-30 past its wall)
    sq_wall = list(squares_exact)
    if first_wall_contact is not None:
        w_sq, w_side = first_wall_contact
    else:
        w_sq, w_side = 0, "left"
    x0, y0, c0, s0 = sq_wall[w_sq]
    if w_side == "left":
        sq_wall[w_sq] = (K.sub(x0, eps_elem), y0, c0, s0)
    elif w_side == "right":
        sq_wall[w_sq] = (K.add(x0, eps_elem), y0, c0, s0)
    elif w_side == "bottom":
        sq_wall[w_sq] = (x0, K.sub(y0, eps_elem), c0, s0)
    else:
        sq_wall[w_sq] = (x0, K.add(y0, eps_elem), c0, s0)
    r3 = check_geometry_exact(
        K, S_elem, sq_wall, t_lo, t_hi, stop_on_violation=True
    )
    controls["outside_wall_1e-30"] = {
        "rejected": not r3["valid"],
        "reason": r3.get("reason"),
        "shifted_square": w_sq,
        "wall": w_side,
        "detail": r3.get("first_wall_violation"),
    }

    # 4. Whole-config contact pair pushed 1e-30 toward overlap
    assert first_contact_pair is not None, "expected at least one exact contact pair"
    ci_idx, cj_idx = first_contact_pair
    t_iv_hi = make_t_iv(t_lo, t_hi, hi_prec)
    with iv_workprec(hi_prec):
        t_pow_hi = precompute_t_powers(t_iv_hi, K.deg, mpmath.iv)
        xi_f = float(K.eval_iv(squares_exact[ci_idx][0], t_pow_hi, mpmath.iv).mid)
        yi_f = float(K.eval_iv(squares_exact[ci_idx][1], t_pow_hi, mpmath.iv).mid)
        xj_f = float(K.eval_iv(squares_exact[cj_idx][0], t_pow_hi, mpmath.iv).mid)
        yj_f = float(K.eval_iv(squares_exact[cj_idx][1], t_pow_hi, mpmath.iv).mid)
    dx_f = xi_f - xj_f
    dy_f = yi_f - yj_f
    norm_f = math.hypot(dx_f, dy_f)
    # Exact rational shift of magnitude ~1e-30 from square j toward square i
    sx_q = mpq(round((dx_f / norm_f) * 10**6), 10**36)
    sy_q = mpq(round((dy_f / norm_f) * 10**6), 10**36)
    sq_push = list(squares_exact)
    xj, yj, cj_e, sj_e = sq_push[cj_idx]
    sq_push[cj_idx] = (
        K.add(xj, K.from_mpq(sx_q)),
        K.add(yj, K.from_mpq(sy_q)),
        cj_e,
        sj_e,
    )
    r4 = check_geometry_exact(
        K, S_elem, sq_push, t_lo, t_hi, stop_on_violation=True
    )
    controls["contact_pair_overlap_1e-30"] = {
        "rejected": not r4["valid"],
        "reason": r4.get("reason"),
        "pair": [ci_idx, cj_idx],
        "detail": r4.get("first_overlap_pair") or r4.get("first_wall_violation"),
    }

    # 5. Whole-config reversed tilt sense (negate sin for all tilted squares)
    sq_rev = [
        (x, y, c, K.neg(s) if s != K.zero() else s)
        for (x, y, c, s) in squares_exact
    ]
    r5 = check_geometry_exact(
        K, S_elem, sq_rev, t_lo, t_hi, stop_on_violation=True
    )
    controls["reversed_tilt_sense"] = {
        "rejected": not r5["valid"],
        "reason": r5.get("reason"),
        "detail": r5.get("first_overlap_pair") or r5.get("first_wall_violation"),
    }

    all_passed = all(v["rejected"] for v in controls.values())
    return {"all_passed": all_passed, "count": len(controls), "controls": controls}


def shift_polynomial_x_minus_delta(coeffs_asc: list[Any], delta: int) -> list[Any]:
    """Return primitive integer polynomial Q(X) = P(X - delta) with positive lc."""
    # P(X - delta) = sum_{k=0}^d c_k (X - delta)^k
    d = len(coeffs_asc) - 1
    out = [mpz(0)] * (d + 1)
    # Binomial expansion using exact mpz Pascal row
    binom = [mpz(1)]
    for k in range(d + 1):
        ck = mpz(coeffs_asc[k])
        if ck != 0:
            neg_d_pow = mpz(1)
            for j in range(k, -1, -1):
                out[j] += ck * binom[j] * neg_d_pow
                neg_d_pow *= -delta
        # Next Pascal row
        next_b = [mpz(1)] * (k + 2)
        for j in range(1, k + 1):
            next_b[j] = binom[j - 1] + binom[j]
        binom = next_b
    prim, _ = poly_primitive_sign(out)
    return prim


def run_synthetic_self_tests() -> dict[str, Any]:
    """Run clean-room synthetic self-tests in Q(sqrt(2)) before touching submission data."""
    tests: dict[str, bool] = {}

    # 1. Irreducibility: t^2 - 2 irreducible mod 3; t^2 - 1 reducible
    p_irred = find_irreducibility_prime([-2, 0, 1])
    p_red = find_irreducibility_prime([-1, 0, 1])
    tests["irred_t2_minus_2"] = p_irred is not None
    tests["reducible_t2_minus_1_rejected"] = p_red is None

    # 2. Root isolation: t^2 - 2 on [1, 2] passes; on [2, 3] fails
    iso = isolate_and_refine_root([mpz(-2), mpz(0), mpz(1)], "1", "2", target_bits=200)
    tests["isolate_sqrt2_on_1_2"] = iso["endpoint_signs"] == [-1, 1] and iso["deriv_sign"] == 1
    no_root_rejected = False
    try:
        isolate_and_refine_root([mpz(-2), mpz(0), mpz(1)], "2", "3", target_bits=100)
    except ValueError:
        no_root_rejected = True
    tests["isolate_sqrt2_no_root_rejected"] = no_root_rejected

    # 3. Exact 2-square geometry in Q(sqrt(2)): two 45-deg tilted squares side by side
    # Wait: u = sqrt(2) - 1 gives tan(pi/8) = sqrt(2)-1 => cos(pi/4) = sqrt(2)/2, sin(pi/4) = sqrt(2)/2!
    # Square 0 centered at (sqrt(2)/2, sqrt(2)/2), Square 1 centered at (3*sqrt(2)/2, sqrt(2)/2)
    # in container of side S = 2*sqrt(2). They touch at corner (sqrt(2), sqrt(2)/2)!
    K = NumberField([mpz(-2), mpz(0), mpz(1)])
    t_elem = ([mpz(0), mpz(1)], mpz(1))  # sqrt(2)
    u_elem = ([mpz(-1), mpz(1)], mpz(1))  # sqrt(2) - 1
    u2 = K.mul(u_elem, u_elem)
    inv_1pu2 = K.inv(K.add(K.one(), u2))
    c_e = K.mul(K.sub(K.one(), u2), inv_1pu2)
    s_e = K.mul(K.scale_mpq(u_elem, mpq(2)), inv_1pu2)
    # Check c_e == s_e == sqrt(2)/2
    half_t = K.scale_mpq(t_elem, mpq(1, 2))
    tests["weierstrass_pi_over_4_exact"] = (c_e == half_t and s_e == half_t)

    S_e = K.scale_mpq(t_elem, mpq(2))  # 2*sqrt(2)
    sq0 = (half_t, half_t, c_e, s_e)
    sq1 = (K.scale_mpq(t_elem, mpq(3, 2)), half_t, c_e, s_e)
    r_ok = check_geometry_exact(K, S_e, [sq0, sq1], iso["refined_lo"], iso["refined_hi"])
    tests["exact_sqrt2_contact_accepted"] = (
        r_ok["valid"]
        and r_ok["walls_exact_zero_mod_f"] == 4
        and r_ok["pairs_exact_zero_mod_f"] == 1
    )

    # 4. 1e-30 overlap rejected
    eps_e = K.from_mpq(mpq(1, 10**30))
    sq1_ov = (K.sub(sq1[0], eps_e), sq1[1], c_e, s_e)
    r_ov = check_geometry_exact(K, S_e, [sq0, sq1_ov], iso["refined_lo"], iso["refined_hi"])
    tests["exact_sqrt2_overlap_1e-30_rejected"] = (not r_ov["valid"]) and r_ov["pair_overlaps"] == 1

    # 5. Shifted polynomial test: (X - 1)^2 - 2 = X^2 - 2X - 1
    q_shift = shift_polynomial_x_minus_delta([mpz(-2), mpz(0), mpz(1)], 1)
    tests["shifted_poly_exact"] = q_shift == [mpz(-1), mpz(-2), mpz(1)]
    q_bad = shift_polynomial_x_minus_delta([mpz(-2), mpz(0), mpz(1)], 2)
    tests["shifted_poly_wrong_delta_rejected"] = q_bad != [mpz(-1), mpz(-2), mpz(1)]

    return {"all_passed": all(tests.values()), "tests": tests}


def verify_one_count(
    n: int,
    gz_path: pathlib.Path,
    expected_sha256: str,
) -> tuple[dict[str, Any], dict[str, Any]]:
    """Verify one .minpoly.json.gz file completely; return (receipt_entry, internal_state)."""
    t0 = time.perf_counter()
    gz_bytes = gz_path.read_bytes()
    actual_sha = sha256_bytes(gz_bytes)
    if actual_sha != expected_sha256:
        raise ValueError(f"n={n}: SHA-256 mismatch: {actual_sha} != {expected_sha256}")

    raw_bytes = gzip.decompress(gz_bytes)
    data = json.loads(raw_bytes)
    if int(data["n"]) != n:
        raise ValueError(f"n={n}: JSON n={data['n']} mismatch")

    f_raw = [mpz(c) for c in data["field"]["f"]]
    f_prim, f_content = poly_primitive_sign(f_raw)
    if abs(f_content) != 1:
        raise ValueError(f"n={n}: field.f not primitive (content={f_content})")

    s_raw = [mpz(c) for c in data["S"]["poly"]]
    s_prim, s_content = poly_primitive_sign(s_raw)
    if abs(s_content) != 1:
        raise ValueError(f"n={n}: S.poly not primitive (content={s_content})")

    p_f = find_irreducibility_prime(f_prim)
    p_s = find_irreducibility_prime(s_prim)
    if p_f is None or p_s is None:
        raise ValueError(f"n={n}: irreducibility prime not found (p_f={p_f}, p_s={p_s})")

    t_iso = isolate_and_refine_root(
        f_prim,
        data["field"]["t_interval"][0],
        data["field"]["t_interval"][1],
        target_bits=420,
        deriv_prec=1000,
    )
    s_iso = isolate_and_refine_root(
        s_prim,
        data["S"]["interval"][0],
        data["S"]["interval"][1],
        target_bits=420,
        deriv_prec=1000,
    )

    K = NumberField(f_prim)
    S_elem = K.parse_json_elem(data["S"]["in_K"])

    # Exact algebraic check: S.poly(S.in_K) == 0 mod field.f
    t_comp0 = time.perf_counter()
    comp_res = K.eval_zpoly_on_elem(s_prim, S_elem)
    if comp_res != K.zero():
        raise ValueError(f"n={n}: S.poly(S.in_K) != 0 mod field.f")
    t_comp = time.perf_counter() - t_comp0

    # Verify S.in_K(t_refined) lies strictly inside S.interval AND overlaps s_iso refined interval
    hi_prec = 600
    t_iv_hi = make_t_iv(t_iso["refined_lo"], t_iso["refined_hi"], hi_prec)
    with iv_workprec(hi_prec):
        t_pow_hi = precompute_t_powers(t_iv_hi, K.deg, mpmath.iv)
        S_eval_iv = K.eval_iv(S_elem, t_pow_hi, mpmath.iv)
        s_orig_lo_iv = mpq_to_iv(s_iso["orig_lo"], mpmath.iv)
        s_orig_hi_iv = mpq_to_iv(s_iso["orig_hi"], mpmath.iv)
        s_ref_lo_iv = mpq_to_iv(s_iso["refined_lo"], mpmath.iv)
        s_ref_hi_iv = mpq_to_iv(s_iso["refined_hi"], mpmath.iv)
        strictly_inside_advertised = bool(
            S_eval_iv.a > s_orig_lo_iv.b and S_eval_iv.b < s_orig_hi_iv.a
        )
        overlaps_s_refined = bool(
            max(S_eval_iv.a, s_ref_lo_iv.a) <= min(S_eval_iv.b, s_ref_hi_iv.b)
        )
        if not strictly_inside_advertised or not overlaps_s_refined:
            raise ValueError(
                f"n={n}: S.in_K(t*) containment failed: inside={strictly_inside_advertised}, "
                f"overlap={overlaps_s_refined}"
            )
        # Format outward-rounded 50-digit decimal string of the refined S interval
        with mpmath.workprec(hi_prec):
            s_dec_lo = mpmath.nstr(mpmath.mp.mpf(S_eval_iv._mpi_[0]), 50)
            s_dec_hi = mpmath.nstr(mpmath.mp.mpf(S_eval_iv._mpi_[1]), 50)

    # Parse all N squares and verify unit norms mod f
    orientations, orient_stats = compute_orientations(K, data["squares"], t_pow_hi, hi_prec)
    squares_exact: list[tuple[FieldElem, FieldElem, FieldElem, FieldElem]] = []
    for sq, (c_e, s_e) in zip(data["squares"], orientations, strict=True):
        x_e = K.parse_json_elem(sq["x"])
        y_e = K.parse_json_elem(sq["y"])
        squares_exact.append((x_e, y_e, c_e, s_e))

    # Full zero-tolerance, no-distance-filter geometry check
    t_geom0 = time.perf_counter()
    geom = check_geometry_exact(
        K,
        S_elem,
        squares_exact,
        t_iso["refined_lo"],
        t_iso["refined_hi"],
        lo_prec=90,
        hi_prec=500,
        stop_on_violation=False,
    )
    t_geom = time.perf_counter() - t_geom0
    if not geom["valid"]:
        raise ValueError(f"n={n}: geometry FAILED: {geom}")

    # Whole-configuration negative controls (5 controls on full N-square configuration)
    t_ctrl0 = time.perf_counter()
    fwc = tuple(geom["first_wall_contact"]) if geom["first_wall_contact"] else None
    fcp = tuple(geom["first_contact_pair"]) if geom["first_contact_pair"] else None
    ctrl = run_whole_config_controls(
        K,
        S_elem,
        squares_exact,
        data["squares"],
        t_iso["refined_lo"],
        t_iso["refined_hi"],
        fwc,  # type: ignore[arg-type]
        fcp,  # type: ignore[arg-type]
        hi_prec=500,
    )
    t_ctrl = time.perf_counter() - t_ctrl0
    if not ctrl["all_passed"]:
        raise ValueError(f"n={n}: whole-config controls FAILED: {ctrl}")

    elapsed = time.perf_counter() - t0
    receipt = {
        "n": n,
        "dependency_only": n in DEPENDENCY_ONLY,
        "source_sha256": actual_sha,
        "compressed_bytes": len(gz_bytes),
        "decompressed_bytes": len(raw_bytes),
        "field_degree": K.deg,
        "side_polynomial_degree": len(s_prim) - 1,
        "field_irreducible_mod_p": p_f,
        "side_poly_irreducible_mod_p": p_s,
        "field_root_isolation": {
            "endpoint_signs": t_iso["endpoint_signs"],
            "deriv_sign": t_iso["deriv_sign"],
            "deriv_method": t_iso["deriv_method"],
            "deriv_approx_bounds": t_iso["deriv_approx_bounds"],
            "bisection_steps": t_iso["bisection_steps"],
            "refined_width_lt": "2^-420 (< 3.7e-127)",
        },
        "side_root_isolation": {
            "endpoint_signs": s_iso["endpoint_signs"],
            "deriv_sign": s_iso["deriv_sign"],
            "deriv_method": s_iso["deriv_method"],
            "deriv_approx_bounds": s_iso["deriv_approx_bounds"],
            "bisection_steps": s_iso["bisection_steps"],
            "S_poly_of_S_in_K_zero_mod_f": True,
            "S_in_K_strictly_inside_advertised_interval": strictly_inside_advertised,
            "S_in_K_overlaps_refined_S_poly_root": overlaps_s_refined,
            "side_decimal_50_lo": s_dec_lo,
            "side_decimal_50_hi": s_dec_hi,
        },
        "orientations": orient_stats,
        "geometry": geom,
        "whole_config_controls": ctrl,
        "timings_seconds": {
            "composition_mod_f": round(t_comp, 3),
            "geometry_full": round(t_geom, 3),
            "whole_config_controls": round(t_ctrl, 3),
            "total": round(elapsed, 3),
        },
        "verdict": "accepted",
    }
    internal = {
        "f_prim": f_prim,
        "s_prim": s_prim,
        "s_iso": s_iso,
        "S_eval_lo_q": s_iso["refined_lo"],
        "S_eval_hi_q": s_iso["refined_hi"],
    }
    return receipt, internal


def verify_relations(internals: dict[int, dict[str, Any]]) -> dict[str, Any]:
    """Verify the three exact algebraic construction-side identities + negative controls."""
    rel_results: list[dict[str, Any]] = []
    for n_small, n_large, delta in RELATIONS:
        st_s = internals[n_small]
        st_l = internals[n_large]
        shifted_poly = shift_polynomial_x_minus_delta(st_s["s_prim"], delta)
        poly_equal = shifted_poly == st_l["s_prim"]

        # Interval containment: [S_small_ref_lo + delta, S_small_ref_hi + delta]
        # must lie strictly inside n_large's unique-root isolating interval S.interval
        # AND overlap n_large's refined root interval!
        s_lo_shifted = st_s["S_eval_lo_q"] + delta
        s_hi_shifted = st_s["S_eval_hi_q"] + delta
        l_orig_lo = st_l["s_iso"]["orig_lo"]
        l_orig_hi = st_l["s_iso"]["orig_hi"]
        l_ref_lo = st_l["S_eval_lo_q"]
        l_ref_hi = st_l["S_eval_hi_q"]

        inside_unique_bracket = (s_lo_shifted > l_orig_lo) and (s_hi_shifted < l_orig_hi)
        overlaps_refined = max(s_lo_shifted, l_ref_lo) <= min(s_hi_shifted, l_ref_hi)
        same_field_poly = st_s["f_prim"] == st_l["f_prim"]

        # Negative controls: wrong integer shift (delta + 1) and perturbed interval (+1e-30)
        wrong_shift_poly = shift_polynomial_x_minus_delta(st_s["s_prim"], delta + 1)
        ctrl_wrong_delta_rejected = wrong_shift_poly != st_l["s_prim"]
        eps = mpq(1, 10**30)
        ctrl_eps_shift_disjoint = (s_lo_shifted + eps) > l_ref_hi

        if not (
            poly_equal
            and inside_unique_bracket
            and overlaps_refined
            and ctrl_wrong_delta_rejected
            and ctrl_eps_shift_disjoint
        ):
            raise ValueError(f"relation L{n_large} = L{n_small} + {delta} FAILED")

        rel_results.append(
            {
                "relation": f"L{n_large} = L{n_small} + {delta}",
                "smaller_n": n_small,
                "larger_n": n_large,
                "shift": delta,
                "involves_dependency_only_n259": (n_small == 259 or n_large == 259),
                "degree": len(st_l["s_prim"]) - 1,
                "shifted_minimal_polynomial_exact_match": poly_equal,
                "shifted_refined_interval_inside_unique_root_bracket": inside_unique_bracket,
                "shifted_refined_interval_overlaps_larger_refined_root": overlaps_refined,
                "identical_field_polynomial": same_field_poly,
                "controls": {
                    "wrong_integer_shift_rejected": ctrl_wrong_delta_rejected,
                    "perturbed_1e-30_interval_disjoint": ctrl_eps_shift_disjoint,
                },
                "verdict": "proved-exact-algebraic-identity",
            }
        )

    return {
        "all_proved": all(r["verdict"] == "proved-exact-algebraic-identity" for r in rel_results),
        "relations": rel_results,
    }


def main() -> None:
    repo = pathlib.Path(__file__).resolve().parents[5]
    source_root = repo / "packing/resources/web/de-winter-1060-1063-2026-11-21"
    out_dir = pathlib.Path(__file__).resolve().parents[1] / "out"
    out_dir.mkdir(parents=True, exist_ok=True)

    acq = json.loads((source_root / "acquisition.json").read_text())
    expected_sha: dict[int, str] = {}
    for fact in acq["facts"]:
        if fact["archive"] == "algebraic-12.zip":
            member = fact["retained"]  # e.g. algebraic/n109/n109.minpoly.json.gz
            n_val = int(member.split("/")[1][1:])
            expected_sha[n_val] = fact["source_stored_sha256"]

    t_all = time.perf_counter()
    log("Running clean-room synthetic self-tests...")
    self_tests = run_synthetic_self_tests()
    if not self_tests["all_passed"]:
        raise RuntimeError(f"synthetic self-tests failed: {self_tests}")
    log(f"Synthetic self-tests passed: {len(self_tests['tests'])}/{len(self_tests['tests'])}")

    count_receipts: dict[str, Any] = {}
    internals: dict[int, dict[str, Any]] = {}
    for n in COUNTS_ALL:
        gz_path = source_root / f"algebraic/n{n}/n{n}.minpoly.json.gz"
        log(f"Verifying n={n} ({gz_path.name})...")
        rec, state = verify_one_count(n, gz_path, expected_sha[n])
        count_receipts[str(n)] = rec
        internals[n] = state
        g = rec["geometry"]
        log(
            f"  PASS n={n:3d} (deg={rec['field_degree']:2d}, irred mod {rec['field_irreducible_mod_p']}): "
            f"walls={g['walls_strict_positive']}+{g['walls_exact_zero_mod_f']}eq, "
            f"pairs={g['pairs_sep_coord_strict']}coord+{g['pairs_sep_edge_strict']}edge+"
            f"{g['pairs_exact_zero_mod_f']}eq, "
            f"controls={rec['whole_config_controls']['count']}/{rec['whole_config_controls']['count']}, "
            f"t={rec['timings_seconds']['total']:.2f}s"
        )

    log("Verifying 3 exact construction-side relations...")
    rel_receipt = verify_relations(internals)
    for r in rel_receipt["relations"]:
        log(f"  PASS {r['relation']} (deg={r['degree']}, same_field={r['identical_field_polynomial']})")

    total_elapsed = round(time.perf_counter() - t_all, 3)

    main_receipt = {
        "schema": "cleanroom-exact-1061-v1",
        "issue": 1061,
        "bead": "think-l9fk",
        "source_archive": acq["attachments"]["algebraic-12.zip"],
        "dependency_only_counts": sorted(DEPENDENCY_ONLY),
        "requested_counts": [n for n in COUNTS_ALL if n not in DEPENDENCY_ONLY],
        "python_version": sys.version.split()[0],
        "libraries": {
            "gmpy2": gmpy2.version(),
            "mpmath": mpmath.__version__,
            "sympy": __import__("sympy").__version__,
        },
        "self_tests": self_tests,
        "counts": count_receipts,
        "total_elapsed_seconds": total_elapsed,
        "verdict": "accepted",
    }

    (out_dir / "cleanroom-exact-1061-receipt.json").write_text(
        json.dumps(main_receipt, indent=2) + "\n"
    )
    (out_dir / "cleanroom-relations-receipt.json").write_text(
        json.dumps(
            {
                "schema": "cleanroom-relations-1061-v1",
                "issue": 1061,
                "bead": "think-l9fk",
                **rel_receipt,
            },
            indent=2,
        )
        + "\n"
    )
    log(f"DONE in {total_elapsed:.2f}s. Receipts written to {out_dir}")


if __name__ == "__main__":
    main()
