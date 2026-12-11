"""Lane r1177: whether closed rational intervals cover a closed target interval, exactly.

    python3 r1177_cover.py COVER.json

COVER.json is {"target": [lo, hi], "intervals": [[lo, hi], ...]} with exact tokens
("p/q", decimal strings or integers). Prints the gaps; exit 0 only when there is none.
"""

from __future__ import annotations

import json
import sys
from fractions import Fraction as F
from pathlib import Path


def gaps(intervals: list[tuple[F, F]], lo: F, hi: F) -> list[tuple[F, F]]:
    """The maximal open sub-intervals of [lo, hi] that no closed interval of the list meets.

    A point p of [lo, hi] is covered when some interval has a <= p <= b. Intervals that
    only touch (b_i = a_j) leave no gap. An interval with a > b is refused.
    """
    for a, b in intervals:
        if a > b:
            raise ValueError("an interval with its ends reversed")
    found: list[tuple[F, F]] = []
    reach: F | None = None
    for a, b in sorted(intervals):
        if b < lo or a > hi:
            continue
        if reach is None:
            if a > lo:
                found.append((lo, a))
            reach = b
        else:
            if a > reach:
                found.append((reach, a))
            reach = max(reach, b)
    if reach is None:
        found.append((lo, hi))
    elif reach < hi:
        found.append((reach, hi))
    return found


def main() -> int:
    doc = json.loads(Path(sys.argv[1]).read_text())
    lo, hi = (F(str(v)) for v in doc["target"])
    intervals = [(F(str(a)), F(str(b))) for a, b in doc["intervals"]]
    found = gaps(intervals, lo, hi)
    print(json.dumps({"intervals": len(intervals), "gaps": [[str(a), str(b)] for a, b in found]}))
    return 0 if not found else 1


if __name__ == "__main__":
    raise SystemExit(main())
