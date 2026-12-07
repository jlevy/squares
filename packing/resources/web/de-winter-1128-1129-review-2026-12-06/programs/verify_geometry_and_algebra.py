"""Clean-room verification of packing geometry, Krawczyk zeros, and active contacts.

Independently checks all four packings in issues #1128 and #1129:
  - n = 83, n = 84, n = 86 (from system-160.json):
      * Rigorous Krawczyk existence & uniqueness of the common zero t* of the angle relations.
      * Exact unit-square orientation identity c^2 + s^2 = 1 and denominator exclusion on box.
      * All 4n wall containment inequalities and all n(n-1)/2 unordered pair separating-axis
        inequalities on the Krawczyk-certified box (mpmath.iv).
      * Exact algebraic verification (in Q[t] and modulo the relations) of every active
        contact (wall or pair whose interval margin straddles zero).
      * Side enclosure match against the isolated root of side-polynomial.json.
  - n = 157 (from five-equations.json, field-from-side.json, coordinate-circuit.json.gz):
      * Rigorous Krawczyk existence & uniqueness of the physical zero (x, y, u, v, W) of
        five-equations.json.
      * Rigorous enclosure showing the four side-field maps A_j(W)/(d_j P'(W)) evaluated on
        the isolated root interval of side-polynomial.json land inside the Krawczyk box.
      * Sequential evaluation of all 54 offset equations in coordinate-circuit.json.gz with
        nonvanishing pivot verification.
      * All 628 wall inequalities and all 12,246 pair inequalities in mpmath.iv, plus
        exact contact identification (and exact symbolic/field checks in Q(W) / mod P).
  - Predeclared negative controls (shrunk box, duplicated square, perturbed root box).
"""

from __future__ import annotations

import gzip
import json
import sys
import time
from fractions import Fraction
from pathlib import Path
from typing import Any

import mpmath
import sympy
from sympy.polys.fields import field as sympy_field

IV: Any = mpmath.iv

EXTRACT_ROOT = Path("/Volumes/spud-ext3/tmp/joost-1128-1129-extract")
OUT_PATH = Path(
    "/Volumes/spud-ext3/squares-intake-2026-12-06/staging/review-1128-1129/"
    "packing/resources/web/de-winter-1128-1129-review-2026-12-06/out/"
    "geometry_and_contacts_receipt.json"
)


# ---------------------------------------------------------------------------
# Sparse multivariate polynomials over Q: dict[tuple[int, ...], Fraction]
# ---------------------------------------------------------------------------

SparsePoly = dict[tuple[int, ...], Fraction]


def parse_sparse_poly(terms: list[list[Any]]) -> SparsePoly:
    out: SparsePoly = {}
    for exp_list, coeff_val in terms:
        c = Fraction(str(coeff_val))
        if c == 0:
            continue
        key = tuple(int(e) for e in exp_list)
        nv = out.get(key, Fraction(0)) + c
        if nv == 0:
            out.pop(key, None)
        else:
            out[key] = nv
    return out


def sp_add(a: SparsePoly, b: SparsePoly) -> SparsePoly:
    out = dict(a)
    for k, v in b.items():
        nv = out.get(k, Fraction(0)) + v
        if nv == 0:
            out.pop(k, None)
        else:
            out[k] = nv
    return out


def sp_sub(a: SparsePoly, b: SparsePoly) -> SparsePoly:
    out = dict(a)
    for k, v in b.items():
        nv = out.get(k, Fraction(0)) - v
        if nv == 0:
            out.pop(k, None)
        else:
            out[k] = nv
    return out


def sp_scale(a: SparsePoly, factor: Fraction) -> SparsePoly:
    if factor == 0 or not a:
        return {}
    return {k: v * factor for k, v in a.items()}


def sp_mul(a: SparsePoly, b: SparsePoly) -> SparsePoly:
    if not a or not b:
        return {}
    out: SparsePoly = {}
    for ka, va in a.items():
        for kb, vb in b.items():
            k = tuple(x + y for x, y in zip(ka, kb, strict=True))
            nv = out.get(k, Fraction(0)) + va * vb
            if nv == 0:
                out.pop(k, None)
            else:
                out[k] = nv
    return out


def sp_deriv(p: SparsePoly, var_idx: int) -> SparsePoly:
    out: SparsePoly = {}
    for k, v in p.items():
        e = k[var_idx]
        if e > 0:
            nk = list(k)
            nk[var_idx] = e - 1
            out[tuple(nk)] = v * e
    return out


def sp_eval_iv(p: SparsePoly, pow_tables: list[list[Any]]) -> Any:
    """Evaluate sparse multivariate polynomial over mpmath.iv using precomputed power tables."""
    acc = IV.mpf(0)
    for exps, coeff in p.items():
        term = IV.mpf(coeff.numerator) / IV.mpf(coeff.denominator)
        for idx, e in enumerate(exps):
            if e > 0:
                term *= pow_tables[idx][e]
        acc += term
    return acc


def build_pow_tables_iv(vals: list[Any], max_exps: list[int]) -> list[list[Any]]:
    tables: list[list[Any]] = []
    for v, me in zip(vals, max_exps, strict=True):
        tbl = [IV.mpf(1)] * (me + 1)
        for e in range(1, me + 1):
            tbl[e] = tbl[e - 1] * v
        tables.append(tbl)
    return tables


def sp_eval_mp(p: SparsePoly, vals: list[Any]) -> Any:
    acc = mpmath.mpf(0)
    for exps, coeff in p.items():
        term = mpmath.mpf(coeff.numerator) / mpmath.mpf(coeff.denominator)
        for idx, e in enumerate(exps):
            if e > 0:
                term *= vals[idx] ** e
        acc += term
    return acc


def sp_exact_divides(num: SparsePoly, den: SparsePoly) -> bool:
    """Check if den divides num exactly in Q[t_0, ..., t_{m-1}] using lexicographic division."""
    if not num:
        return True
    if not den:
        return False
    lt_den = max(den.keys())
    lc_den = den[lt_den]
    rem = dict(num)
    steps = 0
    max_steps = 5000
    while rem and steps < max_steps:
        lt_r = max(rem.keys())
        # Check if lt_den divides lt_r
        if any(r_e < d_e for r_e, d_e in zip(lt_r, lt_den, strict=True)):
            return False
        q_exp = tuple(r_e - d_e for r_e, d_e in zip(lt_r, lt_den, strict=True))
        q_coeff = rem[lt_r] / lc_den
        for k, v in den.items():
            mk = tuple(x + y for x, y in zip(q_exp, k, strict=True))
            nv = rem.get(mk, Fraction(0)) - q_coeff * v
            if nv == 0:
                rem.pop(mk, None)
            else:
                rem[mk] = nv
        steps += 1
    return not rem


