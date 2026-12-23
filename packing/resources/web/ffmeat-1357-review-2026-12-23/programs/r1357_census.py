#!/usr/bin/env python3
"""Control K8 of the stage 4 review of issue 1357, and the data half of K9: the counts of
the case analysis from its definition, and the source's shipped ledgers read as data.

From the exposition alone: 32 marks in rows of 5, 6, 5, 5, 6, 5; the two reflections of
the board generate a group of order four that permutes them; the cases are the orbits of
the four-element sets of unassigned labels. This program enumerates the orbits, counts
them a second way by Burnside's lemma, and finds the place of the orbit of {7, 12, 19,
24} when the lexicographically least members are sorted.

Then it reads, as data, the two ledgers and the route table of the source and checks
what the exposition says of them: every case id once, 9,093 EMPTY and one LOCAL at 8958,
the node totals, and the partition of the ids over the six grids.

Usage: python3 -I r1357_census.py SOURCE_DIR --json OUT
Standard library only. Written after reading the source's prose and before opening any
of its programs.
"""

from __future__ import annotations

import argparse
from itertools import combinations
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))

from r1357_marks import marks, reflections  # noqa: E402

REFERENCE_UNASSIGNED = (7, 12, 19, 24)
EXPECTED_GRID_CLASSES = {"coarse": 8981, "focus": 78, "medium": 11, "fine": 14, "mixed": 6, "extra": 4}


def orbits() -> tuple[int, list[tuple[int, ...]], int]:
    perms = reflections()
    subsets = list(combinations(range(32), 4))
    canonical = sorted({min(tuple(sorted(p[i] for i in s)) for p in perms) for s in subsets})
    fixed = sum(1 for p in perms for s in subsets if tuple(sorted(p[i] for i in s)) == s)
    return len(subsets), canonical, fixed


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("source", type=Path)
    parser.add_argument("--json", type=Path, required=True)
    args = parser.parse_args()

    total, canonical, fixed = orbits()
    perms = reflections()
    ref_orbit = sorted({tuple(sorted(p[i] for i in REFERENCE_UNASSIGNED)) for p in perms})
    checks: dict[str, bool] = {
        "32 marks, all distinct": len(set(marks())) == 32,
        "four symmetries, each a permutation of the labels": all(sorted(p) == list(range(32)) for p in perms) and len({tuple(p) for p in perms}) == 4,
        "35,960 four-element sets": total == 35960,
        "9,094 orbits by enumeration": len(canonical) == 9094,
        "9,094 orbits by Burnside": fixed == 4 * 9094,
        "the reference set is the least of its orbit": ref_orbit[0] == REFERENCE_UNASSIGNED,
        "its place among the sorted least members is 8958": canonical.index(ref_orbit[0]) == 8958,
    }

    primary = [line.split() for line in (args.source / "results/ledger.txt").read_text(encoding="ascii").splitlines()]
    second = [line.split() for line in (args.source / "results/second-ledger.txt").read_text(encoding="ascii").splitlines()]
    routes = json.loads((args.source / "proof/routes.json").read_text(encoding="utf-8"))
    listed = [i for r in routes[1:] for i in r["ids"]]
    by_grid = {r["grid"]: len(r["ids"]) for r in routes[1:]}
    by_grid[routes[0]["grid"]] = 9094 - len(listed)
    second_grid: dict[str, int] = {}
    for row in second:
        second_grid[row[3]] = second_grid.get(row[3], 0) + 1
    local_primary = [int(r[0]) for r in primary if r[1] == "LOCAL"]
    local_second = [int(r[0]) for r in second if r[1] == "LOCAL"]
    checks |= {
        "primary ledger: ids 0 to 9093, each once, in order": [int(r[0]) for r in primary] == list(range(9094)),
        "second ledger: ids 0 to 9093, each once, in order": [int(r[0]) for r in second] == list(range(9094)),
        "primary: 9,093 EMPTY, one LOCAL at 8958, nothing else": local_primary == [8958] and sum(1 for r in primary if r[1] == "EMPTY") == 9093,
        "second: 9,093 EMPTY, one LOCAL at 8958, nothing else": local_second == [8958] and sum(1 for r in second if r[1] == "EMPTY") == 9093,
        "the two ledgers agree on every verdict": [r[1] for r in primary] == [r[1] for r in second],
        "primary node total 118,946": sum(int(r[2]) for r in primary) == 118946,
        "second node total 92,460": sum(int(r[2]) for r in second) == 92460,
        "primary leaves 64,020 from full binary trees": sum((int(r[2]) + 1) // 2 for r in primary) == 64020 and all(int(r[2]) % 2 == 1 for r in primary),
        "primary: one captured leaf in all": sum(int(r[4]) for r in primary) == 1,
        "primary greatest depth 22": max(int(r[3]) for r in primary) == 22,
        "routes: listed ids distinct and in range": len(set(listed)) == len(listed) and all(0 <= i < 9094 for i in listed),
        "routes: classes per grid as the exposition tabulates": by_grid == EXPECTED_GRID_CLASSES,
        "routes: the reference case 8958 is on the coarse grid or listed once": listed.count(8958) <= 1,
    }
    differing = sum(1 for a, b in zip(primary, second) if a[2] != b[2])
    receipt = {
        "program": "r1357_census.py",
        "orbit_sizes": {str(k): sum(1 for c in canonical if len({tuple(sorted(p[i] for i in c)) for p in perms}) == k) for k in (1, 2, 4)},
        "reference_orbit": [list(s) for s in ref_orbit],
        "classes_per_grid_from_routes": by_grid,
        "classes_per_grid_in_second_ledger": second_grid,
        "ids_with_different_node_counts": differing,
        "reference_case_grid": next((r["grid"] for r in routes[1:] if 8958 in r["ids"]), routes[0]["grid"]),
        "reference_case_rows": {"primary": primary[8958], "second": second[8958]},
        "checks": checks,
        "verdict": "ACCEPTED" if all(checks.values()) else "REFUSED",
    }
    args.json.write_text(json.dumps(receipt, indent=1) + "\n", encoding="utf-8")
    for name, ok in checks.items():
        print(f"{'ok  ' if ok else 'FAIL'} {name}")
    print(receipt["verdict"])
    return 0 if receipt["verdict"] == "ACCEPTED" else 1


if __name__ == "__main__":
    raise SystemExit(main())
