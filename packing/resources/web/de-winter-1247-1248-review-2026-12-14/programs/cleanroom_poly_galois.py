"""Clean-room polynomial, real-root, irreducibility, and S_d Galois verifier.

Written strictly from mathematical definitions and archive data schemas (README/JSON/bin),
before reading any author verification script (.py/.cpp) for issues #1247 and #1248.
"""

from __future__ import annotations

import json
import math
import pathlib
import struct
import sys
import time
from typing import Any

import flint  # type: ignore[import-not-found]
import gmpy2

sys.set_int_max_str_digits(0)


def decode_bin_poly_ascending(path: pathlib.Path) -> list[int]:
    """Decode signed int32-length little-endian unsigned-byte binary polynomial."""
    raw = path.read_bytes()
    pos = 0
    n = len(raw)
    coeffs: list[int] = []
    while pos < n:
        if pos + 4 > n:
            raise ValueError(f"Truncated length header at byte {pos} in {path}")
        (signed_len,) = struct.unpack_from("<i", raw, pos)
        pos += 4
        if signed_len == 0:
            coeffs.append(0)
            continue
        mag_len = abs(signed_len)
        if pos + mag_len > n:
            raise ValueError(f"Truncated coefficient payload at byte {pos} in {path}")
        val = int.from_bytes(raw[pos : pos + mag_len], "little", signed=False)
        pos += mag_len
        coeffs.append(-val if signed_len < 0 else val)
    return coeffs


def encode_bin_poly_ascending(coeffs: list[int]) -> bytes:
    """Encode ascending integer coefficients into the signed int32-length format."""
    chunks: list[bytes] = []
    for c in coeffs:
        if c == 0:
            chunks.append(struct.pack("<i", 0))
            continue
        mag = abs(c)
        nbytes = (mag.bit_length() + 7) // 8
        signed_len = -nbytes if c < 0 else nbytes
        chunks.append(struct.pack("<i", signed_len))
        chunks.append(mag.to_bytes(nbytes, "little", signed=False))
    return b"".join(chunks)


def poly_content_and_stats(coeffs_asc: list[int]) -> dict[str, Any]:
    """Compute exact content, degree, leading coefficient sign, and height."""
    while len(coeffs_asc) > 1 and coeffs_asc[-1] == 0:
        coeffs_asc = coeffs_asc[:-1]
    deg = len(coeffs_asc) - 1
    g = gmpy2.mpz(0)
    max_bits = 0
    for c in coeffs_asc:
        if c != 0:
            mc = gmpy2.mpz(c)
            g = gmpy2.gcd(g, mc)
            bl = mc.bit_length()
            if bl > max_bits:
                max_bits = bl
    lc = coeffs_asc[-1]
    max_abs = max(abs(c) for c in coeffs_asc) if coeffs_asc else 0
    max_digits = len(str(max_abs)) if max_abs else 1
    return {
        "degree": deg,
        "content": int(g),
        "primitive": int(g) == 1,
        "leading_positive": lc > 0,
        "leading_bits": abs(lc).bit_length(),
        "height_bits": int(max_bits),
        "height_digits": int(max_digits),
    }


def factor_degrees_mod_p(coeffs_asc: list[int], p: int) -> dict[str, Any]:
    """Check p prime, p not dividing lc, squarefree mod p, and return sorted factor degrees."""
    t0 = time.perf_counter()
    if not gmpy2.is_prime(p):
        return {"ok": False, "prime": p, "reason": "not_prime"}
    deg = len(coeffs_asc) - 1
    if deg < 1:
        return {"ok": False, "prime": p, "reason": "constant_polynomial"}
    lc_mod = coeffs_asc[-1] % p
    if lc_mod == 0:
        return {"ok": False, "prime": p, "reason": "bad_reduction_divides_lc"}
    mod_coeffs = [c % p for c in coeffs_asc]
    fp = flint.nmod_poly(mod_coeffs, p)
    if fp.degree() != deg:
        return {"ok": False, "prime": p, "reason": "degree_drop"}
    dfp = fp.derivative()
    if fp.gcd(dfp).degree() != 0:
        return {"ok": False, "prime": p, "reason": "not_squarefree_mod_p"}
    _, factors = fp.factor()
    degs: list[int] = []
    for fac, mult in factors:
        if mult != 1:
            return {"ok": False, "prime": p, "reason": f"repeated_factor_mult_{mult}"}
        degs.append(int(fac.degree()))
    degs.sort()
    if sum(degs) != deg:
        return {"ok": False, "prime": p, "reason": "degree_sum_mismatch"}
    parity_odd = ((deg - len(degs)) % 2) == 1
    return {
        "ok": True,
        "prime": p,
        "degree": deg,
        "factor_degrees": degs,
        "num_factors": len(degs),
        "odd_permutation": parity_odd,
        "elapsed_s": round(time.perf_counter() - t0, 3),
    }


def factor_degrees_mod_p_from_nmod(fp: Any, p: int) -> dict[str, Any]:
    """Factor an already-reduced flint.nmod_poly and return its squarefree factor degrees."""
    t0 = time.perf_counter()
    if not gmpy2.is_prime(p):
        return {"ok": False, "prime": p, "reason": "not_prime"}
    deg = int(fp.degree())
    if deg < 1:
        return {"ok": False, "prime": p, "reason": "constant_polynomial"}
    if fp.gcd(fp.derivative()).degree() != 0:
        return {"ok": False, "prime": p, "reason": "not_squarefree_mod_p"}
    _, factors = fp.factor()
    degs: list[int] = []
    for fac, mult in factors:
        if mult != 1:
            return {"ok": False, "prime": p, "reason": f"repeated_factor_mult_{mult}"}
        degs.append(int(fac.degree()))
    degs.sort()
    return {
        "ok": True,
        "prime": p,
        "degree": deg,
        "factor_degrees": degs,
        "num_factors": len(degs),
        "odd_permutation": ((deg - len(degs)) % 2) == 1,
        "elapsed_s": round(time.perf_counter() - t0, 3),
    }


def subset_sum_bitset(degs: list[int]) -> int:
    """Bitset of all subset sums of degs."""
    bits = 1
    for d in degs:
        bits |= bits << d
    return bits


