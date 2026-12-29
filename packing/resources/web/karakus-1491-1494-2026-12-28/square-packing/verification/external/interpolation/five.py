"""Check s(n)^2 >= min((k+1)^2, n+5) on finite intervals of n = k^2 + m.

Run without arguments for the full check or use --row K to see the offsets.
The inputs are the periodic covers, the eight-deletion theorem and T-458.
"""

import argparse
import sys
from fractions import Fraction as F
from math import floor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bound import Trial, profiles

FIRST, LAST = 21, 624
MAX_T = F(1, 25)
SCALE = 10**12
SIGMA = F(2197817169088645079, 312500000000000000)


def contraction(a):
    """Suggest a trial by three secants of side^2 - price - 5 through t=0."""
    excess = a.L**2 - a.u - 5
    t = MAX_T
    for _ in range(3):
        drop = excess - (a.side(t)**2 - a.price(t) - 5)
        if drop <= 0:
            break
        step = F(floor(SCALE*t*excess/drop), SCALE)
        if not 0 < step <= MAX_T or step == t:
            break
        t = step
    return t


def interval(a, t):
    """Inclusive integer endpoints in Board.area_interval, with d = 5."""
    if not 0 < t <= MAX_T or a.W > (1-F(13, 400)/a.r)*a.L:
        raise ValueError("The trial does not satisfy the affine rule.")
    V, Y = a.price(t), a.side(t)
    if not (V < a.u and V+5 <= Y**2 and a.u-V <= 2*Y*(a.L-Y)):
        raise ArithmeticError(f"Failed interval test at L={a.L}, t={t}.")
    # The cost endpoint is open even when it is integral.
    return floor(V)+1, floor(a.L**2-5)


def near_grid(K):
    """Return counts certified by deletion results at the upper grid K."""
    if K < FIRST+1:
        raise ValueError("Expected the next grid side to be at least 22.")
    # s(K^2-8) = K, then monotonicity. This includes the capped cases.
    counts = set(range(K*K-8, K*K))
    if K >= 32:
        # de Winter, T-458. Check both the range and the square of the bound.
        for h in range(9, 7+(K-14)//6+1):
            z = K-(h-SIGMA)/(2*(K-14))
            n = K*K-h
            if z > 0 and z*z >= n+5:
                counts.add(n)
    return counts


def check_row(k):
    """Count trials and distinct interpolated counts, then add the grid bounds."""
    if not FIRST <= k <= LAST:
        raise ValueError(f"Expected {FIRST} <= k <= {LAST}.")
    trials = 0
    covered = set()
    for p in profiles():
        a = Trial.make(p, k, F(1, 2))
        if a.L**2-5 <= a.u or a.L**2-5 < k*k+1:
            continue
        lo, hi = interval(a, contraction(a))
        trials += 1
        covered.update(range(max(lo, k*k+1), min(hi+1, (k+1)**2)))
    interpolated = len(covered)
    covered.update(near_grid(k+1))
    left = [m for m in range(1, 2*k+1) if k*k+m not in covered]
    return trials, interpolated, left


def missing(k):
    """Offsets left by these tests alone. Other results may settle them."""
    return check_row(k)[2]


def ranges(offsets):
    """Compress a sorted list without filling in single-count holes."""
    result = []
    for m in offsets:
        if result and result[-1][1]+1 == m:
            result[-1] = result[-1][0], m
        else:
            result.append((m, m))
    return ", ".join(str(a) if a == b else f"{a}-{b}" for a, b in result) or "none"


def verify():
    trials = interpolated = 0
    rows = {}
    for k in range(FIRST, LAST+1):
        tried, covered, rows[k] = check_row(k)
        trials += tried
        interpolated += covered
    total = sum(2*k for k in rows)
    left = sum(map(len, rows.values()))
    if (trials, interpolated) != (32437, 252990):
        raise ArithmeticError("Unexpected number of trials or interpolated counts.")
    if (total, left) != (389580, 118254) or rows[FIRST] != [1]:
        raise ArithmeticError("Unexpected coverage or first row.")
    print(f"{trials:,} trials cover {interpolated:,} counts. "
          f"Deletion bounds add {total-left-interpolated:,}.")
    print(f"{total-left:,} of {total:,} counts covered, {left:,} left by these tests.")
    early = [(k, m) for k in range(FIRST, 268) for m in rows[k]]
    if max(m for k, m in early) != 123 or max(F(m, k) for k, m in early) != F(123, 266):
        raise ArithmeticError("Unexpected upper limits for the offsets through k=267.")
    print("m >= 124 or 266m > 123k for 21 <= k <= 267")
    # The largest remaining m in each row suffices for an upward-closed target.
    for p, q, last in [(1, 3, 146), (1, 2, 286), (3, 5, 416), (2, 3, 447),
                       (1, 1, 496), (7, 5, LAST)]:
        first = next((k for k, row in rows.items() if row and q*row[-1] >= p*k), LAST+1)
        if first != last+1:
            raise ArithmeticError(f"Unexpected cutoff for m/k >= {p}/{q}.")
        print(f"m/k >= {F(p, q)} for {FIRST} <= k <= {last}")
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--row", type=int, help=f"one grid side, {FIRST} to {LAST}")
    k = parser.parse_args().row
    if k is None:
        verify()
        return
    if not FIRST <= k <= LAST:
        parser.error(f"Expected {FIRST} <= k <= {LAST}.")
    left = missing(k)
    covered = sorted(set(range(1, 2*k+1)).difference(left))
    print(f"n = {k*k} + m")
    print("Certified m:", ranges(covered))
    print("Remaining m:", ranges(left))


if __name__ == "__main__":
    main()
