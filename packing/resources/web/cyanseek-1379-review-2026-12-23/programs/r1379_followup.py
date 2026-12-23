#!/usr/bin/env python3
"""Standing values, the method's reach at the six counts, and the source's own output.

Written by lane-r1379 AFTER the frozen programs had run and after the source was read.
It decides nothing about the general statement, which `r1379_theorem.py` decided before
the source was opened; it answers three bookkeeping questions with the frozen module's
functions:

    standing    what main holds at the six counts, the exact gains, and the issue's
                "previous" column as facts
    supremum    how far the note's inequality reaches at each count along the guard
                boundary (the frozen search was a grid and stopped short at 952)
    compare     the source's printed slacks and margins against the frozen receipts,
                and its six direct budgets recomputed from this packet's aggregates

    python3 -I r1379_followup.py standing ASSEMBLE.json MANIFEST.json OUT.json
    python3 -I r1379_followup.py supremum BOARD_AGGREGATES.json OUT.json
    python3 -I r1379_followup.py compare THEOREM.json WITNESS.json BOARD_AGGREGATES.json \\
        CHECK.stdout BOARD_CHECK.stdout ROWS.json OUT.json
"""

from __future__ import annotations

import json
import math
import re
import sys
from fractions import Fraction
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))
import r1379_theorem as T  # noqa: E402

F = Fraction

# What main holds, read from packing/frontier/results.yaml at ac282685c7.
T458 = {833: "2896767/100000", 891: "598771/20000", 892: "749247/25000",
        952: "773561/25000", 953: "3097177/100000"}  # fmt: skip
T441 = {833: "144837/5000"}
# lower_bounds_dec16/best.csv of JoostdeWinter/square-packing at c2621e8 (issue 1290's
# table): rows main closed without replay, so main holds none of them.
TABLE_1290 = {832: "28.931751402", 833: "28.956568957", 891: "29.934959854",
              892: "29.958600909", 952: "30.93787802", 953: "30.960449313"}  # fmt: skip
ISSUE_PREVIOUS = {832: "28.931751402", 833: "28.96767", 891: "29.93855",
                  892: "29.96988", 952: "30.94244", 953: "30.97177"}  # fmt: skip
ISSUE_INCREASE = {832: "0.002262798", 833: "0.0000071", 891: "0.0000199",
                  892: "0.0000062", 952: "0.0000112", 953: "0.0000037"}  # fmt: skip


def standing(assemble: Path, manifest: Path) -> dict[str, Any]:
    records = {int(r["n"]): r for r in json.loads(assemble.read_text())["assembled"]["records"]}
    entries = {int(e["n"]): e for e in json.loads(manifest.read_text())["entries"]}
    out: dict[str, Any] = {}
    ok = True
    for n, k, d, claim_s in T.SIX:
        claim = F(claim_s)
        rec = records[n]
        t180 = F(rec["reported_lower_bound"]["exact_form"])
        t083 = F(rec["t083_decimal_30"])
        scoped = F(T458[n]) if n in T458 else None
        best = max(x for x in (t180, t083, scoped) if x is not None)
        upper = F(entries[n]["side_exact"])
        row = {
            "k": k, "d": d, "claim": claim_s, "claim_exact": str(claim),
            "main_scoped_lower": T458.get(n), "main_scoped_lower_id": "T-458" if n in T458 else None,
            "main_earlier_scoped_lower": T441.get(n),
            "main_general_lower_T180_30_places": rec["t180_decimal_30"],
            "main_general_lower_T083_30_places": rec["t083_decimal_30"],
            "main_standing_lower": str(best),
            "main_standing_lower_id": "T-458" if scoped is not None and best == scoped else "T-180",
            "gain_over_main_standing": str(claim - best),
            "gain_over_main_standing_float": float(claim - best),
            "main_upper": entries[n]["side_exact"],
            "main_upper_holder": entries[n]["author"],
            "main_upper_tier": entries[n]["source_tier"],
            "claim_strictly_below_upper": claim < upper,
            "gap_to_upper": str(upper - claim),
            "claim_squared_minus_n": str(claim * claim - n),
            "issue_previous": ISSUE_PREVIOUS[n],
            "issue_previous_is_main_scoped": scoped is not None and F(ISSUE_PREVIOUS[n]) == scoped,
            "issue_previous_is_1290_table": F(ISSUE_PREVIOUS[n]) == F(TABLE_1290[n]),
            "issue_increase": ISSUE_INCREASE[n],
            "issue_increase_is_exact": F(ISSUE_INCREASE[n]) == claim - F(ISSUE_PREVIOUS[n]),
            "table_1290_row": TABLE_1290[n],
            "gain_over_1290_table": str(claim - F(TABLE_1290[n])),
        }
        ok = ok and row["claim_strictly_below_upper"] and claim > best and row["issue_increase_is_exact"]
        out[str(n)] = row
    out["all_new_and_below_upper"] = ok
    return out


