"""Lane r1223, after the findings freeze: the side of T-261's configuration (Evan Daniel's
grade-C roster, retained under packing/resources/web/evand-exact-data-2026-10-12/) against
this archive's enclosed side, at the counts the two share. A measurement in exact
rationals; it says only whether the two sides differ, so whether the configurations can
be the same.

    python -I t261_sides.py MINPOLY_DATA_DIR RECEIPTS_ROOT_DIR
"""
import gzip
import json
import sys
from fractions import Fraction as F
from pathlib import Path

COUNTS = (127, 147, 175, 183, 260, 261, 267, 298)


def main() -> int:
    data, root = Path(sys.argv[1]), Path(sys.argv[2])
    for n in COUNTS:
        d = json.loads(gzip.open(data / f"n-{n}.minpoly.json.gz").read())
        lo_a, hi_a = (F(x) for x in d["S"]["interval"])
        r = json.loads((root / f"n{n}.json").read_text(encoding="utf-8"))
        lo_b, hi_b = F(r["side_lo"]), F(r["side_hi"])
        if hi_b < lo_a:
            rel = f"archive below T-261's by at least {float(lo_a - hi_b):.4e}"
        elif hi_a < lo_b:
            rel = f"archive above T-261's by at least {float(lo_b - hi_a):.4e}"
        else:
            rel = "intervals overlap"
        print(n, "T-261 side degree", d["stats"]["S_degree"], "field degree",
              d["stats"]["field_degree"], f"T-261 {float(lo_a):.15f}",
              f"archive {float(lo_b):.15f}", rel)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
