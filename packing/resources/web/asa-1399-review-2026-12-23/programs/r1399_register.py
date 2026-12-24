"""K1 of the review of issue 1399: the claim against the record on main.

For every k from 24 to 32 and every count n with k^2 - 8 <= n <= k^2 (81 counts, all at
most 1024) this reads the standing verified side from the published witness manifest of
the partition corpus/n-325-1024/witnesses/v1 and every register entry that names the
count, and reports any standing side below k (a contradiction of the claim) and any
registered lower bound above k. It also reports, for each k, the largest count whose
standing side is below k, which is how far the record's packings are from the claim.

Usage: r1399_register.py MANIFEST.json RESULTS.yaml OUT.json
"""

from __future__ import annotations

import hashlib
import json
import re
import sys
from fractions import Fraction
from pathlib import Path

import yaml

BOUND = re.compile(r"s\((\d+)\)\s*(>=|>|≥)\s*(\d+)/(\d+)")

# T-441 names six of the counts in its scope and gives their values only in the review of
# issue 1330 (docs/project/reviews/review-2026-12-19-de-winter-1330-k2-minus-7-19-to-33.md,
# "B2"), from which they are copied here: non-strict lower bounds.
T441 = {
    568: Fraction(119803, 5000),
    617: Fraction(124811, 5000),
    668: Fraction(259637, 10000),
    721: Fraction(5393, 200),
    776: Fraction(279663, 10000),
    833: Fraction(144837, 5000),
}


def main(argv: list[str]) -> int:
    manifest_path, results_path, out_path = (Path(a) for a in argv[1:4])
    manifest_bytes = manifest_path.read_bytes()
    manifest = json.loads(manifest_bytes)
    side = {
        int(e["n"]): Fraction(e["side_exact"]) if e["kind"] == "rational" else None
        for e in manifest["entries"]
    }
    side_float = {int(e["n"]): float(e["side_float"]) for e in manifest["entries"]}
    tier = {int(e["n"]): e["source_tier"] for e in manifest["entries"]}
    results = yaml.safe_load(results_path.read_text(encoding="utf-8"))["results"]

    rows = []
    contradictions = []
    for k in range(24, 33):
        below = [
            n for n in sorted(side_float) if (k - 1) ** 2 < n <= k * k and side_float[n] < k
        ]
        for n in range(k * k - 8, k * k + 1):
            entries = []
            best_lower: Fraction | None = None
            best_lower_id = None
            for r in results:
                ns = (r.get("scope") or {}).get("n_values") or []
                if n not in ns:
                    continue
                entries.append(
                    {
                        "id": r["id"],
                        "kind": r["kind"],
                        "class": f"{r.get('verification')}/{r.get('confirmation')}",
                    }
                )
                text = json.dumps(r, ensure_ascii=False, default=str)
                for m in BOUND.finditer(text):
                    if int(m.group(1)) != n:
                        continue
                    v = Fraction(int(m.group(3)), int(m.group(4)))
                    if best_lower is None or v > best_lower:
                        best_lower, best_lower_id = v, r["id"]
            if n in T441 and (best_lower is None or T441[n] > best_lower):
                best_lower, best_lower_id = T441[n], "T-441"
            exact = side[n]
            standing_below = side_float[n] < k if exact is None else exact < k
            lower_above = best_lower is not None and best_lower > k
            if standing_below or lower_above:
                contradictions.append(
                    {
                        "n": n,
                        "k": k,
                        "standing_below": standing_below,
                        "lower_above": lower_above,
                    }
                )
            rows.append(
                {
                    "k": k,
                    "n": n,
                    "d": k * k - n,
                    "standing_side": str(exact) if exact is not None else repr(side_float[n]),
                    "standing_tier": tier[n],
                    "standing_equals_k": exact == k,
                    "register_entries": entries,
                    "best_registered_lower": None if best_lower is None else str(best_lower),
                    "best_registered_lower_float": None
                    if best_lower is None
                    else float(best_lower),
                    "best_registered_lower_id": best_lower_id,
                }
            )
        rows.append(
            {
                "k": k,
                "largest_count_with_standing_side_below_k": max(below) if below else None,
                "its_d": (k * k - max(below)) if below else None,
                "its_side_float": side_float[max(below)] if below else None,
            }
        )
    out = {
        "manifest_sha256": hashlib.sha256(manifest_bytes).hexdigest(),
        "counts_checked": sum(1 for r in rows if "n" in r),
        "contradictions": contradictions,
        "rows": rows,
    }
    out_path.write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    sys.stdout.write(f"counts {out['counts_checked']}, contradictions {len(contradictions)}\n")
    return 1 if contradictions else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
