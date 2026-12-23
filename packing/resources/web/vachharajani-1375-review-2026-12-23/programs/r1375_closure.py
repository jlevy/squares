"""Import closure of named modules inside one Lake source tree (lane-r1375).

Written after the checker freeze.  Reads `import` lines only; prints the modules of the
tree that the targets depend on, in an order in which each comes after its imports, with
line and byte counts.  Standard library only; run with ``python3 -I``.

Usage: r1375_closure.py SOURCE_ROOT [--json OUT] MODULE...
"""

from __future__ import annotations

import json
import sys
from pathlib import Path


def imports(path: Path) -> list[str]:
    """Modules a file imports (header lines only)."""
    found = []
    in_comment = False
    for line in path.read_text(encoding="utf-8").splitlines():
        text = line.strip()
        if in_comment:
            in_comment = "-/" not in text
            continue
        if text.startswith("/-"):
            in_comment = "-/" not in text
            continue
        if not text or text.startswith("--"):
            continue
        if text.startswith(("import ", "public import ", "meta import ")):
            found.extend(word for word in text.split()[1:] if word not in ("import", "all", "public", "meta"))
            continue
        if text.startswith("module"):
            continue
        break
    return found


def main(argv: list[str]) -> int:
    """Print the closure."""
    out_path = None
    if "--json" in argv:
        at = argv.index("--json")
        out_path = argv[at + 1]
        del argv[at : at + 2]
    root = Path(argv[0])
    order: list[str] = []
    seen: set[str] = set()
    external: set[str] = set()

    def visit(module: str) -> None:
        if module in seen:
            return
        seen.add(module)
        path = root / (module.replace(".", "/") + ".lean")
        if not path.is_file():
            external.add(module)
            return
        for dep in imports(path):
            visit(dep)
        order.append(module)

    for target in argv[1:]:
        visit(target)
    rows = []
    for module in order:
        data = (root / (module.replace(".", "/") + ".lean")).read_bytes()
        rows.append({"module": module, "lines": data.count(b"\n"), "bytes": len(data)})
    result = {"targets": argv[1:], "modules": rows, "external": sorted(external), "total_lines": sum(r["lines"] for r in rows), "total_bytes": sum(r["bytes"] for r in rows)}
    if out_path:
        Path(out_path).write_text(json.dumps(result, indent=1) + "\n", encoding="utf-8")
    sys.stdout.write(f"{len(rows)} modules, {result['total_lines']} lines, {result['total_bytes']} bytes; external: {sorted(external)}\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
