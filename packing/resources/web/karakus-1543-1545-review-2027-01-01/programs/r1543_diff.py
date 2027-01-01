"""Which Lean modules changed between the previous pin and this one, by import closure.

Reads `git diff --name-status 098ae00 da42491` (a text file made in the clone, which is never
checked out) and the closure files r1543_closure.py wrote, and lists for each closure the
changed files that are in it. A closure holds everything its root imports, so one with no
changed file is the same source text at both pins.

Usage: python3 -I r1543_diff.py NAME_STATUS.txt NAME=CLOSURE.json ... > diff-closures.json
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

PREFIXES = (
    ("vendor/evand/above-int/", ""),
    ("vendor/evand/", ""),
    ("vendor/lin/", ""),
    ("", ""),
)


def module_of(path: str) -> str | None:
    if not path.endswith(".lean"):
        return None
    for prefix, _ in PREFIXES:
        if path.startswith(prefix):
            return path[len(prefix) : -len(".lean")].replace("/", ".")
    return None


def main() -> int:
    rows = [
        line.split("\t") for line in Path(sys.argv[1]).read_text("utf-8").splitlines() if line
    ]
    changed = {module_of(r[-1]): r[0] for r in rows if module_of(r[-1])}
    status: dict[str, int] = {}
    for r in rows:
        status[r[0]] = status.get(r[0], 0) + 1
    out: dict[str, object] = {
        "files_changed": len(rows),
        "by_status": status,
        "lean_files_changed": len(changed),
        "lean_files_under_SquarePacking": len(
            [m for m in changed if m.startswith("SquarePacking")]
        ),
        "other_files": sorted(r[-1] for r in rows if not r[-1].endswith(".lean")),
        "closures": {},
    }
    closures: dict[str, object] = {}
    for arg in sys.argv[2:]:
        name, path = arg.split("=", 1)
        mods = json.loads(Path(path).read_text("utf-8"))["module_list"]
        hit = sorted(m for m in mods if m in changed)
        closures[name] = {
            "modules": len(mods),
            "changed": len(hit),
            "added": [m for m in hit if changed[m] == "A"],
            "modified": [m for m in hit if changed[m] != "A"],
        }
    out["closures"] = closures
    json.dump(out, sys.stdout, indent=1, ensure_ascii=False)
    sys.stdout.write("\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
