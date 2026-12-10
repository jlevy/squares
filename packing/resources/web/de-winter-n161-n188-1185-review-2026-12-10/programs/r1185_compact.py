"""Lane r1185, written after the checker freeze: shrink a receipt for the packet. Decides nothing.

    python3 -I r1185_compact.py IN.json OUT.json.gz   (or OUT.json, written plain)

Three changes, all to presentation: a path is cut to its file name (the runs were given
scratch paths); an exact rational longer than 80 characters under the key "exact" is
dropped, its float under "capture" staying; and a .gz target is gzipped with a zero
timestamp.
"""

from __future__ import annotations

import gzip
import json
import sys
from pathlib import Path


def shrink(node: object) -> object:
    if isinstance(node, dict):
        out = {}
        for key, value in node.items():
            if key == "exact" and isinstance(value, str) and len(value) > 80:
                continue
            if key == "path" and isinstance(value, str):
                out[key] = Path(value).name
                continue
            out[key] = shrink(value)
        return out
    if isinstance(node, list):
        return [shrink(v) for v in node]
    return node


def main() -> int:
    src, dst = Path(sys.argv[1]), Path(sys.argv[2])
    doc = shrink(json.loads(src.read_text()))
    if dst.suffix != ".gz":
        dst.write_text(json.dumps(doc, indent=1) + "\n")
        print(src.name, src.stat().st_size, "->", dst.name, dst.stat().st_size)
        return 0
    data = (json.dumps(doc, separators=(",", ":")) + "\n").encode()
    with dst.open("wb") as raw, gzip.GzipFile(fileobj=raw, mode="wb", mtime=0, filename="") as out:
        out.write(data)
    print(src.name, src.stat().st_size, "->", dst.name, dst.stat().st_size)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