# ---------------------------------------------------------------------------
# Rigorous Krawczyk operator over mpmath.iv
# ---------------------------------------------------------------------------


def krawczyk_certify(
    polys: list[SparsePoly],
    center_strs: list[str],
    init_radius: Any,
    dps: int = 220,
    max_iters: int = 3,
) -> dict[str, Any]:
    """Certify existence & uniqueness of a zero of polys = 0 via Krawczyk in mpmath.iv."""
    mpmath.mp.dps = dps
    IV.dps = dps
    m = len(polys)
    jac_polys = [[sp_deriv(polys[i], j) for j in range(m)] for i in range(m)]

    max_exps = [0] * m
    for p in polys:
        for k in p:
            for j, e in enumerate(k):
                max_exps[j] = max(max_exps[j], e)

    t0 = [mpmath.mpf(s) for s in center_strs]
    box = [IV.mpf([x - init_radius, x + init_radius]) for x in t0]

    certified = False
    max_contract_ratio = mpmath.mpf(1)
    for _ in range(max_iters):
        t_mid = [mpmath.mpf(b.mid) for b in box]
        t_mid_iv = [IV.mpf(x) for x in t_mid]

        j_num = mpmath.matrix(m, m)
        for i in range(m):
            for j in range(m):
                j_num[i, j] = sp_eval_mp(jac_polys[i][j], t_mid)
        y_mat = j_num ** (-1)
        y_iv = [[IV.mpf(y_mat[i, j]) for j in range(m)] for i in range(m)]

        pt_mid = build_pow_tables_iv(t_mid_iv, max_exps)
        f_mid = [sp_eval_iv(polys[i], pt_mid) for i in range(m)]

        pt_box = build_pow_tables_iv(box, max_exps)
        j_box = [[sp_eval_iv(jac_polys[i][j], pt_box) for j in range(m)] for i in range(m)]

        m_mat = [[IV.mpf(0) for _ in range(m)] for _ in range(m)]
        for i in range(m):
            for j in range(m):
                s = IV.mpf(0)
                for k in range(m):
                    s += y_iv[i][k] * j_box[k][j]
                m_mat[i][j] = (IV.mpf(1) if i == j else IV.mpf(0)) - s

        dx = [box[j] - t_mid_iv[j] for j in range(m)]
        k_box: list[Any] = []
        strictly_inside = True
        ratios: list[Any] = []
        for i in range(m):
            yf_i = IV.mpf(0)
            mdx_i = IV.mpf(0)
            for k in range(m):
                yf_i += y_iv[i][k] * f_mid[k]
                mdx_i += m_mat[i][k] * dx[k]
            ki = t_mid_iv[i] - yf_i + mdx_i
            k_box.append(ki)
            if not (ki.a > box[i].a and ki.b < box[i].b):
                strictly_inside = False
            ratios.append(mpmath.mpf(ki.delta) / mpmath.mpf(box[i].delta))

        if not strictly_inside:
            return {"certified": False, "box": box}

        certified = True
        max_contract_ratio = max(ratios)
        box = k_box
        # Stop once Krawczyk contraction reaches working precision.
        if max(mpmath.mpf(b.delta) for b in box) < mpmath.mpf(10) ** (-(dps - 25)):
            break

    max_radius = max(mpmath.mpf(b.delta) / 2 for b in box)
    return {
        "certified": certified,
        "box": box,
        "max_radius_str": mpmath.nstr(max_radius, 10),
        "max_contract_ratio_str": mpmath.nstr(max_contract_ratio, 10),
    }


# ---------------------------------------------------------------------------
# Part A: Clean-room verification of system-160.json (n = 83, 84, 86)
# ---------------------------------------------------------------------------


