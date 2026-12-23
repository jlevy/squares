#!/usr/bin/env python3
"""Exact checks of the contraction inequality's consequences claimed in issue 1379.

Written by lane-r1379 from Sections 2 to 8 of Joost de Winter's note (the input of
T-458) and the reviewer's derivation in plan.md, before any file of
cyanseek/square-contraction-bounds was opened. All arithmetic is `Fraction`; floats
appear only in the parameter search of `search`, whose result is then checked exactly.

The input implication (taken as T-458's audited Sections 2 to 8, not re-proved here):
for integer k >= 29, w > 0 with 2*10.72 + 2w <= k, 0 < e <= 0.015, 0 < beta <= 0.014 and
beta > 0.0325/w + e(0.13 + 0.208 beta),

    2eC - e^2 D > d - sigma   implies   s(k^2 - d) > k - eM.

Subcommands:

    general   the general statement of the issue, as two affine inequalities and a guard
    rows      the two corollary rows, by their sufficient inequalities and exhaustively
    t458      reproduce T-458's quadratic, its five table rows and its range
    controls  the negative controls of controls-plan.json that need no source data
    search    the reviewer's own best side at each of the six counts
    witness   rows of (n, k, d, w, beta, L) from a JSON file, with control N7

    python3 -I r1379_theorem.py all OUT.json --receipt-1352 CLEANROOM_AUDIT.json
    python3 -I r1379_theorem.py witness ROWS.json OUT.json

Exit status 0 when every check that must pass passed and every control behaved as planned.
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from fractions import Fraction
from pathlib import Path
from typing import Any

F = Fraction

SIGMA = F(2197817169088645079, 312500000000000000)
A31 = F(1819128491899484409, 6250000000000000)
A_SLOPE = F("34.287901684")
V31 = F(428685403287138747, 6250000000000000)
V_SLOPE = F("3.999999948")
S_OFFSET = F("13.856049158")
G0 = F("1.175961869")
A0 = F("10.72")
E_MAX = F("0.015")
BETA_MAX = F("0.014")
K_MIN = 29
INTERCEPT_NOTE = F(31)  # the note's J0 = 31 + (k - 29) G0
INTERCEPT_STATED = F("31.06575")  # "at k = 29 the second sum exceeds 31.06575"

# The issue's constants.
C1 = F("13.864")
W_GEN = F(4)
BETA_GEN = F("0.0103")
SIX = [
    (832, 29, 9, "28.9340142"),
    (833, 29, 8, "28.9676771"),
    (891, 30, 9, "29.9385699"),
    (892, 30, 8, "29.9698862"),
    (952, 31, 9, "30.9424512"),
    (953, 31, 8, "30.9717737"),
]


def area(k: F | int) -> F:
    r = F(k) - 31
    return A31 + A_SLOPE * r + r * r


def jumps(k: F | int) -> F:
    return V31 + V_SLOPE * (F(k) - 31)


def big_w(k: F | int, w: F) -> F:
    return F(k) - 2 * A0 - w


def big_m(k: F | int, w: F, beta: F) -> F:
    return big_w(k, w) + beta * k


def big_c(k: F | int, w: F, beta: F, intercept: F) -> F:
    k = F(k)
    cap_w = big_w(k, w)
    j0 = intercept + (k - 29) * G0
    s = k - S_OFFSET
    return (
        beta * (area(k) + j0)
        + cap_w * s
        - F("0.354") * beta * jumps(k)
        - F("0.13") * F("1.015") * (cap_w + 1 + F("0.51") / w)
        + G0 * (cap_w - (cap_w + F(1, 2) + 1 / (2 * w)) / 2)
    )


def big_d(k: F | int, w: F, beta: F) -> F:
    k = F(k)
    cap_w = big_w(k, w)
    s = k - S_OFFSET
    return beta**2 * area(k) + 2 * beta * cap_w * s + cap_w**2 + 2 * (F("0.708") * beta) ** 2 * jumps(k)


def guard_ok(w: F, beta: F, e: F) -> bool:
    return beta > F("0.0325") / w + e * (F("0.13") + F("0.208") * beta)


def failed_hypotheses(k: int, w: F, beta: F, e: F) -> list[str]:
    """Names of the note's hypotheses that (k, w, beta, e) does not meet."""
    failed: list[str] = []
    if not (isinstance(k, int) and k >= K_MIN):
        failed.append("k >= 29")
    if not (w > 0 and 2 * A0 + 2 * w <= k):
        failed.append("w > 0 and 2 a0 + 2w <= k")
    if not 0 < e <= E_MAX:
        failed.append("0 < e <= 0.015")
    if not 0 < beta <= BETA_MAX:
        failed.append("0 < beta <= 0.014")
    if not guard_ok(w, beta, e):
        failed.append("guard")
    return failed


