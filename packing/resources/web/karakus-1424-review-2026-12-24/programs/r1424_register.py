"""The claim of issue 1424 against the record on main, and its own stated numbers.

Part 1 reads the standing verified side at every count k^2 - 8 to k^2 for k = 19, 20, 21
from the published witness manifest of the partition corpus/n-325-1024/witnesses/v1, and
every register entry that names one of those counts. A standing side below k at k^2 - 8
would refute the claim; a registered lower bound at or above k would settle it already.

Part 2 is arithmetic on what the issue states, with no table: the stated masses against
k^2 - 8, and the registered lower bounds at the three counts (T-441 as replayed in the
review of issue 1330, T-458 at k).

It follows the program of the 1416 lane (r1416_register.py).

Usage: r1424_register.py MANIFEST.json RESULTS.yaml OUT.json
"""

from __future__ import annotations

import hashlib
import json
import sys
from fractions import Fraction
from pathlib import Path

import yaml

SIDES = (19, 20, 21)
STATED_MASS = {
    19: Fraction(352999350477, 10**9),
    20: Fraction(391999435054, 10**9),
    21: Fraction(432998700010, 10**9),
}
# T-441 names the counts in its scope; the values are in the review of issue 1330
# (docs/project/reviews/review-2026-12-19-de-winter-1330-k2-minus-7-19-to-33.md).
T441 = {353: Fraction(18971, 1000), 392: Fraction(799, 40), 433: Fraction(10487, 500)}
STATED_EARLIER = {
    353: Fraction(18971, 1000),
    392: Fraction(19975, 1000),
    433: Fraction(20974, 1000),
}
STATED_BOUNDS = {
    19: (198747289, 194730052),
    20: (113299292, 110498548),
    21: (111098624, 108293164),
}


def main(argv: list[str]) -> int:
    manifest_path, results_path, out_path = (Path(a) for a in argv[1:4])
    manifest_bytes = manifest_path.read_bytes()
    manifest = json.loads(manifest_bytes)
    side = {
        int(e["n"]): (str(e["side_exact"]), str(e["source_tier"])) for e in manifest["entries"]
    }
    side_float = {int(e["n"]): float(e["side_float"]) for e in manifest["entries"]}
    results = yaml.safe_load(results_path.read_text(encoding="utf-8"))["results"]
    contradictions = []
    per_side = []
    for k in SIDES:
        n0 = k * k - 8
        rows = []
        for n in range(n0, k * k + 1):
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
            if Fraction(exact) < k:
                contradictions.append({"n": n, "standing_side": exact})
            rows.append(
                {
                    "n": n,
                    "d": k * k - n,
                    "standing_side": exact,
                    "standing_tier": tier,
                    "register_entries": entries,
                }
            )
        t458 = k - Fraction(95, 100) / k
        lower = max(T441[n0], t458)
        if lower >= k:
            contradictions.append({"n": n0, "registered_lower": str(lower)})
        below = [n for n in side_float if (k - 1) ** 2 < n <= k * k and side_float[n] < k]
        primary, alternate = STATED_BOUNDS[k]
        per_side.append(
            {
                "k": k,
                "n": n0,
                "rows": rows,
                "largest_count_with_standing_side_below_k": max(below) if below else None,
                "registered_lower": {
                    "T-441": str(T441[n0]),
                    "T-441_float": float(T441[n0]),
                    "T-458_at_k": str(t458),
                    "T-458_at_k_float": float(t458),
                    "larger": "T-441" if T441[n0] >= t458 else "T-458",
                    "issue_states_earlier_bound": str(STATED_EARLIER[n0]),
                    "issue_figure_equals_T-441": STATED_EARLIER[n0] == T441[n0],
                },
                "stated_mass": str(STATED_MASS[k]),
                "n_minus_stated_mass": str(n0 - STATED_MASS[k]),
                "n_minus_stated_mass_float": float(n0 - STATED_MASS[k]),
                "stated_bounds_primary_alternate": [primary, alternate],
                "alternate_over_primary": round(alternate / primary, 6),
            }
        )
    out = {
        "manifest_sha256": hashlib.sha256(manifest_bytes).hexdigest(),
        "claim": [{"n": k * k - 8, "k": k} for k in SIDES],
        "contradictions": contradictions,
        "sides": per_side,
    }
    out_path.write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    sys.stdout.write(f"sides {len(per_side)}, contradictions {len(contradictions)}\n")
    return 1 if contradictions else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
