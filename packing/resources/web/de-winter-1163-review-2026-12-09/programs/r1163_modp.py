"""Clean-room arithmetic in F_p[x] for the review of issue 1163 (lane r1163).

Distinct-degree factorisation by the Frobenius matrix, on numpy int64, with its own
Euclidean gcd.  Nothing here comes from the source's programs, from sqpack or from FLINT.
Polynomials are numpy int64 arrays, ascending, entries in [0, p).  Products of ring elements
and Frobenius images are formed in float64 through BLAS; with p < 2**20 and degree < 2**12
every partial sum is an integer below 2**52, so those products are exact.
"""

from __future__ import annotations

import numpy as np

I64 = np.int64
F64 = np.float64


def trim(a: np.ndarray) -> np.ndarray:
    nz = np.nonzero(a)[0]
    return a[: nz[-1] + 1] if len(nz) else a[:0]


def reduce_ints(coeffs: list[int], p: int) -> np.ndarray:
    return trim(np.array([int(c % p) for c in coeffs], dtype=I64))


def monic(a: np.ndarray, p: int) -> np.ndarray:
    return a * pow(int(a[-1]), -1, p) % p


def polyrem(a: np.ndarray, b: np.ndarray, p: int) -> np.ndarray:
    """a mod b, b monic or not, both trimmed."""
    a = a.copy()
    db = len(b) - 1
    inv = pow(int(b[-1]), -1, p)
    bl = b[:-1]
    k = len(a) - 1
    while k >= db:
        c = int(a[k])
        if c:
            q = c * inv % p
            a[k - db : k] = (a[k - db : k] - q * bl) % p
        k -= 1
    return trim(a[:db])


def polygcd(a: np.ndarray, b: np.ndarray, p: int) -> np.ndarray:
    a, b = trim(a % p), trim(b % p)
    while len(b):
        a, b = b, polyrem(a, b, p)
    return monic(a, p) if len(a) else a


def polydiv_exact(a: np.ndarray, b: np.ndarray, p: int) -> np.ndarray:
    """Quotient of a by b; raises if the remainder is not zero."""
    a = a.copy()
    db = len(b) - 1
    inv = pow(int(b[-1]), -1, p)
    q = np.zeros(len(a) - db, dtype=I64)
    for k in range(len(a) - 1, db - 1, -1):
        c = int(a[k])
        if c:
            t = c * inv % p
            q[k - db] = t
            a[k - db : k + 1] = (a[k - db : k + 1] - t * b) % p
    if np.any(a):
        raise ArithmeticError("inexact division")
    return trim(q)


def derivative(a: np.ndarray, p: int) -> np.ndarray:
    return trim(a[1:] * np.arange(1, len(a), dtype=I64) % p)


class Ring:
    """F_p[x]/(f) for monic f of degree d, with a precomputed reduction table."""

    def __init__(self, f: np.ndarray, p: int) -> None:
        assert p < 2**20 and len(f) - 1 < 2**12
        self.p, self.f, self.d = p, f, len(f) - 1
        d = self.d
        red = np.zeros((max(d - 1, 1), d), dtype=I64)  # row k: x^(d+k) mod f
        row = (-f[:d]) % p
        for k in range(d - 1):
            red[k] = row
            top = int(row[-1])
            nxt = np.zeros(d, dtype=I64)
            nxt[1:] = row[:-1]
            row = (nxt - top * f[:d]) % p
        self.red = red.astype(F64)

    def fit(self, a: np.ndarray) -> np.ndarray:
        out = np.zeros(self.d, dtype=I64)
        out[: len(a)] = a
        return out

    def mul(self, a: np.ndarray, b: np.ndarray) -> np.ndarray:
        d, p = self.d, self.p
        c = np.convolve(a.astype(F64), b.astype(F64)) % p
        if len(c) <= d:
            return self.fit(c.astype(I64))
        return ((c[:d] + c[d:] @ self.red[: len(c) - d]) % p).astype(I64)

    def x_to_p(self) -> np.ndarray:
        d, p = self.d, self.p
        r = self.fit(np.array([1], dtype=I64))
        for bit in bin(p)[2:]:
            r = self.mul(r, r)
            if bit == "1":
                top = int(r[-1])
                s = np.zeros(d, dtype=I64)
                s[1:] = r[:-1]
                r = (s - top * self.f[:d]) % p
        return r

    def frobenius_matrix(self) -> np.ndarray:
        """Row j is x^(j p) mod f, so h^p = h @ Q."""
        d = self.d
        q = np.zeros((d, d), dtype=F64)
        xp = self.x_to_p()
        row = self.fit(np.array([1], dtype=I64))
        for j in range(d):
            q[j] = row
            row = self.mul(row, xp)
        return q


