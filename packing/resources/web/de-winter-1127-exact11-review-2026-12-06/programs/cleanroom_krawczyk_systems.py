"""Clean-room outward-rounded interval Krawczyk & geometry verifier for #1127 Part 1.

Independently verifies all eight multivariate algebraic contact systems:
- extra_exact_sides_55_71_86_206_236: n55 (stationary + curvature), n71, n86, n206, n236
- extra_exact_sides_84_86_227_235/attained: n84, n86, n227

All proof decisions use outward-rounded mpmath.iv interval arithmetic (700 bits)
plus exact rational comparisons against standing main bounds and negative controls.
"""

from __future__ import annotations

import hashlib
import json
import pathlib
import sys
import time
from fractions import Fraction
from typing import Any

import yaml
from mpmath import iv, mp

IV: Any = iv
MP: Any = mp

INNER_ROOT = pathlib.Path("/Volumes/spud-ext3/tmp/r1127_exact11/inner")
FRONTIER_ROOT = pathlib.Path("/Users/levy/wrk/github/squares/packing/frontier")
OUT_PATH = pathlib.Path(
    "/Volumes/spud-ext3/squares-intake-2026-12-06/staging/review-1127-exact11/"
    "packing/resources/web/de-winter-1127-exact11-review-2026-12-06/out/"
    "cleanroom-krawczyk-receipt.json"
)

Poly = list[tuple[tuple[int, ...], Fraction]]


def parse_poly(raw: list[list[Any]]) -> Poly:
    out: Poly = []
    for exps, coeff in raw:
        f = Fraction(str(coeff))
        if f != 0:
            out.append((tuple(int(e) for e in exps), f))
    return out


def frac_to_iv(f: Fraction) -> Any:
    return IV.mpf(f.numerator) / IV.mpf(f.denominator)


def iv_str(x: Any, sig: int = 10) -> str:
    val = MP.mpf(x.b) if hasattr(x, "b") else MP.mpf(x)
    return MP.nstr(val, sig)


def frac_to_mpf(f: Fraction) -> Any:
    return MP.mpf(f.numerator) / MP.mpf(f.denominator)


def dec_str_to_frac(s: str) -> Fraction:
    return Fraction(s.strip())


def eval_poly_iv(
    poly: Poly, xs: list[Any], pow_cache: list[dict[int, Any]] | None = None
) -> Any:
    """Evaluate a multivariate rational polynomial at interval point xs."""
    total = IV.mpf(0)
    for exps, coeff in poly:
        term = frac_to_iv(coeff)
        for v_idx, e in enumerate(exps):
            if e == 0:
                continue
            if pow_cache is not None:
                pc = pow_cache[v_idx]
                val = pc.get(e)
                if val is None:
                    val = xs[v_idx] ** e
                    pc[e] = val
                term = term * val
            else:
                term = term * (xs[v_idx] ** e)
        total = total + term
    return total


def eval_poly_mpf(
    poly: Poly, xs: list[Any], pow_cache: list[dict[int, Any]] | None = None
) -> Any:
    """Evaluate a multivariate rational polynomial at high-precision mpf point xs."""
    total = MP.mpf(0)
    for exps, coeff in poly:
        term = frac_to_mpf(coeff)
        for v_idx, e in enumerate(exps):
            if e == 0:
                continue
            if pow_cache is not None:
                pc = pow_cache[v_idx]
                val = pc.get(e)
                if val is None:
                    val = xs[v_idx] ** e
                    pc[e] = val
                term = term * val
            else:
                term = term * (xs[v_idx] ** e)
        total = total + term
    return total


def poly_deriv(poly: Poly, var: int) -> Poly:
    out: Poly = []
    for exps, coeff in poly:
        e = exps[var]
        if e > 0:
            nexps = list(exps)
            nexps[var] = e - 1
            out.append((tuple(nexps), coeff * e))
    return out


def _det3(m: list[list[Any]]) -> Any:
    return (
        m[0][0] * (m[1][1] * m[2][2] - m[1][2] * m[2][1])
        - m[0][1] * (m[1][0] * m[2][2] - m[1][2] * m[2][0])
        + m[0][2] * (m[1][0] * m[2][1] - m[1][1] * m[2][0])
    )


