"""Clean-room exact polynomial & number-field verifier for n=83, 206, 235, 236 (#1127 Part 1).

Independently verifies:
- n=83: Chang's degree-672 polynomial against main's kingbird receipt and sign change.
- n=206: degree-56 irreducibility, side polynomial identity, and full exact Q[t]/(f_56)
  geometry check (all 206 unit norms, 824 walls, 21,115 pairs, exact mod-f zero contacts,
  and sharp negative controls).
- n=236: degree-110 irreducibility, side polynomial identity, and exact satisfaction of
  all 3 multivariate contact equations by angle-field-map.json modulo f_110.
- n=235: degree-83 irreducibility, Ellsworth-Cantrell side polynomial identity, and full
  exact Q[t]/(f_83) geometry check (all 235 unit norms, 940 walls, 27,495 pairs, exact
  mod-f zero contacts, comparison vs main, and sharp negative controls).
"""

from __future__ import annotations

import gzip
import hashlib
import json
import math
import pathlib
import re
import sys
import time
from fractions import Fraction
from typing import Any

import gmpy2
import sympy as sp
import yaml
from mpmath import iv, mp
from sympy.polys.densearith import dup_add, dup_mul, dup_rem
from sympy.polys.domains import QQ, ZZ
from sympy.polys.galoistools import gf_irreducible_p

IV: Any = iv
MP: Any = mp
GF_IRREDUCIBLE_P: Any = gf_irreducible_p
DUP_ADD: Any = dup_add
DUP_MUL: Any = dup_mul
DUP_REM: Any = dup_rem

INNER_ROOT = pathlib.Path("/Volumes/spud-ext3/tmp/r1127_exact11/inner")
FRONTIER_ROOT = pathlib.Path("/Users/levy/wrk/github/squares/packing/frontier")
KINGBIRD_83 = pathlib.Path(
    "/Users/levy/wrk/github/squares/packing/resources/web/known-best-packings/receipts/"
    "kingbird-n083-root-polynomial.json"
)
OUT_PATH = pathlib.Path(
    "/Volumes/spud-ext3/squares-intake-2026-12-06/staging/review-1127-exact11/"
    "packing/resources/web/de-winter-1127-exact11-review-2026-12-06/out/"
    "cleanroom-number-fields-receipt.json"
)


def poly_trim(a: list[Any]) -> list[Any]:
    z = gmpy2.mpq(0)
    end = len(a)
    while end > 0 and a[end - 1] == z:
        end -= 1
    return a[:end]


def poly_add(a: list[Any], b: list[Any]) -> list[Any]:
    n = max(len(a), len(b))
    z = gmpy2.mpq(0)
    out = [(a[i] if i < len(a) else z) + (b[i] if i < len(b) else z) for i in range(n)]
    return poly_trim(out)


def poly_sub(a: list[Any], b: list[Any]) -> list[Any]:
    n = max(len(a), len(b))
    z = gmpy2.mpq(0)
    out = [(a[i] if i < len(a) else z) - (b[i] if i < len(b) else z) for i in range(n)]
    return poly_trim(out)


def poly_neg(a: list[Any]) -> list[Any]:
    return [-x for x in a]


def poly_scale(a: list[Any], s: Any) -> list[Any]:
    if s == 0:
        return []
    return [x * s for x in a]


def poly_mod(a: list[Any], f: list[Any]) -> list[Any]:
    """Remainder of a modulo f (ascending powers)."""
    r = list(poly_trim(a))
    deg_f = len(f) - 1
    lc_f = f[deg_f]
    while len(r) - 1 >= deg_f:
        shift = len(r) - 1 - deg_f
        q = r[-1] / lc_f
        r.pop()
        for i in range(deg_f):
            if f[i] != 0:
                r[shift + i] = r[shift + i] - q * f[i]
        r = poly_trim(r)
    return r


def poly_mul_mod(a: list[Any], b: list[Any], f: list[Any]) -> list[Any]:
    if not a or not b:
        return []
    if len(a) == 1:
        s = a[0]
        return b if s == 1 else poly_scale(b, s)
    if len(b) == 1:
        s = b[0]
        return a if s == 1 else poly_scale(a, s)
    z = gmpy2.mpq(0)
    prod = [z] * (len(a) + len(b) - 1)
    for i, ai in enumerate(a):
        if ai == z:
            continue
        for j, bj in enumerate(b):
            if bj != z:
                prod[i + j] = prod[i + j] + ai * bj
    return poly_mod(prod, f)


def poly_inv_mod(a: list[Any], f: list[Any]) -> list[Any]:
    """Extended Euclidean algorithm in Q[t] returning a^{-1} mod f."""
    r0, r1 = poly_trim(f), poly_mod(a, f)
    t0: list[Any] = []
    t1: list[Any] = [gmpy2.mpq(1)]
    while r1:
        rem = list(r0)
        deg1 = len(r1) - 1
        lc1 = r1[deg1]
        q_coeffs = [gmpy2.mpq(0)] * max(0, len(rem) - deg1)
        while len(rem) - 1 >= deg1:
            sh = len(rem) - 1 - deg1
            qc = rem[-1] / lc1
            q_coeffs[sh] = qc
            rem.pop()
            for i in range(deg1):
                rem[sh + i] = rem[sh + i] - qc * r1[i]
            rem = poly_trim(rem)
        q_poly = poly_trim(q_coeffs)
        qt1 = [gmpy2.mpq(0)] * (len(q_poly) + len(t1) - 1) if q_poly and t1 else []
        for i, qi in enumerate(q_poly):
            for j, tj in enumerate(t1):
                qt1[i + j] = qt1[i + j] + qi * tj
        t_new = poly_sub(t0, poly_trim(qt1))
        r0, r1 = r1, rem
        t0, t1 = t1, t_new
    assert len(r0) == 1, "Polynomial is not invertible modulo f"
    inv_c = gmpy2.mpq(1) / r0[0]
    return poly_mod(poly_scale(t0, inv_c), f)


