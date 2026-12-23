"""Exact arithmetic for the stage 4 review of issue 1357: Q[x], Sturm counts, a proof of
irreducibility by factor degrees modulo primes, the real number field Q(t) of one
isolated root, exact signs in it, and a small integer LLL.

Standard library only. Written by the review lane from the issue text and this
repository's record before the source was cloned. It reads no file.
"""

from __future__ import annotations

from fractions import Fraction
from itertools import combinations

Poly = list[Fraction]  # coefficients, constant term first


def poly(coeffs: list[int] | list[Fraction]) -> Poly:
    out = [Fraction(c) for c in coeffs]
    while out and out[-1] == 0:
        out.pop()
    return out


def padd(a: Poly, b: Poly) -> Poly:
    n = max(len(a), len(b))
    return poly([(a[i] if i < len(a) else 0) + (b[i] if i < len(b) else 0) for i in range(n)])


def pscale(a: Poly, k: Fraction | int) -> Poly:
    return poly([c * k for c in a])


def psub(a: Poly, b: Poly) -> Poly:
    return padd(a, pscale(b, -1))


def pmul(a: Poly, b: Poly) -> Poly:
    if not a or not b:
        return []
    out = [Fraction(0)] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        if x:
            for j, y in enumerate(b):
                out[i + j] += x * y
    return poly(out)


def pdivmod(a: Poly, b: Poly) -> tuple[Poly, Poly]:
    if not b:
        raise ZeroDivisionError("polynomial division by zero")
    rem = list(a)
    quo = [Fraction(0)] * max(len(a) - len(b) + 1, 0)
    while len(rem) >= len(b) and rem:
        k = rem[-1] / b[-1]
        shift = len(rem) - len(b)
        quo[shift] = k
        for i, y in enumerate(b):
            rem[shift + i] -= k * y
        rem.pop()
        while rem and rem[-1] == 0:
            rem.pop()
    return poly(quo), poly(rem)


def pderiv(a: Poly) -> Poly:
    return poly([a[i] * i for i in range(1, len(a))])


def peval(a: Poly, x: Fraction) -> Fraction:
    acc = Fraction(0)
    for c in reversed(a):
        acc = acc * x + c
    return acc


def ppow(a: Poly, k: int) -> Poly:
    out = poly([1])
    for _ in range(k):
        out = pmul(out, a)
    return out


def pgcd(a: Poly, b: Poly) -> Poly:
    while b:
        a, b = b, pdivmod(a, b)[1]
    return pscale(a, 1 / a[-1]) if a else a


def sturm_chain(a: Poly) -> list[Poly]:
    chain = [a, pderiv(a)]
    while chain[-1]:
        chain.append(pscale(pdivmod(chain[-2], chain[-1])[1], -1))
    chain.pop()
    return chain


def _variations(chain: list[Poly], x: Fraction) -> int:
    signs = [v for v in (peval(p, x) for p in chain) if v != 0]
    return sum(1 for u, v in zip(signs, signs[1:]) if (u > 0) != (v > 0))


def count_roots(a: Poly, lo: Fraction, hi: Fraction) -> int:
    """Number of distinct real roots of a squarefree `a` in the half-open (lo, hi]."""
    if len(pgcd(a, pderiv(a))) != 1:
        raise ValueError("polynomial is not squarefree")
    if peval(a, lo) == 0:
        raise ValueError("left endpoint is a root")
    chain = sturm_chain(a)
    return _variations(chain, lo) - _variations(chain, hi)


def count_real_roots(a: Poly) -> int:
    bound = 1 + max(abs(c / a[-1]) for c in a[:-1])
    return count_roots(a, -bound, bound)


# --- factor degrees modulo a prime -------------------------------------------------


def _mtrim(a: list[int]) -> list[int]:
    while a and a[-1] == 0:
        a.pop()
    return a