def det_division_free(mat: list[list[Any]], zero: Any) -> Any:
    """Exact division-free determinant (safe on singular matrices and zero rows)."""
    n = len(mat)
    if n == 1:
        return mat[0][0]
    if n == 2:
        return mat[0][0] * mat[1][1] - mat[0][1] * mat[1][0]
    if n == 3:
        return _det3(mat)
    if n == 6:
        # 3x3 Laplace expansion over rows (0,1,2) and (3,4,5): 20 terms, zero divisions
        total = zero
        cols_all = (0, 1, 2, 3, 4, 5)
        for c0 in range(4):
            for c1 in range(c0 + 1, 5):
                for c2 in range(c1 + 1, 6):
                    comp = [c for c in cols_all if c not in (c0, c1, c2)]
                    sign = 1 if ((c0 + c1 + c2) % 2 == 1) else -1
                    m1 = [
                        [mat[0][c0], mat[0][c1], mat[0][c2]],
                        [mat[1][c0], mat[1][c1], mat[1][c2]],
                        [mat[2][c0], mat[2][c1], mat[2][c2]],
                    ]
                    m2 = [
                        [mat[3][comp[0]], mat[3][comp[1]], mat[3][comp[2]]],
                        [mat[4][comp[0]], mat[4][comp[1]], mat[4][comp[2]]],
                        [mat[5][comp[0]], mat[5][comp[1]], mat[5][comp[2]]],
                    ]
                    term = _det3(m1) * _det3(m2)
                    total = total + term if sign > 0 else total - term
        return total
    # Generic recursive cofactor expansion
    total = zero
    for c in range(n):
        sub = [[mat[r][j] for j in range(n) if j != c] for r in range(1, n)]
        term = mat[0][c] * det_division_free(sub, zero)
        total = total + term if (c % 2 == 0) else total - term
    return total


def det_iv(mat: list[list[Any]]) -> Any:
    return det_division_free(mat, IV.mpf(0))


def det_mpf(mat: list[list[Any]]) -> Any:
    return det_division_free(mat, MP.mpf(0))


def inv_matrix_mpf(mat: list[list[Any]]) -> list[list[Any]]:
    """Compute approximate inverse of an m x m matrix in high-precision mpmath.MP."""
    m = len(mat)
    a = [
        list(row) + [MP.mpf(1 if i == j else 0) for j in range(m)] for i, row in enumerate(mat)
    ]
    for col in range(m):
        piv = max(range(col, m), key=lambda r: abs(a[r][col]))
        a[col], a[piv] = a[piv], a[col]
        pv = a[col][col]
        for c in range(col, 2 * m):
            a[col][c] = a[col][c] / pv
        for r in range(m):
            if r == col:
                continue
            fac = a[r][col]
            for c in range(col, 2 * m):
                a[r][c] = a[r][c] - fac * a[col][c]
    return [row[m:] for row in a]


def krawczyk_check(
    eval_f_at_pt: Any,
    eval_j_at_box: Any,
    eval_j_at_pt_mpf: Any,
    t0_fracs: list[Fraction],
    radius: Fraction,
) -> dict[str, Any]:
    """Rigorous Krawczyk existence & uniqueness check on box t0 + [-r, r]^m."""
    m = len(t0_fracs)
    t0_mpf = [frac_to_mpf(f) for f in t0_fracs]
    j0 = eval_j_at_pt_mpf(t0_mpf)
    c_mpf = inv_matrix_mpf(j0)
    # Convert C to fixed exact point intervals (valid for ANY fixed preconditioner C!)
    c_iv = [[IV.mpf(val) for val in row] for row in c_mpf]

    t0_iv = [frac_to_iv(f) for f in t0_fracs]
    r_iv = frac_to_iv(radius)
    box = [IV.mpf([x.a - r_iv.b, x.b + r_iv.b]) for x in t0_iv]

    f0 = eval_f_at_pt(t0_iv)
    j_box = eval_j_at_box(box)

    # Contraction matrix I - C * J(box)
    row_norms: list[Any] = []
    for i in range(m):
        rsum = IV.mpf(0)
        for j in range(m):
            s = IV.mpf(1 if i == j else 0)
            for k in range(m):
                s = s - c_iv[i][k] * j_box[k][j]
            rsum = rsum + abs(s)
        row_norms.append(rsum)
    contraction_hi = max(rn.b for rn in row_norms)

    # Inclusion check: |C * F(t0)|_i + row_norm_i * r < r
    max_ratio_hi = MP.mpf(0)
    max_cf_hi = MP.mpf(0)
    for i in range(m):
        cf_i = IV.mpf(0)
        for k in range(m):
            cf_i = cf_i + c_iv[i][k] * f0[k]
        abs_cf = abs(cf_i)
        max_cf_hi = max(max_cf_hi, abs_cf.b)
        bound_i = abs_cf + row_norms[i] * r_iv
        ratio_i = bound_i / r_iv
        max_ratio_hi = max(max_ratio_hi, ratio_i.b)

    ok = bool(contraction_hi < 1 and max_ratio_hi < 1)
    return {
        "ok": ok,
        "m": m,
        "radius_sci": MP.nstr(frac_to_mpf(radius), 8),
        "contraction_hi": iv_str(contraction_hi, 10),
        "max_cf_hi": iv_str(max_cf_hi, 10),
        "inclusion_ratio_hi": iv_str(max_ratio_hi, 10),
        "box": box,
    }