def poly_eval_rat_mod_poly(
    outer_asc: list[int],
    num_nf: list[Any],
    den_nf: list[Any],
    f: list[Any],
) -> list[Any]:
    """Homogenized Horner: D^d * outer(N/D) mod f via SymPy/GMP dense QQ arithmetic."""
    f_desc = [QQ(int(c.numerator), int(c.denominator)) for c in reversed(f)]
    num_desc = [QQ(int(c.numerator), int(c.denominator)) for c in reversed(num_nf)]
    den_desc = [QQ(int(c.numerator), int(c.denominator)) for c in reversed(den_nf)]
    deg = len(outer_asc) - 1
    acc: list[Any] = [QQ(outer_asc[deg])]
    d_pow: list[Any] = [QQ(1)]
    for k in range(deg - 1, -1, -1):
        d_pow = DUP_REM(DUP_MUL(d_pow, den_desc, QQ), f_desc, QQ)
        acc = DUP_REM(DUP_MUL(acc, num_desc, QQ), f_desc, QQ)
        if outer_asc[k] != 0:
            ck = QQ(outer_asc[k])
            acc = DUP_ADD(acc, [c * ck for c in d_pow], QQ)
    return [gmpy2.mpq(int(c.numerator), int(c.denominator)) for c in reversed(acc)]


def poly_eval_exact_mpq(coeffs_asc: list[int], x: Any) -> Any:
    acc = gmpy2.mpq(0)
    for c in reversed(coeffs_asc):
        acc = acc * x + c
    return acc


def poly_eval_iv(coeffs_asc: list[Any], x_iv: Any) -> Any:
    """Horner evaluation of polynomial (mpq or int coeffs) at interval x_iv."""
    acc = IV.mpf(0)
    for c in reversed(coeffs_asc):
        if isinstance(c, int):
            cv = IV.mpf(c)
        else:
            cv = IV.mpf(int(c.numerator)) / IV.mpf(int(c.denominator))
        acc = acc * x_iv + cv
    return acc


def mpq_from_str(s: str) -> Any:
    return gmpy2.mpq(s.strip())


def parse_nf_elem(raw: list[str]) -> list[Any]:
    return poly_trim([mpq_from_str(s) for s in raw])


def prove_irreducible_mod_prime(
    coeffs_asc: list[int],
    *,
    try_first: int | None = None,
) -> dict[str, Any]:
    """Find a small prime p not dividing leading coeff where f is irreducible over F_p."""
    deg = len(coeffs_asc) - 1
    lc = abs(coeffs_asc[-1])
    content = 0
    for c in coeffs_asc:
        content = math.gcd(content, abs(c))

    candidates: list[int] = []
    if try_first is not None:
        candidates.append(try_first)
    candidates.extend(int(p) for p in sp.primerange(3, 1000) if int(p) != try_first)

    for p in candidates:
        if lc % p == 0:
            continue
        coeffs_p = [ZZ(c % p) for c in reversed(coeffs_asc)]
        if GF_IRREDUCIBLE_P(coeffs_p, p, ZZ):
            return {
                "irreducible_over_Q": True,
                "witness_prime": p,
                "degree": deg,
                "content": content,
            }
    return {
        "irreducible_over_Q": False,
        "witness_prime": None,
        "degree": deg,
        "content": content,
    }


def prove_unique_root_in_interval(coeffs_asc: list[int], lo: Any, hi: Any) -> dict[str, Any]:
    """Prove exact sign change at endpoints and monotone (f' != 0) on [lo, hi]."""
    v_lo = poly_eval_exact_mpq(coeffs_asc, lo)
    v_hi = poly_eval_exact_mpq(coeffs_asc, hi)
    s_lo = 1 if v_lo > 0 else (-1 if v_lo < 0 else 0)
    s_hi = 1 if v_hi > 0 else (-1 if v_hi < 0 else 0)
    assert s_lo * s_hi < 0, f"Endpoints do not have opposite signs: {s_lo}, {s_hi}"
    lo_iv = IV.mpf(int(lo.numerator)) / IV.mpf(int(lo.denominator))
    hi_iv = IV.mpf(int(hi.numerator)) / IV.mpf(int(hi.denominator))
    x_iv = IV.mpf([lo_iv.a, hi_iv.b])
    dcoeffs = [i * coeffs_asc[i] for i in range(1, len(coeffs_asc))]
    df_iv = poly_eval_iv(dcoeffs, x_iv)
    unique = bool(df_iv.a > 0 or df_iv.b < 0)
    assert unique, "Derivative interval contains 0"
    return {
        "sign_lo": s_lo,
        "sign_hi": s_hi,
        "derivative_nonzero_on_interval": unique,
        "unique_root_proved": True,
    }


