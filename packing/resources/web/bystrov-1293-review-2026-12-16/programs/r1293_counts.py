"""Recount the inventory of the source's Lean text: classes, regions, leaves and how each closes.

Written after the source was read. It reads Lean modules as text from a tree on disk and
counts by pattern; it proves nothing. `python3 r1293_counts.py TREE [--json OUT]`.

Counted: the regions listed per class in PartitionData.lean (one list per line); the
classes named by `Block.one` in AllClasses.lean and the mask blocks; per mask module the
classes its `images` list names; per class module the `n` of `checked_class` and the leaf
theorems it cites; per leaf theorem (`theorem done...: Leaf i k`) whether its proof passes
`empty_resolves` (a direct contradiction) or `guarded` (a witness), and for a witness
whether it is a `.chord` or a `.faces` one; the certificate commands by kind.
"""

from __future__ import annotations

import argparse
import json
import re
from collections import Counter
from pathlib import Path


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("tree")
    ap.add_argument("--json")
    a = ap.parse_args()
    base = Path(a.tree) / "ConjectureLab" / "Pack18"
    part = (base / "PartitionData.lean").read_text()
    regions = {}
    for m in re.finditer(r"def regions(\d+) : List Region := \[(.*?)\n\]", part, re.S):
        regions[int(m.group(1))] = len(re.findall(r"^  \[", m.group(2), re.M))
    allc = (base / "AllClasses.lean").read_text()
    leaf_classes = sorted(int(x) for x in re.findall(r"Block\.one (\d+) excluded\d+", allc))
    mask_blocks = re.findall(r"⟨images([0-9a-f]+)\.map Prod\.fst, covered[0-9a-f]+⟩", allc)
    by_mask = {}
    mask_classes: set[int] = set()
    for mk in mask_blocks:
        src = (base / "Verified" / f"Mask{mk}.lean").read_text()
        body = src[src.index(f"def images{mk}"):src.index("theorem covered")]
        ids = [int(i) for i, _ in re.findall(r"\((\d+),(\d+)\)", body)]
        by_mask[mk] = len(ids)
        mask_classes.update(ids)
    class_n = {}
    cited = Counter()
    for i in leaf_classes:
        src = (base / "Verified" / f"Class{i}.lean").read_text()
        class_n[i] = int(re.search(r"checked_class \(i:=\d+\) \(n:=(\d+)\)", src).group(1))
        cited[i] = len(re.findall(r"Leaf\d+_\d+\.done\d*", src[src.index("checked_class"):]))
    kinds = Counter()
    leaves = Counter()
    commands = Counter()
    for f in sorted((base / "Verified").glob("*.lean")):
        src = f.read_text()
        commands.update(re.findall(r"^#(\w+18) ", src, re.M))
        dones = re.findall(r"theorem done\d* : Leaf (\d+) (\d+) :=\s*\n\s*leaf [^\n]*\((empty_resolves|guarded)", src)
        for i, _k, how in dones:
            leaves[int(i)] += 1
            if how == "empty_resolves":
                kinds["direct"] += 1
            else:
                kinds["chord" if ".chord" in src else "faces" if ".faces" in src else "unknown"] += 1
    covered = set(leaf_classes) | mask_classes
    rep = {
        "classes_with_regions": len(regions),
        "regions_total": sum(regions.values()),
        "leaf_classes": leaf_classes,
        "regions_in_leaf_classes": sum(regions[i] for i in leaf_classes),
        "mask_blocks": len(mask_blocks),
        "classes_named_by_mask_blocks": len(mask_classes),
        "classes_named_by_both": sorted(mask_classes & set(leaf_classes)),
        "regions_in_mask_classes": sum(regions[i] for i in mask_classes - set(leaf_classes)),
        "classes_covered": len(covered),
        "classes_missing": sorted(set(range(187)) - covered),
        "class_n_equals_region_count": all(class_n[i] == regions[i] for i in leaf_classes),
        "class_cites_n_leaves": all(cited[i] == regions[i] for i in leaf_classes),
        "leaf_theorems": sum(leaves.values()),
        "leaf_theorems_per_class_equal_regions": all(leaves[i] == regions[i] for i in leaf_classes),
        "leaf_kinds": dict(kinds),
        "certificate_commands": dict(sorted(commands.items())),
        "certificate_commands_total": sum(commands.values()),
        "regions_per_leaf_class": {str(i): regions[i] for i in leaf_classes},
    }
    text = json.dumps(rep, indent=1)
    if a.json:
        Path(a.json).write_text(text + "\n")
    print(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