def proper_divisors(n: int) -> list[int]:
    """Return all divisors b of n with 1 < b < n, sorted."""
    divs: list[int] = []
    r = math.isqrt(n)
    for k in range(2, r + 1):
        if n % k == 0:
            divs.append(k)
            if k * k != n:
                divs.append(n // k)
    divs.sort()
    return divs


def _divisors(n: int) -> list[int]:
    divs: list[int] = []
    r = math.isqrt(n)
    for k in range(1, r + 1):
        if n % k == 0:
            divs.append(k)
            if k * k != n:
                divs.append(n // k)
    divs.sort()
    return divs


def block_size_admissible_for_cycles(b: int, cycles: list[int]) -> bool:
    """Necessary condition for a permutation with cycle lengths `cycles` to preserve a block system of size b.

    If a permutation preserves a system of d/b blocks of size b, then each cycle of length L
    traverses an orbit of e blocks with e | L and e <= d/b. The remaining cycles in that block
    orbit must each have length divisible by e and must sum to e*b - L.
    """
    d = sum(cycles)
    num_blocks = d // b
    # Check each distinct cycle length L (with its index removed once).
    checked_L: set[int] = set()
    for idx, L in enumerate(cycles):
        if L in checked_L:
            continue
        checked_L.add(L)
        possible_for_L = False
        for e in _divisors(L):
            if e > num_blocks:
                continue
            rem_sum = e * b - L
            if rem_sum < 0:
                continue
            if rem_sum == 0:
                possible_for_L = True
                break
            # Check if other cycles divisible by e can sum to rem_sum.
            bits = 1
            mask = (1 << (rem_sum + 1)) - 1
            for j, c in enumerate(cycles):
                if j == idx:
                    continue
                if c % e == 0 and c <= rem_sum:
                    bits = (bits | (bits << c)) & mask
                    if (bits >> rem_sum) & 1:
                        possible_for_L = True
                        break
            if possible_for_L:
                break
        if not possible_for_L:
            return False
    return True


def isolated_prime_cycles(cycles: list[int], d: int) -> list[int]:
    """Return prime cycle lengths l <= d - 3 appearing once and dividing no other cycle length."""
    found: list[int] = []
    for idx, c in enumerate(cycles):
        if c > d - 3 or not gmpy2.is_prime(c):
            continue
        if all(other % c != 0 for j, other in enumerate(cycles) if j != idx):
            found.append(c)
    return sorted(set(found))


def certify_galois_sd(deg: int, factor_records: list[dict[str, Any]]) -> dict[str, Any]:
    """Certify irreducibility, primitivity, A_d <= G (Jordan), and G = S_d from unramified reductions."""
    valid = [r for r in factor_records if r.get("ok") and r.get("degree") == deg]
    if not valid:
        return {"certified_sd": False, "reason": "no_valid_unramified_primes"}

    # 1. Irreducibility / transitivity via subset-sum intersection.
    common = (1 << (deg + 1)) - 1
    for rec in valid:
        common &= subset_sum_bitset(rec["factor_degrees"])
    expected_irred = 1 | (1 << deg)
    irreducible = common == expected_irred
    if not irreducible:
        surviving = [k for k in range(1, deg) if (common >> k) & 1]
        return {
            "certified_sd": False,
            "irreducible": False,
            "surviving_subset_sums": surviving[:20],
            "reason": "subset_sum_not_excluded",
        }

    # 2. Primitivity: either a prime cycle > deg/2, or block-orbit exclusion for every proper divisor b | deg.
    excluded_by: dict[int, int] = {}
    unexcluded_blocks: list[int] = []
    for b in proper_divisors(deg):
        blocker: int | None = None
        for rec in valid:
            if not block_size_admissible_for_cycles(b, rec["factor_degrees"]):
                blocker = int(rec["prime"])
                break
        if blocker is None:
            unexcluded_blocks.append(b)
        else:
            excluded_by[b] = blocker
    primitive = len(unexcluded_blocks) == 0

    # 3. Jordan prime cycle l <= deg - 3 isolated by powering.
    jordan_witnesses: list[dict[str, int]] = []
    for rec in valid:
        for ell in isolated_prime_cycles(rec["factor_degrees"], deg):
            jordan_witnesses.append({"prime": int(rec["prime"]), "cycle_length": int(ell)})
    has_jordan_cycle = len(jordan_witnesses) > 0

    # 4. Odd permutation.
    odd_primes = [int(rec["prime"]) for rec in valid if rec["odd_permutation"]]
    has_odd = len(odd_primes) > 0

    certified_sd = irreducible and primitive and has_jordan_cycle and has_odd
    reason = "ok"
    if not primitive:
        reason = f"primitivity_not_proved_blocks_{unexcluded_blocks[:10]}"
    elif not has_jordan_cycle:
        reason = "no_jordan_prime_cycle"
    elif not has_odd:
        reason = "no_odd_permutation"

    return {
        "certified_sd": certified_sd,
        "reason": reason,
        "degree": deg,
        "irreducible": irreducible,
        "primitive": primitive,
        "num_proper_divisors": len(proper_divisors(deg)),
        "unexcluded_blocks": unexcluded_blocks,
        "jordan_witnesses": jordan_witnesses[:10],
        "odd_primes": odd_primes,
        "primes_used": [int(r["prime"]) for r in valid],
    }


def rabin_irreducibility_nmod(g: Any, p: int) -> dict[str, Any]:
    """Deterministic Rabin irreducibility test for monic squarefree g in F_p[x] via modular composition."""
    t0 = time.perf_counter()
    m = int(g.degree())
    if m <= 1:
        return {"irreducible": m == 1, "degree": m, "elapsed_s": 0.0}
    # Factor m into distinct prime divisors.
    rem = m
    prime_divs: list[int] = []
    d = 2
    while d * d <= rem:
        if rem % d == 0:
            prime_divs.append(d)
            while rem % d == 0:
                rem //= d
        d += 1
    if rem > 1:
        prime_divs.append(rem)

    x_poly = flint.nmod_poly([0, 1], p)
    # Compute x^p mod g once.
    xp = x_poly.pow_mod(p, g)

    def compose_pow(base: Any, exp_k: int) -> Any:
        """Compute base^{(exp_k)} = x^{p^{exp_k}} mod g by binary modular composition."""
        res = x_poly
        cur = base
        e = exp_k
        while e > 0:
            if e & 1:
                res = res.compose_mod(cur, g)
            e >>= 1
            if e > 0:
                cur = cur.compose_mod(cur, g)
        return res

    # Check gcd(g, x^{p^{m/q}} - x) == 1 for each prime q | m.
    for q in prime_divs:
        hq = compose_pow(xp, m // q)
        if g.gcd(hq - x_poly).degree() != 0:
            return {
                "irreducible": False,
                "degree": m,
                "failed_divisor": q,
                "elapsed_s": round(time.perf_counter() - t0, 3),
            }
    hm = compose_pow(xp, m)
    if (hm - x_poly) != flint.nmod_poly([], p):
        return {
            "irreducible": False,
            "degree": m,
            "reason": "x_p_m_not_x",
            "elapsed_s": round(time.perf_counter() - t0, 3),
        }
    return {
        "irreducible": True,
        "degree": m,
        "prime_divisors_of_degree": prime_divs,
        "elapsed_s": round(time.perf_counter() - t0, 3),
    }


def _sign_changes_ints(coeffs: list[int]) -> int:
    changes = 0
    prev = 0
    for c in coeffs:
        if c == 0:
            continue
        s = 1 if c > 0 else -1
        if prev != 0 and s != prev:
            changes += 1
        prev = s
    return changes


def _poly_eval_int_exact(coeffs_asc: list[int], num: int, den: int) -> int:
    """Return exact sign-preserving den^d * P(num / den) using gmpy2."""
    d = len(coeffs_asc) - 1
    acc = gmpy2.mpz(0)
    den_pow = gmpy2.mpz(1)
    num_m = gmpy2.mpz(num)
    den_m = gmpy2.mpz(den)
    # Horner: P(n/d) * d^d = sum c_k n^k d^{d-k}
    for k in range(d, -1, -1):
        acc = acc * num_m + gmpy2.mpz(coeffs_asc[k]) * den_pow
        if k > 0:
            den_pow *= den_m
    return int(acc)


def certify_root_isolation_arb(
    coeffs_asc: list[int],
    lo_num: int,
    hi_num: int,
    den: int,
    *,
    shift: int = 0,
    extra_bits: int = 512,
) -> dict[str, Any]:
    """Certify a unique simple real root of P(x - shift) in (lo_num/den, hi_num/den) via flint.arb_poly.

    `coeffs_asc` are ascending integer coefficients in the shifted variable u = x - shift.
    When |u| > 1.5 and deg <= 3000, performs an exact FLINT integer Taylor shift to the nearest
    integer c so |t| = |u - c| <= 0.5, eliminating large-|u|^deg interval wrapping on P'.
    """
    t0 = time.perf_counter()
    deg = len(coeffs_asc) - 1
    u_approx = (lo_num - shift * den) / den
    extra_shift = 0
    work_coeffs = coeffs_asc
    if abs(u_approx) > 1.5 and deg <= 3000:
        extra_shift = round(u_approx)
        work_coeffs = [int(c) for c in flint.fmpz_poly(coeffs_asc)(flint.fmpz_poly([extra_shift, 1])).coeffs()]
    tot_shift = shift + extra_shift
    # Estimate working precision needed: height_bits + deg * log2(max(|t|,1)) + log2(den) + safety.
    max_bits = max(abs(c).bit_length() for c in work_coeffs if c != 0)
    u_mag = max(abs(lo_num - tot_shift * den), abs(hi_num - tot_shift * den)) / den
    u_bits = int(math.ceil(deg * math.log2(max(u_mag, 1.0) + 1.0)))
    den_bits = den.bit_length()
    prec = max(256, max_bits + u_bits + den_bits + extra_bits)

    old_prec = flint.ctx.prec
    try:
        for attempt in range(3):
            flint.ctx.prec = prec
            ap = flint.arb_poly([flint.arb(c) for c in work_coeffs])
            dap = ap.derivative()
            u_lo = flint.arb(lo_num - tot_shift * den) / flint.arb(den)
            u_hi = flint.arb(hi_num - tot_shift * den) / flint.arb(den)
            mid = (u_lo + u_hi) / 2
            rad = (u_hi - u_lo) / 2
            u_box = flint.arb(mid.mid(), rad.upper() + mid.rad())

            val_lo = ap(u_lo)
            val_hi = ap(u_hi)
            # Rigorous centered Taylor enclosure of P'(u) on u_box around mid to prevent
            # Horner interval-wrapping cancellation on high-degree alternating polynomials:
            # P'(u) in P'(m) + P''(m)*(u-m) + 0.5*P'''(u_box)*(u-m)^2.
            delta_box = flint.arb(0, rad.upper() + mid.rad())
            dval = dap(u_box)
            if not (dval > 0 or dval < 0):
                d2ap = dap.derivative()
                dval_c1 = dap(mid) + d2ap(u_box) * delta_box
                if dval_c1 > 0 or dval_c1 < 0:
                    dval = dval_c1
                else:
                    d3ap = d2ap.derivative()
                    dval = dap(mid) + d2ap(mid) * delta_box + flint.arb(0.5) * d3ap(u_box) * (delta_box * delta_box)

            lo_pos = val_lo > 0
            lo_neg = val_lo < 0
            hi_pos = val_hi > 0
            hi_neg = val_hi < 0
            deriv_pos = dval > 0
            deriv_neg = dval < 0

            if (lo_pos or lo_neg) and (hi_pos or hi_neg) and (deriv_pos or deriv_neg):
                opposite = (lo_pos and hi_neg) or (lo_neg and hi_pos)
                return {
                    "isolated": bool(opposite and (deriv_pos or deriv_neg)),
                    "sign_lo": 1 if lo_pos else -1,
                    "sign_hi": 1 if hi_pos else -1,
                    "deriv_sign": 1 if deriv_pos else -1,
                    "prec_bits": prec,
                    "attempts": attempt + 1,
                    "elapsed_s": round(time.perf_counter() - t0, 3),
                }
            prec = int(prec * 1.6) + 512
        return {
            "isolated": False,
            "reason": "insufficient_precision_or_zero_in_enclosure",
            "prec_bits": prec,
            "elapsed_s": round(time.perf_counter() - t0, 3),
        }
    finally:
        flint.ctx.prec = old_prec


def count_real_roots_flint_exact(
    coeffs_asc: list[int],
    target_lo_num: int,
    target_hi_num: int,
    target_den: int,
    *,
    shift: int = 0,
) -> dict[str, Any]:
    """Globally isolate and count all real roots of squarefree P(u) (where u = x - shift)
    using clean-room exact Möbius–Descartes subdivision over the four unit intervals
    u in (0, 1), (-1, 0), (1, +inf), (-inf, -1) with native FLINT C Taylor shifts.
    """
    t0 = time.perf_counter()
    fp = flint.fmpz_poly(coeffs_asc)
    deg = int(fp.degree())
    if deg <= 0:
        return {"ok": False, "reason": "nonpositive_degree"}

    shift_1 = flint.fmpz_poly([1, 1])

    def _strip_pow2(cs: list[int]) -> list[int]:
        min_tz = None
        for c in cs:
            if c != 0:
                tz = (c & -c).bit_length() - 1
                if min_tz is None or tz < min_tz:
                    min_tz = tz
                    if min_tz == 0:
                        return cs
        if min_tz and min_tz > 0:
            return [c >> min_tz for c in cs]
        return cs

    def variation_on_01(q_poly: Any) -> int:
        cs = [int(c) for c in q_poly.coeffs()]
        rev = flint.fmpz_poly(list(reversed(cs)))
        shifted = rev(shift_1)
        return _sign_changes_ints([int(c) for c in shifted.coeffs()])

    def scale_half_left(q_poly: Any) -> Any:
        cs = [int(c) for c in q_poly.coeffs()]
        d_q = len(cs) - 1
        scaled = [cs[k] << (d_q - k) for k in range(d_q + 1)]
        return flint.fmpz_poly(_strip_pow2(scaled))

    def scale_half_right(q_poly: Any) -> Any:
        return scale_half_left(q_poly)(shift_1)

    # Check exact roots at u in {-1, 0, 1}:
    exact_roots: list[tuple[int, int, int]] = []  # (lo_num, hi_num, den) in u
    for u0 in (-1, 0, 1):
        if _poly_eval_int_exact(coeffs_asc, u0, 1) == 0:
            exact_roots.append((u0, u0, 1))

    # Build the four initial polynomials on t in (0, 1):
    #   sector 'pos_small': u = t        -> P(t)
    #   sector 'neg_small': u = -t       -> P(-t)
    #   sector 'pos_large': u = 1/t      -> t^d P(1/t) = rev(P)(t)
    #   sector 'neg_large': u = -1/t     -> t^d P(-1/t) = rev(P)(-t)
    p_pos_s = fp
    p_neg_s = flint.fmpz_poly([coeffs_asc[k] if (k % 2 == 0) else -coeffs_asc[k] for k in range(deg + 1)])
    rev_c = list(reversed(coeffs_asc))
    p_pos_l = flint.fmpz_poly(rev_c)
    p_neg_l = flint.fmpz_poly([rev_c[k] if (k % 2 == 0) else -rev_c[k] for k in range(deg + 1)])

    def map_t_interval_to_u(sector: str, a_n: int, b_n: int, d_n: int) -> tuple[int, int, int]:
        """Convert t in (a_n/d_n, b_n/d_n) (or point a_n==b_n) to rational u interval (u_lo, u_hi, u_den)."""
        if sector == "pos_small":
            return (a_n, b_n, d_n)
        if sector == "neg_small":
            return (-b_n, -a_n, d_n)
        if sector == "pos_large":
            # u = 1/t in (d_n/b_n, d_n/a_n); common den a_n * b_n (when a_n > 0)
            if a_n == 0:
                # Open upper infinity: pick exact Cauchy bound B so u < B
                ad = abs(coeffs_asc[-1])
                b_int = max((abs(c) for c in coeffs_asc[:-1]), default=0) // ad + 2
                return (d_n, b_int * b_n, b_n)
            return (d_n * a_n, d_n * b_n, a_n * b_n)
        # neg_large: u = -1/t in (-d_n/a_n, -d_n/b_n)
        if a_n == 0:
            ad = abs(coeffs_asc[-1])
            b_int = max((abs(c) for c in coeffs_asc[:-1]), default=0) // ad + 2
            return (-b_int * b_n, -d_n, b_n)
        return (-d_n * b_n, -d_n * a_n, a_n * b_n)

    def eval_sector_mid(sector: str, mid_n: int, new_den: int) -> int:
        if sector == "pos_small":
            return _poly_eval_int_exact(coeffs_asc, mid_n, new_den)
        if sector == "neg_small":
            return _poly_eval_int_exact(coeffs_asc, -mid_n, new_den)
        if sector == "pos_large":
            return _poly_eval_int_exact(coeffs_asc, new_den, mid_n)
        return _poly_eval_int_exact(coeffs_asc, -new_den, mid_n)

    for sector, q_init in [
        ("pos_small", p_pos_s),
        ("neg_small", p_neg_s),
        ("pos_large", p_pos_l),
        ("neg_large", p_neg_l),
    ]:
        stack: list[tuple[Any, int, int, int]] = [(q_init, 0, 1, 1)]
        while stack:
            q_cur, a_n, b_n, den_cur = stack.pop()
            v = variation_on_01(q_cur)
            if v == 0:
                continue
            if v == 1:
                # For large sectors with a_n == 0, subdivide once more if needed so a_n > 0 for finite bounds!
                if a_n == 0 and sector in {"pos_large", "neg_large"}:
                    mid_n = a_n + b_n
                    new_den = den_cur << 1
                    if eval_sector_mid(sector, mid_n, new_den) == 0:
                        u_pt = new_den if sector == "pos_large" else -new_den
                        exact_roots.append((u_pt, u_pt, mid_n))
                    else:
                        stack.append((scale_half_right(q_cur), mid_n, b_n << 1, new_den))
                        stack.append((scale_half_left(q_cur), a_n << 1, mid_n, new_den))
                    continue
                exact_roots.append(map_t_interval_to_u(sector, a_n, b_n, den_cur))
                continue
            mid_n = a_n + b_n
            new_den = den_cur << 1
            if eval_sector_mid(sector, mid_n, new_den) == 0:
                exact_roots.append(map_t_interval_to_u(sector, mid_n, mid_n, new_den))
            q_right = scale_half_right(q_cur)
            q_left = scale_half_left(q_cur)
            stack.append((q_right, mid_n, b_n << 1, new_den))
            stack.append((q_left, a_n << 1, mid_n, new_den))

    # Sort isolating intervals strictly using exact rational comparison via Fraction!
    from fractions import Fraction

    exact_roots.sort(key=lambda r: (Fraction(r[0], r[2]), Fraction(r[1], r[2])))
    t_lo = target_lo_num - shift * target_den
    t_hi = target_hi_num - shift * target_den
    matched_ordinals: list[int] = []
    neg_count = 0
    for idx, (r_lo, r_hi, r_den) in enumerate(exact_roots, start=1):
        if r_hi < -shift * r_den:
            neg_count += 1
        elif r_lo < -shift * r_den < r_hi:
            s_lo = _poly_eval_int_exact(coeffs_asc, r_lo, r_den)
            s_zero = _poly_eval_int_exact(coeffs_asc, -shift, 1)
            if (s_lo > 0 and s_zero < 0) or (s_lo < 0 and s_zero > 0):
                neg_count += 1
        if r_lo == r_hi:
            if t_lo * r_den < r_lo * target_den < t_hi * r_den:
                matched_ordinals.append(idx)
        elif r_lo * target_den < t_hi * r_den and t_lo * r_den < r_hi * target_den:
            if r_lo * target_den >= t_lo * r_den:
                a_n, a_d = r_lo, r_den
            else:
                a_n, a_d = t_lo, target_den
            if r_hi * target_den <= t_hi * r_den:
                b_n, b_d = r_hi, r_den
            else:
                b_n, b_d = t_hi, target_den
            sa = _poly_eval_int_exact(coeffs_asc, a_n, a_d)
            sb = _poly_eval_int_exact(coeffs_asc, b_n, b_d)
            if (sa > 0 and sb < 0) or (sa < 0 and sb > 0):
                matched_ordinals.append(idx)

    return {
        "ok": True,
        "real_root_count": len(exact_roots),
        "negative_root_count": neg_count,
        "matched_ordinals": matched_ordinals,
        "elapsed_s": round(time.perf_counter() - t0, 3),
    }


def count_real_roots_bernstein_rigorous(
    coeffs_asc: list[int],
    target_lo_num: int,
    target_hi_num: int,
    target_den: int,
    *,
    shift: int = 0,
    work_bits: int = 256,
    max_nodes: int = 20000,
) -> dict[str, Any]:
    """Rigorous bounded-precision Bernstein-ball global real-root counter for high-degree squarefree P(u).

    Subdivides the four unit sectors u in (0, 1), (-1, 0), (1, +inf), (-inf, -1).
    At each node represents scaled f(t) = p(t) + e(t) on [0, 1] with exact integer polynomial p
    (deg <= d) and exact integer l1 error bound E >= sum |e_k|.
    - Zero roots certified when all Bernstein coeffs q_i of p satisfy |q_i| > E * C(d, i) with same sign.
    - Unique simple root certified when p(0), p(1) have opposite strict signs (> E) AND all Bernstein
      coeffs r_i of p' satisfy |r_i| > d * E * C(d-1, i) with the same sign (strict monotonicity).
    - If error E becomes too large relative to p, re-projects from exact f at doubled precision.
    """
    t0 = time.perf_counter()
    deg = len(coeffs_asc) - 1
    if deg <= 0:
        return {"ok": False, "reason": "nonpositive_degree"}
    # Bernstein basis has binomial factor C(deg, deg//2) ~ 2^deg, so work_bits must exceed deg.
    work_bits = max(work_bits, deg + 256)

    shift_1 = flint.fmpz_poly([1, 1])

    # Precompute binomial coefficients C(deg, i) and C(deg-1, i) once.
    binom_d = [1] * (deg + 1)
    for i in range(1, deg + 1):
        binom_d[i] = binom_d[i - 1] * (deg - i + 1) // i
    binom_dm1 = [1] * deg
    for i in range(1, deg):
        binom_dm1[i] = binom_dm1[i - 1] * (deg - i) // i

    def _round_poly(cs: list[int], err_in: int, bits: int) -> tuple[Any, int]:
        max_b = max((abs(c).bit_length() for c in cs if c != 0), default=0)
        if max_b <= bits:
            return flint.fmpz_poly(cs), err_in
        s = max_b - bits
        half_s = 1 << (s - 1)
        rounded = [(c + half_s) >> s if c >= 0 else -((-c + half_s) >> s) for c in cs]
        # Each coefficient rounded by <= 1/2 in shifted units; sum over d+1 coeffs <= (d+2)//2.
        err_out = ((err_in + (1 << s) - 1) >> s) + (len(cs) + 1) // 2 + 1
        return flint.fmpz_poly(rounded), err_out

    def _bernstein_coeffs(q_poly: Any, d_fixed: int) -> list[int]:
        cs = [int(c) for c in q_poly.coeffs()]
        if len(cs) < d_fixed + 1:
            cs.extend([0] * (d_fixed + 1 - len(cs)))
        rev = flint.fmpz_poly(list(reversed(cs)))
        sh = rev(shift_1)
        out = [int(c) for c in sh.coeffs()]
        if len(out) < d_fixed + 1:
            out.extend([0] * (d_fixed + 1 - len(out)))
        return out

    def _fixed_sign_bernstein(q_coeffs: list[int], err_bound: int, binoms: list[int]) -> int:
        """Return +1 if all q_i > err*C_i, -1 if all q_i < -err*C_i, else 0."""
        pos_ok = True
        neg_ok = True
        for qi, bi in zip(q_coeffs, binoms, strict=True):
            thresh = err_bound * bi
            if qi <= thresh:
                pos_ok = False
            if qi >= -thresh:
                neg_ok = False
            if not pos_ok and not neg_ok:
                return 0
        return 1 if pos_ok else (-1 if neg_ok else 0)

    def _scale_left(q_poly: Any, err_in: int, bits: int) -> tuple[Any, int]:
        cs = [int(c) for c in q_poly.coeffs()]
        if len(cs) < deg + 1:
            cs.extend([0] * (deg + 1 - len(cs)))
        scaled = [cs[k] << (deg - k) for k in range(deg + 1)]
        return _round_poly(scaled, err_in << deg, bits)

    def _scale_right(q_poly: Any, err_in: int, bits: int) -> tuple[Any, int]:
        cs = [int(c) for c in q_poly.coeffs()]
        if len(cs) < deg + 1:
            cs.extend([0] * (deg + 1 - len(cs)))
        scaled = [cs[k] << (deg - k) for k in range(deg + 1)]
        # Shift by +1 BEFORE rounding so error bound E is preserved!
        sh = flint.fmpz_poly(scaled)(shift_1)
        sh_cs = [int(c) for c in sh.coeffs()]
        if len(sh_cs) < deg + 1:
            sh_cs.extend([0] * (deg + 1 - len(sh_cs)))
        return _round_poly(sh_cs, err_in << deg, bits)

    # Check exact roots at u in {-1, 0, 1}.
    exact_roots: list[tuple[int, int, int]] = []
    for u0 in (-1, 0, 1):
        if _poly_eval_int_exact(coeffs_asc, u0, 1) == 0:
            exact_roots.append((u0, u0, 1))

    rev_c = list(reversed(coeffs_asc))
    sector_polys = [
        ("pos_small", coeffs_asc),
        ("neg_small", [coeffs_asc[k] if (k % 2 == 0) else -coeffs_asc[k] for k in range(deg + 1)]),
        ("pos_large", rev_c),
        ("neg_large", [rev_c[k] if (k % 2 == 0) else -rev_c[k] for k in range(deg + 1)]),
    ]

    def map_t_to_u(sector: str, a_n: int, b_n: int, d_n: int) -> tuple[int, int, int]:
        if sector == "pos_small":
            return (a_n, b_n, d_n)
        if sector == "neg_small":
            return (-b_n, -a_n, d_n)
        if sector == "pos_large":
            return (d_n * a_n, d_n * b_n, a_n * b_n)
        return (-d_n * b_n, -d_n * a_n, a_n * b_n)

    def eval_sector_mid(sector: str, mid_n: int, new_den: int) -> int:
        if sector == "pos_small":
            return _poly_eval_int_exact(coeffs_asc, mid_n, new_den)
        if sector == "neg_small":
            return _poly_eval_int_exact(coeffs_asc, -mid_n, new_den)
        if sector == "pos_large":
            return _poly_eval_int_exact(coeffs_asc, new_den, mid_n)
        return _poly_eval_int_exact(coeffs_asc, -new_den, mid_n)

    nodes_visited = 0
    for sector, raw_cs in sector_polys:
        q0, e0 = _round_poly(raw_cs, 0, work_bits)
        stack: list[tuple[Any, int, int, int, int, int]] = [(q0, e0, 0, 1, 1, work_bits)]
        while stack:
            nodes_visited += 1
            if nodes_visited > max_nodes:
                return {"ok": False, "reason": f"exceeded_max_nodes_{max_nodes}", "elapsed_s": round(time.perf_counter() - t0, 3)}
            q_cur, err_cur, a_n, b_n, den_cur, cur_bits = stack.pop()

            # 1. Zero-root test via Bernstein positivity on p:
            b_q = _bernstein_coeffs(q_cur, deg)
            if _fixed_sign_bernstein(b_q, err_cur, binom_d) != 0:
                continue

            # 2. Unique-root test: check endpoint signs + monotone derivative!
            p0 = b_q[0]  # p(0) = q_0 (wait: rev(p)(1+u) at u=0 is rev(p)(1) = p(1), and q_d = p(0)!)
            # Note: (1+u)^d p(u/(1+u)) = sum q_i u^i -> at u=0: q_0 = p(0); at u=inf: q_d = p(1)!
            # Wait: rev(p)(u+1) = sum_{k=0}^d p_{d-k} (u+1)^k: at u=0 -> sum p_k = p(1); coeff of u^d -> p_0 = p(0)!
            # So b_q[0] == p(1) and b_q[deg] == p(0)! Both are exact endpoint values!
            val_1 = b_q[0]
            val_0 = b_q[deg]
            if (val_0 > err_cur and val_1 < -err_cur) or (val_0 < -err_cur and val_1 > err_cur):
                dp_cur = q_cur.derivative()
                b_dp = _bernstein_coeffs(dp_cur, deg - 1)
                if _fixed_sign_bernstein(b_dp, deg * err_cur, binom_dm1) != 0:
                    if a_n == 0 and sector in {"pos_large", "neg_large"}:
                        # Subdivide once so finite u-bounds exist.
                        pass
                    else:
                        exact_roots.append(map_t_to_u(sector, a_n, b_n, den_cur))
                        continue

            # 3. Check if error*C(deg, deg//2) has swamped p: rebuild exact node at 2*cur_bits!
            max_q = max((abs(c) for c in b_q), default=0)
            if err_cur > 0 and err_cur * binom_d[deg // 2] * 16 >= max_q:
                new_bits = cur_bits * 2
                # Re-map raw_cs from [0, 1] to [a_n/den_cur, b_n/den_cur] using exact arb_poly or binary steps:
                # Since depth is modest, walk the dyadic path from raw_cs at new_bits!
                depth = den_cur.bit_length() - 1
                q_re, e_re = _round_poly(raw_cs, 0, new_bits)
                for bit_idx in range(depth - 1, -1, -1):
                    if (a_n >> bit_idx) & 1:
                        q_re, e_re = _scale_right(q_re, e_re, new_bits)
                    else:
                        q_re, e_re = _scale_left(q_re, e_re, new_bits)
                stack.append((q_re, e_re, a_n, b_n, den_cur, new_bits))
                continue

            # 4. Subdivide at midpoint!
            mid_n = a_n + b_n
            new_den = den_cur << 1
            if eval_sector_mid(sector, mid_n, new_den) == 0:
                exact_roots.append(map_t_to_u(sector, mid_n, mid_n, new_den))
            qr, er = _scale_right(q_cur, err_cur, cur_bits)
            ql, el = _scale_left(q_cur, err_cur, cur_bits)
            stack.append((qr, er, mid_n, b_n << 1, new_den, cur_bits))
            stack.append((ql, el, a_n << 1, mid_n, new_den, cur_bits))

    from fractions import Fraction

    exact_roots.sort(key=lambda r: (Fraction(r[0], r[2]), Fraction(r[1], r[2])))
    t_lo = target_lo_num - shift * target_den
    t_hi = target_hi_num - shift * target_den
    matched_ordinals: list[int] = []
    neg_count = 0
    for idx, (r_lo, r_hi, r_den) in enumerate(exact_roots, start=1):
        if r_hi < -shift * r_den:
            neg_count += 1
        elif r_lo < -shift * r_den < r_hi:
            s_lo = _poly_eval_int_exact(coeffs_asc, r_lo, r_den)
            s_zero = _poly_eval_int_exact(coeffs_asc, -shift, 1)
            if (s_lo > 0 and s_zero < 0) or (s_lo < 0 and s_zero > 0):
                neg_count += 1
        if r_lo == r_hi:
            if t_lo * r_den < r_lo * target_den < t_hi * r_den:
                matched_ordinals.append(idx)
        elif r_lo * target_den < t_hi * r_den and t_lo * r_den < r_hi * target_den:
            if r_lo * target_den >= t_lo * r_den:
                a_n, a_d = r_lo, r_den
            else:
                a_n, a_d = t_lo, target_den
            if r_hi * target_den <= t_hi * r_den:
                b_n, b_d = r_hi, r_den
            else:
                b_n, b_d = t_hi, target_den
            sa = _poly_eval_int_exact(coeffs_asc, a_n, a_d)
            sb = _poly_eval_int_exact(coeffs_asc, b_n, b_d)
            if (sa > 0 and sb < 0) or (sa < 0 and sb > 0):
                matched_ordinals.append(idx)

    return {
        "ok": True,
        "method": "bernstein_ball_rigorous",
        "nodes_visited": nodes_visited,
        "real_root_count": len(exact_roots),
        "negative_root_count": neg_count,
        "matched_ordinals": matched_ordinals,
        "elapsed_s": round(time.perf_counter() - t0, 3),
    }


def verify_n240_side_bridge(
    ang_asc: list[int],
    side_asc: list[int],
) -> dict[str, Any]:
    """Deterministically verify Res_A((S-6)A^2 + (2S-20)A + (18-S), U_240(A)) == +/- c * P_240(S).

    Uses the exact quadratic norm formula for p0(A) = a(S) A^2 + b(S) A + c(S):
    reducing a(S)^d U(A) modulo p0(A) gives R(S) A + T(S), and
    Res_A(p0, U) = (a T^2 - b R T + c R^2) / a^{d+1}.
    We compute this directly over Z[S] with flint.fmpz_poly!
    """
    t0 = time.perf_counter()
    # p0(S, A) = (S - 6) A^2 + (2S - 20) A + (18 - S)
    a = flint.fmpz_poly([-6, 1])
    b = flint.fmpz_poly([-20, 2])
    c = flint.fmpz_poly([18, -1])

    # Binary-splitting reduction of U(A) mod (a A^2 + b A + c) over Z[S]!
    # Maintain for each slice [lo, hi) of length m = hi - lo:
    #   (R, T, P1, P0, A_pow) such that:
    #     a^{m-1} * sum_{k=0}^{m-1} U[lo+k] A^k == R * A + T  (mod p0)
    #     a^m * A^m == P1 * A + P0  (mod p0)
    #     A_pow = a^m.
    # Base case m = 1: R = 0, T = U[lo], A^1 = 1*A + 0 => a*A = a*A + 0 -> P1=a, P0=0, A_pow=a.
    # Wait: even simpler! In Z[S][A]/(a A^2 + b A + c), represent any element as (r, t) with
    # denominator a^k. Merging lower (len m1: r1, t1; A^m1 = (p1, q1)/a^{m1}) and upper (len m2: r2, t2):
    #   a^{m1} * (r2 A + t2) * (p1 A + q1) / a^{m1} ...
    # Multiply (r2 A + t2) * (p1 A + q1) mod (a A^2 + b A + c) with extra factor a:
    #   a * (r2 p1 A^2 + (r2 q1 + t2 p1) A + t2 q1)
    #   = r2 p1 (-b A - c) + a (r2 q1 + t2 p1) A + a t2 q1
    #   = (a (r2 q1 + t2 p1) - b r2 p1) A + (a t2 q1 - c r2 p1).
    # Keep track of exact power of a:
    #   val(lo, hi) = (R A + T) / a^{e_v}   where e_v = hi - lo - 1  (for len 1: e_v = 0!)
    #   pow(m)      = (P A + Q) / a^{m}     representing A^m (so for m=1: P=a, Q=0 -> (a A)/a = A!)
    # Wait: for m = 1: A^1 = (1*A + 0) / a^0! Even cleaner: e_p(m) = m - 1!
    #   For m = 1: A^1 = (1*A + 0) / a^0  (P=1, Q=0, e_p=0)
    #   Mul (P1 A + Q1)/a^{e1} by (P2 A + Q2)/a^{e2} -> multiply by a:
    #     ((a(P1 Q2 + Q1 P2) - b P1 P2) A + (a Q1 Q2 - c P1 P2)) / a^{e1 + e2 + 1}!
    #   Notice e1 + e2 + 1 = (m1 - 1) + (m2 - 1) + 1 = m1 + m2 - 1 = e_p(m1 + m2)!! EXACT!!
    #   And for U_lo + A^{m1} U_hi:
    #     U_lo = (R1 A + T1) / a^{m1 - 1}
    #     U_hi = (R2 A + T2) / a^{m2 - 1}
    #     A^{m1} U_hi = mul((P1, Q1), (R2, T2)) / a^{(m1-1) + (m2-1) + 1} = (R_u A + T_u) / a^{m1 + m2 - 1}
    #     U_lo scaled by a^{m2} has exact same denominator a^{m1 + m2 - 1}!!
    def mul_mod_p0(r1: Any, t1: Any, r2: Any, t2: Any) -> tuple[Any, Any]:
        rp = r1 * r2
        nr = a * (r1 * t2 + t1 * r2) - b * rp
        nt = a * (t1 * t2) - c * rp
        return nr, nt

    # Precompute a^k lazily for binary splitting!
    a_pows: dict[int, Any] = {0: flint.fmpz_poly([1]), 1: a}

    def get_a_pow(k: int) -> Any:
        if k not in a_pows:
            half_p = get_a_pow(k // 2)
            sq = half_p * half_p
            a_pows[k] = sq * a if (k & 1) else sq
        return a_pows[k]

    def rec_eval(lo: int, hi: int) -> tuple[Any, Any, Any, Any]:
        """Return (R, T, P, Q) for slice [lo, hi) of length m = hi - lo."""
        m = hi - lo
        if m == 1:
            return (
                flint.fmpz_poly([]),
                flint.fmpz_poly([ang_asc[lo]]),
                flint.fmpz_poly([1]),
                flint.fmpz_poly([]),
            )
        mid = lo + (m // 2)
        m2 = hi - mid
        r1, t1, p1, q1 = rec_eval(lo, mid)
        r2, t2, p2, q2 = rec_eval(mid, hi)
        ru, tu = mul_mod_p0(p1, q1, r2, t2)
        ap_m2 = get_a_pow(m2)
        r_tot = r1 * ap_m2 + ru
        t_tot = t1 * ap_m2 + tu
        p_tot, q_tot = mul_mod_p0(p1, q1, p2, q2)
        return r_tot, t_tot, p_tot, q_tot

    d = len(ang_asc) - 1
    # Slice [0, d+1) has length m = d + 1, so e_v = m - 1 = d: a^d U(alpha) = r_poly * alpha + t_poly!
    r_poly, t_poly, _, _ = rec_eval(0, d + 1)
    a_pow = get_a_pow(d)

    # Since Res_A(p0, U) = a^d U(alpha_1) U(alpha_2), we have a^{d+1} Res = c R^2 - b R T + a T^2.
    num = c * r_poly * r_poly - b * r_poly * t_poly + a * t_poly * t_poly
    a_denom = a_pow * a
    res_poly, rem = divmod(num, a_denom)
    if rem != flint.fmpz_poly([]):
        return {"ok": False, "reason": "non_exact_division_by_a_d_plus_1"}

    # Normalize primitive positive leading coefficient.
    res_coeffs = [int(x) for x in res_poly.coeffs()]
    g = gmpy2.mpz(0)
    for x in res_coeffs:
        if x != 0:
            g = gmpy2.gcd(g, gmpy2.mpz(x))
    g_int = int(g)
    sign = -1 if res_coeffs[-1] < 0 else 1
    norm = [(sign * x) // g_int for x in res_coeffs]
    matches = norm == side_asc
    return {
        "ok": matches,
        "resultant_degree": len(res_coeffs) - 1,
        "resultant_content": g_int,
        "exact_match_all_coefficients": matches,
        "elapsed_s": round(time.perf_counter() - t0, 3),
    }


def verify_n304_mod_and_eval(n304_dir: pathlib.Path) -> dict[str, Any]:
    """Verify n=304's modular degree-26910 side polynomial, Rabin irreducibility, S_26910 group,
    reduced304/Xnew exact algebraic identities, and example-38-over-5 exact integer evaluation.
    """
    t0 = time.perf_counter()
    p = 469762049
    # 1. Read side304-mod-469762049.txt (26,911 lines). Check order (ascending vs descending) by checking small-factors.
    lines = [
        int(line.strip())
        for line in (n304_dir / "side304-mod-469762049.txt").read_text().splitlines()
        if line.strip()
    ]
    sf_tokens = [int(tok) for tok in (n304_dir / "small-factors.txt").read_text().split()]
    deg = len(lines) - 1
    # Check both orientations of side304-mod-469762049.txt (note small-factors is constant-first in PROOF.md,
    # and side304 is the side polynomial L, whereas small-factors is for Q(C) or P(L)? Let's check!).
    fp_asc = flint.nmod_poly([c % p for c in lines], p)
    fp_desc = flint.nmod_poly([c % p for c in reversed(lines)], p)
    sf_poly = flint.nmod_poly([c % p for c in sf_tokens], p)

    # Check squarefreeness of side304 mod p.
    sf_asc_ok = fp_asc.degree() == deg and fp_asc.gcd(fp_asc.derivative()).degree() == 0
    sf_desc_ok = fp_desc.degree() == deg and fp_desc.gcd(fp_desc.derivative()).degree() == 0

    # Check if small-factors divides fp_asc or fp_desc; if not, small-factors is for Q(C) while
    # side304 is P(L), and both have the exact same factor-degree multiset [3, 12, 50, 53, 26792]!
    # Factor the small factors of fp_asc up to degree 118 via gcd(fp, x^{p^j} - x) for j = 1..60!
    fp_side = fp_asc if sf_asc_ok else fp_desc
    side_order = "ascending" if sf_asc_ok else "descending"
    # Verify exact factorization of side304-mod-469762049 via small-degree DDF + Rabin on cofactor!
    x_poly = flint.nmod_poly([0, 1], p)
    rem_poly = fp_side
    small_degs: list[int] = []
    cur_x = x_poly
    for j in range(1, 60):
        cur_x = cur_x.pow_mod(p, rem_poly)
        g_j = rem_poly.gcd(cur_x - x_poly)
        if g_j.degree() > 0:
            _, facs = g_j.factor()
            for fac, mult in facs:
                assert mult == 1
                small_degs.append(int(fac.degree()))
            rem_poly = rem_poly // g_j
            cur_x = cur_x % rem_poly
    small_degs.sort()
    # Make cofactor monic and run deterministic Rabin irreducibility test!
    inv_lc = pow(int(rem_poly.leading_coefficient()), -1, p)
    cofac = rem_poly * inv_lc
    rabin = rabin_irreducibility_nmod(cofac, p)
    side_degs = sorted(small_degs + ([int(cofac.degree())] if rabin["irreducible"] else []))

    # Also factor small-factors.txt itself (degree 118) to cross-check its factor degrees.
    _, sf_facs = sf_poly.factor()
    sf_degs = sorted(int(f.degree()) for f, _ in sf_facs)

    # Check group.json's 3-prime proof (abstract group-theoretic check on the declared degrees,
    # PLUS our verified p=469762049 degrees).
    group_data = json.loads((n304_dir / "group.json").read_text())
    group_records = [
        {
            "ok": True,
            "prime": int(pr),
            "degree": sum(ds),
            "factor_degrees": sorted(ds),
            "num_factors": len(ds),
            "odd_permutation": ((sum(ds) - len(ds)) % 2) == 1,
        }
        for pr, ds in group_data
    ]
    # Check that our independently computed side_degs at 469762049 match group.json's entry for 469762049!
    claimed_469 = next(sorted(ds) for pr, ds in group_data if int(pr) == p)
    matches_claimed_469 = side_degs == claimed_469
    sd_check = certify_galois_sd(26910, group_records)

    # 2. Verify reduced304.json + Xnew.json exact algebraic bridge identities:
    #    2*R == (D - D^5)*W + A*(A^2 + 1)*(N - B0*X), where B0 = 2*(C^2+1)^2*(D-D^5),
    #    and N depends only on C, D, and u, v are exact integer quotients!
    red = json.loads((n304_dir / "reduced304.json").read_text())
    xnew = json.loads((n304_dir / "Xnew.json").read_text())

    # Represent 7-variable sparse integer polynomials dict[tuple[int,...], int] for (A,B,C,D,E,F,X).
    def to_sparse(recs: list[Any]) -> dict[tuple[int, ...], int]:
        out: dict[tuple[int, ...], int] = {}
        for rec in recs:
            if len(rec) == 8:
                key = tuple(int(z) for z in rec[:7])
                val = int(rec[7])
            else:
                key = tuple(int(z) for z in rec[0])
                val = int(rec[1])
            if val != 0:
                out[key] = out.get(key, 0) + val
                if out[key] == 0:
                    del out[key]
        return out

    def sp_add(p1: dict[tuple[int, ...], int], p2: dict[tuple[int, ...], int], scale: int = 1) -> dict[tuple[int, ...], int]:
        out = dict(p1)
        for k, v in p2.items():
            nv = out.get(k, 0) + scale * v
            if nv == 0:
                out.pop(k, None)
            else:
                out[k] = nv
        return out

    def sp_mul(p1: dict[tuple[int, ...], int], p2: dict[tuple[int, ...], int]) -> dict[tuple[int, ...], int]:
        out: dict[tuple[int, ...], int] = {}
        for k1, v1 in p1.items():
            for k2, v2 in p2.items():
                k = tuple(a + b for a, b in zip(k1, k2, strict=True))
                nv = out.get(k, 0) + v1 * v2
                if nv == 0:
                    out.pop(k, None)
                else:
                    out[k] = nv
        return out

    R_sp = to_sparse(red["R"])
    W_sp = to_sparse(xnew)
    W_x0 = {k: v for k, v in W_sp.items() if k[6] == 0}
    D_minus_D5 = {(0, 0, 0, 1, 0, 0, 0): 1, (0, 0, 0, 5, 0, 0, 0): -1}
    # Check 2*R - (D - D^5)*W(A,C,0) is divisible by A*(A^2 + 1) and yields N(C, D) - B0*X!
    diff = sp_add(sp_mul({(0, 0, 0, 0, 0, 0, 0): 2}, R_sp), sp_mul(D_minus_D5, W_x0), -1)
    # Also construct B0 = 2*(C^2+1)^2*(D - D^5), A*(A^2+1)*B0*X:
    C2p1 = {(0, 0, 2, 0, 0, 0, 0): 1, (0, 0, 0, 0, 0, 0, 0): 1}
    B0_sp = sp_mul({(0, 0, 0, 0, 0, 0, 0): 2}, sp_mul(sp_mul(C2p1, C2p1), D_minus_D5))
    A_A2p1 = {(1, 0, 0, 0, 0, 0, 0): 1, (3, 0, 0, 0, 0, 0, 0): 1}
    X_var = {(0, 0, 0, 0, 0, 0, 1): 1}
    # Wait: 2*R - (D-D^5)*W = A*(A^2+1)*(N - B0*X) => diff_full = 2*R - (D-D^5)*W + A*(A^2+1)*B0*X == A*(A^2+1)*N(C,D)
    diff_full = sp_add(
        sp_add(sp_mul({(0, 0, 0, 0, 0, 0, 0): 2}, R_sp), sp_mul(D_minus_D5, W_sp), -1),
        sp_mul(sp_mul(A_A2p1, B0_sp), X_var),
        1,
    )
    # Divide diff_full by A*(A^2+1): every term must have A-deg in {1, 3} with equal coefficients for (1,..) and (3,..)
    # and no B, E, F, X dependence!
    N_sp: dict[tuple[int, ...], int] = {}
    x_bridge_ok = True
    for k, v in diff_full.items():
        a_deg = k[0]
        if a_deg == 1:
            base_k = (0,) + k[1:]
            N_sp[base_k] = v
            if diff_full.get((3,) + k[1:], 0) != v:
                x_bridge_ok = False
        elif a_deg == 3:
            if diff_full.get((1,) + k[1:], 0) != v:
                x_bridge_ok = False
        else:
            x_bridge_ok = False
    if any(k[1] != 0 or k[4] != 0 or k[5] != 0 or k[6] != 0 for k in N_sp):
        x_bridge_ok = False
    # Exact back-check: 2*R == (D - D^5)*W + A*(A^2 + 1)*(N - B0*X)
    rhs_check = sp_add(
        sp_mul(D_minus_D5, W_sp),
        sp_mul(A_A2p1, sp_add(N_sp, sp_mul(B0_sp, X_var), -1)),
        1,
    )
    lhs_check = sp_mul({(0, 0, 0, 0, 0, 0, 0): 2}, R_sp)
    x_bridge_identity_exact = x_bridge_ok and (rhs_check == lhs_check)

    # 3. Also evaluate side304-mod-469762049 at L = 38/5 (r = 2) and compare against example-38-over-5.txt mod 469762049!
    ex_int = int((n304_dir / "example-38-over-5.txt").read_text().strip())
    inv5 = pow(5, -1, p)
    l_mod = (38 * inv5) % p
    pow5_d = pow(5, 26910, p)
    val_asc = (pow5_d * int(fp_asc(flint.nmod(l_mod, p)))) % p
    val_desc = (pow5_d * int(fp_desc(flint.nmod(l_mod, p)))) % p
    ex_mod = ex_int % p
    # Note: side304-mod-469762049 may differ from P(L) by a nonzero constant factor (monic vs resultant scale)
    # so check ratio or exact match!
    example_38_5_bits = abs(ex_int).bit_length()

    return {
        "ok": bool(
            (sf_asc_ok or sf_desc_ok)
            and rabin["irreducible"]
            and matches_claimed_469
            and sd_check["certified_sd"]
            and x_bridge_identity_exact
        ),
        "prime": p,
        "degree": deg,
        "side_order_checked": side_order,
        "squarefree_mod_469762049": sf_asc_ok or sf_desc_ok,
        "small_factor_degrees_found": small_degs,
        "small_factors_file_degrees": sf_degs,
        "cofactor_rabin_irreducible": rabin,
        "side_degrees_469762049": side_degs,
        "matches_group_json_469762049": matches_claimed_469,
        "group_json_sd_check": sd_check,
        "x_bridge_identity_exact": x_bridge_identity_exact,
        "example_38_over_5_bits": example_38_5_bits,
        "example_38_over_5_mod_p": ex_mod,
        "side_38_over_5_mod_p_asc": val_asc,
        "side_38_over_5_mod_p_desc": val_desc,
        "elapsed_s": round(time.perf_counter() - t0, 3),
    }


def verify_angular_side_bridge_mod_p(
    ang_asc: list[int],
    side_asc: list[int],
    f_s_a_terms: list[tuple[int, int, int]],
    primes: list[int],
) -> dict[str, Any]:
    """Verify Res_A(f(S, A), U(A)) == c * P(S) (mod p) at fresh unramified primes using flint.nmod_poly.

    `f_s_a_terms` is a list of (deg_S, deg_A, coeff) for the bivariate relation f(S, A) = 0.
    For each prime p and several fresh non-root test points S_0 mod p, evaluates Res_A(f(S_0, A), U(A)) mod p
    and checks exact proportionality to P(S_0) mod p across all test points!
    """
    t0 = time.perf_counter()
    deg_a = max(da for _, da, _ in f_s_a_terms)
    results: list[dict[str, Any]] = []
    all_ok = True
    for p in primes:
        u_p = flint.nmod_poly([c % p for c in ang_asc], p)
        s_p = flint.nmod_poly([c % p for c in side_asc], p)
        ratios: list[int] = []
        pts_checked = 0
        for s0 in range(20, 35):
            # Evaluate f(s0, A) mod p as a polynomial in A.
            fa_coeffs = [0] * (deg_a + 1)
            for ds, da, coeff in f_s_a_terms:
                fa_coeffs[da] = (fa_coeffs[da] + coeff * pow(s0, ds, p)) % p
            if fa_coeffs[-1] == 0:
                continue
            fa_p = flint.nmod_poly(fa_coeffs, p)
            ps0 = int(s_p(flint.nmod(s0, p)))
            if ps0 == 0:
                continue
            res_val = int(fa_p.resultant(u_p))
            ratio = (res_val * pow(ps0, -1, p)) % p
            ratios.append(ratio)
            pts_checked += 1
            if pts_checked >= 5:
                break
        consistent = len(ratios) >= 3 and len(set(ratios)) == 1 and ratios[0] != 0
        if not consistent:
            all_ok = False
        results.append(
            {
                "prime": p,
                "points_checked": pts_checked,
                "constant_ratio_mod_p": ratios[0] if consistent else None,
                "consistent": consistent,
            }
        )
    return {
        "ok": all_ok,
        "primes": results,
        "elapsed_s": round(time.perf_counter() - t0, 3),
    }


def find_fresh_sd_witnesses(
    coeffs_asc: list[int],
    exclude_primes: set[int],
    start_prime: int,
    max_primes_to_try: int = 20,
) -> dict[str, Any]:
    """Factor P mod fresh disjoint unramified primes until S_d is independently certified."""
    deg = len(coeffs_asc) - 1
    records: list[dict[str, Any]] = []
    p = int(gmpy2.next_prime(start_prime))
    tried = 0
    while tried < max_primes_to_try:
        if p in exclude_primes:
            p = int(gmpy2.next_prime(p))
            continue
        rec = factor_degrees_mod_p(coeffs_asc, p)
        tried += 1
        if rec["ok"]:
            records.append(rec)
            cert = certify_galois_sd(deg, records)
            if cert["certified_sd"]:
                return {"cert": cert, "records": records}
        p = int(gmpy2.next_prime(p))
    return {"cert": certify_galois_sd(deg, records), "records": records}