def exact_abs_dot_nf(
    p_vec: tuple[list[Any], list[Any]],
    q_vec: tuple[list[Any], list[Any]],
    p_iv: tuple[Any, Any],
    q_iv: tuple[Any, Any],
    f_nf: list[Any],
) -> list[Any]:
    """Exact |p . q| in Q[t]/(f) using interval sign for nonzero elements."""
    d_nf = poly_add(
        poly_mul_mod(p_vec[0], q_vec[0], f_nf),
        poly_mul_mod(p_vec[1], q_vec[1], f_nf),
    )
    if not d_nf:
        return []
    d_iv = p_iv[0] * q_iv[0] + p_iv[1] * q_iv[1]
    if d_iv.a > 0:
        return d_nf
    if d_iv.b < 0:
        return poly_neg(d_nf)
    raise AssertionError("Ambiguous dot-product sign on nonzero field element")


def verify_nf_geometry(
    squares_nf: list[tuple[list[Any], list[Any], list[Any], list[Any]]],
    side_nf: list[Any],
    f_nf: list[Any],
    t_iv: Any,
    *,
    check_exact_contacts: bool = True,
) -> dict[str, Any]:
    """Full exact number-field geometry check: interval separation + exact mod-f contacts."""
    n = len(squares_nf)
    one_nf = [gmpy2.mpq(1)]
    half_iv = IV.mpf("0.5")

    # Verify exact unit norms mod f and build compact orientation table
    orient_list: list[tuple[list[Any], list[Any]]] = []
    orient_map: dict[tuple[tuple[Any, ...], tuple[Any, ...]], int] = {}
    sq_oid: list[int] = []
    for _, _, ux, uy in squares_nf:
        key = (tuple(ux), tuple(uy))
        oid = orient_map.get(key)
        if oid is None:
            norm2 = poly_add(poly_mul_mod(ux, ux, f_nf), poly_mul_mod(uy, uy, f_nf))
            assert norm2 == one_nf, "Exact unit norm failed mod f!"
            oid = len(orient_list)
            orient_map[key] = oid
            orient_list.append((ux, uy))
        sq_oid.append(oid)

    orient_iv = [(poly_eval_iv(ux, t_iv), poly_eval_iv(uy, t_iv)) for ux, uy in orient_list]
    # Cache half-projection h(oid, axis_oid, axis_perp) in exact Q[t]/(f)
    h_cache: dict[tuple[int, int, int], list[Any]] = {}

    def get_half_proj(oid: int, axis_oid: int, axis_perp: int) -> list[Any]:
        ckey = (oid, axis_oid, axis_perp)
        cached = h_cache.get(ckey)
        if cached is not None:
            return cached
        ux, uy = orient_list[oid]
        vx, vy = poly_neg(uy), ux
        uxi, uyi = orient_iv[oid]
        vxi, vyi = -uyi, uxi
        aux, auy = orient_list[axis_oid]
        auxi, auyi = orient_iv[axis_oid]
        a_vec = (aux, auy) if axis_perp == 0 else (poly_neg(auy), aux)
        a_iv = (auxi, auyi) if axis_perp == 0 else (-auyi, auxi)
        d1 = exact_abs_dot_nf((ux, uy), a_vec, (uxi, uyi), a_iv, f_nf)
        d2 = exact_abs_dot_nf((vx, vy), a_vec, (vxi, vyi), a_iv, f_nf)
        res = poly_scale(poly_add(d1, d2), gmpy2.mpq(1, 2))
        h_cache[ckey] = res
        return res

    side_iv = poly_eval_iv(side_nf, t_iv)
    sq_iv: list[tuple[Any, Any, Any, Any]] = []
    ex_lo_iv: list[Any] = []
    ex_hi_iv: list[Any] = []
    ey_lo_iv: list[Any] = []
    ey_hi_iv: list[Any] = []

    wall_strict_pos = 0
    wall_exact_zero = 0
    wall_violations = 0

    def nf_abs_by_iv(elem: list[Any], e_iv: Any) -> list[Any]:
        if not elem:
            return []
        if e_iv.a > 0:
            return elem
        if e_iv.b < 0:
            return poly_neg(elem)
        raise AssertionError("Ambiguous sign on nonzero field element")

    for i, (cx, cy, ux, uy) in enumerate(squares_nf):
        cxi, cyi = poly_eval_iv(cx, t_iv), poly_eval_iv(cy, t_iv)
        uxi, uyi = orient_iv[sq_oid[i]]
        sq_iv.append((cxi, cyi, uxi, uyi))
        vxi, vyi = -uyi, uxi
        hxi = half_iv * (abs(uxi) + abs(vxi))
        hyi = half_iv * (abs(uyi) + abs(vyi))
        xlo, xhi = cxi - hxi, cxi + hxi
        ylo, yhi = cyi - hyi, cyi + hyi
        ex_lo_iv.append(xlo)
        ex_hi_iv.append(xhi)
        ey_lo_iv.append(ylo)
        ey_hi_iv.append(yhi)

        for w_idx, w_iv in enumerate((xlo, side_iv - xhi, ylo, side_iv - yhi)):
            if w_iv.a > 0:
                wall_strict_pos += 1
            elif w_iv.b < 0:
                wall_violations += 1
            elif check_exact_contacts:
                au = nf_abs_by_iv(ux, uxi)
                av = nf_abs_by_iv(uy, uyi)
                h_nf = poly_scale(poly_add(au, av), gmpy2.mpq(1, 2))
                if w_idx == 0:
                    m_nf = poly_sub(cx, h_nf)
                elif w_idx == 1:
                    m_nf = poly_sub(side_nf, poly_add(cx, h_nf))
                elif w_idx == 2:
                    m_nf = poly_sub(cy, h_nf)
                else:
                    m_nf = poly_sub(side_nf, poly_add(cy, h_nf))
                if not m_nf:
                    wall_exact_zero += 1
                else:
                    msg = f"Nonzero wall margin straddles 0 on sq {i}, w {w_idx}"
                    raise AssertionError(msg)

    pair_strict_pos = 0
    pair_exact_zero = 0
    pair_overlaps = 0

    for i in range(n):
        cxi, cyi, uxi, uyi = sq_iv[i]
        vxi, vyi = -uyi, uxi
        xlo_i, xhi_i = ex_lo_iv[i], ex_hi_iv[i]
        ylo_i, yhi_i = ey_lo_iv[i], ey_hi_iv[i]
        oi = sq_oid[i]
        for j in range(i + 1, n):
            if (
                ex_lo_iv[j].a > xhi_i.b
                or xlo_i.a > ex_hi_iv[j].b
                or ey_lo_iv[j].a > yhi_i.b
                or ylo_i.a > ey_hi_iv[j].b
            ):
                pair_strict_pos += 1
                continue
            cxj, cyj, uxj, uyj = sq_iv[j]
            vxj, vyj = -uyj, uxj
            dx_iv, dy_iv = cxj - cxi, cyj - cyi
            axes_iv = ((uxi, uyi), (vxi, vyi), (uxj, uyj), (vxj, vyj))
            best_lo = MP.mpf("-1e99")
            best_hi = MP.mpf("-1e99")
            contact_axes: list[int] = []
            for a_idx, (ax, ay) in enumerate(axes_iv):
                proj = abs(dx_iv * ax + dy_iv * ay)
                hi_i = half_iv * (abs(uxi * ax + uyi * ay) + abs(vxi * ax + vyi * ay))
                hi_j = half_iv * (abs(uxj * ax + uyj * ay) + abs(vxj * ax + vyj * ay))
                m = proj - hi_i - hi_j
                best_lo = max(best_lo, m.a)
                best_hi = max(best_hi, m.b)
                if m.a <= 0 <= m.b:
                    contact_axes.append(a_idx)
            if best_lo > 0:
                pair_strict_pos += 1
            elif best_hi < 0:
                pair_overlaps += 1
            elif check_exact_contacts:
                oj = sq_oid[j]
                cx_i, cy_i, ux_i, uy_i = squares_nf[i]
                cx_j, cy_j, ux_j, uy_j = squares_nf[j]
                dx_nf, dy_nf = poly_sub(cx_j, cx_i), poly_sub(cy_j, cy_i)
                axis_specs = (
                    (oi, 0, (ux_i, uy_i)),
                    (oi, 1, (poly_neg(uy_i), ux_i)),
                    (oj, 0, (ux_j, uy_j)),
                    (oj, 1, (poly_neg(uy_j), ux_j)),
                )
                proved_zero = False
                for a_idx in contact_axes:
                    a_oid, a_perp, a_vec = axis_specs[a_idx]
                    p_c = exact_abs_dot_nf(
                        (dx_nf, dy_nf), a_vec, (dx_iv, dy_iv), axes_iv[a_idx], f_nf
                    )
                    hi_nf = get_half_proj(oi, a_oid, a_perp)
                    hj_nf = get_half_proj(oj, a_oid, a_perp)
                    m_nf = poly_sub(p_c, poly_add(hi_nf, hj_nf))
                    if not m_nf:
                        proved_zero = True
                        break
                assert proved_zero, f"Pair ({i}, {j}) straddles 0 without an exact zero mod f!"
                pair_exact_zero += 1

    return {
        "ok": wall_violations == 0 and pair_overlaps == 0,
        "n": n,
        "distinct_orientations": len(orient_list),
        "total_pairs": n * (n - 1) // 2,
        "wall_strict_pos": wall_strict_pos,
        "wall_exact_zero_mod_f": wall_exact_zero,
        "wall_violations": wall_violations,
        "pair_strict_pos": pair_strict_pos,
        "pair_exact_zero_mod_f": pair_exact_zero,
        "pair_overlaps": pair_overlaps,
    }