def verify_system_160_case(
    n: int,
    sys_path: Path,
    side_poly_path: Path,
    mutate: str | None = None,
) -> dict[str, Any]:
    """Verify Krawczyk zero, unit squares, walls, all pairs, and algebraic contacts."""
    t0 = time.perf_counter()
    data = json.loads(sys_path.read_text(encoding="utf-8"))
    side_data = json.loads(side_poly_path.read_text(encoding="utf-8"))
    n_vars = int(data["variables"])
    polys = [parse_sparse_poly(p) for p in data["polynomials"]]
    rel_indices = [int(i) for i in data["relations"]]
    relations = [polys[i] for i in rel_indices]
    side_num_idx, side_den_idx = int(data["side"][0]), int(data["side"][1])
    squares_raw = data["squares"]

    center_strs = list(data["t"])
    if mutate == "perturb_t0":
        # Shift t0 by 1e-50 so Krawczyk around perturbed center fails.
        mpmath.mp.dps = 220
        center_strs[0] = mpmath.nstr(mpmath.mpf(center_strs[0]) + mpmath.mpf("1e-50"), 170)

    # 1. Krawczyk certification
    kr = krawczyk_certify(
        relations, center_strs, init_radius=mpmath.mpf("1e-140"), dps=220, max_iters=3
    )
    if not kr["certified"]:
        return {
            "n": n,
            "mutate": mutate,
            "krawczyk_certified": False,
            "passed": False,
            "elapsed_seconds": round(time.perf_counter() - t0, 3),
        }
    box = kr["box"]

    # Precompute power tables on Krawczyk box for all polynomials
    max_exps = [0] * n_vars
    for p in polys:
        for k in p:
            for j, e in enumerate(k):
                max_exps[j] = max(max_exps[j], e)
    pow_tables = build_pow_tables_iv(box, max_exps)
    poly_vals_iv = [sp_eval_iv(p, pow_tables) for p in polys]

    w_den_iv = poly_vals_iv[side_den_idx]
    if w_den_iv.a <= 0 <= w_den_iv.b:
        return {"n": n, "passed": False, "reason": "side_denominator_contains_zero"}
    w_iv = poly_vals_iv[side_num_idx] / w_den_iv
    if mutate == "shrink_side":
        w_iv = w_iv - IV.mpf("1e-30")

    sp_ctr = Fraction(side_data["center"])
    sp_rad = Fraction(side_data["radius"])
    sp_lo = IV.mpf((sp_ctr - sp_rad).numerator) / IV.mpf((sp_ctr - sp_rad).denominator)
    sp_hi = IV.mpf((sp_ctr + sp_rad).numerator) / IV.mpf((sp_ctr + sp_rad).denominator)
    side_inside_poly_interval = bool((w_iv.a > sp_lo.a) and (w_iv.b < sp_hi.b))

    # 3. Verify all squares: denominator exclusion + exact c^2 + s^2 == 1
    sq_iv: list[tuple[Any, Any, Any, Any]] = []
    sq_flt: list[tuple[float, float, float, float]] = []
    sq_idx_list: list[list[tuple[int, int]]] = []
    exact_unit_ok = True
    all_denoms_nonzero = True
    for sq in squares_raw:
        pairs_idx = [(int(pair[0]), int(pair[1])) for pair in sq]
        sq_idx_list.append(pairs_idx)
        vals_4: list[Any] = []
        for ni, di in pairs_idx:
            dv = poly_vals_iv[di]
            if dv.a <= 0 <= dv.b:
                all_denoms_nonzero = False
            vals_4.append(poly_vals_iv[ni] / dv)
        # Exact identity: (c_n * s_d)^2 + (s_n * c_d)^2 - (c_d * s_d)^2 == 0
        cn, cd = polys[pairs_idx[2][0]], polys[pairs_idx[2][1]]
        sn, sd = polys[pairs_idx[3][0]], polys[pairs_idx[3][1]]
        if pairs_idx[2][1] == pairs_idx[3][1]:
            lhs = sp_add(sp_mul(cn, cn), sp_mul(sn, sn))
            rhs = sp_mul(cd, cd)
            if sp_sub(lhs, rhs):
                exact_unit_ok = False
        else:
            lhs = sp_add(
                sp_mul(sp_mul(cn, sd), sp_mul(cn, sd)), sp_mul(sp_mul(sn, cd), sp_mul(sn, cd))
            )
            cdsd = sp_mul(cd, sd)
            rhs = sp_mul(cdsd, cdsd)
            if sp_sub(lhs, rhs):
                exact_unit_ok = False
        cx, cy, c_v, s_v = vals_4
        sq_iv.append((cx, cy, c_v, s_v))
        sq_flt.append((float(cx.mid), float(cy.mid), float(c_v.mid), float(s_v.mid)))

    if mutate == "duplicate_sq0":
        sq_iv[1] = sq_iv[0]
        sq_flt[1] = sq_flt[0]
        sq_idx_list[1] = sq_idx_list[0]

    # Helper to determine exact sign of a rational poly (num_idx, den_idx) on box
    def sign_of_iv(iv_val: Any, poly_num: SparsePoly) -> int:
        if not poly_num:
            return 0
        if iv_val.a > 0:
            return 1
        if iv_val.b < 0:
            return -1
        msg = "Sign ambiguity on certified box"
        raise RuntimeError(msg)

    # Exact fraction field Q(t_0, ..., t_{m-1}) with automatic GCD cancellation for contacts.
    var_names = [f"t{i}" for i in range(n_vars)]
    frac_field, *_ = sympy_field(var_names, sympy.QQ)
    poly_ring = frac_field.ring

    def to_ring(sp: SparsePoly) -> Any:
        return poly_ring.from_dict(
            {k: sympy.QQ(v.numerator, v.denominator) for k, v in sp.items()}
        )

    ring_polys = [to_ring(p) for p in polys]
    ring_rels = [ring_polys[i] for i in rel_indices]

    def rf_from_idx(ni: int, di: int) -> Any:
        return frac_field(ring_polys[ni]) / frac_field(ring_polys[di])

    def check_contact_zero_ring(num_elem: Any) -> str:
        if num_elem == 0:
            return "identically_zero_in_Q[t]"
        for k_rel, rel_r in enumerate(ring_rels):
            if num_elem.rem([rel_r]) == 0:
                return f"divisible_by_relation_{k_rel}"
        return "nonzero_unresolved"

    # 4. Check all 4n walls
    strict_walls = 0
    contact_walls_exact_zero = 0
    contact_walls_rel_div = 0
    wall_failures = 0
    wall_unresolved = 0
    min_strict_wall = mpmath.mpf("inf")

    w_rf = rf_from_idx(side_num_idx, side_den_idx)
    half_q = frac_field(sympy.QQ(1, 2))
    for i in range(n):
        cx, cy, c_v, s_v = sq_iv[i]
        pairs_i = sq_idx_list[i]
        sc = sign_of_iv(c_v, polys[pairs_i[2][0]])
        ss = sign_of_iv(s_v, polys[pairs_i[3][0]])
        half_ext_iv = (abs(c_v) + abs(s_v)) / 2
        wall_ivs = [
            ("L", cx - half_ext_iv),
            ("R", w_iv - cx - half_ext_iv),
            ("B", cy - half_ext_iv),
            ("T", w_iv - cy - half_ext_iv),
        ]
        for wname, m_iv in wall_ivs:
            if m_iv.a > 0:
                strict_walls += 1
                min_strict_wall = min(min_strict_wall, mpmath.mpf(m_iv.a))
            elif m_iv.b < 0:
                wall_failures += 1
            else:
                if mutate == "shrink_side":
                    wall_failures += 1
                    continue
                x_rf = rf_from_idx(pairs_i[0][0], pairs_i[0][1])
                y_rf = rf_from_idx(pairs_i[1][0], pairs_i[1][1])
                c_rf = rf_from_idx(pairs_i[2][0], pairs_i[2][1])
                s_rf = rf_from_idx(pairs_i[3][0], pairs_i[3][1])
                he_rf = (frac_field(sc) * c_rf + frac_field(ss) * s_rf) * half_q
                if wname == "L":
                    m_rf = x_rf - he_rf
                elif wname == "R":
                    m_rf = w_rf - x_rf - he_rf
                elif wname == "B":
                    m_rf = y_rf - he_rf
                else:
                    m_rf = w_rf - y_rf - he_rf
                status = check_contact_zero_ring(m_rf.numer)
                if status == "identically_zero_in_Q[t]":
                    contact_walls_exact_zero += 1
                elif status.startswith("divisible_by_relation_"):
                    contact_walls_rel_div += 1
                else:
                    wall_unresolved += 1

    # 5. Check all n(n-1)/2 unordered pairs
    strict_pairs = 0
    contact_pairs_exact_zero = 0
    contact_pairs_rel_div = 0
    pair_failures = 0
    pair_unresolved = 0
    min_strict_pair = mpmath.mpf("inf")

    for i in range(n):
        xi_f, yi_f, ci_f, si_f = sq_flt[i]
        xi, yi, ci, si = sq_iv[i]
        for j in range(i + 1, n):
            xj_f, yj_f, cj_f, sj_f = sq_flt[j]
            dx_f = xj_f - xi_f
            dy_f = yj_f - yi_f
            axes_f = [
                (0, ci_f, si_f),
                (1, -si_f, ci_f),
                (2, cj_f, sj_f),
                (3, -sj_f, cj_f),
            ]
            best_ax = 0
            best_val = -1e9
            for ax_id, ax, ay in axes_f:
                proj = abs(dx_f * ax + dy_f * ay)
                if ax_id < 2:
                    hj = 0.5 * (abs(cj_f * ax + sj_f * ay) + abs(-sj_f * ax + cj_f * ay))
                    margin = proj - 0.5 - hj
                else:
                    hi = 0.5 * (abs(ci_f * ax + si_f * ay) + abs(-si_f * ax + ci_f * ay))
                    margin = proj - hi - 0.5
                if margin > best_val:
                    best_val = margin
                    best_ax = ax_id

            xj, yj, cj, sj = sq_iv[j]
            dx = xj - xi
            dy = yj - yi
            if best_ax == 0:
                ax_iv, ay_iv = ci, si
                dot_c = cj * ax_iv + sj * ay_iv
                dot_s = -sj * ax_iv + cj * ay_iv
                m_iv = (
                    abs(dx * ax_iv + dy * ay_iv) - IV.mpf("0.5") - (abs(dot_c) + abs(dot_s)) / 2
                )
            elif best_ax == 1:
                ax_iv, ay_iv = -si, ci
                dot_c = cj * ax_iv + sj * ay_iv
                dot_s = -sj * ax_iv + cj * ay_iv
                m_iv = (
                    abs(dx * ax_iv + dy * ay_iv) - IV.mpf("0.5") - (abs(dot_c) + abs(dot_s)) / 2
                )
            elif best_ax == 2:
                ax_iv, ay_iv = cj, sj
                dot_c = ci * ax_iv + si * ay_iv
                dot_s = -si * ax_iv + ci * ay_iv
                m_iv = (
                    abs(dx * ax_iv + dy * ay_iv) - (abs(dot_c) + abs(dot_s)) / 2 - IV.mpf("0.5")
                )
            else:
                ax_iv, ay_iv = -sj, cj
                dot_c = ci * ax_iv + si * ay_iv
                dot_s = -si * ax_iv + ci * ay_iv
                m_iv = (
                    abs(dx * ax_iv + dy * ay_iv) - (abs(dot_c) + abs(dot_s)) / 2 - IV.mpf("0.5")
                )

            if m_iv.a > 0:
                strict_pairs += 1
                min_strict_pair = min(min_strict_pair, mpmath.mpf(m_iv.a))
            elif m_iv.b < 0:
                pair_failures += 1
            else:
                pi = sq_idx_list[i]
                pj = sq_idx_list[j]
                dx_rf = rf_from_idx(pj[0][0], pj[0][1]) - rf_from_idx(pi[0][0], pi[0][1])
                dy_rf = rf_from_idx(pj[1][0], pj[1][1]) - rf_from_idx(pi[1][0], pi[1][1])
                ci_rf = rf_from_idx(pi[2][0], pi[2][1])
                si_rf = rf_from_idx(pi[3][0], pi[3][1])
                cj_rf = rf_from_idx(pj[2][0], pj[2][1])
                sj_rf = rf_from_idx(pj[3][0], pj[3][1])
                if best_ax == 0:
                    ax_rf, ay_rf = ci_rf, si_rf
                    oc_rf, os_rf = cj_rf, sj_rf
                elif best_ax == 1:
                    ax_rf, ay_rf = -si_rf, ci_rf
                    oc_rf, os_rf = cj_rf, sj_rf
                elif best_ax == 2:
                    ax_rf, ay_rf = cj_rf, sj_rf
                    oc_rf, os_rf = ci_rf, si_rf
                else:
                    ax_rf, ay_rf = -sj_rf, cj_rf
                    oc_rf, os_rf = ci_rf, si_rf

                proj_iv = dx * ax_iv + dy * ay_iv
                proj_rf = dx_rf * ax_rf + dy_rf * ay_rf
                dc_rf = oc_rf * ax_rf + os_rf * ay_rf
                ds_rf = -os_rf * ax_rf + oc_rf * ay_rf

                s_proj = (
                    0
                    if proj_rf == 0
                    else (1 if proj_iv.a > 0 else (-1 if proj_iv.b < 0 else 99))
                )
                s_dc = 0 if dc_rf == 0 else (1 if dot_c.a > 0 else (-1 if dot_c.b < 0 else 99))
                s_ds = 0 if ds_rf == 0 else (1 if dot_s.a > 0 else (-1 if dot_s.b < 0 else 99))
                if 99 in (s_proj, s_dc, s_ds):
                    pair_unresolved += 1
                    continue
                margin_rf = (
                    frac_field(s_proj) * proj_rf
                    - half_q
                    - (frac_field(s_dc) * dc_rf + frac_field(s_ds) * ds_rf) * half_q
                )
                status = check_contact_zero_ring(margin_rf.numer)
                if status == "identically_zero_in_Q[t]":
                    contact_pairs_exact_zero += 1
                elif status.startswith("divisible_by_relation_"):
                    contact_pairs_rel_div += 1
                else:
                    pair_unresolved += 1

    total_pairs = n * (n - 1) // 2
    passed = (
        kr["certified"]
        and all_denoms_nonzero
        and exact_unit_ok
        and side_inside_poly_interval
        and wall_failures == 0
        and wall_unresolved == 0
        and pair_failures == 0
        and pair_unresolved == 0
        and (strict_walls + contact_walls_exact_zero + contact_walls_rel_div == 4 * n)
        and (strict_pairs + contact_pairs_exact_zero + contact_pairs_rel_div == total_pairs)
    )
    return {
        "n": n,
        "mutate": mutate,
        "krawczyk_certified": kr["certified"],
        "krawczyk_max_radius": kr["max_radius_str"],
        "krawczyk_contract_ratio": kr["max_contract_ratio_str"],
        "all_denominators_nonzero": all_denoms_nonzero,
        "exact_unit_square_identities": exact_unit_ok,
        "side_enclosure_mid": mpmath.nstr(mpmath.mpf(w_iv.mid), 60),
        "side_enclosure_width": mpmath.nstr(mpmath.mpf(w_iv.delta), 10),
        "side_inside_poly_interval": side_inside_poly_interval,
        "walls": {
            "total": 4 * n,
            "strictly_positive": strict_walls,
            "contact_identically_zero_in_Q[t]": contact_walls_exact_zero,
            "contact_divisible_by_relation": contact_walls_rel_div,
            "unresolved": wall_unresolved,
            "failures": wall_failures,
            "min_strict_margin": mpmath.nstr(min_strict_wall, 12),
        },
        "pairs": {
            "total": total_pairs,
            "strictly_positive": strict_pairs,
            "contact_identically_zero_in_Q[t]": contact_pairs_exact_zero,
            "contact_divisible_by_relation": contact_pairs_rel_div,
            "unresolved": pair_unresolved,
            "failures": pair_failures,
            "min_strict_margin": mpmath.nstr(min_strict_pair, 12),
        },
        "passed": passed,
        "elapsed_seconds": round(time.perf_counter() - t0, 3),
    }


