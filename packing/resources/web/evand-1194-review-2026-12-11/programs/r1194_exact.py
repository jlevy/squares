"""Lane r1194: exact algebra and exact square-packing geometry over a number field.

Clean-room: written from the mathematics in plan.md, before any program of the source
was opened. Standard library only; no float enters any verdict.

Polynomials are ascending coefficient lists. A field element is a tuple of n Fractions,
the reduced residue modulo the monic integer polynomial f, so tuple equality is identity
in K = Q[t]/f.
"""

from __future__ import annotations

from fractions import Fraction
from math import gcd, isqrt, lcm

LADDER = (64, 128, 256, 512, 1024, 2048, 4096, 8192)


class Undecided(Exception):
    """A sign the ladder could not decide: the run is UNDECIDED, never a pass."""


# ---------------------------------------------------------------- polynomials over Q


def ptrim(a):
    a = list(a)
    while a and a[-1] == 0:
        a.pop()
    return a


def padd(a, b):
    m = max(len(a), len(b))
    return ptrim(
        [(a[i] if i < len(a) else 0) + (b[i] if i < len(b) else 0) for i in range(m)]
    )


def pscale(a, c):
    return ptrim([c * x for x in a])


def psub(a, b):
    return padd(a, pscale(b, -1))


def pmul(a, b):
    if not a or not b:
        return []
    out = [Fraction(0)] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        if x:
            for j, y in enumerate(b):
                out[i + j] += x * y
    return ptrim(out)


def pdivmod(a, b):
    a = [Fraction(x) for x in ptrim(a)]
    b = [Fraction(x) for x in ptrim(b)]
    if not b:
        raise ZeroDivisionError
    q = [Fraction(0)] * max(1, len(a) - len(b) + 1)
    while len(a) >= len(b):
        c = a[-1] / b[-1]
        k = len(a) - len(b)
        q[k] = c
        for i, y in enumerate(b):
            a[i + k] -= c * y
        a = ptrim(a)
    return ptrim(q), a


def pgcd(a, b):
    a, b = ptrim(a), ptrim(b)
    while b:
        a, b = b, pdivmod(a, b)[1]
    if a:
        a = pscale(a, 1 / Fraction(a[-1]))
    return a


def pderiv(a):
    return ptrim([i * a[i] for i in range(1, len(a))])


def peval(a, x):
    r = Fraction(0)
    for c in reversed(a):
        r = r * x + c
    return r


def sgn(v):
    return (v > 0) - (v < 0)


def sturm_chain(a):
    """Sturm chain of a squarefree polynomial; raises if it is not squarefree."""
    a = [Fraction(x) for x in ptrim(a)]
    d = pderiv(a)
    if len(pgcd(a, d)) != 1:
        raise ValueError("polynomial is not squarefree")
    chain = [a, d]
    while len(chain[-1]) > 1:
        r = pdivmod(chain[-2], chain[-1])[1]
        if not r:
            break
        chain.append(pscale(r, -1))
    return chain


def _variations(signs):
    s = [x for x in signs if x != 0]
    return sum(1 for i in range(1, len(s)) if s[i] != s[i - 1])


def sturm_at(chain, x):
    return _variations([sgn(peval(g, x)) for g in chain])


def sturm_at_inf(chain, positive):
    sg = []
    for g in chain:
        s = sgn(g[-1])
        if not positive and (len(g) - 1) % 2 == 1:
            s = -s
        sg.append(s)
    return _variations(sg)


def count_roots(chain, lo, hi):
    """Number of real roots in (lo, hi]; the endpoints must not be roots."""
    if peval(chain[0], lo) == 0 or peval(chain[0], hi) == 0:
        raise ValueError("an endpoint is a root")
    return sturm_at(chain, lo) - sturm_at(chain, hi)


def count_real_roots(chain):
    return sturm_at_inf(chain, False) - sturm_at_inf(chain, True)


def isolate_real_roots(a):
    """Disjoint rational intervals (lo, hi), each with one root, with a strict sign change."""
    chain = sturm_chain(a)
    a = chain[0]
    bound = 1 + max(abs(c / a[-1]) for c in a[:-1])
    bound = Fraction(int(bound) + 1)
    out = []
    stack = [(-bound, bound)]
    while stack:
        lo, hi = stack.pop()
        k = count_roots(chain, lo, hi)
        if k == 0:
            continue
        if k == 1:
            out.append((lo, hi))
            continue
        mid = (lo + hi) / 2
        while peval(a, mid) == 0:
            mid = (lo + mid) / 2 + (hi - lo) / 1024
        stack.append((lo, mid))
        stack.append((mid, hi))
    out.sort()
    return out