def verify_n83() -> dict[str, Any]:
    """Verify Chang's degree-672 polynomial in n83.zip against main's kingbird receipt."""
    p_coef = INNER_ROOT / "n83/n083_exact_limit/chang-coefficients.json.gz"
    p_src = INNER_ROOT / "n83/n083_exact_limit/source-isolation.json"
    with gzip.open(p_coef, "rt") as f:
        coeffs_raw = json.load(f)
    coeffs = [int(c) for c in coeffs_raw]
    assert len(coeffs) == 673

    kb = json.loads(KINGBIRD_83.read_text())
    poly_meta = kb["polynomial"]
    leading_digits = len(str(abs(coeffs[-1])))
    constant_digits = len(str(abs(coeffs[0])))
    height_digits = max(len(str(abs(c))) for c in coeffs)
    nonzero_count = sum(1 for c in coeffs if c != 0)
    content = 0
    for c in coeffs:
        content = math.gcd(content, abs(c))
    leading_sign = 1 if coeffs[-1] > 0 else -1
    matches_meta = (
        len(coeffs) == poly_meta["coefficients"]
        and nonzero_count == poly_meta["nonzero_coefficients"]
        and content == 1
        and leading_sign == poly_meta["leading_sign"]
        and leading_digits == poly_meta["leading_digits"]
        and height_digits == poly_meta["height_digits"]
        and constant_digits == poly_meta["constant_digits"]
    )
    assert matches_meta, "Chang polynomial invariants do not match kingbird receipt!"

    kb_lo = mpq_from_str(kb["root"]["low"])
    kb_hi = mpq_from_str(kb["root"]["high"])
    kb_slo = 1 if poly_eval_exact_mpq(coeffs, kb_lo) > 0 else -1
    kb_shi = 1 if poly_eval_exact_mpq(coeffs, kb_hi) > 0 else -1
    assert [kb_slo, kb_shi] == kb["root"]["endpoint_signs"]

    s_num = (
        "963475764863108202926008379379531393196402832440579323220484564262538470"
        "904172307511891081841425533996819"
    )
    s_test = gmpy2.mpq(s_num) / gmpy2.mpq(10**104)
    rad = gmpy2.mpq(1, 10**102)
    v_lo = poly_eval_exact_mpq(coeffs, s_test - rad)
    v_hi = poly_eval_exact_mpq(coeffs, s_test + rad)
    s_lo = 1 if v_lo > 0 else (-1 if v_lo < 0 else 0)
    s_hi = 1 if v_hi > 0 else (-1 if v_hi < 0 else 0)
    assert s_lo * s_hi < 0, "No sign change of Chang deg-672 poly on 1e-102 interval!"

    nested_in_kingbird = bool(kb_lo < s_test - rad and s_test + rad < kb_hi)
    src_iso = json.loads(p_src.read_text())

    return {
        "chang_gz_sha256": hashlib.sha256(p_coef.read_bytes()).hexdigest(),
        "degree": 672,
        "matches_main_kingbird_receipt": matches_meta,
        "kingbird_endpoint_signs": [kb_slo, kb_shi],
        "sign_change_on_1e-102_interval": [s_lo, s_hi],
        "nested_in_main_99_place_interval": nested_in_kingbird,
        "source_isolation_matches_main": src_iso["root"]["low"] == kb["root"]["low"]
        and src_iso["root"]["high"] == kb["root"]["high"],
    }


