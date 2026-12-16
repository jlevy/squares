"""List which modules of the theorem's import closure have compiled output here.

Written after the findings freeze.  Reads the import graph written by r1306_graph.py and
the directory where the builds left their .olean files, and writes, for every project
module with an .olean, the SHA-256 of its source at the pin and of its .olean, and the
counts of built and unbuilt modules for the theorem's closure and for the closure of
each named root.  A module whose source in the build tree differs from the pin is
flagged: there is one, the module this lane split (split_corner_atoms.py).

Usage: python3 -I replay_summary.py GRAPH.json BUILD_DIR OUT.json ROOT...
"""

import hashlib
import json
import sys
from pathlib import Path

graph_path, build_dir, out_path, *roots = sys.argv[1:]
BUILD = Path(build_dir)
LIB = BUILD / ".lake" / "build" / "lib" / "lean"

with open(graph_path, encoding="utf-8") as handle:
    MODULES = json.load(handle)["modules"]


def closure(names: list[str]) -> set[str]:
    seen: set[str] = set()
    stack = list(names)
    while stack:
        module = stack.pop()
        if module in seen or module not in MODULES:
            continue
        seen.add(module)
        stack.extend(MODULES[module]["imports"])
    return seen


def olean(module: str) -> Path:
    return (LIB / Path(*module.split("."))).with_suffix(".olean")


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    built: dict[str, dict[str, object]] = {}
    for module, info in MODULES.items():
        path = olean(module)
        if not path.exists():
            continue
        source = (BUILD / Path(*module.split("."))).with_suffix(".lean")
        tree_digest = digest(source)
        entry: dict[str, object] = {
            "source_sha256_at_pin": info["sha256"],
            "olean_sha256": digest(path),
            "olean_bytes": path.stat().st_size,
            "decide_kernel": info["decide_kernel"],
        }
        if tree_digest != info["sha256"]:
            entry["built_from_other_text_sha256"] = tree_digest
        built[module] = entry
    parts: dict[str, dict[str, object]] = {}
    for root in roots:
        members = closure([root])
        missing = sorted(m for m in members if m not in built)
        parts[root] = {
            "modules": len(members),
            "built_here": len(members) - len(missing),
            "not_built_here": len(missing),
            "decide_kernel_total": sum(MODULES[m]["decide_kernel"] for m in members),
            "decide_kernel_built_here": sum(MODULES[m]["decide_kernel"] for m in members if m in built),
            "not_built_listed": missing if len(missing) <= 150 else f"{len(missing)} modules, not listed",
        }
    result = {
        "program": "replay_summary.py",
        "project_modules_with_olean": len(built),
        "built_from_other_text": sorted(m for m, e in built.items() if "built_from_other_text_sha256" in e),
        "parts": parts,
        "built": dict(sorted(built.items())),
    }
    with open(out_path, "w", encoding="utf-8") as handle:
        json.dump(result, handle, indent=1)
        handle.write("\n")
    print(len(built), "modules with compiled output")
    for root, part in parts.items():
        print(root, part["built_here"], "of", part["modules"])


if __name__ == "__main__":
    main()
