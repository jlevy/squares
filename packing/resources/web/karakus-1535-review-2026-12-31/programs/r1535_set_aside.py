"""List Mathlib build artifacts outside the import closure of given modules.

Usage: python3 -I r1535_set_aside.py PROJ BUILD_LIB ROOT_MODULE [ROOT_MODULE ...]
Prints, one per line and relative to BUILD_LIB, every file under BUILD_LIB/Mathlib that
belongs to a Mathlib module the roots do not import, directly or through any package of
the workspace. `import` lines are read as text. It deletes and moves nothing: the list
feeds `tar` in r1535_low_memory.sh, which sets those files aside while one module that
needs more memory than this container had is compiled, and puts them back.
"""

import re
import sys
from pathlib import Path

IMPORT = re.compile(
    r"^\s*(?:public\s+)?(?:meta\s+)?import\s+(?:all\s+)?([A-Za-z0-9_.«»'-]+)", re.MULTILINE
)


def main() -> None:
    proj, lib = Path(sys.argv[1]), Path(sys.argv[2])
    roots = [proj, proj / "vendor/evand", proj / "vendor/evand/above-int", proj / "vendor/lin"]
    roots += sorted(p for p in (proj / ".lake/packages").iterdir() if p.is_dir())
    seen: set[str] = set()
    todo = list(sys.argv[3:])
    while todo:
        m = todo.pop()
        if m in seen:
            continue
        rel = Path(*m.split(".")).with_suffix(".lean")
        src = next((r / rel for r in roots if (r / rel).is_file()), None)
        if src is None:
            continue
        seen.add(m)
        todo.extend(IMPORT.findall(src.read_text(encoding="utf-8")))
    for f in sorted((lib / "Mathlib").rglob("*")):
        if f.is_file():
            rel = f.relative_to(lib).as_posix()
            if rel.split(".")[0].replace("/", ".") not in seen:
                sys.stdout.write(rel + "\n")


if __name__ == "__main__":
    main()