def _mmod(a: list[int], b: list[int], p: int) -> list[int]:
    a = _mtrim([c % p for c in a])
    inv = pow(b[-1], -1, p)
    while len(a) >= len(b):
        k = a[-1] * inv % p
        shift = len(a) - len(b)
        for i, y in enumerate(b):
            a[shift + i] = (a[shift + i] - k * y) % p
        _mtrim(a)
    return a


def _mmul(a: list[int], b: list[int], f: list[int], p: int) -> list[int]:
    out = [0] * (len(a) + len(b) - 1) if a and b else []
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            out[i + j] = (out[i + j] + x * y) % p
    return _mmod(out, f, p)


def _mgcd(a: list[int], b: list[int], p: int) -> list[int]:
    a, b = _mtrim([c % p for c in a]), _mtrim([c % p for c in b])
    while b:
        a, b = b, _mmod(a, b, p)
    return a


def _mdiv(a: list[int], b: list[int], p: int) -> list[int]:
    a = _mtrim([c % p for c in a])
    inv = pow(b[-1], -1, p)
    quo = [0] * max(len(a) - len(b) + 1, 0)
    while len(a) >= len(b):
        k = a[-1] * inv % p
        shift = len(a) - len(b)
        quo[shift] = k
        for i, y in enumerate(b):
            a[shift + i] = (a[shift + i] - k * y) % p
        _mtrim(a)
    return quo


