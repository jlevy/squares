"""Summarize the partial replay of issue 1293: modules built here and classes they exclude.

This lane's own program, written after the source was read. It reads the replay log (one
JSON object per `lake build`), the source tree for the class lists, and prints totals.

A class counts as excluded here when the module that proves `Excluded i` for it was built
from source on this machine with exit code 0: for the 169 obstruction classes that is the
`Mask` module whose `images` list names the class, for the 18 leaf classes the `Class`
module, which imports every leaf and seed it needs.

    python3 -I replay_summary.py LOG TREE [--json OUT]
"""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

V = "ConjectureLab.Pack18.Verified."


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("log")
    ap.add_argument("tree")
    ap.add_argument("--json")
    a = ap.parse_args()
    rows = [json.loads(line) for line in Path(a.log).read_text().splitlines() if line.strip()]
    ver = Path(a.tree) / "ConjectureLab" / "Pack18" / "Verified"
    size: dict[str, int] = {}
    for f in sorted(ver.glob("*.lean")):
        names = re.findall(r'"([^"]+\.p18)"', f.read_text())
        size[f.stem] = sum((Path(a.tree) / n).stat().st_size for n in names)
    ok = {r["module"][len(V):]: r for r in rows if r["module"].startswith(V) and r["rc"] == 0}
    bad = {r["module"][len(V):]: r for r in rows if r["module"].startswith(V) and r["rc"] != 0
           and r["module"][len(V):] not in ok}
    mask_classes: dict[str, list[int]] = {}
    for f in sorted(ver.glob("Mask*.lean")):
        src = f.read_text()
        mk = f.stem[4:]
        body = src[src.index(f"def images{mk}"):src.index("theorem covered")]
        mask_classes[f.stem] = sorted({int(i) for i, _ in re.findall(r"\((\d+),(\d+)\)", body)})
    leaf_classes = sorted(int(f.stem[5:]) for f in ver.glob("Class*.lean"))
    excluded = sorted({i for m in mask_classes if m in ok for i in mask_classes[m]}
                      | {i for i in leaf_classes if f"Class{i}" in ok})
    kinds = {k: {"built": sum(1 for m in ok if m.startswith(k)),
                 "of": sum(1 for m in size if m.startswith(k))}
             for k in ("Mask", "Leaf", "Seed", "Class")}
    secs = sum(r["seconds"] for r in ok.values())
    mb = sum(size[m] for m in ok) / 1e6
    rep = {
        "trace_modules": len(size),
        "trace_modules_built": len(ok),
        "trace_modules_failed_or_stopped": {m: {"rc": r["rc"], "seconds": r["seconds"]} for m, r in bad.items()},
        "by_kind": kinds,
        "trace_megabytes_total": round(sum(size.values()) / 1e6, 1),
        "trace_megabytes_built": round(mb, 1),
        "wall_seconds_of_built_modules": round(secs),
        "seconds_per_megabyte": round(secs / mb, 1) if mb else None,
        "obstruction_modules_built": sorted(m for m in ok if m.startswith("Mask")),
        "classes_excluded_here": len(excluded),
        "classes_excluded_here_list": excluded,
        "classes_total": 187,
        "leaf_classes_excluded_here": [i for i in leaf_classes if f"Class{i}" in ok],
        "leaf_theorem_modules_built": sorted(m for m in ok if m.startswith("Leaf")),
        "other_rows": [{"module": r["module"], "rc": r["rc"], "seconds": r["seconds"],
                        **({"note": r["note"]} if "note" in r else {})}
                       for r in rows if not r["module"].startswith(V)],
    }
    text = json.dumps(rep, indent=1)
    if a.json:
        Path(a.json).write_text(text + "\n")
    brief = {k: v for k, v in rep.items() if not k.endswith("_list") and k not in
             ("leaf_theorem_modules_built", "other_rows", "obstruction_modules_built")}
    print(json.dumps(brief, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
