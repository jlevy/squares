"""Combine the three-term formula, interpolation, area and deletion bounds for s(n).

The result is rounded down to ten decimal places. Reported equalities are
always marked. Use --details for sources or --no-reports to omit those inputs.
"""

import argparse
import csv
import sys
from fractions import Fraction as F
from functools import lru_cache
from math import isqrt
from pathlib import Path

HERE = Path(__file__).resolve().parent
EXTERNAL = HERE.parent
sys.path[:0] = [str(HERE), str(EXTERNAL)]
import bound
import five
import layers
from effective.verify import finite_cutoffs
from growth_tail import SCALES

SCALE = bound.SCALE
POWER_START = 1024
DIRECT = finite_cutoffs()
REPORTED = frozenset({(4, 4), (6, 6), (7, 6), (16, 8)})
# Lower endpoints from docs/grid-deficiency.md, indexed by the next side.
# The four reported endpoints are handled separately.
SMALL_GRID = (0, 0, 2, 3, 3, 5, 5, 5, 5)


@lru_cache(maxsize=1)
def finite_sides():
    """Best individual side, provenance and strictness from the certificate tables."""
    sides = {}

    def add(n, side, source, strict):
        old = sides.get(n)
        if old is None or (side, strict) > (old[0], old[2]):
            sides[n] = (side, source, strict)

    for row in (EXTERNAL / "square-packing/inputs.txt").read_text(encoding="ascii").splitlines():
        n, units, local = map(int, row.split())
        add(n, F(units, 10**8), "finite measure" if local else "cited side bound", bool(local))
    with (EXTERNAL / "six-deletions/shortened/claims.csv").open(encoding="ascii", newline="") as f:
        for row in csv.DictReader(f):
            add(int(row["n"]), F(row["side"]), "shortened board", row["relation"] == ">")
    for row in (EXTERNAL / "seven-deletions/inputs.txt").read_text(encoding="ascii").splitlines():
        n, a, b, *_ = map(int, row.split())
        # The noninteger boards exclude equality. The remaining rows attain the grid.
        add(n, F(a, b), "seven-deletion certificate", a % b != 0)
    return sides


def grid_reason(K, d, *, reports=True):
    """Sufficient deletion tests for the exact side K, with 1 <= d < 2*K-1."""
    if reports and (K, d) in REPORTED:
        return f"reported equality at {K*K-d} tiles"
    if K < len(SMALL_GRID):
        if d <= SMALL_GRID[K]:
            return "small-grid deletion bound"
    elif d <= (9 if K >= 32 else 8 if K >= 17 else 7 if K >= 11 else 6):
        return "fixed deletion bound"
    if d in DIRECT and K >= DIRECT[d]:
        return "direct deletion bound"
    if d >= 101 and (2*K)**3 >= 19**3 * d**8:
        return "effective grid deficiency"
    return None


@lru_cache(maxsize=16)
def exceptions(k):
    return frozenset(layers.missing(k))


def denominator(k):
    D = F(14)
    # Each successful test forces E above the next waste threshold for
    # every subgrid packing. The replacement coefficient then applies.
    for waste, new, *_ in SCALES:
        if (k*D.denominator)**3 < D.numerator**3 * waste**8:
            break
        D = new
    return D


def growing(n, k):
    """Floor of SCALE*min(k+1, sqrt(n+(k/D)^(3/8))) in the row of n."""
    top = (k+1)*SCALE
    D = denominator(k)
    target = (k*D.denominator)**3 * SCALE**16
    factor = D.numerator**3
    area = n*SCALE**2
    lo, hi = isqrt(area), top+1
    while lo+1 < hi:
        y = (lo+hi)//2
        # Every proposed value exceeds the area bound. Both sides of
        # D^3 * (y^2 - n*SCALE^2)^8 <= k^3 * SCALE^16 are nonnegative.
        if factor * (y*y-area)**8 <= target:
            lo = y
        else:
            hi = y
    return lo


def simple(n):
    """Three-term bound for n >= 36, floored at display precision."""
    if n < 36:
        raise ValueError("The three-term bound starts at 36 squares.")
    k = isqrt(n)
    m = n-k*k
    return F(min((k+1)*SCALE,
                 isqrt((n+5)*SCALE**2),
                 4*SCALE+isqrt(((k-4)**2+m)*SCALE**2)), SCALE)


def lower(n, *, reports=True):
    """Best bound at display precision, together with the reason for it."""
    if n < 0:
        raise ValueError("The square count must be nonnegative.")
    k = isqrt(n)
    m = n-k*k
    if not m:
        return F(k), "square grid"
    K = k+1
    d = K*K-n
    reason = grid_reason(K, d, reports=reports)
    if reason:
        return F(K), reason

    candidates = [(isqrt(n*SCALE**2), "area")]
    side = finite_sides().get(n)
    if side is not None:
        y, source, _ = side
        candidates.append((int(SCALE*y), source))
    if K >= 32 and 9 <= d <= 7+(K-14)//6:
        z = K-(d-five.SIGMA)/(2*(K-14))
        candidates.append((int(SCALE*z), "de Winter T-458"))
    if k >= POWER_START:
        # The ceiling check proves that all 62 profiles save less than five
        # here. The power term dominates five, with the same grid cap.
        candidates.append((growing(n, k), f"growing correction (D={denominator(k)})"))
    else:
        if 9 <= k <= 20 and d >= 7:
            candidates.append((isqrt((8*n+49)*SCALE**2//8), "de Winter T-454"))
        elif (k >= 610 or 6 <= k <= 9 or
                (five.FIRST <= k < 610 and m not in exceptions(k))):
            candidates.append((min(K*SCALE, isqrt((n+5)*SCALE**2)), "five-unit correction"))
        elif k >= 6:
            # Where available, the capped five-unit term already dominates.
            candidates.append((int(simple(n)*SCALE), "three-term formula"))
        for linear in (False, True):
            y, winner = bound.lower(n, linear)
            if winner is not None:
                rule = "affine" if linear else "iterated"
                base = bound.decimal(winner.profile.base).rstrip("0").rstrip(".")
                candidates.append((int(SCALE*y), f"{rule} interpolation (base {base})"))
    value, method = max(candidates, key=lambda pair: pair[0])
    return F(value, SCALE), method


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("n", nargs="+", type=int, help="nonnegative tile count")
    parser.add_argument("--details", action="store_true", help="show the winning estimate")
    parser.add_argument("--no-reports", action="store_true", help="exclude reported equalities")
    parser.add_argument("--simple", action="store_true", help="only the three-term formula (n >= 36)")
    args = parser.parse_args()
    if min(args.n) < 0:
        parser.error("Counts must be nonnegative.")
    if args.simple and min(args.n) < 36:
        parser.error("The three-term bound starts at 36 squares.")
    for n in args.n:
        y, method = ((simple(n), "three-term formula") if args.simple
                     else lower(n, reports=not args.no_reports))
        strict = not args.simple and finite_sides().get(n) == (y, method, True)
        detail = f"  {method}" if args.details or method.startswith("reported") else ""
        print(f"s({n}) {'>' if strict else '>='} {bound.decimal(y)}{detail}")


if __name__ == "__main__":
    main()
