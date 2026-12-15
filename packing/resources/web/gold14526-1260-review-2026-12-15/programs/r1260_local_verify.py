#!/usr/bin/env python3
"""Clean-room independent verification of Claim B (local isolation of Ellsworth's n = 28 packing).

Uses ONLY the mathematical specifications in restricted28.md and local-proof.md, the data in
dual.json and rational.json, and our frozen clean-room r1260_local.py library.
Written BEFORE reading local.py, exact28.py, or any other producer source code.
"""

from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
import json
from pathlib import Path
import sys
import yaml

from r1260_local import (
    RInterval,
    SquarePoseIV,
    isolate_unique_root,
    verify_packing_feasibility,
)


@dataclass
class ContactRow:
    kind: str  # "wall" or "pair"
    sq_i: int
    sq_j: int  # -1 for wall
    owners: tuple[str, ...]  # ("i",), ("j",), or ("i", "j")
    nx: RInterval
    ny: RInterval
    px: RInterval
    py: RInterval
    coeffs: list[RInterval]  # length 84 for (vx_0, vy_0, z_0, ...)
    worst_nontight_gap: float  # for pair contacts


def build_ellsworth_poses() -> tuple[RInterval, RInterval, list[SquarePoseIV], dict[str, object]]:
    # 1. Unique root t* of f(t) = t^6 + 8t^5 - 13t^4 - 4t^3 + 3t^2 - 4t + 1 in (0.27, 0.271)
    f_coeffs = [1, -4, 3, -4, -13, 8, 1]
    t_iv = isolate_unique_root(f_coeffs, Fraction(27, 100), Fraction(271, 1000), tol=Fraction(1, 10**65))
    t2 = t_iv.sqr()
    one = RInterval.exact(1)
    c_iv = ((one - t2) / (one + t2)).trim(240)
    s_iv = ((2 * t_iv) / (one + t2)).trim(240)
    t3 = (t2 * t_iv).trim(240)
    t4 = (t2 * t2).trim(240)
    L_from_t = (2 * (t4 + 3 * t3 - 4 * t2 - t_iv + 3) / (one - t2).sqr()).trim(240)

    # Cross-check with Ellsworth's minimal polynomial P(s)
    P_coeffs = [-1615, 882, 1025, -812, 212, -24, 1]
    L_from_P = isolate_unique_root(
        P_coeffs,
        Fraction(582444461667405, 10**14),
        Fraction(582444461667406, 10**14),
        tol=Fraction(1, 10**65),
    )
    overlap_lo = max(L_from_t.lo, L_from_P.lo)
    overlap_hi = min(L_from_t.hi, L_from_P.hi)
    if overlap_lo > overlap_hi:
        raise RuntimeError("L_from_t and L_from_P intervals do not overlap!")
    L_iv = RInterval(overlap_lo, overlap_hi)

    a_iv = (Fraction(1, 2) + c_iv + 2 * s_iv).trim(240)
    b_iv = (c_iv * L_iv - 3 * c_iv - Fraction(1, 2) - s_iv).trim(240)
    H_iv = (s_iv * L_iv + b_iv - 1).trim(240)

    def uv_to_xy(U: RInterval, V: RInterval) -> tuple[RInterval, RInterval]:
        return ((c_iv * U - s_iv * V).trim(240), (s_iv * U + c_iv * V).trim(240))

    local_group0 = [
        (RInterval.exact(Fraction(1, 2)), RInterval.exact(Fraction(1, 2)), RInterval.exact(1), RInterval.exact(0)),
        (RInterval.exact(Fraction(1, 2)), RInterval.exact(Fraction(3, 2)), RInterval.exact(1), RInterval.exact(0)),
        (RInterval.exact(Fraction(3, 2)), RInterval.exact(Fraction(1, 2)), RInterval.exact(1), RInterval.exact(0)),
        (RInterval.exact(Fraction(5, 2)), RInterval.exact(Fraction(1, 2)), RInterval.exact(1), RInterval.exact(0)),
        (*uv_to_xy(a_iv, b_iv), c_iv, s_iv),
        (*uv_to_xy(a_iv + 1, a_iv + 2 - s_iv * L_iv), c_iv, s_iv),
        (*uv_to_xy(H_iv, a_iv + 3 - s_iv * L_iv), c_iv, s_iv),
    ]
    poses: list[SquarePoseIV] = []
    for g in range(4):
        for lx, ly, lc, ls in local_group0:
            if g == 0:
                x, y = lx, ly
            elif g == 1:
                x, y = (L_iv - ly).trim(240), lx
            elif g == 2:
                x, y = (L_iv - lx).trim(240), (L_iv - ly).trim(240)
            else:
                x, y = ly, (L_iv - lx).trim(240)
            poses.append(SquarePoseIV(x, y, lc, ls))

    meta = {
        "t_star_float": float(t_iv.mid),
        "t_star_width": float(t_iv.width),
        "L_star_float": float(L_iv.mid),
        "L_star_width": float(L_iv.width),
        "L_from_t_matches_L_from_P": True,
    }
    return t_iv, L_iv, poses, meta


