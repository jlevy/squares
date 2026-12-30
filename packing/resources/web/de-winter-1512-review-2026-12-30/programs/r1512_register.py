"""The claims of issue 1512 against the record on main.

Part 1 reads the standing verified side at every count from 720 to 729 from the
published witness manifest of the partition corpus/n-325-1024/witnesses/v1, and every
register entry whose scope names one of those counts. A standing side below 27 at any of
them would refute the claim; an exact value already registered at 720 would make it old.

Part 2 reads the register entries the issue's family statement s(k^2 - 9) = k for every
k >= 27 is assembled from, and the entries the two structural statements lean on, by
their identifiers: what each says, its class, and the counts in its scope. The
identifiers are the ones main held when the review was written.

It follows the program of the 1424 packet (r1424_register.py).

Usage: r1512_register.py MANIFEST.json RESULTS.yaml OUT.json
"""

from __future__ import annotations

import hashlib
import json
import sys
from fractions import Fraction
from pathlib import Path

import yaml

SIDE = 27
COUNTS = range(720, 730)
FAMILY = {
    "T-588": "k = 28, issue 1498",
    "T-589": "k = 29, issue 1498",
    "T-586": "k = 30, issue 1496",
    "T-579": "k = 31, issue 1490",
    "T-548": "k >= 32, issue 1450",
    "T-549": "the limits of the cover of issue 1450",
    "T-587": "s(1671) = 41, issue 1496, same checker core",
}


def main(argv: list[str]) -> int:
    manifest_path, results_path, out_path = (Path(a) for a in argv[1:4])
    manifest_bytes = manifest_path.read_bytes()
    manifest = json.loads(manifest_bytes)
    side = {
        int(e["n"]): (str(e["side_exact"]), str(e["source_tier"])) for e in manifest["entries"]
    }
    results = yaml.safe_load(results_path.read_text(encoding="utf-8"))["results"]
    contradictions = []
    rows = []
    for n in COUNTS:
        entries = [
            {
                "id": r["id"],
                "kind": r["kind"],
                "class": f"{r.get('verification')}/{r.get('confirmation')}",
                "headline": r.get("headline"),
            }
            for r in results
            if n in ((r.get("scope") or {}).get("n_values") or [])
        ]
        exact, tier = side[n]
        if Fraction(exact) < SIDE:
            contradictions.append({"n": n, "standing_side": exact})
        rows.append(
            {
                "n": n,
                "d": SIDE * SIDE - n,
                "standing_side": exact,
                "standing_tier": tier,
                "register_entries": entries,
            }
        )
    by_id = {r["id"]: r for r in results}
    family = []
    for key, role in FAMILY.items():
        r = by_id.get(key)
        if r is None:
            family.append({"id": key, "role": role, "on_main": False})
            continue
        family.append(
            {
                "id": key,
                "role": role,
                "on_main": True,
                "kind": r["kind"],
                "class": f"{r.get('verification')}/{r.get('confirmation')}",
                "headline": r.get("headline"),
                "n_values": (r.get("scope") or {}).get("n_values"),
            }
        )
    exact_at_720 = [
        e
        for e in rows[0]["register_entries"]
        if e["kind"] == "optimality" and not str(e["class"]).startswith("V0")
    ]
    out = {
        "manifest_sha256": hashlib.sha256(manifest_bytes).hexdigest(),
        "results_sha256": hashlib.sha256(results_path.read_bytes()).hexdigest(),
        "claim": {"n": 720, "k": SIDE},
        "contradictions": contradictions,
        "verified_exact_value_already_registered_at_720": exact_at_720,
        "rows": rows,
        "family_and_dependencies": family,
    }
    out_path.write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    sys.stdout.write(f"counts {len(rows)}, contradictions {len(contradictions)}\n")
    return 1 if contradictions else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
