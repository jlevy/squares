"""Measure how far the source's checker is from asa.jp's checkers and from verify31.c.

Written for the triage of jlevy/squares#1496 (bead think-tqpp). It compiles and runs no
checker: it reads each file's bytes, prints its SHA-256 and line count, and for each pair
the lines GNU ``diff`` removes and adds, the measure the #1490 intake used (307 changed
lines from asa.jp's ``squares-k2-minus-9`` checker to ``verify31.c``).

Usage, from ``packing/``, with ``NAME=PATH`` arguments for the files and ``A:B`` for the
pairs, by name::

    .venv/bin/python -I PACKET/checks/checker_diffs.py k2m9=PATH v31=PATH ... k2m9:v31 ...
"""

import hashlib
import subprocess
import sys
from pathlib import Path


def changed(old: Path, new: Path) -> tuple[int, int]:
    """The lines GNU diff removes from ``old`` and adds in ``new``."""
    result = subprocess.run(
        ["diff", str(old), str(new)], capture_output=True, check=False, text=True
    )
    if result.returncode not in {0, 1}:
        raise RuntimeError(result.stderr)
    lines = result.stdout.splitlines()
    return sum(line.startswith("< ") for line in lines), sum(
        line.startswith("> ") for line in lines
    )


def main(argv: list[str]) -> int:
    """Print the digests and line counts of the named files, then each pair's diff."""
    files = dict(arg.split("=", 1) for arg in argv if "=" in arg)
    pairs = [arg.split(":", 1) for arg in argv if ":" in arg and "=" not in arg]
    if not files or not pairs:
        sys.stderr.write(__doc__ or "")
        return 2
    out: list[str] = []
    for name, path in files.items():
        data = Path(path).read_bytes()
        out.append(
            f"{name}: sha256 {hashlib.sha256(data).hexdigest()}, {data.count(b'\n')} lines"
        )
    for old, new in pairs:
        removed, added = changed(Path(files[old]), Path(files[new]))
        out.append(
            f"{old} -> {new}: {removed} removed + {added} added = {removed + added} changed"
        )
    sys.stdout.write("\n".join(out) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