def verify_interval_packing(
    squares_iv: list[tuple[Any, Any, Any, Any]],
    side_iv: Any,
) -> dict[str, Any]:
    """Outward-rounded interval geometry audit for all walls and all pairs.

    Classifies every wall and every pair as:
    - strictly_positive (lo > 0)
    - zero_straddling (lo <= 0 <= hi, recording worst negative endpoint)
    - strictly_negative (hi < 0, an actual overlap/violation!)
    """
    n = len(squares_iv)
    half = IV.mpf("0.5")
    unit_norm_ok = True
    max_unit_err = MP.mpf(0)

    ex_lo: list[Any] = []
    ex_hi: list[Any] = []
    ey_lo: list[Any] = []
    ey_hi: list[Any] = []

    wall_strict_pos = 0
    wall_contact_straddle = 0
    wall_strict_neg = 0
    worst_wall_neg_lo = MP.mpf(0)

    for cx, cy, ux, uy in squares_iv:
        u_err = abs(ux * ux + uy * uy - IV.mpf(1))
        if not (u_err.a <= 0 <= u_err.b) and u_err.a > 0:
            unit_norm_ok = False
        max_unit_err = max(max_unit_err, u_err.b)
        vx, vy = -uy, ux
        hx = half * (abs(ux) + abs(vx))
        hy = half * (abs(uy) + abs(vy))
        xlo, xhi = cx - hx, cx + hx
        ylo, yhi = cy - hy, cy + hy
        ex_lo.append(xlo)
        ex_hi.append(xhi)
        ey_lo.append(ylo)
        ey_hi.append(yhi)
        for m in (xlo, side_iv - xhi, ylo, side_iv - yhi):
            if m.a > 0:
                wall_strict_pos += 1
            elif m.b < 0:
                wall_strict_neg += 1
            else:
                wall_contact_straddle += 1
                worst_wall_neg_lo = min(worst_wall_neg_lo, m.a)

    pair_strict_pos = 0
    pair_contact_straddle = 0
    pair_strict_neg = 0
    worst_pair_neg_lo = MP.mpf(0)
    min_strict_pair_lo: Any | None = None

    # Interval AABB check first, then 4-axis interval SAT when boxes overlap
    for i in range(n):
        cxi, cyi, uxi, uyi = squares_iv[i]
        vxi, vyi = -uyi, uxi
        xlo_i, xhi_i = ex_lo[i], ex_hi[i]
        ylo_i, yhi_i = ey_lo[i], ey_hi[i]
        for j in range(i + 1, n):
            # Fast exact interval AABB check first
            if (
                ex_lo[j].a > xhi_i.b
                or xlo_i.a > ex_hi[j].b
                or ey_lo[j].a > yhi_i.b
                or ylo_i.a > ey_hi[j].b
            ):
                pair_strict_pos += 1
                continue
            # Full 4-axis interval SAT
            cxj, cyj, uxj, uyj = squares_iv[j]
            vxj, vyj = -uyj, uxj
            dx, dy = cxj - cxi, cyj - cyi
            best_lo = MP.mpf("-1e99")
            best_hi = MP.mpf("-1e99")
            for ax, ay in ((uxi, uyi), (vxi, vyi), (uxj, uyj), (vxj, vyj)):
                proj = abs(dx * ax + dy * ay)
                hi_i = half * (abs(uxi * ax + uyi * ay) + abs(vxi * ax + vyi * ay))
                hi_j = half * (abs(uxj * ax + uyj * ay) + abs(vxj * ax + vyj * ay))
                m = proj - hi_i - hi_j
                best_lo = max(best_lo, m.a)
                best_hi = max(best_hi, m.b)
            if best_lo > 0:
                pair_strict_pos += 1
                if min_strict_pair_lo is None or best_lo < min_strict_pair_lo:
                    min_strict_pair_lo = best_lo
            elif best_hi < 0:
                pair_strict_neg += 1
            else:
                pair_contact_straddle += 1
                worst_pair_neg_lo = min(worst_pair_neg_lo, best_lo)

    return {
        "ok_no_overlaps": wall_strict_neg == 0 and pair_strict_neg == 0 and unit_norm_ok,
        "n": n,
        "total_pairs": n * (n - 1) // 2,
        "max_unit_norm_err_hi": iv_str(max_unit_err, 6),
        "wall_strict_pos": wall_strict_pos,
        "wall_contact_straddle": wall_contact_straddle,
        "wall_strict_neg": wall_strict_neg,
        "worst_wall_contact_lo": iv_str(worst_wall_neg_lo, 6),
        "pair_strict_pos": pair_strict_pos,
        "pair_contact_straddle": pair_contact_straddle,
        "pair_strict_neg": pair_strict_neg,
        "worst_pair_contact_lo": iv_str(worst_pair_neg_lo, 6),
        "min_strict_pair_lo": iv_str(min_strict_pair_lo, 8)
        if min_strict_pair_lo is not None
        else None,
    }


