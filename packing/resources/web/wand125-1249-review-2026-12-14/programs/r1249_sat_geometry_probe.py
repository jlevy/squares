"""Clean-room explicit coordinate expander and exact SAT test for #1249's
Block Lemma (Section 2), Two-Block Split + Gap Isometry (Section 3), and Transfer Lemma (Section 5).

Written strictly from PAPER.md Sections 2-5 BEFORE reading any Python or C++ source file
in wand125/square-packing. Uses our already-frozen r1249_sat_verifier.py.
"""

from __future__ import annotations

import argparse
import json
import sys
from fractions import Fraction
from pathlib import Path
from typing import Any

from r1249_clean_intervals import AngleParams, ceil_frac, floor_frac, make_angle
from r1249_sat_verifier import ExactSquare, verify_exact_packing


def expand_block_squares(
    s: Fraction,
    M: int,
    P: int,
    ap: AngleParams,
) -> list[tuple[Fraction, Fraction, Fraction, Fraction]]:
    """Return (bx, by, bc, bs) bottom-left corner & unit edge for all M*P squares of Section 2."""
    out: list[tuple[Fraction, Fraction, Fraction, Fraction]] = []
    # Tilted columns 0 <= i < P
    for i in range(P):
        Ji = min(M, floor_frac(Fraction(i) / ap.Z))
        for k in range(M - Ji):
            bx = s + i * ap.lam - Ji * ap.T - k * ap.u
            by = Fraction(Ji) + k * ap.a
            out.append((bx, by, ap.a, ap.u))
    # Horizontal rows 0 <= j < M
    for j in range(M):
        pj = min(P, ceil_frac((j + 1) * ap.Z))
        for k in range(P - pj):
            bx = s + pj * ap.lam - j * ap.T + k
            by = Fraction(j)
            out.append((bx, by, Fraction(1), Fraction(0)))
    assert len(out) == M * P
    return out


def expand_plain_columns(
    chi: Fraction,
    z: Fraction,
    L: Fraction,
) -> list[tuple[Fraction, Fraction, Fraction, Fraction]]:
    """Return (bx, by, 1, 0) for all plain-column squares in T(chi, z, L)."""
    out: list[tuple[Fraction, Fraction, Fraction, Fraction]] = []
    cols = floor_frac(L)
    for i in range(cols):
        cnt = floor_frac(chi + z * i)
        for j in range(cnt):
            out.append((Fraction(i), Fraction(j), Fraction(1), Fraction(0)))
    return out


