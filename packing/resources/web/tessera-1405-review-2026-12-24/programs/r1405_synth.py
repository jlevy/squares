"""Synthetic FINITE files for side 23, for controls designed after the code was read.

None is a certificate of anything about 521. They exist to run the unmodified checker,
and the differential test, on a file of side 23 (138 by 138 cell densities, 11 line rows).

Usage: r1405_synth.py MODE OUT [CERT_K24]
  low      every cell density 1 - 2^-12, no lines: every unit square has measure below 1,
           so every box must stay open and the run must end in REJECTED
  hollow   every cell density 1 + 2^-12 except the unit block at the centre, which is 0,
           no lines: the mass is below 529, squares of start column 0 never reach the
           centre and all have measure above 1, so a run on column 0 must accept
  crop     the certificate for k = 24 cut down: the first 138 rows and columns of its
           quarter table and the first 138 entries of its first 11 line rows. It has
           real densities and real lines on a container of odd side; whether it is a
           valid certificate is not asked, only whether bounds stay below exact values
"""

from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

SIDE = 23
SCALE = 2**32
STEP = 2**20


def main(argv: list[str]) -> int:
    mode, target = argv[1], Path(argv[2])
    half = 6 * SIDE
    lines = [[0] * half for _ in range(SIDE // 2)]
    if mode == "low":
        cells = [[SCALE - STEP] * half for _ in range(half)]
    elif mode == "hollow":
        cells = [
            [0 if min(i, j) >= half - 6 else SCALE + STEP for j in range(half)]
            for i in range(half)
        ]
    elif mode == "crop":
        words = Path(argv[3]).read_text(encoding="ascii").split()
        if words[:4] != ["FINITE", "24", "12", str(SCALE)]:
            raise ValueError("not the certificate for k = 24")
        numbers = [int(w) for w in words[4:]]
        big = 6 * 24
        if len(numbers) != big * big + 12 * big:
            raise ValueError("unexpected length")
        cells = [numbers[i * big : i * big + half] for i in range(half)]
        base = big * big
        lines = [numbers[base + r * big : base + r * big + half] for r in range(SIDE // 2)]
    else:
        raise ValueError(mode)
    rows = cells + lines
    text = f"FINITE {SIDE} 12 {SCALE}\n" + "".join(" ".join(map(str, r)) + "\n" for r in rows)
    target.write_text(text, encoding="ascii")
    report = {"mode": mode, "sha256": hashlib.sha256(text.encode("ascii")).hexdigest()}
    sys.stdout.write(json.dumps(report) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