def ddf(coeffs: list[int], p: int, block: int = 24) -> dict:
    """Degrees of the irreducible factors of the integer polynomial modulo p.

    Returns {"status": ...}: "lc" if p divides the leading coefficient, "nonsquarefree"
    if gcd(f, f') != 1, else "ok" with the sorted list of factor degrees.
    """
    if coeffs[-1] % p == 0:
        return {"p": p, "status": "lc"}
    f = monic(reduce_ints(coeffs, p), p)
    d = len(f) - 1
    if len(polygcd(f, derivative(f, p), p)) != 1:
        return {"p": p, "status": "nonsquarefree"}
    ring = Ring(f, p)
    q = ring.frobenius_matrix()
    x = ring.fit(np.array([0, 1], dtype=I64))
    one = ring.fit(np.array([1], dtype=I64))
    degs: list[int] = []
    rest = f
    h = x.copy()
    i = 0
    while 2 * (i + 1) <= len(rest) - 1:
        hs = []
        prod = one
        while len(hs) < block and 2 * (i + 1) <= len(rest) - 1:
            i += 1
            h = (h.astype(F64) @ q % p).astype(I64)
            hs.append((i, h))
            prod = ring.mul(prod, (h - x) % p)
        g = polygcd(rest, trim(prod), p)
        if len(g) > 1:
            rest = polydiv_exact(rest, g, p)
            for j, hj in hs:
                if len(g) == 1:
                    break
                gj = polygcd(g, polyrem(trim((hj - x) % p), g, p), p)
                if len(gj) > 1:
                    assert (len(gj) - 1) % j == 0
                    degs += [j] * ((len(gj) - 1) // j)
                    g = polydiv_exact(g, gj, p)
            assert len(g) == 1
    if len(rest) > 1:
        degs.append(len(rest) - 1)
    assert sum(degs) == d
    return {"p": p, "status": "ok", "degrees": sorted(degs)}


def is_prime(n: int) -> bool:
    if n < 2:
        return False
    i = 2
    while i * i <= n:
        if n % i == 0:
            return False
        i += 1
    return True


def subset_sums(degs: list[int]) -> int:
    s = 1
    for k in degs:
        s |= s << k
    return s


def galois_summary(d: int, results: list[dict]) -> dict:
    """Apply the three stop conditions of the frozen plan to results in prime order."""
    inter = (1 << (d + 1)) - 1
    irreducible_at = odd_at = cycle_at = None
    cycle_len = None
    used = 0
    for r in results:
        if r["status"] != "ok":
            continue
        used += 1
        degs = r["degrees"]
        inter &= subset_sums(degs)
        if irreducible_at is None and inter == (1 | (1 << d)):
            irreducible_at = r["p"]
        if odd_at is None and (d - len(degs)) % 2 == 1:
            odd_at = r["p"]
        if cycle_at is None:
            for k in degs:
                if 2 * k > d and k <= d - 3 and is_prime(k):
                    cycle_at, cycle_len = r["p"], k
        if irreducible_at and odd_at and cycle_at:
            break
    surviving = [k for k in range(1, d) if inter >> k & 1]
    return {
        "degree": d,
        "primes_used_until_stop": used,
        "irreducible_decided_at_prime": irreducible_at,
        "surviving_proper_subset_sums": surviving[:20],
        "odd_permutation_at_prime": odd_at,
        "prime_cycle_at_prime": cycle_at,
        "prime_cycle_length": cycle_len,
        "irreducible": irreducible_at is not None,
        "symmetric_group": bool(irreducible_at and odd_at and cycle_at),
    }