def verify_format_a_system(n: int, rel: str, default_rad_digits: int = 88) -> dict[str, Any]:
    """Verify a system.json or stationary.json in extra_exact_sides_55_71_86_206_236."""
    p = INNER_ROOT / rel
    data = json.loads(p.read_text())
    m = int(data["variables"])
    polys = [parse_poly(raw) for raw in data["polynomials"]]
    rel_polys = [polys[idx] for idx in data["relations"]]
    side_num_idx, side_den_idx = data["side"]
    side_num, side_den = polys[side_num_idx], polys[side_den_idx]
    is_lagrange = bool(data.get("lagrange", False))
    rad_digits = int(data.get("radius_decimal_digits") or default_rad_digits)
    radius = Fraction(1, 10**rad_digits)
    t0_fracs = [dec_str_to_frac(s) for s in data["t"]]
    assert len(t0_fracs) == m

    # Precompute derivatives
    ddrel: list[list[list[Poly]]] = []
    dn: list[Poly] = []
    dd: list[Poly] = []
    ddn: list[list[Poly]] = []
    ddd: list[list[Poly]] = []
    if not is_lagrange:
        assert len(rel_polys) == m
        drel = [[poly_deriv(fp, j) for j in range(m)] for fp in rel_polys]

        def eval_f_pt(xs: list[Any]) -> list[Any]:
            pc: list[dict[int, Any]] = [{} for _ in range(m)]
            return [eval_poly_iv(fp, xs, pc) for fp in rel_polys]

        def eval_j_box(xs: list[Any]) -> list[list[Any]]:
            pc: list[dict[int, Any]] = [{} for _ in range(m)]
            return [[eval_poly_iv(drel[i][j], xs, pc) for j in range(m)] for i in range(m)]

        def eval_j_pt_mpf(xs: list[Any]) -> list[list[Any]]:
            pc: list[dict[int, Any]] = [{} for _ in range(m)]
            return [[eval_poly_mpf(drel[i][j], xs, pc) for j in range(m)] for i in range(m)]

    else:
        # Lagrange stationary system for n=55:
        # 5 contact equations + det([grad F_1..5; D*grad N - N*grad D]) = 0
        assert len(rel_polys) == m - 1
        drel = [[poly_deriv(fp, j) for j in range(m)] for fp in rel_polys]
        ddrel = [
            [[poly_deriv(drel[i][j], k) for k in range(m)] for j in range(m)]
            for i in range(m - 1)
        ]
        dn = [poly_deriv(side_num, j) for j in range(m)]
        dd = [poly_deriv(side_den, j) for j in range(m)]
        ddn = [[poly_deriv(dn[j], k) for k in range(m)] for j in range(m)]
        ddd = [[poly_deriv(dd[j], k) for k in range(m)] for j in range(m)]

        def build_a_iv(xs: list[Any], pc: list[dict[int, Any]]) -> list[list[Any]]:
            nv = eval_poly_iv(side_num, xs, pc)
            dv = eval_poly_iv(side_den, xs, pc)
            rows = [[eval_poly_iv(drel[i][j], xs, pc) for j in range(m)] for i in range(m - 1)]
            last = [
                dv * eval_poly_iv(dn[j], xs, pc) - nv * eval_poly_iv(dd[j], xs, pc)
                for j in range(m)
            ]
            rows.append(last)
            return rows

        def build_da_iv(xs: list[Any], pc: list[dict[int, Any]], k: int) -> list[list[Any]]:
            nv = eval_poly_iv(side_num, xs, pc)
            dv = eval_poly_iv(side_den, xs, pc)
            dnk = eval_poly_iv(dn[k], xs, pc)
            ddk = eval_poly_iv(dd[k], xs, pc)
            rows = [
                [eval_poly_iv(ddrel[i][j][k], xs, pc) for j in range(m)] for i in range(m - 1)
            ]
            last = [
                ddk * eval_poly_iv(dn[j], xs, pc)
                + dv * eval_poly_iv(ddn[j][k], xs, pc)
                - dnk * eval_poly_iv(dd[j], xs, pc)
                - nv * eval_poly_iv(ddd[j][k], xs, pc)
                for j in range(m)
            ]
            rows.append(last)
            return rows

        def eval_f_pt(xs: list[Any]) -> list[Any]:
            pc: list[dict[int, Any]] = [{} for _ in range(m)]
            vals = [eval_poly_iv(fp, xs, pc) for fp in rel_polys]
            vals.append(det_iv(build_a_iv(xs, pc)))
            return vals

        def eval_j_box(xs: list[Any]) -> list[list[Any]]:
            pc: list[dict[int, Any]] = [{} for _ in range(m)]
            a_mat = build_a_iv(xs, pc)
            rows = [[eval_poly_iv(drel[i][j], xs, pc) for j in range(m)] for i in range(m - 1)]
            last_row: list[Any] = []
            for k in range(m):
                da_k = build_da_iv(xs, pc, k)
                s_det = IV.mpf(0)
                for r in range(m):
                    mod = list(a_mat)
                    mod[r] = da_k[r]
                    s_det = s_det + det_iv(mod)
                last_row.append(s_det)
            rows.append(last_row)
            return rows

        def eval_j_pt_mpf(xs: list[Any]) -> list[list[Any]]:
            pc: list[dict[int, Any]] = [{} for _ in range(m)]
            nv = eval_poly_mpf(side_num, xs, pc)
            dv = eval_poly_mpf(side_den, xs, pc)
            a_mat = [
                [eval_poly_mpf(drel[i][j], xs, pc) for j in range(m)] for i in range(m - 1)
            ]
            a_mat.append(
                [
                    dv * eval_poly_mpf(dn[j], xs, pc) - nv * eval_poly_mpf(dd[j], xs, pc)
                    for j in range(m)
                ]
            )
            rows = [list(a_mat[i]) for i in range(m - 1)]
            last_row: list[Any] = []
            for k in range(m):
                dnk = eval_poly_mpf(dn[k], xs, pc)
                ddk = eval_poly_mpf(dd[k], xs, pc)
                da_k = [
                    [eval_poly_mpf(ddrel[i][j][k], xs, pc) for j in range(m)]
                    for i in range(m - 1)
                ]
                da_k.append(
                    [
                        ddk * eval_poly_mpf(dn[j], xs, pc)
                        + dv * eval_poly_mpf(ddn[j][k], xs, pc)
                        - dnk * eval_poly_mpf(dd[j], xs, pc)
                        - nv * eval_poly_mpf(ddd[j][k], xs, pc)
                        for j in range(m)
                    ]
                )
                s_det = MP.mpf(0)
                for r in range(m):
                    mod = list(a_mat)
                    mod[r] = da_k[r]
                    s_det = s_det + det_mpf(mod)
                last_row.append(s_det)
            rows.append(last_row)
            return rows

    kr = krawczyk_check(eval_f_pt, eval_j_box, eval_j_pt_mpf, t0_fracs, radius)
    box = kr.pop("box")

    # Negative control: shift t0[0] by 10*radius -> Krawczyk must fail!
    t0_bad = list(t0_fracs)
    t0_bad[0] = t0_bad[0] + 10 * radius
    kr_bad = krawczyk_check(eval_f_pt, eval_j_box, eval_j_pt_mpf, t0_bad, radius)

    # Evaluate entire polynomial pool once on box
    pc_box: list[dict[int, Any]] = [{} for _ in range(m)]
    pvals = [eval_poly_iv(poly, box, pc_box) for poly in polys]
    den_s = pvals[side_den_idx]
    assert not (den_s.a <= 0 <= den_s.b), "Side denominator contains 0"
    side_iv = pvals[side_num_idx] / den_s

    # Evaluate all n squares
    squares_iv: list[tuple[Any, Any, Any, Any]] = []
    for sq in data["squares"]:
        (xn, xd), (yn, yd), (cn, cd), (sn, sd) = sq
        for di in (xd, yd, cd, sd):
            assert not (pvals[di].a <= 0 <= pvals[di].b), "Square denominator contains 0"
        squares_iv.append(
            (
                pvals[xn] / pvals[xd],
                pvals[yn] / pvals[yd],
                pvals[cn] / pvals[cd],
                pvals[sn] / pvals[sd],
            )
        )
    geom = verify_interval_packing(squares_iv, side_iv)

    # Compare against main frontier verified upper bound
    fm = yaml.safe_load((FRONTIER_ROOT / f"n-{n:03d}.md").read_text().split("---", 2)[1])[
        "packing"
    ]
    s_main = frac_to_iv(Fraction(fm["verified_upper_bound"]["exact_form"]))
    diff_main = s_main - side_iv

    res: dict[str, Any] = {
        "file": rel,
        "sha256": hashlib.sha256(p.read_bytes()).hexdigest(),
        "krawczyk": kr,
        "negative_control_shifted_box_rejected": not kr_bad["ok"],
        "side_lo_40": iv_str(side_iv.a, 42),
        "side_hi_40": iv_str(side_iv.b, 42),
        "side_width_sci": iv_str(side_iv.b - side_iv.a, 6),
        "strictly_below_main": bool(diff_main.a > 0),
        "gain_over_main_lo_sci": iv_str(diff_main.a, 10),
        "gain_over_main_hi_sci": iv_str(diff_main.b, 10),
        "geometry": geom,
    }

    # For n=55, independently verify curvature d^2 S / dt_6^2 > 0 via implicit differentiation
    if is_lagrange and n == 55:
        pc_c: list[dict[int, Any]] = [{} for _ in range(m)]
        # 5x5 Jacobian M = d(F_0..4)/d(t_0..4) on box
        m_box = [[eval_poly_iv(drel[i][j], box, pc_c) for j in range(5)] for i in range(5)]
        t0_mpf_c = [frac_to_mpf(f) for f in t0_fracs]
        pc_cm: list[dict[int, Any]] = [{} for _ in range(m)]
        m_mid = [
            [eval_poly_mpf(drel[i][j], t0_mpf_c, pc_cm) for j in range(5)] for i in range(5)
        ]
        m_inv = [[IV.mpf(v) for v in row] for row in inv_matrix_mpf(m_mid)]
        # Prove M is invertible on box via ||I - M_inv * M(box)||_inf < 1
        e_norm = MP.mpf(0)
        for i in range(5):
            rs = IV.mpf(0)
            for j in range(5):
                s = IV.mpf(1 if i == j else 0)
                for k in range(5):
                    s = s - m_inv[i][k] * m_box[k][j]
                rs = rs + abs(s)
            e_norm = max(e_norm, rs.b)
        assert e_norm < 1

        def solve_5x5_iv(rhs: list[Any]) -> list[Any]:
            # Sound enclosure for M(box)^{-1} rhs using Neumann series around M_inv:
            # delta bound <= (e_norm / (1 - e_norm)) * ||M_inv * rhs||_inf
            x0 = [sum((m_inv[i][k] * rhs[k] for k in range(5)), IV.mpf(0)) for i in range(5)]
            # Better residual form: x = x0 + M_inv * (rhs - M * x0) + err
            res_v = [
                rhs[i] - sum((m_box[i][j] * x0[j] for j in range(5)), IV.mpf(0))
                for i in range(5)
            ]
            corr: list[Any] = [
                sum((m_inv[i][k] * res_v[k] for k in range(5)), IV.mpf(0)) for i in range(5)
            ]
            corr_bs: list[Any] = [abs(c).b for c in corr]
            max_corr = max(corr_bs)
            rad_err = (e_norm / (MP.mpf(1) - e_norm)) * max_corr
            err_iv = IV.mpf([-rad_err, rad_err])
            return [x0[i] + corr[i] + err_iv for i in range(5)]

        rhs1 = [-eval_poly_iv(drel[i][5], box, pc_c) for i in range(5)]
        u_dot = solve_5x5_iv(rhs1)
        t_dot = [*u_dot, IV.mpf(1)]

        # Second derivative rhs: -(t_dot^T * H_{F_i} * t_dot)
        rhs2: list[Any] = []
        for i in range(5):
            q = IV.mpf(0)
            for j in range(6):
                for k in range(6):
                    q = q + eval_poly_iv(ddrel[i][j][k], box, pc_c) * t_dot[j] * t_dot[k]
            rhs2.append(-q)
        u_ddot = solve_5x5_iv(rhs2)
        t_ddot = [*u_ddot, IV.mpf(0)]

        # Compute dS/dt6 and d^2S/dt6^2 for S = N/D
        nv = eval_poly_iv(side_num, box, pc_c)
        dv = eval_poly_iv(side_den, box, pc_c)
        n_dot = sum((eval_poly_iv(dn[j], box, pc_c) * t_dot[j] for j in range(6)), IV.mpf(0))
        d_dot = sum((eval_poly_iv(dd[j], box, pc_c) * t_dot[j] for j in range(6)), IV.mpf(0))
        s_dot = (dv * n_dot - nv * d_dot) / (dv * dv)

        n_ddot = sum((eval_poly_iv(dn[j], box, pc_c) * t_ddot[j] for j in range(6)), IV.mpf(0))
        d_ddot = sum((eval_poly_iv(dd[j], box, pc_c) * t_ddot[j] for j in range(6)), IV.mpf(0))
        for j in range(6):
            for k in range(6):
                n_ddot = n_ddot + eval_poly_iv(ddn[j][k], box, pc_c) * t_dot[j] * t_dot[k]
                d_ddot = d_ddot + eval_poly_iv(ddd[j][k], box, pc_c) * t_dot[j] * t_dot[k]
        # Differentiate S*D = N twice: S'' = (N'' - 2*S'*D' - S*D'') / D
        s_ddot = (n_ddot - IV.mpf(2) * s_dot * d_dot - side_iv * d_ddot) / dv
        res["curvature_n55"] = {
            "m5_invertible_norm_hi": iv_str(e_norm, 6),
            "first_deriv_contains_zero": bool(s_dot.a <= 0 <= s_dot.b),
            "first_deriv_width": iv_str(s_dot.b - s_dot.a, 6),
            "second_deriv_lo": iv_str(s_ddot.a, 35),
            "second_deriv_hi": iv_str(s_ddot.b, 35),
            "strictly_positive": bool(s_ddot.a > 0),
        }

    return res


