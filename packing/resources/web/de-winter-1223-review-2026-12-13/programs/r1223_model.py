"""Lane r1223: the input reader and the exact arithmetic every decider shares.

Standard library only. Reads a `main/algebraic/nN.json` input of the de Winter archive
(issue 1223) as data and builds, by this lane's own reading of `PROOF.md` section 1:

- the reduced variables (slots whose `other` entry is null), the fixed values
  `other[slot] / scale` and the stored root `root[k] / scale`;
- each square's frame tangent and local coordinates as polynomials over Q in the reduced
  variables (an ordinary term `[j, d]` is `x_j + d/2`, a centred term `[j, d, s, h]` is
  `s x_j + (d + h L)/2`, key -1 is zero; slot 0 is the side `L`);
- each listed row, walls first, as twice the clearance times the half-angle denominators
  of the distinct frames involved (a same-frame pair row carries no denominator).

It also supplies outward-rounded fixed-point interval arithmetic (`Iv`), sparse
polynomials over Q (`Poly`), arithmetic modulo a defining polynomial (`qa_*`), the frame
geometry of a square over a box (`Frame`, `square_geometry`), and a binary64 matrix
inverse used only as a preconditioner. Nothing here decides a claim.
"""

from __future__ import annotations

import json
from fractions import Fraction
from pathlib import Path

# ---------------------------------------------------------------------------------------
# Fixed-point intervals with outward rounding.

PREC = 640
_ONE = 1 << PREC


def _fl(num: int, den: int) -> int:
    return num // den


