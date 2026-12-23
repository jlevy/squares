"""Summarise the replay receipt of r1368_replay.py against the pre-registered sample.

Usage: python3 -I r1368_summary.py REPLAY.jsonl SAMPLE_ORDER.json PROOF_DIR OUT.json
"""

from __future__ import annotations

import csv
import json
import sys
from pathlib import Path


def main() -> None:
    order = json.loads(Path(sys.argv[2]).read_text())
    proof = Path(sys.argv[3])
    ref_cpu: dict[int, float] = {}
    for name in ("reference", "extra-reference", "views-rank-reference"):
        with (proof / f"{name}.csv").open(newline="") as f:
            ref_cpu.update({int(r["index"]): float(r["cpu"]) for r in csv.DictReader(f)})
    verdict: dict[int, str] = {}
    kind: dict[int, str] = {}
    cpu_all = 0.0
    cpu_first: dict[tuple[int, ...], float] = {}
    author_first: dict[tuple[int, ...], float] = {}
    largest = 0.0
    units = 0
    for line in Path(sys.argv[1]).read_text().splitlines():
        rec = json.loads(line)
        units += 1
        cpu_all += rec["cpu_s"]
        largest = max(largest, rec["cpu_s"])
        key = tuple(rec["classes"])
        cpu_first.setdefault(key, rec["cpu_s"])
        author_first.setdefault(key, rec["author_cpu_s"])
        for i in rec["classes"]:
            v = rec["verdict"][str(i)]
            if verdict.get(i, v) != v:
                raise SystemExit(f"class {i} has two different verdicts")
            verdict[i] = v
            kind[i] = rec["kind"]
    s1 = set(order["s1_order"])
    s2 = {i for b in order["s2_batch_order"] for i in b}
    done = set(verdict)
    match = {i for i in done if verdict[i] == "match"}
    here, there = sum(cpu_first.values()), sum(author_first.values())
    record = {
        "units_run": units, "distinct_units": len(cpu_first), "classes_replayed": len(done),
        "classes_matching_every_counter": len(match),
        "classes_not_matching": {str(i): verdict[i] for i in sorted(done - match)},
        "by_kind": {k: sum(1 for i in done if kind[i] == k) for k in ("ordinary", "extra", "conditional")},
        "S1": {"size": len(s1), "replayed": len(s1 & done), "missing": sorted(s1 - done)},
        "S2": {"size": len(s2), "replayed": len(s2 & done),
               "batches": len(order["s2_batch_order"]),
               "batches_replayed": sum(1 for b in order["s2_batch_order"] if set(b) <= done)},
        "outside_the_sample": sorted(done - s1 - s2),
        "cpu_seconds_all_runs": round(cpu_all, 1),
        "largest_single_process_cpu_seconds": round(largest, 1),
        "cpu_seconds_distinct_units": round(here, 1),
        "archived_cpu_seconds_same_units": round(there, 1),
        "speed_ratio_here_over_archive": round(here / there, 3) if there else None,
        "archived_cpu_seconds_all_2751": round(sum(ref_cpu.values()), 1),
        "estimated_full_replay_cpu_hours_here": round(sum(ref_cpu.values()) * here / there / 3600, 2) if there else None,
    }
    Path(sys.argv[4]).write_text(json.dumps(record, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(record))


if __name__ == "__main__":
    main()