def margin(k: int, d: int, w: F, beta: F, e: F, intercept: F) -> F:
    """2eC - e^2 D - (d - sigma); the bound s(k^2 - d) > k - eM needs it positive."""
    return 2 * e * big_c(k, w, beta, intercept) - e * e * big_d(k, w, beta) - (d - SIGMA)


def certifies(k: int, d: int, w: F, beta: F, side: F, intercept: F) -> dict[str, Any]:
    """Whether the note's implication gives s(k^2 - d) > side with these parameters."""
    m = big_m(k, w, beta)
    e = (k - side) / m
    failed = failed_hypotheses(k, w, beta, e)
    value = margin(k, d, w, beta, e, intercept)
    return {
        "e": str(e),
        "e_float": float(e),
        "failed_hypotheses": failed,
        "guard_slack": str(beta - F("0.0325") / w - e * (F("0.13") + F("0.208") * beta)),
        "margin": str(value),
        "margin_float": float(value),
        "certified": not failed and value > 0,
    }


def affine(values: list[F]) -> tuple[bool, F, F]:
    """For f(k0), f(k0+1), f(k0+2) of a polynomial of degree <= 2: affine?, f(k0), slope."""
    second = values[2] - 2 * values[1] + values[0]
    return second == 0, values[0], values[1] - values[0]


def t1(k: F | int, c1: F, w: F, beta: F, intercept: F) -> F:
    return big_c(k, w, beta, intercept) - (F(k) - c1) * big_m(k, w, beta)


def t2(k: F | int, w: F, beta: F, quad: F = F(1)) -> F:
    return quad * big_m(k, w, beta) ** 2 - big_d(k, w, beta)


def check_general(
    c1: F, k0: int, w: F, beta: F, e_max: F, intercept: F, quad: F = F(1)
) -> dict[str, Any]:
    """d <= sigma + 2(k - c1)x - quad x^2, 0 < x <= e_max M, k >= k0 integer.

    Sufficient: the note's hypotheses at every e <= e_max; T1 = C - (k - c1)M > 0 and
    T2 = quad M^2 - D >= 0 for every k >= k0. C, D and M^2 are polynomials of degree at
    most two in k, so a vanishing second difference makes T1 and T2 affine, and then a
    nonnegative slope with the value at k0 decides every k >= k0.
    """
    out: dict[str, Any] = {
        "c1": str(c1), "k0": k0, "w": str(w), "beta": str(beta), "e_max": str(e_max),
        "intercept": str(intercept), "quad": str(quad),
    }  # fmt: skip
    hyp = failed_hypotheses(k0, w, beta, e_max)
    out["failed_hypotheses_at_k0_and_e_max"] = hyp
    out["guard_slack_at_e_max"] = str(
        beta - F("0.0325") / w - e_max * (F("0.13") + F("0.208") * beta)
    )
    a1, v1, s1 = affine([t1(k0 + i, c1, w, beta, intercept) for i in range(3)])
    a2, v2, s2 = affine([t2(k0 + i, w, beta, quad) for i in range(3)])
    out["T1"] = {"affine": a1, "value_at_k0": str(v1), "slope": str(s1),
                 "value_float": float(v1), "slope_float": float(s1)}  # fmt: skip
    out["T2"] = {"affine": a2, "value_at_k0": str(v2), "slope": str(s2),
                 "value_float": float(v2), "slope_float": float(s2)}  # fmt: skip
    # M = (1 + beta) k - 2 a0 - w, so e_max M is the claimed bound on x.
    out["x_max_is_e_max_times_M"] = [
        str(1 + beta), str(2 * A0 + w), str(e_max),
    ]  # x <= e_max ((1 + beta) k - (2 a0 + w))
    out["established"] = (
        not hyp and a1 and s1 >= 0 and v1 > 0 and a2 and s2 >= 0 and v2 >= 0
    )
    return out


def d_max_general(k: int, x: F, c1: F, quad: F = F(1)) -> int:
    return math.floor(SIGMA + 2 * (k - c1) * x - quad * x * x)


