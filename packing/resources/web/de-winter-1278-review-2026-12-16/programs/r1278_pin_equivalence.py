#!/usr/bin/env python3
"""Do the eight `.pin` certificates hold the packings of the eight Witness/v2 files?

Written from the format paragraph of pinwheels_dec16/README.md, before any program of
the source was opened: line 1 is `n P D`, the side is P/D; each further row `x y t` is a
square with centre (x/D, y/D) turned by 2 atan(t/D), so its basis is
((D^2 - t^2)/(D^2 + t^2), 2 t D/(D^2 + t^2)). The witness is compared square by square,
in file order, in exact rationals. Decides nothing about validity.

    python3 -I r1278_pin_equivalence.py PIN_DIR WITNESS_DIR OUT.json
"""

from __future__ import annotations

import hashlib
import json
import sys
from fractions import Fraction as F
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import r1278_exact as clean  # noqa: E402

COUNTS = (343, 421, 556, 707, 876, 937, 999, 1000)


def main() -> int:
    pin_dir, witness_dir, out = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
    rows = {}
    ok = True
    for n in COUNTS:
        pin = pin_dir / f"n{n}.pin"
        lines = [line.split() for line in pin.read_text(encoding="ascii").splitlines() if line.strip()]
        head, body = lines[0], lines[1:]
        if len(head) != 3 or any(len(row) != 3 for row in body):
            rows[n] = {"same": False, "problem": "not three integers a row"}
            ok = False
            continue
        count, p, d = (int(token) for token in head)
        witness = clean.unwrap(clean.load(witness_dir / f"n{n:04d}.yaml"))
        squares = witness["squares"]
        same_side = F(p, d) == clean.rational(witness["side"])
        mismatched = 0
        if len(body) == len(squares):
            for row, entry in zip(body, squares, strict=True):
                x, y, t = (int(token) for token in row)
                basis = (F(d * d - t * t, d * d + t * t), F(2 * t * d, d * d + t * t))
                if (F(x, d), F(y, d)) != clean.point(entry["center"]) or basis != clean.point(entry["basis"]):
                    mismatched += 1
        same = count == n == len(body) == len(squares) and same_side and mismatched == 0
        rows[n] = {
            "pin_sha256": hashlib.sha256(pin.read_bytes()).hexdigest(),
            "pin_bytes": pin.stat().st_size,
            "pin_count": count,
            "pin_rows": len(body),
            "witness_squares": len(squares),
            "same_side": same_side,
            "squares_differing": mismatched,
            "same": same,
        }
        ok = ok and same
        print(n, "same" if same else "DIFFERENT", rows[n])
    out.write_text(json.dumps({"program": "r1278_pin_equivalence.py", "counts": rows, "all_same": ok}, indent=1) + "\n")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