def factor_degrees_mod(coeffs: list[int], p: int) -> list[int] | None:
    """Degrees of the irreducible factors of an integer polynomial modulo p, by
    distinct-degree factorization, or None when p divides the leading coefficient or the
    reduction is not squarefree."""
    f = _mtrim([c % p for c in coeffs])
    if len(f) != len(coeffs):
        return None
    df = _mtrim([(i * f[i]) % p for i in range(1, len(f))])
    if not df or len(_mgcd(f, df, p)) != 1:
        return None
    degrees: list[int] = []
    power = _mmod([0, 1], f, p)
    d = 0
    while len(f) - 1 >= 2 * (d + 1):
        d += 1
        base, e, acc = power, p, [1]
        while e:
            if e & 1:
                acc = _mmul(acc, base, f, p)
            base = _mmul(base, base, f, p)
            e >>= 1
        power = acc
        diff = list(power) + [0] * max(0, 2 - len(power))
        diff[1] = (diff[1] - 1) % p
        g = _mgcd(f, _mtrim(diff), p)
        if len(g) > 1:
            degrees += [d] * ((len(g) - 1) // d)
            f = _mdiv(f, g, p)
            power = _mmod(power, f, p) if len(f) > 1 else []
    if len(f) > 1:
        degrees.append(len(f) - 1)
    return sorted(degrees)


def prove_irreducible(coeffs: list[int], primes: list[int]) -> dict[str, object]:
    """A monic integer polynomial is irreducible over Q when no proper degree is a sum of
    factor degrees modulo every prime tried. Returns the evidence; `proved` is False when
    the primes do not decide it, which says nothing about reducibility."""
    if coeffs[-1] != 1:
        raise ValueError("monic polynomials only")
    n = len(coeffs) - 1
    possible = set(range(n + 1))
    used: list[dict[str, object]] = []
    for p in primes:
        degs = factor_degrees_mod(coeffs, p)
        if degs is None:
            continue
        sums = {sum(c) for r in range(len(degs) + 1) for c in combinations(degs, r)}
        possible &= sums
        used.append({"prime": p, "factor_degrees": degs})
        if possible == {0, n}:
            return {"proved": True, "evidence": used}
    return {"proved": False, "evidence": used, "undecided_degrees": sorted(possible)}


# --- the number field of one real root ---------------------------------------------


class Field:
    """Q(t) for the one root t of an irreducible `modulus` in the open (lo, hi), 0 <= lo.

    Elements are polynomials of degree below the modulus's. Zero is decided by the
    representation, which irreducibility makes exact; a nonzero sign is decided by
    outward interval evaluation on a bracket of the root, bisected until it excludes 0.
    """

    def __init__(self, modulus: list[int], lo: Fraction, hi: Fraction, irreducible: bool) -> None:
        if not irreducible:
            raise ValueError("the zero test needs an irreducible modulus")
        self.modulus = poly(modulus)
        self.degree = len(self.modulus) - 1
        if lo < 0 or count_roots(self.modulus, lo, hi) != 1 or peval(self.modulus, hi) == 0:
            raise ValueError("the bracket must be nonnegative and hold exactly one root")
        self.lo, self.hi = lo, hi
        self.sign_lo = 1 if peval(self.modulus, lo) > 0 else -1
        self.sign_calls = 0
        self.refine(Fraction(1, 2**240))

    def refine(self, width: Fraction) -> None:
        while self.hi - self.lo > width:
            mid = (self.lo + self.hi) / 2
            v = peval(self.modulus, mid)
            if v == 0:
                raise ArithmeticError("rational root of an irreducible polynomial")
            if (v > 0) == (self.sign_lo > 0):
                self.lo = mid
            else:
                self.hi = mid

    def elem(self, coeffs: list[int] | list[Fraction] | Poly) -> "Elem":
        return Elem(self, pdivmod(poly(list(coeffs)), self.modulus)[1])

    def const(self, value: Fraction | int) -> "Elem":
        return Elem(self, poly([Fraction(value)]))

    @property
    def t(self) -> "Elem":
        return self.elem([0, 1])


class Elem:
    __slots__ = ("field", "rep")

    def __init__(self, field: Field, rep: Poly) -> None:
        self.field = field
        self.rep = rep

    def _coerce(self, other: "Elem | Fraction | int") -> "Elem":
        return other if isinstance(other, Elem) else self.field.const(other)

    def __add__(self, other: "Elem | Fraction | int") -> "Elem":
        return Elem(self.field, padd(self.rep, self._coerce(other).rep))

    __radd__ = __add__

    def __neg__(self) -> "Elem":
        return Elem(self.field, pscale(self.rep, -1))

    def __sub__(self, other: "Elem | Fraction | int") -> "Elem":
        return Elem(self.field, psub(self.rep, self._coerce(other).rep))

    def __rsub__(self, other: "Elem | Fraction | int") -> "Elem":
        return self._coerce(other) - self

    def __mul__(self, other: "Elem | Fraction | int") -> "Elem":
        if not isinstance(other, Elem):
            return Elem(self.field, pscale(self.rep, Fraction(other)))
        return Elem(self.field, pdivmod(pmul(self.rep, other.rep), self.field.modulus)[1])

    __rmul__ = __mul__

    def inverse(self) -> "Elem":
        if not self.rep:
            raise ZeroDivisionError("inverse of zero in the field")
        r0, r1 = self.field.modulus, self.rep
        s0, s1 = poly([]), poly([1])
        while r1:
            q, r = pdivmod(r0, r1)
            r0, r1 = r1, r
            s0, s1 = s1, psub(s0, pmul(q, s1))
        if len(r0) != 1:
            raise ArithmeticError("modulus is not irreducible")
        return Elem(self.field, pdivmod(pscale(s0, 1 / r0[0]), self.field.modulus)[1])

    def __truediv__(self, other: "Elem | Fraction | int") -> "Elem":
        return self * self._coerce(other).inverse()

    def is_zero(self) -> bool:
        return not self.rep

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, (Elem, Fraction, int)):
            return NotImplemented
        return (self - other).is_zero()

    def __hash__(self) -> int:
        return hash(tuple(self.rep))

    def bounds(self) -> tuple[Fraction, Fraction]:
        """Outward bounds at the root from the current bracket (root > 0)."""
        f = self.field
        pos = [c if c > 0 else Fraction(0) for c in self.rep]
        neg = [-c if c < 0 else Fraction(0) for c in self.rep]
        return peval(pos, f.lo) - peval(neg, f.hi), peval(pos, f.hi) - peval(neg, f.lo)

    def sign(self) -> int:
        self.field.sign_calls += 1
        if not self.rep:
            return 0
        while True:
            low, high = self.bounds()
            if low > 0:
                return 1
            if high < 0:
                return -1
            self.field.refine((self.field.hi - self.field.lo) / 2**64)

    def __abs__(self) -> "Elem":
        return -self if self.sign() < 0 else self

    def enclose(self, digits: int) -> tuple[Fraction, Fraction]:
        target = Fraction(1, 10**digits)
        while True:
            low, high = self.bounds()
            if high - low < target:
                return low, high
            self.field.refine((self.field.hi - self.field.lo) / 2**64)

    def decimal(self, digits: int) -> str:
        """The value truncated toward zero at `digits` places, decided exactly."""
        scale = 10**digits
        while True:
            low, high = self.enclose(digits + 5)
            if low >= 0 or high <= 0:
                a, b = int(abs(low) * scale), int(abs(high) * scale)
                if a == b:
                    sign = "-" if high < 0 else ""
                    text = str(a).rjust(digits + 1, "0")
                    return f"{sign}{text[:-digits]}.{text[-digits:]}"
            self.field.refine((self.field.hi - self.field.lo) / 2**64)


