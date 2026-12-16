"""Pin source files by byte length and SHA-256 (custody, issue 1290). Decides nothing.

Usage: python -I r1290_pin.py SOURCE_EXTRACT LIST_FILE

LIST_FILE has one `EXTENT<TAB>RELATIVE_PATH` per line; EXTENT says how the file was used
(`full` read in full, `part` read in part, `data` read by a program only, `ran` read in
full and then executed offline).
"""

from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path


def main() -> None:
    root = Path(sys.argv[1])
    files = {}
    for line in Path(sys.argv[2]).read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        extent, rel = line.split("\t")
        data = (root / rel).read_bytes()
        files[rel] = {"extent": extent, "bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}
    json.dump({"files": files}, sys.stdout, indent=1)
    sys.stdout.write("\n")


if __name__ == "__main__":
    main()
