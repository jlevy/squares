"""The claim of issue 1416 against the record on main, and its own stated numbers.

Part 1 reads the standing verified side at every count 476 to 484 (22^2 - 8 to 22^2) from
the published witness manifest of the partition corpus/n-325-1024/witnesses/v1, and every
register entry that names one of those counts. A standing side below 22 at 476 would
refute the claim; a registered lower bound above 22 would contradict the grid.

Part 2 is arithmetic on what the issue states, with no table: the stated weight 475.98950
against 476 and 484, the number of start columns of the checker for side 22, and which
sides k of s(k^2 - 8) = k would stay open below the theorem of issue 1399 (k >= 24) if
the claims of issues 1405 (k = 23) and 1416 (k = 22) both held.

It follows the program of the 1405 lane (r1405_register.py), with the side as the one
difference of substance.

Usage: r1416_register.py MANIFEST.json RESULTS.yaml OUT.json
"""

from __future__ import annotations

import hashlib
import json
import sys
from fractions import Fraction
from pathlib import Path

import yaml

K = 22
N = K * K - 8
STATED_WEIGHT = Fraction(47598950, 100000)
# T-441 names 476 in its scope; the value is in the review of issue 1330
# (docs/project/reviews/review-2026-12-19-de-winter-1330-k2-minus-7-19-to-33.md, "B2").
T441_AT_476 = Fraction(21957, 1000)
# T-458: s(k^2 - 8) > k - 0.95/k for every k >= 10.
T458_AT_22 = K - Fraction(95, 100) / K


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
    lower = max(T441_AT_476, T458_AT_22)
    if lower > K:
        contradictions.append({"n": N, "registered_lower": str(lower)})
    # Standing sides at k^2 - 8 for every k of the partition below 24, to say which k the
    # family s(k^2 - 8) = k could still hold for and is not claimed for.
    family = []
    for k in range(19, 24):
        n = k * k - 8
        exact, tier = side[n]
        family.append(
            {
                "k": k,
                "n": n,
                "standing_side": exact,
                "standing_side_float": side_float[n],
                "standing_tier": tier,
                "grid_is_standing": Fraction(exact) == k,
            }
        )
    arithmetic = {
        "stated_weight": str(STATED_WEIGHT),
        "476_minus_stated_weight": str(N - STATED_WEIGHT),
        "484_minus_stated_weight": str(K * K - STATED_WEIGHT),
        "largest_c_with_stated_weight_below_484_minus_c": int(
            K * K - STATED_WEIGHT - Fraction(1, 10**9)
        ),
        "start_columns_for_side_22": (K + 1) // 2,
        "table_shape_expected": [6 * K, 6 * K],
        "line_rows_expected": K // 2,
        "unit_of_mass_denominator": 144 * 2**32,
        "tick_denominator_144_times_2_pow_44": 144 * 2**44,
        "stated_bounds": 538222840,
    }
    out = {
        "manifest_sha256": hashlib.sha256(manifest_bytes).hexdigest(),
        "claim": {"n": N, "k": K},
        "contradictions": contradictions,
        "rows": rows,
        "largest_count_with_standing_side_below_22": max(below) if below else None,
        "registered_lower_at_476": {
            "T-441": str(T441_AT_476),
            "T-458_at_k_22": str(T458_AT_22),
            "T-458_at_k_22_float": float(T458_AT_22),
            "larger": "T-441" if T441_AT_476 >= T458_AT_22 else "T-458",
        },
        "family_k2_minus_8_below_24": family,
        "arithmetic": arithmetic,
    }
    out_path.write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    sys.stdout.write(f"counts {len(rows)}, contradictions {len(contradictions)}\n")
    return 1 if contradictions else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
