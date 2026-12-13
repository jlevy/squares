"""Lane r1223, after the findings freeze: decide the 12-place sides of the archive's README
table against this lane's exact root enclosures (receipts/root). Standard library only:

    python -I readme12.py ARCHIVE/README.md receipts/root

A row passes when its printed side is the ceiling at 12 places of both ends of the
enclosure. 304 has no root receipt here and is reported as such.
"""
import json
import re
import sys
from fractions import Fraction as F
from pathlib import Path


def ceil_places(x: F, k: int) -> str:
    m = 10**k
    v = -((-x * m) // 1)
    return f"{v // m}.{str(v % m).zfill(k)}"


def main() -> int:
    readme = Path(sys.argv[1]).read_text(encoding="utf-8").splitlines()
    root = Path(sys.argv[2])
    bad = 0
    for line in readme:
        m = re.match(r"\|\s*\[(\d+)\]\([^)]*\)\s*\|\s*([0-9.]+)\s*\|", line)
        if not m:
            continue
        n, side = int(m.group(1)), m.group(2)
        p = root / f"n{n}.json"
        if not p.exists():
            print(n, side, "no lane receipt")
            continue
        d = json.loads(p.read_text(encoding="utf-8"))
        lo, hi = F(d["side_lo"]), F(d["side_hi"])
        a, b = ceil_places(lo, 12), ceil_places(hi, 12)
        ok = a == b == side
        bad += not ok
        print(n, side, "is the ceiling at 12 places" if ok else f"MISMATCH: lane {a} {b}")
    print("mismatches", bad)
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main())
