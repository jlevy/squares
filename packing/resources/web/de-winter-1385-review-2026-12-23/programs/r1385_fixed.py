"""Lane r1385: rigorous interval arithmetic on scaled integers.

A real number is enclosed by a pair of Python integers (lo, hi) meaning
[lo / 2**P, hi / 2**P]. Every operation rounds the lower end down and the upper end up
in exact integer arithmetic, so each result encloses the exact result of the operation
on any reals in the operands. No floating-point value takes part in a decision.
"""

from __future__ import annotations

from fractions import Fraction as F

P = 512
ONE = 1 << P


def set_precision(bits):
    global P, ONE
    P = bits
    ONE = 1 << bits


def from_fraction(q):
    """The tightest enclosure of a rational at the working scale."""
    num = q.numerator << P
    lo = num // q.denominator
    return (lo, lo if lo * q.denominator == num else lo + 1)


def from_int(k):
    return (k << P, k << P)


def to_fractions(a):
    return F(a[0], ONE), F(a[1], ONE)


def add(a, b):
    return (a[0] + b[0], a[1] + b[1])


def sub(a, b):
    return (a[0] - b[1], a[1] - b[0])


def neg(a):
    return (-a[1], -a[0])


def mul(a, b):
    p = (a[0] * b[0], a[0] * b[1], a[1] * b[0], a[1] * b[1])
    return (min(p) >> P, -((-max(p)) >> P))


def scale(a, q):
    """a times the rational q, enclosed."""
    n, d = q.numerator, q.denominator
    lo, hi = (a[0] * n, a[1] * n) if n >= 0 else (a[1] * n, a[0] * n)
    return (lo // d, -((-hi) // d))


def absval(a):
    if a[0] >= 0:
        return a
    if a[1] <= 0:
        return (-a[1], -a[0])
    return (0, max(-a[0], a[1]))


def mag(a):
    return max(abs(a[0]), abs(a[1]))


def width(a):
    return a[1] - a[0]


def positive(a):
    return a[0] > 0


def negative(a):
    return a[1] < 0


def decimal(k, places=60):
    """The scaled integer k as a decimal string, truncated toward minus infinity."""
    q = (k * 10**places) >> P
    sign = "-" if q < 0 else ""
    q = abs(q) if q >= 0 else abs(q)
    s = str(q).rjust(places + 1, "0")
    return f"{sign}{s[:-places]}.{s[-places:]}"


def sci(q):
    """A positive or zero Fraction (or scaled-int ratio) as a short scientific string."""
    q = F(q)
    if q == 0:
        return "0"
    sign = "-" if q < 0 else ""
    q = abs(q)
    e = 0
    while q >= 10:
        q /= 10
        e += 1
    while q < 1:
        q *= 10
        e -= 1
    return f"{sign}{float(q):.3f}e{e:+d}"
