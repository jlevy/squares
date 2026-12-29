"""The checker of de Winter's five_units_dec29 (jlevy/squares#1501) against those read before.

Written by lane-au-1229 on 29 December 2026 for the triage of #1501. It reads source files
as text and compares bytes and lines; it compiles, runs and imports nothing.

The folder's check.py decides the 19 area tables through proofcheck.py's run_area, which
writes each table's centre windows and the 84 angle roots of each with
engine/ref/upstream/geometry.py and runs the compiled engine/accelerated/check.cpp (which
includes engine/smallhigh/speedup/split.cpp, spatial.h and group.h), or with --plain
engine/ref/quick.cpp; the historical periodic covers go through engine/periodic/verify.py
and engine/periodic/src/check.cpp. The README says the files in engine/ are unchanged copies
from the folders lower_bounds_dec16/ (#1290) and lower_bounds_dec26_walls/ (#1461, T-550).

This program checks that claim byte for byte against copies taken from the same repository
at 9547af04 (lower_bounds_dec16/, the commit the stage 4 review of #1290 pinned) and at
d195a287 (lower_bounds_dec26_walls/, the commit of T-550's bounds.csv), printing for each
file the SHA-256 of the packet's file and of the earlier copy and the copy's git blob id,
which `git rev-parse <commit>:<path>` in a clone of the source gives without a fetch; and it
compares the area engine with the verify.c of #1496 (T-586) and #1498 (T-588, T-589), which
this project retains: it counts the non-blank lines that appear in both, after stripping
white space. earlier_copies.py lists every earlier copy this program and mass.py read, with
its full commit, path, blob id, SHA-256 and size, in earlier-copies.json, and checks a fetch
against it (review A of PR 1503, A4).

Usage, from packing/ of a checkout:
  .venv/bin/python -I PROGRAM FOLDER EARLIER_DIR VERIFY_C_1496 VERIFY_C_1498 OUT_TXT
where FOLDER is the packet's square-packing/five_units_dec29 (its one pinned-only engine
file, engine/periodic/src/check.cpp, is read from the copy the declaration names) and
EARLIER_DIR holds the earlier copies, written from a clone of the source repository by
`git show 9547af04:lower_bounds_dec16/<path>` into 9547af04/lower_bounds_dec16/<path> and
`git show d195a287:lower_bounds_dec26_walls/<path>` into d195a287/lower_bounds_dec26_walls/<path>.
"""

from __future__ import annotations

import hashlib
import sys
from pathlib import Path

#: Each engine file of five_units_dec29 -> its earlier copy under EARLIER_DIR.
EARLIER = {
    "engine/accelerated/check.cpp": "9547af04/lower_bounds_dec16/accelerated/check.cpp",
    "engine/accelerated/group.h": "9547af04/lower_bounds_dec16/accelerated/group.h",
    "engine/accelerated/spatial.h": "9547af04/lower_bounds_dec16/accelerated/spatial.h",
    "engine/accelerated/NOTES.md": "9547af04/lower_bounds_dec16/accelerated/NOTES.md",
    "engine/accelerated/TRANSLATIONS.md": "9547af04/lower_bounds_dec16/accelerated/TRANSLATIONS.md",
    "engine/smallhigh/speedup/split.cpp": "9547af04/lower_bounds_dec16/smallhigh/speedup/split.cpp",
    "engine/smallhigh/speedup/INHERIT.md": "9547af04/lower_bounds_dec16/smallhigh/speedup/INHERIT.md",
    "engine/ref/quick.cpp": "9547af04/lower_bounds_dec16/ref/quick.cpp",
    "engine/ref/ARITHMETIC.md": "9547af04/lower_bounds_dec16/ref/ARITHMETIC.md",
    "engine/ref/upstream/geometry.py": "9547af04/lower_bounds_dec16/ref/upstream/geometry.py",
    "engine/ref/SquarePacking.pdf": "9547af04/lower_bounds_dec16/ref/SquarePacking.pdf",
    "engine/periodic/verify.py": "d195a287/lower_bounds_dec26_walls/verify.py",
    "engine/periodic/src/check.cpp": "d195a287/lower_bounds_dec26_walls/src/check.cpp",
    "engine/periodic/PROOF.md": "d195a287/lower_bounds_dec26_walls/PROOF.md",
}
AREA_ENGINE = ["engine/accelerated/check.cpp", "engine/smallhigh/speedup/split.cpp",
               "engine/accelerated/spatial.h", "engine/accelerated/group.h"]
