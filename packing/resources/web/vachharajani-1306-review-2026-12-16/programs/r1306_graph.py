"""Read every Lean module of a project at a commit in one pass, and write its import graph.

Written after the source was read; not clean-room. It reads Git blobs through one
``git cat-file --batch`` process, so 133,000 modules take minutes, where the frozen
audit starts one process per module. It keeps, per module: path, blob, SHA-256, bytes,
lines, imports (read from the head of the file, before the first declaration), and the
number of occurrences of the text ``decide +kernel``. It decides nothing.

Usage::

    python3 r1306_graph.py CLONE COMMIT PROJECT_DIR OUT.json
"""

from __future__ import annotations

import hashlib
import json
import re
import subprocess
import sys

IMPORT_RE = re.compile(rb"^\s*(?:(?:public|private|meta)\s+)*import\s+(?:all\s+)?(\S.*?)\s*$", re.M)


def main() -> int:
    clone, commit, project, out = sys.argv[1:5]
    prefix = project.rstrip("/") + "/"
    listing = subprocess.run(
        ["git", "-C", clone, "ls-tree", "-r", commit, "--", project],
        check=True, capture_output=True, text=True,
    ).stdout
    files: list[tuple[str, str]] = []
    for line in listing.splitlines():
        meta, path = line.split("\t", 1)
        if path.endswith(".lean"):
            files.append((path, meta.split()[2]))
    proc = subprocess.Popen(["git", "-C", clone, "cat-file", "--batch"],
                            stdin=subprocess.PIPE, stdout=subprocess.PIPE)
    assert proc.stdin and proc.stdout
    modules: dict[str, dict] = {}
    for path, blob in files:
        proc.stdin.write(blob.encode() + b"\n")
        proc.stdin.flush()
        header = proc.stdout.readline().split()
        size = int(header[2])
        raw = proc.stdout.read(size)
        proc.stdout.read(1)
        cut = 20000
        while cut < size and raw[:cut].rsplit(b"\n", 1)[-1].lstrip().startswith((b"import", b"public", b"meta")):
            cut *= 2
        head = raw[: raw.rfind(b"\n", 0, cut) + 1] if cut < size else raw
        imports: list[str] = []
        for m in IMPORT_RE.finditer(head):
            imports.extend(x.decode() for x in m.group(1).split())
        mod = path[len(prefix):-5].replace("/", ".")
        modules[mod] = {
            "path": path, "blob": blob, "sha256": hashlib.sha256(raw).hexdigest(),
            "bytes": size, "lines": raw.count(b"\n"), "imports": imports,
            "decide_kernel": raw.count(b"decide +kernel"),
        }
    proc.stdin.close()
    proc.wait()
    with open(out, "w", encoding="utf-8") as fh:
        json.dump({"commit": commit, "project": project, "modules": modules}, fh)
    print(len(modules), "modules")
    return 0


if __name__ == "__main__":
    sys.exit(main())
