#!/usr/bin/env python3
"""Where the issue's statements exceed the general bound main already holds (T-180).

Written by lane-r1379 AFTER the findings were frozen, while the review prose was being
drafted: the frozen plan compared the claims with T-458 and never with Hosono's closed
form a(N), which main holds for every non-square N >= 49 (T-180). It decides nothing
about whether the issue's statements are true. It asks, for each (k, d) the statements
cover, whether the stated bound is above a(k^2 - d), computed by this repository's
`devtools.assemble_n1024_lower_bounds.hosono_t180_high_prec` from the 34 retained exact
intervals, at 80 decimal digits.

Three bounds are compared with a(N):

    row a    k - (d - sigma)/(2(k - 13.92)),  8 <= d <= 7 + floor((k - 13.92)/5), k >= 32
    row b    k - (d - sigma)/(2(k - 13.99)),  8 <= d <= 7 + floor((k - 13.99)/2), k >= 42
    general  13.864 + sqrt((k - 13.864)^2 - (d - sigma)), the best the general statement
             gives, for every d it reaches at x <= 0.015(1.0103k - 25.44), k >= 32

Run from `packing/` with the project interpreter, the repository on the path:

    PYTHONPATH=. .venv/bin/python3 PATH/r1379_t180.py OUT.json [--k-last 400]
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from decimal import Decimal, localcontext
from fractions import Fraction
from pathlib import Path
from typing import Any

from devtools import assemble_n1024_lower_bounds as asm
from devtools import audit_n1024_sources as audit

F = Fraction
SIGMA = F(2197817169088645079, 312500000000000000)
C1 = F("13.864")
PREC = 80


def dec(x: F) -> Decimal:
    return Decimal(x.numerator) / Decimal(x.denominator)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("out", type=Path)
    parser.add_argument("--k-last", type=int, default=400)
    args = parser.parse_args()
    intervals = audit.load_t180_intervals()
    if intervals is None:
        raise SystemExit("the T-180 intervals are not retained in this checkout")

    def a_of(n: int) -> Decimal:
        root = math.isqrt(n)
        if root * root == n:
            return Decimal(root)  # s(m^2) = m; the closed form is for non-squares
        value = asm.hosono_t180_high_prec(n, intervals)
        assert value is not None
        return value[0]

    out: dict[str, Any] = {"k_last": args.k_last, "precision_digits": PREC}
    with localcontext() as ctx:
        ctx.prec = PREC
        for name, a, r, k0 in (("row_a", F("13.92"), 5, 32), ("row_b", F("13.99"), 2, 42)):
            pairs = above = 0
            per_k: dict[str, Any] = {}
            for k in range(k0, args.k_last + 1):
                d_hi = 7 + math.floor((k - a) / r)
                wins = [d for d in range(8, d_hi + 1)
                        if dec(k - (d - SIGMA) / (2 * (k - a))) > a_of(k * k - d)]  # fmt: skip
                pairs += d_hi - 7
                above += len(wins)
                if k in (32, 33, 34, 42, 43, 50, 60, 100, 200, 400):
                    per_k[str(k)] = {
                        "d_max": d_hi, "t458_d_max": 7 + (k - 14) // 6,
                        "largest_d_above_T180": max(wins) if wins else None,
                        "above_T180": len(wins),
                        "above_is_an_initial_run": wins == list(range(8, 8 + len(wins))),
                    }  # fmt: skip
            out[name] = {"pairs": pairs, "above_T180": above, "samples": per_k}
        per_k = {}
        pairs = above = 0
        for k in range(32, args.k_last + 1):
            x_max = F("0.015") * (F("1.0103") * k - F("25.44"))
            d_hi = math.floor(SIGMA + 2 * (k - C1) * x_max - x_max * x_max)
            wins = []
            for d in range(8, d_hi + 1):
                bound = dec(C1) + (dec((k - C1) ** 2 - (d - SIGMA))).sqrt()
                if bound > a_of(k * k - d):
                    wins.append(d)
            pairs += d_hi - 7
            above += len(wins)
            if k in (32, 33, 34, 42, 43, 50, 60, 100, 200, 400):
                per_k[str(k)] = {
                    "d_max": d_hi, "largest_d_above_T180": max(wins) if wins else None,
                    "above_T180": len(wins),
                    "above_is_an_initial_run": wins == list(range(8, 8 + len(wins))),
                    "largest_d_above_sqrt_n": max(
                        (d for d in range(8, d_hi + 1)
                         if dec(C1) + (dec((k - C1) ** 2 - (d - SIGMA))).sqrt()
                         > Decimal(k * k - d).sqrt()), default=None),
                }  # fmt: skip
        out["general"] = {"pairs": pairs, "above_T180": above, "samples": per_k}
    args.out.write_text(json.dumps({"program": "r1379_t180.py", **out}, indent=2) + "\n")
    print("row a", out["row_a"]["above_T180"], "of", out["row_a"]["pairs"],
          "| row b", out["row_b"]["above_T180"], "of", out["row_b"]["pairs"],
          "| general", out["general"]["above_T180"], "of", out["general"]["pairs"], file=sys.stderr)  # fmt: skip
    return 0


if __name__ == "__main__":
    sys.exit(main())
