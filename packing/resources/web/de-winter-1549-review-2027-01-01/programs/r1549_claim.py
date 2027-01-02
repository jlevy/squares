"""An evaluator of what one tile claims from a de Winter table of shifted selectors (issue 1549).

Everything below the loader is r1537_claim.py, the evaluator written from the definition
for the stage 4 reviews of issues 1526 and 1537, unchanged: a selector is
q(v) = X v1 + h v2 + f(v) with f odd, zero on both axes, given at the 14 vectors
(+-8,1), (+-4,1), (+-2,1), (+-1,1), (+-1,2), (+-1,4), (+-1,8) and linear between
neighbouring directions; a closed unit square T claims q when, for every vector v,
q(v) lies in the shadow of T, that is |q(v) - c.v| <= (|v.n1| + |v.n2|) / 2 with c the
centre and n1, n2 the unit normals of T. That is the definition of PROOF.md, Step 2, of
the source's s58_proof, which the table of issue 1549 uses.

New here is `load`, which reads the text format of the source's tables with a parser of
its own: K U nh ns W; nh heights and ns + 1 piece ends in units of 1/U; the number of
rows; a height index, a piece index, a weight in units of 1/W and 14 shift values in
units of 1/128 for every row, at (8,1), (4,1), (2,1), (1,1), (1,2), (1,4), (1,8) and
then (-8,1), ..., (-1,8); and n with the threshold's numerator and denominator. Each row
is kept as it is written: a height, one piece [a, b], a shift and a weight. An optional
second argument replaces the side, for controls.

The evaluator shares no code and no formula table with the source's verify.cpp: the
eight images are made by applying each symmetry of the board to the tile (centre and
normals), the shift is evaluated by locating v among 16 rays with cross products, and
the claimed interval on a row is the intersection of the conditions at the 18
directions (two axes, 14 vectors, the two normals of the image), each solved for X from
the inequality above. Its author had read the source's PROOF.md and verify.cpp.

Two evaluators are provided:

* `claim_exact`: rational arithmetic at a tile whose angle has rational sine and
  cosine (given by s = tan(angle / 2)), so the result is the exact claimed weight.
* `claim_float`: the same in binary64 with numpy, for scans and searches.

`brute_inside` tests the 18-direction reduction: it checks the defining inequality
at many more directions for a given X.

This module decides nothing about coverage over the whole domain: it evaluates the
claim at points.
"""

from __future__ import annotations

from fractions import Fraction
from typing import NamedTuple

import numpy as np

RAYS = ((8, 1), (4, 1), (2, 1), (1, 1), (1, 2), (1, 4), (1, 8))

# The eight symmetries of the board [0, L]^2 as p -> A p + b L, A = ((a11, a12), (a21, a22)).
D4 = (
    ((1, 0, 0, 1), (0, 0)),
    ((-1, 0, 0, 1), (1, 0)),
    ((1, 0, 0, -1), (0, 1)),
    ((-1, 0, 0, -1), (1, 1)),
    ((0, 1, 1, 0), (0, 0)),
    ((0, -1, 1, 0), (1, 0)),
    ((0, 1, -1, 0), (0, 1)),
    ((0, -1, -1, 0), (1, 1)),
)


class Table(NamedTuple):
    n: int
    side: Fraction
    theta: Fraction
    rows: list  # (h, a, b, fpos tuple of 7 Fractions, fneg tuple of 7 Fractions, w, zero)


def load(path: str, side=None) -> Table:
    with open(path, "rb") as fh:
        tokens = fh.read().decode("ascii").split()
    for tok in tokens:
        if not (tok[1:] if tok[:1] == "-" else tok).isdigit():
            raise ValueError("not an integer: %r" % tok)
    vals = [int(tok) for tok in tokens]
    k, u, nh, ns, wd = vals[:5]
    pos = 5
    heights = vals[pos : pos + nh]
    pos += nh
    ends = vals[pos : pos + ns + 1]
    pos += ns + 1
    nrows = vals[pos]
    pos += 1
    rows = []
    for _ in range(nrows):
        line, piece, weight = vals[pos : pos + 3]
        f = vals[pos + 3 : pos + 17]
        pos += 17
        if len(f) != 14 or not (0 <= line < nh and 0 <= piece < ns):
            raise ValueError("bad row")
        fpos = tuple(Fraction(x, 128) for x in f[:7])
        fneg = tuple(Fraction(x, 128) for x in f[7:])
        rows.append(
            (
                Fraction(heights[line], u),
                Fraction(ends[piece], u),
                Fraction(ends[piece + 1], u),
                fpos,
                fneg,
                Fraction(weight, wd),
                not (any(fpos) or any(fneg)),
            )
        )
    n, tn, td = vals[pos : pos + 3]
    if pos + 3 != len(vals):
        raise ValueError("trailing numbers")
    return Table(n, Fraction(k) if side is None else Fraction(side), Fraction(tn, td), rows)


