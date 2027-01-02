#!/usr/bin/env python3
"""A look at another open report's packing at 266: issue 1552's `data/packings/0266.json`.

Written by lane-r1553 for the report-order question only; the stage 4 review of issue 1552
is another lane's. The file is `{"n", "L", "q": [[x, y, theta], ...]}` with binary64
numbers and theta in radians. Each number is read as the exact rational its decimal
names, and cos and sin of theta are enclosed by `mpmath.iv` at 80 digits, so every
quantity below is an interval with outward rounding. For each pair whose centres are
within 1.5 the gap is the greatest, over the four face normals, of the separation of the
two projections; the pair is disjoint when the lower end of that gap is nonnegative.
The extent is the enclosure of max(x extent, y extent) of all corners.

This is an interval computation resting on mpmath's directed rounding, not an exact
rational decision, and it is not one of this repository's maintained routes.

    python3 -I r1553_other266.py FILE [OUT.json]
"""

from __future__ import annotations

import hashlib
import json
import sys
from fractions import Fraction
from pathlib import Path

from mpmath import iv, mp

iv.dps = 80
mp.dps = 80


def exact(value: float) -> iv.mpf:
    fraction = Fraction(repr(value))
    return iv.mpf(fraction.numerator) / iv.mpf(fraction.denominator)


def main() -> int:
    raw = Path(sys.argv[1]).read_bytes()
    data = json.loads(raw)
    n, rows = data["n"], data["q"]
    half = iv.mpf(1) / 2
    squares = []
    for x, y, theta in rows:
        cx, cy, angle = exact(x), exact(y), exact(theta)
        c, s = iv.cos(angle), iv.sin(angle)
        corners = [
            (cx + a * c - b * s, cy + a * s + b * c)
            for a, b in ((half, half), (-half, half), (-half, -half), (half, -half))
        ]
        squares.append(((cx, cy), ((c, s), (-s, c)), corners))
    least_low = None
    least_pair = None
    undecided = 0
    tested = 0
    for i in range(n):
        for j in range(i + 1, n):
            (ax, ay), axes_a, ca = squares[i]
            (bx, by), axes_b, cb = squares[j]
            if float(mp.mpf(((ax - bx) ** 2 + (ay - by) ** 2).a)) > 2.25:
                continue
            tested += 1
            best = None
            for ux, uy in (*axes_a, *axes_b):
                pa = [px * ux + py * uy for px, py in ca]
                pb = [px * ux + py * uy for px, py in cb]
                a_lo = min(mp.mpf(p.a) for p in pa)
                a_hi = max(mp.mpf(p.b) for p in pa)
                b_lo = min(mp.mpf(p.a) for p in pb)
                b_hi = max(mp.mpf(p.b) for p in pb)
                low = max(b_lo - a_hi, a_lo - b_hi)
                if best is None or low > best:
                    best = low
            assert best is not None
            undecided += best < 0
            if least_low is None or best < least_low:
                least_low, least_pair = best, (i, j)
    xs_hi = max(mp.mpf(p[0].b) for sq in squares for p in sq[2])
    xs_lo = min(mp.mpf(p[0].a) for sq in squares for p in sq[2])
    ys_hi = max(mp.mpf(p[1].b) for sq in squares for p in sq[2])
    ys_lo = min(mp.mpf(p[1].a) for sq in squares for p in sq[2])
    extent = max(xs_hi - xs_lo, ys_hi - ys_lo)
    stated = mp.mpf(Fraction(repr(data["L"])).numerator) / Fraction(repr(data["L"])).denominator
    assert least_low is not None
    result = {
        "file_sha256": hashlib.sha256(raw).hexdigest(),
        "n": n,
        "rows": len(rows),
        "stated_L": repr(data["L"]),
        "pairs_within_reach": tested,
        "pairs_not_shown_disjoint": int(undecided),
        "least_gap_lower_end": mp.nstr(least_low, 20),
        "least_gap_pair_rows": list(least_pair or ()),
        "corner_min_lower_ends": [mp.nstr(xs_lo, 25), mp.nstr(ys_lo, 25)],
        "extent_upper_end": mp.nstr(extent, 25),
        "extent_minus_stated_L": mp.nstr(extent - stated, 10),
    }
    text = json.dumps(result, indent=2) + "\n"
    if len(sys.argv) > 2:
        Path(sys.argv[2]).write_text(text, encoding="utf-8")
    sys.stdout.write(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