NEW_CODE = ["check.py", "proofcheck.py", "ledger.py", "compare.py", "tests.py"]


#: Files the packet pins by digest only, read from the copy its declaration names.
PINNED = {
    "engine/periodic/src/check.cpp": "resources/web/karakus-1491-1494-2026-12-28/square-packing/"
    "verification/external/interpolation/winter/src/check.cpp",
}


def resolve(folder: Path, name: str) -> Path:
    path = folder / name
    return path if path.exists() else Path(PINNED[name])


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def git_blob(path: Path) -> str:
    """The git blob id of the file's bytes, as `git hash-object` gives it."""
    data = path.read_bytes()
    return hashlib.sha1(b"blob %d\0" % len(data) + data, usedforsecurity=False).hexdigest()


def code_lines(path: Path) -> list[str]:
    return [" ".join(x.split()) for x in path.read_text(encoding="utf-8").splitlines()
            if x.strip() and x.strip() not in {"{", "}", "};", "#endif", "else", "else {"}]


def main() -> int:
    folder, earlier = Path(sys.argv[1]), Path(sys.argv[2])
    verify_c = {"#1496 (T-586)": Path(sys.argv[3]), "#1498 (T-588, T-589)": Path(sys.argv[4])}
    lines: list[str] = []
    say = lines.append
    say("The checker of five_units_dec29 (jlevy/squares#1501) against those read before, "
        "lane-au-1229")
    say("")
    say("Engine files against their earlier copies (SHA-256 of both, and the git blob id):")
    same = 0
    for name, old in EARLIER.items():
        a, b = digest(resolve(folder, name)), digest(earlier / old)
        blobs = sorted({git_blob(resolve(folder, name)), git_blob(earlier / old)})
        size = resolve(folder, name).stat().st_size
        same += a == b
        say(f"  {name} ({size:,} bytes) {'identical to' if a == b else 'DIFFERS FROM'} "
            f"{old.split('/', 1)[0]}:{old.split('/', 1)[1]}: sha256 {a} and {b}, git blob "
            + " and ".join(blobs))
    say(f"  {same} of {len(EARLIER)} identical")
    say("")
    engine = [x for name in AREA_ENGINE for x in code_lines(folder / name)]
    count = sum(len((folder / n).read_text(encoding="utf-8").splitlines()) for n in AREA_ENGINE)
    size = sum((folder / n).stat().st_size for n in AREA_ENGINE)
    say(f"The area engine as compiled: {', '.join(AREA_ENGINE)}, {count} lines and {size:,} "
        f"bytes, of which {len(engine)} are code lines (non-blank, not a lone brace).")
    for label, path in verify_c.items():
        theirs = code_lines(path)
        shared = set(engine) & set(theirs)
        total = len(path.read_text(encoding="utf-8").splitlines())
        say(f"  against verify.c of {label}, {total} lines and {path.stat().st_size:,} bytes "
            f"({len(theirs)} code lines): {len(shared)} code lines in common: "
            + "; ".join(sorted(shared)))
    say("")
    new = sum(len((folder / n).read_text(encoding="utf-8").splitlines()) for n in NEW_CODE)
    say(f"Code new in the folder, outside engine/: {', '.join(NEW_CODE)}, {new} lines of "
        "Python that read the tables, write the windows and angle roots, run the engines and "
        "rebuild the ledger.")
    out = Path(sys.argv[5])
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    sys.stdout.write("\n".join(lines) + "\n")
    return 0 if same == len(EARLIER) else 1


if __name__ == "__main__":
    raise SystemExit(main())