def verify_n206() -> dict[str, Any]:
    """Verify n206 degree-56 side polynomial and full exact field-coordinates.json.gz."""
    p_sp = INNER_ROOT / "extra_exact_sides_55_71_86_206_236/n206/side-polynomial.json"
    p_fc = INNER_ROOT / "extra_exact_sides_55_71_86_206_236/n206/field-coordinates.json.gz"
    sp_data = json.loads(p_sp.read_text())
    with gzip.open(p_fc, "rt") as f:
        fc_data = json.load(f)

    f_int = [int(c) for c in sp_data["angle_minpoly_ascending"]]
    s_poly = [int(c) for c in sp_data["coefficients_ascending"]]
    assert f_int == [int(c) for c in fc_data["field_polynomial_ascending"]]
    assert s_poly == [int(c) for c in fc_data["minimum_side_polynomial"]]
    assert len(f_int) == 57
    assert len(s_poly) == 57

    irred_f = prove_irreducible_mod_prime(f_int)
    irred_s = prove_irreducible_mod_prime(s_poly, try_first=irred_f["witness_prime"])

    lo = mpq_from_str(fc_data["root_interval"][0])
    hi = mpq_from_str(fc_data["root_interval"][1])
    root_iso = prove_unique_root_in_interval(f_int, lo, hi)

    f_nf = [gmpy2.mpq(c) for c in f_int]
    side_nf = parse_nf_elem(fc_data["side_coefficients_ascending"])
    t_num = [gmpy2.mpq(14), gmpy2.mpq(-4), gmpy2.mpq(12)]
    t_den = [gmpy2.mpq(1), gmpy2.mpq(0), gmpy2.mpq(1)]
    s_rf = poly_mul_mod(t_num, poly_inv_mod(t_den, f_nf), f_nf)
    assert s_rf == side_nf, "side_rational_function != side_coefficients_ascending mod f!"

    rem_s = poly_eval_rat_mod_poly(s_poly, t_num, t_den, f_nf)
    assert not rem_s, "S does not satisfy degree-56 side polynomial mod f!"

    lo_iv = IV.mpf(int(lo.numerator)) / IV.mpf(int(lo.denominator))
    hi_iv = IV.mpf(int(hi.numerator)) / IV.mpf(int(hi.denominator))
    t_iv = IV.mpf([lo_iv.a, hi_iv.b])

    squares_nf = [
        (
            parse_nf_elem(row[0]),
            parse_nf_elem(row[1]),
            parse_nf_elem(row[2]),
            parse_nf_elem(row[3]),
        )
        for row in fc_data["squares_xy_cos_sin"]
    ]
    geom = verify_nf_geometry(squares_nf, side_nf, f_nf, t_iv, check_exact_contacts=True)

    shrunk_side = poly_sub(side_nf, [gmpy2.mpq(1, 10**30)])
    r_shrunk = verify_nf_geometry(
        squares_nf, shrunk_side, f_nf, t_iv, check_exact_contacts=False
    )
    dup = list(squares_nf)
    dup[-1] = squares_nf[0]
    r_dup = verify_nf_geometry(dup, side_nf, f_nf, t_iv, check_exact_contacts=False)

    return {
        "side_poly_sha256": hashlib.sha256(p_sp.read_bytes()).hexdigest(),
        "field_coords_gz_sha256": hashlib.sha256(p_fc.read_bytes()).hexdigest(),
        "degree": 56,
        "irred_angle_poly": irred_f,
        "irred_side_poly": irred_s,
        "root_isolation": root_iso,
        "side_rational_fn_matches_in_K": True,
        "side_satisfies_deg56_poly_mod_f": True,
        "geometry": geom,
        "controls": {
            "side_shrunk_1e-30_rejected": (
                not r_shrunk["ok"] and r_shrunk["wall_violations"] > 0
            ),
            "duplicate_square_rejected": not r_dup["ok"] and r_dup["pair_overlaps"] > 0,
        },
    }


