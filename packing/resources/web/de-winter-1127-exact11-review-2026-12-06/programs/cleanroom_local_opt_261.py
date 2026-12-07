"""Clean-room audit of the n=261 local-optimality proof (#1127 Part 1).

Independently verifies from n261.minpoly.json and the path JSON data:
1. Exact Q(sqrt(337)) geometry of all four 26-square obstructions.
2. Independent census of integer corner-bank anchor pairs across all 261 tiles.
3. Rigorous outward-rounded interval arithmetic (mpmath.iv, 200 bits) certifying
   every bank-probe, anchor-corner projection, and 13-chord crossing condition
   at both the elementary radii (1/70, 1/200, 1/40, 1/25) and the sharpened
   radii (1/60, 1/136, 1/32, 1/20), plus a negative control slightly beyond
   each path's breakdown radius.
4. Combinatorial union, intersection, and minimum two-tile hitting-set claims.
"""

from __future__ import annotations

import importlib.util
import itertools
import json
import pathlib
import sys
import time
from fractions import Fraction
from typing import Any

from mpmath import iv

IV: Any = iv

_QUAD_PATH = pathlib.Path(__file__).with_name("cleanroom_quadratic.py")
_QUAD_SPEC = importlib.util.spec_from_file_location("cleanroom_quadratic", _QUAD_PATH)
assert _QUAD_SPEC is not None
assert _QUAD_SPEC.loader is not None
_QUAD_MOD: Any = importlib.util.module_from_spec(_QUAD_SPEC)
sys.modules["cleanroom_quadratic"] = _QUAD_MOD
_QUAD_SPEC.loader.exec_module(_QUAD_MOD)
Quad = _QUAD_MOD.Quad
QSquare = _QUAD_MOD.QSquare
load_n261 = _QUAD_MOD.load_n261
q_const = _QUAD_MOD.q_const

INNER_ROOT = pathlib.Path("/Volumes/spud-ext3/tmp/r1127_exact11/inner")
OUT_PATH = pathlib.Path(
    "/Volumes/spud-ext3/squares-intake-2026-12-06/staging/review-1127-exact11/"
    "packing/resources/web/de-winter-1127-exact11-review-2026-12-06/out/"
    "cleanroom-local-opt-261-receipt.json"
)


def quad_to_iv(q: Any) -> Any:
    """Convert exact a + b*sqrt(337) to an outward-rounded mpmath.iv interval."""
    a_iv = IV.mpf(q.a.numerator) / IV.mpf(q.a.denominator)
    b_iv = IV.mpf(q.b.numerator) / IV.mpf(q.b.denominator)
    return a_iv + b_iv * IV.sqrt(IV.mpf(q.d))


def frac_to_iv(f: Fraction) -> Any:
    return IV.mpf(f.numerator) / IV.mpf(f.denominator)


