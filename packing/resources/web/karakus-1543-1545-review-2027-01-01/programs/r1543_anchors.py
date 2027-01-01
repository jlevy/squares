"""Anchors of the three reviews at da42491, read as text.

Each (file, line, text) of r1543_anchors.json, beside this file, must be found at that line
of the pinned source, so that the reviews' file-and-line citations are checked against the
tree and not typed. They are data and not code because they are Lean text.

It decides nothing about any theorem. Usage: python3 -I r1543_anchors.py PROJ > anchors.json
"""

from __future__ import annotations

import json
import sys
from pathlib import Path


def main() -> int:
    proj = Path(sys.argv[1])
    listed = json.loads(Path(__file__).with_name("r1543_anchors.json").read_text("utf-8"))
    missing = []
    for row in listed:
        lines = (proj / row["file"]).read_text(encoding="utf-8").split("\n")
        if row["text"] not in lines[row["line"] - 1]:
            missing.append(row)
    out = {
        "anchors_checked": len(listed),
        "files": len({row["file"] for row in listed}),
        "anchors_missing": missing,
    }
    json.dump(out, sys.stdout, indent=1, ensure_ascii=False)
    sys.stdout.write("\n")
    return 1 if missing else 0


if __name__ == "__main__":
    raise SystemExit(main())
