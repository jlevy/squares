#!/usr/bin/env python3
"""Clean-room exact polynomial, root-isolation, H-255 elimination, and Galois S_n checker.

Written strictly before downloading or reading any file from DrTorkal-s17-submission.zip.
Pure Python 3.14 standard library only (zero external dependencies).
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from fractions import Fraction
from typing import Sequence

# Bidwell's degree-18 polynomial taken directly from packing/frontier/n-017.md
# in ascending degree order c_0 + c_1*s + ... + c_18*s^18.
BIDWELL_P_DESC = [
    4775,
    -190430,
    3501307,
    -39318012,
    300416928,
    -1640654808,
    6502333062,
    -18310153596,
    32970034584,
    -18522084588,
    -93528282146,
    350268230564,
    -662986732745,
    808819596154,
    -660388959899,
    358189195800,
    -126167814419,
    26662976550,
    -2631254953,
]
BIDWELL_P_ASC = list(reversed(BIDWELL_P_DESC))


# ---------- Exact F_p[x] arithmetic (ascending degree lists) ----------

def fp_trim(a: list[int], p: int) -> list[int]:
    r = [c % p for c in a]
    while r and r[-1] == 0:
        r.pop()
    return r


def fp_add(a: list[int], b: list[int], p: int) -> list[int]:
    n = max(len(a), len(b))
    r = [((a[i] if i < len(a) else 0) + (b[i] if i < len(b) else 0)) % p for i in range(n)]
    return fp_trim(r, p)


def fp_sub(a: list[int], b: list[int], p: int) -> list[int]:
    n = max(len(a), len(b))
    r = [((a[i] if i < len(a) else 0) - (b[i] if i < len(b) else 0)) % p for i in range(n)]
    return fp_trim(r, p)


def fp_mul(a: list[int], b: list[int], p: int) -> list[int]:
    if not a or not b:
        return []
    r = [0] * (len(a) + len(b) - 1)
    for i, ai in enumerate(a):
        if ai:
            for j, bj in enumerate(b):
                r[i + j] += ai * bj
    return fp_trim(r, p)


def fp_divmod(a: list[int], b: list[int], p: int) -> tuple[list[int], list[int]]:
    a = fp_trim(a, p)
    b = fp_trim(b, p)
    if not b:
        raise ZeroDivisionError("division by zero polynomial in F_p[x]")
    db = len(b) - 1
    inv_lb = pow(b[-1], p - 2, p)
    rem = list(a)
    if len(rem) - 1 < db:
        return [], rem
    q = [0] * (len(rem) - db)
    while len(rem) - 1 >= db:
        shift = len(rem) - 1 - db
        coeff = (rem[-1] * inv_lb) % p
        q[shift] = coeff
        for i in range(db + 1):
            rem[shift + i] = (rem[shift + i] - coeff * b[i]) % p
        while rem and rem[-1] == 0:
            rem.pop()
    return fp_trim(q, p), rem


def fp_mod(a: list[int], b: list[int], p: int) -> list[int]:
    return fp_divmod(a, b, p)[1]


def fp_monic(a: list[int], p: int) -> list[int]:
    a = fp_trim(a, p)
    if not a:
        return []
    inv = pow(a[-1], p - 2, p)
    return [(c * inv) % p for c in a]


def fp_gcd(a: list[int], b: list[int], p: int) -> list[int]:
    a = fp_trim(a, p)
    b = fp_trim(b, p)
    while b:
        a, b = b, fp_mod(a, b, p)
    return fp_monic(a, p)


def fp_deriv(a: list[int], p: int) -> list[int]:
    if len(a) <= 1:
        return []
    return fp_trim([(i * a[i]) % p for i in range(1, len(a))], p)


def fp_powmod(base: list[int], exp: int, mod: list[int], p: int) -> list[int]:
    res = [1]
    b = fp_mod(base, mod, p)
    e = exp
    while e > 0:
        if e & 1:
            res = fp_mod(fp_mul(res, b, p), mod, p)
        b = fp_mod(fp_mul(b, b, p), mod, p)
        e >>= 1
    return res


def fp_is_squarefree(f_asc: Sequence[int], p: int) -> bool:
    if f_asc[-1] % p == 0:
        return False
    f = fp_monic(list(f_asc), p)
    df = fp_deriv(f, p)
    if not df:
        return False
    return len(fp_gcd(f, df, p)) == 1


def fp_ddf_degrees(f_asc: Sequence[int], p: int) -> tuple[int, ...] | None:
    """Exact distinct-degree factorization degrees in F_p[x] for squarefree f mod p.

    Returns None if p divides lc(f) or f mod p is not squarefree.
    """
    if f_asc[-1] % p == 0:
        return None
    f = fp_monic(list(f_asc), p)
    df = fp_deriv(f, p)
    if not df or len(fp_gcd(f, df, p)) != 1:
        return None
    g = list(f)
    x_poly = [0, 1]
    h = list(x_poly)
    degs: list[int] = []
    d = 1
    while len(g) - 1 >= 2 * d:
        h = fp_powmod(h, p, g, p)
        u = fp_gcd(fp_sub(h, x_poly, p), g, p)
        du = len(u) - 1
        if du > 0:
            if du % d != 0:
                raise RuntimeError(f"DDF invariant violated: deg(u)={du}, d={d}")
            degs.extend([d] * (du // d))
            g, rem = fp_divmod(g, u, p)
            if rem:
                raise RuntimeError("DDF exact division failed")
            g = fp_monic(g, p)
            h = fp_mod(h, g, p)
        d += 1
    if len(g) - 1 > 0:
        degs.append(len(g) - 1)
    degs.sort()
    if sum(degs) != len(f_asc) - 1:
        raise RuntimeError("DDF degree sum mismatch")
    return tuple(degs)


def is_prime(n: int) -> bool:
    if n < 2:
        return False
    if n in (2, 3):
        return True
    if n % 2 == 0 or n % 3 == 0:
        return False
    k = 5
    while k * k <= n:
        if n % k == 0 or n % (k + 2) == 0:
            return False
        k += 6
    return True


def primes_up_to(limit: int) -> list[int]:
    return [p for p in range(2, limit + 1) if is_prime(p)]


def certify_galois_sn(f_asc: Sequence[int], prime_limit: int = 5000) -> dict:
    """Certify Gal(f/Q) = S_n via Dedekind's theorem + elementary Jordan criterion.

    Criterion (zero deep classification theorems):
      1. Prime p_n with unramified cycle type (n) => f irreducible over Q and G transitive.
      2. Prime p_{n-1} with unramified cycle type (1, n-1) => G is 2-transitive, hence primitive.
      3. Prime p_2 with unramified cycle type (2, d_1, ..., d_k) with all d_i odd =>
         sigma^{lcm(d_i)} is a transposition in G.
      By Jordan's elementary block argument, a primitive subgroup of S_n containing a
      transposition is all of S_n.
    """
    f = list(f_asc)
    while f and f[-1] == 0:
        f.pop()
    n = len(f) - 1
    if n < 3:
        raise ValueError("degree must be >= 3")

    witness_full: dict | None = None
    witness_n_minus_1: dict | None = None
    witness_transposition: dict | None = None
    sample_cycle_types: list[dict] = []

    for p in primes_up_to(prime_limit):
        degs = fp_ddf_degrees(f, p)
        if degs is None:
            continue
        if len(sample_cycle_types) < 25:
            sample_cycle_types.append({"p": p, "degrees": list(degs)})
        if witness_full is None and degs == (n,):
            witness_full = {"p": p, "degrees": list(degs)}
        if witness_n_minus_1 is None and degs == (1, n - 1):
            witness_n_minus_1 = {"p": p, "degrees": list(degs)}
        if witness_transposition is None:
            evens = [d for d in degs if d % 2 == 0]
            odds = [d for d in degs if d % 2 == 1]
            if evens == [2]:
                odd_lcm = math.lcm(*odds) if odds else 1
                witness_transposition = {
                    "p": p,
                    "degrees": list(degs),
                    "odd_lcm": odd_lcm,
                }
        if witness_full and witness_n_minus_1 and witness_transposition:
            break

    certified_irreducible = witness_full is not None
    certified_sn = (
        witness_full is not None
        and witness_n_minus_1 is not None
        and witness_transposition is not None
    )
    return {
        "degree": n,
        "prime_limit": prime_limit,
        "certified_irreducible_over_Q": certified_irreducible,
        "certified_galois_S_n": certified_sn,
        "not_solvable_by_radicals": certified_sn and n >= 5,
        "witness_n_cycle": witness_full,
        "witness_1_and_n_minus_1": witness_n_minus_1,
        "witness_transposition_from_cycle": witness_transposition,
        "sample_unramified_factorizations": sample_cycle_types,
    }


# ---------- Exact Q[x] arithmetic & Sturm root isolation ----------

def q_trim(a: list[Fraction]) -> list[Fraction]:
    r = list(a)
    while r and r[-1] == 0:
        r.pop()
    return r


def q_eval(a: Sequence[Fraction], x: Fraction) -> Fraction:
    acc = Fraction(0)
    for c in reversed(a):
        acc = acc * x + c
    return acc


def q_deriv(a: Sequence[Fraction]) -> list[Fraction]:
    return q_trim([a[i] * i for i in range(1, len(a))])


def q_divmod(a: Sequence[Fraction], b: Sequence[Fraction]) -> tuple[list[Fraction], list[Fraction]]:
    rem = q_trim(list(a))
    b = q_trim(list(b))
    if not b:
        raise ZeroDivisionError("division by zero in Q[x]")
    db = len(b) - 1
    lb = b[-1]
    if len(rem) - 1 < db:
        return [], rem
    q = [Fraction(0)] * (len(rem) - db)
    while len(rem) - 1 >= db:
        shift = len(rem) - 1 - db
        coeff = rem[-1] / lb
        q[shift] = coeff
        for i in range(db + 1):
            rem[shift + i] -= coeff * b[i]
        while rem and rem[-1] == 0:
            rem.pop()
    return q_trim(q), rem


def q_primitive_sign_preserved(a: Sequence[Fraction]) -> list[Fraction]:
    """Scale by positive rational so coefficients are small coprime integers, preserving signs."""
    a = q_trim(list(a))
    if not a:
        return []
    den_lcm = math.lcm(*(c.denominator for c in a))
    ints = [int(c * den_lcm) for c in a]
    g = math.gcd(*ints)
    if g > 1:
        ints = [v // g for v in ints]
    return [Fraction(v) for v in ints]


def sturm_chain(f_asc: Sequence[int]) -> list[list[Fraction]]:
    """Build exact Sturm sequence for a squarefree polynomial in Z[x]."""
    f0 = q_primitive_sign_preserved([Fraction(c) for c in f_asc])
    f1 = q_primitive_sign_preserved(q_deriv(f0))
    chain = [f0, f1]
    while len(chain[-1]) > 1:
        _, rem = q_divmod(chain[-2], chain[-1])
        if not rem:
            raise ValueError("polynomial is not squarefree (Sturm remainder vanished)")
        neg_rem = q_primitive_sign_preserved([-c for c in rem])
        chain.append(neg_rem)
    return chain


def sturm_sign_variations(chain: Sequence[Sequence[Fraction]], x: Fraction) -> int:
    signs: list[int] = []
    for p in chain:
        v = q_eval(p, x)
        if v > 0:
            signs.append(1)
        elif v < 0:
            signs.append(-1)
    return sum(1 for i in range(len(signs) - 1) if signs[i] != signs[i + 1])


def sturm_variations_inf(chain: Sequence[Sequence[Fraction]], positive: bool) -> int:
    signs: list[int] = []
    for p in chain:
        lc = p[-1]
        deg = len(p) - 1
        s = 1 if lc > 0 else -1
        if not positive and (deg % 2 == 1):
            s = -s
        signs.append(s)
    return sum(1 for i in range(len(signs) - 1) if signs[i] != signs[i + 1])


def isolate_and_bisect_root(
    f_asc: Sequence[int], lo: Fraction, hi: Fraction, bits: int = 240
) -> dict:
    chain = sturm_chain(f_asc)
    v_lo = sturm_sign_variations(chain, lo)
    v_hi = sturm_sign_variations(chain, hi)
    roots_in_interval = v_lo - v_hi
    total_real_roots = sturm_variations_inf(chain, False) - sturm_variations_inf(chain, True)

    f_q = [Fraction(c) for c in f_asc]
    flo = q_eval(f_q, lo)
    fhi = q_eval(f_q, hi)
    if flo == 0 or fhi == 0:
        raise ValueError("endpoint is an exact root")

    a, b = lo, hi
    fa, fb = flo, fhi
    if roots_in_interval == 1 and fa * fb < 0:
        for _ in range(bits):
            m = (a + b) / 2
            fm = q_eval(f_q, m)
            if fm == 0:
                a = b = m
                break
            if (fa > 0) == (fm > 0):
                a, fa = m, fm
            else:
                b, fb = m, fm

    scale = 10**65
    lo_dec = (a.numerator * scale) // a.denominator
    hi_dec = (b.numerator * scale + b.denominator - 1) // b.denominator
    lo_str = f"{lo_dec // scale}.{lo_dec % scale:065d}"
    hi_str = f"{hi_dec // scale}.{hi_dec % scale:065d}"

    return {
        "interval": [str(lo), str(hi)],
        "roots_in_open_interval_by_sturm": roots_in_interval,
        "total_real_roots_by_sturm": total_real_roots,
        "f_lo_sign": 1 if flo > 0 else -1,
        "f_hi_sign": 1 if fhi > 0 else -1,
        "bisected_lo_65d": lo_str,
        "bisected_hi_65d": hi_str,
        "bisected_lo_frac": [a.numerator, a.denominator],
        "bisected_hi_frac": [b.numerator, b.denominator],
    }


# ---------- Exact H-255 resultant verification ----------

def z_add(a: list[int], b: list[int]) -> list[int]:
    n = max(len(a), len(b))
    r = [(a[i] if i < len(a) else 0) + (b[i] if i < len(b) else 0) for i in range(n)]
    while r and r[-1] == 0:
        r.pop()
    return r


def z_sub(a: list[int], b: list[int]) -> list[int]:
    n = max(len(a), len(b))
    r = [(a[i] if i < len(a) else 0) - (b[i] if i < len(b) else 0) for i in range(n)]
    while r and r[-1] == 0:
        r.pop()
    return r


def z_mul(a: list[int], b: list[int]) -> list[int]:
    if not a or not b:
        return []
    r = [0] * (len(a) + len(b) - 1)
    for i, ai in enumerate(a):
        if ai:
            for j, bj in enumerate(b):
                r[i + j] += ai * bj
    while r and r[-1] == 0:
        r.pop()
    return r


def z_divexact(a: list[int], b: list[int]) -> list[int] | None:
    """Exact division in Z[x]; returns None if remainder is nonzero or non-integral."""
    rem = list(a)
    while rem and rem[-1] == 0:
        rem.pop()
    b = list(b)
    while b and b[-1] == 0:
        b.pop()
    if not b:
        raise ZeroDivisionError
    db = len(b) - 1
    lb = b[-1]
    if len(rem) - 1 < db:
        return [] if not rem else None
    q = [0] * (len(rem) - db)
    while len(rem) - 1 >= db:
        if rem[-1] % lb != 0:
            return None
        shift = len(rem) - 1 - db
        coeff = rem[-1] // lb
        q[shift] = coeff
        for i in range(db + 1):
            rem[shift + i] -= coeff * b[i]
        while rem and rem[-1] == 0:
            rem.pop()
    return q if not rem else None


def det_bareiss_poly(mat: list[list[list[int]]]) -> list[int]:
    """Exact Bareiss determinant of a square matrix over Z[t]."""
    n = len(mat)
    M = [[list(cell) for cell in row] for row in mat]
    prev_pivot = [1]
    sign = 1
    for k in range(n - 1):
        if not M[k][k]:
            swap_row = None
            for r in range(k + 1, n):
                if M[r][k]:
                    swap_row = r
                    break
            if swap_row is None:
                return []
            M[k], M[swap_row] = M[swap_row], M[k]
            sign = -sign
        pivot = M[k][k]
        for i in range(k + 1, n):
            for j in range(k + 1, n):
                num = z_sub(z_mul(pivot, M[i][j]), z_mul(M[i][k], M[k][j]))
                q = z_divexact(num, prev_pivot)
                if q is None:
                    raise RuntimeError("Bareiss exact division failed")
                M[i][j] = q
        prev_pivot = pivot
    res = M[n - 1][n - 1]
    if sign < 0:
        res = [-c for c in res]
    return res


def verify_h255_to_bidwell_identity() -> dict:
    """Verify exact identity between n-017.md's H-255 system (F,G) and Bidwell's P(s).

    From packing/frontier/n-017.md:
      F(t, b) = (t - 3t^2 - t^3 - t^4)
              + (1 - t - t^4 + t^5)*b
              + (-3t + t^2 - t^3 - t^4)*b^2
      G(t, b) = (-2t^3 - 2t^4)
              + (-1 + 3t - 4t^2 + t^4 + t^5)*b
              + (4 - 2t - 2t^2 + 2t^3 - 2t^4)*b^2
              + (-1 - 5t + 4t^2 + t^4 + t^5)*b^3
              + (2t + 2t^2)*b^4
      L = (6 + 4t) / (1 + 2t - t^2).
    """
    # F_b coefficients from highest degree (b^2) down to b^0
    F_b = [
        [0, -3, 1, -1, -1],      # b^2
        [1, -1, 0, 0, -1, 1],    # b^1
        [0, 1, -3, -1, -1],      # b^0
    ]
    # G_b coefficients from highest degree (b^4) down to b^0
    G_b = [
        [0, 2, 2],               # b^4
        [-1, -5, 4, 0, 1, 1],    # b^3
        [4, -2, -2, 2, -2],      # b^2
        [-1, 3, -4, 0, 1, 1],    # b^1
        [0, 0, 0, -2, -2],       # b^0
    ]
    # 6x6 Sylvester matrix for Res_b(F, G)
    syl: list[list[list[int]]] = [[[] for _ in range(6)] for _ in range(6)]
    for row in range(4):
        for col, poly in enumerate(F_b):
            syl[row][row + col] = poly
    for row in range(2):
        for col, poly in enumerate(G_b):
            syl[4 + row][row + col] = poly

    res_t = det_bareiss_poly(syl)
    # Remove trivial factors t and (1 + t) and (1 - t) etc. to expose the degree-18 factor Q(t)
    # Compute cleared numerator of P((6+4t)/(1+2t-t^2)):
    # N(t) = sum_{k=0}^{18} c_k * (6+4t)^k * (1+2t-t^2)^{18-k}
    num_s = [6, 4]
    den_s = [1, 2, -1]
    pows_num = [[1]]
    pows_den = [[1]]
    for _ in range(18):
        pows_num.append(z_mul(pows_num[-1], num_s))
        pows_den.append(z_mul(pows_den[-1], den_s))
    cleared: list[int] = []
    for k, ck in enumerate(BIDWELL_P_ASC):
        term = z_mul([ck], z_mul(pows_num[k], pows_den[18 - k]))
        cleared = z_add(cleared, term)

    # Compute exact GCD of res_t and cleared in Q[t] -> primitive Z[t]
    def q_gcd(a: list[Fraction], b: list[Fraction]) -> list[Fraction]:
        a = q_trim(a)
        b = q_trim(b)
        while b:
            _, r = q_divmod(a, b)
            a, b = b, q_primitive_sign_preserved(r)
        return q_primitive_sign_preserved(a)

    g_q = q_gcd([Fraction(c) for c in res_t], [Fraction(c) for c in cleared])
    g_z = [int(c) for c in g_q]
    if g_z[-1] < 0:
        g_z = [-c for c in g_z]

    # Verify g_z divides res_t and cleared exactly in Z[t], and isolate t* in (0.35, 0.38)
    div_res = z_divexact(res_t, g_z) is not None
    div_cleared = z_divexact(cleared, g_z) is not None
    t_iso = isolate_and_bisect_root(g_z, Fraction(35, 100), Fraction(38, 100), bits=220)
    t_lo = Fraction(*t_iso["bisected_lo_frac"])
    t_hi = Fraction(*t_iso["bisected_hi_frac"])
    # On (0.35, 0.38), L(t) = (6+4t)/(1+2t-t^2): dL/dt = (4(1+2t-t^2) - (6+4t)(2-2t))/den^2
    # = (4 + 8t - 4t^2 - 12 + 4t + 8t^2)/den^2 = (-8 + 12t + 4t^2)/den^2 < 0 on (0.35, 0.38)
    L_hi = (6 + 4 * t_lo) / (1 + 2 * t_lo - t_lo * t_lo)
    L_lo = (6 + 4 * t_hi) / (1 + 2 * t_hi - t_hi * t_hi)

    return {
        "resultant_degree": len(res_t) - 1,
        "cleared_P_degree": len(cleared) - 1,
        "gcd_Q_degree": len(g_z) - 1,
        "Q_divides_resultant": div_res,
        "Q_divides_cleared_P": div_cleared,
        "Q_asc": g_z,
        "t_star_isolation": {
            "roots_in_035_038": t_iso["roots_in_open_interval_by_sturm"],
            "lo_65d": t_iso["bisected_lo_65d"],
            "hi_65d": t_iso["bisected_hi_65d"],
        },
        "L_from_t_star_bounds": [str(float(L_lo)), str(float(L_hi))],
        "L_lo_exact": [L_lo.numerator, L_lo.denominator],
        "L_hi_exact": [L_hi.numerator, L_hi.denominator],
    }


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Clean-room Bidwell P(s) & Galois S_18 checker")
    parser.add_argument("--out", help="Write JSON receipt to this path")
    parser.add_argument("--prime-limit", type=int, default=5000)
    args = parser.parse_args(argv)

    galois = certify_galois_sn(BIDWELL_P_ASC, prime_limit=args.prime_limit)
    root = isolate_and_bisect_root(BIDWELL_P_ASC, Fraction(467, 100), Fraction(468, 100), bits=240)
    h255 = verify_h255_to_bidwell_identity()

    # Cross-check that L from H-255 overlaps the bisected root of P(s)
    p_lo = Fraction(*root["bisected_lo_frac"])
    p_hi = Fraction(*root["bisected_hi_frac"])
    h_lo = Fraction(*h255["L_lo_exact"])
    h_hi = Fraction(*h255["L_hi_exact"])
    intervals_overlap = max(p_lo, h_lo) <= min(p_hi, h_hi)

    receipt = {
        "polynomial_source": "packing/frontier/n-017.md",
        "polynomial_desc": BIDWELL_P_DESC,
        "galois": galois,
        "root_isolation": {k: v for k, v in root.items() if not k.endswith("_frac")},
        "h255_identity": {
            k: v for k, v in h255.items() if k not in ("L_lo_exact", "L_hi_exact", "Q_asc")
        },
        "h255_and_P_root_enclosures_overlap": intervals_overlap,
        "verdict": (
            "CERTIFIED_S18_AND_IDENTITY"
            if galois["certified_galois_S_n"]
            and root["roots_in_open_interval_by_sturm"] == 1
            and h255["gcd_Q_degree"] == 18
            and h255["Q_divides_resultant"]
            and h255["Q_divides_cleared_P"]
            and intervals_overlap
            else "FAILED"
        ),
    }

    text = json.dumps(receipt, indent=2)
    if args.out:
        with open(args.out, "w", encoding="utf-8") as fh:
            fh.write(text + "\n")
    print(
        f"GALOIS verdict={receipt['verdict']} deg={galois['degree']} "
        f"p_18={galois['witness_n_cycle']} p_1_17={galois['witness_1_and_n_minus_1']} "
        f"p_2={galois['witness_transposition_from_cycle']} "
        f"L={root['bisected_lo_65d'][:25]}..."
    )
    return 0 if receipt["verdict"] == "CERTIFIED_S18_AND_IDENTITY" else 1


if __name__ == "__main__":
    sys.exit(main())
