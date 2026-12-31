"""Anchors and constants of the covering statements at 098ae00, read as text.

1. Anchors: each (file, line, text) of r1535_anchors.json, beside this file, must be found
   at that line of the pinned source, so that the review's citations are checked against
   the tree and not typed. They are data and not code because they are Lean text.
2. Constants: exact enclosures of K = 20 / 3^(3/5) and of 10 (2/3)^(3/5) by fifth powers
   in rational arithmetic, the identity K (1/2)^(2/5) = 10 (2/3)^(3/5), and the sides at
   which the stated explicit bounds first say more than the grid's 3L or than Wang, Dong
   and Li's (16 sqrt 2 + 38) x^(5/8), to 40 digits.

It decides nothing about any theorem. Usage: python3 -I r1535_constants.py PROJ > constants.json
"""

from __future__ import annotations

import json
import sys
from decimal import Decimal, getcontext
from fractions import Fraction
from pathlib import Path

getcontext().prec = 60


def enclose_fifth_root(value: Fraction, digits: int) -> tuple[str, str]:
    """Decimals lo < value^(1/5) < hi, one unit of the last place apart, by fifth powers."""
    scale = 10**digits
    lo, hi = 0, 1
    while Fraction(hi, scale) ** 5 <= value:
        hi *= 2
    while hi - lo > 1:
        mid = (lo + hi) // 2
        if Fraction(mid, scale) ** 5 < value:
            lo = mid
        else:
            hi = mid
    assert Fraction(lo, scale) ** 5 < value < Fraction(hi, scale) ** 5
    return (
        f"{Decimal(lo) / Decimal(scale):.{digits}f}",
        f"{Decimal(hi) / Decimal(scale):.{digits}f}",
    )


def main() -> int:
    proj = Path(sys.argv[1])
    anchors = []
    listed = json.loads(Path(__file__).with_name("r1535_anchors.json").read_text("utf-8"))
    for row in listed:
        lines = (proj / row["file"]).read_text(encoding="utf-8").split("\n")
        anchors.append({**row, "found": row["text"] in lines[row["line"] - 1]})
    k5 = Fraction(20**5, 27)  # K^5, since (3^(3/5))^5 = 27
    half5 = Fraction(10**5 * 8, 27)  # (10 (2/3)^(3/5))^5
    a5 = Fraction(10**5, 27)  # (K/2)^5 = (10 / 3^(3/5))^5
    wdl = Decimal(16) * Decimal(2).sqrt() + Decimal(38)
    ln10 = Decimal(10).ln()

    def log10(x: Decimal) -> Decimal:
        return x.ln() / ln10

    # c L^a < 3 L exactly when L > (c/3)^(1/(1-a)),
    # and c x^a < w x^(5/8) exactly when x > (c/w)^(1/(5/8-a)).
    grid_a = (Decimal(614400) / 3) ** (Decimal(5) / 2)
    grid_b = (Decimal(10) ** 13 / 3) ** (Decimal(20) / 9)
    wdl_a = 40 * log10(Decimal(614400) / wdl)
    wdl_b = log10(Decimal(10) ** 13 / wdl) * Decimal(40) / 3
    out = {
        "anchors_checked": len(anchors),
        "anchors_missing": [a for a in anchors if not a["found"]],
        "K_fifth_power": "20^5 / 27 = 3200000/27",
        "K_enclosure": enclose_fifth_root(k5, 12),
        "half_integer_coefficient_enclosure": enclose_fifth_root(half5, 12),
        "identity_K_times_half_pow_two_fifths": "K^5 (1/2)^2 == (10 (2/3)^(3/5))^5: "
        + str(k5 * Fraction(1, 4) == half5),
        "identity_K_is_twice_sideCoefficient": "(K/2)^5 == 10^5/27: " + str(k5 / 32 == a5),
        "sideCoefficient_enclosure": enclose_fifth_root(a5, 12),
        "grid_bound": "C(L) <= ceil(L)^2 - L^2 < 2L + 1 <= 3L for L >= 1",
        "614400_L^(3/5)_below_3L_only_for_L_above": f"{grid_a:.6E}",
        "10^13_L^(11/20)_below_3L_only_for_L_above": f"{grid_b:.6E}",
        "wang_dong_li_constant_16sqrt2_plus_38": f"{wdl:.12f}",
        "614400_x^(3/5)_below_WDL_x^(5/8)_only_for_log10_x_above": f"{wdl_a:.6f}",
        "10^13_x^(11/20)_below_WDL_x^(5/8)_only_for_log10_x_above": f"{wdl_b:.6f}",
        "profile_theta_upper": {"constant": "3000000000000", "from_side": "10^80"},
        "sharp_upper_split_at_side": "10^140",
        "deletion_bounds": {"upper_constant": "2 * 10^27", "from_k": "10^80 + 1"},
        "exponent_check_k^(3/5)_over_sqrt_k": str(Fraction(3, 5) - Fraction(1, 2)),
    }
    json.dump(out, sys.stdout, indent=1, ensure_ascii=False)
    sys.stdout.write("\n")
    return 1 if out["anchors_missing"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
