"""The counts of this lane's replays against the logs of the folder, by lane-r1513.

Every `PASS AREA` and `PASS PERIODIC` line of the replay logs is held, field by field
apart from the seconds, to the line for the same table in the folder's logs (logs/*.log,
logs/repeat.log, logs/earlier-profiles/*.log), and the sums to the coverage table of the
folder's README. The one log of the ungrouped checker (A-50-7.45-portable-plain.log) is
left out: this lane did not run that checker.

Usage: r1513_logs.py FOLDER OUT_JSON REPLAY_LOG...
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

AREA = re.compile(r"PASS AREA (\S+) roots (\d+) nodes (\d+) leaves (\d+) minimum (\d+) seconds (\S+)")
PERIODIC = re.compile(r"PASS PERIODIC (\S+) regions (\d+) boxes (\d+) depth (\d+) seconds (\S+)")


def lines(path: Path) -> dict[str, tuple[int, ...]]:
    found: dict[str, tuple[int, ...]] = {}
    for row in path.read_text(encoding="utf-8", errors="replace").splitlines():
        for pattern in (AREA, PERIODIC):
            m = pattern.search(row)
            if m:
                found[m[1]] = tuple(int(v) for v in m.groups()[1:-1])
    return found


def main() -> int:
    folder, out = Path(sys.argv[1]), Path(sys.argv[2])
    theirs: dict[str, dict[str, tuple[int, ...]]] = {}
    for path in sorted((folder / "logs").rglob("*.log")):
        if "plain" in path.name:  # the ungrouped checker: another traversal, other counts
            continue
        for name, fields in lines(path).items():
            theirs.setdefault(name, {})[path.relative_to(folder / "logs").as_posix()] = fields
    rows = []
    seconds = 0.0
    for arg in sys.argv[3:]:
        text = Path(arg).read_text(encoding="utf-8", errors="replace")
        for pattern in (AREA, PERIODIC):
            seconds += sum(float(m[m.lastindex or 0]) for m in pattern.finditer(text))
        for name, fields in lines(Path(arg)).items():
            logs = theirs.get(name, {})
            rows.append({
                "table": name, "replay": Path(arg).name, "kind": "area" if len(fields) == 4 else "periodic",
                "fields": list(fields), "logs_of_the_folder": sorted(logs),
                "equal_to_every_log": bool(logs) and all(v == fields for v in logs.values()),
                "differing_logs": sorted(k for k, v in logs.items() if v != fields),
            })
    distinct = {r["table"]: r for r in rows}
    area = [r for r in distinct.values() if r["kind"] == "area"]
    periodic = [r for r in distinct.values() if r["kind"] == "periodic"]
    new_periodic = [r for r in periodic if r["table"].startswith("W-")]
    old_periodic = [r for r in periodic if not r["table"].startswith("W-")]
    summary = {
        "replayed_lines": len(rows), "distinct_tables": len(distinct),
        "every_line_equals_the_folder_logs": all(r["equal_to_every_log"] for r in rows),
        "lines_with_no_log_in_the_folder": [r["table"] for r in rows if not r["logs_of_the_folder"]],
        "lines_that_differ": [r["table"] for r in rows if r["differing_logs"]],
        "area_tables": len(area), "area_roots": sum(r["fields"][0] for r in area),
        "area_nodes": sum(r["fields"][1] for r in area), "area_leaves": sum(r["fields"][2] for r in area),
        "area_least_minimum_minus_2_48": min((r["fields"][3] for r in area), default=2**48) - 2**48,
        "new_periodic_tables": len(new_periodic), "new_periodic_regions": sum(r["fields"][0] for r in new_periodic),
        "new_periodic_boxes": sum(r["fields"][1] for r in new_periodic),
        "earlier_periodic_tables": len(old_periodic), "earlier_periodic_regions": sum(r["fields"][0] for r in old_periodic),
        "earlier_periodic_boxes": sum(r["fields"][1] for r in old_periodic),
        "sum_of_reported_seconds": round(seconds, 1),
    }
    out.write_text(json.dumps({"summary": summary, "rows": rows}, indent=1) + "\n", encoding="utf-8")
    sys.stdout.write(json.dumps(summary, indent=1) + "\n")
    return 0 if summary["every_line_equals_the_folder_logs"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