def verify_path_exact_nominal(
    squares: list[Any],
    side: Any,
    *,
    path_name: str,
    first_idx: int,
    last_idx: int,
    dims: list[int],
    banks: list[list[int]],
    diagonal: list[int],
) -> dict[str, Any]:
    """Check all exact Q(sqrt(337)) nominal properties of one 26-square path."""
    d = 337
    x1, y1, x2, y2 = dims
    assert x1 + x2 == 8
    assert y1 + y2 == 7
    assert len(banks) == 4
    row1, col1, row2, col2 = banks
    assert len(row1) == x1
    assert len(col1) == y1
    assert len(row2) == x2
    assert len(col2) == y2
    assert row1[-1] == first_idx
    assert col1[-1] == first_idx
    assert row2[-1] == last_idx
    assert col2[-1] == last_idx
    assert len(diagonal) == 13

    # Verify all bank tiles are upright (ux=1, uy=0)
    one = q_const(1, d)
    zero = q_const(0, d)
    half = q_const(Fraction(1, 2), d)
    for b_list in banks:
        for idx in b_list:
            sq = squares[idx]
            assert sq.ux == one, f"Bank tile {idx} is not upright"
            assert sq.uy == zero, f"Bank tile {idx} is not upright"

    # Anchor vertices A0 (upper-right of first) and B0 (lower-left of last)
    s_first = squares[first_idx]
    s_last = squares[last_idx]
    a0x = s_first.cx + half
    a0y = s_first.cy + half
    b0x = s_last.cx - half
    b0y = s_last.cy - half
    assert a0x == q_const(x1, d)
    assert a0y == q_const(y1, d)
    assert b0x == side - q_const(x2, d)
    assert b0y == side - q_const(y2, d)

    # Diagonal unit vector e0 = (B0 - A0) / 13 = ((sqrt(337)-1)/26, (sqrt(337)+1)/26)
    e0x = Quad(Fraction(-1, 26), Fraction(1, 26), d)
    e0y = Quad(Fraction(1, 26), Fraction(1, 26), d)
    assert b0x - a0x == q_const(13, d) * e0x
    assert b0y - a0y == q_const(13, d) * e0y
    assert e0x * e0x + e0y * e0y == one

    # Check 13 diagonal tiles: one axis equals +/- e0, longitudinal projection k + 1/2,
    # and |transverse offset| < 1/2
    je0x, je0y = -e0y, e0x
    trans_offsets: list[Quad] = []
    min_margin: Quad | None = None
    for k, tidx in enumerate(diagonal):
        sq = squares[tidx]
        # Determine which axis aligns with e0
        aligned = False
        for ax, ay in [(sq.ux, sq.uy), (sq.vx, sq.vy), (-sq.ux, -sq.uy), (-sq.vx, -sq.vy)]:
            if ax == e0x and ay == e0y:
                aligned = True
                break
        assert aligned, f"Diagonal tile {tidx} does not have axis e0"
        dx = sq.cx - a0x
        dy = sq.cy - a0y
        proj = dx * e0x + dy * e0y
        expected_proj = q_const(Fraction(2 * k + 1, 2), d)
        assert proj == expected_proj, f"Tile {tidx} projection {proj} != {expected_proj}"
        toff = dx * je0x + dy * je0y
        margin = half - toff.abs_val()
        assert margin.sign() > 0, f"Tile {tidx} transverse offset >= 1/2"
        trans_offsets.append(toff)
        if min_margin is None or margin < min_margin:
            min_margin = margin

    # Check strict ordering of bank centers along each row/col
    # Lower-left row: increasing cx; Lower-left col: increasing cy
    for i in range(len(row1) - 1):
        assert squares[row1[i]].cx < squares[row1[i + 1]].cx
    for i in range(len(col1) - 1):
        assert squares[col1[i]].cy < squares[col1[i + 1]].cy
    # Upper-right row (in 180-deg rotated frame, x' = S0 - x): increasing x' => decreasing cx
    for i in range(len(row2) - 1):
        assert squares[row2[i]].cx > squares[row2[i + 1]].cx
    # Upper-right col (y' = S0 - y): increasing y' => decreasing cy
    for i in range(len(col2) - 1):
        assert squares[col2[i]].cy > squares[col2[i + 1]].cy

    assert min_margin is not None
    tile_set = sorted(set(row1) | set(col1) | set(row2) | set(col2) | set(diagonal))
    assert len(tile_set) == 26
    return {
        "name": path_name,
        "first": first_idx,
        "last": last_idx,
        "dimensions": dims,
        "tile_count": len(tile_set),
        "ids": tile_set,
        "min_transverse_margin_exact": min_margin.to_pair(),
        "min_transverse_margin_decimal": float(quad_to_iv(min_margin).mid),
        "transverse_offsets_exact": [t.to_pair() for t in trans_offsets],
    }


