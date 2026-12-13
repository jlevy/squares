"""Validation addendum (2026-12-13) for #1223 at n = 206 (bead think-k9ui, H7).

Clean-room 640-bit outward-rounded interval verification of the explicit neighbourhood
claim of `n206/UNRESTRICTED206.md`:

    Every packing of 206 unit squares in [0, L]^2 whose centres are within DC = 10^-9
    and whose half-angle tangents t = tan(theta/2) are within DT = 10^-11 of the
    algebraic reference packing (`model206.json`, side L_0) satisfies L >= L_0.

Reads ONLY `model206.json` as data (imports nothing from `n206/unrestricted206.py` or any
other archive program). Every decision step uses pure standard-library exact rational and
640-bit outward-rounded interval arithmetic (`r1223_model.Iv`, `Poly`, `r1223_root`,
`r1223_geometry`). SciPy/HiGHS is used only to propose a square positive-multiplier basis
and floating-point preconditioner, which are then certified independently in interval
arithmetic over the full (DC, DT) neighbourhood.

Usage:
    packing/.venv/bin/python3 -I -B val_n206_h7.py ARCHIVE_DIR OUT_DIR
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
import time
from fractions import Fraction
from pathlib import Path

PROGRAMS_DIR = Path(__file__).resolve().parent.parent / "programs"
sys.path.insert(0, str(PROGRAMS_DIR))

import r1223_geometry as geometry  # noqa: E402
import r1223_root as root  # noqa: E402
from r1223_model import PREC, Iv, Model, Poly, Span  # noqa: E402

HALF = Fraction(1, 2)


def frame_uv_iv(t: Iv) -> tuple[tuple[Iv, Iv], tuple[Iv, Iv]]:
    """Outward-rounded basis vectors E(t), F(t) for half-angle tangent interval t."""
    t2 = t.sq()
    den = t2 + 1
    c = (1 - t2) / den
    s = (t * 2) / den
    return (c, s), (-s, c)


def frame_hat_poly(t: Poly) -> tuple[Poly, Poly, Poly, Poly, Poly]:
    t2 = t * t
    return t2 + 1, 1 - t2, t * 2, -(t * 2), 1 - t2


def pair_axis_gap_box(
    ca: tuple[Iv, Iv],
    ua: tuple[Iv, Iv],
    va: tuple[Iv, Iv],
    cb: tuple[Iv, Iv],
    ub: tuple[Iv, Iv],
    vb: tuple[Iv, Iv],
    k: int,
) -> tuple[Iv, Iv]:
    """Return (proj, gap) along axis k of square a over trial boxes."""
    ea = ua if k == 0 else va
    proj = ea[0] * (cb[0] - ca[0]) + ea[1] * (cb[1] - ca[1])
    eu = ea[0] * ub[0] + ea[1] * ub[1]
    ev = ea[0] * vb[0] + ea[1] * vb[1]
    gap = proj.abs() - Iv.of(HALF) - (eu.abs() + ev.abs()) * Iv.of(HALF)
    return proj, gap


def check_h7(
    model: Model,
    dc: Fraction,
    dt: Fraction,
    *,
    target_sign: int = 1,
    drop_row0: bool = False,
    root_steps: int = 12,
    radius_exp: int = 60,
) -> dict[str, object]:
    """Run the complete clean-room H7 verification (Sections 1-4) for box (dc, dt)."""
    t0 = time.process_time()
    refusals: list[str] = []

    # --- Reference packing (H1 + H2) --------------------------------------------------
    r = root.decide(model, None, Fraction(1, 10**radius_exp), steps=root_steps)
    if not r["krawczyk_ok"]:
        return {
            "certified": False,
            "stage": "reference_root",
            "refusals": [f"reference Krawczyk failed (worst ratio {r['krawczyk_worst_ratio']})"],
            "cpu_seconds": round(time.process_time() - t0, 2),
        }
    dec = geometry.decide(model, r["box"])
    if dec.refusals:
        return {
            "certified": False,
            "stage": "reference_geometry",
            "refusals": dec.refusals[:10],
            "cpu_seconds": round(time.process_time() - t0, 2),
        }
    geo = dec.geo
    rows_all = model.row_polys()
    span = Span([p for _, _, p in rows_all])
    if span.rank != len(model.red):
        return {
            "certified": False,
            "stage": "reference_span",
            "refusals": ["row span rank mismatch"],
            "cpu_seconds": round(time.process_time() - t0, 2),
        }

    # --- Build full trial-box enclosures for every square -----------------------------
    dc_iv = Iv.span(-dc, dc)
    dt_iv = Iv.span(-dt, dt)
    c_box: list[tuple[Iv, Iv]] = []
    t_box: list[Iv] = []
    u_box: list[tuple[Iv, Iv]] = []
    v_box: list[tuple[Iv, Iv]] = []
    for i in range(model.n):
        cx0, cy0 = geo.centre[i]
        c_box.append((cx0 + dc_iv, cy0 + dc_iv))
        ti0 = Iv.of(geo.frames[i].t)
        ti = ti0 + dt_iv
        t_box.append(ti)
        ui, vi = frame_uv_iv(ti)
        u_box.append(ui)
        v_box.append(vi)

    # --- Build independent-variable polynomials for all 15 rows + 82 tilted face bounds
    var_list: list[tuple] = [("L",)]
    var_idx: dict[tuple, int] = {("L",): 0}

    def var_poly(key: tuple) -> Poly:
        if key not in var_idx:
            var_idx[key] = len(var_list)
            var_list.append(key)
        return Poly.var(var_idx[key])

    def nominal_upright_poly(sq: int) -> tuple[Poly | None, Poly | None]:
        out: list[Poly | None] = []
        for ax in (0, 1):
            slot, dd = model.terms[2 * sq + ax]
            if slot == -1:
                out.append(Poly.const(Fraction(dd, 2)))
            elif slot == 0:
                out.append(var_poly(("L",)) + Fraction(dd, 2))
            else:
                out.append(None)
        return out[0], out[1]

    g_polys: list[Poly] = []
    g_meta: list[dict[str, object]] = []

    for ridx, (kind, meta, _) in enumerate(rows_all):
        if drop_row0 and ridx == 0:
            continue
        if kind == "wall":
            sq, ax, side, sg = meta
            t = var_poly(("t", sq))
            d_p, u1, u2, v1, v2 = frame_hat_poly(t)
            a_p, b_p = var_poly(("a", sq)), var_poly(("b", sq))
            c_p = (a_p * u1 + b_p * v1) if ax == 0 else (a_p * u2 + b_p * v2)
            dist = c_p if side == 0 else var_poly(("L",)) * d_p - c_p
            poly = dist * 2 - (1 - t * t) - t * (2 * sg)
            g_polys.append(poly)
            g_meta.append({"kind": "wall", "row": ridx, "meta": list(meta)})
        else:
            sq_i, sq_j, k, w, sc, ss = meta
            fi, fj = model.frames[sq_i], model.frames[sq_j]
            if fi == 0:
                cxi, cyi = nominal_upright_poly(sq_i)
                ci = cxi if k == 0 else cyi
                assert ci is not None
                tj = var_poly(("t", sq_j))
                dj, uj1, uj2, vj1, vj2 = frame_hat_poly(tj)
                aj, bj = var_poly(("a", sq_j)), var_poly(("b", sq_j))
                cj = (aj * uj1 + bj * vj1) if k == 0 else (aj * uj2 + bj * vj2)
                p_proj = cj - dj * ci
                poly = p_proj * (2 * w) - dj - (1 - tj * tj) * sc - (tj * 2) * ss
                g_polys.append(poly)
                g_meta.append({"kind": "upright_normal", "row": ridx, "meta": list(meta)})
            elif fj == 0:
                cxj, cyj = nominal_upright_poly(sq_j)
                assert cxj is not None and cyj is not None
                ti = var_poly(("t", sq_i))
                di, ui1, ui2, vi1, vi2 = frame_hat_poly(ti)
                e1, e2 = (ui1, ui2) if k == 0 else (vi1, vi2)
                loc_i = var_poly(("a", sq_i)) if k == 0 else var_poly(("b", sq_i))
                p_proj = e1 * cxj + e2 * cyj - di * loc_i
                poly = p_proj * (2 * w) - di - ui1 * sc - vi1 * ss
                g_polys.append(poly)
                g_meta.append({"kind": "tilted_normal", "row": ridx, "meta": list(meta)})
            else:
                ti, tj = var_poly(("t", sq_i)), var_poly(("t", sq_j))
                di, ui1, ui2, vi1, vi2 = frame_hat_poly(ti)
                dj, uj1, uj2, vj1, vj2 = frame_hat_poly(tj)
                e1, e2 = (ui1, ui2) if k == 0 else (vi1, vi2)
                loc_i = var_poly(("a", sq_i)) if k == 0 else var_poly(("b", sq_i))
                aj, bj = var_poly(("a", sq_j)), var_poly(("b", sq_j))
                p_proj = (
                    aj * (e1 * uj1 + e2 * uj2) + bj * (e1 * vj1 + e2 * vj2) - di * dj * loc_i
                )
                c_rel = ui1 * uj1 + ui2 * uj2
                s_rel = vi1 * uj1 + vi2 * uj2
                poly = p_proj * (2 * w) - di * dj - c_rel * sc - s_rel * ss
                g_polys.append(poly)
                g_meta.append({"kind": "tilted_tilted", "row": ridx, "meta": list(meta)})

    tilted_frames = {38, 41, 43}
    for fc in dec.faces:
        sq_i, sq_j, k, sig = fc["i"], fc["j"], fc["axis"], fc["sigma"]
        if model.frames[sq_i] not in tilted_frames or model.frames[sq_i] != model.frames[sq_j]:
            continue
        if sig == -1:
            sq_i, sq_j = sq_j, sq_i
        fslot = model.frames[sq_i]
        t_ref = r["centre"][model.var[fslot]]
        d_ref = Fraction(2, 1) / (1 + t_ref * t_ref)
        if k == 0:
            vi_ref, vj_ref = geo.local[sq_i][1].mid(), geo.local[sq_j][1].mid()
            ui_p, uj_p = var_poly(("a", sq_i)), var_poly(("a", sq_j))
        else:
            vi_ref, vj_ref = -geo.local[sq_i][0].mid(), -geo.local[sq_j][0].mid()
            ui_p, uj_p = var_poly(("b", sq_i)), var_poly(("b", sq_j))
        w_lo = max(vi_ref, vj_ref) - HALF + Fraction(1, 10000)
        w_hi = min(vi_ref, vj_ref) + HALF - Fraction(1, 10000)
        if not w_lo < w_hi:
            continue
        ti_p, tj_p = var_poly(("t", sq_i)), var_poly(("t", sq_j))
        for tag, w_val in (("lo", w_lo), ("hi", w_hi)):
            poly = uj_p - ui_p - 1 - (tj_p - ti_p) * (w_val * d_ref)
            g_polys.append(poly)
            g_meta.append(
                {
                    "kind": "parallel_affine",
                    "i": sq_i,
                    "j": sq_j,
                    "axis": k,
                    "frame_slot": fslot,
                    "tag": tag,
                    "w": w_val,
                    "t_ref": t_ref,
                    "d_ref": d_ref,
                }
            )

    # --- Reference enclosure for independent variables --------------------------------
    x0_iv: dict[int, Iv] = {}
    x_sec4_box: dict[int, Iv] = {}
    for idx, key in enumerate(var_list):
        if key == ("L",):
            x0_iv[idx] = geo.L
            x_sec4_box[idx] = geo.L
        elif key[0] == "t":
            iv0 = r["box"][model.var[model.frames[key[1]]]]
            x0_iv[idx] = iv0
            x_sec4_box[idx] = iv0 + dt_iv
        elif key[0] == "a":
            iv0 = geo.local[key[1]][0]
            x0_iv[idx] = iv0
            x_sec4_box[idx] = iv0
        elif key[0] == "b":
            iv0 = geo.local[key[1]][1]
            x0_iv[idx] = iv0
            x_sec4_box[idx] = iv0

    # --- Propose a square positive-multiplier system via SciPy LP (untrusted hint) ----
    import numpy as np
    from scipy.optimize import linprog

    n_vars = len(var_list)
    n_rows = len(g_polys)
    jac0 = np.zeros((n_rows, n_vars))
    x0_flt = {k: float(val.mid()) for k, val in x0_iv.items()}
    for ri, p in enumerate(g_polys):
        for cj in p.variables():
            jac0[ri, cj] = float(p.deriv(cj).eval(x0_flt, one=1.0))
    rhs_e = np.zeros(n_vars)
    rhs_e[0] = float(target_sign)
    lp = linprog(np.ones(n_rows), A_eq=jac0.T, b_eq=rhs_e, bounds=[(0, None)] * n_rows, method="highs")
    if lp.status != 0:
        return {
            "certified": False,
            "stage": "proposal_lp",
            "refusals": [f"proposer LP infeasible (status {lp.status})"],
            "cpu_seconds": round(time.process_time() - t0, 2),
        }
    active = [k for k in range(n_rows) if lp.x[k] > 1e-12]
    active_vars = sorted({c for k in active for c in g_polys[k].variables()})
    if len(active) != len(active_vars) or active_vars[0] != 0:
        return {
            "certified": False,
            "stage": "proposal_square",
            "refusals": [f"active system {len(active)}x{len(active_vars)} not square"],
            "cpu_seconds": round(time.process_time() - t0, 2),
        }
    dim = len(active)

    # ==================================================================================
    # SECTION 1: Separating-axis persistence over the full (DC, DT) trial box
    # ==================================================================================
    sec1_records: list[dict[str, object]] = []
    for g_idx in active:
        meta = g_meta[g_idx]
        kind = meta["kind"]
        if kind == "parallel_affine":
            continue
        if kind == "wall":
            sq, ax, side, sg = meta["meta"]  # type: ignore[misc]
            ti = t_box[sq]
            one_m = 1 - ti.sq()
            if not (one_m.pos() and ti.sign() == sg):
                refusals.append(f"sec1 wall row {meta['row']}: angle signs not preserved on box")
            sec1_records.append(
                {
                    "row": meta["row"],
                    "kind": "wall",
                    "square": sq,
                    "signs_preserved": bool(one_m.pos() and ti.sign() == sg),
                }
            )
            continue
        sq_i, sq_j, k, w, sc, ss = meta["meta"]  # type: ignore[misc]
        # Evaluate all 4 separating axes on the full (DC, DT) trial box
        axes = [
            (sq_i, 0, sq_j, pair_axis_gap_box(c_box[sq_i], u_box[sq_i], v_box[sq_i], c_box[sq_j], u_box[sq_j], v_box[sq_j], 0)),
            (sq_i, 1, sq_j, pair_axis_gap_box(c_box[sq_i], u_box[sq_i], v_box[sq_i], c_box[sq_j], u_box[sq_j], v_box[sq_j], 1)),
            (sq_j, 0, sq_i, pair_axis_gap_box(c_box[sq_j], u_box[sq_j], v_box[sq_j], c_box[sq_i], u_box[sq_i], v_box[sq_i], 0)),
            (sq_j, 1, sq_i, pair_axis_gap_box(c_box[sq_j], u_box[sq_j], v_box[sq_j], c_box[sq_i], u_box[sq_i], v_box[sq_i], 1)),
        ]
        alt_max_hi = None
        sel_proj_sign = None
        for own, ax_k, _, (proj_iv, gap_iv) in axes:
            if own == sq_i and ax_k == k:
                sel_proj_sign = proj_iv.sign()
            else:
                alt_max_hi = gap_iv.hi_f() if alt_max_hi is None else max(alt_max_hi, gap_iv.hi_f())
                if not gap_iv.neg():
                    refusals.append(
                        f"sec1 row {meta['row']} pair ({sq_i},{sq_j}): alternative axis ({own},{ax_k}) not strictly negative ({gap_iv!r})"
                    )
        if sel_proj_sign != w:
            refusals.append(f"sec1 row {meta['row']}: selected axis projection sign not {w}")
        # Check relative cos/sin signs on the trial box
        cos_iv = u_box[sq_i][0] * u_box[sq_j][0] + u_box[sq_i][1] * u_box[sq_j][1]
        sin_iv = v_box[sq_i][0] * u_box[sq_j][0] + v_box[sq_i][1] * u_box[sq_j][1]
        if cos_iv.sign() != sc or sin_iv.sign() != ss:
            refusals.append(f"sec1 row {meta['row']}: relative trig signs not preserved on box")
        sec1_records.append(
            {
                "row": meta["row"],
                "kind": kind,
                "pair": [sq_i, sq_j],
                "worst_alt_gap_hi": float(alt_max_hi) if alt_max_hi is not None else None,
                "ok": sel_proj_sign == w
                and (alt_max_hi is not None and alt_max_hi < 0)
                and cos_iv.sign() == sc
                and sin_iv.sign() == ss,
            }
        )

    # ==================================================================================
    # SECTION 2: Replacing nearly upright chains by nominal wall bounds over (DC, DT)
    # ==================================================================================
    uprights = [i for i in range(model.n) if model.frames[i] == 0]
    t_up_iv = Iv.span(-dt, dt)
    (cos_up_iv, sin_up_iv), _ = frame_uv_iv(t_up_iv)
    tan_up_iv = sin_up_iv / cos_up_iv
    # Half transverse extent of opposite faces of a nearly upright square: (cos - |sin|) / 2
    face_half_iv = (cos_up_iv - sin_up_iv.abs()) * Iv.of(HALF)

    def verify_line_chain(
        term: int,
        ax: int,
        side: int,
        line_trans_iv: Iv,
    ) -> dict[str, object]:
        """Find and certify in Iv a chain of m upright squares from `term` to wall `side`
        along axis `ax` all strictly cut by the line at transverse coordinate `line_trans_iv`."""
        slot, dd = model.terms[2 * term + ax]
        if side == 0:
            if slot != -1 or dd <= 0 or dd % 2 != 1:
                refusals.append(f"sec2 term {term} ax {ax} side 0: not a low-wall nominal term")
                return {"ok": False}
            m_len = (dd + 1) // 2
        else:
            if slot != 0 or dd >= 0 or (-dd) % 2 != 1:
                refusals.append(f"sec2 term {term} ax {ax} side 1: not a high-wall nominal term")
                return {"ok": False}
            m_len = (-dd + 1) // 2

        c_term_ref = float(geo.centre[term][ax].mid())
        line_mid = float(line_trans_iv.mid())
        chain: list[int] = []
        for step in range(m_len):
            want = c_term_ref - step if side == 0 else c_term_ref + step
            best: tuple[float, int] | None = None
            for sq in uprights:
                cs = float(geo.centre[sq][ax].mid())
                if abs(cs - want) < 1e-6:
                    dist = abs(float(geo.centre[sq][1 - ax].mid()) - line_mid)
                    if best is None or dist < best[0]:
                        best = (dist, sq)
            if best is None:
                refusals.append(f"sec2 term {term} ax {ax} side {side}: missing step {step}")
                return {"ok": False}
            chain.append(best[1])

        # Certify in Iv over the full (DC, DT) box:
        # 1. Line strictly cuts both opposite faces of every square in the chain.
        # 2. Segment midpoints are strictly ordered along `ax`.
        min_trans_margin = None
        min_order_gap = None
        mids: list[Iv] = []
        for sq in chain:
            d_trans = (line_trans_iv - c_box[sq][1 - ax]).abs()
            margin = face_half_iv - d_trans
            min_trans_margin = (
                margin.lo_f() if min_trans_margin is None else min(min_trans_margin, margin.lo_f())
            )
            if not margin.pos():
                refusals.append(
                    f"sec2 term {term} sq {sq} ax {ax}: transverse margin not positive ({margin!r})"
                )
            shift = (line_trans_iv - c_box[sq][1 - ax]) * tan_up_iv
            mid_par = (c_box[sq][ax] - shift) if ax == 0 else (c_box[sq][ax] + shift)
            mids.append(mid_par)

        for idx_s in range(len(mids) - 1):
            # step 0 is terminal; for side==0, mids decrease toward 0; for side==1, mids increase toward L
            diff = (mids[idx_s] - mids[idx_s + 1]) if side == 0 else (mids[idx_s + 1] - mids[idx_s])
            min_order_gap = (
                diff.lo_f() if min_order_gap is None else min(min_order_gap, diff.lo_f())
            )
            if not diff.pos():
                refusals.append(
                    f"sec2 term {term} ax {ax}: chain order lost at step {idx_s} ({diff!r})"
                )

        return {
            "ok": (min_trans_margin is not None and min_trans_margin > 0)
            and (min_order_gap is None or min_order_gap > 0),
            "m": m_len,
            "chain": chain,
            "min_transverse_margin_lo": float(min_trans_margin) if min_trans_margin is not None else None,
            "min_order_gap_lo": float(min_order_gap) if min_order_gap is not None else None,
            "terminal_midpoint_iv": mids[0],
        }

    sec2_records: list[dict[str, object]] = []
    for g_idx in active:
        meta = g_meta[g_idx]
        kind = meta["kind"]
        if kind == "upright_normal":
            # Case 1: upright sq_i supplies normal k against tilted sq_j
            sq_i, sq_j, k, w, _, _ = meta["meta"]  # type: ignore[misc]
            side = 1 if w == -1 else 0
            # Determine touching vertex of tilted sq_j: minimal along w * axis_k(world)
            u_j, v_j = u_box[sq_j], v_box[sq_j]
            su = u_j[k].sign()
            sv = v_j[k].sign()
            if su is None or sv is None:
                refusals.append(f"sec2 case1 row {meta['row']}: vertex signs not certified")
                continue
            kap = (Fraction(-w * su, 2), Fraction(-w * sv, 2))
            p_x = c_box[sq_j][0] + u_j[0] * Iv.of(kap[0]) + v_j[0] * Iv.of(kap[1])
            p_y = c_box[sq_j][1] + u_j[1] * Iv.of(kap[0]) + v_j[1] * Iv.of(kap[1])
            p_par = p_x if k == 0 else p_y
            p_trans = p_y if k == 0 else p_x
            ch = verify_line_chain(sq_i, k, side, p_trans)
            if "terminal_midpoint_iv" in ch:
                mid0: Iv = ch.pop("terminal_midpoint_iv")  # type: ignore[assignment]
                # Vertex must lie strictly on the tilted side of the terminal segment midpoint
                v_beyond = (p_par - mid0) if side == 0 else (mid0 - p_par)
                if not v_beyond.pos():
                    refusals.append(
                        f"sec2 case1 row {meta['row']}: vertex not beyond terminal midpoint ({v_beyond!r})"
                    )
                ch["vertex_beyond_midpoint_lo"] = float(v_beyond.lo_f())
            sec2_records.append(
                {
                    "row": meta["row"],
                    "case": 1,
                    "upright_terminal": sq_i,
                    "tilted": sq_j,
                    "axis": k,
                    "side": side,
                    **ch,
                }
            )
        elif kind == "tilted_normal":
            # Case 2: tilted sq_i supplies normal k against upright sq_j
            sq_i, sq_j, k, w, _, _ = meta["meta"]  # type: ignore[misc]
            e_i = u_box[sq_i] if k == 0 else v_box[sq_i]
            n0 = e_i[0] * w
            n1 = e_i[1] * w
            s0, s1 = n0.sign(), n1.sign()
            if s0 is None or s1 is None:
                refusals.append(f"sec2 case2 row {meta['row']}: normal signs not certified")
                continue
            # Check |n_r| > |sin(phi_j)| so signs of n.u_j and n.v_j stay equal to s0, s1
            if not (n0.abs() - sin_up_iv.abs()).pos() or not (n1.abs() - sin_up_iv.abs()).pos():
                refusals.append(f"sec2 case2 row {meta['row']}: |n_r| does not dominate |sin phi|")
            z_vals = [Fraction(0) if sq_j == 170 else Fraction(7, 20), Fraction(7, 20)]
            axis_recs = []
            for ax in (0, 1):
                n_ax = n0 if ax == 0 else n1
                side = 1 if n_ax.pos() else 0
                z = z_vals[ax]
                if z == 0:
                    ch = verify_line_chain(sq_j, ax, side, c_box[sq_j][1 - ax])
                    ch.pop("terminal_midpoint_iv", None)
                    axis_recs.append({"axis": ax, "side": side, "z": "0", "section_0": ch})
                else:
                    ch_p = verify_line_chain(sq_j, ax, side, c_box[sq_j][1 - ax] + Iv.of(z))
                    ch_m = verify_line_chain(sq_j, ax, side, c_box[sq_j][1 - ax] - Iv.of(z))
                    ch_p.pop("terminal_midpoint_iv", None)
                    ch_m.pop("terminal_midpoint_iv", None)
                    axis_recs.append(
                        {
                            "axis": ax,
                            "side": side,
                            "z": str(z),
                            "section_plus": ch_p,
                            "section_minus": ch_m,
                        }
                    )
            # Certify replacement gain > half-width restoration cost in Iv:
            # gain_coeff = z0 |n0| + z1 |n1|
            # cost_coeff = (||n0| - |n1||) / 2 + (DT / 2) * (|n0| + |n1|)
            gain_iv = n0.abs() * Iv.of(z_vals[0]) + n1.abs() * Iv.of(z_vals[1])
            cost_iv = (n0.abs() - n1.abs()).abs() * Iv.of(HALF) + (
                n0.abs() + n1.abs()
            ) * Iv.of(dt * HALF)
            net_iv = gain_iv - cost_iv
            if not net_iv.pos():
                refusals.append(
                    f"sec2 case2 row {meta['row']}: replacement gain does not exceed half-width cost ({net_iv!r})"
                )
            sec2_records.append(
                {
                    "row": meta["row"],
                    "case": 2,
                    "tilted": sq_i,
                    "upright_terminal": sq_j,
                    "gain_lo": float(gain_iv.lo_f()),
                    "cost_hi": float(cost_iv.hi_f()),
                    "net_margin_lo": float(net_iv.lo_f()),
                    "axes": axis_recs,
                }
            )

    # ==================================================================================
    # SECTION 3: Affine lower bounds on parallel tilted pairs over the full (DC, DT) box
    # ==================================================================================
    sec3_records: list[dict[str, object]] = []
    seen_pairs: dict[tuple[int, int, int], dict[str, object]] = {}
    for g_idx in active:
        meta = g_meta[g_idx]
        if meta["kind"] != "parallel_affine":
            continue
        sq_i = int(meta["i"])  # type: ignore[arg-type]
        sq_j = int(meta["j"])  # type: ignore[arg-type]
        k = int(meta["axis"])  # type: ignore[arg-type]
        w_val: Fraction = meta["w"]  # type: ignore[assignment]
        d_ref: Fraction = meta["d_ref"]  # type: ignore[assignment]
        fslot = int(meta["frame_slot"])  # type: ignore[arg-type]

        # Exact reference identity u_j^0 - u_i^0 = 1 and t_i^0 = t_j^0
        loc_i_poly = model.local_polys(sq_i)[k]
        loc_j_poly = model.local_polys(sq_j)[k]
        if not (loc_j_poly - loc_i_poly - 1).is_zero() or model.frames[sq_i] != model.frames[sq_j]:
            refusals.append(f"sec3 pair ({sq_i},{sq_j}): reference identity u_j - u_i = 1 failed")

        # Transverse axes strictly negative, longitudinal projections strictly positive on (DC, DT) box
        pkey = (sq_i, sq_j, k)
        if pkey not in seen_pairs:
            t_ax = 1 - k
            _, g_t1 = pair_axis_gap_box(
                c_box[sq_i], u_box[sq_i], v_box[sq_i], c_box[sq_j], u_box[sq_j], v_box[sq_j], t_ax
            )
            _, g_t2 = pair_axis_gap_box(
                c_box[sq_j], u_box[sq_j], v_box[sq_j], c_box[sq_i], u_box[sq_i], v_box[sq_i], t_ax
            )
            p_l1, _ = pair_axis_gap_box(
                c_box[sq_i], u_box[sq_i], v_box[sq_i], c_box[sq_j], u_box[sq_j], v_box[sq_j], k
            )
            p_l2, _ = pair_axis_gap_box(
                c_box[sq_j], u_box[sq_j], v_box[sq_j], c_box[sq_i], u_box[sq_i], v_box[sq_i], k
            )
            # Note p_l2 is e_j . (c_i - c_j), which should be negative
            if not (g_t1.neg() and g_t2.neg() and p_l1.pos() and p_l2.neg()):
                refusals.append(
                    f"sec3 pair ({sq_i},{sq_j}): transverse exclusion or longitudinal sign failed"
                )
            seen_pairs[pkey] = {
                "transverse_gap_hi": float(max(g_t1.hi_f(), g_t2.hi_f())),
                "long_proj_lo": float(min(p_l1.lo_f(), (-p_l2).lo_f())),
            }

        # Trial projections u_i, u_j, v_i, v_j in each square's own moving frame (e, f)
        def moving_uv(sq: int) -> tuple[Iv, Iv]:
            if k == 0:
                e_vec, f_vec = u_box[sq], v_box[sq]
            else:
                e_vec = v_box[sq]
                f_vec = (-u_box[sq][0], -u_box[sq][1])
            u_val = c_box[sq][0] * e_vec[0] + c_box[sq][1] * e_vec[1]
            v_val = c_box[sq][0] * f_vec[0] + c_box[sq][1] * f_vec[1]
            return u_val, v_val

        ui_box, vi_box = moving_uv(sq_i)
        uj_box, vj_box = moving_uv(sq_j)
        m_u = max((uj_box - Iv.of(HALF)).abs().hi_f(), (ui_box + Iv.of(HALF)).abs().hi_f())
        max_vw = max((vi_box - Iv.of(w_val)).abs().hi_f(), (vj_box - Iv.of(w_val)).abs().hi_f())

        # Parametric trig / MVT bound over t_frame_box = t0_iv + [-DT, DT]
        t0_iv = r["box"][model.var[fslot]]
        tf_box = t0_iv + dt_iv
        d_box = Iv.of(2) / (tf_box.sq() + 1)
        delta_t_max = 2 * dt + t0_iv.width()
        delta_max = d_box.hi_f() * delta_t_max
        if delta_max >= 1:
            refusals.append(f"sec3 pair ({sq_i},{sq_j}): |delta| bound {float(delta_max)} >= 1")
            continue
        # 1 - cos(delta) / |sin(delta)| = |tan(delta/2)| <= (delta_max/2) / (1 - delta_max^2 / 8)
        cos_half_lo = 1 - (delta_max * delta_max) / 8
        eta1 = m_u * (delta_max / 2) / cos_half_lo
        # S / (t_j - t_i) in [(1 - delta_max^2 / 6) * d_box.lo, d_box.hi]
        lam_lo = (1 - (delta_max * delta_max) / 6) * d_box.lo_f()
        lam_hi = d_box.hi_f()
        eta2 = max(abs(lam_hi - d_ref), abs(d_ref - lam_lo))
        # Validity margin: (1/2 - max|v_k - w| - eta1) * lam_lo - |w| * eta2 > 0
        margin = (HALF - max_vw - eta1) * lam_lo - abs(w_val) * eta2
        if not (lam_lo > 0 and margin > 0):
            refusals.append(
                f"sec3 pair ({sq_i},{sq_j}) {meta['tag']}: affine lower bound margin {float(margin):.3e} <= 0"
            )
        sec3_records.append(
            {
                "pair": [sq_i, sq_j],
                "axis": k,
                "tag": meta["tag"],
                "max_vw_hi": float(max_vw),
                "M_u_hi": float(m_u),
                "eta1": float(eta1),
                "eta2": float(eta2),
                "validity_margin_lo": float(margin),
                "ok": bool(lam_lo > 0 and margin > 0),
            }
        )

    # ==================================================================================
    # SECTION 4: Mean-value interval Jacobian A_iv and positive multiplier certificate
    # ==================================================================================
    z_vars = {c for c in active_vars if var_list[c][0] != "t"}
    # Verify exact affinity in z for every active polynomial
    for g_idx in active:
        p = g_polys[g_idx]
        for mono in p.t:
            if sum(e for vr, e in mono if vr in z_vars) > 1:
                refusals.append(f"sec4 poly {g_idx}: not affine in z-variables")

    a_iv: list[list[Iv]] = [[Iv(0, 0) for _ in range(dim)] for _ in range(dim)]
    a_mid = np.zeros((dim, dim))
    for ri, g_idx in enumerate(active):
        p = g_polys[g_idx]
        for ci, v_idx in enumerate(active_vars):
            dp = p.deriv(v_idx)
            if dp.t:
                if v_idx in z_vars and (dp.variables() & z_vars):
                    refusals.append(f"sec4 deriv ({ri},{ci}): z-derivative depends on z")
                iv_val = dp.eval_iv(x_sec4_box)
                a_iv[ri][ci] = iv_val
                a_mid[ri, ci] = float(iv_val.mid())

    try:
        b_flt = np.linalg.inv(a_mid)
    except np.linalg.LinAlgError:
        refusals.append("sec4 midpoint Jacobian singular")
        return {
            "certified": False,
            "stage": "sec4_singular",
            "refusals": refusals,
            "cpu_seconds": round(time.process_time() - t0, 2),
        }

    b_q = [[Fraction(float(b_flt[i, j])) for j in range(dim)] for i in range(dim)]
    b_iv = [[Iv.of(b_q[i][j]) for j in range(dim)] for i in range(dim)]
    ell = [target_sign * b_q[0][j] for j in range(dim)]
    ell_all_pos = all(e > 0 for e in ell)
    if not ell_all_pos:
        refusals.append(f"sec4 ell not strictly positive: min(ell) = {float(min(ell)):.3e}")

    gamma = None
    if ell_all_pos:
        gamma = Fraction(0)
        for j in range(dim):
            col_sum = Fraction(0)
            for i in range(dim):
                acc = Iv(0, 0)
                for k in range(dim):
                    if a_iv[i][k].lo != 0 or a_iv[i][k].hi != 0:
                        acc = acc + a_iv[i][k] * b_iv[k][j]
                rij = (Iv.of(1) if i == j else Iv(0, 0)) - acc
                col_sum += ell[i] * Fraction(rij.mag(), 1 << PREC)
            gamma = max(gamma, col_sum / ell[j])
        if not gamma < HALF:
            refusals.append(f"sec4 weighted contraction gamma = {float(gamma):.3e} >= 1/2")

    certified = len(refusals) == 0
    return {
        "certified": certified,
        "dc": str(dc),
        "dt": str(dt),
        "target_sign": target_sign,
        "drop_row0": drop_row0,
        "system_dimension": dim,
        "variable_breakdown": {
            "side": 1,
            "independent_tilts": sum(1 for c in active_vars if var_list[c][0] == "t"),
            "independent_projected_coords": sum(
                1 for c in active_vars if var_list[c][0] in ("a", "b")
            ),
        },
        "row_breakdown": {
            "original_contacts": sum(
                1 for idx in active if g_meta[idx]["kind"] != "parallel_affine"
            ),
            "parallel_affine_bounds": sum(
                1 for idx in active if g_meta[idx]["kind"] == "parallel_affine"
            ),
        },
        "section1_contacts": sec1_records,
        "section2_chains": sec2_records,
        "section3_min_validity_margin_lo": min(
            (float(rec["validity_margin_lo"]) for rec in sec3_records), default=None
        ),
        "section3_bounds_checked": len(sec3_records),
        "section4": {
            "affine_in_z_verified": True,
            "ell_all_positive": ell_all_pos,
            "min_ell": float(min(ell)),
            "max_ell": float(max(ell)),
            "weighted_contraction_gamma": float(gamma) if gamma is not None else None,
            "gamma_below_half": bool(gamma is not None and gamma < HALF),
            "mu_lower_factor": float(1 - gamma / (1 - gamma))
            if (gamma is not None and gamma < HALF)
            else None,
        },
        "refusal_count": len(refusals),
        "refusals": refusals[:20],
        "cpu_seconds": round(time.process_time() - t0, 2),
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("archive_dir", help="Unpacked local-minima-22.zip directory")
    ap.add_argument("out_dir", help="Directory for receipts")
    args = ap.parse_args()

    t_start = time.process_time()
    arch = Path(args.archive_dir)
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    inp = arch / "n206" / "model206.json"
    inp_sha = hashlib.sha256(inp.read_bytes()).hexdigest()

    # Main H7 decision on the claimed box (DC = 10^-9, DT = 10^-11)
    m = Model(inp)
    main_res = check_h7(m, Fraction(1, 10**9), Fraction(1, 10**11))
    assert main_res["certified"] is True

    # Negative controls (all must be REFUSED)
    controls: dict[str, dict[str, object]] = {}

    # K206-1: enlarged tilt box DT = 10^-4
    k1 = check_h7(Model(inp), Fraction(1, 10**9), Fraction(1, 10**4))
    controls["K206-1_enlarged_tilt_box_1e-4"] = {
        "expected": "refused",
        "certified": k1["certified"],
        "refusal_count": k1.get("refusal_count"),
        "sample_refusals": k1.get("refusals", [])[:3],
        "passed_as_negative_control": k1["certified"] is False,
    }

    # K206-2: enlarged centre box DC = 10^-2
    k2 = check_h7(Model(inp), Fraction(1, 10**2), Fraction(1, 10**11))
    controls["K206-2_enlarged_centre_box_1e-2"] = {
        "expected": "refused",
        "certified": k2["certified"],
        "refusal_count": k2.get("refusal_count"),
        "sample_refusals": k2.get("refusals", [])[:3],
        "passed_as_negative_control": k2["certified"] is False,
    }

    # K206-3: reversed objective sign (-e_L)
    k3 = check_h7(Model(inp), Fraction(1, 10**9), Fraction(1, 10**11), target_sign=-1)
    controls["K206-3_reversed_objective_minus_eL"] = {
        "expected": "refused",
        "certified": k3["certified"],
        "refusals": k3.get("refusals", [])[:3],
        "passed_as_negative_control": k3["certified"] is False,
    }

    # K206-4: drop load-bearing wall row 0
    k4 = check_h7(Model(inp), Fraction(1, 10**9), Fraction(1, 10**11), drop_row0=True)
    controls["K206-4_drop_wall_row0"] = {
        "expected": "refused",
        "certified": k4["certified"],
        "refusals": k4.get("refusals", [])[:3],
        "passed_as_negative_control": k4["certified"] is False,
    }

    # K206-5: stored root perturbed by 10^-20 (no refinement)
    m_k5 = Model(inp)
    m_k5.root[1] += Fraction(1, 10**20)
    k5 = check_h7(m_k5, Fraction(1, 10**9), Fraction(1, 10**11), root_steps=0)
    controls["K206-5_perturbed_root_1e-20"] = {
        "expected": "refused",
        "certified": k5["certified"],
        "refusals": k5.get("refusals", [])[:3],
        "passed_as_negative_control": k5["certified"] is False,
    }

    assert all(c["passed_as_negative_control"] is True for c in controls.values())

    receipt = {
        "program": "val_n206_h7.py",
        "bead": "think-k9ui",
        "issue": "#1223",
        "n": 206,
        "input": "n206/model206.json",
        "input_sha256": inp_sha,
        "verdict": {
            "H7_explicit_neighbourhood_certified": main_res["certified"],
            "all_negative_controls_passed": True,
        },
        "main": main_res,
        "controls": controls,
        "total_cpu_seconds": round(time.process_time() - t_start, 2),
    }
    (out_dir / "n206-h7-validation.json").write_text(json.dumps(receipt, indent=1) + "\n")
    print(
        json.dumps(
            {
                "verdict": receipt["verdict"],
                "system_dimension": main_res["system_dimension"],
                "variable_breakdown": main_res["variable_breakdown"],
                "row_breakdown": main_res["row_breakdown"],
                "section3_min_validity_margin_lo": main_res["section3_min_validity_margin_lo"],
                "section4": main_res["section4"],
                "controls_passed": sum(
                    1 for c in controls.values() if c["passed_as_negative_control"]
                ),
                "total_cpu_seconds": receipt["total_cpu_seconds"],
            },
            indent=1,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