def verify_format_b_attained(n: int) -> dict[str, Any]:
    """Verify attained/{n}/coordinates.json in extra_exact_sides_84_86_227_235."""
    rel = f"extra_exact_sides_84_86_227_235/attained/{n}/coordinates.json"
    p = INNER_ROOT / rel
    data = json.loads(p.read_text())
    t0_fracs = [dec_str_to_frac(s) for s in data["t"]]
    m = len(t0_fracs)
    radius = Fraction(1, 10**145)
    rel_polys = [parse_poly(raw) for raw in data["system"]]
    assert len(rel_polys) == m
    drel = [[poly_deriv(fp, j) for j in range(m)] for fp in rel_polys]

    def eval_f_pt(xs: list[Any]) -> list[Any]:
        pc: list[dict[int, Any]] = [{} for _ in range(m)]
        return [eval_poly_iv(fp, xs, pc) for fp in rel_polys]

    def eval_j_box(xs: list[Any]) -> list[list[Any]]:
        pc: list[dict[int, Any]] = [{} for _ in range(m)]
        return [[eval_poly_iv(drel[i][j], xs, pc) for j in range(m)] for i in range(m)]

    def eval_j_pt_mpf(xs: list[Any]) -> list[list[Any]]:
        pc: list[dict[int, Any]] = [{} for _ in range(m)]
        return [[eval_poly_mpf(drel[i][j], xs, pc) for j in range(m)] for i in range(m)]

    kr = krawczyk_check(eval_f_pt, eval_j_box, eval_j_pt_mpf, t0_fracs, radius)
    box = kr.pop("box")

    t0_bad = list(t0_fracs)
    t0_bad[0] = t0_bad[0] + 10 * radius
    kr_bad = krawczyk_check(eval_f_pt, eval_j_box, eval_j_pt_mpf, t0_bad, radius)

    pc_box: list[dict[int, Any]] = [{} for _ in range(m)]
    side_num = parse_poly(data["side"][0])
    side_den = parse_poly(data["side"][1])
    den_s = eval_poly_iv(side_den, box, pc_box)
    assert not (den_s.a <= 0 <= den_s.b)
    side_iv = eval_poly_iv(side_num, box, pc_box) / den_s

    one = IV.mpf(1)
    two = IV.mpf(2)
    squares_iv: list[tuple[Any, Any, Any, Any]] = []
    for sq in data["squares"]:
        x_rf, y_rf, var_idx, sign, qturn, fixed_t = sq
        xn, xd = parse_poly(x_rf[0]), parse_poly(x_rf[1])
        yn, yd = parse_poly(y_rf[0]), parse_poly(y_rf[1])
        xd_v = eval_poly_iv(xd, box, pc_box)
        yd_v = eval_poly_iv(yd, box, pc_box)
        assert not (xd_v.a <= 0 <= xd_v.b)
        assert not (yd_v.a <= 0 <= yd_v.b)
        cx = eval_poly_iv(xn, box, pc_box) / xd_v
        cy = eval_poly_iv(yn, box, pc_box) / yd_v
        if var_idx > 0:
            t_val = box[var_idx - 1] * IV.mpf(sign)
        else:
            ft = frac_to_iv(Fraction(str(fixed_t)))
            t_val = ft if sign == 0 else ft * IV.mpf(sign)
        denom = one + t_val * t_val
        ux = (one - t_val * t_val) / denom
        uy = (two * t_val) / denom
        for _ in range(int(qturn) % 4):
            ux, uy = -uy, ux
        squares_iv.append((cx, cy, ux, uy))

    geom = verify_interval_packing(squares_iv, side_iv)
    fm = yaml.safe_load((FRONTIER_ROOT / f"n-{n:03d}.md").read_text().split("---", 2)[1])[
        "packing"
    ]
    s_main_frac = Fraction(fm["verified_upper_bound"]["exact_form"])
    s_main = frac_to_iv(s_main_frac)
    diff_main = s_main - side_iv
    rep_frac = Fraction(str(data["reported_fraction"]))

    return {
        "file": rel,
        "sha256": hashlib.sha256(p.read_bytes()).hexdigest(),
        "krawczyk": kr,
        "negative_control_shifted_box_rejected": not kr_bad["ok"],
        "side_lo_40": iv_str(side_iv.a, 42),
        "side_hi_40": iv_str(side_iv.b, 42),
        "side_width_sci": iv_str(side_iv.b - side_iv.a, 6),
        "reported_fraction_matches_main": rep_frac == s_main_frac,
        "strictly_below_main": bool(diff_main.a > 0),
        "gain_over_main_lo_sci": iv_str(diff_main.a, 10),
        "gain_over_main_hi_sci": iv_str(diff_main.b, 10),
        "geometry": geom,
    }


