"""Planted certificates for the controls of the review of issue 1405.

Each mode reads a FINITE certificate and writes a changed copy. The designs were fixed
in controls-plan.json before any program of the source was opened.

Usage: r1405_plant.py MODE CERT OUT
  scale999      every density times 999/1000, rounded down               (C3)
  zero-corner   the 144 cell densities of the unit block at the corner 0 (C4)
  asymmetric    one cell raised by 1000 and its diagonal image left      (C5)
  too-large     one cell set to 2^35 + 1                                 (C6)
  negative      one cell set to -1                                       (C6)
  header-23     the side in the header changed to 23, nothing else       (C7)
  mass-569      cell densities times 1001/1000, rounded up               (C1)
  mass-576      cell densities times 41/40, rounded up                   (C2)
"""

from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path


def main(argv: list[str]) -> int:
    mode, source, target = argv[1], Path(argv[2]), Path(argv[3])
    lines = source.read_text(encoding="ascii").split("\n")
    head = lines[0].split()
    half = 6 * int(head[1])
    rows = [[int(t) for t in line.split()] for line in lines[1:] if line.strip()]
    if mode == "scale999":
        rows = [[v * 999 // 1000 for v in r] for r in rows]
    elif mode == "zero-corner":
        for i in range(12):
            for j in range(12):
                rows[i][j] = 0
    elif mode == "asymmetric":
        rows[5][7] += 1000
    elif mode == "too-large":
        rows[40][40] = 2**35 + 1
    elif mode == "negative":
        rows[40][40] = -1
    elif mode == "header-23":
        head[1] = "23"
    elif mode == "mass-569":
        rows = [[-(-v * 1001 // 1000) for v in r] for r in rows[:half]] + rows[half:]
    elif mode == "mass-576":
        rows = [[-(-v * 41 // 40) for v in r] for r in rows[:half]] + rows[half:]
    else:
        raise ValueError(mode)
    text = " ".join(head) + "\n" + "".join(" ".join(str(v) for v in r) + "\n" for r in rows)
    target.write_text(text, encoding="ascii")
    report = {
        "mode": mode,
        "source_sha256": hashlib.sha256(source.read_bytes()).hexdigest(),
        "sha256": hashlib.sha256(text.encode("ascii")).hexdigest(),
        "largest_entry": max(v for r in rows for v in r),
    }
    sys.stdout.write(json.dumps(report) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