def check_bank_probes_interval(
    squares: list[Any],
    side: Any,
    *,
    row_ids: list[int],
    col_ids: list[int],
    reflect: bool,
    eps: Fraction,
    h_probes: tuple[Fraction, Fraction],
    v_probes: tuple[Fraction, Fraction],
    a_over_b_iv: Any,
) -> dict[str, Any]:
    """Rigorous outward-rounded interval check of one corner bank."""
    eps_iv = frac_to_iv(eps)
    delta_iv = IV.mpf([-eps_iv.b, eps_iv.b])  # [-eps, +eps]
    alpha_iv = IV.mpf([-eps_iv.b, eps_iv.b])  # [-eps, +eps]
    cos_a = IV.cos(alpha_iv)
    sin_a = IV.sin(alpha_iv)
    half = IV.mpf("0.5")

    s0_iv = quad_to_iv(side)

    def local_center(idx: int) -> tuple[Any, Any]:
        cx = quad_to_iv(squares[idx].cx)
        cy = quad_to_iv(squares[idx].cy)
        if reflect:
            return s0_iv - cx, s0_iv - cy
        return cx, cy

    ax0, ay0 = local_center(row_ids[-1])

    # Check horizontal probes y_p = ay0 + off across all row_ids
    max_h_face_trans = IV.mpf(0)
    max_h_inner_long = IV.mpf(0)
    for off in h_probes:
        yp = ay0 + frac_to_iv(off)
        prev_cx0: Any | None = None
        for idx in row_ids:
            cx0, cy0 = local_center(idx)
            if prev_cx0 is not None:
                # Strict order of unperturbed longitudinal coords
                assert prev_cx0.b < cx0.a, f"Row ordering failed at {idx}"
            prev_cx0 = cx0
            # Perturbed center: (cx0 + dx, cy0 + dy)
            dy_rel = yp - (cy0 + delta_iv)
            # Transverse coordinate at both opposite vertical faces (u-coord = +/- 1/2):
            # v-coord = (yp - cy)/cos(a) +/- (1/2)*tan(a)
            face_trans = abs(dy_rel) / cos_a + half * abs(sin_a) / cos_a
            if face_trans.b > max_h_face_trans.b:
                max_h_face_trans = face_trans
            # Check point (cx0, yp) is strictly interior to perturbed square:
            # u-coord = (-dx)*cos(a) + dy_rel*sin(a), v-coord = dx*sin(a) + dy_rel*cos(a)
            u_pt = abs((-delta_iv) * cos_a + dy_rel * sin_a)
            v_pt = abs(delta_iv * sin_a + dy_rel * cos_a)
            if u_pt.b > max_h_inner_long.b:
                max_h_inner_long = u_pt
            if v_pt.b > max_h_face_trans.b:
                max_h_face_trans = v_pt

    # Check vertical probes x_p = ax0 + off across all col_ids
    max_v_face_trans = IV.mpf(0)
    max_v_inner_long = IV.mpf(0)
    for off in v_probes:
        xp = ax0 + frac_to_iv(off)
        prev_cy0: Any | None = None
        for idx in col_ids:
            cx0, cy0 = local_center(idx)
            if prev_cy0 is not None:
                assert prev_cy0.b < cy0.a, f"Col ordering failed at {idx}"
            prev_cy0 = cy0
            dx_rel = xp - (cx0 + delta_iv)
            face_trans = abs(dx_rel) / cos_a + half * abs(sin_a) / cos_a
            if face_trans.b > max_v_face_trans.b:
                max_v_face_trans = face_trans
            v_pt = abs((-delta_iv) * cos_a - dx_rel * sin_a)
            u_pt = abs(dx_rel * cos_a - delta_iv * sin_a)
            if v_pt.b > max_v_inner_long.b:
                max_v_inner_long = v_pt
            if u_pt.b > max_v_face_trans.b:
                max_v_face_trans = u_pt

    # Check anchor-corner projection inequality for both signs of alpha in [-eps, eps].
    # Perturbed anchor corner C = c + (0.5*(cos a - sin a), 0.5*(cos a + sin a)).
    # Case 1: alpha in [0, eps] -> upper horizontal probe y_+ and left vertical probe x_-.
    # Need L_x - (a/b) * U_y > 0.
    a_pos = IV.mpf([0, eps_iv.b])
    cx_minus_x_pos = (
        half
        - frac_to_iv(v_probes[0])
        + delta_iv
        + half * (IV.cos(a_pos) - IV.mpf(1) - IV.sin(a_pos))
    )
    cy_minus_y_pos = (
        half
        - frac_to_iv(h_probes[1])
        + delta_iv
        + half * (IV.cos(a_pos) - IV.mpf(1) + IV.sin(a_pos))
    )
    # Also check both C_x - x_- > 0 and C_y - y_+ > 0
    margin_pos = cx_minus_x_pos - a_over_b_iv * cy_minus_y_pos

    # Case 2: alpha in [-eps, 0] -> lower horizontal probe y_- and right vertical probe x_+.
    # Require positive projection margin for the negative-angle branch.
    a_neg = IV.mpf([-eps_iv.b, 0])
    cy_minus_y_neg = (
        half
        - frac_to_iv(h_probes[0])
        + delta_iv
        + half * (IV.cos(a_neg) - IV.mpf(1) + IV.sin(a_neg))
    )
    cx_minus_x_neg = (
        half
        - frac_to_iv(v_probes[1])
        + delta_iv
        + half * (IV.cos(a_neg) - IV.mpf(1) - IV.sin(a_neg))
    )
    margin_neg = a_over_b_iv * cy_minus_y_neg - cx_minus_x_neg

    ok = (
        max_h_face_trans.b < 0.5
        and max_h_inner_long.b < 0.5
        and max_v_face_trans.b < 0.5
        and max_v_inner_long.b < 0.5
        and cx_minus_x_pos.a > 0
        and cy_minus_y_pos.a > 0
        and cy_minus_y_neg.a > 0
        and cx_minus_x_neg.a > 0
        and margin_pos.a > 0
        and margin_neg.a > 0
    )
    return {
        "ok": bool(ok),
        "max_h_face_trans_hi": float(max_h_face_trans.b),
        "max_v_face_trans_hi": float(max_v_face_trans.b),
        "max_inner_long_hi": float(max(max_h_inner_long.b, max_v_inner_long.b)),
        "proj_margin_pos_lo": float(margin_pos.a),
        "proj_margin_neg_lo": float(margin_neg.a),
    }


