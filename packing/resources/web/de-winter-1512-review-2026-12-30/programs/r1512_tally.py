"""Tabulate the runs of r1512_matrix.sh: violations per corpus, path and copy of the checker.

Usage: r1512_tally.py DIR OUT.json NAME [NAME ...], where DIR holds run-NAME-BUILD.json,
run-NAME-BUILD-MNN.json and run-NAME-BUILD-MNN.exit for BUILD in "vector" and "scalar".
Prints a table of the number of violations and writes OUT.json with, for each copy, each
corpus and each path, the violations by kind of box and by test and the first violation
found. A violation is a bound above an exact value in its box, or an area value that
falls further than its allowance. "stop N" is a copy that ended the process with status
N. A copy counts as detected when any run of it has a violation or a stop. Written after
the source was read; standard library only.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

BUILDS = ["vector", "scalar"]


def read(folder: Path, stem: str) -> tuple[str, dict[str, object] | None]:
    stop = folder / f"{stem}.exit"
    if stop.exists():
        status = stop.read_text(encoding="utf-8").strip()
        return f"stop {status}", {"stopped_with_status": int(status)}
    path = folder / f"{stem}.json"
    if not path.exists():
        return "-", None
    data = json.loads(path.read_text(encoding="utf-8"))
    by_test = {
        f"{kind}.{key.removesuffix('_violations')}": int(value)
        for kind, row in data["by_kind"].items()
        for key, value in row.items()
        if key.endswith("_violations")
    }
    first = data["first_violations"][:1]
    return str(data["violations"]), {
        "table_sha256": data["table_sha256"],
        "eight_lane_path": data["eight_lane_path"],
        "boxes": sum(int(row["boxes"]) for row in data["by_kind"].values()),
        "violations": data["violations"],
        "by_kind_and_test": by_test,
        "first_violation": first[0] if first else None,
    }


def main(argv: list[str]) -> int:
    folder, out_path, names = Path(argv[1]), Path(argv[2]), argv[3:]
    found = {
        m.group(1)
        for p in folder.iterdir()
        if (m := re.fullmatch(r"run-.*-(M\d\d)\.(?:json|exit)", p.name))
    }
    copies = ["unchanged", *sorted(found)]
    columns = [(name, build) for name in names for build in BUILDS]
    width = max(len(f"{n}/{b[0]}") for n, b in columns) + 2
    head = "".join(f"{n + '/' + b[0]:>{width}}" for n, b in columns)
    sys.stdout.write(f"{'copy':<11}{head}  detected\n")
    report: dict[str, dict[str, object]] = {}
    detected: list[str] = []
    missed: list[str] = []
    for copy in copies:
        cells: list[str] = []
        row: dict[str, object] = {}
        hit = False
        for name, build in columns:
            suffix = "" if copy == "unchanged" else f"-{copy}"
            cell, entry = read(folder, f"run-{name}-{build}{suffix}")
            cells.append(cell)
            if entry is not None:
                row[f"{name}/{build}"] = entry
                hit = hit or cell not in {"0", "-"}
        report[copy] = row
        if copy != "unchanged":
            (detected if hit else missed).append(copy)
        line = "".join(f"{c:>{width}}" for c in cells)
        sys.stdout.write(f"{copy:<11}{line}  {'yes' if hit else 'no'}\n")
    summary = {"copies": len(copies) - 1, "detected": detected, "not_detected": missed}
    out = {"summary": summary, "runs": report}
    Path(out_path).write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
    sys.stdout.write(f"detected {len(detected)} of {len(copies) - 1}; not: {missed}\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