def enumerate_contacts(L_iv: RInterval, poses: list[SquarePoseIV]) -> list[ContactRow]:
    tol = Fraction(1, 10**40)
    z0 = RInterval.exact(0)
    rows: list[ContactRow] = []

    # 1. Wall contacts: outward normal n of wall; linear form -n . (v_i + z_i J u_i) >= -0.4 z_i^2
    # Wait: check vertex ordering for each square & wall: left, bottom, right, top (matches dual[0], dual[1]!)
    for i, p in enumerate(poses):
        ui, vi = (p.c, p.s), (-p.s, p.c)
        verts = [
            (p.x + (sx * ui[0] + sy * vi[0]) * Fraction(1, 2),
             p.y + (sx * ui[1] + sy * vi[1]) * Fraction(1, 2))
            for sx in (-1, 1) for sy in (-1, 1)
        ]
        for nx_i, ny_i, rhs in [
            (-1, 0, RInterval.exact(0)),
            (0, -1, RInterval.exact(0)),
            (1, 0, L_iv),
            (0, 1, L_iv),
        ]:
            nx = RInterval.exact(nx_i)
            ny = RInterval.exact(ny_i)
            for vx, vy in verts:
                gap = rhs - (vx * nx + vy * ny)
                if gap.lo <= tol and gap.hi >= -tol:
                    ux = vx - p.x
                    uy = vy - p.y
                    # J u = (-uy, ux); -n . (v + z J u) = (-nx)*vx + (-ny)*vy + (-n . J u)*z
                    jux, juy = -uy, ux
                    coeff_z = -(nx * jux + ny * juy)
                    vec = [z0] * 84
                    vec[3 * i] = -nx
                    vec[3 * i + 1] = -ny
                    vec[3 * i + 2] = coeff_z.trim(220)
                    rows.append(ContactRow("wall", i, -1, ("i",), nx, ny, vx, vy, vec, -999.0))

    # 2. Pair contacts where all tight directions are identical and all other gaps < -0.136
    for i in range(28):
        pi = poses[i]
        ui, vi = (pi.c, pi.s), (-pi.s, pi.c)
        for j in range(i + 1, 28):
            pj = poses[j]
            uj, vj = (pj.c, pj.s), (-pj.s, pj.c)
            dx, dy = pj.x - pi.x, pj.y - pi.y
            cands = [
                ("i", ui), ("i", (-ui[0], -ui[1])), ("i", vi), ("i", (-vi[0], -vi[1])),
                ("j", uj), ("j", (-uj[0], -uj[1])), ("j", vj), ("j", (-vj[0], -vj[1])),
            ]
            gaps = []
            for owner, (nx, ny) in cands:
                hi_n = ((ui[0] * nx + ui[1] * ny).abs() + (vi[0] * nx + vi[1] * ny).abs()) * Fraction(1, 2)
                hj_n = ((uj[0] * nx + uj[1] * ny).abs() + (vj[0] * nx + vj[1] * ny).abs()) * Fraction(1, 2)
                gaps.append((owner, nx, ny, dx * nx + dy * ny - hi_n - hj_n))
            tight = [x for x in gaps if x[3].lo <= tol and x[3].hi >= -tol]
            if not tight:
                continue
            n0x, n0y = tight[0][1], tight[0][2]
            if not all(((x[1] - n0x).abs() + (x[2] - n0y).abs()).hi < tol for x in tight[1:]):
                continue
            nontight = [x for x in gaps if not (x[3].lo <= tol and x[3].hi >= -tol)]
            worst_nt = max(x[3].hi for x in nontight)
            if worst_nt >= Fraction(-136, 1000):
                continue
            owners = tuple(sorted({x[0] for x in tight}))
            verts_i = [
                (pi.x + (sx * ui[0] + sy * vi[0]) * Fraction(1, 2),
                 pi.y + (sx * ui[1] + sy * vi[1]) * Fraction(1, 2))
                for sx in (-1, 1) for sy in (-1, 1)
            ]
            verts_j = [
                (pj.x + (sx * uj[0] + sy * vj[0]) * Fraction(1, 2),
                 pj.y + (sx * uj[1] + sy * vj[1]) * Fraction(1, 2))
                for sx in (-1, 1) for sy in (-1, 1)
            ]
            pts = []
            for vx, vy in verts_i:
                du = ((vx - pj.x) * uj[0] + (vy - pj.y) * uj[1]).abs() - Fraction(1, 2)
                dv = ((vx - pj.x) * vj[0] + (vy - pj.y) * vj[1]).abs() - Fraction(1, 2)
                if du.lo <= tol and dv.lo <= tol:
                    pts.append((vx, vy))
            for vx, vy in verts_j:
                du = ((vx - pi.x) * ui[0] + (vy - pi.y) * ui[1]).abs() - Fraction(1, 2)
                dv = ((vx - pi.x) * vi[0] + (vy - pi.y) * vi[1]).abs() - Fraction(1, 2)
                if du.lo <= tol and dv.lo <= tol:
                    if not any((vx - px).abs().hi < tol and (vy - py).abs().hi < tol for px, py in pts):
                        pts.append((vx, vy))
            for px, py in pts:
                # Verify exact containment & contact side n . u_i = 1/2 (if 'i' in owners) or (-n).u_j = 1/2 (if 'j' in owners)
                uix, uiy = px - pi.x, py - pi.y
                ujx, ujy = px - pj.x, py - pj.y
                if "i" in owners:
                    chk = (n0x * uix + n0y * uiy) - Fraction(1, 2)
                    assert chk.lo <= tol and chk.hi >= -tol, f"n.u_i != 1/2 for ({i},{j})"
                if "j" in owners:
                    chk = (-(n0x * ujx + n0y * ujy)) - Fraction(1, 2)
                    assert chk.lo <= tol and chk.hi >= -tol, f"-n.u_j != 1/2 for ({i},{j})"
                # A_p q = n . (v_j - v_i + z_j J u_j - z_i J u_i)
                vec = [z0] * 84
                vec[3 * i] = (-n0x).trim(220)
                vec[3 * i + 1] = (-n0y).trim(220)
                vec[3 * i + 2] = (-(n0x * (-uiy) + n0y * uix)).trim(220)
                vec[3 * j] = n0x.trim(220)
                vec[3 * j + 1] = n0y.trim(220)
                vec[3 * j + 2] = (n0x * (-ujy) + n0y * ujx).trim(220)
                rows.append(ContactRow("pair", i, j, owners, n0x, n0y, px, py, vec, float(worst_nt)))
    return rows