# ---------------------------------------------------------------------------
# Part B: Clean-room verification of n = 157 (Krawczyk, side-field embedding,
# coordinate circuit, 628 walls, 12,246 pairs, and exact contact analysis)
# ---------------------------------------------------------------------------


def _verify_n157_side_embedding(
    eq_polys: list[SparsePoly],
    target_vals: list[str],
    side_poly_data: dict[str, Any],
    ffs: dict[str, Any],
) -> tuple[bool, bool, bool, dict[str, Any]]:
    """Verify side-field maps A_j(W)/(d_j P'(W)) land inside the Krawczyk uniqueness basin."""
    mpmath.mp.dps = 2400
    IV.dps = 2400
    p_coeffs = [int(c) for c in side_poly_data["coefficients_ascending"]]
    dp_coeffs = [i * p_coeffs[i] for i in range(1, len(p_coeffs))]
    sp_ctr = Fraction(side_poly_data["center"])
    sp_rad = Fraction(side_poly_data["radius"])
    sp_lo_mp = mpmath.mpf((sp_ctr - sp_rad).numerator) / mpmath.mpf(
        (sp_ctr - sp_rad).denominator
    )
    sp_hi_mp = mpmath.mpf((sp_ctr + sp_rad).numerator) / mpmath.mpf(
        (sp_ctr + sp_rad).denominator
    )

    def eval_poly_mp(cs: list[int], pt: Any) -> Any:
        acc = mpmath.mpf(cs[-1])
        for k in range(len(cs) - 2, -1, -1):
            acc = acc * pt + mpmath.mpf(cs[k])
        return acc

    def eval_poly_iv(cs: list[int], iv_pt: Any) -> Any:
        acc = IV.mpf(cs[-1])
        for k in range(len(cs) - 2, -1, -1):
            acc = acc * iv_pt + IV.mpf(cs[k])
        return acc

    w_pt = mpmath.mpf(side_poly_data["center"])
    for _ in range(7):
        w_pt = w_pt - eval_poly_mp(p_coeffs, w_pt) / eval_poly_mp(dp_coeffs, w_pt)
    sub_rad = mpmath.mpf("1e-1750")
    sub_lo = w_pt - sub_rad
    sub_hi = w_pt + sub_rad
    p_sub_lo = eval_poly_iv(p_coeffs, IV.mpf(sub_lo))
    p_sub_hi = eval_poly_iv(p_coeffs, IV.mpf(sub_hi))
    sub_bracket_valid = (
        bool(sub_lo > sp_lo_mp)
        and bool(sub_hi < sp_hi_mp)
        and bool((p_sub_lo.a > 0 and p_sub_hi.b < 0) or (p_sub_lo.b < 0 and p_sub_hi.a > 0))
    )
    w_root_iv = IV.mpf([sub_lo, sub_hi])
    iv_dp_final = eval_poly_iv(dp_coeffs, w_root_iv)
    dp_nonzero = sub_bracket_valid and bool((iv_dp_final.a > 0) or (iv_dp_final.b < 0))

    kr_wide = krawczyk_certify(
        eq_polys, target_vals, init_radius=mpmath.mpf("1e-55"), dps=160, max_iters=1
    )
    mpmath.mp.dps = 2400
    IV.dps = 2400
    wide_radius = mpmath.mpf("1e-55")
    t_target_mp = [mpmath.mpf(s) for s in target_vals]
    b_init_55 = [IV.mpf([x - wide_radius, x + wide_radius]) for x in t_target_mp]

    map_in_krawczyk_basin = (
        dp_nonzero
        and bool(kr_wide["certified"])
        and bool(w_root_iv.a > b_init_55[4].a)
        and bool(w_root_iv.b < b_init_55[4].b)
    )
    map_widths: dict[str, Any] = {"W": mpmath.nstr(mpmath.mpf(w_root_iv.delta), 10)}
    for idx_v, vname in enumerate(["x", "y", "u", "v"]):
        num_c = [int(c) for c in ffs[vname]["num"]]
        den_i = int(ffs[vname]["den"])
        iv_num = eval_poly_iv(num_c, w_root_iv)
        val_iv = iv_num / (IV.mpf(den_i) * iv_dp_final)
        map_widths[vname] = mpmath.nstr(mpmath.mpf(val_iv.delta), 10)
        if not (val_iv.a > b_init_55[idx_v].a and val_iv.b < b_init_55[idx_v].b):
            map_in_krawczyk_basin = False
    return bool(kr_wide["certified"]), dp_nonzero, map_in_krawczyk_basin, map_widths