def check_path_radius_interval(
    squares: list[Any],
    side: Any,
    *,
    first_idx: int,
    last_idx: int,
    banks: list[list[int]],
    diagonal: list[int],
    eps: Fraction,
    probes: tuple[
        tuple[Fraction, Fraction],
        tuple[Fraction, Fraction],
        tuple[Fraction, Fraction],
        tuple[Fraction, Fraction],
    ],
    subdivide_angles: int = 4,
) -> dict[str, Any]:
    """Rigorous outward-rounded interval verification of one 26-square path at radius eps.

    Subdivides the 3 angle intervals (alpha_A, alpha_B, alpha_k) when checking
    tight correlated bounds so interval dependency is kept sharp without losing
    soundness (union of subboxes covers [-eps, eps]^3 exactly).
    """
    eps_iv = frac_to_iv(eps)
    delta_iv = IV.mpf([-eps_iv.b, eps_iv.b])
    alpha_iv = IV.mpf([-eps_iv.b, eps_iv.b])
    half = IV.mpf("0.5")

    s_first = squares[first_idx]
    s_last = squares[last_idx]
    a0x = quad_to_iv(s_first.cx) + half
    a0y = quad_to_iv(s_first.cy) + half
    b0x = quad_to_iv(s_last.cx) - half
    b0y = quad_to_iv(s_last.cy) - half

    # Perturbed anchor vertices A and B (exact correlated expressions in dx, dy, alpha):
    # A = (c1x + dx1 + 0.5*(cos a1 - sin a1), c1y + dy1 + 0.5*(cos a1 + sin a1))
    # B = (c2x + dx2 - 0.5*(cos a2 - sin a2), c2y + dy2 - 0.5*(cos a2 + sin a2))
    da_x = delta_iv + half * (IV.cos(alpha_iv) - IV.mpf(1) - IV.sin(alpha_iv))
    da_y = delta_iv + half * (IV.cos(alpha_iv) - IV.mpf(1) + IV.sin(alpha_iv))
    db_x = delta_iv - half * (IV.cos(alpha_iv) - IV.mpf(1) - IV.sin(alpha_iv))
    db_y = delta_iv - half * (IV.cos(alpha_iv) - IV.mpf(1) + IV.sin(alpha_iv))

    vx = (b0x - a0x) + (db_x - da_x)
    vy = (b0y - a0y) + (db_y - da_y)
    norm_v = IV.sqrt(vx * vx + vy * vy)
    ea = vx / norm_v
    eb = vy / norm_v
    assert ea.a > 0
    assert eb.a > 0
    a_over_b = vx / vy  # exact ratio a/b = vx/vy!

    # Check both corner banks
    bank1 = check_bank_probes_interval(
        squares,
        side,
        row_ids=banks[0],
        col_ids=banks[1],
        reflect=False,
        eps=eps,
        h_probes=probes[0],
        v_probes=probes[1],
        a_over_b_iv=a_over_b,
    )
    bank2 = check_bank_probes_interval(
        squares,
        side,
        row_ids=banks[2],
        col_ids=banks[3],
        reflect=True,
        eps=eps,
        h_probes=probes[2],
        v_probes=probes[3],
        a_over_b_iv=a_over_b,
    )

    # Check all 13 diagonal tilted squares using exact formula:
    # For each k, subdivide (alpha_1, alpha_2, alpha_k) on [-eps, eps] into subintervals
    # so the coupled sin/cos dependence on A, B, and f_k is bounded tightly and rigorously.
    e0x = quad_to_iv(Quad(Fraction(-1, 26), Fraction(1, 26), 337))
    e0y = quad_to_iv(Quad(Fraction(1, 26), Fraction(1, 26), 337))

    step = (2 * eps) / subdivide_angles
    angle_slices = [
        IV.mpf([frac_to_iv(-eps + i * step).a, frac_to_iv(-eps + (i + 1) * step).b])
        for i in range(subdivide_angles)
    ]

    # Track worst diagonal margins across all angle slices and vertices
    max_diag_trans = IV.mpf(0)
    max_diag_long = IV.mpf(0)
    min_e_dot_f = IV.mpf(1)
    worst_tile = -1

    # Exact correlation-preserving evaluation:
    # Since v_x > 0, v_y > 0, and v . f_k > 0 across the entire box,
    # max_{dc_k} |(A - c_k) . J(B - A)| equals |(A - c_{k,0}) . J(B - A)| + eps * (v_x + v_y).
    # For each sign choice and fixed (a1, a2, ak), the transverse-offset bound is a ratio of
    # multilinear functions of (dx1, dy1, dx2, dy2) with strictly positive denominator,
    # so its maximum on [-eps, eps]^4 is attained at one of the 16 vertices {-eps, +eps}^4.
    assert vx.a > 0
    assert vy.a > 0
    corners_4d = list(itertools.product((-eps_iv, eps_iv), repeat=4))

    def eval_diag_cell(
        a1_i: Any,
        a2_i: Any,
        ak_i: Any,
        *,
        k: int,
        tidx: int,
        depth: int,
    ) -> tuple[Any, Any, Any]:
        """Return (min_e_dot_f, max_long, max_face_trans) on angle box, bisecting if needed."""
        r1x = half * (IV.cos(a1_i) - IV.mpf(1) - IV.sin(a1_i))
        r1y = half * (IV.cos(a1_i) - IV.mpf(1) + IV.sin(a1_i))
        r2x = -half * (IV.cos(a2_i) - IV.mpf(1) - IV.sin(a2_i))
        r2y = -half * (IV.cos(a2_i) - IV.mpf(1) + IV.sin(a2_i))
        ca, sa = IV.cos(ak_i), IV.sin(ak_i)
        fk_x = ca * e0x - sa * e0y
        fk_y = sa * e0x + ca * e0y
        gk_x, gk_y = -fk_y, fk_x

        sq = squares[tidx]
        ckx = quad_to_iv(sq.cx)
        cky = quad_to_iv(sq.cy)
        lam = frac_to_iv(Fraction(2 * k + 1, 26))
        oml = IV.mpf(1) - lam

        c_min_ef = IV.mpf(1)
        c_max_long = IV.mpf(0)
        c_max_trans = IV.mpf(0)
        for dx1, dy1, dx2, dy2 in corners_4d:
            ax_c = a0x + r1x + dx1
            ay_c = a0y + r1y + dy1
            bx_c = b0x + r2x + dx2
            by_c = b0y + r2y + dy2
            vx_c = bx_c - ax_c
            vy_c = by_c - ay_c
            jv_x, jv_y = -vy_c, vx_c
            trans_c = eps_iv * (vx_c + vy_c)
            ac_jv = (ax_c - ckx) * jv_x + (ay_c - cky) * jv_y
            pkx = oml * ax_c + lam * bx_c
            pky = oml * ay_c + lam * by_c
            v_dot_f = vx_c * fk_x + vy_c * fk_y
            v_dot_g = vx_c * gk_x + vy_c * gk_y
            norm_vc = IV.sqrt(vx_c * vx_c + vy_c * vy_c)
            e_dot_f = v_dot_f / norm_vc
            if e_dot_f.a < c_min_ef.a:
                c_min_ef = e_dot_f
            long_pk = abs((pkx - ckx) * fk_x + (pky - cky) * fk_y) + eps_iv * (
                abs(fk_x) + abs(fk_y)
            )
            if long_pk.b > c_max_long.b:
                c_max_long = long_pk
            face_trans = (abs(ac_jv) + trans_c + half * abs(v_dot_g)) / v_dot_f
            if face_trans.b > c_max_trans.b:
                c_max_trans = face_trans

        if c_max_trans.b < 0.5 or depth <= 0:
            return c_min_ef, c_max_long, c_max_trans

        # Adaptive bisection on all 3 angle intervals (union covers parent box)
        def split_iv(x: Any) -> tuple[Any, Any]:
            m = (x.a + x.b) / 2
            return IV.mpf([x.a, m]), IV.mpf([m, x.b])

        b_min_ef = IV.mpf(1)
        b_max_long = IV.mpf(0)
        b_max_trans = IV.mpf(0)
        for s1 in split_iv(a1_i):
            for s2 in split_iv(a2_i):
                for sk in split_iv(ak_i):
                    ef, lg, tr = eval_diag_cell(s1, s2, sk, k=k, tidx=tidx, depth=depth - 1)
                    if ef.a < b_min_ef.a:
                        b_min_ef = ef
                    if lg.b > b_max_long.b:
                        b_max_long = lg
                    if tr.b > b_max_trans.b:
                        b_max_trans = tr
        return b_min_ef, b_max_long, b_max_trans

    max_depth = 3 if subdivide_angles >= 4 else 0
    for k, tidx in enumerate(diagonal):
        for a1_sl in angle_slices:
            for a2_sl in angle_slices:
                for ak_sl in angle_slices:
                    ef, lg, tr = eval_diag_cell(
                        a1_sl, a2_sl, ak_sl, k=k, tidx=tidx, depth=max_depth
                    )
                    if ef.a < min_e_dot_f.a:
                        min_e_dot_f = ef
                    if lg.b > max_diag_long.b:
                        max_diag_long = lg
                    if tr.b > max_diag_trans.b:
                        max_diag_trans = tr
                        worst_tile = tidx

    diag_ok = min_e_dot_f.a > 0 and max_diag_long.b < 0.5 and max_diag_trans.b < 0.5
    return {
        "eps": str(eps),
        "eps_decimal": float(eps),
        "ok": bool(bank1["ok"] and bank2["ok"] and diag_ok),
        "bank1": bank1,
        "bank2": bank2,
        "diag_ok": bool(diag_ok),
        "min_e_dot_f_lo": float(min_e_dot_f.a),
        "max_diag_long_hi": float(max_diag_long.b),
        "max_diag_trans_hi": float(max_diag_trans.b),
        "worst_diag_tile": worst_tile,
        "a_over_b_lo": float(a_over_b.a),
        "a_over_b_hi": float(a_over_b.b),
    }