def main() -> None:
    t0 = time.monotonic()
    MP.prec = 700
    IV.prec = 700

    format_a_cases = [
        (55, "extra_exact_sides_55_71_86_206_236/n55/stationary.json"),
        (71, "extra_exact_sides_55_71_86_206_236/n71/system.json"),
        (86, "extra_exact_sides_55_71_86_206_236/n86/system.json"),
        (206, "extra_exact_sides_55_71_86_206_236/n206/system.json"),
        (236, "extra_exact_sides_55_71_86_206_236/n236/system.json"),
    ]
    res_a: dict[str, Any] = {}
    for n, rel in format_a_cases:
        ts = time.monotonic()
        r = verify_format_a_system(n, rel)
        r["wall_seconds"] = round(time.monotonic() - ts, 3)
        res_a[str(n)] = r
        neg_ok = r["negative_control_shifted_box_rejected"]
        sys.stdout.write(
            f"FormatA n={n:3d} kr={r['krawczyk']['ok']} neg_ctrl={neg_ok} "
            f"below_main={r['strictly_below_main']} gain={r['gain_over_main_lo_sci']} "
            f"geom_no_ov={r['geometry']['ok_no_overlaps']} ({r['wall_seconds']}s)\n"
        )

    res_b: dict[str, Any] = {}
    for n in (84, 86, 227):
        ts = time.monotonic()
        r = verify_format_b_attained(n)
        r["wall_seconds"] = round(time.monotonic() - ts, 3)
        res_b[str(n)] = r
        neg_ok = r["negative_control_shifted_box_rejected"]
        sys.stdout.write(
            f"FormatB n={n:3d} kr={r['krawczyk']['ok']} neg_ctrl={neg_ok} "
            f"below_main={r['strictly_below_main']} gain={r['gain_over_main_lo_sci']} "
            f"geom_no_ov={r['geometry']['ok_no_overlaps']} ({r['wall_seconds']}s)\n"
        )

    # Cross-check that both n=86 archives isolate overlapping side intervals!
    a86_lo, a86_hi = MP.mpf(res_a["86"]["side_lo_40"]), MP.mpf(res_a["86"]["side_hi_40"])
    b86_lo, b86_hi = MP.mpf(res_b["86"]["side_lo_40"]), MP.mpf(res_b["86"]["side_hi_40"])
    n86_overlap = bool(max(a86_lo, b86_lo) <= min(a86_hi, b86_hi))
    sys.stdout.write(f"n=86 two-archive side intervals overlap: {n86_overlap}\n")

    elapsed = time.monotonic() - t0
    out = {
        "wall_seconds": round(elapsed, 3),
        "precision_bits": 700,
        "format_a_extra_55_71_86_206_236": res_a,
        "format_b_attained_84_86_227": res_b,
        "n86_cross_archive_side_intervals_overlap": n86_overlap,
    }
    OUT_PATH.write_text(json.dumps(out, indent=2) + "\n")
    sys.stdout.write(f"Total done in {elapsed:.3f}s\n")


if __name__ == "__main__":
    main()