def match_rows_to_dual(rows: list[ContactRow], dual_int: list[list[int]]) -> list[ContactRow]:
    """Match clean-room enumerated contact rows to the 116 columns of dual.json via a 1-to-1 bijection.

    The bijection is discovered using Y^+ [I; -I] (purely to undo arbitrary vertex/pair enumeration order);
    all mathematical verification runs in exact RInterval/Fraction arithmetic afterward.
    """
    import numpy as np

    m = len(rows)
    assert m == 116 and len(dual_int) == 168 and all(len(r) == 116 for r in dual_int)
    Y = np.array(dual_int, dtype=np.float64) * 1e-12
    Z = np.vstack([np.eye(84), -np.eye(84)])
    A_rec, *_ = np.linalg.lstsq(Y, Z, rcond=None)
    A_mine = np.array([[float(c.mid) for c in r.coeffs] for r in rows], dtype=np.float64)

    perm: list[int] = []
    used: set[int] = set()
    for idx in range(116):
        dists = np.max(np.abs(A_mine - A_rec[idx]), axis=1)
        j = int(np.argmin(dists))
        if float(dists[j]) > 1e-9 or j in used:
            raise RuntimeError(f"Failed unique bijection at col {idx}: min_dist={float(dists[j])}")
        perm.append(j)
        used.add(j)
    return [rows[j] for j in perm]


