"""The best registered lower bound on main at every count 325 to 1000, from main alone.

Issue 1434 says that at 457 counts between 442 and 1000 a bound of issue 1290 "is larger
than every registered lower bound". Above 324 there is no case file, and no kept tool
gives one number per count: the two general theorems (T-083, T-180) and the exact
families of small deficit come from `devtools.assemble_n1024_lower_bounds`, and every
other registered result above 324 names its counts in `results.yaml` and keeps its
values in its claim text or in the receipts of its review. This program puts them in one
table and refuses to run if `results.yaml` holds a result reaching 325 to 1000 that it
does not know how to read, so that a later registration cannot be missed silently.

Inputs, all from main or pinned by main:

- ASSEMBLE.json: `python -m devtools.assemble_n1024_lower_bounds --json-out` from
  `packing/`.
- RESULTS.yaml: `packing/frontier/results.yaml`.
- R1344.json: `de-winter-1344-review-2026-12-19/out/cleanroom_audit_receipt.json`
  (the 100 rows of T-454).
- R1330.json: `de-winter-1330-review-2026-12-19/out/frontier_comparison_1330.json`
  (the rows of T-441 and T-442 above 324).
- MANIFEST.json: the published witness manifest of `corpus/n-325-1024/witnesses/v1`.

For each count it gives the two lanes of the assembler, every other registered value at
the count itself, the best of those ("at the count"), the monotone floor (the best value
registered at any smaller count from 325 up, which s(m) <= s(n) for m <= n carries), the
larger of the two, and the upper bounds main holds (the standing witness and the grid).
It exits 1 if a registered lower bound exceeds the grid side or the standing side.

Irrational values (T-083, T-180) are carried as their 30-place floors; a comparison
that needs "strictly above the true value" asks for at least floor + 10^-30.

Usage: r1434_standing.py ASSEMBLE.json RESULTS.yaml R1344.json R1330.json MANIFEST.json
       OUT.csv OUT.json
"""

from __future__ import annotations

import csv
import hashlib
import json
import math
import re
import sys
from fractions import Fraction
from pathlib import Path
from typing import NoReturn

import yaml

LO, HI = 325, 1000
EPS30 = Fraction(1, 10**30)

# Every result of results.yaml whose n_values reach LO..HI must be listed here, with how
# its values are read. A result not listed stops the program.
HANDLED = {
    "T-441": "values from R1330.json rows with relation '>=' (14 counts)",
    "T-442": "exact s(k^2 - 7) = k, the value k at its counts",
    "T-443": "exact s(k^2 - 7) = k, the value k at its counts",
    "T-444": "a formalization of values T-442 holds",
    "T-467": "a formalization of values T-442 and T-443 hold",
    "T-454": "values from R1344.json comparison_records (100 counts)",
    "T-458": "five values in the claim text, and k - 0.95/k at k^2 - 8",
    "T-462": "six values in the claim text",
}
# The registered counts of the issue's claim, as its text gives them.
CLAIM_RANGES = (
    "442-454, 457-475, 485-520, 530-567, 577-616, 626-627, 630-667, 677-720, 730, "
    "734-774, 785-831, 842-890, 901-950, 962-1000"
)


def say(text: str) -> None:
    sys.stdout.write(text + "\n")


def stop(text: str) -> NoReturn:
    raise SystemExit(text)


def claimed_counts() -> list[int]:
    out: list[int] = []
    for part in CLAIM_RANGES.split(","):
        a, _, b = part.strip().partition("-")
        out.extend(range(int(a), int(b or a) + 1))
    return out


def dec(text: str) -> Fraction:
    return Fraction(text)


def claim_values(claim: str) -> dict[int, Fraction]:
    """`s(N) > p/q` statements of a claim text."""
    return {
        int(n): Fraction(int(p), int(q))
        for n, p, q in re.findall(r"s\((\d+)\) > (\d+)/(\d+)", claim)
    }


