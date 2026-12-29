"""Read the 229-row table of jlevy/squares#1494 from the saved issue body into JSON.

Written by lane-aq-1229 on 29 December 2026. Each row is `| n | ≥ or > previous | source
issue | ≥ proposed | increase |`; the source column is an issue number, optionally with
" (+15)" or " (628)". The program refuses a body whose table does not hold 229 rows.

Usage: python -I parse_1494_table.py ISSUE_BODY_MD OUT_JSON
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROW = re.compile(
    r"^\| (\d+) \| (≥|>) ([0-9.]+) \| ([0-9]+(?: \(\+15\)| \(628\))?) \| ≥ ([0-9.]+) \| ([0-9.]+) \|$",
    re.MULTILINE,
)


def main() -> int:
    body = Path(sys.argv[1]).read_text(encoding="utf-8").replace("\r\n", "\n")
    rows = [
        {"n": int(m[1]), "prev_rel": m[2], "prev": m[3], "source": m[4], "proposed": m[5],
         "increase": m[6]}
        for m in ROW.finditer(body)
    ]
    if len(rows) != 229:
        sys.stderr.write(f"expected 229 rows, read {len(rows)}\n")
        return 2
    Path(sys.argv[2]).write_text(json.dumps(rows, indent=1) + "\n", encoding="utf-8")
    sys.stdout.write(f"{len(rows)} rows, n = {rows[0]['n']} to {rows[-1]['n']}\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