def verify_exact_ya(ordered_rows: list[ContactRow], dual_int: list[list[int]]) -> dict[str, object]:
    """Exact RInterval verification of Y >= 0 and ||(Y A)_r - (+/- e_k)||_1 <= 1e-6 for all 168 rows."""
    scale = Fraction(1, 10**12)
    # Check nonnegativity
    neg_count = 0
    for row in dual_int:
        for v in row:
            if not isinstance(v, int) or v < 0:
                neg_count += 1
    if neg_count > 0:
        return {"ok": False, "error": "NEGATIVE_OR_NONINT_MULTIPLIER", "neg_count": neg_count}

    worst_l1_hi = Fraction(0)
    worst_row = -1
    for ridx in range(168):
        targ_k = ridx % 84
        targ_s = Fraction(1) if ridx < 84 else Fraction(-1)
        acc = [RInterval.exact(0) for _ in range(84)]
        drow = dual_int[ridx]
        for cidx, w_int in enumerate(drow):
            if w_int == 0:
                continue
            w = Fraction(w_int) * scale
            ar = ordered_rows[cidx].coeffs
            for l in range(84):
                if ar[l].lo != 0 or ar[l].hi != 0:
                    acc[l] = acc[l] + ar[l] * w
        acc[targ_k] = acc[targ_k] - targ_s
        l1_hi = sum((a.max_abs() for a in acc), Fraction(0))
        if l1_hi > worst_l1_hi:
            worst_l1_hi = l1_hi
            worst_row = ridx

    ok = worst_l1_hi <= Fraction(1, 10**6)
    return {
        "ok": ok,
        "all_multipliers_nonneg_int": True,
        "worst_row_l1_hi_float": float(worst_l1_hi),
        "worst_row_index": worst_row,
        "threshold": 1e-6,
    }