def boundary_side(k: int, d: int, w: float, j_at_k: float) -> tuple[float, float, float]:
    """Side and (beta, e) with beta 1e-7 beyond the guard boundary.

    The offset leaves room to round the side down at 7 places: a lower side means a
    larger e and a tighter guard, so a side on the boundary itself cannot be rounded.
    """
    sig, g0, a0 = float(T.SIGMA), float(T.G0), float(T.A0)
    r = k - 31
    area = float(T.A31) + float(T.A_SLOPE) * r + r * r
    jump = float(T.V31) + float(T.V_SLOPE) * r
    s = k - float(T.S_OFFSET)
    cap_w = k - 2 * a0 - w
    beta, e = 0.01, 0.01
    for _ in range(60):
        c = (beta * (area + j_at_k) + cap_w * s - 0.354 * beta * jump
             - 0.13 * 1.015 * (cap_w + 1 + 0.51 / w)
             + g0 * (cap_w - (cap_w + 0.5 + 1 / (2 * w)) / 2))  # fmt: skip
        dd = beta * beta * area + 2 * beta * cap_w * s + cap_w * cap_w + 2 * (0.708 * beta) ** 2 * jump
        disc = c * c - dd * (d - sig)
        if disc <= 0:
            return -1.0, beta, e
        e = (c - math.sqrt(disc)) / dd
        beta = 0.0325 / w + e * (0.13 + 0.208 * beta) + 1e-7
    if not (0 < e <= 0.015 and 0 < beta <= 0.014):
        return -1.0, beta, e
    return k - e * (cap_w + beta * k), beta, e


def supremum(aggregates: Path) -> dict[str, Any]:
    agg = json.loads(aggregates.read_text())["aggregates"]
    out: dict[str, Any] = {}
    for n, k, d, claim_s in T.SIX:
        row: dict[str, Any] = {"k": k, "d": d, "issue_claim": claim_s}
        exact_j = F(agg[str(k)]["J"])
        for name, intercept in (
            ("intercept_31", T.INTERCEPT_NOTE),
            ("intercept_31.06575", T.INTERCEPT_STATED),
            ("exact_line_integral", exact_j - (k - 29) * T.G0),
        ):
            j_at_k = float(intercept + (k - 29) * T.G0)
            best = (-1.0, 0, 0.0)
            for wi in range(1000, math.floor((k - 21.44) / 2 * 1000) + 1):
                side, beta, _ = boundary_side(k, d, wi / 1000, j_at_k)
                if side > best[0]:
                    best = (side, wi, beta)
            side_f, wi, beta_f = best
            w = F(wi, 1000)
            beta = F(math.ceil(beta_f * 10**9), 10**9)
            side = F(math.floor(side_f * 10**7), 10**7)
            for _ in range(50):
                if T.certifies(k, d, w, beta, side, intercept)["certified"]:
                    break
                side -= F(1, 10**7)
            else:
                raise SystemExit(f"no certifiable side near the boundary at n = {n}")
            row[name] = {
                "w": str(w), "beta": str(beta), "float_supremum_on_boundary": side_f,
                "certified_side_7_places": f"{float(side):.7f}",
                "claim_certifiable_at_7_places": F(claim_s) <= side,
                "claim_minus_float_supremum": float(F(claim_s)) - side_f,
            }  # fmt: skip
        out[str(n)] = row
    return out


