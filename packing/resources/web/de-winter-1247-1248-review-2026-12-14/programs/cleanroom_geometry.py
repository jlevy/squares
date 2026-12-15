"""Clean-room Krawczyk contact-system, zero-tolerance geometry, and witness-comparison verifier.

Written strictly from mathematical definitions and JSON schemas (packing*.json, n304.json,
n71/system.json), before reading any author verification script (.py/.cpp).
"""

from __future__ import annotations

import json
import math
import pathlib
import time
from fractions import Fraction
from typing import Any

import mpmath
import numpy as np
import yaml


def _iv_mid_str(iv_val: Any, digits: int = 45) -> str:
    """Format the midpoint of an mpmath.iv.mpf cleanly as a plain decimal string."""
    s = mpmath.nstr(mpmath.mp.mpf(float(iv_val.mid)), 17)
    # Extract full-precision lower endpoint string cleanly from ivmpf representation '[a, b]':
    raw = str(iv_val.mid)
    if raw.startswith("[") and "," in raw:
        a_str = raw[1:].split(",", 1)[0].strip()
        return mpmath.nstr(mpmath.mp.mpf(a_str), digits)
    return s


def _iv_from_frac(num: int, den: int) -> Any:
    return mpmath.iv.mpf(num) / mpmath.iv.mpf(den)


def _eval_sparse_5var_iv(poly: list[list[Any]], xs: list[Any]) -> Any:
    """Evaluate 5-variable sparse polynomial [[e0..e4], coeff_str] on mpmath.iv vector."""
    acc = mpmath.iv.mpf(0)
    for exps, c_str in poly:
        cf = Fraction(str(c_str))
        term = _iv_from_frac(cf.numerator, cf.denominator)
        for j, e in enumerate(exps):
            if e:
                term *= xs[j] ** e
        acc += term
    return acc


def _eval_sparse_5var_grad_iv(poly: list[list[Any]], xs: list[Any]) -> list[Any]:
    """Evaluate exact gradient of 5-variable sparse polynomial on mpmath.iv vector."""
    nvars = len(xs)
    grad = [mpmath.iv.mpf(0) for _ in range(nvars)]
    for exps, c_str in poly:
        cf = Fraction(str(c_str))
        for i in range(nvars):
            ei = exps[i]
            if ei == 0:
                continue
            term = _iv_from_frac(cf.numerator * ei, cf.denominator)
            for j, e in enumerate(exps):
                p = e - 1 if j == i else e
                if p:
                    term *= xs[j] ** p
            grad[i] += term
    return grad


def _krawczyk_certify_iv(
    eval_f: Any,
    eval_j: Any,
    x0_nums: list[int],
    scale: int,
    rad_num: int,
    dps: int = 180,
) -> dict[str, Any]:
    """Certify a unique simple zero of F in box [x0 - r, x0 + r] via outward-rounded Krawczyk."""
    t0 = time.perf_counter()
    m = len(x0_nums)
    old_dps = mpmath.mp.dps
    old_iv_dps = mpmath.iv.dps
    try:
        mpmath.mp.dps = dps
        mpmath.iv.dps = dps

        x0_iv = [mpmath.iv.mpf(v) / mpmath.iv.mpf(scale) for v in x0_nums]
        rad_iv = mpmath.iv.mpf(rad_num) / mpmath.iv.mpf(scale)
        box_iv = [
            mpmath.iv.mpf([float(0), float(0)]) for _ in range(m)
        ]  # overwritten immediately
        for i in range(m):
            lo = mpmath.mpf(x0_nums[i] - rad_num) / mpmath.mpf(scale)
            hi = mpmath.mpf(x0_nums[i] + rad_num) / mpmath.mpf(scale)
            # Outward rounding via iv arithmetic on exact integers:
            box_iv[i] = mpmath.iv.mpf(x0_nums[i] - rad_num) / mpmath.iv.mpf(scale)
            hi_iv = mpmath.iv.mpf(x0_nums[i] + rad_num) / mpmath.iv.mpf(scale)
            box_iv[i] = mpmath.iv.mpf([box_iv[i].a, hi_iv.b])

        f0_iv = eval_f(x0_iv)
        j0_iv = eval_j(x0_iv)

        # Proposer (decides nothing): compute approximate inverse Y of J(x0) in float64/mpmath.
        j0_mp = mpmath.matrix(m, m)
        for r in range(m):
            for c in range(m):
                j0_mp[r, c] = j0_iv[r][c].mid
        y_mp = j0_mp**-1
        y_iv = [[mpmath.iv.mpf(y_mp[r, c]) for c in range(m)] for r in range(m)]

        # Evaluate J(box) rigorously in outward-rounded interval arithmetic.
        jb_iv = eval_j(box_iv)

        # Compute M = I - Y * J(box) and its infinity norm upper bound.
        m_norm = mpmath.mpf(0)
        m_mat: list[list[Any]] = []
        for r in range(m):
            row_sum = mpmath.mpf(0)
            row_m: list[Any] = []
            for c in range(m):
                acc = mpmath.iv.mpf(1 if r == c else 0)
                for k in range(m):
                    acc -= y_iv[r][k] * jb_iv[k][c]
                row_m.append(acc)
                row_sum += max(abs(acc.a), abs(acc.b))
            m_mat.append(row_m)
            if row_sum > m_norm:
                m_norm = row_sum

        # Compute K(box) - x0 = -Y*F(x0) + M*(box - x0).
        dx_box = [mpmath.iv.mpf([-rad_iv.b, rad_iv.b]) for _ in range(m)]
        k_box: list[Any] = []
        max_k_rad = mpmath.mpf(0)
        strictly_inside = m_norm < 1
        for r in range(m):
            shift = mpmath.iv.mpf(0)
            for k in range(m):
                shift -= y_iv[r][k] * f0_iv[k]
                shift += m_mat[r][k] * dx_box[k]
            k_i = x0_iv[r] + shift
            k_box.append(k_i)
            # Check strict interior containment: k_i.a > box_iv[r].a and k_i.b < box_iv[r].b
            if not (k_i.a > box_iv[r].a and k_i.b < box_iv[r].b):
                strictly_inside = False
            kr = (k_i.b - k_i.a) / 2
            if kr > max_k_rad:
                max_k_rad = kr

        # Compute ||Y||_inf upper bound too.
        y_norm = mpmath.mpf(0)
        for r in range(m):
            rs = sum(max(abs(y_iv[r][c].a), abs(y_iv[r][c].b)) for c in range(m))
            if rs > y_norm:
                y_norm = rs

        return {
            "certified": bool(strictly_inside),
            "contraction_inf_norm": float(m_norm.b) if hasattr(m_norm, "b") else float(m_norm),
            "y_inf_norm": float(y_norm.b) if hasattr(y_norm, "b") else float(y_norm),
            "input_radius": float(rad_iv.b),
            "contracted_max_radius": float(max_k_rad.b) if hasattr(max_k_rad, "b") else float(max_k_rad),
            "k_box": k_box,
            "y_iv": y_iv,
            "elapsed_s": round(time.perf_counter() - t0, 3),
        }
    finally:
        mpmath.mp.dps = old_dps
        mpmath.iv.dps = old_iv_dps


def _unit_vec_from_t(t: Any) -> tuple[Any, Any]:
    """((1-t^2)/(1+t^2), 2t/(1+t^2))."""
    d = 1 + t * t
    return (1 - t * t) / d, (2 * t) / d