def verify_n236() -> dict[str, Any]:
    """Verify n236 degree-110 side polynomial and angle-field-map.json modulo f_110."""
    p_sp = INNER_ROOT / "extra_exact_sides_55_71_86_206_236/n236/side-polynomial.json"
    p_am = INNER_ROOT / "extra_exact_sides_55_71_86_206_236/n236/angle-field-map.json"
    p_sys = INNER_ROOT / "extra_exact_sides_55_71_86_206_236/n236/system.json"
    sp_data = json.loads(p_sp.read_text())
    am_data = json.loads(p_am.read_text())
    sys_data = json.loads(p_sys.read_text())

    f_int = [int(c) for c in sp_data["angle_minpoly_ascending"]]
    s_poly = [int(c) for c in sp_data["coefficients_ascending"]]
    assert f_int == [int(c) for c in am_data["minpoly_ascending"]]
    assert len(f_int) == 111
    assert len(s_poly) == 111

    irred_f = prove_irreducible_mod_prime(f_int)
    irred_s = prove_irreducible_mod_prime(s_poly, try_first=irred_f["witness_prime"])

    t0 = gmpy2.mpq(Fraction(sys_data["t"][0]))
    rad = gmpy2.mpq(1, 10**88)
    root_iso = prove_unique_root_in_interval(f_int, t0 - rad, t0 + rad)

    f_nf = [gmpy2.mpq(c) for c in f_int]
    t_sym = sp.Symbol("t")
    num_p = sp.Poly(sp.sympify(sp_data["side_rational_function"][0].replace("^", "**")), t_sym)
    den_p = sp.Poly(sp.sympify(sp_data["side_rational_function"][1].replace("^", "**")), t_sym)
    num_nf = [gmpy2.mpq(int(c)) for c in reversed(num_p.all_coeffs())]
    den_nf = [gmpy2.mpq(int(c)) for c in reversed(den_p.all_coeffs())]
    rem_s = poly_eval_rat_mod_poly(s_poly, num_nf, den_nf, f_nf)
    assert not rem_s, "n236 side does not satisfy degree-110 side polynomial mod f!"

    t_elems = [parse_nf_elem(vec) for vec in am_data["t"]]
    assert len(t_elems) == 3
    assert t_elems[0] == [gmpy2.mpq(0), gmpy2.mpq(1)]
    f_desc = [QQ(c) for c in reversed(f_int)]
    t1_desc = [QQ(int(c.numerator), int(c.denominator)) for c in reversed(t_elems[1])]
    t2_desc = [QQ(int(c.numerator), int(c.denominator)) for c in reversed(t_elems[2])]

    rel_zeros: list[bool] = []
    for r_idx in sys_data["relations"]:
        raw_poly = sys_data["polynomials"][r_idx]
        by_e2: dict[int, dict[int, dict[int, Any]]] = {}
        for exps, coeff_s in raw_poly:
            cq = QQ(coeff_s)
            if not cq:
                continue
            e0, e1, e2 = int(exps[0]), int(exps[1]), int(exps[2])
            bucket = by_e2.setdefault(e2, {}).setdefault(e1, {})
            bucket[e0] = bucket.get(e0, QQ(0)) + cq

        max_e2 = max(by_e2) if by_e2 else 0
        acc_e2: list[Any] = []
        for e2 in range(max_e2, -1, -1):
            if acc_e2:
                acc_e2 = DUP_REM(DUP_MUL(acc_e2, t2_desc, QQ), f_desc, QQ)
            inner = by_e2.get(e2)
            if not inner:
                continue
            max_e1 = max(inner)
            acc_e1: list[Any] = []
            for e1 in range(max_e1, -1, -1):
                if acc_e1:
                    acc_e1 = DUP_REM(DUP_MUL(acc_e1, t1_desc, QQ), f_desc, QQ)
                p0_map = inner.get(e1)
                if p0_map:
                    max_e0 = max(p0_map)
                    p0_desc = [p0_map.get(k, QQ(0)) for k in range(max_e0, -1, -1)]
                    while p0_desc and not p0_desc[0]:
                        p0_desc.pop(0)
                    if p0_desc:
                        acc_e1 = DUP_ADD(acc_e1, p0_desc, QQ)
            if acc_e1:
                acc_e2 = DUP_ADD(acc_e2, acc_e1, QQ)
        acc_e2 = DUP_REM(acc_e2, f_desc, QQ)
        rel_zeros.append(len(acc_e2) == 0)
    assert all(rel_zeros), f"n236 angle-field-map failed system relations: {rel_zeros}"

    return {
        "side_poly_sha256": hashlib.sha256(p_sp.read_bytes()).hexdigest(),
        "angle_map_sha256": hashlib.sha256(p_am.read_bytes()).hexdigest(),
        "degree": 110,
        "irred_angle_poly": irred_f,
        "irred_side_poly": irred_s,
        "root_isolation": root_iso,
        "side_satisfies_deg110_poly_mod_f": True,
        "all_3_system_relations_zero_mod_f": all(rel_zeros),
    }


