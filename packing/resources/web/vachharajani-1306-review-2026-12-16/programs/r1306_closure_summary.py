"""Summarize the import graph: the theorem's closure and the size of each part of the proof.

Written after the source was read. Reads ``graph.json`` (from ``r1306_graph.py``), which is
too large to keep, and writes the counts the review quotes, with the graph's digest.

Usage::

    python3 r1306_closure_summary.py graph.json OUT.json
"""

from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

PARTS = {
    "theorem": ["SqPack.R38CanonicalEleven"],
    "definitions_and_measure_cover": ["SqPack.MeasureCover", "SqPack.Squares"],
    "spine_k_ge_15": ["SqPack.Draft.R35Spine"],
    "family_k_ge_15": ["SqPack.Draft.R36Large"],
    "near16": ["SqPack.Draft.R32Near16"],
    "thin_family": ["SqPack.Draft.R35Family"],
    "wall_roots": ["SqPack.Draft.R35WallAll"],
    "from_thirteen": ["SqPack.Draft.R36Family13"],
    "cell_163": ["SqPack.Draft.R36Seam163"],
    "cell_190": ["SqPack.Draft.R36Border190", "SqPack.Draft.R36RootBorderFacts",
                 "SqPack.Draft.R36CellBorderFacts"],
    "cell_115": ["SqPack.T2.R6Exact11"],
    "cell_138": ["SqPack.T2.R6Exact12"],
    "cells_115_138": ["SqPack.R38SmallRelease"],
    "audit_module": ["SqPack.Audit"],
}


def main() -> int:
    raw = Path(sys.argv[1]).read_bytes()
    data = json.loads(raw)
    g = data["modules"]

    def closure(roots: list[str]) -> set[str]:
        seen: set[str] = set()
        stack = list(roots)
        while stack:
            m = stack.pop()
            if m in seen or m not in g:
                continue
            seen.add(m)
            stack.extend(g[m]["imports"])
        return seen

    def size(mods: set[str]) -> dict:
        return {
            "modules": len(mods),
            "bytes": sum(g[m]["bytes"] for m in mods),
            "lines": sum(g[m]["lines"] for m in mods),
            "decide_kernel": sum(g[m]["decide_kernel"] for m in mods),
            "modules_with_decide_kernel": sum(1 for m in mods if g[m]["decide_kernel"]),
        }

    top = closure(PARTS["theorem"])
    external: dict[str, int] = {}
    missing: list[str] = []
    for m in top:
        for i in g[m]["imports"]:
            if i not in g:
                head = i.split(".")[0]
                if head in ("SqPack", "SquarePacking", "SquarePackingArchive"):
                    missing.append(i)
                external[head] = external.get(head, 0) + 1
    fam = closure(PARTS["family_k_ge_15"])
    out = {
        "commit": data["commit"], "project": data["project"],
        "graph_sha256": hashlib.sha256(raw).hexdigest(),
        "all_modules": size(set(g)),
        "parts": {k: size(closure(v)) for k, v in PARTS.items()},
        "from_thirteen_beyond_family": size(closure(PARTS["from_thirteen"]) - fam),
        "cell_163_beyond_family": size(closure(PARTS["cell_163"]) - fam),
        "cell_190_beyond_family": size(closure(PARTS["cell_190"]) - fam),
        "external_import_roots_of_theorem_closure": external,
        "missing_project_modules": sorted(set(missing)),
        "vendored_modules_in_theorem_closure": sorted(m for m in top if not m.startswith("SqPack.")),
        "modules_outside_theorem_closure": len(set(g) - top),
    }
    Path(sys.argv[2]).write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(out, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
