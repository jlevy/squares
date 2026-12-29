"""Lower bounds on the side of a square containing n freely rotated unit squares.

Use --linear for one affine bound per profile. The default takes four secant
steps at each of four fixed ramp widths. Only the final display is rounded.
"""

import argparse
import csv
from dataclasses import dataclass
from fractions import Fraction as F
from functools import lru_cache
from math import isqrt
from pathlib import Path

HERE = Path(__file__).resolve().parent
DENSITY = F(16777753, 2**24)
SCALE = 10**10
LINEAR = F(7, 16)
RAMPS = (F(17, 40), LINEAR, F(18, 40), F(19, 40))


@dataclass(frozen=True)
class Profile:
    base: F
    depth: int
    mass: F
    strip: F
    q: F
    bands: tuple  # (width in billionths, change in variation, height in 2^-24 units)

    def extend(self, k):
        j = k - int(self.base)
        if j < 0:
            raise ValueError("A periodic extension cannot remove a period.")
        L = self.base + j
        w = L - 2*self.depth
        u = self.mass + 2*j*self.strip + j*j*DENSITY
        u -= (DENSITY-1)*max(0, w-F("2.830"))**2
        return L, w, u

    def turn(self, A, B):
        # Select each connected component of a layer independently. Sum its
        # two integer contributions before multiplying by the rational rates.
        jumps, area = 2**24, 0
        left = A.numerator * B.denominator * 10**9
        right = B.numerator * A.denominator
        for x, d, h in self.bands:
            if d*left < x*right:
                jumps += d*h
                area += x*h
        return A*F(jumps, 2**24) + B*(self.q-F(area, 10**9*2**24))


@lru_cache(maxsize=1)
def profiles():
    result = []
    with (HERE / "profiles.csv").open(encoding="ascii", newline="") as stream:
        for record in csv.DictReader(stream):
            bands = tuple(tuple(map(int, item.split("/"))) for item in record["bands"].split())
            p = Profile(F(record["base"]), int(record["depth"]), F(record["C"]),
                        F(record["S"]), F(record["q"]), bands)
            if (p.depth < 0 or p.q > p.depth or p.base - 2*p.depth < F("2.4")
                    or any(x <= 0 or h <= 0 or d not in (-1, 0, 1, 2) for x, d, h in bands)
                    or sum(x*h for x, d, h in bands) > p.q*10**9*2**24
                    or sum(min(d, 0)*h for x, d, h in bands) < -2**24):
                raise ValueError(f"Invalid profile at {p.base}")
            result.append(p)
    if len(result) != 62 or len({p.base for p in result}) != 62:
        raise ValueError("Expected 62 distinct profiles.")
    return tuple(result)


@dataclass(frozen=True)
class Trial:
    profile: Profile
    L: F
    w: F
    u: F
    r: F
    W: F

    @classmethod
    def make(cls, profile, k, ratio):
        L, w, u = profile.extend(k)
        free = w - F("1.416")
        r = ratio*free
        if not 0 < r <= free/2:
            raise ValueError("Invalid ramp width.")
        return cls(profile, L, w, u, r, free-r)

    def side(self, t):
        return (self.L-t*self.W)/(1+F("0.0325")*t/((1-t)*self.r))

    def price(self, t):
        if not 0 <= t <= F("0.04"):
            raise ValueError("Contraction outside the proved range.")
        W, r = self.W, self.r
        e = t/(1-t)
        m0 = W-t*(W-r/3)+min(F("1.415"), 1+1/(2*r*(1-t)))
        m1 = W+min(F("1.415"), F("0.5")+1/(2*r))
        charge = self.profile.turn(F("0.26")*e*(1+e)*m0, 2*e*m1)
        return self.u-t*W*(2*self.w+4*self.profile.q-t*W)+charge

    def candidate(self, n, t, price, linear):
        if n > self.u:
            return self.L
        if price >= n:
            return None
        if n == self.u:
            return self.L  # limit at zero, using the strictly cheaper trial
        if linear:
            if self.W > (1-F("0.0325")/self.r)*self.L:
                raise ArithmeticError("Ramp too narrow for the affine estimate.")
            return self.L-(self.L-self.side(t))*(self.u-n)/(self.u-price)
        for _ in range(4):
            t = t*(self.u-n)/(self.u-price)
            price = self.price(t)
            if price >= n:
                raise ArithmeticError("Lost strict admissibility.")
        return self.side(t)


@lru_cache(maxsize=8)
def row(k, linear):
    ratios, t = ((LINEAR,), F(3, 400)) if linear else (RAMPS, F(1, 100))
    options = []
    for p in profiles():
        if int(p.base) <= k:
            for ratio in ratios:
                trial = Trial.make(p, k, ratio)
                options.append((trial, t, trial.price(t)))
    return sorted(options, key=lambda item: item[0].L, reverse=True)


def lower(n, linear=False):
    """Return the lower bound and its winning trial, or None for the area bound."""
    if n < 0:
        raise ValueError("The square count must be nonnegative.")
    k = isqrt(n)
    best, winner = F(isqrt(n*SCALE**2), SCALE), None
    saving = F(0)
    if n != k*k:
        for trial, t, price in row(k, linear):
            if trial.L <= best:
                break  # no remaining trial can exceed its own starting side
            # Board.trial_ceiling and Board.affine_ceiling. A lower bound
            # for the winning saving suffices to discard a dominated trial.
            if trial.L**2-trial.u <= saving:
                continue
            y = trial.candidate(n, t, price, linear)
            if y is not None and y*y > n and y > best:
                best, winner = y, trial
                saving = max(0, F(int(y*SCALE), SCALE)**2-n)
    return best, winner


def decimal(x):
    whole, digits = divmod(int(x*SCALE), SCALE)
    return f"{whole}.{digits:010d}"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("n", nargs="+", type=int, help="nonnegative tile count")
    parser.add_argument("--linear", action="store_true", help="use only the affine formula")
    parser.add_argument("--details", action="store_true", help="identify the winning trial")
    args = parser.parse_args()
    if min(args.n) < 0:
        parser.error("Counts must be nonnegative.")
    for n in args.n:
        y, trial = lower(n, args.linear)
        print(f"s({n}) >= {decimal(y)}")
        if args.details:
            if trial is None:
                print("  area bound")
            else:
                base = trial.profile.base
                print(f"  base {decimal(base)}, periods {trial.L-base}, ramp width {trial.r}")


if __name__ == "__main__":
    main()
