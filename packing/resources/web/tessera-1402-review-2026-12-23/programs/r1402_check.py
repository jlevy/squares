#!/usr/bin/env python3
"""What main's own results decide about issue 1402, without the issue's attachment.

Written by lane-r1402 from the contraction inequality as the review of issue 1379
states it (the input of T-458 and T-462) and from the plan frozen beside this file. No
file of the issue's attachment was read: the session could not fetch it. The 1379
packet's program is not imported; its receipts are read as comparison values only.

The input implication (main's, not re-proved here): for integer k >= 29, w > 0 with
2*10.72 + 2w <= k, 0 < e <= 0.015, 0 < beta <= 0.014 and
beta > 0.0325/w + e(0.13 + 0.208 beta),

    2eC - e^2 D > d - sigma   implies   s(k^2 - d) > k - eM.

Subcommands, each writing one JSON receipt:

    standing    K1, K2, K9: what main holds at 1012..1015, the issue's comparison
                figures, the upper bounds, monotonicity
    reach       K3, B1: how far main's inequality reaches at k = 32, d = 9..12, with an
                exact certificate below and an exact exclusion above
    derive      K4, K5: the trapezoid integrals and the inset thresholds
    dominance   K7: the uniform comparison of (w, beta) = (8, 0.0061) with (4, 0.0103)
    bracket     K8: the reviewer's reading of changes (a) and (b), and the ceiling with
                every rotation cost deleted (floats; exploratory)
    controls    P1..P4 and N1..N8 of controls-plan.json (N8 corrected as N8b)

    python3 -I r1402_check.py standing AGG ASSEMBLE MANIFEST OUT
    python3 -I r1402_check.py reach AGG OUT
    python3 -I r1402_check.py derive OUT
    python3 -I r1402_check.py dominance AGG OUT
    python3 -I r1402_check.py bracket AGG OUT
    python3 -I r1402_check.py controls AGG ROWS_1379 WITNESS_1379 THEOREM_1379 REACH OUT

AGG is out/board-aggregates.json of the 1379 packet (the board aggregates main holds).
Exit status 0 when every check that must pass passed and every control behaved as planned.
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from decimal import ROUND_CEILING, ROUND_FLOOR, Decimal, localcontext
from fractions import Fraction
from pathlib import Path
from typing import Any

F = Fraction

SIGMA = F(2197817169088645079, 312500000000000000)
A0_MAIN = F("10.72")
E_MAX_MAIN = F("0.015")
BETA_MAX = F("0.014")
K_MIN = 29
J29_NOTE = F(31)
J29_T462 = F("31.06575")
RESERVES = {"31": J29_NOTE, "31.06575": J29_T462}

# The issue's figures, transcribed from its text.
CLAIMS = [(1012, 32, 12, "31.863002"), (1013, 32, 11, "31.890696"),
          (1014, 32, 10, "31.918333"), (1015, 32, 9, "31.945913")]  # fmt: skip
ISSUE_T180 = {1012: "31.856494842360", 1013: "31.873240317431",
              1014: "31.889976409166", 1015: "31.906703133320"}  # fmt: skip
ISSUE_FULL_T458 = {1014: "31.918073813363", 1015: "31.945726213147"}
ISSUE_MARGINS = {1012: "6.75e-5", 1013: "5.34e-5", 1014: "3.99e-5", 1015: "4.13e-5"}
DOM_NEW = (F(8), F("0.0061"))
DOM_OLD = (F(4), F("0.0103"))
C1_T462 = F("13.864")


class Board:
    """A(k), V(k), S(k), G0 and the exact line integral, from main's aggregates receipt."""

    def __init__(self, path: Path) -> None:
        raw = json.loads(path.read_text())
        self.sides = sorted(int(k) for k in raw["aggregates"])
        agg = {int(k): {n: F(v) for n, v in row.items()} for k, row in raw["aggregates"].items()}
        self.g0 = agg[29]["G0"]
        self.s_off = 29 - agg[29]["S"]
        self.v29 = agg[29]["V"]
        self.v_slope = agg[30]["V"] - agg[29]["V"]
        self.a29 = agg[29]["A"]
        self.a_d1 = agg[30]["A"] - agg[29]["A"]
        self.a_d2 = agg[31]["A"] - 2 * agg[30]["A"] + agg[29]["A"]
        self.j29_exact = agg[29]["J"]
        self.formula_checks = []
        for k in self.sides:
            row = agg[k]
            ok = (
                row["A"] == self.area(k) and row["V"] == self.jumps(k)
                and row["S"] == k - self.s_off and row["G0"] == self.g0
                and row["J"] == self.j29_exact + (k - 29) * self.g0
                and row["sigma"] == SIGMA
            )  # fmt: skip
            self.formula_checks.append({"k": k, "formulas_equal_receipt": ok})
        self.ok = all(c["formulas_equal_receipt"] for c in self.formula_checks)

    def area(self, k: Any) -> Any:
        r = k - 29
        return self.a29 + self.a_d1 * r + self.a_d2 * r * (r - 1) / 2

    def jumps(self, k: Any) -> Any:
        return self.v29 + self.v_slope * (k - 29)


def big_w(k: Any, w: Any, a0: Any = A0_MAIN) -> Any:
    return k - 2 * a0 - w


def big_m(k: Any, w: Any, beta: Any, a0: Any = A0_MAIN) -> Any:
    return big_w(k, w, a0) + beta * k


def big_c(b: Board, k: Any, w: Any, beta: Any, j29: Any) -> Any:
    cap_w = big_w(k, w)
    j0 = j29 + (k - 29) * b.g0
    return (
        beta * (b.area(k) + j0)
        + cap_w * (k - b.s_off)
        - F("0.354") * beta * b.jumps(k)
        - F("0.13") * F("1.015") * (cap_w + 1 + F("0.51") / w)
        + b.g0 * (cap_w - (cap_w + F(1, 2) + 1 / (2 * w)) / 2)
    )


def big_d(b: Board, k: Any, w: Any, beta: Any) -> Any:
    cap_w = big_w(k, w)
    return (
        beta * beta * b.area(k)
        + 2 * beta * cap_w * (k - b.s_off)
        + cap_w * cap_w
        + 2 * (F("0.708") * beta) ** 2 * b.jumps(k)
    )


def guard_rhs(w: Any, beta: Any, e: Any) -> Any:
    return F("0.0325") / w + e * (F("0.13") + F("0.208") * beta)


def failed_hypotheses(k: int, w: F, beta: F, e: F) -> list[str]:
    failed = []
    if not (isinstance(k, int) and k >= K_MIN):
        failed.append("k >= 29")
    if not (w > 0 and 2 * A0_MAIN + 2 * w <= k):
        failed.append("w > 0 and 2 a0 + 2w <= k")
    if not 0 < e <= E_MAX_MAIN:
        failed.append("0 < e <= 0.015")
    if not 0 < beta <= BETA_MAX:
        failed.append("0 < beta <= 0.014")
    if w > 0 and not beta > guard_rhs(w, beta, e):
        failed.append("guard")
    return failed