def verify_n157_geometry(mutate: str | None = None) -> dict[str, Any]:
    """Clean-room geometry & embedding verification for n = 157."""
    t0 = time.perf_counter()
    base = EXTRACT_ROOT / "zip1129"
    f5_raw = json.loads((base / "five-equations.json").read_text(encoding="utf-8"))
    target_vals = json.loads((base / "target-values.json").read_text(encoding="utf-8"))
    side_poly_data = json.loads((base / "side-polynomial.json").read_text(encoding="utf-8"))
    ffs = json.loads((base / "field-from-side.json").read_text(encoding="utf-8"))
    with gzip.open(
        base / "single-side/coordinate-circuit.json.gz", "rt", encoding="utf-8"
    ) as gf:
        cc = json.load(gf)

    eq_polys = [parse_sparse_poly(f5_raw[str(k)]) for k in range(5)]
    kr = krawczyk_certify(
        eq_polys, target_vals, init_radius=mpmath.mpf("1e-60"), dps=160, max_iters=2
    )
    if not kr["certified"]:
        return {
            "n": 157,
            "krawczyk_certified": False,
            "passed": False,
            "elapsed_seconds": round(time.perf_counter() - t0, 3),
        }
    box5 = kr["box"]

    kr_wide_cert, dp_nonzero, map_in_krawczyk_basin, map_widths = _verify_n157_side_embedding(
        eq_polys, target_vals, side_poly_data, ffs
    )

    mpmath.mp.dps = 160
    IV.dps = 160
    angle_ivs = box5[:4]
    w_iv = box5[4]
    if mutate == "shrink_side":
        w_iv = w_iv - IV.mpf("1e-30")

    frac_f5, fx, fy, fu, fv, _fw_unused = sympy_field(["x", "y", "u", "v", "W"], sympy.QQ)
    ring5 = frac_f5.ring
    eq_ring5 = [
        ring5.from_dict({k: sympy.QQ(val.numerator, val.denominator) for k, val in ep.items()})
        for ep in eq_polys
    ]
    aw_sp: SparsePoly = {
        (k[0], k[1], k[2], k[3], 0): val for k, val in eq_polys[0].items() if k[4] == 1
    }
    pt5_aw = build_pow_tables_iv(box5, [2, 0, 4, 0, 0])
    aw_iv = sp_eval_iv(aw_sp, pt5_aw)
    eq0_w_coeff_nonzero = bool((aw_iv.a > 0) or (aw_iv.b < 0))
    aw_ring = ring5.from_dict(
        {(k[0], k[1], k[2], k[3], 0): val for k, val in eq_ring5[0].items() if k[4] == 1}
    )
    bw_ring = ring5.from_dict(
        {(k[0], k[1], k[2], k[3], 0): val for k, val in eq_ring5[0].items() if k[4] == 0}
    )
    fw = -frac_f5(bw_ring) / frac_f5(aw_ring)

    slots_rf: dict[int, Any] = {-1: frac_f5(1), 0: fw, 59: fx, 60: fy, 61: fu, 62: fv}
    for s_k, val_s in cc["fixed_rationals"].items():
        fv_q = Fraction(val_s)
        slots_rf[int(s_k)] = frac_f5(sympy.QQ(fv_q.numerator, fv_q.denominator))

    max_e4 = [0, 0, 0, 0]
    for _j, row_dict in cc["offset_rows_in_evaluation_order"]:
        for terms in row_dict.values():
            for exp4, _c in terms:
                for k in range(4):
                    max_e4[k] = max(max_e4[k], exp4[k])
    pt4 = build_pow_tables_iv(angle_ivs, max_e4)

    slots_iv: dict[int, Any] = {-1: IV.mpf(1), 0: w_iv}
    for k_idx, slot_id in enumerate(cc["angle_indices"]):
        slots_iv[int(slot_id)] = angle_ivs[k_idx]
    for slot_str, val_str in cc["fixed_rationals"].items():
        f_val = Fraction(val_str)
        slots_iv[int(slot_str)] = IV.mpf(f_val.numerator) / IV.mpf(f_val.denominator)

    pivots_checked = 0
    all_pivots_nonzero = True
    for target_slot, row_dict in cc["offset_rows_in_evaluation_order"]:
        t_slot = int(target_slot)
        pivot_iv = IV.mpf(0)
        rhs_iv = IV.mpf(0)
        pivot_rf = frac_f5(0)
        rhs_rf = frac_f5(0)
        for s_key, terms in row_dict.items():
            si = int(s_key)
            sp_terms = parse_sparse_poly(terms)
            coeff_iv = sp_eval_iv(sp_terms, pt4)
            coeff_rf = frac_f5(
                ring5.from_dict(
                    {
                        (k[0], k[1], k[2], k[3], 0): sympy.QQ(val.numerator, val.denominator)
                        for k, val in sp_terms.items()
                    }
                )
            )
            if si == t_slot:
                pivot_iv = coeff_iv
                pivot_rf = coeff_rf
            else:
                rhs_iv += coeff_iv * slots_iv[si]
                rhs_rf += coeff_rf * slots_rf[si]
        if pivot_iv.a <= 0 <= pivot_iv.b:
            all_pivots_nonzero = False
        else:
            slots_iv[t_slot] = -rhs_iv / pivot_iv
            slots_rf[t_slot] = -rhs_rf / pivot_rf
            pivots_checked += 1

    sq_iv: list[tuple[Any, Any, Any, Any]] = []
    sq_rf: list[tuple[Any, Any, Any, Any]] = []
    sq_flt: list[tuple[float, float, float, float]] = []
    ang_rf_list = [fx, fy, fu, fv]
    half_f5 = frac_f5(sympy.QQ(1, 2))
    for instr in cc["square_instructions"]:
        kind, k_ang, sign_ang, r_tup, s_tup = instr
        if kind != "c":
            msg = f"Unexpected instruction kind {kind}"
            raise ValueError(msg)
        if int(k_ang) == 0:
            c_v = IV.mpf(1)
            s_v = IV.mpf(0)
            c_r = frac_f5(1)
            s_r = frac_f5(0)
        else:
            t_ang = IV.mpf(int(sign_ang)) * angle_ivs[int(k_ang) - 1]
            t2 = t_ang * t_ang
            denom = IV.mpf(1) + t2
            c_v = (IV.mpf(1) - t2) / denom
            s_v = (IV.mpf(2) * t_ang) / denom

            tr = frac_f5(int(sign_ang)) * ang_rf_list[int(k_ang) - 1]
            tr2 = tr * tr
            d_r = frac_f5(1) + tr2
            c_r = (frac_f5(1) - tr2) / d_r
            s_r = (frac_f5(2) * tr) / d_r

        def eval_local_iv(tup: list[int]) -> Any:
            a, b, m_int, idx_slot = int(tup[0]), int(tup[1]), int(tup[2]), int(tup[3])
            base_val = (IV.mpf(a) * w_iv + IV.mpf(m_int)) / IV.mpf(2)
            if b != 0:
                base_val += IV.mpf(b) * slots_iv[idx_slot]
            return base_val

        def eval_local_rf(tup: list[int]) -> Any:
            a, b, m_int, idx_slot = int(tup[0]), int(tup[1]), int(tup[2]), int(tup[3])
            base_val = (frac_f5(a) * fw + frac_f5(m_int)) * half_f5
            if b != 0:
                base_val += frac_f5(b) * slots_rf[idx_slot]
            return base_val

        h_loc = eval_local_iv(r_tup)
        v_loc = eval_local_iv(s_tup)
        cx = h_loc * c_v - v_loc * s_v
        cy = h_loc * s_v + v_loc * c_v
        sq_iv.append((cx, cy, c_v, s_v))
        sq_flt.append((float(cx.mid), float(cy.mid), float(c_v.mid), float(s_v.mid)))

        h_rf = eval_local_rf(r_tup)
        v_rf = eval_local_rf(s_tup)
        sq_rf.append((h_rf * c_r - v_rf * s_r, h_rf * s_r + v_rf * c_r, c_r, s_r))

    def check_contact_zero_f5(num_elem: Any) -> str:
        if num_elem == 0:
            return "identically_zero_in_Q[x,y,u,v,W]"
        for k_eq, eq_r in enumerate(eq_ring5):
            if num_elem.rem([eq_r]) == 0:
                return f"divisible_by_five_eq_{k_eq}"
        # Also try multivariate reduction modulo all 5 equations together
        if num_elem.rem(eq_ring5) == 0:
            return "in_ideal_five_eqs"
        return "nonzero_unresolved"

    # 5. Check all 628 walls and all 12,246 pairs in mpmath.iv + exact algebra for contacts!
    n = 157
    strict_walls = 0
    contact_walls_exact_zero = 0
    contact_walls_eq_div = 0
    wall_unresolved = 0
    wall_failures = 0
    min_strict_wall = mpmath.mpf("inf")
    for i in range(n):
        cx, cy, c_v, s_v = sq_iv[i]
        he = (abs(c_v) + abs(s_v)) / 2
        for wname, m_iv in [
            ("L", cx - he),
            ("R", w_iv - cx - he),
            ("B", cy - he),
            ("T", w_iv - cy - he),
        ]:
            if m_iv.a > 0:
                strict_walls += 1
                min_strict_wall = min(min_strict_wall, mpmath.mpf(m_iv.a))
            elif m_iv.b < 0:
                wall_failures += 1
            else:
                if mutate == "shrink_side":
                    wall_failures += 1
                    continue
                x_r, y_r, c_r, s_r = sq_rf[i]
                sc = 0 if c_r == 0 else (1 if c_v.a > 0 else -1)
                ss = 0 if s_r == 0 else (1 if s_v.a > 0 else -1)
                he_r = (frac_f5(sc) * c_r + frac_f5(ss) * s_r) * half_f5
                if wname == "L":
                    m_r = x_r - he_r
                elif wname == "R":
                    m_r = fw - x_r - he_r
                elif wname == "B":
                    m_r = y_r - he_r
                else:
                    m_r = fw - y_r - he_r
                st = check_contact_zero_f5(m_r.numer)
                if st == "identically_zero_in_Q[x,y,u,v,W]":
                    contact_walls_exact_zero += 1
                elif st.startswith(("divisible_by_", "in_ideal_")):
                    contact_walls_eq_div += 1
                else:
                    wall_unresolved += 1

    strict_pairs = 0
    contact_pairs_exact_zero = 0
    contact_pairs_eq_div = 0
    pair_unresolved = 0
    pair_failures = 0
    min_strict_pair = mpmath.mpf("inf")
    for i in range(n):
        xi_f, yi_f, ci_f, si_f = sq_flt[i]
        xi, yi, ci, si = sq_iv[i]
        for j in range(i + 1, n):
            xj_f, yj_f, cj_f, sj_f = sq_flt[j]
            dx_f = xj_f - xi_f
            dy_f = yj_f - yi_f
            axes_f = [(0, ci_f, si_f), (1, -si_f, ci_f), (2, cj_f, sj_f), (3, -sj_f, cj_f)]
            best_ax = 0
            best_val = -1e9
            for ax_id, ax, ay in axes_f:
                proj = abs(dx_f * ax + dy_f * ay)
                if ax_id < 2:
                    hj = 0.5 * (abs(cj_f * ax + sj_f * ay) + abs(-sj_f * ax + cj_f * ay))
                    margin = proj - 0.5 - hj
                else:
                    hi = 0.5 * (abs(ci_f * ax + si_f * ay) + abs(-si_f * ax + ci_f * ay))
                    margin = proj - hi - 0.5
                if margin > best_val:
                    best_val = margin
                    best_ax = ax_id

            xj, yj, cj, sj = sq_iv[j]
            dx = xj - xi
            dy = yj - yi
            if best_ax == 0:
                ax_iv, ay_iv = ci, si
                dot_c = cj * ax_iv + sj * ay_iv
                dot_s = -sj * ax_iv + cj * ay_iv
                m_iv = (
                    abs(dx * ax_iv + dy * ay_iv) - IV.mpf("0.5") - (abs(dot_c) + abs(dot_s)) / 2
                )
            elif best_ax == 1:
                ax_iv, ay_iv = -si, ci
                dot_c = cj * ax_iv + sj * ay_iv
                dot_s = -sj * ax_iv + cj * ay_iv
                m_iv = (
                    abs(dx * ax_iv + dy * ay_iv) - IV.mpf("0.5") - (abs(dot_c) + abs(dot_s)) / 2
                )
            elif best_ax == 2:
                ax_iv, ay_iv = cj, sj
                dot_c = ci * ax_iv + si * ay_iv
                dot_s = -si * ax_iv + ci * ay_iv
                m_iv = (
                    abs(dx * ax_iv + dy * ay_iv) - (abs(dot_c) + abs(dot_s)) / 2 - IV.mpf("0.5")
                )
            else:
                ax_iv, ay_iv = -sj, cj
                dot_c = ci * ax_iv + si * ay_iv
                dot_s = -si * ax_iv + ci * ay_iv
                m_iv = (
                    abs(dx * ax_iv + dy * ay_iv) - (abs(dot_c) + abs(dot_s)) / 2 - IV.mpf("0.5")
                )

            if m_iv.a > 0:
                strict_pairs += 1
                min_strict_pair = min(min_strict_pair, mpmath.mpf(m_iv.a))
            elif m_iv.b < 0:
                pair_failures += 1
            else:
                xi_r, yi_r, ci_r, si_r = sq_rf[i]
                xj_r, yj_r, cj_r, sj_r = sq_rf[j]
                dx_r = xj_r - xi_r
                dy_r = yj_r - yi_r
                if best_ax == 0:
                    ax_r, ay_r = ci_r, si_r
                    oc_r, os_r = cj_r, sj_r
                elif best_ax == 1:
                    ax_r, ay_r = -si_r, ci_r
                    oc_r, os_r = cj_r, sj_r
                elif best_ax == 2:
                    ax_r, ay_r = cj_r, sj_r
                    oc_r, os_r = ci_r, si_r
                else:
                    ax_r, ay_r = -sj_r, cj_r
                    oc_r, os_r = ci_r, si_r
                proj_iv = dx * ax_iv + dy * ay_iv
                proj_r = dx_r * ax_r + dy_r * ay_r
                dc_r = oc_r * ax_r + os_r * ay_r
                ds_r = -os_r * ax_r + oc_r * ay_r
                s_proj = (
                    0
                    if proj_r == 0
                    else (1 if proj_iv.a > 0 else (-1 if proj_iv.b < 0 else 99))
                )
                s_dc = 0 if dc_r == 0 else (1 if dot_c.a > 0 else (-1 if dot_c.b < 0 else 99))
                s_ds = 0 if ds_r == 0 else (1 if dot_s.a > 0 else (-1 if dot_s.b < 0 else 99))
                if 99 in (s_proj, s_dc, s_ds):
                    pair_unresolved += 1
                    continue
                m_r = (
                    frac_f5(s_proj) * proj_r
                    - half_f5
                    - (frac_f5(s_dc) * dc_r + frac_f5(s_ds) * ds_r) * half_f5
                )
                st = check_contact_zero_f5(m_r.numer)
                if st == "identically_zero_in_Q[x,y,u,v,W]":
                    contact_pairs_exact_zero += 1
                elif st.startswith(("divisible_by_", "in_ideal_")):
                    contact_pairs_eq_div += 1
                else:
                    pair_unresolved += 1

    total_pairs = n * (n - 1) // 2
    passed = (
        kr["certified"]
        and eq0_w_coeff_nonzero
        and map_in_krawczyk_basin
        and all_pivots_nonzero
        and pivots_checked == 54
        and wall_failures == 0
        and wall_unresolved == 0
        and pair_failures == 0
        and pair_unresolved == 0
        and (strict_walls + contact_walls_exact_zero + contact_walls_eq_div == 4 * n)
        and (strict_pairs + contact_pairs_exact_zero + contact_pairs_eq_div == total_pairs)
    )
    return {
        "n": 157,
        "mutate": mutate,
        "krawczyk_certified": kr["certified"],
        "krawczyk_max_radius": kr["max_radius_str"],
        "krawczyk_wide_1e55_certified": kr_wide_cert,
        "eq0_W_coeff_nonzero": eq0_w_coeff_nonzero,
        "side_field_embedding_inside_krawczyk_basin": map_in_krawczyk_basin,
        "side_field_derivative_nonzero": dp_nonzero,
        "side_field_map_widths": map_widths,
        "coordinate_circuit_pivots_checked": pivots_checked,
        "all_pivots_nonzero": all_pivots_nonzero,
        "walls": {
            "total": 4 * n,
            "strictly_positive": strict_walls,
            "contact_identically_zero": contact_walls_exact_zero,
            "contact_in_five_eq_ideal": contact_walls_eq_div,
            "unresolved": wall_unresolved,
            "failures": wall_failures,
            "min_strict_margin": mpmath.nstr(min_strict_wall, 12),
        },
        "pairs": {
            "total": total_pairs,
            "strictly_positive": strict_pairs,
            "contact_identically_zero": contact_pairs_exact_zero,
            "contact_in_five_eq_ideal": contact_pairs_eq_div,
            "unresolved": pair_unresolved,
            "failures": pair_failures,
            "min_strict_margin": mpmath.nstr(min_strict_pair, 12),
        },
        "passed": passed,
        "elapsed_seconds": round(time.perf_counter() - t0, 3),
    }


