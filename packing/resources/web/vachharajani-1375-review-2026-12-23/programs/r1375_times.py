"""The author's time receipt for the 12,007 parts, summed (lane-r1375).

Written after the findings freeze.  Reads `receipts/parts.tsv` of the source as data and
this lane's `out/sample.json`; reports the totals the README states and what the declared
sample of parts took in the recorded run.  Nothing here measures anything: the seconds are
the author's record.

Usage: python3 -I r1375_times.py PARTS_TSV SAMPLE_JSON
"""

from __future__ import annotations

import json
import re
import sys

rows = [line.rstrip("\n").split("\t") for line in open(sys.argv[1], encoding="utf-8")][1:]
sample = json.load(open(sys.argv[2], encoding="utf-8"))
seconds = sorted(float(row[2]) for row in rows)
extra = [float(row[3]) for row in rows if row[3]]
wanted = sorted({int(match.group(1)) for name in sample["sample"] for match in [re.search(r"(?:Part|Late|Rest)(\d{5})", name)] if match})
by_part = {int(row[0]): float(row[2]) for row in rows}
out = {
    "parts": len(rows),
    "part_numbers_are_0_to_12006": sorted(int(row[0]) for row in rows) == list(range(12007)),
    "files_late": sum(row[1].startswith("Late") for row in rows),
    "files_part": sum(row[1].startswith("Part") for row in rows),
    "parts_with_exception_seconds": len(extra),
    "evaluated_on_two_machines": sum(row[4] == "2" for row in rows),
    "total_core_hours": round(sum(seconds) / 3600, 1),
    "mean_seconds": round(sum(seconds) / len(seconds), 1),
    "percentile_95_seconds": seconds[int(0.95 * len(seconds))],
    "max_seconds": seconds[-1],
    "exception_seconds_total": round(sum(extra), 1),
    "sample_parts": wanted,
    "sample_seconds": [by_part[p] for p in wanted],
    "sample_core_hours": round(sum(by_part[p] for p in wanted) / 3600, 2),
}
sys.stdout.write(json.dumps(out) + "\n")
