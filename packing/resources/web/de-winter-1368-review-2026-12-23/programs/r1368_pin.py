"""Pin the three source folders of the stage 4 review of issues 1368, 1360 and 1364.

Reads a `git clone --no-checkout` of JoostdeWinter/square-packing through `git cat-file`
and `git ls-tree` only (no file of the source is checked out or executed), and writes for
each pinned commit its tree, author date, and for every blob under the folder its Git blob
id, size and SHA-256.  It decides nothing about the claims.

Usage: python3 -I r1368_pin.py CLONE OUT.json
"""

import hashlib
import json
import subprocess
import sys

PINS = [
    ("1368", "s30_proof", "1f416463539f3f92fbbd0c2ed602846517ac54ee"),
    ("1360", "s30_598_dec21", "578a2f9dd8a916eb665f76000ffb85c0df509f33"),
    ("1364", "s30_small_rotations_dec21", "a6fbedaa3dac1f0984576c662d3cb3785e82108d"),
]


def git(clone: str, *args: str) -> bytes:
    return subprocess.run(
        ["git", "-C", clone, *args], check=True, capture_output=True
    ).stdout


def main() -> None:
    clone, out = sys.argv[1], sys.argv[2]
    head = git(clone, "rev-parse", "refs/remotes/origin/main").decode().strip()
    record: dict[str, object] = {
        "repository": "https://github.com/JoostdeWinter/square-packing",
        "origin_main_when_read": head,
        "pins": [],
    }
    pins: list[dict[str, object]] = []
    for issue, folder, commit in PINS:
        meta = git(clone, "log", "-1", "--format=%T%n%aI%n%cI%n%an%n%s", commit)
        tree, adate, cdate, author, subject = meta.decode().split("\n")[:5]
        body = git(clone, "log", "-1", "--format=%B", commit).decode()
        files = []
        listing = git(clone, "ls-tree", "-r", "-l", commit, "--", folder).decode()
        for line in listing.splitlines():
            head_part, path = line.split("\t")
            _mode, _kind, blob, size = head_part.split()
            data = git(clone, "cat-file", "blob", blob)
            files.append(
                {
                    "path": path,
                    "blob": blob,
                    "bytes": int(size),
                    "sha256": hashlib.sha256(data).hexdigest(),
                }
            )
        later = git(
            clone, "log", "--format=%H", f"{commit}..{head}", "--", folder
        ).decode().split()
        folder_tree = git(clone, "rev-parse", f"{commit}:{folder}").decode().strip()
        licence = git(clone, "rev-parse", f"{commit}:LICENSE").decode().strip()
        pins.append(
            {
                "issue": issue,
                "folder": folder,
                "commit": commit,
                "root_tree": tree,
                "folder_tree": folder_tree,
                "author": author,
                "author_date": adate,
                "commit_date": cdate,
                "subject": subject,
                "message_trailers": [
                    ln for ln in body.splitlines() if ln.lower().startswith("co-authored-by")
                ],
                "root_licence_blob": licence,
                "commits_touching_folder_after_pin": later,
                "file_count": len(files),
                "total_bytes": sum(int(f["bytes"]) for f in files),
                "files": files,
            }
        )
    record["pins"] = pins
    with open(out, "w", encoding="utf-8") as handle:
        json.dump(record, handle, indent=1)
        handle.write("\n")
    for pin in pins:
        print(pin["issue"], pin["folder"], pin["commit"], pin["file_count"], pin["total_bytes"])


if __name__ == "__main__":
    main()