def expand_split_end_demo(
    K: int,
    k_hi: int,
    b: int,
    v_int: int,
    *,
    buggy_shift_gap: bool = False,
) -> tuple[list[ExactSquare], Fraction, dict[str, int]]:
    """Build a complete two-block split-end + gap isometry + 5-trapezoid packing at K <= k_hi."""
    tb = Fraction(1, b) + Fraction(1, b**3)
    tb2 = tb * tb
    gamma = (1 - tb2) / (1 + tb2)
    sigma = (2 * tb) / (1 + tb2)
    z = sigma / gamma
    W = b * gamma + sigma
    eps = b - W
    L0 = Fraction(K) - eps
    L0_hi = Fraction(k_hi) - eps
    ap = make_angle(Fraction(1, v_int), z)
    assert z <= ap.T < 1 and 0 < ap.kappa < ap.T
    half = Fraction(1, 2)
    squares: list[ExactSquare] = []

    # 1. Lower-left grid
    for ix in range(K - b):
        for iy in range(K - b):
            squares.append(
                ExactSquare(Fraction(ix) + half, Fraction(iy) + half, Fraction(1), Fraction(0))
            )

    counts: dict[str, int] = {"grid": (K - b) ** 2}

    def add_split_band(
        S_hi: int,
        ell_hi: Fraction,
        S_cur: int,
        ell_cur: Fraction,
        is_vertical: bool,
        tag: str,
    ) -> None:
        D0_hi = ((S_hi - 1) / gamma + b * sigma + gamma - ell_hi) / 2 + sigma * z
        # Choose moderate margins so all 2 blocks and 5 trapezoids are nonempty at small K
        D_l = Fraction(3)
        D_r = Fraction(3)
        F = Fraction(4)
        m = ceil_frac((D0_hi + ap.w - z * D_l) / (1 / gamma - ap.a + z * ap.q * ap.T))
        R_cur = S_cur - 2 * m
        assert R_cur > 0
        chi_hi = m / gamma - D0_hi
        assert chi_hi > 0
        y0_cur = (ell_cur - (R_cur - 1) / gamma - b * sigma - gamma) / 2
        chi_cur = y0_cur - sigma * z

        s = D_l + m * ap.T
        s2 = s + (ap.a + z * ap.u) / z
        I_cnt = floor_frac(s2 - s - ap.c - F)
        J_cnt = floor_frac(W - s2 - ap.c - D_r)
        assert I_cnt >= 1 and J_cnt >= 1, f"{tag}: I={I_cnt}, J={J_cnt}"
        e = s + I_cnt + ap.c
        e2 = s2 + J_cnt + ap.c
        tau = ap.T - ap.kappa
        L_r = (chi_hi + z * e2) / (1 + z * tau)
        assert s >= ap.T * chi_hi and e2 >= tau * L_r and e >= tau * chi_hi

        # Gap (8)
        W_m = (s2 - e) / (ap.a + ap.u * tau)
        zeta = (ap.a * ap.kappa) / (ap.a + ap.u * tau)
        H = (chi_hi + z * s2) / (ap.a + z * ap.u)
        S_m = (ap.u - z * ap.a) / (ap.a + z * ap.u)
        G = Fraction(3)
        assert 0 < G < H / 2
        U = H - G
        X_b = W_m - zeta * G
        X_t = W_m - zeta * (H + S_m * W_m)
        assert X_b > 0 and X_t > 0 and 0 < S_m < ap.T and G >= ap.T * X_b

        def put_band_sq(bx: Fraction, by: Fraction, bc: Fraction, bs: Fraction) -> None:
            cx_b = bx + (bc - bs) * half
            cy_b = by + (bs + bc) * half
            if is_vertical:
                squares.append(ExactSquare(Fraction(K - b) + cx_b, cy_b, bc, bs))
            else:
                squares.append(ExactSquare(cy_b, L0 - cx_b, bs, -bc))

        def put_center_dir(cx_b: Fraction, cy_b: Fraction, bc: Fraction, bs: Fraction) -> None:
            if is_vertical:
                squares.append(ExactSquare(Fraction(K - b) + cx_b, cy_b, bc, bs))
            else:
                squares.append(ExactSquare(cy_b, L0 - cx_b, bs, -bc))

        # Central strip
        for i in range(b):
            for j in range(R_cur):
                bx = sigma + i * gamma
                by = y0_cur + Fraction(j) / gamma + i * sigma
                put_band_sq(bx, by, gamma, sigma)

        # Collect all end squares as (cx_b, cy_b, bc, bs) in band coordinates!
        end_sqs: list[tuple[Fraction, Fraction, Fraction, Fraction]] = []

        # Block 1 & Block 2
        for bx, by, bc, bs in expand_block_squares(s, m, I_cnt, ap) + expand_block_squares(
            s2, m + 1, J_cnt, ap
        ):
            end_sqs.append((bx + (bc - bs) * half, by + (bs + bc) * half, bc, bs))

        # Left trapezoid: (x, y) = (y', chi_hi - x')
        for bx, by, bc, bs in expand_plain_columns(s - ap.T * chi_hi, ap.T, chi_hi):
            cxp = bx + (bc - bs) * half
            cyp = by + (bs + bc) * half
            end_sqs.append((cyp, chi_hi - cxp, Fraction(1), Fraction(0)))

        # Right trapezoid: (x, y) = (W - y', x')
        for bx, by, bc, bs in expand_plain_columns(W - e2, tau, L_r):
            cxp = bx + (bc - bs) * half
            cyp = by + (bs + bc) * half
            end_sqs.append((W - cyp, cxp, Fraction(1), Fraction(0)))

        # Gap three trapezoids: map (X, Y) -> (x, y) = (s2 - aX - uY, -uX + aY)
        # Negative control shifts s2 right by 1/20 into Block 2 so gap squares collide with Block 2.
        s2_gap = s2 + Fraction(1, 20) if buggy_shift_gap else s2

        def add_gap_xy(cX: Fraction, cY: Fraction) -> None:
            cx_b = s2_gap - ap.a * cX - ap.u * cY
            cy_b = -ap.u * cX + ap.a * cY
            end_sqs.append((cx_b, cy_b, ap.a, ap.u))

        # Bottom: (X, Y) = (X_b - x', G - y')
        for bx, by, bc, bs in expand_plain_columns(G - ap.T * X_b, ap.T, X_b):
            add_gap_xy(X_b - (bx + half), G - (by + half))
        # Top: (X, Y) = (x', U + y')
        for bx, by, bc, bs in expand_plain_columns(G, S_m, X_t):
            add_gap_xy(bx + half, U + (by + half))
        # Middle: (X, Y) = (y', U - x')
        for bx, by, bc, bs in expand_plain_columns(W_m - zeta * U, zeta, U - G):
            add_gap_xy(by + half, U - (bx + half))

        counts[f"{tag}_m"] = m
        counts[f"{tag}_I"] = I_cnt
        counts[f"{tag}_J"] = J_cnt
        counts[f"{tag}_end_total"] = len(end_sqs)

        # Place lower end and half-turned upper end (W - cx, ell_cur - cy)
        for cx_b, cy_b, bc, bs in end_sqs:
            put_center_dir(cx_b, cy_b, bc, bs)
            put_center_dir(W - cx_b, ell_cur - cy_b, bc, bs)

    add_split_band(k_hi, L0_hi, K, L0, is_vertical=True, tag="V")
    add_split_band(
        k_hi - b, Fraction(k_hi - b), K - b, Fraction(K - b), is_vertical=False, tag="H"
    )
    return squares, L0, counts