def run_lambda_contraction(
    ordered_rows: list[ContactRow],
    dual_int: list[list[int]],
    r0: Fraction,
    b0: Fraction,
    l1_bound: Fraction,
    max_rounds: int = 40,
) -> dict[str, object]:
    """Exact Fraction verification of the lambda-contraction contradiction proof."""
    # First check separating-axis persistence bound: 2*sqrt(2)*r0 + (sqrt(2)+1)*b0 < min(-worst_nontight)
    # Use exact rational upper bounds sqrt(2) < 141421357/100000000
    s2_ub = Fraction(141421357, 100000000)
    axis_shift_ub = 2 * s2_ub * r0 + (s2_ub + 1) * b0
    worst_nt = max(row.worst_nontight_gap for row in ordered_rows if row.kind == "pair")
    # Also check exact RInterval persistence margin: worst_nt < -axis_shift_ub
    if axis_shift_ub >= Fraction(-worst_nt) - Fraction(1, 10**9):
        return {
            "ok": False,
            "error": "AXIS_PERSISTENCE_FAILED",
            "axis_shift_ub": float(axis_shift_ub),
            "worst_nontight_gap": worst_nt,
        }

    # Check sqrt(1 + b0^2)/sqrt(2) <= 72/100 (exact square check: (1 + b0^2)/2 <= (72/100)^2)
    c_rot = Fraction(72, 100)
    if (1 + b0 * b0) * 10000 > 2 * 72 * 72:
        return {"ok": False, "error": "ROT_CONST_EXCEEDED"}

    # Precompute |Jn_x| and |Jn_y| upper bounds for each pair row: Jn = (-ny, nx)
    jnx_ub = [row.ny.max_abs() for row in ordered_rows]
    jny_ub = [row.nx.max_abs() for row in ordered_rows]

    scale = Fraction(1, 10**12)
    K0 = [r0 if (k % 3 != 2) else b0 for k in range(84)]
    K = list(K0)
    history = []

    for rnd in range(1, max_rounds + 1):
        # Compute exact quadratic error upper bound B_m(K) for each of the 116 rows
        B: list[Fraction] = []
        for m, row in enumerate(ordered_rows):
            if row.kind == "wall":
                zi = K[3 * row.sq_i + 2]
                # Exact bound z_i^2 / (2*sqrt(2)) <= (4/10) * z_i^2 (since 1/(2*sqrt(2)) = 0.35355 < 0.4)
                B.append(Fraction(4, 10) * zi * zi)
            else:
                i, j = row.sq_i, row.sq_j
                zi = K[3 * i + 2]
                zj = K[3 * j + 2]
                # |Jn . (v_j - v_i)| <= |Jn_x|*(Kx_i + Kx_j) + |Jn_y|*(Ky_i + Ky_j)
                tang = jnx_ub[m] * (K[3 * i] + K[3 * j]) + jny_ub[m] * (K[3 * i + 1] + K[3 * j + 1])
                b_cands = []
                if "i" in row.owners:
                    b_cands.append(zi * tang + c_rot * (zi * zj + zj * zj / 2))
                if "j" in row.owners:
                    b_cands.append(zj * tang + c_rot * (zi * zj + zi * zi / 2))
                B.append(max(b_cands))

        k_inf = max(K)
        lin_term = l1_bound * k_inf
        trim_scale = 1 << 80
        K_next = []
        for k in range(84):
            # Evaluate both +e_k (row k) and -e_k (row 84+k)
            val_pos = sum((Fraction(w) * scale * B[m] for m, w in enumerate(dual_int[k]) if w), Fraction(0))
            val_neg = sum((Fraction(w) * scale * B[m] for m, w in enumerate(dual_int[84 + k]) if w), Fraction(0))
            ub = max(val_pos, val_neg) + lin_term
            # Outwardly (upward) round ub to 2^-80 so denominators stay bounded while remaining a strict upper bound!
            ub_ceil = Fraction(-((-ub.numerator * trim_scale) // ub.denominator), trim_scale)
            K_next.append(min(K[k], ub_ceil))

        max_ratio = max(K_next[k] / K0[k] for k in range(84))
        history.append({
            "round": rnd,
            "max_ratio_vs_K0": float(max_ratio),
            "max_K_next": float(max(K_next)),
        })
        K = K_next
        if max_ratio < 1:
            return {
                "ok": True,
                "rounds": rnd,
                "final_max_ratio_vs_K0": float(max_ratio),
                "axis_shift_ub": float(axis_shift_ub),
                "worst_nontight_gap": worst_nt,
                "history": history,
            }

    return {"ok": False, "error": "DID_NOT_CONTRACT", "history": history}


def main() -> int:
    src_dir = Path("/Volumes/spud-ext3/tmp/review-1260/unpacked/n28")
    wit_path = Path("/Volumes/spud-ext3/squares-intake-2026-12-14/worktrees/pr-review-1260/packing/witnesses/known-best/n-028.yaml")
    out_path = Path(sys.argv[1]) if len(sys.argv) > 1 else None

    t_iv, L_iv, poses, alg_meta = build_ellsworth_poses()
    feas = verify_packing_feasibility(L_iv, poses)

    # Identity vs W-known-best-n028
    wit = yaml.safe_load(wit_path.read_text(encoding="utf-8"))["witness"]
    w_centers = [(Fraction(s["center"][0]), Fraction(s["center"][1])) for s in wit["squares"]]
    Lmid = L_iv.mid
    best_sym = None
    for fx in (False, True):
        for fy in (False, True):
            for sw in (False, True):
                pts = []
                for p in poses:
                    x, y = p.x.mid, p.y.mid
                    if fx: x = Lmid - x
                    if fy: y = Lmid - y
                    if sw: x, y = y, x
                    pts.append((x, y))
                max_d = max(min(max(abs(float(wx - px)), abs(float(wy - py))) for px, py in pts) for wx, wy in w_centers)
                if best_sym is None or max_d < best_sym[0]:
                    best_sym = (max_d, fx, fy, sw)

    # Check rational.json feasibility too!
    rat = json.loads((src_dir / "rational.json").read_text(encoding="utf-8"))
    rat_side = RInterval.exact(Fraction(rat["side"]))
    rat_poses = [
        SquarePoseIV(
            RInterval.exact(Fraction(sq[0])),
            RInterval.exact(Fraction(sq[1])),
            RInterval.exact(Fraction(sq[2])),
            RInterval.exact(Fraction(sq[3])),
        )
        for sq in rat["squares"]
    ]
    rat_feas = verify_packing_feasibility(rat_side, rat_poses, active_tol=Fraction(0))

    rows = enumerate_contacts(L_iv, poses)
    dual_int = json.loads((src_dir / "dual.json").read_text(encoding="utf-8"))
    ordered_rows = match_rows_to_dual(rows, dual_int)
    ya_res = verify_exact_ya(ordered_rows, dual_int)

    # Check all 5 claimed neighbourhoods from local-proof.md
    boxes = [
        ("0.022_0.022", Fraction(22, 1000), Fraction(22, 1000), 19),
        ("0.030_0.020", Fraction(30, 1000), Fraction(20, 1000), 11),
        ("0.035_0.015", Fraction(35, 1000), Fraction(15, 1000), 5),
        ("0.040_0.005", Fraction(40, 1000), Fraction(5, 1000), 3),
        ("0.010_0.025", Fraction(10, 1000), Fraction(25, 1000), 10),
    ]
    box_results = {}
    all_boxes_ok = True
    for name, r0, b0, claimed_rounds in boxes:
        res = run_lambda_contraction(ordered_rows, dual_int, r0, b0, l1_bound=Fraction(1, 10**6))
        res["claimed_rounds"] = claimed_rounds
        box_results[name] = res
        if not res["ok"]:
            all_boxes_ok = False

    # K6 negative controls on Claim B
    # K6a: negate one nonzero dual multiplier
    bad_neg = [list(r) for r in dual_int]
    bad_neg[0][0] = -bad_neg[0][0]
    k6a = verify_exact_ya(ordered_rows, bad_neg)
    # K6b: zero out one dual row
    bad_zero = [list(r) for r in dual_int]
    bad_zero[0] = [0] * 116
    k6b = verify_exact_ya(ordered_rows, bad_zero)
    # K6c: perturb square 0 center left by 1e-6 (breaks left wall feasibility)
    bad_poses = list(poses)
    bad_poses[0] = SquarePoseIV(poses[0].x - Fraction(1, 10**6), poses[0].y, poses[0].c, poses[0].s)
    k6c = verify_packing_feasibility(L_iv, bad_poses)
    # K6d: oversized neighbourhood (0.050, 0.050)
    k6d = run_lambda_contraction(ordered_rows, dual_int, Fraction(50, 1000), Fraction(50, 1000), l1_bound=Fraction(1, 10**6))

    controls = {
        "K6a_negate_dual_refused": not k6a["ok"],
        "K6b_zero_dual_row_refused": not k6b["ok"],
        "K6c_perturb_pose_refused": not k6c["ok"],
        "K6d_oversized_box_refused": not k6d["ok"],
        "all_refused": (not k6a["ok"]) and (not k6b["ok"]) and (not k6c["ok"]) and (not k6d["ok"]),
    }

    report = {
        "ok": feas["ok"] and rat_feas["ok"] and ya_res["ok"] and all_boxes_ok and controls["all_refused"],
        "algebraic_reconstruction": alg_meta,
        "exact_feasibility": feas,
        "identity_vs_W_known_best_n028": {
            "max_center_diff": best_sym[0],
            "symmetry_flip_x_flip_y_swap": list(best_sym[1:]),
        },
        "rational_json_exact_feasibility": {
            "ok": rat_feas["ok"],
            "side_float": float(rat_side.mid),
            "side_minus_L_star": float(rat_side.mid - L_iv.mid),
            "wall_tests": rat_feas["wall_tests"],
            "pair_tests": rat_feas["pair_tests"],
        },
        "contact_counts": {
            "total_rows": len(rows),
            "wall_rows": sum(1 for r in rows if r.kind == "wall"),
            "pair_rows": sum(1 for r in rows if r.kind == "pair"),
            "worst_nontight_axis_gap": max(r.worst_nontight_gap for r in rows if r.kind == "pair"),
        },
        "dual_verification": ya_res,
        "neighbourhood_proofs": box_results,
        "K6_negative_controls": controls,
    }
    text = json.dumps(report, indent=2)
    if out_path:
        out_path.write_text(text + "\n", encoding="utf-8")
    else:
        print(text)
    return 0 if report["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