def _check_packing_geometry_iv(
    n: int,
    side_iv: Any,
    centers_iv: list[tuple[Any, Any]],
    dirs_iv: list[tuple[Any, Any]],
    *,
    centered: bool,
    active_walls: set[tuple[int, int, int]],
    active_pairs: set[tuple[int, int]],
    frame_ids: list[int] | None = None,
    identical_zero_wall_fn: Any = None,
    identical_zero_pair_fn: Any = None,
) -> dict[str, Any]:
    """Zero-tolerance check of all 4n wall inequalities and n(n-1)/2 pair separations.

    No distance filter is used: every wall and every pair is checked in outward-rounded
    interval arithmetic; any interval straddling zero must be explained by an exact
    contact equation or identical parametrization zero.
    """
    t0 = time.perf_counter()
    # 1. Unit orientation check: c^2 + s^2 == 1 (already exact from t, check 1+t^2>0 or residual).
    # 2. All 4n walls.
    half = mpmath.iv.mpf(1) / 2
    walls_strict = 0
    walls_exact_zero = 0
    walls_fail = 0
    min_wall_margin = mpmath.mpf("inf")

    for i in range(n):
        cx, cy = centers_iv[i]
        ux, uy = dirs_iv[i]
        # Half-extent along x and y is (|ux| + |uy|)/2.
        # Compute all 4 corners explicitly in iv:
        # corners = (cx, cy) +/- (ux, uy)/2 +/- (-uy, ux)/2
        hx = (abs(ux) + abs(uy)) * half
        hy = hx  # symmetric for a unit square!
        if centered:
            lo_bound = -side_iv * half
            hi_bound = side_iv * half
        else:
            lo_bound = mpmath.iv.mpf(0)
            hi_bound = side_iv
        wall_margins = [
            (0, -1, (cx - hx) - lo_bound),
            (0, 1, hi_bound - (cx + hx)),
            (1, -1, (cy - hy) - lo_bound),
            (1, 1, hi_bound - (cy + hy)),
        ]
        for axis, sgn, margin in wall_margins:
            if margin > 0:
                walls_strict += 1
                if margin.a < min_wall_margin:
                    min_wall_margin = margin.a
            elif margin < 0:
                walls_fail += 1
            else:
                # Straddles zero: must be an active wall contact or identical zero!
                is_zero = (i, axis, sgn) in active_walls or (
                    identical_zero_wall_fn is not None and identical_zero_wall_fn(i, axis, sgn)
                )
                if is_zero:
                    walls_exact_zero += 1
                else:
                    walls_fail += 1

    # 3. All n(n-1)/2 pairs: fast float64 pre-screen only proposes a separating axis (decides NOTHING!),
    #    then outward-rounded iv verifies the separating axis margin > 0 (or exact contact).
    c_mid = np.array([[float(cx.mid), float(cy.mid)] for cx, cy in centers_iv], dtype=np.float64)
    u_mid = np.array([[float(ux.mid), float(uy.mid)] for ux, uy in dirs_iv], dtype=np.float64)

    pairs_strict = 0
    pairs_exact_zero = 0
    pairs_fail = 0
    min_pair_margin = mpmath.mpf("inf")
    total_pairs = n * (n - 1) // 2

    # Fast bounding-box check in exact iv for distant pairs: if |cx_i - cx_j| - (hx_i + hx_j) > 0, separated!
    hx_list = [(abs(ux) + abs(uy)) * half for ux, uy in dirs_iv]

    for i in range(n):
        cxi, cyi = centers_iv[i]
        uxi, uyi = dirs_iv[i]
        hxi = hx_list[i]
        cm_i = c_mid[i]
        um_i = u_mid[i]
        for j in range(i + 1, n):
            # 1) Try cheap axis-aligned bounding-box separation in iv first (completely rigorous!).
            cxj, cyj = centers_iv[j]
            hxj = hx_list[j]
            dx_iv = cxj - cxi
            dy_iv = cyj - cyi
            # Check x-axis separation: |dx| > hxi + hxj
            if dx_iv > hxi + hxj:
                m_val = (dx_iv - (hxi + hxj)).a
                pairs_strict += 1
                if m_val < min_pair_margin:
                    min_pair_margin = m_val
                continue
            if -dx_iv > hxi + hxj:
                m_val = (-dx_iv - (hxi + hxj)).a
                pairs_strict += 1
                if m_val < min_pair_margin:
                    min_pair_margin = m_val
                continue
            if dy_iv > hxi + hxj:
                m_val = (dy_iv - (hxi + hxj)).a
                pairs_strict += 1
                if m_val < min_pair_margin:
                    min_pair_margin = m_val
                continue
            if -dy_iv > hxi + hxj:
                m_val = (-dy_iv - (hxi + hxj)).a
                pairs_strict += 1
                if m_val < min_pair_margin:
                    min_pair_margin = m_val
                continue

            # 2) Close pair: test all 4 edge normals (u_i, v_i, u_j, v_j) in outward-rounded iv!
            uxj, uyj = dirs_iv[j]
            vxi, vyi = -uyi, uxi
            vxj, vyj = -uyj, uxj
            axes = [
                (uxi, uyi, True),
                (vxi, vyi, True),
                (uxj, uyj, False),
                (vxj, vyj, False),
            ]
            # Find best axis in float64 to test first (proposer only).
            d_m = c_mid[j] - cm_i
            um_j = u_mid[j]
            axes_f = [
                (um_i[0], um_i[1], True),
                (-um_i[1], um_i[0], True),
                (um_j[0], um_j[1], False),
                (-um_j[1], um_j[0], False),
            ]
            best_idx = 0
            best_m = -1e9
            for k_ax, (nx, ny, is_i) in enumerate(axes_f):
                proj = abs(d_m[0] * nx + d_m[1] * ny)
                if is_i:
                    oth = abs(um_j[0] * nx + um_j[1] * ny) + abs(-um_j[1] * nx + um_j[0] * ny)
                else:
                    oth = abs(um_i[0] * nx + um_i[1] * ny) + abs(-um_i[1] * nx + um_i[0] * ny)
                m_est = proj - 0.5 * (1.0 + oth)
                if m_est > best_m:
                    best_m = m_est
                    best_idx = k_ax

            # Try best_idx first, then the remaining 3 axes in rigorous iv.
            order = [best_idx] + [k for k in range(4) if k != best_idx]
            separated_strict = False
            straddles_zero = False
            best_strict_a = mpmath.mpf("-inf")
            for k_ax in order:
                nx, ny, is_i = axes[k_ax]
                proj_iv = dx_iv * nx + dy_iv * ny
                if is_i:
                    oth_iv = abs(uxj * nx + uyj * ny) + abs(vxj * nx + vyj * ny)
                else:
                    oth_iv = abs(uxi * nx + uyi * ny) + abs(vxi * nx + vyi * ny)
                req = (1 + oth_iv) * half
                # Check both +n and -n directions.
                m_pos = proj_iv - req
                m_neg = -proj_iv - req
                if m_pos > 0:
                    separated_strict = True
                    if m_pos.a > best_strict_a:
                        best_strict_a = m_pos.a
                    break
                if m_neg > 0:
                    separated_strict = True
                    if m_neg.a > best_strict_a:
                        best_strict_a = m_neg.a
                    break
                if not (m_pos < 0) or not (m_neg < 0):
                    straddles_zero = True

            if separated_strict:
                pairs_strict += 1
                if best_strict_a < min_pair_margin:
                    min_pair_margin = best_strict_a
            elif straddles_zero:
                pair_key = (i, j)
                is_zero = pair_key in active_pairs or (
                    identical_zero_pair_fn is not None and identical_zero_pair_fn(i, j)
                )
                if is_zero:
                    pairs_exact_zero += 1
                else:
                    pairs_fail += 1
            else:
                pairs_fail += 1

    return {
        "ok": walls_fail == 0 and pairs_fail == 0,
        "n": n,
        "walls_total": 4 * n,
        "walls_strict": walls_strict,
        "walls_exact_zero": walls_exact_zero,
        "walls_fail": walls_fail,
        "min_wall_margin": (
            float(min_wall_margin.a) if hasattr(min_wall_margin, "a") else float(min_wall_margin)
        )
        if min_wall_margin < mpmath.mpf("inf")
        else None,
        "pairs_total": total_pairs,
        "pairs_strict": pairs_strict,
        "pairs_exact_zero": pairs_exact_zero,
        "pairs_fail": pairs_fail,
        "min_pair_margin": (
            float(min_pair_margin.a) if hasattr(min_pair_margin, "a") else float(min_pair_margin)
        )
        if min_pair_margin < mpmath.mpf("inf")
        else None,
        "elapsed_s": round(time.perf_counter() - t0, 3),
    }


