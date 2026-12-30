"""Blind part of the review of issue 1421 (lane-r1421): written and run before the source was cloned.

It reads nothing of the source.  Inputs are the issue's own numbers (typed in below), what
main holds, and two packets on main used in place: the 1379 packet's board aggregates and the
1402 packet's checker of main's contraction inequality, imported as a module.

What it reports for the seven counts 775, 832, 891, 951, 952, 1014 and 1015:

  standing   the largest lower bound main states, the standing upper bound, and the gain of
             each claim over each (K1);
  reach      what main's contraction inequality (the audited Sections 2 to 7 behind T-458,
             with T-443's measure and the reserve 31.06575) certifies at each count where it
             applies, found by the 1402 packet's search and certified exactly (B1);
  centre     the reviewer's own stretching argument with the 1399 measure, in which a tile
             gains weight only where the measure is plain area (B2);
  ceiling    k sqrt(n / (k^2 - sigma8)): the bound a uniform stretch would give if every
             stretched tile of side lambda weighed lambda^2.  No claim may exceed it (B3);
  general    the issue's two general bounds evaluated at the seven counts (K2).

Usage:  r1421_blind.py AGGREGATES R1402_PROGRAMS_DIR ASSEMBLE.json MANIFEST.json OUT.json
"""

from __future__ import annotations

import importlib.util
import json
import math
import sys
from decimal import ROUND_FLOOR, Decimal, getcontext
from fractions import Fraction as F
from pathlib import Path
from typing import Any

getcontext().prec = 60

SIGMA8 = F(4950281786640, 618475290624)  # k^2 less the mass of the 1399 pattern, k >= 26
SIGMA7 = F(2197817169088645079, 312500000000000000)  # T-443

# (n, k, d, claimed side, the issue's "earlier lower bound", the issue's source of it)
CLAIMS = [
    (775, 28, 9, "27.936310", "27.928206996", "#1290"),
    (832, 29, 9, "28.948510", "28.9340142", "#1379"),
    (891, 30, 9, "29.954990", "29.9385699", "#1379"),
    (951, 31, 10, "30.918410", "30.918025906", "#1290"),
    (952, 31, 9, "30.959440", "30.9424512", "#1379"),
    (1014, 32, 10, "31.925360", "31.918333", "#1402"),
    (1015, 32, 9, "31.962850", "31.945913", "#1402"),
]
ISSUE_GAINS = {775: "0.008103", 832: "0.014496", 891: "0.016420", 951: "0.000384",
               952: "0.016989", 1014: "0.007027", 1015: "0.016937"}  # fmt: skip
T462_ROWS = {832: F("28.9340142"), 891: F("29.9385699"), 952: F("30.9424512")}
BYPRODUCTS_1402 = {1014: F("31.918123"), 1015: F("31.945818")}  # certified by the 1402 review
GENERAL = [("G1", F("19.10"), 30, 6, 20), ("G2", F("18.69"), 32, 5, 19)]  # a, k_min, r, c: r j <= k - c


def dec(x: F, places: int, rounding: str) -> str:
    q = Decimal(1).scaleb(-places)
    return str((Decimal(x.numerator) / Decimal(x.denominator)).quantize(q, rounding=rounding))


