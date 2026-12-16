"""Compare the source's eight images of every selector with this lane's own expansion.

Written after the clean-room freeze.  The first argument is a file of 52,104 rows
"weight v0 ... v11" written by the source's nine/verify.py (its function account); the
second is the directory holding lines.txt and selectors.txt.  This lane's expansion is
the function images of r1309_nine_probe.py, which applies q'(v) = q(U^T v) + b . v at the
twelve knot directions and was frozen before the source's programs were opened.

Usage:  python -I r1309_images_compare.py ALL_IMAGES NINE_DIR
"""

from __future__ import annotations

import hashlib
import json
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from r1309_nine_probe import G, images, load  # noqa: E402


def main() -> int:
    theirs_path, cert = Path(sys.argv[1]), Path(sys.argv[2])
    theirs = Counter(tuple(int(v) for v in row.split()) for row in theirs_path.read_text().splitlines() if row.strip())
    _, sels = load(cert)
    q1, q2, w = images(sels)
    mine: Counter = Counter()
    integral = True
    for a, b, weight in zip(q1, q2, w, strict=True):
        vals = [v * G for v in a[:6]] + [v * G for v in b[:6]]
        integral = integral and all(v.denominator == 1 for v in vals)
        mine[(weight, *(int(v) for v in vals))] += 1
    res = {
        "source_rows": sum(theirs.values()),
        "own_rows": sum(mine.values()),
        "own_values_integral": integral,
        "distinct_rows": len(mine),
        "equal_as_multisets": theirs == mine,
        "source_file_sha256": hashlib.sha256(theirs_path.read_bytes()).hexdigest(),
    }
    print(json.dumps(res, indent=1))
    return 0 if res["equal_as_multisets"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