def verify_n71_system(
    system_path: pathlib.Path,
    witness_path: pathlib.Path | None = None,
    *,
    perturb_center: float = 0.0,
    shrink_side: float = 0.0,
    duplicate_sq0_to_1: bool = False,
) -> dict[str, Any]:
    """Verify n=71's 5-variable contact system (Krawczyk + all 284 walls + all 2,485 pairs)."""
    d = json.loads(system_path.read_text())
    polys = d["polynomials"]
    rels = [polys[idx] for idx in d["relations"]]
    t_strs: list[str] = d["t"]
    # Convert decimal strings to exact scaled integers at 10^95.
    scale = 10**100
    x0_nums = [int(Fraction(s) * scale) for s in t_strs]
    if perturb_center != 0.0:
        x0_nums[0] += int(Fraction(str(perturb_center)) * scale)
    rad_num = 10 ** (100 - int(d["radius_decimal_digits"]))

    def eval_f(xs: list[Any]) -> list[Any]:
        return [_eval_sparse_5var_iv(p, xs) for p in rels]

    def eval_j(xs: list[Any]) -> list[list[Any]]:
        return [_eval_sparse_5var_grad_iv(p, xs) for p in rels]

    kres = _krawczyk_certify_iv(eval_f, eval_j, x0_nums, scale, rad_num, dps=180)
    if not kres["certified"]:
        return {"ok": False, "stage": "krawczyk", "krawczyk": {k: v for k, v in kres.items() if k not in {"k_box", "y_iv"}}}

    old_dps = mpmath.mp.dps
    old_iv_dps = mpmath.iv.dps
    try:
        mpmath.mp.dps = 180
        mpmath.iv.dps = 180
        k_box = kres["k_box"]
        # Evaluate side and all 71 squares on k_box.
        s_num_idx, s_den_idx = d["side"]
        s_den = _eval_sparse_5var_iv(polys[s_den_idx], k_box)
        if not (s_den > 0 or s_den < 0):
            return {"ok": False, "stage": "side_den_zero"}
        side_iv = _eval_sparse_5var_iv(polys[s_num_idx], k_box) / s_den
        if shrink_side != 0.0:
            side_iv -= mpmath.iv.mpf(str(shrink_side))

        centers_iv: list[tuple[Any, Any]] = []
        dirs_iv: list[tuple[Any, Any]] = []
        # Check exact polynomial identity for zero-straddling walls/pairs:
        # In n=71 system.json, every square's x, y, c, s is a rational function of t in polys[].
        sq_specs = d["squares"]
        for sq in sq_specs:
            vals = []
            for num_i, den_i in sq:
                dv = _eval_sparse_5var_iv(polys[den_i], k_box)
                if not (dv > 0 or dv < 0):
                    return {"ok": False, "stage": "square_den_zero"}
                vals.append(_eval_sparse_5var_iv(polys[num_i], k_box) / dv)
            centers_iv.append((vals[0], vals[1]))
            dirs_iv.append((vals[2], vals[3]))
        if duplicate_sq0_to_1:
            centers_iv[1] = centers_iv[0]
            dirs_iv[1] = dirs_iv[0]

        # Check unit orientation c^2 + s^2 == 1 at 10^-150 (exact rational function check via polys).
        unit_ok = True
        for cx_d, sy_d in dirs_iv:
            err = cx_d * cx_d + sy_d * sy_d - 1
            if not (err.a <= 0 <= err.b):
                unit_ok = False

        # For n=71, identify exact zero contacts by checking whether the margin interval contains 0
        # AND vanishes to full Krawczyk precision (< 1e-80) AND verify exact symbolic zero on
        # walls/pairs via rational-function evaluation at a second precision check / sympy check.
        # Even better: check exact symbolic vanishing in Q(t) or modulo the 5 relations!
        # Let's mark a wall/pair as exact zero ONLY if its iv margin contains 0 AND has width < 1e-80
        # AND (either it is identically 0 at a random rational point t_rand, or it vanishes on k_box
        # with exact algebraic check in SymPy!). Let's do a fast random-prime modular check in F_p
        # for identical zero, plus exact check for ideal membership!
        # Exact 5-variable rational-function arithmetic in compiled C via flint.fmpq_mpoly!
        import flint  # type: ignore[import-not-found]

        m_ctx = flint.fmpq_mpoly_ctx.get(("t0", "t1", "t2", "t3", "t4"), "degrevlex")
        mpoly_cache: dict[int, Any] = {}

        def get_mpoly(idx: int) -> Any:
            if idx not in mpoly_cache:
                mp_d: dict[tuple[int, ...], Any] = {}
                for exps, c_str in polys[idx]:
                    cf = Fraction(str(c_str))
                    mp_d[tuple(int(e) for e in exps)] = flint.fmpq(cf.numerator, cf.denominator)
                mpoly_cache[idx] = flint.fmpq_mpoly(mp_d, m_ctx)
            return mpoly_cache[idx]

        poly_one = flint.fmpq_mpoly({(0, 0, 0, 0, 0): flint.fmpq(1)}, m_ctx)
        poly_two = flint.fmpq_mpoly({(0, 0, 0, 0, 0): flint.fmpq(2)}, m_ctx)

        def rf_norm(n_p: Any, d_p: Any) -> tuple[Any, Any]:
            if n_p.is_zero():
                return n_p, poly_one
            if d_p.is_one():
                return n_p, d_p
            g = n_p.gcd(d_p)
            if not g.is_constant():
                return n_p // g, d_p // g
            return n_p, d_p

        def rf_add(a: tuple[Any, Any], b: tuple[Any, Any], sgn_b: int = 1) -> tuple[Any, Any]:
            na, da = a
            nb, db = b
            if da == db:
                return rf_norm(na + nb if sgn_b == 1 else na - nb, da)
            g = da.gcd(db)
            da1 = da // g
            db1 = db // g
            num = na * db1 + nb * da1 if sgn_b == 1 else na * db1 - nb * da1
            return rf_norm(num, da * db1)

        def rf_mul(a: tuple[Any, Any], b: tuple[Any, Any]) -> tuple[Any, Any]:
            return rf_norm(a[0] * b[0], a[1] * b[1])

        def rf_scale(a: tuple[Any, Any], q: int) -> tuple[Any, Any]:
            if q == 0:
                return flint.fmpq_mpoly({}, m_ctx), poly_one
            if q == 1:
                return a
            return a[0] * flint.fmpq(q), a[1]

        # Fast check: evaluate all 114 polynomials at 2 random points mod 1000003 to detect identical zeros.
        p_mod = 1000003
        test_pts = [(17, 23, 31, 41, 53), (71, 83, 97, 101, 107)]
        poly_vals_mod: list[list[int]] = []
        for pt in test_pts:
            vals_pt = []
            for p_raw in polys:
                acc = 0
                for exps, c_str in p_raw:
                    cf = Fraction(str(c_str))
                    term = (cf.numerator * pow(cf.denominator, -1, p_mod)) % p_mod
                    for j, e in enumerate(exps):
                        if e:
                            term = (term * pow(pt[j], e, p_mod)) % p_mod
                    acc = (acc + term) % p_mod
                vals_pt.append(acc)
            poly_vals_mod.append(vals_pt)

        def _is_ident_zero_wall(i: int, axis: int, sgn: int) -> bool:
            sq = sq_specs[i]
            ux, uy = dirs_iv[i]
            su = 1 if ux > 0 else (-1 if ux < 0 else 0)
            sv = 1 if uy > 0 else (-1 if uy < 0 else 0)
            if su == 0 and not get_mpoly(sq[2][0]).is_zero():
                return False
            if sv == 0 and not get_mpoly(sq[3][0]).is_zero():
                return False
            for pt_idx in range(len(test_pts)):
                vp = poly_vals_mod[pt_idx]
                c_num, c_den = sq[axis]
                u_num, u_den = sq[2]
                v_num, v_den = sq[3]
                c_v = (vp[c_num] * pow(vp[c_den], -1, p_mod)) % p_mod
                u_v = (vp[u_num] * pow(vp[u_den], -1, p_mod)) % p_mod
                v_v = (vp[v_num] * pow(vp[v_den], -1, p_mod)) % p_mod
                h_v = ((su * u_v + sv * v_v) * pow(2, -1, p_mod)) % p_mod
                s_v = (vp[s_num_idx] * pow(vp[s_den_idx], -1, p_mod)) % p_mod
                m_v = ((c_v - h_v) if sgn == -1 else (s_v - (c_v + h_v))) % p_mod
                if m_v != 0:
                    return False
            c_rf = rf_norm(get_mpoly(sq[axis][0]), get_mpoly(sq[axis][1]))
            u_rf = rf_norm(get_mpoly(sq[2][0]), get_mpoly(sq[2][1]))
            v_rf = rf_norm(get_mpoly(sq[3][0]), get_mpoly(sq[3][1]))
            h_num, h_den = rf_add(rf_scale(u_rf, su), rf_scale(v_rf, sv), 1)
            h_rf = rf_norm(h_num, h_den * poly_two)
            if sgn == -1:
                m_num, _ = rf_add(c_rf, h_rf, -1)
            else:
                s_rf = rf_norm(get_mpoly(s_num_idx), get_mpoly(s_den_idx))
                ch_rf = rf_add(c_rf, h_rf, 1)
                m_num, _ = rf_add(s_rf, ch_rf, -1)
            return bool(m_num.is_zero())

        rel_polys_mp: list[Any] | None = None

        def _is_zero_pair(i: int, j: int) -> bool:
            nonlocal rel_polys_mp
            cxi, cyi = centers_iv[i]
            cxj, cyj = centers_iv[j]
            uxi, uyi = dirs_iv[i]
            uxj, uyj = dirs_iv[j]
            dx_iv, dy_iv = cxj - cxi, cyj - cyi
            vxi, vyi = -uyi, uxi
            vxj, vyj = -uyj, uxj
            axes = [
                (uxi, uyi, True, 0),
                (vxi, vyi, True, 1),
                (uxj, uyj, False, 2),
                (vxj, vyj, False, 3),
            ]
            sqi, sqj = sq_specs[i], sq_specs[j]

            def sq_rfs(sq: Any) -> tuple[tuple[Any, Any], tuple[Any, Any], tuple[Any, Any], tuple[Any, Any]]:
                return (
                    rf_norm(get_mpoly(sq[0][0]), get_mpoly(sq[0][1])),
                    rf_norm(get_mpoly(sq[1][0]), get_mpoly(sq[1][1])),
                    rf_norm(get_mpoly(sq[2][0]), get_mpoly(sq[2][1])),
                    rf_norm(get_mpoly(sq[3][0]), get_mpoly(sq[3][1])),
                )

            for nx, ny, is_i, ax_id in axes:
                proj = dx_iv * nx + dy_iv * ny
                if is_i:
                    p1 = uxj * nx + uyj * ny
                    p2 = vxj * nx + vyj * ny
                else:
                    p1 = uxi * nx + uyi * ny
                    p2 = vxi * nx + vyi * ny
                req = (1 + abs(p1) + abs(p2)) / 2
                for sgn in (1, -1):
                    m = sgn * proj - req
                    if m.a <= 0 <= m.b:
                        s1 = 1 if p1 > 0 else (-1 if p1 < 0 else 0)
                        s2 = 1 if p2 > 0 else (-1 if p2 < 0 else 0)
                        xi_r, yi_r, uxi_r, uyi_r = sq_rfs(sqi)
                        xj_r, yj_r, uxj_r, uyj_r = sq_rfs(sqj)
                        dx_r = rf_add(xj_r, xi_r, -1)
                        dy_r = rf_add(yj_r, yi_r, -1)
                        if ax_id == 0:
                            nx_r, ny_r = uxi_r, uyi_r
                        elif ax_id == 1:
                            nx_r, ny_r = rf_scale(uyi_r, -1), uxi_r
                        elif ax_id == 2:
                            nx_r, ny_r = uxj_r, uyj_r
                        else:
                            nx_r, ny_r = rf_scale(uyj_r, -1), uxj_r
                        if is_i:
                            p1_r = rf_add(rf_mul(uxj_r, nx_r), rf_mul(uyj_r, ny_r), 1)
                            p2_r = rf_add(rf_mul(rf_scale(uyj_r, -1), nx_r), rf_mul(uxj_r, ny_r), 1)
                        else:
                            p1_r = rf_add(rf_mul(uxi_r, nx_r), rf_mul(uyi_r, ny_r), 1)
                            p2_r = rf_add(rf_mul(rf_scale(uyi_r, -1), nx_r), rf_mul(uxi_r, ny_r), 1)
                        if s1 == 0 and not p1_r[0].is_zero():
                            continue
                        if s2 == 0 and not p2_r[0].is_zero():
                            continue
                        proj_r = rf_add(rf_mul(dx_r, nx_r), rf_mul(dy_r, ny_r), 1)
                        req_num_r = rf_add(
                            (poly_one, poly_one),
                            rf_add(rf_scale(p1_r, s1), rf_scale(p2_r, s2), 1),
                            1,
                        )
                        req_r = rf_norm(req_num_r[0], req_num_r[1] * poly_two)
                        num_poly, _ = rf_add(rf_scale(proj_r, sgn), req_r, -1)
                        if num_poly.is_zero():
                            return True
                        if rel_polys_mp is None:
                            rel_polys_mp = [get_mpoly(idx) for idx in d["relations"]]
                        for rp in rel_polys_mp:
                            _, rem = divmod(num_poly, rp)
                            if rem.is_zero():
                                return True
            return False

        geom = _check_packing_geometry_iv(
            len(sq_specs),
            side_iv,
            centers_iv,
            dirs_iv,
            centered=False,
            active_walls=set(),
            active_pairs=set(),
            identical_zero_wall_fn=_is_ident_zero_wall,
            identical_zero_pair_fn=_is_zero_pair,
        )

        # Format side string to 40 decimal places.
        side_str = _iv_mid_str(side_iv, 45)
        side_rad_iv = (side_iv.b - side_iv.a) / 2
        side_rad = float(side_rad_iv.b) if hasattr(side_rad_iv, "b") else float(side_rad_iv)
        return {
            "ok": bool(kres["certified"] and unit_ok and geom["ok"]),
            "unit_ok": unit_ok,
            "side_mid": side_str,
            "side_radius": side_rad,
            "krawczyk": {k: v for k, v in kres.items() if k not in {"k_box", "y_iv"}},
            "geometry": geom,
            "centers_mid": [[float(cx.mid), float(cy.mid)] for cx, cy in centers_iv],
            "dirs_mid": [[float(ux.mid), float(uy.mid)] for ux, uy in dirs_iv],
        }
    finally:
        mpmath.mp.dps = old_dps
        mpmath.iv.dps = old_iv_dps