def verify_n235() -> dict[str, Any]:
    """Verify n235 degree-83 number-field witness (all 235 squares & 27,495 pairs)."""
    p_gz = INNER_ROOT / "extra_exact_sides_84_86_227_235/235/n235.minpoly.json.gz"
    with gzip.open(p_gz, "rt") as f:
        data = json.load(f)

    f_int = [int(c) for c in data["field"]["f"]]
    s_poly = [int(c) for c in data["S"]["poly"]]
    assert len(f_int) == 84
    assert len(s_poly) == 84

    irred_f = prove_irreducible_mod_prime(f_int)
    irred_s = prove_irreducible_mod_prime(s_poly, try_first=irred_f["witness_prime"])

    lo = mpq_from_str(data["field"]["t_interval"][0])
    hi = mpq_from_str(data["field"]["t_interval"][1])
    root_iso = prove_unique_root_in_interval(f_int, lo, hi)

    # Tighten isolating bracket via Newton-guided exact sign check (width 2e-110)
    s_lo_sign = root_iso["sign_lo"]
    d_int = [i * f_int[i] for i in range(1, len(f_int))]
    t_cur = MP.mpf(int(lo.numerator)) / MP.mpf(int(lo.denominator))
    for _ in range(8):
        fv = MP.mpf(0)
        dfv = MP.mpf(0)
        for c in reversed(f_int):
            fv = fv * t_cur + c
        for c in reversed(d_int):
            dfv = dfv * t_cur + c
        t_cur = t_cur - fv / dfv
    scale = 10**110
    center_int = int(MP.nint(t_cur * scale))
    r_lo = gmpy2.mpq(center_int - 1, scale)
    r_hi = gmpy2.mpq(center_int + 1, scale)
    assert lo < r_lo < r_hi < hi
    v_rlo = poly_eval_exact_mpq(f_int, r_lo)
    v_rhi = poly_eval_exact_mpq(f_int, r_hi)
    assert (v_rlo > 0) == (s_lo_sign > 0)
    assert (v_rhi > 0) != (s_lo_sign > 0)
    lo, hi = r_lo, r_hi

    f_nf = [gmpy2.mpq(c) for c in f_int]
    side_nf = parse_nf_elem(data["S"]["in_K"])
    s_num_nf = [gmpy2.mpq(-16), gmpy2.mpq(-30), gmpy2.mpq(12)]
    s_den_nf = [gmpy2.mpq(-1), gmpy2.mpq(-2), gmpy2.mpq(1)]
    s_formula = poly_mul_mod(s_num_nf, poly_inv_mod(s_den_nf, f_nf), f_nf)
    assert s_formula == side_nf, "n235 S.in_K != (12a^2-30a-16)/(a^2-2a-1) mod f!"
    rem_s = poly_eval_rat_mod_poly(s_poly, s_num_nf, s_den_nf, f_nf)
    assert not rem_s, "n235 S does not satisfy S.poly mod f!"

    fm_235_raw = (FRONTIER_ROOT / "n-235.md").read_text().split("---", 2)[1]
    fm_235 = yaml.safe_load(fm_235_raw)["packing"]
    cat_mp_str = (
        str(fm_235["reported_upper_bound"]["minimal_polynomial"])
        .replace(" ", "")
        .replace("{", "")
        .replace("}", "")
        .split("=")[0]
    )
    cat_by_deg: dict[int, int] = {}
    for m_tok in re.finditer(r"([+-]?\d+)(?:s(?:\^(\d+))?)?", cat_mp_str):
        c_val = int(m_tok.group(1))
        if m_tok.group(0).endswith("s"):
            deg_val = 1
        elif m_tok.group(2) is not None:
            deg_val = int(m_tok.group(2))
        else:
            deg_val = 0
        cat_by_deg[deg_val] = c_val
    max_d = max(cat_by_deg)
    cat_asc = [cat_by_deg.get(i, 0) for i in range(max_d + 1)]
    matches_catalogued_poly = (s_poly == cat_asc) or (s_poly == [-c for c in cat_asc])
    assert matches_catalogued_poly, "n235 S.poly does not match n-235.md minimal_polynomial!"

    lo_iv = IV.mpf(int(lo.numerator)) / IV.mpf(int(lo.denominator))
    hi_iv = IV.mpf(int(hi.numerator)) / IV.mpf(int(hi.denominator))
    t_iv = IV.mpf([lo_iv.a, hi_iv.b])
    side_iv = poly_eval_iv(side_nf, t_iv)

    s_lo = mpq_from_str(data["S"]["interval"][0])
    s_hi = mpq_from_str(data["S"]["interval"][1])
    s_lo_iv = IV.mpf(int(s_lo.numerator)) / IV.mpf(int(s_lo.denominator))
    s_hi_iv = IV.mpf(int(s_hi.numerator)) / IV.mpf(int(s_hi.denominator))
    assert s_lo_iv.b < side_iv.a
    assert side_iv.b < s_hi_iv.a

    s_main = mpq_from_str(fm_235["verified_upper_bound"]["exact_form"])
    s_main_iv = IV.mpf(int(s_main.numerator)) / IV.mpf(int(s_main.denominator))
    diff_main = s_main_iv - side_iv
    assert diff_main.a > 0

    one_nf = [gmpy2.mpq(1)]
    u_cache: dict[tuple[str, ...], tuple[list[Any], list[Any]]] = {}
    squares_nf: list[tuple[list[Any], list[Any], list[Any], list[Any]]] = []
    m_nonzero = 0
    for sq in data["squares"]:
        if sq.get("m", 0) != 0:
            m_nonzero += 1
        u_key = tuple(sq["u"])
        if u_key not in u_cache:
            u_nf = parse_nf_elem(sq["u"])
            u2 = poly_mul_mod(u_nf, u_nf, f_nf)
            den = poly_add(one_nf, u2)
            inv_den = poly_inv_mod(den, f_nf)
            ux = poly_mul_mod(poly_sub(one_nf, u2), inv_den, f_nf)
            uy = poly_mul_mod(poly_scale(u_nf, gmpy2.mpq(2)), inv_den, f_nf)
            u_cache[u_key] = (ux, uy)
        ux, uy = u_cache[u_key]
        squares_nf.append((parse_nf_elem(sq["x"]), parse_nf_elem(sq["y"]), ux, uy))

    geom = verify_nf_geometry(squares_nf, side_nf, f_nf, t_iv, check_exact_contacts=True)

    shrunk_side = poly_sub(side_nf, [gmpy2.mpq(1, 10**30)])
    r_shrunk = verify_nf_geometry(
        squares_nf, shrunk_side, f_nf, t_iv, check_exact_contacts=False
    )
    dup = list(squares_nf)
    dup[-1] = squares_nf[0]
    r_dup = verify_nf_geometry(dup, side_nf, f_nf, t_iv, check_exact_contacts=False)

    return {
        "gz_sha256": hashlib.sha256(p_gz.read_bytes()).hexdigest(),
        "degree": 83,
        "irred_field_poly": irred_f,
        "irred_side_poly": irred_s,
        "root_isolation": root_iso,
        "side_satisfies_deg83_poly_mod_f": True,
        "side_poly_matches_main_catalogued_poly": matches_catalogued_poly,
        "side_matches_geometry235_formula": True,
        "m_nonzero": m_nonzero,
        "side_lo_40": str(MP.nstr(MP.mpf(side_iv.a), 42)),
        "side_hi_40": str(MP.nstr(MP.mpf(side_iv.b), 42)),
        "strictly_below_main": True,
        "gain_over_main_lo_sci": str(MP.nstr(MP.mpf(diff_main.a), 10)),
        "geometry": geom,
        "controls": {
            "side_shrunk_1e-30_rejected": (
                not r_shrunk["ok"] and r_shrunk["wall_violations"] > 0
            ),
            "duplicate_square_rejected": not r_dup["ok"] and r_dup["pair_overlaps"] > 0,
        },
    }


