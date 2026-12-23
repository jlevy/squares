"""Cross-check of the source's schedules against this lane's clean-room class table (issue 1368).

Written by review lane r30 AFTER the checker freeze and after the source's data files were
opened (it reads their column names).  It decides nothing about any class; it checks that the
proof's bookkeeping covers every class exactly once and that the conditional classes are the
ones the four-view lemma allows.

  masks      every class index of the source carries the mask of this lane's class table
  partition  schedule.csv, extra.csv and views-rank.csv are disjoint and cover 0..2750;
             views.csv and remaining.csv are empty
  order      `order` is a permutation of 0..2750 whose first 164 entries are exactly the
             conditional classes (so a conditional class may assume only conditional
             classes, itself included, in the other three views)
  family     the classes with one vacancy on each six-mark row, 108 by this lane's count,
             and whether they are all conditional
  records    every reference row is PASS with stalled = failed = 0, gap = 0 and
             nodes <= limit; totals of nodes and terminals

Usage: python3 -I r1368_schedules.py PROOF_DIR CLASSES.json OUT.json
"""

from __future__ import annotations

import csv
import json
import sys
from pathlib import Path


def rows(path: Path) -> list[dict[str, str]]:
    with path.open(newline="") as f:
        return list(csv.DictReader(f))


def main() -> None:
    proof = Path(sys.argv[1])
    classes = json.loads(Path(sys.argv[2]).read_text())
    mine = {c["index"]: int(c["mask"]) for c in classes["all"]}
    family = set(classes["one_vacancy_per_six_mark_row"]["indices"])
    sched = {name: rows(proof / f"{name}.csv") for name in ("schedule", "extra", "views-rank", "views", "remaining")}
    refs = {name: rows(proof / f"{name}.csv") for name in ("reference", "extra-reference", "views-rank-reference")}
    idx = {name: [int(r["index"]) for r in rs] for name, rs in sched.items()}
    every = idx["schedule"] + idx["extra"] + idx["views-rank"]
    mask_bad = sum(int(r["mask"], 16) != mine[int(r["index"])] for name in ("schedule", "extra", "views-rank")
                   for r in sched[name])
    order = [int(x) for x in (proof / "order").read_text().split()]
    cond = set(idx["views-rank"])
    ref_rows = [r for rs in refs.values() for r in rs]
    ok_rows = sum(r["status"] == "PASS" and r["stalled"] == "0" and r["failed"] == "0" and r["gap"] == "0"
                  and int(r["nodes"]) <= int(r["limit"]) for r in ref_rows)
    modes = sorted({int(r["mode"]) for rs in sched.values() for r in rs if "mode" in r})
    rank_bit = {name: sum(bool(int(r["mode"]) & 8388608) for r in sched[name]) for name in ("schedule", "extra", "views-rank")}
    record = {
        "counts": {k: len(v) for k, v in idx.items()},
        "mask_mismatches": mask_bad,
        "partition_ok": sorted(every) == list(range(2751)),
        "order_is_permutation": sorted(order) == list(range(2751)),
        "first_164_of_order_are_the_conditional_classes": set(order[:164]) == cond,
        "six_row_family": {"classes": len(family), "all_conditional": family <= cond,
                           "equal_to_first_108_of_order": set(order[:108]) == family},
        "reference_rows": len(ref_rows), "reference_rows_pass_and_closed": ok_rows,
        "nodes": sum(int(r["nodes"]) for r in ref_rows),
        "terminals": sum(int(r["terminals"]) for r in ref_rows),
        "recorded_cpu_seconds": round(sum(float(r["cpu"]) for r in ref_rows), 1),
        "recorded_cpu_seconds_conditional": round(sum(float(r["cpu"]) for r in refs["views-rank-reference"]), 1),
        "largest_recorded_cpu_seconds": round(max(float(r["cpu"]) for r in ref_rows), 1),
        "distinct_modes": modes, "classes_using_the_width_cut": rank_bit,
    }
    record["pass"] = (record["mask_mismatches"] == 0 and record["partition_ok"] and record["order_is_permutation"]
                      and record["first_164_of_order_are_the_conditional_classes"] and ok_rows == 2751
                      and not idx["views"] and not idx["remaining"])
    Path(sys.argv[3]).write_text(json.dumps(record, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(record))


if __name__ == "__main__":
    main()
