"""The claim of issue 1405 against the record on main, and its own stated numbers.

Part 1 reads the standing verified side at every count 521 to 529 (23^2 - 8 to 23^2) from
the published witness manifest of the partition corpus/n-325-1024/witnesses/v1, and every
register entry that names one of those counts. A standing side below 23 at 521 would
refute the claim; a registered lower bound above 23 would contradict the grid.

Part 2 is arithmetic on the numbers the issue states, with no witness: the stated mass
as an exact fraction against 521 and 529, the factorisation of its denominator, the tick
unit the issue names, and the number of start columns for side 23.

Usage: r1405_register.py MANIFEST.json RESULTS.yaml OUT.json
"""

from __future__ import annotations

import hashlib
import json
import sys
from fractions import Fraction
from pathlib import Path

import yaml

K = 23
N = K * K - 8
MASS = Fraction(40277894071985, 77309411328)
STATED_DECIMAL = "520.9960001001471"
# T-441 names 521 in its scope and gives the value only in the review of issue 1330
# (docs/project/reviews/review-2026-12-19-de-winter-1330-k2-minus-7-19-to-33.md, "B2").
T441_AT_521 = Fraction(229589, 10000)
# T-458: s(k^2 - 8) > k - 0.95/k for every k >= 10.
T458_AT_23 = K - Fraction(95, 100) / K


def factor(n: int) -> dict[str, int]:
    out: dict[str, int] = {}
    p = 2
    while p * p <= n:
        while n % p == 0:
            out[str(p)] = out.get(str(p), 0) + 1
            n //= p
        p += 1
    if n > 1:
        out[str(n)] = out.get(str(n), 0) + 1
    return out


def main(argv: list[str]) -> int:
    manifest_path, results_path, out_path = (Path(a) for a in argv[1:4])
    manifest_bytes = manifest_path.read_bytes()
    manifest = json.loads(manifest_bytes)
    side = {
        int(e["n"]): (str(e["side_exact"]), str(e["source_tier"])) for e in manifest["entries"]
    }
    results = yaml.safe_load(results_path.read_text(encoding="utf-8"))["results"]
    rows = []
    contradictions = []
    for n in range(N, K * K + 1):
        entries = [
            {
                "id": r["id"],
                "kind": r["kind"],
                "class": f"{r.get('verification')}/{r.get('confirmation')}",
            }
            for r in results
            if n in ((r.get("scope") or {}).get("n_values") or [])
        ]
        exact, tier = side[n]
        if Fraction(exact) < K:
            contradictions.append({"n": n, "standing_side": exact})
        rows.append(
            {
                "n": n,
                "d": K * K - n,
                "standing_side": exact,
                "standing_tier": tier,
                "register_entries": entries,
            }
        )
    side_float = {int(e["n"]): float(e["side_float"]) for e in manifest["entries"]}
    below = [n for n in side_float if (K - 1) ** 2 < n <= K * K and side_float[n] < K]
    lower = max(T441_AT_521, T458_AT_23)
    if lower > K:
        contradictions.append({"n": N, "registered_lower": str(lower)})
    gap_n = N - MASS
    gap_k2 = K * K - MASS
    arithmetic = {
        "mass": str(MASS),
        "mass_is_in_lowest_terms": MASS.denominator == 77309411328,
        "mass_decimal_17": f"{float(MASS):.13f}",
        "stated_decimal": STATED_DECIMAL,
        "stated_decimal_agrees_to_13_places": f"{float(MASS):.13f}" == STATED_DECIMAL,
        "denominator_factors": factor(MASS.denominator),
        "denominator_equals_18_times_2_pow_32": MASS.denominator == 18 * 2**32,
        "mass_times_144_times_2_pow_32_is_integer": (MASS * 144 * 2**32).denominator == 1,
        "521_minus_mass": str(gap_n),
        "521_minus_mass_float": float(gap_n),
        "529_minus_mass": str(gap_k2),
        "529_minus_mass_float": float(gap_k2),
        "largest_c_with_mass_below_529_minus_c": (gap_k2.numerator - 1) // gap_k2.denominator,
        "start_columns_for_side_23": (K + 1) // 2,
        "tick_denominator_144_times_2_pow_44": 144 * 2**44,
        "smallest_accepted_bound_12071_ticks": float(Fraction(12071, 144 * 2**44)),
        "accepted_over_bound_calls": 197590909 / 457914638,
    }
    out = {
        "manifest_sha256": hashlib.sha256(manifest_bytes).hexdigest(),
        "claim": {"n": N, "k": K},
        "contradictions": contradictions,
        "rows": rows,
        "largest_count_with_standing_side_below_23": max(below) if below else None,
        "registered_lower_at_521": {
            "T-441": str(T441_AT_521),
            "T-458_at_k_23": str(T458_AT_23),
            "T-458_at_k_23_float": float(T458_AT_23),
            "larger": "T-441" if T441_AT_521 >= T458_AT_23 else "T-458",
        },
        "arithmetic": arithmetic,
    }
    out_path.write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    sys.stdout.write(
        f"counts {len(rows)}, contradictions {len(contradictions)}, "
        f"521 - mass = {gap_n} = {float(gap_n):.13f}\n"
    )
    return 1 if contradictions else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