# --- integer LLL, exact ---------------------------------------------------------------


def lll(basis: list[list[int]]) -> list[list[int]]:
    """LLL reduction with delta 3/4 and exact rational Gram-Schmidt. Small dimensions."""
    b = [list(row) for row in basis]
    n = len(b)

    def gram_schmidt() -> tuple[list[list[Fraction]], list[Fraction]]:
        star: list[list[Fraction]] = []
        mu = [[Fraction(0)] * n for _ in range(n)]
        norm: list[Fraction] = []
        for i in range(n):
            v = [Fraction(x) for x in b[i]]
            for j in range(i):
                mu[i][j] = sum(Fraction(x) * y for x, y in zip(b[i], star[j])) / norm[j]
                v = [x - mu[i][j] * y for x, y in zip(v, star[j])]
            star.append(v)
            norm.append(sum(x * x for x in v))
        return mu, norm

    mu, norm = gram_schmidt()
    k = 1
    while k < n:
        for j in range(k - 1, -1, -1):
            q = round(mu[k][j])
            if q:
                b[k] = [x - q * y for x, y in zip(b[k], b[j])]
                mu, norm = gram_schmidt()
        if norm[k] >= (Fraction(3, 4) - mu[k][k - 1] ** 2) * norm[k - 1]:
            k += 1
        else:
            b[k], b[k - 1] = b[k - 1], b[k]
            mu, norm = gram_schmidt()
            k = max(k - 1, 1)
    return b


def recognize(field: Field, text: str, guard: int = 4) -> "Elem | None":
    """An element of the field whose value agrees with the decimal `text` to all but its
    last `guard` digits, found by an integer relation among (x, 1, t, ..., t^(d-1)), or
    None when no reduced relation reproduces the decimal."""
    digits = len(text.split(".")[1]) if "." in text else 0
    x = Fraction(text)
    scale = 10 ** max(digits - guard, 1)
    powers = [field.elem([0] * i + [1]) for i in range(field.degree)]
    values = [x] + [sum(e.enclose(digits + 10), Fraction(0)) / 2 for e in powers]
    n = len(values)
    basis = [[1 if i == j else 0 for j in range(n)] + [round(values[i] * scale)] for i in range(n)]
    for row in lll(basis):
        a = row[0]
        if a == 0:
            continue
        cand = field.elem([Fraction(-c, a) for c in row[1:n]])
        low, high = cand.enclose(digits + 5)
        if abs((low + high) / 2 - x) < Fraction(1, scale):
            return cand
    return None