def direct_general(k_last: int, c1: F, w: F, beta: F, intercept: F, quad: F = F(1)) -> dict[str, Any]:
    """At x = 0.015 M and the largest d the claim allows, evaluate the note's margin."""
    worst: tuple[F, int, int] | None = None
    failures: list[list[int]] = []
    for k in range(32, k_last + 1):
        m = big_m(k, w, beta)
        x = E_MAX * m
        d = d_max_general(k, x, c1, quad)
        value = margin(k, d, w, beta, E_MAX, intercept)
        if failed_hypotheses(k, w, beta, E_MAX) or value <= 0:
            failures.append([k, d])
        if worst is None or value < worst[0]:
            worst = (value, k, d)
    assert worst is not None
    return {
        "k_range": [32, k_last],
        "least_margin": str(worst[0]),
        "least_margin_float": float(worst[0]),
        "least_margin_at": [worst[1], worst[2]],
        "d_at_x_max": {str(k): d_max_general(k, E_MAX * big_m(k, w, beta), c1, quad)
                       for k in (32, 33, 42, 100, 400) if k <= k_last},  # fmt: skip
        "failures": failures[:10],
        "failure_count": len(failures),
    }


def check_row(
    a: F, r: int, k0: int, k_last: int, c1: F, w: F, beta: F, intercept: F
) -> dict[str, Any]:
    """s(k^2 - d) > k - (d - sigma)/(2(k - a)) for 8 <= d <= 7 + floor((k - a)/r), k >= k0."""
    out: dict[str, Any] = {"a": str(a), "r": r, "k0": k0, "k_last": k_last}
    # Sufficient, for every k >= k0 (plan.md section 5).
    suff_d = F(1, r) <= 4 * (a - c1) and SIGMA > 7
    suff_x = E_MAX * big_m(k0, w, beta) >= F(1, 2 * r) and 1 + beta > 0
    out["sufficient_d_range"] = {"1/r": str(F(1, r)), "4(a - c1)": str(4 * (a - c1)), "holds": suff_d}
    out["sufficient_x_range"] = {
        "0.015 M(k0)": str(E_MAX * big_m(k0, w, beta)), "1/(2r)": str(F(1, 2 * r)), "holds": suff_x,
    }  # fmt: skip
    pairs = 0
    first_bad: dict[str, Any] | None = None
    least: tuple[F, int, int] | None = None
    ends: dict[str, Any] = {}
    for k in range(k0, k_last + 1):
        m = big_m(k, w, beta)
        d_hi = 7 + math.floor((k - a) / r)
        for d in range(8, d_hi + 1):
            pairs += 1
            x = (d - SIGMA) / (2 * (k - a))
            e = x / m
            in_range = 0 < x <= E_MAX * m
            hyp = d <= SIGMA + 2 * (k - c1) * x - x * x
            value = margin(k, d, w, beta, e, intercept)
            direct = not failed_hypotheses(k, w, beta, e) and value > 0
            if not (in_range and hyp and direct) and first_bad is None:
                first_bad = {"k": k, "d": d, "x": str(x), "x_float": float(x),
                             "x_max_float": float(E_MAX * m), "x_in_range": in_range,
                             "claim_hypothesis": hyp, "note_margin_positive": direct,
                             "note_margin_float": float(value)}  # fmt: skip
            if least is None or value < least[0]:
                least = (value, k, d)
            if d in (8, d_hi) and k in (32, 33, 34, 42, 43, 100):
                ends[f"k={k},d={d}"] = {
                    "x_float": float(x), "x_max_float": float(E_MAX * m),
                    "bound_float": float(k - x), "note_margin_float": float(value),
                    "t458_d_max": 7 + (k - 14) // 6,
                    "t458_bound_float": float(k - (d - SIGMA) / (2 * (k - 14))),
                }  # fmt: skip
    out["pairs_checked"] = pairs
    out["first_failure"] = first_bad
    if least is not None:
        out["least_note_margin"] = {"float": float(least[0]), "k": least[1], "d": least[2]}
    out["ends"] = ends
    out["established"] = suff_d and suff_x and first_bad is None
    return out