def main(argv: list[str]) -> int:
    a_path, r_path, p1344, p1330, m_path, out_csv, out_json = (Path(x) for x in argv[1:8])
    assembled = json.loads(a_path.read_bytes())["assembled"]["records"]
    results = yaml.safe_load(r_path.read_text(encoding="utf-8"))["results"]
    r1344 = json.loads(p1344.read_bytes())["comparison_records"]
    r1330 = json.loads(p1330.read_bytes())
    manifest_bytes = m_path.read_bytes()
    manifest = json.loads(manifest_bytes)

    by_id = {r["id"]: r for r in results}
    reaching = sorted(
        r["id"]
        for r in results
        if any(LO <= n <= HI for n in ((r.get("scope") or {}).get("n_values") or []))
    )
    unknown = [i for i in reaching if i not in HANDLED]
    if unknown:
        stop(f"results reaching {LO}..{HI} that this program cannot read: {unknown}")
    ranged = [
        r["id"]
        for r in results
        if "n_max" in (r.get("scope") or {}) and int(r["scope"]["n_max"]) >= LO
    ]
    if ranged:
        stop(f"results with a range scope reaching {LO}: {ranged}")

    # (value, strict, id) lists per count. strict False is ">=".
    at: dict[int, list[tuple[Fraction, bool, str]]] = {n: [] for n in range(LO, HI + 1)}
    lanes: dict[int, dict[str, str]] = {}
    for rec in assembled:
        n = int(rec["n"])
        if not LO <= n <= HI:
            continue
        v_id = rec["verified_lower_bound_source"]["theorem_id"]
        r_id = rec["reported_lower_bound_source"]["theorem_id"]
        if v_id == "T-083":
            v_val, v_text = dec(rec["t083_decimal_30"]), rec["t083_decimal_30"]
        else:
            v_val, v_text = (
                dec(rec["verified_lower_bound"]["value"]),
                rec["verified_lower_bound"]["value"],
            )
        if r_id == "T-180":
            r_val, r_text = dec(rec["t180_decimal_30"]), rec["t180_decimal_30"]
        elif r_id == "T-083":
            r_val, r_text = dec(rec["t083_decimal_30"]), rec["t083_decimal_30"]
        else:
            r_val, r_text = (
                dec(rec["reported_lower_bound"]["value"]),
                rec["reported_lower_bound"]["value"],
            )
        lanes[n] = {
            "verified_id": v_id,
            "verified": v_text,
            "reported_id": r_id,
            "reported": r_text,
        }
        at[n].append((v_val, False, v_id))
        at[n].append((r_val, False, r_id))

    t441 = set(by_id["T-441"]["scope"]["n_values"])
    t442 = set(by_id["T-442"]["scope"]["n_values"]) | set(by_id["T-443"]["scope"]["n_values"])
    seen441 = set()
    for row in r1330:
        n = int(row["n"])
        if not LO <= n <= HI:
            continue
        val = Fraction(row["exact_endpoint"])
        if row["relation"] == "=":
            if n not in t442:
                stop(f"R1330 exact row at {n} is not in the scope of T-442 or T-443")
            at[n].append((val, False, "T-442"))
        else:
            if n not in t441:
                stop(f"R1330 row at {n} is not in the scope of T-441")
            seen441.add(n)
            at[n].append((val, row["relation"] == ">", "T-441"))
    if seen441 != {n for n in t441 if LO <= n <= HI}:
        stop("T-441: the receipt and the scope name different counts above 324")
    for n in t442:
        k = math.isqrt(n + 7)
        if k * k - 7 != n:
            stop(f"T-442/T-443 count {n} is not k^2 - 7")
        if LO <= n <= HI and not any(i == "T-442" for _, _, i in at[n]):
            at[n].append((Fraction(k), False, "T-442"))

    t454 = set(by_id["T-454"]["scope"]["n_values"])
    if {int(r["n"]) for r in r1344} != t454:
        stop("T-454: the receipt and the scope name different counts")
    for row in r1344:
        at[int(row["n"])].append((dec(row["lower_bound"]), row["relation"] == ">", "T-454"))

    for tid in ("T-458", "T-462"):
        vals = claim_values(by_id[tid]["claim"])
        scope = {n for n in by_id[tid]["scope"]["n_values"] if LO <= n <= HI}
        if set(vals) != scope:
            stop(f"{tid}: claim text gives {sorted(vals)}, scope {sorted(scope)}")
        for n, v in vals.items():
            at[n].append((v, True, tid))
    for k in range(19, 32):
        n = k * k - 8
        if LO <= n <= HI:
            at[n].append((k - Fraction(95, 100) / k, True, "T-458"))

    # Some standing sides are closed forms; the comparison uses the stored float, exactly.
    # A registered lower bound equal to it is a closed count, and is counted apart.
    side = {int(e["n"]): Fraction(float(e["side_float"])) for e in manifest["entries"]}
    side_text = {int(e["n"]): str(e["side_exact"]) for e in manifest["entries"]}
    claimed = set(claimed_counts())

    rows = []
    floor_val, floor_from, floor_id = Fraction(18), 324, "s(324) = 18"
    for n in range(LO, HI + 1):
        best_val, _strict, best_id = max(at[n], key=lambda t: (t[0], t[1]))
        other = [
            f"{i}:{'>' if s else '>='}{float(v):.12g}"
            for v, s, i in at[n]
            if i not in (lanes[n]["verified_id"], lanes[n]["reported_id"])
        ]
        if floor_val > best_val:
            reg_val, reg_id, reg_from = floor_val, floor_id, floor_from
        else:
            reg_val, reg_id, reg_from = best_val, best_id, n
        grid = math.isqrt(n - 1) + 1
        rows.append(
            {
                "n": n,
                "claimed_in_1434": int(n in claimed),
                "verified_lane_id": lanes[n]["verified_id"],
                "verified_lane": lanes[n]["verified"],
                "reported_lane_id": lanes[n]["reported_id"],
                "reported_lane": lanes[n]["reported"],
                "other_registered_at_count": "; ".join(other),
                "best_at_count": str(best_val),
                "best_at_count_id": best_id,
                "floor_from_smaller_counts": str(floor_val),
                "floor_from_n": floor_from,
                "floor_id": floor_id,
                "best_registered": str(reg_val),
                "best_registered_float": f"{float(reg_val):.12f}",
                "best_registered_id": reg_id,
                "best_registered_from_n": reg_from,
                "upper_standing": side_text[n],
                "upper_standing_float": f"{float(side[n]):.12f}",
                "upper_grid": grid,
            }
        )
        if best_val > floor_val:
            floor_val, floor_from, floor_id = best_val, n, best_id

    contradictions = [
        r["n"]
        for r in rows
        if Fraction(r["best_registered"]) > min(side[r["n"]], Fraction(r["upper_grid"]))
    ]
    closed = [
        r["n"]
        for r in rows
        if Fraction(r["best_registered"]) == min(side[r["n"]], Fraction(r["upper_grid"]))
    ]
    with out_csv.open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    in_claim = [r for r in rows if r["claimed_in_1434"]]
    summary = {
        "range": [LO, HI],
        "manifest_sha256": hashlib.sha256(manifest_bytes).hexdigest(),
        "results_reaching_range": {i: HANDLED[i] for i in reaching},
        "claimed_counts": len(in_claim),
        "claimed_counts_first_last": [in_claim[0]["n"], in_claim[-1]["n"]],
        "claimed_counts_by_best_registered_id": {
            i: sum(1 for r in in_claim if r["best_registered_id"] == i)
            for i in sorted({r["best_registered_id"] for r in in_claim})
        },
        "claimed_counts_where_floor_exceeds_at_count": [
            r["n"] for r in in_claim if r["best_registered_from_n"] != r["n"]
        ],
        "claimed_counts_with_other_registered_at_count": [
            r["n"] for r in in_claim if r["other_registered_at_count"]
        ],
        "registered_lower_above_registered_upper": contradictions,
        "registered_lower_equal_to_upper": len(closed),
        "claimed_counts_closed_on_main": [n for n in closed if n in claimed],
        "rows": len(rows),
    }
    out_json.write_text(json.dumps(summary, indent=1) + "\n", encoding="utf-8")
    say(json.dumps({k: v for k, v in summary.items() if k != "results_reaching_range"}))
    return 1 if contradictions else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
