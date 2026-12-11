"""Lane r1198: measurements made after the source's programs were read.

usage: r1198_post.py EXACT_JSON SQPACK_VERIFY_JSON OUT_JSON KAGGLE_DECIMAL ...

Not part of the frozen checker. It answers four questions that reading the
source raised, from this lane's own reading of the data:

1. how many pairs have centres closer than sqrt(2) (the source's "close pairs"),
   and whether every pair of margin below 1e-3 is among them;
2. whether the least pair margin of this lane's method A equals, as a rational,
   the ``minimum_best_pair_gap`` the project's ``packing-witness verify`` printed;
3. how nearly the packing is its own mirror image in either diagonal (binary64,
   a measurement);
4. the exact differences between the side and the decimals the issue quotes.
"""

from __future__ import annotations

import json
import math
import os
import sys
from fractions import Fraction as Fr

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import r1198_exact as ex  # noqa: E402


def main(argv: list[str]) -> int:
    json_path, sqpack_path, out_path = argv[1:4]
    p = ex.read_exact_json(json_path)
    sq = p.squares
    n = len(sq)
    close = 0
    least: Fr | None = None
    small_not_close = 0
    for i in range(n):
        for j in range(i + 1, n):
            dx = sq[i].centre[0] - sq[j].centre[0]
            dy = sq[i].centre[1] - sq[j].centre[1]
            is_close = dx * dx + dy * dy < 2
            close += is_close
            if is_close or abs(dx) < 2 and abs(dy) < 2:
                m = ex.sat_pair(sq[i], sq[j])["margin"]
                if least is None or m < least:
                    least = m
                if m < Fr(1, 1000) and not is_close:
                    small_not_close += 1
    assert least is not None
    with open(sqpack_path, encoding="ascii") as fh:
        sqpack = json.load(fh)
    gap = Fr(sqpack["minimum_best_pair_gap"])

    side = float(p.side)
    pts = [(float(s.centre[0]), float(s.centre[1])) for s in sq]
    mirrors = {}
    for name, fn in (("transpose", lambda x, y: (y, x)), ("anti-transpose", lambda x, y: (side - y, side - x))):
        ds = []
        for x, y in pts:
            mx, my = fn(x, y)
            ds.append(min(math.hypot(mx - a, my - b) for a, b in pts))
        ds.sort()
        mirrors[name] = {
            "squares_with_a_mirror_partner_within": {t: sum(1 for d in ds if d <= float(t)) for t in ("1e-9", "1e-3", "1e-2", "1e-1")},
            "largest_distance_to_a_mirror_partner": ds[-1],
        }
    out = {
        "lane": "r1198",
        "file": os.path.basename(json_path),
        "n": n,
        "pairs_with_centres_closer_than_sqrt2": close,
        "pairs_of_margin_below_1e-3_not_among_them": small_not_close,
        "least_margin": ex.frac_str(least),
        "least_margin_sci": ex.sci(least, 12),
        "sqpack_minimum_best_pair_gap_equals_least_margin": gap == least,
        "sqpack_pairs_tested": sqpack["pairs_tested"],
        "sqpack_minimum_containment_clearance": sqpack["minimum_containment_clearance"],
        "mirror_in_a_diagonal_binary64": mirrors,
        "quoted_decimals": [
            {"decimal": d, "decimal_minus_side": ex.sci(Fr(d) - p.side, 6)} for d in argv[4:]
        ],
    }
    with open(out_path, "w", encoding="ascii") as fh:
        json.dump(out, fh, indent=1)
        fh.write("\n")
    print(json.dumps({k: v for k, v in out.items() if k != "least_margin"}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