def margin(b: Board, k: int, d: int, w: F, beta: F, e: F, j29: F, sigma: F = SIGMA) -> F:
    return 2 * e * big_c(b, k, w, beta, j29) - e * e * big_d(b, k, w, beta) - (d - sigma)


def certifies(b: Board, k: int, d: int, w: F, beta: F, side: F, j29: F, sigma: F = SIGMA) -> dict[str, Any]:
    """Whether main's implication gives s(k^2 - d) > side with these parameters."""
    e = (k - side) / big_m(k, w, beta)
    failed = failed_hypotheses(k, w, beta, e)
    value = margin(b, k, d, w, beta, e, j29, sigma)
    return {
        "e": str(e), "e_float": float(e), "failed_hypotheses": failed,
        "guard_slack_float": float(beta - guard_rhs(w, beta, e)),
        "margin": str(value), "margin_float": float(value),
        "certified": not failed and value > 0,
    }  # fmt: skip


def dec(x: F, places: int, rounding: str) -> str:
    with localcontext() as ctx:
        ctx.prec = places + 20
        q = Decimal(1).scaleb(-places)
        return str((Decimal(x.numerator) / Decimal(x.denominator)).quantize(q, rounding=rounding))


def sqrt_fraction(x: F, places: int, up: bool) -> F:
    """A rational within 10^-places of sqrt(x), not below it when up, not above otherwise."""
    scale = 10 ** (2 * places)
    root = math.isqrt(x.numerator * scale // x.denominator)
    lo = F(root, 10**places)
    assert lo * lo <= x
    hi = lo + F(1, 10**places)
    assert hi * hi > x
    return hi if up else lo


# --------------------------------------------------------------------------- standing


def smaller_root_side(b: Board, k: int, d: int, w: F, beta: F, j29: F) -> tuple[F, F]:
    """The side k - e*M at the smaller root e* of 2eC - e^2 D = d - sigma, enclosed.

    Returns (lo, hi), rationals with lo < k - e*M < hi and hi - lo <= 10^-28.
    """
    c, dd, m = big_c(b, k, w, beta, j29), big_d(b, k, w, beta), big_m(k, w, beta)
    disc = c * c - dd * (d - SIGMA)
    assert disc > 0
    e_hi = (c - sqrt_fraction(disc, 30, up=False)) / dd
    e_lo = (c - sqrt_fraction(disc, 30, up=True)) / dd
    return k - e_hi * m, k - e_lo * m


def run_standing(b: Board, assemble: Path, manifest: Path) -> dict[str, Any]:
    records = {int(r["n"]): r for r in json.loads(assemble.read_text())["assembled"]["records"]}
    entries = {int(e["n"]): e for e in json.loads(manifest.read_text())["entries"]}
    out: dict[str, Any] = {"rows": {}}
    ok = True
    for n, k, d, claim_s in CLAIMS:
        claim = F(claim_s)
        row: dict[str, Any] = {"k": k, "d": d, "n_is_k2_minus_d": n == k * k - d, "claim": claim_s,
                               "claim_exact": str(claim), "x_needed": str(k - claim)}  # fmt: skip
        rec = records[n]
        t180 = F(rec["reported_lower_bound"]["exact_form"])  # a(n) rounded down at 30 places
        row["T180_rounded_down_30"] = dec(t180, 30, ROUND_FLOOR)
        row["issue_T180_column"] = ISSUE_T180[n]
        row["issue_T180_column_is_T180_rounded_down_12"] = dec(t180, 12, ROUND_FLOOR) == ISSUE_T180[n]
        row["T083_verified_floor"] = rec["verified_lower_bound"]["value"]
        standing: dict[str, F] = {"T-180": t180}
        # T-458's family, w = 4, beta = 0.01: 8 <= d <= 7 + floor((k - 14)/6).
        if 8 <= d <= 7 + (k - 14) // 6:
            v = k - (d - SIGMA) / (2 * (k - 14))
            standing["T-458 family"] = v
            row["T458_family"] = {"exact": str(v), "rounded_down_12": dec(v, 12, ROUND_FLOOR)}
        else:
            row["T458_family"] = None
        # T-462's row a: a = 13.92, r = 5.
        if 8 <= d <= 7 + math.floor((k - F("13.92")) / 5):
            v = k - (d - SIGMA) / (2 * (k - F("13.92")))
            standing["T-462 row a"] = v
            row["T462_row_a"] = {"exact": str(v), "rounded_down_12": dec(v, 12, ROUND_FLOOR)}
        else:
            row["T462_row_a"] = None
        # T-462's general statement at the least x it allows for this d.
        c = k - C1_T462
        x_limit = E_MAX_MAIN * big_m(k, F(4), F("0.0103"))
        disc = c * c - (d - SIGMA)
        x_up = c - sqrt_fraction(disc, 40, up=False)  # not below the root: hypothesis holds
        holds = d <= SIGMA + 2 * c * x_up - x_up * x_up
        if holds and 0 < x_up <= x_limit:
            v = k - x_up
            standing["T-462 general statement"] = v
            row["T462_general"] = {"x_rounded_up_40": dec(x_up, 40, ROUND_CEILING), "x_limit": str(x_limit),
                                   "hypothesis_holds_exactly_at_x": holds,
                                   "bound_rounded_down_12": dec(v, 12, ROUND_FLOOR)}  # fmt: skip
        else:
            row["T462_general"] = {"x_needed_for_this_d": float(x_up), "x_limit": str(x_limit),
                                   "x_limit_float": float(x_limit), "reaches_this_d": False}  # fmt: skip
        best_name = max(standing, key=lambda name: standing[name])
        best = standing[best_name]
        row["main_standing_lower"] = {"holder": best_name, "rounded_down_12": dec(best, 12, ROUND_FLOOR)}
        row["gain_over_main_standing_rounded_up_12"] = dec(claim - best, 12, ROUND_CEILING)
        row["gain_over_T180_rounded_up_12"] = dec(claim - t180, 12, ROUND_CEILING)
        row["claim_above_main_standing"] = claim > best
        # The issue's "fixed-parameter full T-458" figures.
        if n in ISSUE_FULL_T458:
            cands = {}
            for wn, w, beta in (("w=4, beta=0.0103", F(4), F("0.0103")), ("w=4, beta=0.01", F(4), F("0.01"))):
                for rn, j29 in RESERVES.items():
                    lo, hi = smaller_root_side(b, k, d, w, beta, j29)
                    e_star = (k - lo) / big_m(k, w, beta)
                    cands[f"{wn}, reserve {rn}"] = {
                        "side_rounded_down_12": dec(lo, 12, ROUND_FLOOR),
                        "equals_issue_figure_at_12": dec(lo, 12, ROUND_FLOOR) == ISSUE_FULL_T458[n]
                        or dec(hi, 12, ROUND_CEILING) == ISSUE_FULL_T458[n]
                        or dec(lo, 12, "ROUND_HALF_EVEN") == ISSUE_FULL_T458[n],
                        "hypotheses_failed_at_root": failed_hypotheses(k, w, beta, e_star),
                    }
            row["issue_full_T458_figure"] = {"issue": ISSUE_FULL_T458[n], "candidates": cands,
                                             "claim_minus_issue_figure": str(claim - F(ISSUE_FULL_T458[n]))}  # fmt: skip
        # Upper bounds: s is nondecreasing, so every standing side at a count m >= n bounds s(n).
        ups = {m: F(entries[m]["side_exact"]) for m in entries if m >= n}
        least = min(ups.values())
        row["upper_at_n"] = {"side": entries[n]["side_exact"], "tier": entries[n]["source_tier"],
                             "holder": entries[n].get("author")}  # fmt: skip
        row["least_upper_over_m_ge_n_in_partition"] = str(least)
        row["counts_m_ge_n_checked"] = len(ups)
        row["claim_strictly_below_every_upper"] = claim < least
        row["gap_to_upper"] = str(least - claim)
        row["claim_squared_minus_n"] = str(claim * claim - n)
        row["claim_above_sqrt_n"] = claim * claim > n
        ok = ok and row["n_is_k2_minus_d"] and row["claim_strictly_below_every_upper"]
        ok = ok and row["claim_above_main_standing"] and row["issue_T180_column_is_T180_rounded_down_12"]
        out["rows"][str(n)] = row
    sides = [F(c[3]) for c in CLAIMS]
    out["claims_increasing_in_n"] = all(sides[i] < sides[i + 1] for i in range(3))
    out["T462_x_limit_at_32"] = str(E_MAX_MAIN * big_m(32, F(4), F("0.0103")))
    out["issue_sentence_T462_range_does_not_reach_1012_1013"] = all(
        32 - F(c[3]) > E_MAX_MAIN * big_m(32, F(4), F("0.0103")) for c in CLAIMS[:2]
    ) and all(32 - F(c[3]) <= E_MAX_MAIN * big_m(32, F(4), F("0.0103")) for c in CLAIMS[2:])
    out["issue_1399"] = (
        "issue 1399 claims s(k^2 - 8) = k for k >= 24, hence s(1016) = 32; the four counts here are "
        "32^2 - 12..9. s is nondecreasing, so s(1015) <= s(1016) <= 32 whether or not 1399 holds: "
        "neither claim implies or contradicts the other, and issue 1402 says it does not use 1399"
    )
    out["all_consistent"] = ok and out["claims_increasing_in_n"]
    return out


# ------------------------------------------------------------------------------ reach


def float_margin_fn(b: Board, k: int, d: int, j29: float, mode: str, a0: float) -> Any:
    """The margin as a float function of (w, beta, e).

    Mode 'main' is main's inequality; 'ab' and 'ceiling' are the two ends used by bracket.
    """
    area, jump, g0 = float(b.area(k)), float(b.jumps(k)), float(b.g0)
    s = k - float(b.s_off)
    j0 = j29 + (k - 29) * g0
    rhs = d - float(SIGMA)

    def fn(w: float, beta: float, e: float) -> float:
        cap_w = k - 2 * a0 - w
        base = beta * (area + j0) + cap_w * s - 0.354 * beta * jump
        if mode == "main":
            c = base - 0.13 * 1.015 * (cap_w + 1 + 0.51 / w) + g0 * (cap_w - (cap_w + 0.5 + 1 / (2 * w)) / 2)
        elif mode == "ab":
            # Reviewer's reading of (a) and (b): the exact integral of h o F^-1, and the
            # constants 1 + e and 1/(2w(1 - b - e)) in place of their bounds at e = 0.015.
            bb = beta * e
            int_f = (1 - bb - e) * cap_w + e * w / 3
            hinge = 1 / (2 * w * (1 - bb - e))
            c = base - 0.13 * (1 + e) * (int_f + 1 + hinge) + g0 * (cap_w - (cap_w + 0.5 + 1 / (2 * w)) / 2)
        elif mode == "ceiling":
            c = base + g0 * cap_w
        else:
            raise ValueError(mode)
        dd = beta * beta * area + 2 * beta * cap_w * s + cap_w * cap_w + 2 * (0.708 * beta) ** 2 * jump
        return 2 * e * c - e * e * dd - rhs

    return fn


def float_best(b: Board, k: int, d: int, j29: float, mode: str, a0: float, e_max: float,
               w_step: int = 500) -> dict[str, Any]:  # fmt: skip
    """The largest side found along the guard boundary, over a grid of w (floats).

    For each w the pair (beta, e) is the fixed point of: beta just beyond the guard at e,
    and e the least value with a nonnegative margin at beta. The iteration is started from
    the weakest guard (e = 0) and from the strongest (e = e_max); either may find it.
    """
    fm = float_margin_fn(b, k, d, j29, mode, a0)

    def least_e(w: float, beta: float) -> float | None:
        hi = None
        if fm(w, beta, e_max) > 0:
            hi = e_max
        else:  # the margin may peak before e_max
            for step in range(1, 60):
                if fm(w, beta, e_max * step / 60) > 0:
                    hi = e_max * step / 60
                    break
        if hi is None:
            return None
        lo = 0.0
        for _ in range(60):
            mid = (lo + hi) / 2
            if fm(w, beta, mid) > 0:
                hi = mid
            else:
                lo = mid
        return hi

    def solve(w: float, e: float) -> tuple[float, float, float]:
        beta = 0.014
        for _ in range(60):
            if mode == "ceiling":
                beta_new = 0.0325 / w + 1e-7
            else:
                beta_new = 0.0325 / w + e * (0.13 + 0.208 * beta) + 1e-7
            if beta_new > 0.014:
                return -1.0, 0.0, 0.0
            beta = beta_new
            e_new = least_e(w, beta)
            if e_new is None:
                return -1.0, 0.0, 0.0
            if abs(e_new - e) < 1e-15:
                return k - e_new * (k - 2 * a0 - w + beta * k), beta, e_new
            e = e_new
        return -1.0, 0.0, 0.0

    best: tuple[float, float, float, float] = (-1.0, 0.0, 0.0, 0.0)
    w_top = (k - 2 * a0) / 2
    for wi in range(1, int(w_top * w_step) + 1):
        w = wi / w_step
        if 0.0325 / w >= 0.014:
            continue
        for e_init in (0.0, e_max):
            side, beta, e = solve(w, e_init)
            if side > best[0]:
                best = (side, w, beta, e)
    return {"side_float": best[0], "w": best[1], "beta": best[2], "e": best[3], "found": best[0] > 0}


def exclusion(b: Board, k: int, d: int, side: F, j29: F, max_boxes: int = 400000) -> dict[str, Any]:
    """Prove that no admissible (w, beta) certifies s(k^2 - d) > side from main's inequality.

    The admissible set lies in w in [w_min, (k - 2 a0)/2], beta in (0, 0.014], where the
    guard forces w > 0.0325/0.014. Each box is discarded when e > 0.015 on all of it, or
    the guard fails on all of it, or an upper bound of the margin is not positive; other
    boxes are split. All arithmetic is exact, with x = k - side fixed and e = x/M.
    """
    x = k - side
    w_lo0 = F("0.0325") / BETA_MAX  # the guard needs beta > 0.0325/w, so w > this
    w_hi0 = (k - 2 * A0_MAIN) / 2
    area, jump, g0, s = b.area(k), b.jumps(k), b.g0, k - b.s_off
    j0 = j29 + (k - 29) * g0
    coef_w = s - F("0.13") * F("1.015") + g0 / 2  # the coefficient of W in C
    assert coef_w > 0
    coef_inv_w = F("0.13") * F("1.015") * F("0.51") + g0 / 4  # C contains -coef_inv_w / w
    const = -F("0.13") * F("1.015") - g0 / 4
    stack = [(w_lo0, w_hi0, F(0), BETA_MAX)]
    boxes = discarded_e = discarded_guard = discarded_margin = 0
    worst = None
    smallest = (w_hi0 - w_lo0, BETA_MAX)
    while stack:
        w0, w1, b0, b1 = stack.pop()
        boxes += 1
        if boxes > max_boxes:
            return {"decided": False, "boxes": boxes, "reason": "box limit"}
        cw_lo, cw_hi = k - 2 * A0_MAIN - w1, k - 2 * A0_MAIN - w0
        m_lo, m_hi = cw_lo + b0 * k, cw_hi + b1 * k
        e_lo, e_hi = x / m_hi, x / m_lo
        if e_lo > E_MAX_MAIN:
            discarded_e += 1
            continue
        if b1 <= F("0.0325") / w1 + e_lo * (F("0.13") + F("0.208") * b0):
            discarded_guard += 1
            continue
        c_ub = b1 * (area + j0) + coef_w * cw_hi - F("0.354") * b0 * jump - coef_inv_w / w1 + const
        d_lb = b0 * b0 * area + 2 * b0 * cw_lo * s + cw_lo * cw_lo + 2 * (F("0.708") * b0) ** 2 * jump
        assert c_ub > 0
        ub = 2 * e_hi * c_ub - e_lo * e_lo * d_lb - (d - SIGMA)
        if ub <= 0:
            discarded_margin += 1
            if worst is None or ub > worst:
                worst = ub
            continue
        dw, db = w1 - w0, b1 - b0
        if dw < smallest[0]:
            smallest = (dw, smallest[1])
        if db < smallest[1]:
            smallest = (smallest[0], db)
        if dw / (w_hi0 - w_lo0) >= db / BETA_MAX:
            mid = (w0 + w1) / 2
            stack.append((w0, mid, b0, b1))
            stack.append((mid, w1, b0, b1))
        else:
            mid = (b0 + b1) / 2
            stack.append((w0, w1, b0, mid))
            stack.append((w0, w1, mid, b1))
    return {
        "decided": True, "excluded": True, "boxes": boxes,
        "discarded_e_above_0.015": discarded_e, "discarded_guard_fails": discarded_guard,
        "discarded_margin_not_positive": discarded_margin,
        "largest_margin_upper_bound_among_discarded_float": float(worst) if worst is not None else None,
        "smallest_box_split_float": [float(smallest[0]), float(smallest[1])],
    }  # fmt: skip


def x_bounds(k: int) -> dict[str, Any]:
    """Bounds on x = e M over main's domain at side k.

    Rigorous: the guard gives beta > 0.0325/w, so w > 0.0325/0.014, and M decreases in w and
    increases in beta, so M < M(0.0325/0.014, 0.014) and x < 0.015 times that.
    Sharper, for information: at e = 0.015 the guard gives w > w_inf below.
    """
    m_crude = big_m(k, F("0.0325") / BETA_MAX, BETA_MAX)
    w_inf = F("0.0325") / (BETA_MAX - E_MAX_MAIN * (F("0.13") + F("0.208") * BETA_MAX))
    return {
        "M_below": str(m_crude), "x_below": str(E_MAX_MAIN * m_crude), "x_below_float": float(E_MAX_MAIN * m_crude),
        "at_e_0.015": {"w_above_float": float(w_inf), "x_below_float": float(E_MAX_MAIN * big_m(k, w_inf, BETA_MAX))},
    }  # fmt: skip


def run_reach(b: Board) -> dict[str, Any]:
    out: dict[str, Any] = {"k": 32, "x_bounds": x_bounds(32), "rows": {}}
    m_crude = big_m(32, F("0.0325") / BETA_MAX, BETA_MAX)
    ok = True
    for n, k, d, claim_s in CLAIMS:
        claim = F(claim_s)
        row: dict[str, Any] = {"d": d, "claim": claim_s, "x_needed": str(k - claim)}
        row["x_needed_exceeds_rigorous_bound"] = (k - claim) >= E_MAX_MAIN * m_crude
        for rn, j29 in RESERVES.items():
            fb = float_best(b, k, d, float(j29), "main", float(A0_MAIN), float(E_MAX_MAIN), w_step=1000)
            entry: dict[str, Any] = {"float_search": fb}
            if fb["found"]:
                w = F(round(fb["w"] * 1000), 1000)
                beta = F(math.ceil(fb["beta"] * 10**7), 10**7)
                side = F(math.floor(fb["side_float"] * 10**6), 10**6)
                steps = 0
                while not certifies(b, k, d, w, beta, side, j29)["certified"]:
                    side -= F(1, 10**6)
                    steps += 1
                    if steps > 200:
                        raise SystemExit("search result not certifiable")
                cert = certifies(b, k, d, w, beta, side, j29)
                entry["certified_side_6_places"] = dec(side, 6, ROUND_FLOOR)
                entry["certified_with"] = {"w": str(w), "beta": str(beta), **cert}
                entry["claim_minus_certified_side"] = str(claim - side)
                entry["claim_at_or_below_certified_side"] = claim <= side
                entry["claim_certified_with_these_parameters"] = certifies(b, k, d, w, beta, claim, j29)["certified"]
                raised = certifies(b, k, d, w, beta, side + F(1, 100000), j29)
                entry["N1_raised_by_1e-5"] = {"rejected": not raised["certified"],
                                              "margin_float": raised["margin_float"],
                                              "failed_hypotheses": raised["failed_hypotheses"]}  # fmt: skip
                ok = ok and not raised["certified"]
                if rn == "31.06575":
                    above = side + F(2, 10**6)
                    entry["exclusion_at_certified_plus_2e-6"] = {"side": dec(above, 6, ROUND_FLOOR),
                                                                 **exclusion(b, k, d, above, j29, 200000)}  # fmt: skip
            else:
                entry["certified_side_6_places"] = None
            if rn == "31.06575":
                entry["exclusion_at_claim"] = exclusion(b, k, d, claim, j29)
                ok = ok and entry["exclusion_at_claim"]["decided"]
            row[f"reserve_{rn}"] = entry
        out["rows"][str(n)] = row
    out["as_planned"] = ok
    return out


# ----------------------------------------------------------------------------- derive


def run_derive() -> dict[str, Any]:
    import sympy as sp

    out: dict[str, Any] = {}
    x, a0, k, w, e, bb = sp.symbols("x a0 k w e b", positive=True)
    up = (x - a0) / w  # the rising ramp on [a0, a0 + w]
    plateau = k - 2 * a0 - 2 * w
    int_h = sp.simplify(2 * sp.integrate(up, (x, a0, a0 + w)) + plateau)
    int_h2 = sp.simplify(2 * sp.integrate(up**2, (x, a0, a0 + w)) + plateau)
    cap_w = k - 2 * a0 - w
    # With u = F(x), F' = 1 - b - e h: the integral of h(F^-1(u)) du is the integral of h F' dx.
    int_f = sp.simplify((1 - bb) * int_h - e * int_h2)
    out["trapezoid"] = {
        "int_h": str(int_h), "int_h_equals_W": sp.simplify(int_h - cap_w) == 0,
        "int_h_squared": str(int_h2), "int_h_squared_equals_W_minus_w_over_3": sp.simplify(int_h2 - (cap_w - w / 3)) == 0,
        "int_h_o_F_inverse": str(int_f),
        "equals_(1-b-e)W_plus_e_w_over_3": sp.simplify(int_f - ((1 - bb - e) * cap_w + e * w / 3)) == 0,
        "bound_used_by_main": "W",
        "W_minus_exact": str(sp.simplify(cap_w - int_f)),
        "W_minus_exact_equals_(b+e)W_minus_e_w_over_3": sp.simplify(cap_w - int_f - ((bb + e) * cap_w - e * w / 3)) == 0,
    }  # fmt: skip
    # A rational spot check by direct summation of exact pieces (no SymPy).
    kq, a0q, wq, eq, bq = F(32), F("10.72"), F("3.7"), F("0.0077"), F("0.0077") * F("0.0091")
    pieces = 2 * (wq / 2) + (kq - 2 * a0q - 2 * wq), 2 * (wq / 3) + (kq - 2 * a0q - 2 * wq)
    direct = (1 - bq) * pieces[0] - eq * pieces[1]
    cap = kq - 2 * a0q - wq
    out["trapezoid"]["rational_spot_check"] = direct == (1 - bq - eq) * cap + eq * wq / 3
    # The inset: a tile whose preimage centre has h > 0 must lie in the central strip, which
    # the 1352 review derives from (1/sqrt 2)/(1 - b - e) < a0 - 10.
    def strip_ok(a0v: F, ev: F, bv: F) -> bool:
        return 2 * ((1 - bv - ev) * (a0v - 10)) ** 2 > 1

    rows = []
    for a0v, ev, betav in (("10.72", "0.015", "0.014"), ("10.72", "0.05", "0.0061"), ("10.72", "0.018", "0.014"),
                           ("10.75", "0.05", "0.014"), ("10.75", "0.05", "0.0061"), ("10.75", "0.058", "0.0061")):  # fmt: skip
        ev_f, bv = F(ev), F(ev) * F(betav)
        rows.append({"a0": a0v, "e": ev, "beta": betav, "strip_condition_holds": strip_ok(F(a0v), ev_f, bv),
                     "preimage_half_width_float": (1 / math.sqrt(2)) / float(1 - bv - ev_f),
                     "allowed_below": float(F(a0v) - 10)})  # fmt: skip
    sup = {a0v: 1 - 1 / (math.sqrt(2) * float(F(a0v) - 10)) for a0v in ("10.72", "10.75")}
    out["inset"] = {"rows": rows, "supremum_of_b_plus_e_float": sup}
    # Other constants of main's inequality that are bounds taken at e <= 0.015.
    def hinge_ok(ev: F, bv: F, const: F) -> bool:
        return 1 / (2 * (1 - bv - ev)) < const

    def step_ok(bv: F) -> bool:
        return 2 * (F("0.708") * (1 - bv)) ** 2 > 1

    out["other_constants"] = {
        "1.015 = 1 + e_max": {"at e = 0.05 the same bound reads": "1.05"},
        "0.51/w bounds q/2 = 1/(2w(1 - b - e))": {
            "holds at e = 0.015, beta = 0.014": hinge_ok(F("0.015"), F("0.015") * F("0.014"), F("0.51")),
            "holds at e = 0.05, beta = 0.0061": hinge_ok(F("0.05"), F("0.05") * F("0.0061"), F("0.51")),
            "0.53 holds at e = 0.05, beta = 0.014": hinge_ok(F("0.05"), F("0.05") * F("0.014"), F("0.53")),
            "needs 1 - b - e above": "50/51",
        },
        "0.708 needs (0.708 (1 - b))^2 > 1/2": {
            "holds at b = 0.015 * 0.014": step_ok(F("0.015") * F("0.014")),
            "holds at b = 0.05 * 0.014": step_ok(F("0.05") * F("0.014")),
            "holds at b = 0.05 * 0.025": step_ok(F("0.05") * F("0.025")),
            "holds at b = 0.05 * 0.026": step_ok(F("0.05") * F("0.026")),
        },
        "slice length below 2 (a0 - 10)": {
            "a0 = 10.72": "1.44, so tenth-cells differ by at most 15",
            "a0 = 10.75": "1.5, so 10|x - x'| < 15 and the cells still differ by at most 15: the window "
                          "of the line reserve is unchanged, provided the half-width bound stays strict",
        },
        "W and M": "both fall by 2 (10.75 - 10.72) = 0.06; the hypothesis 2 a0 + 2w <= k tightens by 0.06",
    }  # fmt: skip
    out["as_planned"] = (
        out["trapezoid"]["int_h_equals_W"]
        and out["trapezoid"]["int_h_squared_equals_W_minus_w_over_3"]
        and out["trapezoid"]["equals_(1-b-e)W_plus_e_w_over_3"]
        and out["trapezoid"]["rational_spot_check"]
        and [r["strip_condition_holds"] for r in rows] == [True, False, False, True, True, False]
    )
    return out


# -------------------------------------------------------------------------- dominance


def interpolate(f: Any, degree: int, start: int = 42) -> Any:
    """The polynomial of degree <= degree through f at start..start+degree, checked at 3 more."""
    import sympy as sp

    t = sp.symbols("k")
    pts = [(sp.Integer(start + i), sp.Rational(f(start + i).numerator, f(start + i).denominator))
           for i in range(degree + 1)]  # fmt: skip
    poly = sp.Poly(sp.interpolate(pts, t), t, domain="QQ")
    for extra in (start + degree + 1, start + degree + 7, 5 * start):
        val = f(extra)
        if poly.eval(extra) != sp.Rational(val.numerator, val.denominator):
            raise SystemExit("interpolation degree too low")
    return poly


def poly_report(poly: Any, k0: int) -> dict[str, Any]:
    import sympy as sp

    t = poly.gen
    shifted = sp.Poly(poly.as_expr().subs(t, t + k0), t, domain="QQ")
    coeffs = shifted.all_coeffs()  # highest first, in powers of (k - k0)
    roots = [(str(lo), str(hi), int(mult)) for (lo, hi), mult in poly.intervals(eps=sp.Rational(1, 10**9))]
    largest = max((sp.Rational(hi) for _, hi, _ in roots), default=None)
    return {
        "degree": int(poly.degree()),
        "coefficients_high_first": [str(c) for c in poly.all_coeffs()],
        "value_at_k0": str(poly.eval(k0)), "value_at_k0_float": float(poly.eval(k0)),
        "taylor_coefficients_at_k0_high_first_float": [float(c) for c in coeffs],
        "taylor_coefficients_at_k0_all_nonnegative": bool(all(c >= 0 for c in coeffs)),
        "real_root_isolating_intervals": roots,
        "largest_real_root_upper_bound_float": float(largest) if largest is not None else None,
        "positive_for_all_real_k_ge_k0": bool(
            poly.eval(k0) > 0 and (largest is None or largest < k0) and poly.LC() > 0
        ),
    }  # fmt: skip


def budget(b: Board, k: Any, x: Any, p: tuple[F, F], j29: F) -> Any:
    w, beta = p
    m = big_m(k, w, beta)
    e = x / m
    return 2 * e * big_c(b, k, w, beta, j29) - e * e * big_d(b, k, w, beta)


def run_dominance(b: Board, k_last: int = 400) -> dict[str, Any]:
    out: dict[str, Any] = {"new": [str(v) for v in DOM_NEW], "old": [str(v) for v in DOM_OLD]}
    w8, b8 = DOM_NEW
    w4, b4 = DOM_OLD
    out["M_new"] = f"{1 + b8} k - {2 * A0_MAIN + w8}"
    out["issue_range_is_e_le_0.015_for_new"] = (1 + b8 == F("1.0061")) and (2 * A0_MAIN + w8 == F("29.44"))
    out["hypotheses_new"] = {
        "least_k_with_2a0_plus_2w_le_k": math.ceil(2 * A0_MAIN + 2 * w8),
        "guard_slack_at_e_0.015": str(b8 - guard_rhs(w8, b8, E_MAX_MAIN)),
        "guard_slack_at_e_0.015_float": float(b8 - guard_rhs(w8, b8, E_MAX_MAIN)),
        "failed_at_k_42_e_0.015": failed_hypotheses(42, w8, b8, E_MAX_MAIN),
        "failed_at_k_38_e_0.015": failed_hypotheses(38, w8, b8, E_MAX_MAIN),
        "failed_at_k_37_e_0.015": failed_hypotheses(37, w8, b8, E_MAX_MAIN),
    }
    out["x_range_new_inside_old"] = "M_new < M_old for every k > 0, so x <= 0.015 M_new gives e_old < 0.015"
    readings: dict[str, Any] = {}
    for rn, j29 in RESERVES.items():
        def n_p(k: int, j29: F = j29) -> F:  # P(k) M8 M4 = 2 (C8 M4 - C4 M8)
            return 2 * (big_c(b, k, w8, b8, j29) * big_m(k, w4, b4) - big_c(b, k, w4, b4, j29) * big_m(k, w8, b8))

        def n_x(k: int, j29: F = j29) -> F:  # (P - X Q) M8 M4^2 at X = 0.015 M8
            m8, m4 = big_m(k, w8, b8), big_m(k, w4, b4)
            return (
                2 * (big_c(b, k, w8, b8, j29) * m4 * m4 - big_c(b, k, w4, b4, j29) * m4 * m8)
                - E_MAX_MAIN * (big_d(b, k, w8, b8) * m4 * m4 - big_d(b, k, w4, b4) * m8 * m8)
            )

        def s_p(k: int, j29: F = j29) -> F:  # against T-462's stated budget, times M8/2
            return big_c(b, k, w8, b8, j29) - (k - C1_T462) * big_m(k, w8, b8)

        def s_x(k: int, j29: F = j29) -> F:  # the same at X = 0.015 M8, times M8
            m8 = big_m(k, w8, b8)
            return 2 * big_c(b, k, w8, b8, j29) - 2 * (k - C1_T462) * m8 - E_MAX_MAIN * (big_d(b, k, w8, b8) - m8 * m8)

        polys = {"full_vs_full_at_x_to_0": interpolate(n_p, 3), "full_vs_full_at_x_max": interpolate(n_x, 4),
                 "full_vs_T462_stated_at_x_to_0": interpolate(s_p, 2),
                 "full_vs_T462_stated_at_x_max": interpolate(s_x, 2)}  # fmt: skip
        rep = {name: poly_report(p, 42) for name, p in polys.items()}
        # the least integer k0 >= 38 from which the comparison holds on the whole x range
        def holds_from(names: tuple[str, str]) -> int | None:
            tops = [rep[nm]["largest_real_root_upper_bound_float"] for nm in names]
            k0 = max([38] + [math.floor(t) + 1 for t in tops if t is not None])
            for cand in range(max(38, k0 - 2), k0 + 3):
                if all(poly_report(polys[nm], cand)["positive_for_all_real_k_ge_k0"] for nm in names):
                    return cand
            return None

        direct_fail = []
        least = None
        for k in range(42, k_last + 1):
            x_max = E_MAX_MAIN * big_m(k, w8, b8)
            for frac in (F(1), F(1, 2), F(1, 1000)):
                x = x_max * frac
                diff = budget(b, k, x, DOM_NEW, j29) - budget(b, k, x, DOM_OLD, j29)
                if diff <= 0:
                    direct_fail.append([k, str(frac)])
                rel = diff / x
                if least is None or rel < least[0]:
                    least = (rel, k, str(frac))
        below = {}
        for k in range(38, 42):
            x_max = E_MAX_MAIN * big_m(k, w8, b8)
            below[str(k)] = {
                str(frac): float(budget(b, k, x_max * frac, DOM_NEW, j29) - budget(b, k, x_max * frac, DOM_OLD, j29))
                for frac in (F(1), F(1, 2), F(1, 1000))
            }
        assert least is not None
        readings[f"reserve_{rn}"] = {
            "polynomials": rep,
            "full_vs_full_established_for_k_ge_42": rep["full_vs_full_at_x_to_0"]["positive_for_all_real_k_ge_k0"]
            and rep["full_vs_full_at_x_max"]["positive_for_all_real_k_ge_k0"],
            "full_vs_T462_stated_established_for_k_ge_42": rep["full_vs_T462_stated_at_x_to_0"]["positive_for_all_real_k_ge_k0"]
            and rep["full_vs_T462_stated_at_x_max"]["positive_for_all_real_k_ge_k0"],
            "least_k0_full_vs_full": holds_from(("full_vs_full_at_x_to_0", "full_vs_full_at_x_max")),
            "least_k0_full_vs_T462_stated": holds_from(("full_vs_T462_stated_at_x_to_0", "full_vs_T462_stated_at_x_max")),
            "direct_k_42_to_k_last": {"k_last": k_last, "points": 3 * (k_last - 41), "failures": direct_fail[:10],
                                      "failure_count": len(direct_fail),
                                      "least_difference_over_x_float": float(least[0]), "at": [least[1], least[2]]},
            "below_42_difference_float": below,
        }  # fmt: skip
    out["readings"] = readings
    # What the new parameters give in T-462's form: the least c with C8 - (k - c) M8 > 0.
    j29 = J29_T462
    c_at = {}
    for k in (42, 43, 50, 100, 400):
        c_at[str(k)] = float(k - big_c(b, k, w8, b8, j29) / big_m(k, w8, b8))
    c_new = None
    for milli in range(13000, 14000):
        c = F(milli, 1000)
        v42 = big_c(b, 42, w8, b8, j29) - (42 - c) * big_m(42, w8, b8)
        v43 = big_c(b, 43, w8, b8, j29) - (43 - c) * big_m(43, w8, b8)
        v44 = big_c(b, 44, w8, b8, j29) - (44 - c) * big_m(44, w8, b8)
        if v44 - 2 * v43 + v42 == 0 and v42 > 0 and v43 - v42 >= 0:
            c_new = c
            break
    t2 = [big_m(k, w8, b8) ** 2 - big_d(b, k, w8, b8) for k in (42, 43, 44)]
    out["statement_form_new"] = {
        "k_minus_C_over_M_float": c_at,
        "least_c_in_thousandths_with_T1_positive_from_42": str(c_new),
        "T2_affine": t2[2] - 2 * t2[1] + t2[0] == 0, "T2_at_42_float": float(t2[0]),
        "T2_slope_float": float(t2[1] - t2[0]),
        "reads": "for integer k >= 42 and 0 < x <= 0.015 (1.0061 k - 29.44): d <= sigma + 2 (k - c) x - x^2 "
                 "implies s(k^2 - d) > k - x, with c the value above in place of T-462's 13.864",
    }  # fmt: skip
    out["x_range_at_42"] = {"new_0.015_M": float(E_MAX_MAIN * big_m(42, w8, b8)),
                            "T462_0.015_M": float(E_MAX_MAIN * big_m(42, w4, b4)),
                            "T462_row_b_needs_x_below": 0.25}  # fmt: skip
    out["established_under_mains_inequality"] = all(
        r["full_vs_full_established_for_k_ge_42"] and r["direct_k_42_to_k_last"]["failure_count"] == 0
        for r in readings.values()
    ) and not out["hypotheses_new"]["failed_at_k_42_e_0.015"]
    return out


# ---------------------------------------------------------------------------- bracket


def run_bracket(b: Board) -> dict[str, Any]:
    out: dict[str, Any] = {
        "note": "floats; exploratory. 'ab' is the reviewer's reading of changes (a) and (b), not the "
                "source's formulas; 'ceiling' deletes the turning-flux term, the chord-shortening line "
                "term and the e-part of the guard. Neither is a statement about what is true.",
        "rows": {},
    }  # fmt: skip
    j29 = float(J29_T462)
    for n, k, d, claim_s in CLAIMS:
        claim = float(F(claim_s))
        row: dict[str, Any] = {"d": d, "claim": claim_s}
        variants = {
            "main_domain": ("main", 10.72, 0.015),
            "ab_inset_10.72_e_0.015": ("ab", 10.72, 0.015),
            "ab_inset_10.75_e_0.05": ("ab", 10.75, 0.05),
            "ceiling_inset_10.72_e_0.015": ("ceiling", 10.72, 0.015),
            "ceiling_inset_10.75_e_0.05": ("ceiling", 10.75, 0.05),
        }
        for name, (mode, a0, e_max) in variants.items():
            fb = float_best(b, k, d, j29, mode, a0, e_max)
            fb["claim_minus_side"] = claim - fb["side_float"] if fb["found"] else None
            row[name] = fb
        ceil_best = max(row[nm]["side_float"] for nm in ("ceiling_inset_10.72_e_0.015", "ceiling_inset_10.75_e_0.05"))
        row["claim_below_ceiling"] = claim < ceil_best
        out["rows"][str(n)] = row
    out["all_claims_below_ceiling"] = all(r["claim_below_ceiling"] for r in out["rows"].values())
    return out


# --------------------------------------------------------------------------- controls


def run_controls(b: Board, rows_1379: Path, witness_1379: Path, theorem_1379: Path, reach: Path) -> dict[str, Any]:
    out: dict[str, Any] = {"board_formulas_equal_receipt_at": b.formula_checks}
    rows = json.loads(rows_1379.read_text())["rows"]
    held = {r["n"]: r for r in json.loads(witness_1379.read_text())["rows"]}
    p1, n2, n8, n8b = [], [], [], []
    for row in rows:
        n, k, d = int(row["n"]), int(row["k"]), int(row["d"])
        w, beta, side = F(row["w"]), F(row["beta"]), F(row["side"])
        got = certifies(b, k, d, w, beta, side, J29_T462)
        want = held[n]["intercept_31.06575"]["margin"]
        p1.append({"n": n, "certified": got["certified"], "margin_equals_1379_receipt": F(got["margin"]) == F(want),
                   "margin_float": got["margin_float"]})  # fmt: skip
        up = certifies(b, k, d, w, beta, side + F(1, 100000), J29_T462)
        n2.append({"n": n, "rejected": not up["certified"], "margin_float": up["margin_float"]})
        # N8 as frozen raised sigma, which lowers the mass and makes every row easier: the
        # frozen expectation had the direction wrong. N8b lowers sigma, inflating the mass.
        low_mass = certifies(b, k, d, w, beta, side, J29_T462, sigma=SIGMA + F(4, 10000))
        n8.append({"n": n, "rejected": not low_mass["certified"], "margin_float": low_mass["margin_float"]})
        high_mass = certifies(b, k, d, w, beta, side, J29_T462, sigma=SIGMA - F(4, 10000))
        n8b.append({"n": n, "rejected": not high_mass["certified"], "margin_float": high_mass["margin_float"]})
    out["P1"] = {"rows": p1, "as_planned": all(r["certified"] and r["margin_equals_1379_receipt"] for r in p1)}
    out["N2"] = {"rows": n2, "as_planned": all(r["rejected"] for r in n2)}
    out["N8_as_frozen_sigma_raised"] = {
        "rows": n8, "rejected_any": any(r["rejected"] for r in n8),
        "note": "the frozen plan expected a rejection; raising sigma lowers the mass, so acceptance "
                "with a larger margin is the correct behaviour and the plan's expectation was wrong",
    }  # fmt: skip
    out["N8b"] = {"what": "sigma lowered by 4/10000 (the mass inflated)", "rows": n8b,
                  "as_planned": all(r["rejected"] for r in n8b)}  # fmt: skip

    gen = json.loads(theorem_1379.read_text())["general"]
    p2 = {}
    for rn, j29 in RESERVES.items():
        w, beta = DOM_OLD
        t1 = [big_c(b, k, w, beta, j29) - (k - C1_T462) * big_m(k, w, beta) for k in (32, 33, 34)]
        t2 = [big_m(k, w, beta) ** 2 - big_d(b, k, w, beta) for k in (32, 33, 34)]
        h = gen[f"intercept_{rn}"]
        p2[rn] = {
            "T1_32_equal": t1[0] == F(h["T1"]["value_at_k0"]), "T1_slope_equal": t1[1] - t1[0] == F(h["T1"]["slope"]),
            "T1_affine": t1[2] - 2 * t1[1] + t1[0] == 0,
            "T2_32_equal": t2[0] == F(h["T2"]["value_at_k0"]), "T2_slope_equal": t2[1] - t2[0] == F(h["T2"]["slope"]),
            "T2_affine": t2[2] - 2 * t2[1] + t2[0] == 0,
        }  # fmt: skip
    out["P2"] = {"reserves": p2, "as_planned": all(all(v.values()) for v in p2.values())}

    table = [(833, 29, 8, "3.15", "0.01124", "28.96767", 147), (892, 30, 8, "3.55", "0.00993", "29.96988", 124),
             (953, 31, 8, "3.95", "0.00888", "30.97177", 70), (891, 30, 9, "3.25", "0.01148", "29.93855", 292),
             (952, 31, 9, "3.75", "0.00995", "30.94244", 177)]  # fmt: skip
    p3 = []
    for n, k, d, ws, bs, ls, want_micro in table:
        got = certifies(b, k, d, F(ws), F(bs), F(ls), J29_NOTE)
        p3.append({"n": n, "certified": got["certified"], "floor_1e6_margin": math.floor(F(got["margin"]) * 10**6),
                   "expected": want_micro})  # fmt: skip
    out["P3"] = {"rows": p3, "as_planned": all(r["certified"] and r["floor_1e6_margin"] == r["expected"] for r in p3)}

    p4 = []
    w, beta = DOM_OLD
    for d, want in ((8, "31.973258"), (9, "31.945603"), (10, "31.917948")):
        side = 32 - (d - SIGMA) / (2 * (32 - F("13.92")))
        got = certifies(b, 32, d, w, beta, side, J29_T462)
        p4.append({"d": d, "bound_rounded_down_6": dec(side, 6, ROUND_FLOOR), "expected": want,
                   "certified": got["certified"], "margin_float": got["margin_float"]})  # fmt: skip
    out["P4"] = {"rows": p4, "as_planned": all(r["certified"] and r["bound_rounded_down_6"] == r["expected"] for r in p4)}

    held_reach = json.loads(reach.read_text())
    n1 = []
    for n, row in held_reach["rows"].items():
        for rn in RESERVES:
            entry = row[f"reserve_{rn}"]
            if entry.get("N1_raised_by_1e-5") is not None:
                n1.append({"n": int(n), "reserve": rn, "rejected": entry["N1_raised_by_1e-5"]["rejected"]})
    out["N1"] = {"rows": n1, "as_planned": bool(n1) and all(r["rejected"] for r in n1)}

    # N3: the claim at 1012 under main's inequality.
    x_needed = 32 - F(CLAIMS[0][3])
    m_crude = big_m(32, F("0.0325") / BETA_MAX, BETA_MAX)
    spot = []
    for ws, bs in (("2.75", "0.014"), ("3", "0.0135"), ("4", "0.0103"), ("5", "0.009")):
        got = certifies(b, 32, 12, F(ws), F(bs), F(CLAIMS[0][3]), J29_T462)
        spot.append({"w": ws, "beta": bs, "rejected": not got["certified"], "failed": got["failed_hypotheses"]})
    out["N3"] = {
        "x_needed": str(x_needed), "x_below_for_every_admissible_parameter": str(E_MAX_MAIN * m_crude),
        "x_needed_exceeds_it": x_needed > E_MAX_MAIN * m_crude, "spot_rows": spot,
        "exclusion_receipt_decided": held_reach["rows"]["1012"]["reserve_31.06575"]["exclusion_at_claim"]["decided"],
        "as_planned": x_needed > E_MAX_MAIN * m_crude and all(r["rejected"] for r in spot),
    }  # fmt: skip

    # N4: parameters outside the admissible range, at a side main's inequality otherwise certifies.
    side_ok = 32 - (9 - SIGMA) / (2 * (32 - F("13.92")))
    base = certifies(b, 32, 9, F(4), F("0.0103"), side_ok, J29_T462)
    n4 = {"base_row_certified": base["certified"]}
    m_big = big_m(32, F(4), F("0.0103"))
    e16 = certifies(b, 32, 11, F(4), F("0.0103"), 32 - F("0.016") * m_big, J29_T462)
    n4["e = 0.016"] = {"rejected": not e16["certified"], "failed": e16["failed_hypotheses"]}
    b141 = certifies(b, 32, 9, F(4), F("0.0141"), side_ok, J29_T462)
    n4["beta = 0.0141"] = {"rejected": not b141["certified"], "failed": b141["failed_hypotheses"],
                           "margin_float": b141["margin_float"]}  # fmt: skip
    w529 = certifies(b, 32, 9, F("5.29"), F("0.0103"), side_ok, J29_T462)
    n4["w = 5.29"] = {"rejected": not w529["certified"], "failed": w529["failed_hypotheses"]}
    g = certifies(b, 32, 9, F(4), F("0.0085"), side_ok, J29_T462)
    n4["w = 4, beta = 0.0085"] = {"rejected": not g["certified"], "failed": g["failed_hypotheses"],
                                  "margin_float": g["margin_float"]}  # fmt: skip
    n4["as_planned"] = base["certified"] and all(
        v["rejected"] and v["failed"] for k, v in n4.items() if isinstance(v, dict)
    )
    out["N4"] = n4

    # N5: the comparison with the roles exchanged; N6: beta = 0.0060 at w = 8.
    n5_fail = 0
    for k in range(42, 401):
        x = E_MAX_MAIN * big_m(k, *DOM_NEW)
        if budget(b, k, x, DOM_OLD, J29_T462) > budget(b, k, x, DOM_NEW, J29_T462):
            n5_fail += 1
    out["N5"] = {"k_range": [42, 400], "k_with_old_above_new_at_x_max": n5_fail, "as_planned": n5_fail == 0}
    failed6 = failed_hypotheses(42, F(8), F("0.0060"), E_MAX_MAIN)
    out["N6"] = {"failed": failed6, "guard_slack_float": float(F("0.0060") - guard_rhs(F(8), F("0.0060"), E_MAX_MAIN)),
                 "as_planned": "guard" in failed6}  # fmt: skip
    out["N7"] = "reported in dominance.json: least_k0_full_vs_full and below_42_difference_float"
    out["as_planned"] = b.ok and all(
        out[name]["as_planned"] for name in ("P1", "P2", "P3", "P4", "N1", "N2", "N3", "N4", "N5", "N6", "N8b")
    )
    return out


def main() -> int:
    parser = argparse.ArgumentParser(description=(__doc__ or "").split("\n")[0])
    parser.add_argument("command", choices=["standing", "reach", "derive", "dominance", "bracket", "controls"])
    parser.add_argument("paths", type=Path, nargs="+")
    args = parser.parse_args()
    out_path = args.paths[-1]
    if args.command == "derive":
        receipt = run_derive()
        good = receipt["as_planned"]
    else:
        board = Board(args.paths[0])
        if not board.ok:
            raise SystemExit("board formulas do not reproduce the aggregates receipt")
        if args.command == "standing":
            receipt = run_standing(board, args.paths[1], args.paths[2])
            good = receipt["all_consistent"]
        elif args.command == "reach":
            receipt = run_reach(board)
            good = receipt["as_planned"]
        elif args.command == "dominance":
            receipt = run_dominance(board)
            good = True  # the receipt states what was established; a refutation is a result too
        elif args.command == "bracket":
            receipt = run_bracket(board)
            good = True
        else:
            receipt = run_controls(board, *args.paths[1:5])
            good = receipt["as_planned"]
    receipt = {"program": f"r1402_check.py {args.command}", **receipt}
    out_path.write_text(json.dumps(receipt, indent=2) + "\n")
    print(f"{args.command}:", "ok" if good else "NOT ok", file=sys.stderr)
    return 0 if good else 1


if __name__ == "__main__":
    sys.exit(main())
