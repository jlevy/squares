"""The shrinking lemma of issue 1286 in exact arithmetic (review of issue 1286).

Clean-room: written before either attachment was downloaded, from the lemma as derived in
`plan.md` (H4).

Lemma. Let 0 < r < 1 and let L be a board side such that every unit square inside the
board B(L), centred at the origin, has its concentric, equally oriented square of side r
capturing mass at least one of a density of total mass below n. Then no n unit squares
with disjoint interiors fit in B(L') for L' <= L + (1 - r)(L - sqrt 2)/r.

The program checks the arithmetic: (1 - r)/r for r = 1 - 2^-k, a rational bracket of
sqrt 2, the proved side against the claimed decimal, and, on random rational poses, the
containment step |r c| + h(t) <= L/2 for every axis whenever |c| + h(t) <= L'/2, with
h(t) = (cos theta + sin theta)/2 and t = tan(theta/2) rational. It also exhibits poses
beyond the bound where the step fails, so the bound is not vacuous.
"""

from __future__ import annotations

import argparse
import json
import random
from fractions import Fraction
from pathlib import Path
from typing import Any

SQRT2_HI = Fraction(14142135623730951, 10**16)
SQRT2_LO = Fraction(14142135623730950, 10**16)


def half_extent(t: Fraction) -> Fraction:
    return (1 + 2 * t - t * t) / (2 * (1 + t * t))


def proved_side_bounds(side: Fraction, bits: int) -> tuple[Fraction, Fraction]:
    """Rational lower and upper brackets of side + (side - sqrt 2)/(2^bits - 1)."""
    assert SQRT2_LO * SQRT2_LO < 2 < SQRT2_HI * SQRT2_HI
    k = 2**bits - 1
    return side + (side - SQRT2_HI) / k, side + (side - SQRT2_LO) / k


def containment_trials(side: Fraction, bits: int, trials: int, seed: int) -> dict[str, Any]:
    rng = random.Random(seed)
    r = 1 - Fraction(1, 2**bits)
    assert (1 - r) / r == Fraction(1, 2**bits - 1)
    low, _high = proved_side_bounds(side, bits)
    bad = 0
    tightest: Fraction | None = None
    for _ in range(trials):
        t = Fraction(rng.randrange(0, 414213562), 10**9)  # below sqrt 2 - 1
        h = half_extent(t)
        assert Fraction(1, 2) <= h and h * h * 4 <= 2
        cmax = low / 2 - h
        # Extreme and random admissible centre coordinates in B(low).
        for c in (cmax, -cmax, cmax * Fraction(rng.randrange(0, 10**6), 10**6)):
            slack = side / 2 - (abs(r * c) + h)
            if slack < 0:
                bad += 1
            if tightest is None or slack < tightest:
                tightest = slack
    assert tightest is not None
    # Beyond the bound: a pose near 45 degrees at the wall of a slightly larger board fails.
    t45 = Fraction(414213562, 10**9)
    h45 = half_extent(t45)
    beyond = low + Fraction(1, 10**9)
    fails_beyond = abs(r * (beyond / 2 - h45)) + h45 > side / 2
    # An axis-parallel square at the wall of the same larger board still passes: the bound
    # is set by the diagonal half-extent, as the lemma says.
    passes_axis = abs(r * (beyond / 2 - Fraction(1, 2))) + Fraction(1, 2) <= side / 2
    return {
        "trials": trials,
        "violations": bad,
        "tightest_slack": float(tightest),
        "fails_beyond_bound_near_45_degrees": fails_beyond,
        "axis_pose_passes_beyond_bound": passes_axis,
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--side", default="329000101/50000000")
    ap.add_argument("--bits", type=int, default=28)
    ap.add_argument("--claim", default="6580002039/1000000000")
    ap.add_argument("--out", type=Path, required=True)
    args = ap.parse_args()
    side, claim = Fraction(args.side), Fraction(args.claim)
    low, high = proved_side_bounds(side, args.bits)
    out = {
        "side": str(side),
        "r": f"1 - 2^-{args.bits}",
        "one_minus_r_over_r": f"1/(2^{args.bits} - 1)",
        "proved_side_lower_bracket": str(low),
        "proved_side_lower_bracket_float": float(low),
        "proved_side_upper_bracket_float": float(high),
        "gain_over_side_lower_bracket": float(low - side),
        "claim": str(claim),
        "claim_below_proved_side": claim < low,
        "margin_of_claim": float(low - claim),
        "largest_10_decimal_below": str(Fraction(int(low * 10**10), 10**10)),
        "largest_12_decimal_below": str(Fraction(int(low * 10**12), 10**12)),
        "containment": containment_trials(side, args.bits, 20000, 1286),
    }
    args.out.write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