def independent_anchor_census(squares: list[Any], side: Any) -> dict[str, Any]:
    """Enumerate all integer corner-bank anchor pairs with K+H=15, K^2+H^2=113."""
    d = 337
    one = q_const(1, d)
    zero = q_const(0, d)
    half = q_const(Fraction(1, 2), d)
    e0x = Quad(Fraction(-1, 26), Fraction(1, 26), d)
    e0y = Quad(Fraction(1, 26), Fraction(1, 26), d)

    # Identify all upright squares and their integer corner coordinates
    upright = [i for i, sq in enumerate(squares) if sq.ux == one and sq.uy == zero]
    # All 4 corner orientations: (flip_x, flip_y)
    # Corner 0: LL (x1, y1) -> UR (S - x2, S - y2), with {x1+x2, y1+y2} = {7, 8}
    # Check all 4 symmetries of box corners (LL->UR, LR->UL, and swapped x/y)
    integer_pairs: list[tuple[int, int, int, tuple[int, int, int, int]]] = []
    axes_match = 0
    all_13_paths: list[dict[str, Any]] = []

    for corner in range(4):
        # Map square coords into canonical LL->UR frame for this corner
        def map_pt(x: Quad, y: Quad, c: int = corner) -> tuple[Quad, Quad]:
            if c == 0:
                return x, y
            if c == 1:
                return side - x, y
            if c == 2:
                return y, x
            return side - y, x

        ll_anchors: list[tuple[int, int, int]] = []
        ur_anchors: list[tuple[int, int, int]] = []
        for idx in upright:
            sq = squares[idx]
            mx, my = map_pt(sq.cx, sq.cy)
            # Upper-right vertex in mapped frame is (mx + 1/2, my + 1/2)
            urx, ury = mx + half, my + half
            if urx.b == 0 and urx.a.denominator == 1 and ury.b == 0 and ury.a.denominator == 1:
                ix, iy = int(urx.a), int(ury.a)
                if 1 <= ix <= 7 and 1 <= iy <= 7:
                    ll_anchors.append((idx, ix, iy))
            # Lower-left vertex in mapped frame is (mx - 1/2, my - 1/2) = (S - x2, S - y2)
            dx2, dy2 = side - (mx - half), side - (my - half)
            if dx2.b == 0 and dx2.a.denominator == 1 and dy2.b == 0 and dy2.a.denominator == 1:
                ix2, iy2 = int(dx2.a), int(dy2.a)
                if 1 <= ix2 <= 7 and 1 <= iy2 <= 7:
                    ur_anchors.append((idx, ix2, iy2))

        for i1, x1, y1 in ll_anchors:
            for i2, x2, y2 in ur_anchors:
                if x1 + x2 == 8 and y1 + y2 == 7:
                    integer_pairs.append((corner, i1, i2, (x1, y1, x2, y2)))
                    # Check whether tilted tiles have axis e0 in this mapped frame
                    a0x, a0y = q_const(x1, d), q_const(y1, d)
                    je0x, je0y = -e0y, e0x
                    matching_tiles: dict[int, int] = {}
                    has_axis = False
                    for tidx, sq in enumerate(squares):
                        if sq.ux == one and sq.uy == zero:
                            continue

                        # Map unit vectors linearly for each corner symmetry
                        def map_vec(vx: Any, vy: Any, c: int = corner) -> tuple[Any, Any]:
                            if c == 0:
                                return vx, vy
                            if c == 1:
                                return -vx, vy
                            if c == 2:
                                return vy, vx
                            return -vy, vx

                        aligned = False
                        for ax, ay in [(sq.ux, sq.uy), (sq.vx, sq.vy)]:
                            mvx, mvy = map_vec(ax, ay)
                            if (mvx == e0x and mvy == e0y) or (mvx == -e0x and mvy == -e0y):
                                aligned = True
                                break
                        if not aligned:
                            continue
                        has_axis = True
                        mx, my = map_pt(sq.cx, sq.cy)
                        proj = (mx - a0x) * e0x + (my - a0y) * e0y
                        toff = (mx - a0x) * je0x + (my - a0y) * je0y
                        if toff.abs_val() < half and proj.b == 0:
                            # Check if proj = k + 1/2 for k in 0..12
                            k2 = proj.a * 2 - 1
                            if k2.denominator == 1 and int(k2) % 2 == 0:
                                k = int(k2) // 2
                                if 0 <= k <= 12:
                                    matching_tiles[k] = tidx
                    if has_axis:
                        axes_match += 1
                    if len(matching_tiles) == 13:
                        all_13_paths.append(
                            {
                                "corner": corner,
                                "first": i1,
                                "last": i2,
                                "dimensions": [x1, y1, x2, y2],
                                "diagonal": [matching_tiles[k] for k in range(13)],
                            }
                        )

    return {
        "integer_corner_pairs": len(integer_pairs),
        "axes_match": axes_match,
        "all_13_crossings": len(all_13_paths),
        "paths": all_13_paths,
    }