def run_probe(out_path: Path | None) -> dict[str, Any]:
    # Test reduced split-end at hi=80, transferred to lo=75, with b=22, v=5
    # Wait: check parameters: b=22 => z ~ 2/22 = 0.091; v=5 => t=0.2 => T = 0.4/0.96 = 0.4167 > z,
    # q = 2/26 = 1/13, kappa ~ (1/13)^2 / 0.091 ~ 0.065 < T!
    # m ~ 1/q ~ 13, s2 - s ~ a/z ~ 10.6, I ~ 10.6 - 0.5 - 4 = 6, J ~ 22 - 19 - 0.5 - 3 -> pick b=36, hi=140, lo=132, v=5!
    k_hi = 140
    k_lo = 132
    b = 36
    v_int = 5

    sq_hi, side_hi, cnt_hi = expand_split_end_demo(k_hi, k_hi, b, v_int)
    res_hi = verify_exact_packing(sq_hi, side_hi, k_hi, check_deficiency_bound=False)

    sq_lo, side_lo, cnt_lo = expand_split_end_demo(k_lo, k_hi, b, v_int)
    res_lo = verify_exact_packing(sq_lo, side_lo, k_lo, check_deficiency_bound=False)

    # Negative control: shifting gap origin s2 right by 1/20 into Block 2 MUST fail SAT!
    sq_bug, side_bug, _ = expand_split_end_demo(k_lo, k_hi, b, v_int, buggy_shift_gap=True)
    res_bug = verify_exact_packing(sq_bug, side_bug, k_lo, check_deficiency_bound=False)

    ok = (
        res_hi["accepted"]
        and res_lo["accepted"]
        and (res_hi["C"] == res_lo["C"])
        and (not res_bug["accepted"])
    )
    out = {
        "ok": ok,
        "params": {"k_hi": k_hi, "k_lo": k_lo, "b": b, "v": v_int},
        "hi_endpoint": {"counts": cnt_hi, "sat": res_hi},
        "lo_transferred": {"counts": cnt_lo, "sat": res_lo},
        "buggy_gap_shift_control": res_bug,
    }
    if out_path:
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    return out


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Clean-room split-end SAT geometry probe for #1249"
    )
    parser.add_argument("--out", type=Path)
    args = parser.parse_args(argv)
    res = run_probe(args.out)
    print(json.dumps(res, indent=2))
    return 0 if res["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
