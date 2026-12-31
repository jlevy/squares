"""Which Mathlib modules does the pinned project import, directly or through Mathlib?

Usage: python3 -I r1535_mathlib_closure.py PROJ BUILD_LIB
PROJ is the project root (with .lake/packages/mathlib checked out), BUILD_LIB the
directory holding Mathlib's built artifacts (`.../lib/lean`). Reads `import` lines as text,
starting from every .lean file of the project outside .lake, and follows them through
Mathlib's sources. Prints one JSON object: how many Mathlib modules are reached, and the
bytes of built artifacts of the modules that are not. It deletes nothing.
"""

import json
import re
import sys
from pathlib import Path

IMPORT = re.compile(
    r"^\s*(?:public\s+)?(?:meta\s+)?import\s+(?:all\s+)?([A-Za-z0-9_.«»'-]+)", re.MULTILINE
)


def emit(text: str) -> None:
    sys.stdout.write(text + "\n")


def main() -> None:
    proj, lib = Path(sys.argv[1]), Path(sys.argv[2])
    msrc = proj / ".lake/packages/mathlib"
    todo: list[str] = []
    for p in proj.rglob("*.lean"):
        if ".lake" in p.relative_to(proj).parts:
            continue
        todo.extend(IMPORT.findall(p.read_text(encoding="utf-8")))
    seen: set[str] = set()
    while todo:
        m = todo.pop()
        if m in seen or not m.startswith("Mathlib"):
            continue
        p = msrc / Path(*m.split(".")).with_suffix(".lean")
        if not p.is_file():
            continue
        seen.add(m)
        todo.extend(IMPORT.findall(p.read_text(encoding="utf-8")))
    total = sum(1 for _ in (msrc / "Mathlib").rglob("*.lean")) + 1
    unused_bytes = 0
    unused_files: list[str] = []
    for f in (lib / "Mathlib").rglob("*"):
        if not f.is_file():
            continue
        rel = f.relative_to(lib)
        stem = rel.as_posix().split(".")[0].replace("/", ".")
        if stem not in seen:
            unused_bytes += f.stat().st_size
            unused_files.append(rel.as_posix())
    out = {
        "mathlib_modules": total,
        "reached": len(seen),
        "unreached_artifact_files": len(unused_files),
        "unreached_artifact_bytes": unused_bytes,
        "imports_whole_mathlib": "Mathlib" in seen,
    }
    if len(sys.argv) > 3:
        Path(sys.argv[3]).write_text("\n".join(sorted(unused_files)) + "\n", encoding="utf-8")
    emit(json.dumps(out))


if __name__ == "__main__":
    main()
