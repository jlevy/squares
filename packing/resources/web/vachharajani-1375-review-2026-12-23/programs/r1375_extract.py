"""Write files of a Git tree to a fresh directory from blobs already in the object store.

Lane-r1375, written after the checker freeze.  `git archive` and `git checkout` on a
blobless clone fetch on demand and were slow here; this reads `git ls-tree -r` and
`git cat-file --batch` with fetching switched off, so a blob that is not present is an
error instead of a network call.  Nothing of the source is executed.  Standard library
only; run with ``python3 -I``.

Usage: r1375_extract.py GIT_DIR COMMIT OUT_DIR PATH...
"""

from __future__ import annotations

import os
import subprocess
import sys


def main(argv: list[str]) -> int:
    """Extract the named paths."""
    git_dir, commit, out_dir, *paths = argv
    env = {"PATH": "/usr/bin:/bin", "HOME": out_dir, "GIT_NO_LAZY_FETCH": "1"}
    base = ["git", "--git-dir", git_dir]
    listing = subprocess.run([*base, "ls-tree", "-r", "-z", commit, "--", *paths], env=env, capture_output=True, check=True).stdout
    entries = []
    for record in listing.split(b"\0"):
        if not record:
            continue
        meta, name = record.split(b"\t", 1)
        mode, kind, oid = meta.split()
        if kind != b"blob" or mode == b"120000":
            raise SystemExit(f"refused: {name!r} is not a plain file")
        entries.append((oid, name.decode()))
    proc = subprocess.Popen([*base, "cat-file", "--batch"], env=env, stdin=subprocess.PIPE, stdout=subprocess.PIPE)
    assert proc.stdin and proc.stdout
    root = os.path.realpath(out_dir)
    for oid, name in entries:
        target = os.path.realpath(os.path.join(root, name))
        if not target.startswith(root + os.sep):
            raise SystemExit(f"refused: {name!r} leaves the output directory")
        proc.stdin.write(oid + b"\n")
        proc.stdin.flush()
        header = proc.stdout.readline().split()
        if len(header) != 3 or header[1] != b"blob":
            raise SystemExit(f"missing blob {oid.decode()} for {name}")
        size = int(header[2])
        data = proc.stdout.read(size)
        proc.stdout.read(1)
        os.makedirs(os.path.dirname(target), exist_ok=True)
        with open(target, "wb") as handle:
            handle.write(data)
    proc.stdin.close()
    proc.wait()
    sys.stdout.write(f"{len(entries)} files written\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
