"""Lane r1177: shrink a receipt for the packet (written after the freeze; decides nothing).

The receipts of r1177_decide.py and r1177_refine.py carry exact rationals of hundreds of
digits (witness captures, poses). The packet keeps each receipt with every string token
longer than 60 characters that parses as a rational replaced by {"float": value}; the
exact values regenerate by running the programs again. Output is gzip with no timestamp.

    python3 r1177_compact.py IN.json OUT.json.gz
"""

from __future__ import annotations

import gzip
import json
import sys
from fractions import Fraction as F
from pathlib import Path


def shrink(node: object) -> object:
    if isinstance(node, dict):
        return {k: shrink(v) for k, v in node.items()}
    if isinstance(node, list):
        return [shrink(v) for v in node]
    if isinstance(node, str) and len(node) > 60:
        try:
            return {"float": float(F(node))}
        except ValueError, ZeroDivisionError:
            return node
    return node


def main() -> int:
    doc = shrink(json.loads(Path(sys.argv[1]).read_text()))
    raw = json.dumps(doc, separators=(",", ":")).encode()
    with Path(sys.argv[2]).open("wb") as sink, gzip.GzipFile(fileobj=sink, mode="wb", mtime=0, compresslevel=9) as out:
        out.write(raw)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