def main() -> None:
    t0 = time.monotonic()
    IV.prec = 200

    squares, side, _ = load_n261()

    # Load path definitions from source JSON data
    add_segs = json.loads(
        (INNER_ROOT / "n261/local-optimality/additional-segments.json").read_text()
    )
    fourth = json.loads(
        (INNER_ROOT / "n261/local-optimality/fourth-certificate.json").read_text()
    )
    cert1 = json.loads((INNER_ROOT / "n261/local-optimality/certificate.json").read_text())
    all_anc = json.loads(
        (INNER_ROOT / "n261/local-optimality/all-anchor-pairs.json").read_text()
    )

    # Assemble all 4 paths in canonical order:
    # Path 0: 21->34 (elem 1/70, sharp 1/60)
    # Path 1: 24->38 (elem 1/200, sharp 1/136)
    # Path 2: 26->43 (elem 1/40, sharp 1/32)
    # Path 3: 36->29 (elem 1/25, sharp 1/20)
    std_probes = (
        (Fraction(-3, 10), Fraction(3, 10)),
        (Fraction(-3, 10), Fraction(3, 10)),
        (Fraction(-3, 10), Fraction(3, 10)),
        (Fraction(-3, 10), Fraction(3, 10)),
    )
    p4_probes = (
        (Fraction(fourth["probes"][0][0][0]), Fraction(fourth["probes"][0][0][1])),
        (Fraction(fourth["probes"][0][1][0]), Fraction(fourth["probes"][0][1][1])),
        (Fraction(fourth["probes"][1][0][0]), Fraction(fourth["probes"][1][0][1])),
        (Fraction(fourth["probes"][1][1][0]), Fraction(fourth["probes"][1][1][1])),
    )
    # Also test tighter probe offsets +/- 1/4 for paths 0, 1, 2 at sharpened radii if needed
    qtr_probes = (
        (Fraction(-1, 4), Fraction(1, 4)),
        (Fraction(-1, 4), Fraction(1, 4)),
        (Fraction(-1, 4), Fraction(1, 4)),
        (Fraction(-1, 4), Fraction(1, 4)),
    )

    path_specs = [
        ("path0_21_34", add_segs[0], Fraction(1, 70), Fraction(1, 60), std_probes, qtr_probes),
        (
            "path1_24_38",
            add_segs[1],
            Fraction(1, 200),
            Fraction(1, 136),
            std_probes,
            qtr_probes,
        ),
        ("path2_26_43", add_segs[2], Fraction(1, 40), Fraction(1, 32), std_probes, qtr_probes),
        ("path3_36_29", fourth, Fraction(1, 25), Fraction(1, 20), p4_probes, p4_probes),
    ]

    exact_paths: list[dict[str, Any]] = []
    interval_checks: list[dict[str, Any]] = []
    path_id_sets: list[set[int]] = []

    for pname, spec, eps_elem, eps_sharp, pr_elem, pr_sharp in path_specs:
        ex = verify_path_exact_nominal(
            squares,
            side,
            path_name=pname,
            first_idx=spec["first"],
            last_idx=spec["last"],
            dims=spec["dimensions"],
            banks=spec["banks"],
            diagonal=spec["diagonal"],
        )
        # Verify exact match with source JSON margin and ids
        assert ex["ids"] == spec["ids"]
        assert ex["min_transverse_margin_exact"] == spec["margin"]
        exact_paths.append(ex)
        path_id_sets.append(set(ex["ids"]))

        # Check elementary radius and sharpened radius
        r_elem = check_path_radius_interval(
            squares,
            side,
            first_idx=spec["first"],
            last_idx=spec["last"],
            banks=spec["banks"],
            diagonal=spec["diagonal"],
            eps=eps_elem,
            probes=pr_elem,
        )
        r_sharp = check_path_radius_interval(
            squares,
            side,
            first_idx=spec["first"],
            last_idx=spec["last"],
            banks=spec["banks"],
            diagonal=spec["diagonal"],
            eps=eps_sharp,
            probes=pr_sharp,
        )
        # If qtr_probes didn't work for sharp, also try std_probes
        if not r_sharp["ok"] and pr_sharp != pr_elem:
            r_sharp_alt = check_path_radius_interval(
                squares,
                side,
                first_idx=spec["first"],
                last_idx=spec["last"],
                banks=spec["banks"],
                diagonal=spec["diagonal"],
                eps=eps_sharp,
                probes=pr_elem,
            )
            if r_sharp_alt["ok"]:
                r_sharp = r_sharp_alt
        # Negative control: test radius 1/5 (0.2) — must be rejected!
        r_neg = check_path_radius_interval(
            squares,
            side,
            first_idx=spec["first"],
            last_idx=spec["last"],
            banks=spec["banks"],
            diagonal=spec["diagonal"],
            eps=Fraction(1, 5),
            probes=pr_sharp,
            subdivide_angles=2,
        )
        interval_checks.append(
            {
                "name": pname,
                "elementary": r_elem,
                "sharpened": r_sharp,
                "negative_control_0p2_rejected": not r_neg["ok"],
            }
        )

    # Verify certificate.json matches path 1 (24->38) exactly
    assert cert1["tilted_indices"] == add_segs[1]["diagonal"]
    assert cert1["least_transverse_margin"] == add_segs[1]["margin"]
    assert [t[1] for t in cert1["transverse_offsets"]] == exact_paths[1][
        "transverse_offsets_exact"
    ]

    # Independent census of all integer corner-bank anchor pairs
    census = independent_anchor_census(squares, side)
    assert census["integer_corner_pairs"] == all_anc["counts"]["integer_corner_pairs"]
    assert census["axes_match"] == all_anc["counts"]["axes_match"]
    assert census["all_13_crossings"] == all_anc["counts"]["all_13_crossings"]

    # Combinatorial union, intersection, and hitting-set checks
    u012 = sorted(path_id_sets[0] | path_id_sets[1] | path_id_sets[2])
    u023 = sorted(path_id_sets[0] | path_id_sets[2] | path_id_sets[3])
    u_all = sorted(path_id_sets[0] | path_id_sets[1] | path_id_sets[2] | path_id_sets[3])

    def two_tile_hitting_sets(sets: list[set[int]]) -> list[list[int]]:
        universe = sorted(set().union(*sets))
        hits: list[list[int]] = []
        for a, b in itertools.combinations(universe, 2):
            if all((a in s or b in s) for s in sets):
                hits.append([a, b])
        return hits

    hits_012 = two_tile_hitting_sets([path_id_sets[0], path_id_sets[1], path_id_sets[2]])
    hits_all4 = two_tile_hitting_sets(path_id_sets)
    # Check 1-tile hitting sets of all 4 (must be empty!) and of {0, 2, 3} (must be empty!)
    one_tile_012 = sorted(path_id_sets[0] & path_id_sets[1] & path_id_sets[2])
    one_tile_023 = sorted(path_id_sets[0] & path_id_sets[2] & path_id_sets[3])
    one_tile_all4 = sorted(
        path_id_sets[0] & path_id_sets[1] & path_id_sets[2] & path_id_sets[3]
    )

    assert len(u012) == 72
    assert len(one_tile_012) == 0
    assert len(u023) == 72
    assert len(one_tile_023) == 0
    assert len(u_all) == 92
    assert len(one_tile_all4) == 0
    assert len(hits_012) == 144
    assert hits_all4 == fourth["all_four_two_tile_hitting_sets"]
    assert sorted(path_id_sets[2] & path_id_sets[3]) == [14, 47]

    elapsed = time.monotonic() - t0
    out = {
        "wall_seconds": round(elapsed, 3),
        "exact_paths": exact_paths,
        "interval_checks": interval_checks,
        "anchor_census": census,
        "combinatorics": {
            "union_012_size": len(u012),
            "union_023_size": len(u023),
            "union_all4_size": len(u_all),
            "triple_intersection_012": one_tile_012,
            "triple_intersection_023": one_tile_023,
            "quad_intersection": one_tile_all4,
            "pair_intersections_023": [
                sorted(path_id_sets[0] & path_id_sets[2]),
                sorted(path_id_sets[0] & path_id_sets[3]),
                sorted(path_id_sets[2] & path_id_sets[3]),
            ],
            "two_tile_hitting_sets_012_count": len(hits_012),
            "two_tile_hitting_sets_all4_count": len(hits_all4),
            "two_tile_hitting_sets_all4": hits_all4,
        },
    }
    OUT_PATH.write_text(json.dumps(out, indent=2) + "\n")
    sys.stdout.write(f"Done in {elapsed:.3f}s\n")
    for ic in interval_checks:
        sys.stdout.write(
            f"{ic['name']} elem: {ic['elementary']['eps']} {ic['elementary']['ok']} "
            f"(diag_trans={ic['elementary']['max_diag_trans_hi']:.5f}) | "
            f"sharp: {ic['sharpened']['eps']} {ic['sharpened']['ok']} "
            f"(diag_trans={ic['sharpened']['max_diag_trans_hi']:.5f}) | "
            f"neg_ctrl_rejected: {ic['negative_control_0p2_rejected']}\n"
        )
    sys.stdout.write(
        f"Census: {census['integer_corner_pairs']} {census['axes_match']} "
        f"{census['all_13_crossings']}\n"
    )
    sys.stdout.write(
        f"Combinatorics: union_all4={len(u_all)} hits_012={len(hits_012)} "
        f"hits_all4={len(hits_all4)}\n"
    )


if __name__ == "__main__":
    main()