def compare(
    theorem: Path, witness: Path, aggregates: Path, check_out: Path, board_out: Path, rows: Path
) -> dict[str, Any]:
    th = json.loads(theorem.read_text())
    wi = json.loads(witness.read_text())
    agg = json.loads(aggregates.read_text())["aggregates"]
    text = check_out.read_text()
    out: dict[str, Any] = {}
    slacks = re.findall(r"positive affine slack at 32 (\S+) increment (\S+)", text)
    g = th["general"]["intercept_31.06575"]
    out["slack_1_is_twice_T1"] = (
        F(slacks[0][0]) == 2 * F(g["T1"]["value_at_k0"]) and F(slacks[0][1]) == 2 * F(g["T1"]["slope"])
    )
    out["slack_2_is_T2"] = (
        F(slacks[1][0]) == F(g["T2"]["value_at_k0"]) and F(slacks[1][1]) == F(g["T2"]["slope"])
    )
    printed = {int(n): int(m) for n, m in re.findall(r"s\((\d+)\) > \S+\s+margin x 10\^9 >= (\d+)", text)}
    mine = {r["n"]: math.floor(F(r["intercept_31.06575"]["margin"]) * 10**9) for r in wi["rows"]}
    out["source_margins_1e9"] = printed
    out["reviewer_margins_1e9"] = mine
    out["margins_equal"] = printed == mine
    out["source_passed"] = "PASS six endpoints and uniform arithmetic" in text

    # The uncollected budget of Sections 4 to 7, from this packet's aggregates, with the
    # exact line integral: n - (integral of pJ + steps + rotation + line mass - unused).
    btext = board_out.read_text()
    bprinted = {int(n): int(m) for n, m in re.findall(r"(\d+) direct margin x 10\^9 >= (\d+)", btext)}
    direct: dict[int, int] = {}
    for row in json.loads(rows.read_text())["rows"]:
        n, k = int(row["n"]), int(row["k"])
        w, beta, side = F(row["w"]), F(row["beta"]), F(row["side"])
        a = agg[str(k)]
        area, jump, col = F(a["A"]), F(a["V"]), F(a["S"])
        lines, j, g0 = F(a["line_mass_both_directions"]), F(a["J"]), F(a["G0"])
        cap_w = k - 2 * T.A0 - w
        e = (k - side) / (cap_w + beta * k)
        b = beta * e
        integral = (1 - b) ** 2 * area - 2 * (1 - b) * e * cap_w * col + (e * cap_w) ** 2
        rho = F("0.708") * b
        steps = rho * (1 + 2 * rho) * jump
        rotation = F("0.26") * F("1.015") * e * (cap_w + 1 + F("0.51") / w)
        unused = 2 * b * j + 2 * e * g0 * (cap_w - (cap_w + F(1, 2) + 1 / (2 * w)) / 2)
        gap = n - (integral + steps + rotation + lines - unused)
        direct[n] = math.floor(gap * 10**9)
    out["source_direct_1e9"] = bprinted
    out["reviewer_direct_1e9"] = direct
    out["direct_equal"] = bprinted == direct
    out["source_board_passed"] = "PASS reference totals for k=29..34 and six direct budgets" in btext
    out["all_agree"] = all(
        out[key] for key in ("slack_1_is_twice_T1", "slack_2_is_T2", "margins_equal",
                             "source_passed", "direct_equal", "source_board_passed")
    )  # fmt: skip
    return out


def main() -> int:
    command, *paths = sys.argv[1:]
    args = [Path(p) for p in paths]
    if command == "standing":
        result = standing(args[0], args[1])
        good = result["all_new_and_below_upper"]
    elif command == "supremum":
        result = supremum(args[0])
        good = True
    elif command == "compare":
        result = compare(*args[:6])
        good = result["all_agree"]
    else:
        raise SystemExit(__doc__)
    args[-1].write_text(json.dumps({"program": f"r1379_followup.py {command}", **result}, indent=2) + "\n")
    print(command, "ok" if good else "NOT ok", file=sys.stderr)
    return 0 if good else 1


if __name__ == "__main__":
    sys.exit(main())