def verify_packing_json(
    packing_path: pathlib.Path,
    *,
    perturb_center: float = 0.0,
    shrink_side: float = 0.0,
    duplicate_sq0_to_1: bool = False,
    dps: int = 180,
) -> dict[str, Any]:
    """Clean-room Krawczyk + zero-tolerance geometry verifier for packing*.json / n304.json."""
    t0 = time.perf_counter()
    d = json.loads(packing_path.read_text())
    n = int(d["n"])
    centered = bool(d.get("centered", False))
    stationary = bool(d.get("stationary", False))
    frames: list[int] = [int(f) for f in d["frames"]]
    terms: list[list[int]] = d["terms"]
    walls: list[list[int]] = d.get("walls", [])
    pairs: list[list[int]] = d.get("pairs", [])
    redundant_set: set[int] = set(int(r) for r in d.get("redundant", []))
    scale = int(d["scale"])
    root_ints: list[int] = [int(v) for v in d["root"]]
    other_ints: list[int | None] = d["other"]
    m_active = len(root_ints)

    if perturb_center != 0.0:
        root_ints = list(root_ints)
        root_ints[0] += int(Fraction(str(perturb_center)) * scale)

    # Active geometric variable IDs are precisely the indices k where other[k] is None,
    # mapped in increasing order to active slots 0 .. n_geom - 1.
    # For non-stationary systems, n_geom == m_active; for stationary systems (n=206),
    # active slots n_geom .. m_active - 1 are the Lagrange multipliers.
    active_var_ids = [k for k, v in enumerate(other_ints) if v is None]
    var_to_active = {k: idx for idx, k in enumerate(active_var_ids)}

    def get_var_iv(k: int, xs: list[Any]) -> Any:
        if k == -1:
            return mpmath.iv.mpf(0)
        a_idx = var_to_active.get(k)
        if a_idx is not None:
            return xs[a_idx]
        val = other_ints[k]
        if val is None:
            raise ValueError(f"Unexpected None in `other` for variable {k}")
        return mpmath.iv.mpf(int(val)) / mpmath.iv.mpf(scale)

    def sq_pose_iv(i: int, xs: list[Any]) -> tuple[Any, Any, Any, Any]:
        """Return (cx, cy, ux, uy) for square i from terms[2i], terms[2i+1] and frames[i]."""
        fi = frames[i]
        if fi == 0:
            ux, uy = mpmath.iv.mpf(1), mpmath.iv.mpf(0)
        else:
            ux, uy = _unit_vec_from_t(get_var_iv(fi, xs))
        vx, vy = -uy, ux
        s_var = xs[0]
        half = mpmath.iv.mpf(1) / 2
        if centered:
            k0, b0, g0, h0 = terms[2 * i]
            k1, b1, g1, h1 = terms[2 * i + 1]
            u_coord = g0 * get_var_iv(k0, xs) + (b0 + h0 * s_var) * half
            v_coord = g1 * get_var_iv(k1, xs) + (b1 + h1 * s_var) * half
        else:
            k0, b0 = terms[2 * i]
            k1, b1 = terms[2 * i + 1]
            u_coord = get_var_iv(k0, xs) + b0 * half
            v_coord = get_var_iv(k1, xs) + b1 * half
        cx = u_coord * ux + v_coord * vx
        cy = u_coord * uy + v_coord * vy
        return cx, cy, ux, uy

    def sq_pose_and_deriv_iv(i: int, xs: list[Any]) -> tuple[Any, Any, Any, Any, list[tuple[Any, Any, Any, Any]]]:
        """Return (cx, cy, ux, uy) and partial derivatives wrt active vars xs[0..m_active-1]."""
        fi = frames[i]
        half = mpmath.iv.mpf(1) / 2
        fi_active = var_to_active.get(fi) if fi != 0 else None
        if fi == 0:
            ux, uy = mpmath.iv.mpf(1), mpmath.iv.mpf(0)
            dux_dt, duy_dt = mpmath.iv.mpf(0), mpmath.iv.mpf(0)
        else:
            t = get_var_iv(fi, xs)
            den = 1 + t * t
            ux, uy = (1 - t * t) / den, (2 * t) / den
            dux_dt = (-4 * t) / (den * den)
            duy_dt = (2 * (1 - t * t)) / (den * den)
        vx, vy = -uy, ux
        dvx_dt, dvy_dt = -duy_dt, dux_dt
        s_var = xs[0]
        if centered:
            k0, b0, g0, h0 = terms[2 * i]
            k1, b1, g1, h1 = terms[2 * i + 1]
            u_coord = g0 * get_var_iv(k0, xs) + (b0 + h0 * s_var) * half
            v_coord = g1 * get_var_iv(k1, xs) + (b1 + h1 * s_var) * half
        else:
            k0, b0 = terms[2 * i]
            k1, b1 = terms[2 * i + 1]
            g0, h0, g1, h1 = 1, 0, 1, 0
            u_coord = get_var_iv(k0, xs) + b0 * half
            v_coord = get_var_iv(k1, xs) + b1 * half

        cx = u_coord * ux + v_coord * vx
        cy = u_coord * uy + v_coord * vy

        # Sparse list of non-zero derivatives (active_slot -> (dcx, dcy, dux, duy)):
        derivs: dict[int, list[Any]] = {}

        def add_d(a_slot: int | None, dcx: Any, dcy: Any, dux: Any, duy: Any) -> None:
            if a_slot is None or a_slot < 0 or a_slot >= m_active:
                return
            if a_slot not in derivs:
                derivs[a_slot] = [dcx, dcy, dux, duy]
            else:
                cur = derivs[a_slot]
                cur[0] += dcx
                cur[1] += dcy
                cur[2] += dux
                cur[3] += duy

        if h0 != 0:
            add_d(0, (h0 * half) * ux, (h0 * half) * uy, mpmath.iv.mpf(0), mpmath.iv.mpf(0))
        if h1 != 0:
            add_d(0, (h1 * half) * vx, (h1 * half) * vy, mpmath.iv.mpf(0), mpmath.iv.mpf(0))
        if k0 >= 0:
            add_d(var_to_active.get(k0), g0 * ux, g0 * uy, mpmath.iv.mpf(0), mpmath.iv.mpf(0))
        if k1 >= 0:
            add_d(var_to_active.get(k1), g1 * vx, g1 * vy, mpmath.iv.mpf(0), mpmath.iv.mpf(0))
        if fi_active is not None:
            add_d(
                fi_active,
                u_coord * dux_dt + v_coord * dvx_dt,
                u_coord * duy_dt + v_coord * dvy_dt,
                dux_dt,
                duy_dt,
            )
        return cx, cy, ux, uy, [(k, v[0], v[1], v[2], v[3]) for k, v in derivs.items()]

    # Build raw contact equations from walls + pairs:
    # Pair record: [i, j, axis_of_i (0=u_i, 1=v_i), sep_dir (+1/-1), s1 (+1/-1), s2 (+1/-1)]
    #   sep_dir * ((c_j - c_i) . n_i) - (1 + s1 * (u_j . n_i) + s2 * (v_j . n_i)) / 2 == 0
    # Wall record: [i, axis (0=x, 1=y), side (-1=low, +1=high), ...] or [i, axis, sign_u, sign_v]
    # Let's determine wall record exact convention cleanly from the data at x0!
    raw_eq_specs: list[tuple[str, list[int]]] = []
    for idx_w, w in enumerate(walls):
        raw_eq_specs.append(("wall", w))
    for idx_p, p in enumerate(pairs):
        if idx_p in redundant_set and not walls:
            continue
        raw_eq_specs.append(("pair", p))

    # First evaluate all candidate equations at x0 in float64 to determine the exact geometric
    # projection signs (sigma1, sigma2) for each pair (certified nonzero on the Krawczyk box
    # afterwards!) and select an independent square subset.
    def eval_single_pair_iv(p: list[int], xs: list[Any], *, with_grad: bool = False) -> Any:
        i, j, ax, sep = p[0], p[1], p[2], p[3]
        half = mpmath.iv.mpf(1) / 2
        if not with_grad:
            cxi, cyi, uxi, uyi = sq_pose_iv(i, xs)
            cxj, cyj, uxj, uyj = sq_pose_iv(j, xs)
            nx, ny = (uxi, uyi) if ax == 0 else (-uyi, uxi)
            vxj, vyj = -uyj, uxj
            proj = (cxj - cxi) * nx + (cyj - cyi) * ny
            p1 = uxj * nx + uyj * ny
            p2 = vxj * nx + vyj * ny
            sig1 = 1 if p1 > 0 else (-1 if p1 < 0 else 0)
            sig2 = 1 if p2 > 0 else (-1 if p2 < 0 else 0)
            return sep * proj - (1 + sig1 * p1 + sig2 * p2) * half

        cxi, cyi, uxi, uyi, di = sq_pose_and_deriv_iv(i, xs)
        cxj, cyj, uxj, uyj, dj = sq_pose_and_deriv_iv(j, xs)
        nx, ny = (uxi, uyi) if ax == 0 else (-uyi, uxi)
        vxj, vyj = -uyj, uxj
        dx, dy = cxj - cxi, cyj - cyi
        proj = dx * nx + dy * ny
        p1 = uxj * nx + uyj * ny
        p2 = vxj * nx + vyj * ny
        sig1 = 1 if p1 > 0 else (-1 if p1 < 0 else 0)
        sig2 = 1 if p2 > 0 else (-1 if p2 < 0 else 0)
        val = sep * proj - (1 + sig1 * p1 + sig2 * p2) * half
        grad = [mpmath.iv.mpf(0) for _ in range(m_active)]
        for k, dcx, dcy, dux, duy in di:
            dnx, dny = (dux, duy) if ax == 0 else (-duy, dux)
            dproj = (-dcx) * nx + (-dcy) * ny + dx * dnx + dy * dny
            dp1 = uxj * dnx + uyj * dny
            dp2 = vxj * dnx + vyj * dny
            grad[k] += sep * dproj - (sig1 * dp1 + sig2 * dp2) * half
        for k, dcx, dcy, dux, duy in dj:
            dvx, dvy = -duy, dux
            dproj = dcx * nx + dcy * ny
            dp1 = dux * nx + duy * ny
            dp2 = dvx * nx + dvy * ny
            grad[k] += sep * dproj - (sig1 * dp1 + sig2 * dp2) * half
        return val, grad

    def eval_single_wall_iv(w: list[int], xs: list[Any], *, with_grad: bool = False) -> Any:
        # Wall record [i, axis (0=x, 1=y), side (0=low, 1=high) or (-1=low, 1=high), ...]
        # In n304.json: [245, 1, 0, -1] -> 4 ints: [i, axis, high_flag (0 or 1), sign_hint?].
        # Check exact corner formula: cx or cy +/- (|ux| + |uy|)/2 == 0 or S (or +/- S/2 if centered).
        i, axis, hi_flag = w[0], w[1], w[2]
        half = mpmath.iv.mpf(1) / 2
        if not with_grad:
            cx, cy, ux, uy = sq_pose_iv(i, xs)
            su = 1 if ux > 0 else -1
            sv = 1 if uy > 0 else -1
            coord = cx if axis == 0 else cy
            ext = (su * ux + sv * uy) * half
            if centered:
                return (coord + ext - xs[0] * half) if hi_flag > 0 else (coord - ext + xs[0] * half)
            return (coord + ext - xs[0]) if hi_flag > 0 else (coord - ext)

        cx, cy, ux, uy, di = sq_pose_and_deriv_iv(i, xs)
        su = 1 if ux > 0 else -1
        sv = 1 if uy > 0 else -1
        coord = cx if axis == 0 else cy
        ext = (su * ux + sv * uy) * half
        sgn_ext = 1 if hi_flag > 0 else -1
        if centered:
            val = coord + sgn_ext * ext - sgn_ext * xs[0] * half
        else:
            val = (coord + ext - xs[0]) if hi_flag > 0 else (coord - ext)
        grad = [mpmath.iv.mpf(0) for _ in range(m_active)]
        if centered:
            grad[0] -= sgn_ext * half
        elif hi_flag > 0:
            grad[0] -= mpmath.iv.mpf(1)
        for k, dcx, dcy, dux, duy in di:
            dc = dcx if axis == 0 else dcy
            dext = (su * dux + sv * duy) * half
            grad[k] += dc + sgn_ext * dext
        return val, grad

    # Step 1: Select independent contact rows using float64 Jacobian SVD/QR at x0 (proposer only!).
    old_dps = mpmath.mp.dps
    old_iv_dps = mpmath.iv.dps
    try:
        mpmath.mp.dps = 60
        mpmath.iv.dps = 60
        x0_probe = [mpmath.iv.mpf(v) / mpmath.iv.mpf(scale) for v in root_ints]
        all_specs: list[tuple[str, list[int]]] = [("wall", w) for w in walls] + [
            ("pair", p) for p in pairs
        ]
        # Verify every listed wall & pair vanishes at x0_probe (< 1e-40) and select independent rows!
        valid_specs: list[tuple[str, list[int]]] = []
        jac_rows_f: list[list[float]] = []
        for kind, spec in all_specs:
            val, grad = (
                eval_single_wall_iv(spec, x0_probe, with_grad=True)
                if kind == "wall"
                else eval_single_pair_iv(spec, x0_probe, with_grad=True)
            )
            if abs(float(val.mid)) < 1e-20:
                valid_specs.append((kind, spec))
                jac_rows_f.append([float(g.mid) for g in grad])

        # Greedy rank-revealing row selection (proposer only).
        chosen_indices: list[int] = []
        basis_mat = np.zeros((0, m_active), dtype=np.float64)
        for idx, row in enumerate(jac_rows_f):
            cand = np.vstack([basis_mat, np.array(row, dtype=np.float64)])
            if np.linalg.matrix_rank(cand) > basis_mat.shape[0]:
                chosen_indices.append(idx)
                basis_mat = cand
                if len(chosen_indices) == m_active:
                    break
        chosen_specs = [valid_specs[i] for i in chosen_indices]

        # Handle stationary case (n = 206): 41 active vars, 20 independent contacts + 21 stationarity?
        # Wait: in n=206 packing206.json, len(root) == 41! Why 41? 21 geometric vars + 20 Lagrange multipliers!
        # Let's check: if stationary and len(chosen_specs) < m_active, root_ints holds
        # [x_0..x_{n_geom-1}, lambda_0..lambda_{n_mult-1}] where n_geom + n_mult == m_active!
        n_contacts = len(chosen_specs)
        is_lagrange_system = stationary and n_contacts < m_active
        if is_lagrange_system:
            # Verify m_active == n_geom + n_contacts with n_geom = m_active - n_contacts!
            n_geom = m_active - n_contacts
            # Re-check max variable index referenced in terms for frames + coords:
            # In packing206.json: pairs=25, independent contacts=20, n_geom=21, multipliers=20 -> 41!
            # Wait: check gradient balance e_S = sum_r lambda_r grad g_r(x) or e_S + sum = 0!
            # Let's check sign at x0_probe!
            pass
    finally:
        mpmath.mp.dps = old_dps
        mpmath.iv.dps = old_iv_dps

    # If stationary with Lagrange multipliers, compute our own clean-room Lagrange multipliers
    # for the uncleared geometric contact equations (invariant under positive denominator scaling!)
    # and certify the full (n_geom + n_contacts)-dimensional stationary Krawczyk system!
    if is_lagrange_system:
        n_geom = len(active_var_ids)
        assert n_geom + n_contacts == m_active, (n_geom, n_contacts, m_active)
        # Propose high-precision clean-room Lagrange multipliers solving e_0 + sum_r lam_r grad g_r(x0) = 0
        # using mpmath (proposer only — Krawczyk certifies rigorously afterwards!).
        old_dps_l = mpmath.mp.dps
        old_iv_l = mpmath.iv.dps
        try:
            mpmath.mp.dps = dps
            mpmath.iv.dps = dps
            x0_geom = [mpmath.iv.mpf(v) / mpmath.iv.mpf(scale) for v in root_ints[:n_geom]]
            # Solve J_g(x0)^T lam = -e_0 (21 equations in 20 unknowns — overdetermined by 1, consistent at stationary pt!).
            # Use the first 20 rows (or least-squares via normal equations J_g J_g^T lam = -J_g e_0)!
            jg = mpmath.matrix(n_contacts, n_geom)
            for r, (kind, spec) in enumerate(chosen_specs):
                _, gr = (
                    eval_single_wall_iv(spec, x0_geom, with_grad=True)
                    if kind == "wall"
                    else eval_single_pair_iv(spec, x0_geom, with_grad=True)
                )
                for col in range(n_geom):
                    jg[r, col] = gr[col].mid
            # Normal equations: (jg * jg^T) * lam = -jg[:, 0]
            a_norm = jg * jg.T
            rhs_norm = mpmath.matrix([-jg[r, 0] for r in range(n_contacts)])
            lam_sol = mpmath.lu_solve(a_norm, rhs_norm)
            lam_ints = [int(mpmath.nint(lam_sol[r] * scale)) for r in range(n_contacts)]
        finally:
            mpmath.mp.dps = old_dps_l
            mpmath.iv.dps = old_iv_l

        stat_root_ints = list(root_ints[:n_geom]) + lam_ints
        lam_sign = 1
        # Wait: even better, we can also check Krawczyk on the pure geometric system if we just check
        # exact second derivatives for the stationary Krawczyk! Let's implement exact analytic Hessian
        # of pair equations (which is super simple because pair equations are bilinear in (u_i, v_i) and (u_j, v_j)
        # and rational in t_i, t_j!) OR use finite-precision check + exact Krawczyk via dual/jet numbers!
        # Using second-order jet arithmetic in mpmath.iv gives 100% exact analytic Hessians cleanly!

        def eval_stationary_f_and_j(xs: list[Any], *, need_j: bool = True) -> Any:
            # First-order jet for F, and exact 2nd-order analytic derivatives wrt t_fi, t_fj, coords!
            # Compute g_r, dg_r/dx_a, and d^2 g_r / (dx_a dx_b) for each contact r.
            f_vals = [mpmath.iv.mpf(0) for _ in range(m_active)]
            j_vals = [[mpmath.iv.mpf(0) for _ in range(m_active)] for _ in range(m_active)] if need_j else None

            # Precompute pose, 1st deriv, 2nd deriv of each square!
            def sq_jet2(i_sq: int) -> tuple[Any, Any, Any, Any, dict[int, tuple[Any, Any, Any, Any]], dict[tuple[int, int], tuple[Any, Any, Any, Any]]]:
                fi = frames[i_sq]
                fi_active = var_to_active.get(fi) if fi != 0 else None
                half = mpmath.iv.mpf(1) / 2
                if fi == 0:
                    ux, uy = mpmath.iv.mpf(1), mpmath.iv.mpf(0)
                    dux, duy = mpmath.iv.mpf(0), mpmath.iv.mpf(0)
                    d2ux, d2uy = mpmath.iv.mpf(0), mpmath.iv.mpf(0)
                else:
                    t = get_var_iv(fi, xs)
                    den = 1 + t * t
                    den2 = den * den
                    den3 = den2 * den
                    ux, uy = (1 - t * t) / den, (2 * t) / den
                    dux, duy = (-4 * t) / den2, (2 * (1 - t * t)) / den2
                    d2ux = (12 * t * t - 4) / den3
                    d2uy = (4 * t * t * t - 12 * t) / den3
                vx, vy = -uy, ux
                dvx, dvy = -duy, dux
                d2vx, d2vy = -d2uy, d2ux
                s_var = xs[0]
                if centered:
                    k0, b0, g0, h0 = terms[2 * i_sq]
                    k1, b1, g1, h1 = terms[2 * i_sq + 1]
                    u_c = g0 * get_var_iv(k0, xs) + (b0 + h0 * s_var) * half
                    v_c = g1 * get_var_iv(k1, xs) + (b1 + h1 * s_var) * half
                else:
                    k0, b0 = terms[2 * i_sq]
                    k1, b1 = terms[2 * i_sq + 1]
                    g0, h0, g1, h1 = 1, 0, 1, 0
                    u_c = get_var_iv(k0, xs) + b0 * half
                    v_c = get_var_iv(k1, xs) + b1 * half
                cx = u_c * ux + v_c * vx
                cy = u_c * uy + v_c * vy
                d1: dict[int, list[Any]] = {}
                d2: dict[tuple[int, int], list[Any]] = {}

                def add1(k_a: int | None, a0: Any, a1: Any, a2: Any, a3: Any) -> None:
                    if k_a is not None and 0 <= k_a < n_geom:
                        if k_a not in d1:
                            d1[k_a] = [a0, a1, a2, a3]
                        else:
                            d1[k_a][0] += a0
                            d1[k_a][1] += a1
                            d1[k_a][2] += a2
                            d1[k_a][3] += a3

                def add2(k_a: int | None, k_b: int | None, a0: Any, a1: Any, a2: Any, a3: Any) -> None:
                    if k_a is not None and k_b is not None and 0 <= k_a < n_geom and 0 <= k_b < n_geom:
                        key = (k_a, k_b)
                        if key not in d2:
                            d2[key] = [a0, a1, a2, a3]
                        else:
                            d2[key][0] += a0
                            d2[key][1] += a1
                            d2[key][2] += a2
                            d2[key][3] += a3

                z = mpmath.iv.mpf(0)
                a0_slot = var_to_active.get(k0) if k0 >= 0 else None
                a1_slot = var_to_active.get(k1) if k1 >= 0 else None
                if h0 != 0:
                    add1(0, (h0 * half) * ux, (h0 * half) * uy, z, z)
                if h1 != 0:
                    add1(0, (h1 * half) * vx, (h1 * half) * vy, z, z)
                if a0_slot is not None:
                    add1(a0_slot, g0 * ux, g0 * uy, z, z)
                if a1_slot is not None:
                    add1(a1_slot, g1 * vx, g1 * vy, z, z)
                if fi_active is not None:
                    add1(fi_active, u_c * dux + v_c * dvx, u_c * duy + v_c * dvy, dux, duy)
                    add2(fi_active, fi_active, u_c * d2ux + v_c * d2vx, u_c * d2uy + v_c * d2vy, d2ux, d2uy)
                    if h0 != 0:
                        add2(0, fi_active, (h0 * half) * dux, (h0 * half) * duy, z, z)
                        add2(fi_active, 0, (h0 * half) * dux, (h0 * half) * duy, z, z)
                    if h1 != 0:
                        add2(0, fi_active, (h1 * half) * dvx, (h1 * half) * dvy, z, z)
                        add2(fi_active, 0, (h1 * half) * dvx, (h1 * half) * dvy, z, z)
                    if a0_slot is not None:
                        add2(a0_slot, fi_active, g0 * dux, g0 * duy, z, z)
                        add2(fi_active, a0_slot, g0 * dux, g0 * duy, z, z)
                    if a1_slot is not None:
                        add2(a1_slot, fi_active, g1 * dvx, g1 * dvy, z, z)
                        add2(fi_active, a1_slot, g1 * dvx, g1 * dvy, z, z)
                return (
                    cx,
                    cy,
                    ux,
                    uy,
                    {k: (v[0], v[1], v[2], v[3]) for k, v in d1.items()},
                    {k: (v[0], v[1], v[2], v[3]) for k, v in d2.items()},
                )

            half = mpmath.iv.mpf(1) / 2
            # Stationarity rows start at index n_contacts: f_vals[n_contacts + j] = (1 if j==0 else 0) + lam_sign * sum_r lam_r * dg_r/dx_j
            f_vals[n_contacts + 0] = mpmath.iv.mpf(1)

            for r, (kind, spec) in enumerate(chosen_specs):
                lam_r = xs[n_geom + r]
                if kind != "pair":
                    raise ValueError("Wall equation in stationary mode not expected")
                i_sq, j_sq, ax, sep = spec[0], spec[1], spec[2], spec[3]
                cxi, cyi, uxi, uyi, d1i, d2i = sq_jet2(i_sq)
                cxj, cyj, uxj, uyj, d1j, d2j = sq_jet2(j_sq)

                # Normal n = (uxi, uyi) if ax==0 else (-uyi, uxi).
                def norm_vec(ux: Any, uy: Any) -> tuple[Any, Any]:
                    return (ux, uy) if ax == 0 else (-uy, ux)

                nx, ny = norm_vec(uxi, uyi)
                vxj, vyj = -uyj, uxj
                dx, dy = cxj - cxi, cyj - cyi
                p1_val = uxj * nx + uyj * ny
                p2_val = vxj * nx + vyj * ny
                s1 = 1 if p1_val > 0 else (-1 if p1_val < 0 else 0)
                s2 = 1 if p2_val > 0 else (-1 if p2_val < 0 else 0)
                f_vals[r] = sep * (dx * nx + dy * ny) - (1 + s1 * p1_val + s2 * p2_val) * half

                # Active vars touching this pair:
                vars_r = sorted(set(d1i.keys()) | set(d1j.keys()))
                z4 = (mpmath.iv.mpf(0), mpmath.iv.mpf(0), mpmath.iv.mpf(0), mpmath.iv.mpf(0))
                for a_var in vars_r:
                    dcxi, dcyi, duxi, duyi = d1i.get(a_var, z4)
                    dcxj, dcyj, duxj, duyj = d1j.get(a_var, z4)
                    dnx, dny = norm_vec(duxi, duyi)
                    dvxj, dvyj = -duyj, duxj
                    ddx, ddy = dcxj - dcxi, dcyj - dcyi
                    dg_a = sep * (ddx * nx + ddy * ny + dx * dnx + dy * dny) - (
                        s1 * (duxj * nx + duyj * ny + uxj * dnx + uyj * dny)
                        + s2 * (dvxj * nx + dvyj * ny + vxj * dnx + vyj * dny)
                    ) * half
                    f_vals[n_contacts + a_var] += lam_sign * lam_r * dg_a
                    if j_vals is not None:
                        j_vals[r][a_var] += dg_a
                        j_vals[n_contacts + a_var][n_geom + r] += lam_sign * dg_a

                if j_vals is not None:
                    for a_var in vars_r:
                        dcxi_a, dcyi_a, duxi_a, duyi_a = d1i.get(a_var, z4)
                        dcxj_a, dcyj_a, duxj_a, duyj_a = d1j.get(a_var, z4)
                        dnx_a, dny_a = norm_vec(duxi_a, duyi_a)
                        dvxj_a, dvyj_a = -duyj_a, duxj_a
                        ddx_a, ddy_a = dcxj_a - dcxi_a, dcyj_a - dcyi_a
                        for b_var in vars_r:
                            dcxi_b, dcyi_b, duxi_b, duyi_b = d1i.get(b_var, z4)
                            dcxj_b, dcyj_b, duxj_b, duyj_b = d1j.get(b_var, z4)
                            dnx_b, dny_b = norm_vec(duxi_b, duyi_b)
                            dvxj_b, dvyj_b = -duyj_b, duxj_b
                            ddx_b, ddy_b = dcxj_b - dcxi_b, dcyj_b - dcyi_b

                            d2cxi, d2cyi, d2uxi, d2uyi = d2i.get((a_var, b_var), z4)
                            d2cxj, d2cyj, d2uxj, d2uyj = d2j.get((a_var, b_var), z4)
                            d2nx, d2ny = norm_vec(d2uxi, d2uyi)
                            d2vxj, d2vyj = -d2uyj, d2uxj
                            d2dx, d2dy = d2cxj - d2cxi, d2cyj - d2cyi

                            d2g = sep * (
                                d2dx * nx
                                + d2dy * ny
                                + ddx_a * dnx_b
                                + ddy_a * dny_b
                                + ddx_b * dnx_a
                                + ddy_b * dny_a
                                + dx * d2nx
                                + dy * d2ny
                            ) - (
                                s1
                                * (
                                    d2uxj * nx
                                    + d2uyj * ny
                                    + duxj_a * dnx_b
                                    + duyj_a * dny_b
                                    + duxj_b * dnx_a
                                    + duyj_b * dny_a
                                    + uxj * d2nx
                                    + uyj * d2ny
                                )
                                + s2
                                * (
                                    d2vxj * nx
                                    + d2vyj * ny
                                    + dvxj_a * dnx_b
                                    + dvyj_a * dny_b
                                    + dvxj_b * dnx_a
                                    + dvyj_b * dny_a
                                    + vxj * d2nx
                                    + vyj * d2ny
                                )
                            ) * half
                            j_vals[n_contacts + a_var][b_var] += lam_sign * lam_r * d2g

            return (f_vals, j_vals) if need_j else f_vals

        def eval_f_stat(xs: list[Any]) -> list[Any]:
            return eval_stationary_f_and_j(xs, need_j=False)

        def eval_j_stat(xs: list[Any]) -> list[list[Any]]:
            return eval_stationary_f_and_j(xs, need_j=True)[1]

        rad_num = 10**8
        kres = _krawczyk_certify_iv(eval_f_stat, eval_j_stat, stat_root_ints, scale, rad_num, dps=dps)
    else:
        if len(chosen_specs) != m_active:
            return {
                "ok": False,
                "stage": "rank_mismatch",
                "m_active": m_active,
                "n_independent_contacts": len(chosen_specs),
            }

        def eval_f_sq(xs: list[Any]) -> list[Any]:
            return [
                eval_single_wall_iv(sp_i, xs, with_grad=False)
                if kd == "wall"
                else eval_single_pair_iv(sp_i, xs, with_grad=False)
                for kd, sp_i in chosen_specs
            ]

        def eval_j_sq(xs: list[Any]) -> list[list[Any]]:
            return [
                eval_single_wall_iv(sp_i, xs, with_grad=True)[1]
                if kd == "wall"
                else eval_single_pair_iv(sp_i, xs, with_grad=True)[1]
                for kd, sp_i in chosen_specs
            ]

        rad_num = 10**8
        kres = _krawczyk_certify_iv(eval_f_sq, eval_j_sq, root_ints, scale, rad_num, dps=dps)

    if not kres["certified"]:
        return {
            "ok": False,
            "stage": "krawczyk",
            "krawczyk": {k: v for k, v in kres.items() if k not in {"k_box", "y_iv"}},
        }

    # Now certify ALL 4n walls and ALL n(n-1)/2 pairs on k_box!
    old_dps = mpmath.mp.dps
    old_iv_dps = mpmath.iv.dps
    try:
        mpmath.mp.dps = dps
        mpmath.iv.dps = dps
        k_box = kres["k_box"]
        side_iv = k_box[0]
        if shrink_side != 0.0:
            side_iv = side_iv - mpmath.iv.mpf(str(shrink_side))

        centers_iv: list[tuple[Any, Any]] = []
        dirs_iv: list[tuple[Any, Any]] = []
        for i in range(n):
            cx, cy, ux, uy = sq_pose_iv(i, k_box)
            centers_iv.append((cx, cy))
            dirs_iv.append((ux, uy))
        if duplicate_sq0_to_1:
            centers_iv[1] = centers_iv[0]
            dirs_iv[1] = dirs_iv[0]

        # Build exact identical-zero wall/pair recognizers from the parametrization!
        # 1) Wall (i, axis, sgn): if frame[i] == 0, ux=1, uy=0, hx=1/2.
        #    In uncentered mode: term = [k, b]; if k == -1 and b == 1 (for low wall) -> c - 1/2 = 0 identically!
        #    Or if k == 0 and b == -1 (for high wall) -> S - (S - 1/2 + 1/2) = 0 identically!
        #    In centered mode: term = [k, b, g, h]; if k == -1 and h == -1 and b == 1 (low wall):
        #      (-S + 1)/2 - 1/2 - (-S/2) = 0 identically!
        #    If k == -1 and h == 1 and b == -1 (high wall): S/2 - ((S - 1)/2 + 1/2) = 0 identically!
        active_walls_set: set[tuple[int, int, int]] = set()
        for w in walls:
            active_walls_set.add((int(w[0]), int(w[1]), 1 if int(w[2]) > 0 else -1))

        active_pairs_set: set[tuple[int, int]] = set()
        for p in pairs:
            a, b = int(p[0]), int(p[1])
            active_pairs_set.add((min(a, b), max(a, b)))

        def ident_zero_wall(i: int, axis: int, sgn: int) -> bool:
            if frames[i] != 0:
                return False
            t_rec = terms[2 * i + axis]
            if centered:
                k, b, _g, h = t_rec
                if k == -1 and sgn == -1 and h == -1 and b == 1:
                    return True
                if k == -1 and sgn == 1 and h == 1 and b == -1:
                    return True
                return False
            k, b = t_rec
            if sgn == -1 and k == -1 and b == 1:
                return True
            if sgn == 1 and k == 0 and b == -1:
                return True
            return False

        def ident_zero_pair(i: int, j: int) -> bool:
            # Same frame and exact unit separation along u or v!
            if frames[i] != frames[j]:
                return False
            for axis in (0, 1):
                ti = terms[2 * i + axis]
                tj = terms[2 * j + axis]
                if centered:
                    ki, bi, gi, hi = ti
                    kj, bj, gj, hj = tj
                    if ki == kj and gi == gj and hi == hj and abs(bi - bj) == 2:
                        return True
                else:
                    ki, bi = ti
                    kj, bj = tj
                    if ki == kj and abs(bi - bj) == 2:
                        return True
            return False

        # Also check that EVERY listed pair/wall (including redundant ones) has interval enclosing 0!
        extra_contact_fail = 0
        for kind, spec in all_specs:
            val = (
                eval_single_wall_iv(spec, k_box, with_grad=False)
                if kind == "wall"
                else eval_single_pair_iv(spec, k_box, with_grad=False)
            )
            if not (val.a <= 0 <= val.b):
                extra_contact_fail += 1

        geom = _check_packing_geometry_iv(
            n,
            side_iv,
            centers_iv,
            dirs_iv,
            centered=centered,
            active_walls=active_walls_set,
            active_pairs=active_pairs_set,
            identical_zero_wall_fn=ident_zero_wall,
            identical_zero_pair_fn=ident_zero_pair,
        )

        return {
            "ok": bool(kres["certified"] and geom["ok"] and extra_contact_fail == 0),
            "n": n,
            "centered": centered,
            "stationary": stationary,
            "m_active": m_active,
            "n_independent_contacts": len(chosen_specs),
            "extra_contact_fail": extra_contact_fail,
            "side_mid": _iv_mid_str(side_iv, 45),
            "side_radius": float(((side_iv.b - side_iv.a) / 2).b),
            "krawczyk": {k: v for k, v in kres.items() if k not in {"k_box", "y_iv"}},
            "geometry": geom,
            "centers_mid": [[float(cx.mid), float(cy.mid)] for cx, cy in centers_iv],
            "dirs_mid": [[float(ux.mid), float(uy.mid)] for ux, uy in dirs_iv],
            "elapsed_s": round(time.perf_counter() - t0, 3),
        }
    finally:
        mpmath.mp.dps = old_dps
        mpmath.iv.dps = old_iv_dps


