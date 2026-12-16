"""Compare the author's SHA-256 manifest with the Git blobs at the pin (control K7).

Written after the manifest's format was seen (``<sha256>  lean/SqPack/<path>`` per line).
It reads ``graph.json`` (from ``r1306_graph.py``) for the digests of the ``.lean`` blobs,
hashes the project's other files from Git itself, and counts matches, mismatches, listed
files the commit lacks, and files of the commit the manifest lacks. It also says how many
modules of the theorem's import closure the manifest covers.

Usage::

    python3 r1306_manifest.py CLONE COMMIT graph.json SHA256SUMS ROOT.Module OUT.json
"""

from __future__ import annotations

import hashlib
import json
import subprocess
import sys
from pathlib import Path


def main() -> int:
    clone, commit, graph, sums, root, out = sys.argv[1:7]
    data = json.loads(Path(graph).read_text())
    mods = data["modules"]
    project = data["project"].rstrip("/")
    parent = project.rsplit("/", 2)[0]  # k2minus6
    have: dict[str, str] = {}
    for rec in mods.values():
        have[rec["path"][len(parent) + 1:]] = rec["sha256"]
    listing = subprocess.run(["git", "-C", clone, "ls-tree", "-r", "--name-only", commit, "--", parent + "/lean"],
                             check=True, capture_output=True, text=True).stdout.splitlines()
    for path in listing:
        rel = path[len(parent) + 1:]
        if rel not in have:
            raw = subprocess.run(["git", "-C", clone, "cat-file", "blob", f"{commit}:{path}"],
                                 check=True, capture_output=True).stdout
            have[rel] = hashlib.sha256(raw).hexdigest()
    listed: dict[str, str] = {}
    for line in Path(sums).read_text().splitlines():
        digest, rel = line.split("  ", 1)
        listed[rel] = digest
    match = [p for p in listed if have.get(p) == listed[p]]
    mismatch = sorted(p for p in listed if p in have and have[p] != listed[p])
    listed_not_in_commit = sorted(p for p in listed if p not in have)
    commit_not_listed = sorted(p for p in have if p not in listed)
    seen: set[str] = set()
    stack = [root]
    while stack:
        m = stack.pop()
        if m in seen or m not in mods:
            continue
        seen.add(m)
        stack.extend(mods[m]["imports"])
    closure_paths = {mods[m]["path"][len(parent) + 1:] for m in seen}
    tree = subprocess.run(["git", "-C", clone, "rev-parse", f"{commit}^{{tree}}", f"{commit}:{parent}",
                           f"{commit}:{project}"], check=True, capture_output=True, text=True).stdout.split()
    result = {
        "commit": commit, "tree": tree[0], "tree_k2minus6": tree[1], "tree_project": tree[2],
        "manifest_sha256": hashlib.sha256(Path(sums).read_bytes()).hexdigest(),
        "manifest_lines": len(listed), "files_in_commit_under_lean": len(have),
        "match": len(match), "mismatch": mismatch, "listed_not_in_commit": listed_not_in_commit,
        "commit_not_listed": commit_not_listed, "closure_root": root, "closure_modules": len(seen),
        "closure_modules_matched": len(closure_paths & set(match)),
        "verdict": "ACCEPTED" if not mismatch and not listed_not_in_commit and not commit_not_listed else "DIFFERS",
    }
    Path(out).write_text(json.dumps(result, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=1))
    return 0 if result["verdict"] == "ACCEPTED" else 1


if __name__ == "__main__":
    sys.exit(main())