def ray_list(fpos, fneg):
    """The 17 rays of the upper half plane in angular order, with the shift on each."""
    out = [((1, 0), 0)]
    out += [(RAYS[k], fpos[k]) for k in range(7)]
    out.append(((0, 1), 0))
    out += [((-RAYS[k][0], RAYS[k][1]), fneg[k]) for k in range(6, -1, -1)]
    out.append(((-1, 0), 0))
    return out


def shift(fpos, fneg, vx, vy):
    """f(v) for any vector v: odd, linear between neighbouring rays."""
    if vy < 0 or (vy == 0 and vx < 0):
        return -shift(fpos, fneg, -vx, -vy)
    rl = ray_list(fpos, fneg)
    for (p, fp), (q, fq) in zip(rl, rl[1:]):
        c1 = p[0] * vy - p[1] * vx  # cross(p, v) >= 0: v is counter-clockwise of p
        c2 = vx * q[1] - vy * q[0]  # cross(v, q) >= 0: v is clockwise of q
        if c1 >= 0 and c2 >= 0:
            det = p[0] * q[1] - p[1] * q[0]
            return (c2 * fp + c1 * fq) / det if isinstance(c1, float) else Fraction(1, det) * (c2 * fp + c1 * fq)
    raise AssertionError("vector not located")


def tile(x, y, s):
    """Centre and unit normals of the tile with centre (x, y) and s = tan(angle / 2)."""
    den = 1 + s * s
    cs, sn = (1 - s * s) / den, 2 * s / den
    return (x, y), (cs, sn), (-sn, cs)


def image(g, side, c, n1, n2):
    (a11, a12, a21, a22), (bx, by) = g
    cc = (a11 * c[0] + a12 * c[1] + bx * side, a21 * c[0] + a22 * c[1] + by * side)
    m1 = (a11 * n1[0] + a12 * n1[1], a21 * n1[0] + a22 * n1[1])
    m2 = (a11 * n2[0] + a12 * n2[1], a21 * n2[0] + a22 * n2[1])
    return cc, m1, m2


def half_shadow(v, m1, m2):
    return (abs(v[0] * m1[0] + v[1] * m1[1]) + abs(v[0] * m2[0] + v[1] * m2[1])) / 2


def interval(row, cc, m1, m2):
    """The X with (X, h, f) claimed by the tile (cc, m1, m2): (lo, hi) or None."""
    h, _a, _b, fpos, fneg, _w, zero = row
    d = h - cc[1]
    dirs = [m1, m2]
    if not zero:
        dirs += [(1, 0), (0, 1)]
        dirs += [(p[0], p[1]) for p in RAYS] + [(-p[0], p[1]) for p in RAYS]
    lo = hi = None
    for v in dirs:
        hw = half_shadow(v, m1, m2)
        f = 0 if zero else shift(fpos, fneg, v[0], v[1])
        rest = d * v[1] + f
        if v[0] == 0:
            if abs(rest) > hw:
                return None
            continue
        e1 = (-hw - rest) / v[0]
        e2 = (hw - rest) / v[0]
        if e1 > e2:
            e1, e2 = e2, e1
        lo = e1 if lo is None or e1 > lo else lo
        hi = e2 if hi is None or e2 < hi else hi
    if lo is None or hi is None or lo > hi:
        return None
    return cc[0] + lo, cc[0] + hi


def claim_exact(tab: Table, x, y, s, detail=False):
    """The exact weight claimed by the tile (x, y, s) from the table and its 8 images."""
    c, n1, n2 = tile(Fraction(x), Fraction(y), Fraction(s))
    reach = Fraction(3, 4)  # more than half a diagonal; rows further away claim nothing
    total = Fraction(0)
    parts = []
    for gi, g in enumerate(D4):
        cc, m1, m2 = image(g, tab.side, c, n1, n2)
        for ri, row in enumerate(tab.rows):
            h, a, b, _fp, _fn, w, zero = row
            if abs(h - cc[1]) > reach or b < cc[0] - reach or a > cc[0] + reach:
                continue
            iv = interval(row, cc, m1, m2)
            if iv is None:
                continue
            length = min(iv[1], b) - max(iv[0], a)
            if length > 0:
                total += w * length
                if detail:
                    parts.append((gi, ri, length, w * length))
    return (total, parts) if detail else total