def sqrt_down(x: F, places: int) -> F:
    scale = 10 ** (2 * places)
    return F(math.isqrt(x.numerator * scale // x.denominator), 10**places)


def centre_only(k: int, d: int) -> dict[str, Any]:
    """The reviewer's centre-only stretch with the 1399 measure, in floats (exploratory).

    Conditional on Section 3 of the note behind T-458 (an inscribed unit tile in the preimage
    of every tile, for e <= 0.015, beta <= 0.014 and the guard), with the inset moved from
    10.72 to 12.72 so that an active preimage lies where the 1399 measure is plain area.
    A contradiction needs  c^2 - Fc^2 - (L^2 - n) rho > d - sigma8,  where c = k - 2 a0 - 1.44
    is the side of the core, Fc its contracted side, L = k - e M and rho = (1-b-e)^-2 - 1.
    """
    a0 = 12.72
    n = k * k - d
    need = d - float(SIGMA8)
    best: tuple[float, float, float, float] | None = None
    w_top = (k - 2 * a0) / 2
    if w_top <= 0.72:
        return {"admissible": False, "why": "2 a0 + 2 w <= k leaves no ramp of width 0.72"}
    guard_possible = False
    for wi in range(72, int(w_top * 100) + 1):
        w = wi / 100
        if 0.0325 / w >= 0.014:
            continue
        guard_possible = True
        for ei in range(1, 151):
            e = ei / 10000
            beta = 0.0325 / w + e * 0.13
            beta = (beta + 1e-9) / (1 - e * 0.208)
            if beta > 0.014:
                break
            b = beta * e
            cap_w = k - 2 * a0 - w
            big_m = cap_w + beta * k
            side = k - e * big_m
            c = k - 2 * a0 - 1.44
            fc = (1 - b) * c - e * (cap_w - 0.5184 / w)
            gain = c * c - fc * fc - (side * side - n) * ((1 - b - e) ** -2 - 1)
            if gain > need and (best is None or side > best[0]):
                best = (side, w, beta, e)
    if not guard_possible:
        return {"admissible": False, "why": "the guard beta > 0.0325/w fails for every w that fits"}
    if best is None:
        return {"admissible": True, "bound": None, "why": "no admissible parameter gives a contradiction"}
    return {"admissible": True, "bound_float": best[0], "w": best[1], "beta": best[2], "e": best[3]}


def main(argv: list[str]) -> int:
    agg, prog_dir, assemble, manifest, out_path = (Path(a) for a in argv[1:6])
    spec = importlib.util.spec_from_file_location("r1402_check", prog_dir / "r1402_check.py")
    assert spec is not None and spec.loader is not None
    r1402 = importlib.util.module_from_spec(spec)
    sys.modules["r1402_check"] = r1402
    spec.loader.exec_module(r1402)
    board = r1402.Board(agg)
    assert board.ok
    records = {int(r["n"]): r for r in json.loads(assemble.read_text())["assembled"]["records"]}
    entries = {int(e["n"]): e for e in json.loads(manifest.read_text())["entries"]}
    out: dict[str, Any] = {"sigma8": str(SIGMA8), "sigma8_float": float(SIGMA8), "rows": {}}
    ok = True
    for n, k, d, claim_s, earlier_s, earlier_src in CLAIMS:
        claim = F(claim_s)
        row: dict[str, Any] = {"k": k, "d": d, "j": d - 8, "n_is_k2_minus_d": n == k * k - d, "claim": claim_s}
        t180 = F(records[n]["reported_lower_bound"]["exact_form"])
        standing: dict[str, F] = {"T-180": t180}
        if n in T462_ROWS:
            standing["T-462"] = T462_ROWS[n]
        if k >= 32:
            if 8 <= d <= 7 + (k - 14) // 6:
                standing["T-458 family"] = k - (d - SIGMA7) / (2 * (k - 14))
            cc = k - F("13.864")
            x_up = cc - r1402.sqrt_fraction(cc * cc - (d - SIGMA7), 40, up=False)
            if 0 < x_up <= F("0.015") * (F("1.0103") * k - F("25.44")):
                standing["T-462 general statement"] = k - x_up
        holder = max(standing, key=lambda name: standing[name])
        best = standing[holder]
        row["main_standing_lower"] = {"holder": holder, "rounded_down_12": dec(best, 12, ROUND_FLOOR)}
        row["T180_rounded_down_12"] = dec(t180, 12, ROUND_FLOOR)
        row["gain_over_main_rounded_down_9"] = dec(claim - best, 9, ROUND_FLOOR)
        row["claim_above_main_standing"] = claim > best
        # The issue's comparison column.
        earlier = F(earlier_s)
        row["issue_earlier"] = {
            "value": earlier_s, "source": earlier_src,
            "claim_minus_earlier": str(claim - earlier),
            "issue_gain": ISSUE_GAINS[n],
            "issue_gain_is_difference_rounded_down_6": dec(claim - earlier, 6, ROUND_FLOOR) == ISSUE_GAINS[n],
            "issue_gain_is_difference_rounded_half_6": dec(claim - earlier, 6, "ROUND_HALF_EVEN") == ISSUE_GAINS[n],
            "earlier_is_what_main_states": dec(best, len(earlier_s.split(".")[1]), ROUND_FLOOR) == earlier_s,
            "earlier_minus_main_standing_float": float(earlier - best),
        }  # fmt: skip
        if n in BYPRODUCTS_1402:
            row["byproduct_of_1402_review"] = {"side": str(BYPRODUCTS_1402[n]),
                                               "claim_minus_it": str(claim - BYPRODUCTS_1402[n])}  # fmt: skip
        # Upper bounds.
        ups = {m: F(entries[m]["side_exact"]) for m in entries if m >= n}
        least = min(ups.values())
        row["upper"] = {"at_n": entries[n]["side_exact"], "tier": entries[n]["source_tier"],
                        "least_over_m_ge_n": str(least), "claim_strictly_below": claim < least,
                        "gap_rounded_down_6": dec(least - claim, 6, ROUND_FLOOR)}  # fmt: skip
        ok = ok and row["n_is_k2_minus_d"] and row["claim_above_main_standing"] and claim < least
        # B1: reach of main's contraction inequality (k >= 29).
        if k >= 29:
            j29 = r1402.J29_T462
            fb = r1402.float_best(board, k, d, float(j29), "main", float(r1402.A0_MAIN),
                                  float(r1402.E_MAX_MAIN), w_step=1000)  # fmt: skip
            entry: dict[str, Any] = {"float_search": fb}
            if fb["found"]:
                w = F(round(fb["w"] * 1000), 1000)
                beta = F(math.ceil(fb["beta"] * 10**7), 10**7)
                side = F(math.floor(fb["side_float"] * 10**6), 10**6)
                steps = 0
                while not r1402.certifies(board, k, d, w, beta, side, j29)["certified"] and steps < 500:
                    side -= F(1, 10**6)
                    steps += 1
                cert = r1402.certifies(board, k, d, w, beta, side, j29)
                entry["certified"] = cert["certified"]
                entry["certified_side_6_places"] = dec(side, 6, ROUND_FLOOR)
                entry["with"] = {"w": str(w), "beta": str(beta), "e_float": cert["e_float"],
                                 "margin_float": cert["margin_float"]}  # fmt: skip
                entry["claim_minus_reach"] = str(claim - side)
                entry["claim_above_reach"] = claim > side
                if (n, k, d) == (951, 31, 10):
                    entry["exclusion_at_reach_plus_2e-6"] = r1402.exclusion(board, k, d, side + F(2, 10**6), j29)
                    entry["exclusion_at_claim"] = r1402.exclusion(board, k, d, claim, j29)
            row["B1_reach_of_mains_inequality"] = entry
        else:
            row["B1_reach_of_mains_inequality"] = {"applies": False, "why": "the inequality is stated for k >= 29"}
        # B2: the reviewer's centre-only stretch.
        row["B2_centre_only_1399_measure"] = centre_only(k, d)
        # B3: the ceiling.
        ceiling = k * sqrt_down(F(n) / (k * k - SIGMA8), 20)
        row["B3_ceiling"] = {"rounded_down_6": dec(ceiling, 6, ROUND_FLOOR), "claim_below": claim < ceiling,
                             "x_ceiling_float": float(k - ceiling), "x_claim": str(k - claim)}  # fmt: skip
        ok = ok and claim < ceiling
        # Shares: where the claim sits between main and the ceiling.
        row["claim_share_of_main_to_ceiling"] = float((claim - best) / (ceiling - best))
        # K2: the general bounds.
        gen = {}
        for name, a, k_min, r, c in GENERAL:
            j = d - 8
            applies = k >= k_min and r * j <= k - c
            g: dict[str, Any] = {"applies": applies}
            if applies:
                v = k - F(j) / (2 * (k - a))
                g["bound_rounded_down_9"] = dec(v, 9, ROUND_FLOOR)
                g["claim_minus_bound_float"] = float(claim - v)
                g["claim_at_least_bound"] = claim >= v
                g["bound_above_main_standing"] = v > best
            gen[name] = g
        row["K2_general_bounds"] = gen
        # The effective width the claim amounts to: x = (d - sigma8) / (2 (k - a_eff)).
        row["effective_inset_a"] = float(k - (d - SIGMA8) / (2 * (k - claim)))
        out["rows"][str(n)] = row
    out["claims_increasing_in_n"] = all(F(CLAIMS[i][3]) < F(CLAIMS[i + 1][3]) for i in range(len(CLAIMS) - 1))
    # K2: the two general bounds against T-462's row a and T-458's family, k = 30..400.
    comp = {}
    for name, a, k_min, r, c in GENERAL:
        rows = total = above_t462 = above_t180_unknown = 0
        first_fail = None
        for k in range(k_min, 401):
            j = 1
            while r * j <= k - c:
                total += 1
                d = 8 + j
                v = k - F(j) / (2 * (k - a))
                t462 = None
                if k >= 32 and 8 <= d <= 7 + math.floor((k - F("13.92")) / 5):
                    t462 = k - (d - SIGMA7) / (2 * (k - F("13.92")))
                if t462 is None:
                    above_t180_unknown += 1
                elif v > t462:
                    above_t462 += 1
                elif first_fail is None:
                    first_fail = [k, d]
                rows += 1
                j += 1
        comp[name] = {"pairs_k_le_400": total, "above_T462_row_a_where_it_applies": above_t462,
                      "outside_T462_row_a": above_t180_unknown, "first_pair_not_above_T462_row_a": first_fail}  # fmt: skip
    out["K2_general_vs_T462_row_a"] = comp
    out["all_consistent"] = ok and out["claims_increasing_in_n"]
    out_path.write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
    brief = {n: {"main": r["main_standing_lower"], "gain": r["gain_over_main_rounded_down_9"],
                 "reach": r["B1_reach_of_mains_inequality"].get("certified_side_6_places"),
                 "centre": r["B2_centre_only_1399_measure"].get("bound_float", r["B2_centre_only_1399_measure"].get("why")),
                 "ceiling": r["B3_ceiling"]["rounded_down_6"], "a_eff": round(r["effective_inset_a"], 3)}
             for n, r in out["rows"].items()}  # fmt: skip
    sys.stdout.write(json.dumps(brief, indent=1) + "\n")
    sys.stdout.write(json.dumps({"all_consistent": out["all_consistent"], "general": comp}) + "\n")
    return 0 if out["all_consistent"] else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