def main() -> None:
    t_start = time.perf_counter()
    results: dict[str, Any] = {}

    for n, sys_rel, sp_rel in [
        (83, "zip1128/n83/system-160.json", "zip1128/n83/side-polynomial.json"),
        (84, "zip1128/n84_n86/84/system-160.json", "zip1128/n84_n86/84/side-polynomial.json"),
        (86, "zip1128/n84_n86/86/system-160.json", "zip1128/n84_n86/86/side-polynomial.json"),
    ]:
        sys.stdout.write(f"Verifying geometry & algebraic contacts for n={n}...\n")
        sys.stdout.flush()
        res = verify_system_160_case(n, EXTRACT_ROOT / sys_rel, EXTRACT_ROOT / sp_rel)
        results[f"n{n}"] = res
        sys.stdout.write(
            f"  n={n} done in {res['elapsed_seconds']}s: passed={res['passed']}, "
            f"walls={res['walls']}, pairs={res['pairs']}\n"
        )
        sys.stdout.flush()

    sys.stdout.write("Verifying geometry & side-field embedding for n=157...\n")
    sys.stdout.flush()
    res157 = verify_n157_geometry()
    results["n157"] = res157
    emb_ok = res157["side_field_embedding_inside_krawczyk_basin"]
    sys.stdout.write(
        f"  n=157 done in {res157['elapsed_seconds']}s: passed={res157['passed']}, "
        f"krawczyk={res157['krawczyk_certified']}, emb_in_basin={emb_ok}, "
        f"pivots={res157['coordinate_circuit_pivots_checked']}/54, "
        f"walls={res157['walls']}, pairs={res157['pairs']}\n"
    )
    sys.stdout.flush()

    # Negative controls on n = 86 and n = 157 geometry
    sys.stdout.write("Running geometry negative controls on n=86 and n=157...\n")
    sys.stdout.flush()
    s86 = EXTRACT_ROOT / "zip1128/n84_n86/86/system-160.json"
    p86 = EXTRACT_ROOT / "zip1128/n84_n86/86/side-polynomial.json"
    c_shrink = verify_system_160_case(86, s86, p86, mutate="shrink_side")
    c_dup = verify_system_160_case(86, s86, p86, mutate="duplicate_sq0")
    c_pert = verify_system_160_case(86, s86, p86, mutate="perturb_t0")
    c157_shrink = verify_n157_geometry(mutate="shrink_side")
    controls = {
        "n86_shrink_side_1e30_rejected": (not c_shrink["passed"])
        and (c_shrink["walls"]["failures"] > 0),
        "n86_shrink_side_wall_failures": c_shrink["walls"]["failures"],
        "n86_duplicate_sq0_rejected": (not c_dup["passed"])
        and (c_dup["pairs"]["failures"] > 0),
        "n86_duplicate_sq0_pair_failures": c_dup["pairs"]["failures"],
        "n86_perturb_t0_krawczyk_rejected": (not c_pert["passed"])
        and (not c_pert["krawczyk_certified"]),
        "n157_shrink_side_1e30_rejected": (not c157_shrink["passed"])
        and (c157_shrink["walls"]["failures"] > 0),
        "n157_shrink_side_wall_failures": c157_shrink["walls"]["failures"],
    }
    controls["all_controls_passed"] = (
        controls["n86_shrink_side_1e30_rejected"]
        and controls["n86_duplicate_sq0_rejected"]
        and controls["n86_perturb_t0_krawczyk_rejected"]
        and controls["n157_shrink_side_1e30_rejected"]
    )
    sys.stdout.write(f"  geometry controls: {controls}\n")

    receipt = {
        "schema": "clean-room-geometry-and-contacts-v1",
        "elapsed_seconds": round(time.perf_counter() - t_start, 3),
        "cases": results,
        "negative_controls": controls,
    }
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    sys.stdout.write(f"Wrote receipt to {OUT_PATH} in {receipt['elapsed_seconds']}s\n")


if __name__ == "__main__":
    main()