def brute_inside(row, cc, m1, m2, xx, grid=64):
    """Whether (xx, h, f) satisfies the defining inequality at 8 * grid directions."""
    h, _a, _b, fpos, fneg, _w, _zero = row
    d = h - cc[1]
    for i in range(-grid, grid + 1):
        for v in ((i, grid), (grid, i), (-grid, i), (i, -grid)):
            q = (xx - cc[0]) * v[0] + d * v[1] + shift(fpos, fneg, v[0], v[1])
            if abs(q) > half_shadow(v, m1, m2):
                return False
    return True


# ---------------------------------------------------------------- binary64, vectorized


class FloatTable(NamedTuple):
    side: float
    h: np.ndarray
    a: np.ndarray
    b: np.ndarray
    w: np.ndarray
    zero: np.ndarray
    fval: np.ndarray  # (rows, 17): the shift on the 17 rays of the upper half plane
    rayv: np.ndarray  # (17, 2)


def to_float(tab: Table) -> FloatTable:
    rl0 = ray_list((0,) * 7, (0,) * 7)
    rayv = np.array([p for p, _ in rl0], dtype=float)
    fval = np.array([[float(f) for _, f in ray_list(r[3], r[4])] for r in tab.rows])
    return FloatTable(
        float(tab.side),
        np.array([float(r[0]) for r in tab.rows]),
        np.array([float(r[1]) for r in tab.rows]),
        np.array([float(r[2]) for r in tab.rows]),
        np.array([float(r[5]) for r in tab.rows]),
        np.array([r[6] for r in tab.rows]),
        fval,
        rayv,
    )


def _shift_float(ft: FloatTable, vx: float, vy: float) -> np.ndarray:
    sign = 1.0
    if vy < 0 or (vy == 0 and vx < 0):
        vx, vy, sign = -vx, -vy, -1.0
    for k in range(16):
        p, q = ft.rayv[k], ft.rayv[k + 1]
        c1 = p[0] * vy - p[1] * vx
        c2 = vx * q[1] - vy * q[0]
        if c1 >= 0 and c2 >= 0:
            det = p[0] * q[1] - p[1] * q[0]
            return sign * (c2 * ft.fval[:, k] + c1 * ft.fval[:, k + 1]) / det
    raise AssertionError("vector not located")


def claim_float(ft: FloatTable, x: float, y: float, t: float) -> float:
    """The claimed weight in binary64 of the tile with centre (x, y) and slope t."""
    r = float(np.hypot(1.0, t))
    c, n1, n2 = (x, y), (1.0 / r, t / r), (-t / r, 1.0 / r)
    total = 0.0
    for g in D4:
        cc, m1, m2 = image(g, ft.side, c, n1, n2)
        d = ft.h - cc[1]
        near = (np.abs(d) < 0.75) & (ft.b > cc[0] - 0.75) & (ft.a < cc[0] + 0.75)
        if not near.any():
            continue
        lo = np.full(ft.h.shape, -np.inf)
        hi = np.full(ft.h.shape, np.inf)
        ok = near.copy()
        dirs = [(m1, False), (m2, False), ((1.0, 0.0), True), ((0.0, 1.0), True)]
        dirs += [((float(p[0]), float(p[1])), True) for p in RAYS]
        dirs += [((-float(p[0]), float(p[1])), True) for p in RAYS]
        for v, shifted_only in dirs:
            hw = half_shadow(v, m1, m2)
            f = _shift_float(ft, v[0], v[1])
            rest = d * v[1] + f
            use = ~ft.zero if shifted_only else np.ones(ft.h.shape, dtype=bool)
            if v[0] == 0:
                ok &= ~(use & (np.abs(rest) > hw))
                continue
            e1 = (-hw - rest) / v[0]
            e2 = (hw - rest) / v[0]
            e1, e2 = np.minimum(e1, e2), np.maximum(e1, e2)
            lo = np.where(use, np.maximum(lo, e1), lo)
            hi = np.where(use, np.minimum(hi, e2), hi)
        length = np.minimum(cc[0] + hi, ft.b) - np.maximum(cc[0] + lo, ft.a)
        length = np.where(ok, np.maximum(length, 0.0), 0.0)
        total += float(np.dot(length, ft.w))
    return total