def resultant(a, b):
    """Resultant of two polynomials over Q, by the Euclidean algorithm."""
    a = [Fraction(x) for x in ptrim(a)]
    b = [Fraction(x) for x in ptrim(b)]
    res = Fraction(1)
    while True:
        if not b:
            return Fraction(0) if len(a) > 1 else res
        da, db = len(a) - 1, len(b) - 1
        if db == 0:
            return res * b[0] ** da
        r = pdivmod(a, b)[1]
        dr = len(r) - 1
        if not r:
            return Fraction(0)
        if (da * db) % 2:
            res = -res
        res *= b[-1] ** (da - dr)
        a, b = b, r


def discriminant(a):
    n = len(ptrim(a)) - 1
    r = resultant(a, pderiv(a))
    s = -1 if (n * (n - 1) // 2) % 2 else 1
    return s * r / Fraction(a[-1])


def is_square_rational(q):
    q = Fraction(q)
    if q < 0:
        return False
    a, b = q.numerator, q.denominator
    return isqrt(a) ** 2 == a and isqrt(b) ** 2 == b


# ---------------------------------------------------------------- polynomials mod p


def _mtrim(a):
    while a and a[-1] == 0:
        a.pop()
    return a


def mrem(a, b, p):
    a = _mtrim([x % p for x in a])
    inv = pow(b[-1], -1, p)
    db = len(b) - 1
    while len(a) - 1 >= db and a:
        c = a[-1] * inv % p
        k = len(a) - 1 - db
        for i in range(db + 1):
            a[i + k] = (a[i + k] - c * b[i]) % p
        _mtrim(a)
    return a


def mmulmod(a, b, f, p):
    if not a or not b:
        return []
    out = [0] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        if x:
            for j, y in enumerate(b):
                out[i + j] = (out[i + j] + x * y) % p
    return mrem(out, f, p)


def mgcd(a, b, p):
    a, b = _mtrim([x % p for x in a]), _mtrim([x % p for x in b])
    while b:
        a, b = b, mrem(a, b, p)
    if a:
        inv = pow(a[-1], -1, p)
        a = [x * inv % p for x in a]
    return a


def mpowx(e, f, p):
    """x^e modulo f over F_p."""
    result, base = [1], mrem([0, 1], f, p)
    while e:
        if e & 1:
            result = mmulmod(result, base, f, p)
        base = mmulmod(base, base, f, p)
        e >>= 1
    return result


def mdivexact(a, b, p):
    a = [x % p for x in a]
    inv = pow(b[-1], -1, p)
    db = len(b) - 1
    q = [0] * (len(a) - db)
    for k in range(len(a) - 1 - db, -1, -1):
        c = a[k + db] * inv % p
        q[k] = c
        for i in range(db + 1):
            a[i + k] = (a[i + k] - c * b[i]) % p
    if any(a):
        raise ValueError("not an exact division")
    return _mtrim(q)


def factor_degrees_mod(f_int, p):
    """Sorted factor degrees of f modulo p, or None if p divides the leading
    coefficient or f is not squarefree modulo p."""
    f = _mtrim([c % p for c in f_int])
    if len(f) != len(f_int):
        return None
    d = _mtrim([(i * f[i]) % p for i in range(1, len(f))])
    if not d or len(mgcd(f, d, p)) != 1:
        return None
    degs = []
    g = f[:]
    h = mrem([0, 1], g, p)
    k = 0
    while len(g) - 1 > 0:
        k += 1
        if 2 * k > len(g) - 1:
            degs.append(len(g) - 1)
            break
        # h <- h^p mod g
        res, base, e = [1], h, p
        while e:
            if e & 1:
                res = mmulmod(res, base, g, p)
            base = mmulmod(base, base, g, p)
            e >>= 1
        h = res
        w = _mtrim([(h[i] if i < len(h) else 0) % p for i in range(max(len(h), 2))])
        w = w + [0] * (2 - len(w))
        w[1] = (w[1] - 1) % p
        c = mgcd(g, _mtrim(w), p) if _mtrim(w[:]) else g[:]
        dc = len(c) - 1
        if dc > 0:
            degs.extend([k] * (dc // k))
            g = mdivexact(g, c, p)
            h = mrem(h, g, p) if len(g) > 1 else []
    return sorted(degs)


def primes_upto(n):
    sieve = bytearray([1]) * (n + 1)
    sieve[0:2] = b"\x00\x00"
    for i in range(2, isqrt(n) + 1):
        if sieve[i]:
            sieve[i * i :: i] = bytearray(len(sieve[i * i :: i]))
    return [i for i in range(n + 1) if sieve[i]]


def subset_sums(degs):
    s = {0}
    for d in degs:
        s |= {x + d for x in s}
    return s


def irreducible_by_patterns(f_int, bound=200):
    """Irreducibility over Q of a monic integer polynomial from factor degrees mod primes.

    Returns (decided, record). decided is True only when the patterns leave no proper
    factor degree. A reducible polynomial can never be reported irreducible: a factor of
    degree k over Q gives a subset of every pattern summing to k."""
    n = len(f_int) - 1
    if f_int[-1] != 1:
        raise ValueError("monic integer polynomial expected")
    possible = set(range(1, n))
    used = []
    for p in primes_upto(bound):
        degs = factor_degrees_mod(f_int, p)
        if degs is None:
            continue
        new = possible & subset_sums(degs)
        if new != possible:
            possible = new
            used.append({"p": p, "degrees": degs})
        if not possible:
            return True, {"primes": used, "remaining_factor_degrees": []}
    return False, {"primes": used, "remaining_factor_degrees": sorted(possible)}


def frobenius_types(f_int, bound):
    counts = {}
    first = {}
    for p in primes_upto(bound):
        degs = factor_degrees_mod(f_int, p)
        if degs is None:
            continue
        key = tuple(degs)
        counts[key] = counts.get(key, 0) + 1
        first.setdefault(key, p)
    return counts, first


# ---------------------------------------------------------------- the number field


class NumberField:
    def __init__(self, f_int):
        if f_int[-1] != 1 or any(int(c) != c for c in f_int):
            raise ValueError("monic integer polynomial expected")
        self.f_int = [int(c) for c in f_int]
        self.n = len(f_int) - 1
        self.f = [Fraction(c) for c in f_int]
        self.zero = tuple([Fraction(0)] * self.n)
        self.one = self.rat(1)
        self.t = self.elem([0, 1])
        self.half = self.rat(Fraction(1, 2))

    def rat(self, q):
        return tuple([Fraction(q)] + [Fraction(0)] * (self.n - 1))

    def elem(self, coeffs):
        r = pdivmod([Fraction(c) for c in coeffs], self.f)[1]
        return tuple(r + [Fraction(0)] * (self.n - len(r)))

    @staticmethod
    def add(a, b):
        return tuple(x + y for x, y in zip(a, b))

    @staticmethod
    def sub(a, b):
        return tuple(x - y for x, y in zip(a, b))

    @staticmethod
    def neg(a):
        return tuple(-x for x in a)

    @staticmethod
    def scale(a, q):
        return tuple(x * q for x in a)

    def mul(self, a, b):
        return self.elem(pmul(ptrim(a), ptrim(b)))

    def inv(self, a):
        """Inverse by the extended Euclidean algorithm; needs gcd(a, f) = 1."""
        r0, r1 = self.f[:], ptrim(a)
        s0, s1 = [], [Fraction(1)]
        if not r1:
            raise ZeroDivisionError
        while r1:
            q, r = pdivmod(r0, r1)
            r0, r1 = r1, r
            s0, s1 = s1, psub(s0, pmul(q, s1))
        if len(r0) != 1:
            raise ZeroDivisionError("element is a zero divisor modulo f")
        out = self.elem(pscale(s0, 1 / r0[0]))
        if self.mul(out, a) != self.one:
            raise AssertionError("inverse failed")
        return out

    def charpoly(self, a):
        """Characteristic polynomial of multiplication by a (monic, ascending), by the
        Faddeev-LeVerrier recurrence on the exact n x n matrix."""
        n = self.n
        cols = []
        for k in range(n):
            basis = tuple(Fraction(1) if i == k else Fraction(0) for i in range(n))
            cols.append(self.mul(a, basis))
        mat = [[cols[j][i] for j in range(n)] for i in range(n)]

        def mm(x, y):
            return [
                [sum(x[i][k] * y[k][j] for k in range(n)) for j in range(n)]
                for i in range(n)
            ]

        coeffs = [Fraction(1)]
        m = [[Fraction(0)] * n for _ in range(n)]
        for k in range(1, n + 1):
            for i in range(n):
                m[i][i] += coeffs[-1]
            m = mm(mat, m)
            c = -sum(m[i][i] for i in range(n)) / k
            coeffs.append(c)
        return list(reversed(coeffs))

    def power_rank(self, a):
        """Rank over Q of 1, a, ..., a^(n-1): the degree of the minimal polynomial of a
        when f is irreducible."""
        rows = []
        cur = self.one
        for _ in range(self.n):
            rows.append(list(cur))
            cur = self.mul(cur, a)
        return rank_q(rows)


def rank_q(rows):
    rows = [r[:] for r in rows]
    rank = 0
    ncol = len(rows[0]) if rows else 0
    for col in range(ncol):
        piv = next((i for i in range(rank, len(rows)) if rows[i][col] != 0), None)
        if piv is None:
            continue
        rows[rank], rows[piv] = rows[piv], rows[rank]
        pr = rows[rank]
        for i in range(rank + 1, len(rows)):
            if rows[i][col] != 0:
                c = rows[i][col] / pr[col]
                rows[i] = [x - c * y for x, y in zip(rows[i], pr)]
        rank += 1
    return rank


# ---------------------------------------------------------------- a real embedding


class Embedding:
    """The real root of f in (lo, hi): signs and enclosures of field elements."""

    def __init__(self, nf, lo, hi):
        self.nf = nf
        lo, hi = Fraction(lo), Fraction(hi)
        chain = sturm_chain(nf.f)
        if count_roots(chain, lo, hi) != 1:
            raise ValueError("the interval does not hold exactly one root of f")
        slo, shi = sgn(peval(nf.f, lo)), sgn(peval(nf.f, hi))
        if slo * shi != -1:
            raise ValueError("no strict sign change on the interval")
        self.lo, self.hi, self.slo = lo, hi, slo
        self._levels = {}
        self.sign_calls = 0
        self.deepest = 0

    def _refine(self, prec):
        target = Fraction(1, 2**prec)
        lo, hi = self.lo, self.hi
        while hi - lo > target:
            mid = (lo + hi) / 2
            s = sgn(peval(self.nf.f, mid))
            if s == 0:
                # an exact rational root: cannot happen for irreducible f of degree > 1
                raise ValueError("f has a rational root")
            if s == self.slo:
                lo = mid
            else:
                hi = mid
        self.lo, self.hi = lo, hi

    def level(self, prec):
        """Integer bounds (L_k, U_k) with L_k <= t^k * 2^prec <= U_k, k < n."""
        if prec not in self._levels:
            self._refine(prec + 8)
            one = 1 << prec
            a = (self.lo.numerator * one) // self.lo.denominator
            b = -((-self.hi.numerator * one) // self.hi.denominator)
            lows, highs = [one], [one]
            el, eh = Fraction(1), Fraction(1)
            tl, th = Fraction(a, one), Fraction(b, one)
            for _ in range(1, self.nf.n):
                cands = [el * tl, el * th, eh * tl, eh * th]
                el, eh = min(cands), max(cands)
                lows.append((el.numerator * one) // el.denominator)
                highs.append(-((-eh.numerator * one) // eh.denominator))
            self._levels[prec] = (lows, highs)
        return self._levels[prec]

    @staticmethod
    def _ints(e):
        den = 1
        for c in e:
            den = lcm(den, c.denominator)
        return den, [c.numerator * (den // c.denominator) for c in e]

    def _bounds(self, ints, prec):
        lows, highs = self.level(prec)
        lo = hi = 0
        for c, a, b in zip(ints, lows, highs):
            if c > 0:
                lo += c * a
                hi += c * b
            elif c < 0:
                lo += c * b
                hi += c * a
        return lo, hi

    def sign(self, e):
        self.sign_calls += 1
        if not any(e):
            return 0
        _, ints = self._ints(e)
        for prec in LADDER:
            lo, hi = self._bounds(ints, prec)
            if lo > 0:
                self.deepest = max(self.deepest, prec)
                return 1
            if hi < 0:
                self.deepest = max(self.deepest, prec)
                return -1
        raise Undecided("sign not decided at 2^-%d" % LADDER[-1])

    def enclosure(self, e, prec=256):
        den, ints = self._ints(e)
        lo, hi = self._bounds(ints, prec)
        return Fraction(lo, den << prec), Fraction(hi, den << prec)

    def abs(self, e):
        s = self.sign(e)
        return (e if s >= 0 else self.nf.neg(e)), s


# ---------------------------------------------------------------- exact geometry

CORNERS = ((1, 1), (-1, 1), (-1, -1), (1, -1))  # (sa, sb): corner = c + (sa e1 + sb e2)/2
WALLS = ("L", "R", "B", "T")


class Geometry:
    """n unit squares with centres and half-angle tangents in K, in the box [0, side]^2,
    at one real embedding. Everything is decided by signs in K."""

    def __init__(self, nf, emb, squares, side):
        self.nf, self.emb = nf, emb
        self.squares = squares  # list of (x, y, u)
        self.side = side
        self.n = len(squares)
        self._classes()
        self._project()

    def _classes(self):
        nf, emb = self.nf, self.emb
        self.us = []
        self.cls = []
        for _, _, u in self.squares:
            if u not in self.us:
                self.us.append(u)
            self.cls.append(self.us.index(u))
        self.frames = []
        for u in self.us:
            u2 = nf.mul(u, u)
            den = nf.add(nf.one, u2)
            if emb.sign(den) <= 0:
                raise ValueError("1 + u^2 is not positive")
            inv = nf.inv(den)
            cos = nf.mul(nf.sub(nf.one, u2), inv)
            sin = nf.mul(nf.scale(u, 2), inv)
            if nf.add(nf.mul(cos, cos), nf.mul(sin, sin)) != nf.one:
                raise AssertionError("cos^2 + sin^2 != 1")
            self.frames.append(((cos, sin), (nf.neg(sin), cos)))
        k = len(self.us)

        def dot(v, w):
            return nf.add(nf.mul(v[0], w[0]), nf.mul(v[1], w[1]))

        # dots[a][b][i][j] = e_i of class a . e_j of class b
        self.dots = [
            [
                [[dot(self.frames[a][i], self.frames[b][j]) for j in range(2)] for i in range(2)]
                for b in range(k)
            ]
            for a in range(k)
        ]
        # half[a][b][j] = half-width of a class-a square along axis e_j of class b
        self.half = [
            [
                [
                    nf.scale(
                        nf.add(emb.abs(self.dots[a][b][0][j])[0], emb.abs(self.dots[a][b][1][j])[0]),
                        Fraction(1, 2),
                    )
                    for j in range(2)
                ]
                for b in range(k)
            ]
            for a in range(k)
        ]
        # corner offsets of class a projected on axis e_j of class b
        self.coff = [
            [
                [
                    [
                        nf.scale(
                            nf.add(
                                nf.scale(self.dots[a][b][0][j], sa), nf.scale(self.dots[a][b][1][j], sb)
                            ),
                            Fraction(1, 2),
                        )
                        for j in range(2)
                    ]
                    for (sa, sb) in CORNERS
                ]
                for b in range(k)
            ]
            for a in range(k)
        ]
        # axis-aligned extents: the frame of "class" (1, 0), (0, 1)
        self.axis_half = []
        self.axis_off = []
        for a in range(k):
            (c, s), (ms, c2) = self.frames[a]
            hx = nf.scale(nf.add(emb.abs(c)[0], emb.abs(ms)[0]), Fraction(1, 2))
            hy = nf.scale(nf.add(emb.abs(s)[0], emb.abs(c2)[0]), Fraction(1, 2))
            self.axis_half.append((hx, hy))
            self.axis_off.append(
                [
                    (
                        nf.scale(nf.add(nf.scale(c, sa), nf.scale(ms, sb)), Fraction(1, 2)),
                        nf.scale(nf.add(nf.scale(s, sa), nf.scale(c2, sb)), Fraction(1, 2)),
                    )
                    for (sa, sb) in CORNERS
                ]
            )

    def _project(self):
        nf = self.nf
        # proj[i][b][j] = c_i . e_j of class b
        self.proj = []
        for x, y, _ in self.squares:
            row = []
            for b in range(len(self.us)):
                (c, s), (ms, c2) = self.frames[b]
                row.append(
                    (nf.add(nf.mul(x, c), nf.mul(y, s)), nf.add(nf.mul(x, ms), nf.mul(y, c2)))
                )
            self.proj.append(row)

    # ---- walls
    def walls(self):
        nf, emb = self.nf, self.emb
        touching, strict, failing = [], 0, []
        corner_inc = []
        for i, (x, y, _) in enumerate(self.squares):
            a = self.cls[i]
            hx, hy = self.axis_half[a]
            slacks = {
                "L": nf.sub(x, hx),
                "R": nf.sub(nf.sub(self.side, x), hx),
                "B": nf.sub(y, hy),
                "T": nf.sub(nf.sub(self.side, y), hy),
            }
            for w in WALLS:
                s = emb.sign(slacks[w])
                if s == 0:
                    touching.append((i, w))
                elif s > 0:
                    strict += 1
                else:
                    failing.append((i, w))
            for k in range(4):
                ox, oy = self.axis_off[a][k]
                px, py = nf.add(x, ox), nf.add(y, oy)
                if px == nf.zero:
                    corner_inc.append((i, k, "L"))
                if px == self.side:
                    corner_inc.append((i, k, "R"))
                if py == nf.zero:
                    corner_inc.append((i, k, "B"))
                if py == self.side:
                    corner_inc.append((i, k, "T"))
        return {"touching": touching, "strict": strict, "failing": failing, "corner_incidences": corner_inc}

    # ---- pairs
    def pair_status(self, i, j):
        """('strict' | 'touching' | 'overlap', list of (axis class, axis index, sign of g))."""
        nf, emb = self.nf, self.emb
        a, b = self.cls[i], self.cls[j]
        axes = [(a, 0), (a, 1)]
        if b != a:
            axes += [(b, 0), (b, 1)]
        best = -1
        detail = []
        for c, k in axes:
            d = nf.sub(self.proj[j][c][k], self.proj[i][c][k])
            ad, _ = emb.abs(d)
            g = nf.sub(ad, nf.add(self.half[a][c][k], self.half[b][c][k]))
            s = emb.sign(g)
            detail.append((c, k, s))
            if s > best:
                best = s
            if s > 0:
                break
        return ("strict", "touching", "overlap")[1 - best] if best >= 0 else "overlap", detail

    def corner_frame(self, i, k, j):
        """Corner k of square i in the frame of square j: (a, b) in K."""
        nf = self.nf
        ci, cj = self.cls[i], self.cls[j]
        out = []
        for w in range(2):
            d = nf.sub(self.proj[i][cj][w], self.proj[j][cj][w])
            out.append(nf.add(d, self.coff[ci][cj][k][w]))
        return out

    def incidences(self, i, j):
        """Corner-on-side incidences of the ordered pair (i, j): corner k of i on side s of
        j, with s in 0..3 for the sides whose outward normals are +e1, +e2, -e1, -e2.
        Also reports a corner strictly inside j."""
        nf, emb = self.nf, self.emb
        half = nf.half
        inc, inside = [], []
        for k in range(4):
            ab = self.corner_frame(i, k, j)
            ex = []
            for w in range(2):
                av, s = emb.abs(ab[w])
                ex.append((emb.sign(nf.sub(av, half)), s))
            (da, sa), (db, sb) = ex
            if da < 0 and db < 0:
                inside.append((i, k, j))
            if da == 0 and db <= 0:
                inc.append((i, k, j, 0 if sa > 0 else 2))
            if db == 0 and da <= 0:
                inc.append((i, k, j, 1 if sb > 0 else 3))
        return inc, inside

    def decide(self, with_incidences=True):
        walls = self.walls()
        strict, touching, overlap = 0, [], []
        inc, inside = [], []
        for i in range(self.n):
            for j in range(i + 1, self.n):
                st, _ = self.pair_status(i, j)
                if st == "strict":
                    strict += 1
                elif st == "touching":
                    touching.append((i, j))
                else:
                    overlap.append((i, j))
                if with_incidences and st != "strict":
                    for p, q in ((i, j), (j, i)):
                        a, b = self.incidences(p, q)
                        inc += a
                        inside += b
        valid = not walls["failing"] and not overlap
        return {
            "valid": valid,
            "walls": walls,
            "pairs": {"strict": strict, "touching": touching, "overlap": overlap},
            "incidences": inc,
            "corners_strictly_inside": inside,
        }


def quarter_turn_permutation(nf, geo):
    """The permutation induced by (x, y) -> (S - y, x), exactly in K, or the reason there
    is none."""
    index = {}
    for i, (x, y, _) in enumerate(geo.squares):
        if (x, y) in index:
            return None, {"reason": "two squares share a centre", "squares": [index[(x, y)], i]}
        index[(x, y)] = i
    sigma = []
    for i, (x, y, _) in enumerate(geo.squares):
        img = (nf.sub(geo.side, y), x)
        j = index.get(img)
        if j is None:
            return None, {"reason": "image centre is no centre", "square": i}
        fi, fj = geo.frames[geo.cls[i]], geo.frames[geo.cls[j]]
        cands = [fi[0], fi[1], (nf.neg(fi[0][0]), nf.neg(fi[0][1])), (nf.neg(fi[1][0]), nf.neg(fi[1][1]))]
        if fj[0] not in cands:
            return None, {"reason": "image orientation differs", "square": i, "image": j}
        sigma.append(j)
    if sorted(sigma) != list(range(geo.n)):
        return None, {"reason": "not a bijection"}
    seen, cycles = set(), []
    for i in range(geo.n):
        if i in seen:
            continue
        c, j = [], i
        while j not in seen:
            seen.add(j)
            c.append(j)
            j = sigma[j]
        cycles.append(c)
    lengths = {}
    for c in cycles:
        lengths[len(c)] = lengths.get(len(c), 0) + 1
    fixed = [c[0] for c in cycles if len(c) == 1]
    two = nf.rat(2)
    fixed_ok = all(
        nf.mul(two, geo.squares[i][0]) == geo.side and nf.mul(two, geo.squares[i][1]) == geo.side
        for i in fixed
    )
    return sigma, {"cycle_lengths": lengths, "fixed": fixed, "fixed_at_centre": fixed_ok, "cycles": cycles}


# ---------------------------------------------------------------- loading the subject


def frac_list(v):
    return [Fraction(s) for s in v]


def load_subject(doc):
    """(nf, squares, side, meta) from the parsed JSON of the subject. Refuses what it
    does not understand."""
    f = [int(c) for c in doc["field"]["f"]]
    nf = NumberField(f)
    side = nf.elem(frac_list(doc["S"]["in_K"]))
    squares = []
    for i, sq in enumerate(doc["squares"]):
        if sq.get("m", 0) != 0:
            raise ValueError("square %d has m = %r, whose meaning this lane does not know" % (i, sq["m"]))
        if set(sq) - {"x", "y", "m", "u"}:
            raise ValueError("square %d has unknown keys" % i)
        squares.append((nf.elem(frac_list(sq["x"])), nf.elem(frac_list(sq["y"])), nf.elem(frac_list(sq["u"]))))
    if doc["n"] != len(squares):
        raise ValueError("n does not match the number of squares")
    t_iv = tuple(Fraction(s) for s in doc["field"]["t_interval"])
    s_iv = tuple(Fraction(s) for s in doc["S"]["interval"])
    p = [int(c) for c in doc["S"]["poly"]]
    return nf, squares, side, {"t_interval": t_iv, "S_interval": s_iv, "p": p}


def decimal_trunc(lo, hi, digits):
    """The common truncation of lo and hi to `digits` decimals, or None if they differ."""
    scale = 10**digits

    def tr(q):
        v = abs(q.numerator) * scale // q.denominator
        return ("-" if q < 0 else "") + "%d.%0*d" % (v // scale, digits, v % scale)

    a, b = tr(lo), tr(hi)
    return a if a == b and sgn(lo) == sgn(hi) else None


def sci(q, digits=6):
    """A decimal scientific string of a rational, truncated toward zero (for reports)."""
    q = Fraction(q)
    if q == 0:
        return "0"
    s = "-" if q < 0 else ""
    q = abs(q)
    e = 0
    while q >= 10:
        q /= 10
        e += 1
    while q < 1:
        q *= 10
        e -= 1
    m = q.numerator * 10**digits // q.denominator
    return "%s%d.%0*de%+d" % (s, m // 10**digits, digits, m % 10**digits, e)


__all__ = [n for n in dir() if not n.startswith("_")]
_ = gcd
