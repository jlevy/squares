"""Write the import closure of named modules from Git blobs into a build directory.

Written after the source was read. It reads ``graph.json`` (from ``r1306_graph.py``), takes
the closure of the roots among the project's modules, and writes each module's blob to
``BUILD/<path under the project>``, checking the SHA-256 the graph recorded. Nothing of the
source is checked out and nothing else of it reaches the build directory.

Usage::

    python3 extract.py CLONE graph.json BUILD ROOT.Module [...]
"""

from __future__ import annotations

import hashlib
import json
import subprocess
import sys
from pathlib import Path


def main() -> int:
    clone, graph, build = sys.argv[1:4]
    roots = sys.argv[4:]
    data = json.loads(Path(graph).read_text())
    mods = data["modules"]
    prefix = data["project"].rstrip("/") + "/"
    seen: set[str] = set()
    stack = list(roots)
    while stack:
        m = stack.pop()
        if m in seen or m not in mods:
            continue
        seen.add(m)
        stack.extend(mods[m]["imports"])
    proc = subprocess.Popen(["git", "-C", clone, "cat-file", "--batch"],
                            stdin=subprocess.PIPE, stdout=subprocess.PIPE)
    assert proc.stdin and proc.stdout
    wrote = 0
    for m in sorted(seen):
        rec = mods[m]
        proc.stdin.write(rec["blob"].encode() + b"\n")
        proc.stdin.flush()
        size = int(proc.stdout.readline().split()[2])
        raw = proc.stdout.read(size)
        proc.stdout.read(1)
        assert hashlib.sha256(raw).hexdigest() == rec["sha256"], m
        dest = Path(build) / rec["path"][len(prefix):]
        if dest.exists() and dest.read_bytes() == raw:
            continue
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(raw)
        wrote += 1
    proc.stdin.close()
    proc.wait()
    print(f"closure {len(seen)} modules, wrote {wrote}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