def compare_pose_to_house_yaml(
    n: int,
    side_mid: float,
    centers_mid: list[list[float]],
    dirs_mid: list[list[float]],
    *,
    centered: bool,
    witness_yaml_path: pathlib.Path,
) -> dict[str, Any]:
    """Compare clean-room certified packing against standing main house witness YAML under D_4."""
    wraw = yaml.safe_load(witness_yaml_path.read_text())
    wdata = wraw.get("witness", wraw)
    w_side_raw = wdata["side"]
    w_side_frac = Fraction(str(w_side_raw))
    w_side = float(w_side_frac)

    sqs = wdata["squares"]
    w_centers: list[list[float]] = []
    w_angles: list[float] = []
    for sq in sqs:
        if "center" in sq:
            x = float(Fraction(str(sq["center"][0])))
            y = float(Fraction(str(sq["center"][1])))
        else:
            x = float(Fraction(str(sq["x"])))
            y = float(Fraction(str(sq["y"])))
        if "basis" in sq:
            bx = float(Fraction(str(sq["basis"][0])))
            by = float(Fraction(str(sq["basis"][1])))
            ang = math.degrees(math.atan2(by, bx)) % 90.0
        elif "angle" in sq:
            ang = float(Fraction(str(sq["angle"]))) % 90.0
        elif "angle_deg" in sq:
            ang = float(Fraction(str(sq["angle_deg"]))) % 90.0
        else:
            ang = 0.0
        w_centers.append([x, y])
        w_angles.append(ang)

    # Normalize both to [0, side]^2 centered at (0, 0).
    c_arr = np.array(centers_mid, dtype=np.float64)
    if not centered:
        c_arr = c_arr - 0.5 * side_mid
    w_arr = np.array(w_centers, dtype=np.float64)
    # Detect whether witness YAML is centered or in [0, w_side]^2.
    if np.min(w_arr) >= -0.05:
        w_arr = w_arr - 0.5 * w_side

    # Compute angles mod 90 for our dirs_mid.
    c_angs = np.array([math.degrees(math.atan2(uy, ux)) % 90.0 for ux, uy in dirs_mid], dtype=np.float64)
    w_angs = np.array(w_angles, dtype=np.float64)

    # Try all 8 D_4 symmetries on c_arr:
    best_op = -1
    best_max_dist = float("inf")
    best_max_ang = float("inf")
    best_bijective = False
    best_gt_1e4 = n

    for op in range(8):
        pts = c_arr.copy()
        angs = c_angs.copy()
        rot = op % 4
        refl = op >= 4
        if refl:
            pts[:, 0] = -pts[:, 0]
            angs = (-angs) % 90.0
        for _ in range(rot):
            pts = np.column_stack([-pts[:, 1], pts[:, 0]])
        # Nearest neighbor matching.
        dists = np.linalg.norm(pts[:, None, :] - w_arr[None, :, :], axis=2)
        nn = np.argmin(dists, axis=1)
        bijective = len(set(nn.tolist())) == n
        matched_d = dists[np.arange(n), nn]
        max_d = float(np.max(matched_d))
        gt_1e4 = int(np.sum(matched_d > 1e-4))
        da = np.abs(angs - w_angs[nn])
        da = np.minimum(da, 90.0 - da)
        max_a = float(np.max(da))
        if max_d < best_max_dist:
            best_max_dist = max_d
            best_max_ang = max_a
            best_op = op
            best_bijective = bijective
            best_gt_1e4 = gt_1e4

    return {
        "n": n,
        "house_witness": str(witness_yaml_path.name),
        "house_side_float": w_side,
        "house_side_exact": f"{w_side_frac.numerator}/{w_side_frac.denominator}",
        "d4_op": best_op,
        "bijective_nn": best_bijective,
        "max_center_move": best_max_dist,
        "max_angle_diff_deg": best_max_ang,
        "squares_moved_gt_1e4": best_gt_1e4,
    }
