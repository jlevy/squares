"""Import closure of a Lean module inside a source tree, read as text.

Usage: python3 -I r1543_closure.py PROJ ROOT_MODULE [ROOT_MODULE ...]
Prints one JSON object: the project modules reachable from the roots through
`import` lines (public, private, meta or plain), with file, line and byte counts.
It reads files only; it runs nothing from the tree.
"""

import json
import re
import sys
from pathlib import Path

IMPORT = re.compile(
    r"^\s*(?:public\s+)?(?:meta\s+)?import\s+(?:all\s+)?([A-Za-z0-9_.«»'-]+)", re.MULTILINE
)
SRC = (
    ("", "SquarePacking"),
    ("vendor/evand", "Sqpack"),
    ("vendor/evand/above-int", "AboveInt"),
    ("vendor/lin", "CenteredMaximal"),
)


def locate(proj: Path, mod: str) -> Path | None:
    rel = Path(*mod.split(".")).with_suffix(".lean")
    for src, _ in SRC:
        p = proj / src / rel
        if p.is_file():
            return p
    return None


def emit(text: str) -> None:
    sys.stdout.write(text + "\n")


def main() -> None:
    proj = Path(sys.argv[1])
    todo = list(sys.argv[2:])
    seen: dict[str, Path] = {}
    external: set[str] = set()
    while todo:
        m = todo.pop()
        if m in seen or m in external:
            continue
        p = locate(proj, m)
        if p is None:
            external.add(m)
            continue
        seen[m] = p
        todo.extend(IMPORT.findall(p.read_text(encoding="utf-8")))
    lines = sum(p.read_text(encoding="utf-8").count("\n") for p in seen.values())
    size = sum(p.stat().st_size for p in seen.values())
    tops: dict[str, int] = {}
    for m in seen:
        key = ".".join(m.split(".")[:2])
        tops[key] = tops.get(key, 0) + 1
    emit(
        json.dumps(
            {
                "roots": sys.argv[2:],
                "modules": len(seen),
                "lines": lines,
                "bytes": size,
                "by_prefix": dict(sorted(tops.items())),
                "external_roots": sorted({e.split(".")[0] for e in external}),
                "module_list": sorted(seen),
            },
            indent=1,
        )
    )


main()
