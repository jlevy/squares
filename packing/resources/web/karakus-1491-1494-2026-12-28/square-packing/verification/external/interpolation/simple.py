"""Exact inputs for the three-term lower bound and its comparison with T-180."""

import sys
from fractions import Fraction as F
from hashlib import sha256
from math import isqrt
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import bound

if not __debug__:
    raise RuntimeError("Run the checker without -O.")


def trials():
    """Check every Simple.Remaining pair, using one extended cover per row."""
    profile, = (p for p in bound.profiles() if p.base == F("21.1936"))
    assert profile.depth == 9
    t = F(1, 25)
    direct = chord = 0
    for k in range(21, 120):
        b = bound.Trial.make(profile, k, F(1, 2))
        assert b.W <= (1-F("0.0325")/b.r)*b.L
        price = b.price(t)
        for m in range(2, k):
            if 3*m >= k or (k-8)*(2*k-8) >= 464*m:
                continue
            n = k*k+m
            assert price < n, (k, m)
            y = b.candidate(n, t, price, linear=True)
            if n < b.u:
                chord += 1
                assert y == b.L-(b.u-n)/(b.u-price)*(b.L-b.side(t))
            else:
                direct += 1
                assert n > b.u and y == b.L
            assert y > 4 and (y-4)**2 > (k-4)**2+m, (k, m)
    assert (direct, chord) == (193, 230)
    print(f"Shifted area bound: {direct} original covers and {chord} chords.")


def check_example(pieces, n, value):
    """Bracket Hosono's supremum between consecutive display values."""
    k = isqrt(n)
    r = F(value)-k
    upper = r + F(1, bound.SCALE)
    # The lower endpoint is admissible, and the cost on each piece
    # meeting [upper, 1] starts above n and increases throughout it.
    assert any(lo < r < hi and (k+r)**2-4*(a*r+b) < n for lo, hi, a, b in pieces)
    for lo, hi, a, b in pieces:
        if hi >= upper:
            x = max(lo, upper)
            assert k+x > 2*a and (k+x)**2-4*(a*x+b) > n


def envelope():
    """Check the affine inequalities on both closures at each breakpoint."""
    # d0, d1, certified_line.alpha and certified_line.beta in closed-form-v1.
    data = (HERE / "hosono.tsv").read_text(encoding="ascii").replace("\r\n", "\n")
    assert sha256(data.encode("ascii")).hexdigest() == (
        "2daaac070d7917bafe84c61d7bb696e58a4098893658d9a8ad4bfc2a7c7b84a3")
    pieces = [tuple(map(F, row.split("\t"))) for row in data.splitlines()]
    assert len(pieces) == 34
    start = F(0)
    for lo, hi, a, b in pieces:
        assert start == lo < hi
        for r in (lo, hi):
            h = 4*(a*r+b)
            assert 0 <= h <= min(F("3.412"), F("6.918")*r)
        start = hi
    assert start == 1 and 3 < h < 4
    check_example(pieces, 59, "7.8660378314")
    check_example(pieces, 442, "21.0282788725")
    check_example(pieces, 1040, "32.2767484395")
    check_example(pieces, 28901, "170.0030022330")
    print(f"T-180: both endpoints of {len(pieces)} exact pieces and four examples.")


if __name__ == "__main__":
    trials()
    envelope()
