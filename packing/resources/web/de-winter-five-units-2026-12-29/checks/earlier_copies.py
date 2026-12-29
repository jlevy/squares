"""The earlier copies that checker_diffs.py and mass.py read, listed so a fetch can be checked.

Written by lane-ba-1229 on 29 December 2026 for review A of PR 1503 (A4) and review C (C7).
It reads files as data; it compiles, runs and imports no program of the source.

checker_diffs.py compares 14 engine files of five_units_dec29 with copies of the same files
taken from JoostdeWinter/square-packing at 9547af04 (lower_bounds_dec16/, #1290) and at
d195a287 (lower_bounds_dec26_walls/, #1461, T-550), and mass.py runs two of #1290's grids at
9547af04 as its controls. The 14 copies are byte-identical to files this packet retains or
pins, but which commit and path each came from is the source's history, and the two grids are
retained nowhere in this repository. This program writes earlier-copies.json, one entry per
copy: the full commit, the path at that commit, the git blob id, the SHA-256 and the size, and
for the 14 the packet file it is compared with. A later check can then compare a fresh fetch
(by `git show <commit>:<path>`) with the packet, or the blob ids with `git rev-parse
<commit>:<path>` in a clone, a blobless one included, without trusting the fetch.

It takes the 14 copies from checker_diffs.py's EARLIER, and the two grids from mass.py's
CONTROLS, whose SHA-256 values each grid must have; it reads both programs' tables by loading
them from this directory and runs neither.

Usage, from packing/ of a checkout:
  .venv/bin/python -I PROGRAM FOLDER EARLIER_DIR CONTROL_DIR MANIFEST [--write]
where FOLDER, EARLIER_DIR and CONTROL_DIR are the directories checker_diffs.py and mass.py
read (see their docstrings). With --write the program writes MANIFEST from them. Without it,
it compares every copy, and every packet file named, with MANIFEST and exits 1 on any
difference.
"""

from __future__ import annotations

import hashlib
import importlib.util
import json
import sys
from pathlib import Path
from types import ModuleType

SOURCE = "https://github.com/JoostdeWinter/square-packing"
#: The two commits by their full ids, as the stage 4 review of #1290 (9547af04) and the
#: packet karakus-1494-1446-intake-2026-12-29 (d195a287) record them.
COMMITS = {
    "9547af04": "9547af042c557afe7f5e7bd24967bef62097a892",
    "d195a287": "d195a28736859a7d4ecf3ee71029f51f2d2808e1",
}
#: mass.py's two control grids -> their paths at 9547af04, as mass.py's docstring names them.
GRIDS = {
    "G106_10.588294.txt": "lower_bounds_dec16/smallgrid/grids/G106_10.588294.txt",
    "G326_18.198655.txt": "lower_bounds_dec16/micro/grids/G326_18.198655.txt",
}


def load(name: str) -> ModuleType:
    """One of the programs beside this one, loaded for its tables; its main is not run."""
    path = Path(__file__).with_name(name)
    spec = importlib.util.spec_from_file_location(path.stem, path)
    if spec is None or spec.loader is None:
        raise ImportError(path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def facts(data: bytes) -> dict[str, object]:
    """The git blob id, SHA-256 and size of a file's bytes."""
    blob = hashlib.sha1(b"blob %d\0" % len(data) + data, usedforsecurity=False).hexdigest()
    return {"git_blob": blob, "sha256": hashlib.sha256(data).hexdigest(), "size": len(data)}


def entries(folder: Path, earlier: Path, controls: Path) -> list[dict[str, object]]:
    """The manifest's entries, computed from the copies on disk."""
    checker_diffs, mass = load("checker_diffs.py"), load("mass.py")
    out: list[dict[str, object]] = []
    for packet_name, old in checker_diffs.EARLIER.items():
        commit, path = old.split("/", 1)
        entry: dict[str, object] = {
            "commit": COMMITS[commit],
            "path": path,
            **facts((earlier / old).read_bytes()),
            "read_by": "checks/checker_diffs.py",
            "compared_with": f"square-packing/five_units_dec29/{packet_name}",
        }
        packet_file = checker_diffs.resolve(folder, packet_name)
        entry["compared_with_sha256"] = hashlib.sha256(packet_file.read_bytes()).hexdigest()
        out.append(entry)
    for name, path in GRIDS.items():
        data = (controls / name).read_bytes()
        _n, sha256, _total = mass.CONTROLS[name]
        if hashlib.sha256(data).hexdigest() != sha256:
            raise ValueError(f"{name} is not the grid mass.py names")
        out.append(
            {
                "commit": COMMITS["9547af04"],
                "path": path,
                **facts(data),
                "read_by": "checks/mass.py",
                "compared_with": None,
                "compared_with_sha256": None,
            }
        )
    return out


def main(argv: list[str]) -> int:
    """Write or check the manifest."""
    write = "--write" in argv
    args = [a for a in argv if a != "--write"]
    if len(args) != 4:
        sys.stderr.write(__doc__ or "")
        return 2
    folder, earlier, controls, manifest = (Path(a) for a in args)
    found = entries(folder, earlier, controls)
    if write:
        record = {
            "source": SOURCE,
            "written_by": "checks/earlier_copies.py, lane-ba-1229, 29 December 2026",
            "copies": found,
        }
        manifest.write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
        sys.stdout.write(f"wrote {len(found)} copies to {manifest.name}\n")
        return 0
    expected = json.loads(manifest.read_text(encoding="utf-8"))["copies"]
    keys = [(e["commit"], e["path"]) for e in expected]
    ok = keys == [(e["commit"], e["path"]) for e in found]
    for want, have in zip(expected, found, strict=False):
        same = want == have
        ok = ok and same
        where = f"{str(have['commit'])[:8]}:{have['path']}"
        sys.stdout.write(f"{'matches' if same else 'DIFFERS'}: {where}\n")
    sys.stdout.write(
        f"{sum(w == h for w, h in zip(expected, found, strict=False))} of "
        f"{len(expected)} copies match {manifest.name}\n"
    )
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
