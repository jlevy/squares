"""The Lean bounds of issue 1545 against the published ones at integer sides.

For n = 1, 2, ..., N it computes four numbers and prints a summary, with the rows to n = 20:

  lean_lower  the least integer at least (2/sqrt 3) (n - sqrt 2)^2, from `finite_bounds`
  lean_upper  floor((2/sqrt 3) n^2), from `finite_bounds`
  bs_upper    n (ceil((2/sqrt 3)(n + 1 - 2 sqrt 2)) + 1), Theorem 3 of Basic and Slivkova
  n^2         the packing lower bound, and the value Basic and Slivkova prove for n <= 7

A Lean theorem and a published theorem about the same number must not contradict each
other: lean_lower <= bs_upper, n^2 <= lean_upper, and lean_lower <= n^2 for n <= 7. The
arithmetic is in 80-digit decimals, and every floor and ceiling is taken of a number that
is zero or
is asserted to be farther than 1e-30 from an integer. It decides nothing about any theorem.

Usage: python3 -I r1545_consistency.py N > consistency-1545.json
"""

from __future__ import annotations

import json
import sys
from decimal import ROUND_CEILING, ROUND_FLOOR, Decimal, getcontext


def whole(x: Decimal, mode: str) -> int:
    if x == 0:
        # Exactly zero only at n = 1, where max(n - sqrt 2, 0) is 0.
        return 0
    assert abs(x - x.to_integral_value()) > Decimal("1e-30")
    return int(x.to_integral_value(rounding=mode))


def main() -> int:
    getcontext().prec = 80
    top = int(sys.argv[1])
    c = Decimal(2) / Decimal(3).sqrt()
    r2 = Decimal(2).sqrt()
    rows = []
    bad = []
    sharper = 0
    for n in range(1, top + 1):
        low_real = c * max(Decimal(n) - r2, Decimal(0)) ** 2
        lean_lower = whole(low_real, ROUND_CEILING)
        lean_upper = whole(c * n * n, ROUND_FLOOR)
        bs_upper = n * (whole(c * (n + 1 - 2 * r2), ROUND_CEILING) + 1)
        ok = lean_lower <= bs_upper and n * n <= lean_upper and (n > 7 or lean_lower <= n * n)
        if not ok:
            bad.append(n)
        sharper += bs_upper < lean_upper
        if n <= 20:
            rows.append(
                {
                    "n": n,
                    "square": n * n,
                    "lean_lower": lean_lower,
                    "lean_upper": lean_upper,
                    "bs_upper": bs_upper,
                }
            )
    out = {
        "sides_checked": top,
        "contradictions": bad,
        "sides_where_the_published_upper_bound_is_smaller_than_lean_upper": sharper,
        "first_side_where_lean_lower_exceeds_n_squared": next(
            n
            for n in range(1, 10**6)
            if whole(c * (Decimal(n) - r2) ** 2, ROUND_CEILING) > n * n
        ),
        "rows_to_20": rows,
    }
    json.dump(out, sys.stdout, indent=1)
    sys.stdout.write("\n")
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main())