def reproduce_t458(receipt: Path | None, k_last: int) -> dict[str, Any]:
    w, beta, icpt = F(4), F(1, 100), INTERCEPT_NOTE
    out: dict[str, Any] = {}

    def p(k: int) -> F:
        m = big_m(k, w, beta)
        return 24 * m * (big_c(k, w, beta, icpt) - (k - 14) * m) - big_d(k, w, beta)

    p32, d1, d2 = p(32), p(33) - p(32), p(34) - 2 * p(33) + p(32)
    out["P1_quadratic"] = {"P32": str(p32), "d1": str(d1), "d2": str(d2),
                           "floats": [float(p32), float(d1), float(d2)],
                           "third_difference_zero": p(35) - 3 * p(34) + 3 * p(33) - p(32) == 0}  # fmt: skip
    if receipt is not None:
        held = json.loads(receipt.read_text())["uniform_quadratic_P"]
        out["P1_quadratic"]["equals_1352_receipt"] = (
            F(held["P32"]) == p32 and F(held["d1"]) == d1 and F(held["d2"]) == d2
        )
    table = [(833, 29, 8, "3.15", "0.01124", "28.96767", 147),
             (892, 30, 8, "3.55", "0.00993", "29.96988", 124),
             (953, 31, 8, "3.95", "0.00888", "30.97177", 70),
             (891, 30, 9, "3.25", "0.01148", "29.93855", 292),
             (952, 31, 9, "3.75", "0.00995", "30.94244", 177)]  # fmt: skip
    rows = []
    for n, k, d, ws, bs, ls, want in table:
        res = certifies(k, d, F(ws), F(bs), F(ls), icpt)
        got = math.floor(F(res["margin"]) * 10**6)
        rows.append({"n": n, "certified": res["certified"], "floor_1e6_margin": got,
                     "note_table": want, "equal": got == want})  # fmt: skip
    out["P2_table"] = rows
    bad = 0
    pairs = 0
    for k in range(32, k_last + 1):
        m = big_m(k, w, beta)
        for d in range(8, 7 + (k - 14) // 6 + 1):
            pairs += 1
            e = (d - SIGMA) / (2 * (k - 14) * m)
            if failed_hypotheses(k, w, beta, e) or margin(k, d, w, beta, e, icpt) <= 0:
                bad += 1
    out["P3_range"] = {"k_range": [32, k_last], "pairs": pairs, "failures": bad}
    out["as_planned"] = (
        out["P1_quadratic"].get("equals_1352_receipt", False)
        and all(row["certified"] and row["equal"] for row in rows)
        and bad == 0
    )
    return out


def best_side(k: int, d: int, intercept: F) -> dict[str, Any]:
    """The reviewer's own parameters: two float grid passes, then an exact check.

    The coarse pass takes w in hundredths and beta in units of 1e-5 over the note's whole
    domain; the fine pass takes w in units of 1/5000 and beta in units of 1e-7 around the
    coarse optimum. The side returned is checked exactly at 7 decimal places.
    """
    icpt = float(intercept)
    sig = float(SIGMA)
    g0, a0 = float(G0), float(A0)
    r = k - 31
    area_f = float(A31) + float(A_SLOPE) * r + r * r
    jump_f = float(V31) + float(V_SLOPE) * r
    s_f = k - float(S_OFFSET)
    j0 = icpt + (k - 29) * g0

    def scan(w_num: range, w_den: int, b_num: range, b_den: int) -> tuple[float, int, int]:
        best = (-1.0, 0, 0)
        for wi in w_num:
            w = wi / w_den
            cap_w = k - 2 * a0 - w
            if w <= 0 or 2 * a0 + 2 * w > k:
                continue
            for bi in b_num:
                beta = bi / b_den
                if not 0 < beta <= 0.014:
                    continue
                c = (beta * (area_f + j0) + cap_w * s_f - 0.354 * beta * jump_f
                     - 0.13 * 1.015 * (cap_w + 1 + 0.51 / w)
                     + g0 * (cap_w - (cap_w + 0.5 + 1 / (2 * w)) / 2))  # fmt: skip
                dd = (beta * beta * area_f + 2 * beta * cap_w * s_f + cap_w * cap_w
                      + 2 * (0.708 * beta) ** 2 * jump_f)  # fmt: skip
                disc = c * c - dd * (d - sig)
                if disc <= 0:
                    continue
                e = (c - math.sqrt(disc)) / dd
                if not (0 < e <= 0.015) or beta <= 0.0325 / w + e * (0.13 + 0.208 * beta):
                    continue
                side = k - e * (cap_w + beta * k)
                if side > best[0]:
                    best = (side, wi, bi)
        return best

    w_top = math.floor((k - 2 * a0) / 2 * 100)
    _, wi, bi = scan(range(100, w_top + 1), 100, range(600, 1401), 100000)
    side_f, wj, bj = scan(range(wi * 50 - 50, wi * 50 + 51), 5000, range(bi * 100 - 100, bi * 100 + 101), 10**7)
    w, beta = F(wj, 5000), F(bj, 10**7)
    side = F(math.floor(side_f * 10**7), 10**7)
    steps = 0
    while not certifies(k, d, w, beta, side, intercept)["certified"]:
        side -= F(1, 10**7)
        steps += 1
        if steps > 1000:
            raise SystemExit("search result not certifiable")
    res = certifies(k, d, w, beta, side, intercept)
    above = certifies(k, d, w, beta, side + F(1, 10**7), intercept)["certified"]
    return {"w": str(w), "beta": str(beta), "w_float": float(w), "beta_float": float(beta),
            "coarse_w": str(F(wi, 100)), "coarse_beta": str(F(bi, 100000)),
            "float_supremum": side_f, "side_7_places": str(side),
            "side_decimal": f"{float(side):.7f}", "margin_float": res["margin_float"],
            "next_7th_place_certified_same_parameters": above}  # fmt: skip


def run_search() -> dict[str, Any]:
    out: dict[str, Any] = {}
    for n, k, d, claim in SIX:
        row: dict[str, Any] = {"k": k, "d": d, "issue_claim": claim}
        for name, icpt in (("intercept_31", INTERCEPT_NOTE), ("intercept_31.06575", INTERCEPT_STATED)):
            row[name] = best_side(k, d, icpt)
            row[name]["claim_minus_reviewer_best"] = float(F(claim) - F(row[name]["side_7_places"]))
        out[str(n)] = row
    return out


def run_controls(k_last: int) -> dict[str, Any]:
    icpt = INTERCEPT_NOTE
    out: dict[str, Any] = {}
    n1 = check_general(F("13.863"), 32, W_GEN, BETA_GEN, E_MAX, INTERCEPT_STATED)
    out["N1"] = {"rejected": not n1["established"], "T1_value_float": n1["T1"]["value_float"],
                 "also_with_intercept_31": not check_general(F("13.863"), 32, W_GEN, BETA_GEN, E_MAX, icpt)["established"]}  # fmt: skip
    n2 = check_general(C1, 31, W_GEN, BETA_GEN, E_MAX, INTERCEPT_STATED)
    out["N2"] = {"rejected": not n2["established"], "T1_value_float": n2["T1"]["value_float"],
                 "failed_hypotheses": n2["failed_hypotheses_at_k0_and_e_max"]}  # fmt: skip
    n3 = check_general(C1, 32, W_GEN, F("0.0101"), E_MAX, INTERCEPT_STATED)
    out["N3"] = {"rejected": not n3["established"],
                 "failed_hypotheses": n3["failed_hypotheses_at_k0_and_e_max"]}  # fmt: skip
    n4 = check_row(F("13.99"), 2, 41, 60, C1, W_GEN, BETA_GEN, INTERCEPT_STATED)
    out["N4"] = {"rejected": not n4["established"], "first_failure": n4["first_failure"],
                 "sufficient_x_range": n4["sufficient_x_range"]}  # fmt: skip
    n5 = check_row(F("13.92"), 4, 32, k_last, C1, W_GEN, BETA_GEN, INTERCEPT_STATED)
    out["N5"] = {"rejected": not n5["established"], "first_failure": n5["first_failure"],
                 "sufficient_d_range": n5["sufficient_d_range"]}  # fmt: skip
    n6 = check_row(F("13.98"), 2, 42, k_last, C1, W_GEN, BETA_GEN, INTERCEPT_STATED)
    out["N6"] = {"rejected": not n6["established"], "first_failure": n6["first_failure"],
                 "sufficient_d_range": n6["sufficient_d_range"]}  # fmt: skip
    n8 = certifies(29, 8, F("3.79"), F("0.01124"), F("28.96767"), icpt)
    out["N8"] = {"rejected": not n8["certified"], "failed_hypotheses": n8["failed_hypotheses"]}
    n10 = check_general(C1, 32, W_GEN, BETA_GEN, E_MAX, INTERCEPT_STATED, F("0.99"))
    direct = direct_general(2000, C1, W_GEN, BETA_GEN, INTERCEPT_STATED, F("0.99"))
    out["N10_exploratory"] = {"two_affine_test_established": n10["established"], "T2": n10["T2"],
                              "direct_at_x_max_to_k_2000": direct}  # fmt: skip
    out["as_planned"] = all(out[name]["rejected"] for name in ("N1", "N2", "N3", "N4", "N5", "N6", "N8"))
    return out


def run_witness(rows_path: Path) -> dict[str, Any]:
    rows = json.loads(rows_path.read_text())["rows"]
    out: dict[str, Any] = {"rows": []}
    ok = True
    n7 = True
    for row in rows:
        n, k, d = int(row["n"]), int(row["k"]), int(row["d"])
        w, beta, side = F(row["w"]), F(row["beta"]), F(row["side"])
        claim = F(row["issue_claim"])
        entry: dict[str, Any] = {"n": n, "k": k, "d": d, "w": row["w"], "beta": row["beta"],
                                 "side": row["side"], "issue_claim": row["issue_claim"],
                                 "n_is_k2_minus_d": n == k * k - d,
                                 "claim_at_most_side": claim <= side,
                                 "side_minus_claim": str(side - claim)}  # fmt: skip
        for name, icpt in (("intercept_31", INTERCEPT_NOTE), ("intercept_31.06575", INTERCEPT_STATED)):
            entry[name] = certifies(k, d, w, beta, side, icpt)
            entry[name + "_claim_itself"] = certifies(k, d, w, beta, claim, icpt)["certified"]
        raised = certifies(k, d, w, beta, claim + F(1, 100000), INTERCEPT_STATED)
        entry["N7_raised_by_1e-5_rejected"] = not raised["certified"]
        entry["N7_margin_float"] = raised["margin_float"]
        n7 = n7 and not raised["certified"]
        ok = ok and entry["n_is_k2_minus_d"] and entry["claim_at_most_side"]
        ok = ok and entry["intercept_31.06575"]["certified"]
        out["rows"].append(entry)
    out["all_certified_with_intercept_31.06575"] = ok
    out["all_certified_with_intercept_31"] = all(r["intercept_31"]["certified"] for r in out["rows"])
    out["N7_as_planned"] = n7
    return out


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("command", choices=["all", "witness"])
    parser.add_argument("paths", type=Path, nargs="+")
    parser.add_argument("--receipt-1352", type=Path)
    parser.add_argument("--k-last", type=int, default=400)
    args = parser.parse_args()

    if args.command == "witness":
        rows_path, out_path = args.paths
        receipt = {"program": "r1379_theorem.py witness", **run_witness(rows_path)}
        out_path.write_text(json.dumps(receipt, indent=2) + "\n")
        good = receipt["all_certified_with_intercept_31.06575"] and receipt["N7_as_planned"]
        print("witness rows:", "ok" if good else "NOT ok", file=sys.stderr)
        return 0 if good else 1

    (out_path,) = args.paths
    general = {
        name: check_general(C1, 32, W_GEN, BETA_GEN, E_MAX, icpt)
        for name, icpt in (("intercept_31", INTERCEPT_NOTE), ("intercept_31.06575", INTERCEPT_STATED))
    }
    direct = {
        name: direct_general(args.k_last, C1, W_GEN, BETA_GEN, icpt)
        for name, icpt in (("intercept_31", INTERCEPT_NOTE), ("intercept_31.06575", INTERCEPT_STATED))
    }
    rows = {
        "a": check_row(F("13.92"), 5, 32, args.k_last, C1, W_GEN, BETA_GEN, INTERCEPT_NOTE),
        "b": check_row(F("13.99"), 2, 42, args.k_last, C1, W_GEN, BETA_GEN, INTERCEPT_NOTE),
    }
    t458 = reproduce_t458(args.receipt_1352, args.k_last)
    controls = run_controls(args.k_last)
    search = run_search()
    receipt = {
        "program": "r1379_theorem.py all",
        "sigma": str(SIGMA),
        "general": general,
        "general_direct_at_x_max": direct,
        "rows": rows,
        "t458": t458,
        "controls": controls,
        "search": search,
    }
    out_path.write_text(json.dumps(receipt, indent=2) + "\n")
    good = (
        all(g["established"] for g in general.values())
        and all(dg["failure_count"] == 0 for dg in direct.values())
        and all(row["established"] for row in rows.values())
        and t458["as_planned"]
        and controls["as_planned"]
    )
    print("general, rows, T-458 reproduction and controls:", "ok" if good else "NOT ok", file=sys.stderr)
    return 0 if good else 1


if __name__ == "__main__":
    sys.exit(main())