def _ce(num: int, den: int) -> int:
    return -((-num) // den)


class Iv:
    """A closed interval [lo, hi] / 2**PREC with integer endpoints; every operation
    rounds outward, so the true value of any expression lies in its interval."""

    __slots__ = ("hi", "lo")

    def __init__(self, lo: int, hi: int) -> None:
        if lo > hi:
            raise ValueError("empty interval")
        self.lo = lo
        self.hi = hi

    @staticmethod
    def of(x: object) -> Iv:
        if isinstance(x, Iv):
            return x
        if isinstance(x, int):
            v = x << PREC
            return Iv(v, v)
        if isinstance(x, Fraction):
            num = x.numerator << PREC
            return Iv(_fl(num, x.denominator), _ce(num, x.denominator))
        if isinstance(x, float):
            return Iv.of(Fraction(x))
        raise TypeError(type(x))

    @staticmethod
    def span(a: Fraction, b: Fraction) -> Iv:
        lo = min(a, b)
        hi = max(a, b)
        return Iv(Iv.of(lo).lo, Iv.of(hi).hi)

    def __add__(self, o: object) -> Iv:
        o = Iv.of(o)
        return Iv(self.lo + o.lo, self.hi + o.hi)

    __radd__ = __add__

    def __neg__(self) -> Iv:
        return Iv(-self.hi, -self.lo)

    def __sub__(self, o: object) -> Iv:
        o = Iv.of(o)
        return Iv(self.lo - o.hi, self.hi - o.lo)

    def __rsub__(self, o: object) -> Iv:
        return Iv.of(o) - self

    def __mul__(self, o: object) -> Iv:
        if isinstance(o, int):
            if o >= 0:
                return Iv(self.lo * o, self.hi * o)
            return Iv(self.hi * o, self.lo * o)
        o = Iv.of(o)
        a, b, c, d = self.lo * o.lo, self.lo * o.hi, self.hi * o.lo, self.hi * o.hi
        return Iv(min(a, b, c, d) >> PREC, -((-max(a, b, c, d)) >> PREC))

    __rmul__ = __mul__

    def __truediv__(self, o: object) -> Iv:
        o = Iv.of(o)
        if o.lo <= 0 <= o.hi:
            raise ZeroDivisionError("interval divisor contains zero")
        lows = []
        highs = []
        for a in (self.lo, self.hi):
            for b in (o.lo, o.hi):
                lows.append(_fl(a << PREC, b))
                highs.append(_ce(a << PREC, b))
        return Iv(min(lows), max(highs))

    def __rtruediv__(self, o: object) -> Iv:
        return Iv.of(o) / self

    def sq(self) -> Iv:
        if self.lo >= 0 or self.hi <= 0:
            return self * self
        m = max(-self.lo, self.hi)
        return Iv(0, -((-(m * m)) >> PREC))

    def abs(self) -> Iv:
        if self.lo >= 0:
            return self
        if self.hi <= 0:
            return -self
        return Iv(0, max(-self.lo, self.hi))

    def pos(self) -> bool:
        return self.lo > 0

    def neg(self) -> bool:
        return self.hi < 0

    def has0(self) -> bool:
        return self.lo <= 0 <= self.hi

    def sign(self) -> int | None:
        if self.lo > 0:
            return 1
        if self.hi < 0:
            return -1
        return None

    def mag(self) -> int:
        """An integer upper bound of |x| * 2**PREC."""
        return max(-self.lo, self.hi)

    def mid(self) -> Fraction:
        return Fraction(self.lo + self.hi, 2 * _ONE)

    def width(self) -> Fraction:
        return Fraction(self.hi - self.lo, _ONE)

    def lo_f(self) -> Fraction:
        return Fraction(self.lo, _ONE)

    def hi_f(self) -> Fraction:
        return Fraction(self.hi, _ONE)

    def __float__(self) -> float:
        return float(self.mid())

    def __repr__(self) -> str:
        return f"Iv[{float(self.lo_f()):.17g}, {float(self.hi_f()):.17g}]"


def iv_max(a: Iv, b: Iv) -> Iv:
    return Iv(max(a.lo, b.lo), max(a.hi, b.hi))


def iv_min(a: Iv, b: Iv) -> Iv:
    return Iv(min(a.lo, b.lo), min(a.hi, b.hi))


def iv_hull(a: Iv, b: Iv) -> Iv:
    return Iv(min(a.lo, b.lo), max(a.hi, b.hi))


def one_ulp() -> Fraction:
    return Fraction(1, _ONE)


# ---------------------------------------------------------------------------------------
# Sparse polynomials over Q. A monomial is a sorted tuple of (variable, exponent).


def _mono_mul(m1: tuple, m2: tuple) -> tuple:
    if not m1:
        return m2
    if not m2:
        return m1
    d = dict(m1)
    for v, e in m2:
        d[v] = d.get(v, 0) + e
    return tuple(sorted(d.items()))


class Poly:
    __slots__ = ("t",)

    def __init__(self, terms: dict | None = None) -> None:
        self.t = {m: c for m, c in (terms or {}).items() if c != 0}

    @staticmethod
    def const(c: object) -> Poly:
        return Poly({(): Fraction(c)})

    @staticmethod
    def var(k: int) -> Poly:
        return Poly({((k, 1),): Fraction(1)})

    def is_zero(self) -> bool:
        return not self.t

    def __add__(self, o: object) -> Poly:
        if not isinstance(o, Poly):
            o = Poly.const(o)
        r = dict(self.t)
        for m, c in o.t.items():
            r[m] = r.get(m, 0) + c
        return Poly(r)

    __radd__ = __add__

    def __neg__(self) -> Poly:
        return Poly({m: -c for m, c in self.t.items()})

    def __sub__(self, o: object) -> Poly:
        if not isinstance(o, Poly):
            o = Poly.const(o)
        return self + (-o)

    def __rsub__(self, o: object) -> Poly:
        return Poly.const(o) - self

    def __mul__(self, o: object) -> Poly:
        if not isinstance(o, Poly):
            c = Fraction(o)
            return Poly({m: v * c for m, v in self.t.items()})
        r: dict = {}
        for m1, c1 in self.t.items():
            for m2, c2 in o.t.items():
                m = _mono_mul(m1, m2)
                r[m] = r.get(m, 0) + c1 * c2
        return Poly(r)

    __rmul__ = __mul__

    def variables(self) -> set:
        return {v for m in self.t for v, _ in m}

    def degree(self) -> int:
        return max((sum(e for _, e in m) for m in self.t), default=0)

    def deriv(self, k: int) -> Poly:
        r: dict = {}
        for m, c in self.t.items():
            d = dict(m)
            e = d.get(k, 0)
            if e == 0:
                continue
            if e == 1:
                del d[k]
            else:
                d[k] = e - 1
            mm = tuple(sorted(d.items()))
            r[mm] = r.get(mm, 0) + c * e
        return Poly(r)

    def eval(self, vals: dict, one: object = None) -> object:
        """Evaluate with `vals[k]` any ring elements supporting + and *; `one` is the unit
        if the polynomial has no variables (defaults to Fraction(1))."""
        total = None
        cache: dict = {}
        for m, c in self.t.items():
            term = None
            for v, e in m:
                key = (v, e)
                if key not in cache:
                    base = vals[v]
                    p = base
                    for _ in range(e - 1):
                        p = p * base
                    cache[key] = p
                term = cache[key] if term is None else term * cache[key]
            if term is None:
                term = c if one is None else one * c
            else:
                term = term * c
            total = term if total is None else total + term
        if total is None:
            return Fraction(0) if one is None else one * 0
        return total

    def eval_iv(self, vals: dict) -> Iv:
        total = Iv(0, 0)
        cache: dict = {}
        for m, c in self.t.items():
            term = None
            for v, e in m:
                key = (v, e)
                if key not in cache:
                    base = vals[v]
                    p = base
                    for _ in range(e - 1):
                        p = p * base
                    cache[key] = p
                term = cache[key] if term is None else term * cache[key]
            if term is None:
                total = total + Iv.of(c)
            else:
                total = total + term * Iv.of(c)
        return total

    def __repr__(self) -> str:
        return f"Poly({len(self.t)} terms)"


class Span:
    """The Q-span of a list of polynomials, in reduced echelon form over monomials, for
    exact membership tests (a polynomial in the span of polynomials that vanish at a point
    vanishes there)."""

    def __init__(self, polys: list[Poly]) -> None:
        self.rows: list[tuple[tuple, dict]] = []  # (pivot monomial, terms)
        self.rank = 0
        self.dependent: list[tuple[int, dict]] = []  # (index, combination over earlier)
        self.independent: list[int] = []
        combos: list[dict] = []  # combination of original polys giving each echelon row
        for idx, p in enumerate(polys):
            r = dict(p.t)
            comb = {idx: Fraction(1)}
            for (piv, row), rc in zip(self.rows, combos, strict=True):
                c = r.get(piv)
                if c:
                    for m, v in row.items():
                        nv = r.get(m, 0) - c * v
                        if nv:
                            r[m] = nv
                        else:
                            r.pop(m, None)
                    for k, v in rc.items():
                        nv = comb.get(k, 0) - c * v
                        if nv:
                            comb[k] = nv
                        else:
                            comb.pop(k, None)
            if not r:
                self.dependent.append((idx, comb))
                continue
            piv = max(r)
            cp = r[piv]
            row = {m: v / cp for m, v in r.items()}
            comb = {k: v / cp for k, v in comb.items()}
            # back-substitute into existing rows to keep reduced form
            for k2 in range(len(self.rows)):
                piv2, row2 = self.rows[k2]
                c2 = row2.get(piv)
                if c2:
                    for m, v in row.items():
                        nv = row2.get(m, 0) - c2 * v
                        if nv:
                            row2[m] = nv
                        else:
                            row2.pop(m, None)
                    rc2 = combos[k2]
                    for k, v in comb.items():
                        nv = rc2.get(k, 0) - c2 * v
                        if nv:
                            rc2[k] = nv
                        else:
                            rc2.pop(k, None)
            self.rows.append((piv, row))
            combos.append(comb)
            self.independent.append(idx)
        self.rank = len(self.rows)

    def contains(self, p: Poly) -> bool:
        r = dict(p.t)
        for piv, row in self.rows:
            c = r.get(piv)
            if c:
                for m, v in row.items():
                    nv = r.get(m, 0) - c * v
                    if nv:
                        r[m] = nv
                    else:
                        r.pop(m, None)
        return not r


# ---------------------------------------------------------------------------------------
# Arithmetic in Q[L]/(p): elements are coefficient lists of length deg p.


def qa_reduce(a: list, p: list) -> list:
    """Reduce a coefficient list (low degree first) modulo p (low degree first)."""
    a = list(a)
    d = len(p) - 1
    lead = Fraction(p[-1])
    while len(a) > d:
        c = a.pop()
        if c:
            f = c / lead
            for k in range(d):
                a[len(a) - d + k] -= f * p[k]
    while len(a) < d:
        a.append(Fraction(0))
    return a


def qa_mul(a: list, b: list, p: list) -> list:
    r = [Fraction(0)] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        if x:
            for j, y in enumerate(b):
                if y:
                    r[i + j] += x * y
    return qa_reduce(r, p)


class QA:
    """An element of Q[L]/(p)."""

    __slots__ = ("c", "p")

    def __init__(self, c: list, p: list) -> None:
        self.p = p
        self.c = qa_reduce([Fraction(x) for x in c], p)

    def __add__(self, o: object) -> QA:
        if not isinstance(o, QA):
            o = QA([Fraction(o)], self.p)
        return QA([x + y for x, y in zip(self.c, o.c, strict=True)], self.p)

    __radd__ = __add__

    def __neg__(self) -> QA:
        return QA([-x for x in self.c], self.p)

    def __sub__(self, o: object) -> QA:
        if not isinstance(o, QA):
            o = QA([Fraction(o)], self.p)
        return self + (-o)

    def __mul__(self, o: object) -> QA:
        if not isinstance(o, QA):
            f = Fraction(o)
            return QA([x * f for x in self.c], self.p)
        return QA(qa_mul(self.c, o.c, self.p), self.p)

    __rmul__ = __mul__

    def is_zero(self) -> bool:
        return not any(self.c)

    def eval_iv(self, alpha: Iv) -> Iv:
        acc = Iv(0, 0)
        for c in reversed(self.c):
            acc = acc * alpha + Iv.of(c)
        return acc


def upoly_eval(coeffs: list, x: Fraction) -> Fraction:
    acc = Fraction(0)
    for c in reversed(coeffs):
        acc = acc * x + c
    return acc


# ---------------------------------------------------------------------------------------
# The input model.


class Model:
    def __init__(self, source: str | Path | dict) -> None:
        d = source if isinstance(source, dict) else json.loads(Path(source).read_text())
        self.d = d
        self.n = d["n"]
        self.frames = d["frames"]
        self.terms = d["terms"]
        self.walls = d["walls"]
        self.pairs = d["pairs"]
        self.scale = d["scale"]
        self.stationary = bool(d.get("stationary"))
        self.centred = bool(d.get("centered"))
        self.pivot = d.get("pivot") or 0
        other = d["other"]
        self.red = [s for s, x in enumerate(other) if x is None]
        self.var = {s: k for k, s in enumerate(self.red)}
        self.fixed = {s: Fraction(x, self.scale) for s, x in enumerate(other) if x is not None}
        self.root = [Fraction(r, self.scale) for r in d["root"]]
        if len(self.terms) != 2 * self.n or len(self.frames) != self.n:
            raise ValueError("terms or frames of the wrong length")
        if 0 not in self.var:
            raise ValueError("the side is not a reduced variable")

    # polynomials in the reduced variables
    def slot_poly(self, slot: int) -> Poly:
        if slot < 0:
            return Poly()
        if slot in self.var:
            return Poly.var(self.var[slot])
        return Poly.const(self.fixed[slot])

    def L_poly(self) -> Poly:
        return self.slot_poly(0)

    def t_poly(self, i: int) -> Poly:
        f = self.frames[i]
        return Poly() if f == 0 else self.slot_poly(f)

    def local_polys(self, i: int) -> tuple[Poly, Poly]:
        out = []
        for term in self.terms[2 * i : 2 * i + 2]:
            if self.centred:
                j, dd, s, h = term
                out.append(self.slot_poly(j) * s + Fraction(dd, 2) + self.L_poly() * Fraction(h, 2))
            else:
                j, dd = term
                out.append(self.slot_poly(j) + Fraction(dd, 2))
        return out[0], out[1]

    def origin_poly(self) -> Poly:
        if self.centred:
            return (self.L_poly() + self.pivot) * Fraction(1, 2)
        return Poly()

    def frame_hat(self, i: int) -> tuple[Poly, Poly, Poly, Poly, Poly]:
        """(D, u1, u2, v1, v2) with u = (u1, u2)/D, v = (v1, v2)/D, D = 1 + t^2."""
        t = self.t_poly(i)
        t2 = t * t
        D = t2 + 1
        u1 = 1 - t2
        u2 = t * 2
        return D, u1, u2, -u2, u1

    def centre_D(self, i: int) -> tuple[Poly, Poly]:
        """D times the world centre of square i, as two polynomials."""
        D, u1, u2, v1, v2 = self.frame_hat(i)
        a, b = self.local_polys(i)
        o = self.origin_poly()
        return D * o + a * u1 + b * v1, D * o + a * u2 + b * v2

    def same_frame(self, i: int, j: int) -> bool:
        return self.frames[i] == self.frames[j]

    def pair_parts(self, a: int, k: int, b: int) -> tuple[Poly, Poly, Poly, Poly]:
        """For axis k of square a and square b in a different frame: (P, DD, C, Sn) with
        P = D_a D_b e.(c_b - c_a), DD = D_a D_b, C = D_a D_b cos(th_b - th_a) and
        Sn = D_a D_b sin(th_b - th_a)."""
        Da, ua1, ua2, va1, va2 = self.frame_hat(a)
        Db, ub1, ub2, vb1, vb2 = self.frame_hat(b)
        aa, ba = self.local_polys(a)
        ab, bb = self.local_polys(b)
        e1, e2 = (ua1, ua2) if k == 0 else (va1, va2)
        P = ab * (e1 * ub1 + e2 * ub2) + bb * (e1 * vb1 + e2 * vb2) - Da * Db * (aa if k == 0 else ba)
        C = ua1 * ub1 + ua2 * ub2
        Sn = va1 * ub1 + va2 * ub2
        return P, Da * Db, C, Sn

    def pair_gap_poly(self, a: int, k: int, b: int, w: int, sc: int, ss: int) -> Poly:
        """Twice the clearance along axis k of a, side w, with |cos| = sc cos and
        |sin| = ss sin, times D_a D_b (no factor for a same-frame pair)."""
        if self.same_frame(a, b):
            la = self.local_polys(a)[k]
            lb = self.local_polys(b)[k]
            return (lb - la) * (2 * w) - 1 - sc
        P, DD, C, Sn = self.pair_parts(a, k, b)
        return P * (2 * w) - DD - C * sc - Sn * ss

    def wall_gap_poly(self, i: int, axis: int, side: int, sc: int, ss: int) -> Poly:
        """Twice the wall clearance times D: 2 dist D - sc (1 - t^2) - ss 2t."""
        D, u1, u2, v1, v2 = self.frame_hat(i)
        cx, cy = self.centre_D(i)
        c = cx if axis == 0 else cy
        dist = c if side == 0 else self.L_poly() * D - c
        t = self.t_poly(i)
        return dist * 2 - (1 - t * t) * sc - t * (2 * ss)

    def row_polys(self) -> list[tuple[str, tuple, Poly]]:
        rows = []
        for i, axis, side, sg in self.walls:
            rows.append(("wall", (i, axis, side, sg), self.wall_gap_poly(i, axis, side, 1, sg)))
        for i, j, k, w, a_s, b_s in self.pairs:
            rows.append(("pair", (i, j, k, w, a_s, b_s), self.pair_gap_poly(i, k, j, w, a_s, b_s)))
        return rows


# ---------------------------------------------------------------------------------------
# Frame geometry over a box: each square's tangent, axes and centre as intervals, with the
# exact rational value where the frame is fixed.


class Frame:
    """The axes of a frame: exact (Fractions) where the tangent is rational, else
    intervals. `key` identifies the frame variable (or the rational tangent)."""

    __slots__ = ("exact", "key", "t", "u", "v")

    def __init__(self, key: object, t: Fraction | Iv) -> None:
        self.key = key
        self.t = t
        if isinstance(t, Fraction):
            D = 1 + t * t
            self.u = ((1 - t * t) / D, 2 * t / D)
            self.exact = True
        else:
            D = t.sq() + 1
            self.u = ((1 - t.sq()) / D, (t * 2) / D)
            self.exact = False
        self.v = (-self.u[1], self.u[0])


def frame_dots(fa: Frame, fb: Frame) -> tuple[object, object]:
    """(cos, sin) of th_b - th_a: cos = u_a.u_b, sin = v_a.u_b. Exact (Fraction) when the
    two frames are the same variable or both rational; else intervals."""
    if fa.key == fb.key:
        return Fraction(1), Fraction(0)
    if fa.exact and fb.exact:
        cos = fa.u[0] * fb.u[0] + fa.u[1] * fb.u[1]
        sin = fa.v[0] * fb.u[0] + fa.v[1] * fb.u[1]
        return cos, sin
    ua = tuple(Iv.of(x) for x in fa.u)
    va = tuple(Iv.of(x) for x in fa.v)
    ub = tuple(Iv.of(x) for x in fb.u)
    return ua[0] * ub[0] + ua[1] * ub[1], va[0] * ub[0] + va[1] * ub[1]


def axis_dot(fa: Frame, ka: int, fb: Frame, kb: int) -> object:
    """(axis ka of frame a) . (axis kb of frame b), axes u (0) and v (1)."""
    cos, sin = frame_dots(fa, fb)
    # u_a.u_b = cos, u_a.v_b = -sin, v_a.u_b = sin, v_a.v_b = cos
    if ka == kb:
        return cos
    if ka == 0:
        return -sin
    return sin


def is_exact(x: object) -> bool:
    return isinstance(x, (Fraction, int))


def to_iv(x: object) -> Iv:
    return Iv.of(x)


def sgn_exact_or_iv(x: object) -> int | None:
    if is_exact(x):
        return (x > 0) - (x < 0)
    return x.sign()


class Geometry:
    """Interval values of every square at a point known to lie in a box."""

    def __init__(self, model: Model, red_iv: list[Iv]) -> None:
        self.model = model
        self.red_iv = red_iv
        self.L = red_iv[model.var[0]]
        self.frames: list[Frame] = []
        self.centre: list[tuple[Iv, Iv]] = []
        self.local: list[tuple[Iv, Iv]] = []
        o = self.slot_iv_poly(model.origin_poly())
        world = Frame(("rat", Fraction(0)), Fraction(0))
        self.world = world
        for i in range(model.n):
            f = model.frames[i]
            if f == 0:
                fr = world
            elif f in model.var:
                fr = Frame(("var", f), red_iv[model.var[f]])
            else:
                t = model.fixed[f]
                fr = Frame(("rat", t), t)
            self.frames.append(fr)
            a, b = model.local_polys(i)
            ai = a.eval_iv(self._vals())
            bi = b.eval_iv(self._vals())
            self.local.append((ai, bi))
            u = tuple(Iv.of(x) for x in fr.u)
            v = tuple(Iv.of(x) for x in fr.v)
            self.centre.append((o + ai * u[0] + bi * v[0], o + ai * u[1] + bi * v[1]))

    def _vals(self) -> dict:
        return dict(enumerate(self.red_iv))

    def slot_iv_poly(self, p: Poly) -> Iv:
        return p.eval_iv(self._vals())

    def axis_world(self, i: int, k: int) -> tuple[object, object]:
        fr = self.frames[i]
        return fr.u if k == 0 else fr.v

    def corner(self, i: int, kap: tuple[Fraction, Fraction]) -> tuple[Iv, Iv]:
        fr = self.frames[i]
        c = self.centre[i]
        u = tuple(Iv.of(x) for x in fr.u)
        v = tuple(Iv.of(x) for x in fr.v)
        return (
            c[0] + u[0] * Iv.of(kap[0]) + v[0] * Iv.of(kap[1]),
            c[1] + u[1] * Iv.of(kap[0]) + v[1] * Iv.of(kap[1]),
        )


# ---------------------------------------------------------------------------------------
# A binary64 matrix inverse (a preconditioner only; nothing depends on its accuracy).


def float_inverse(a: list[list[float]]) -> list[list[float]]:
    n = len(a)
    m = [list(row) + [1.0 if i == j else 0.0 for j in range(n)] for i, row in enumerate(a)]
    for col in range(n):
        piv = max(range(col, n), key=lambda r: abs(m[r][col]))
        if m[piv][col] == 0.0:
            raise ZeroDivisionError("singular matrix")
        m[col], m[piv] = m[piv], m[col]
        pr = m[col]
        inv = 1.0 / pr[col]
        for k in range(col, 2 * n):
            pr[k] *= inv
        for r in range(n):
            if r != col:
                row = m[r]
                f = row[col]
                if f != 0.0:
                    for k in range(col, 2 * n):
                        row[k] -= f * pr[k]
    return [row[n:] for row in m]


def load(path: str | Path) -> Model:
    return Model(path)