def main() -> None:
    t0 = time.monotonic()
    MP.prec = 400
    IV.prec = 400

    ts = time.monotonic()
    r83 = verify_n83()
    r83["wall_seconds"] = round(time.monotonic() - ts, 3)
    m83 = r83["matches_main_kingbird_receipt"]
    s83 = r83["sign_change_on_1e-102_interval"]
    sys.stdout.write(
        f"n=83 ok (match_kingbird={m83}, sign_change={s83}) [{r83['wall_seconds']}s]\n"
    )
    sys.stdout.flush()

    ts = time.monotonic()
    r206 = verify_n206()
    r206["wall_seconds"] = round(time.monotonic() - ts, 3)
    g206 = r206["geometry"]
    ir206 = r206["irred_side_poly"]["irreducible_over_Q"]
    sys.stdout.write(
        f"n=206 ok={g206['ok']} irred={ir206} w0={g206['wall_exact_zero_mod_f']} "
        f"p0={g206['pair_exact_zero_mod_f']} ctrls={r206['controls']} "
        f"[{r206['wall_seconds']}s]\n"
    )
    sys.stdout.flush()

    ts = time.monotonic()
    r236 = verify_n236()
    r236["wall_seconds"] = round(time.monotonic() - ts, 3)
    ir236 = r236["irred_side_poly"]["irreducible_over_Q"]
    rz236 = r236["all_3_system_relations_zero_mod_f"]
    sys.stdout.write(
        f"n=236 ok (irred={ir236}, rels_zero_mod_f={rz236}) [{r236['wall_seconds']}s]\n"
    )
    sys.stdout.flush()

    ts = time.monotonic()
    r235 = verify_n235()
    r235["wall_seconds"] = round(time.monotonic() - ts, 3)
    g235 = r235["geometry"]
    ir235 = r235["irred_side_poly"]["irreducible_over_Q"]
    sys.stdout.write(
        f"n=235 ok={g235['ok']} irred={ir235} w0={g235['wall_exact_zero_mod_f']} "
        f"p0={g235['pair_exact_zero_mod_f']} gain={r235['gain_over_main_lo_sci']} "
        f"ctrls={r235['controls']} [{r235['wall_seconds']}s]\n"
    )
    sys.stdout.flush()

    elapsed = time.monotonic() - t0
    out = {
        "wall_seconds": round(elapsed, 3),
        "precision_bits": 400,
        "n83": r83,
        "n206": r206,
        "n236": r236,
        "n235": r235,
    }
    OUT_PATH.write_text(json.dumps(out, indent=2) + "\n")
    sys.stdout.write(f"Total done in {elapsed:.3f}s\n")


if __name__ == "__main__":
    main()
