"""Lane r1385: the contact system of a house witness, rebuilt from the witness alone.

Variables: the side L; the centre (x, y) of every square; a direction (c, s) for every
angle class but the axis-aligned one, whose direction is the constant (1, 0). Squares of
one class share their direction (the pattern's shared angles).

Rows, each a polynomial of degree at most two over Q that vanishes at an exact contact:

- wall rows: x - (c + s)/2, L - x - (c + s)/2, and the same in y;
- pair rows, owned by the square a whose edge normal n separates the pair:
  same class:      n.(p_b - p_a) - 1;
  different class: n.(p_b - p_a) + (sigma n.u_b + tau n.v_b)/2 - 1/2, the corner
  (sigma, tau) of b being the one nearest a's edge in the witness;
- circle rows: c^2 + s^2 - 1 for each class direction;
- pin rows: z - (the witness's value), for the variables the contacts leave free.

Which pairs and walls are contacts is read from the witness's own separations: the
separations below the threshold `contact_tol`, chosen by `spectrum_threshold` in the
widest logarithmic gap of the witness's spectrum of small separations.
"""

from __future__ import annotations

import math
from fractions import Fraction as F

import r1385_witness as W

HALF = F(1, 2)


# ---- sparse polynomials over Q: {tuple of variable indices (sorted): Fraction} ----
def padd(p, q, k=F(1)):
    out = dict(p)
    for m, v in q.items():
        nv = out.get(m, 0) + k * v
        if nv:
            out[m] = nv
        else:
            out.pop(m, None)
    return out


def pmul(p, q):
    out = {}
    for m1, v1 in p.items():
        for m2, v2 in q.items():
            m = tuple(sorted(m1 + m2))
            nv = out.get(m, 0) + v1 * v2
            if nv:
                out[m] = nv
            else:
                out.pop(m, None)
    return out


def pscale(p, k):
    return {m: v * k for m, v in p.items()} if k else {}


def const(k):
    return {(): F(k)} if k else {}


def var(i):
    return {(i,): F(1)}


def pdiff(p, i):
    out = {}
    for m, v in p.items():
        k = m.count(i)
        if k:
            lst = list(m)
            lst.remove(i)
            t = tuple(lst)
            out[t] = out.get(t, 0) + v * k
    return {m: v for m, v in out.items() if v}


def peval(p, vals, mul=lambda a, b: a * b):
    total = 0
    for m, v in p.items():
        t = v
        for i in m:
            t = mul(t, vals[i])
        total = total + t
    return total


class Model:
    """Variables and row builders for one witness."""

    def __init__(self, wit, angle_tol):
        self.wit = wit
        self.sq = wit["squares"]
        self.n = len(self.sq)
        self.cls, self.axis, self.apart, self.joined = W.angle_classes(self.sq, angle_tol)
        self.nclass = max(self.cls) + 1
        # Each square's basis is turned by quarter turns to the one nearest its class's
        # direction, so that normal indices mean the same for every member of a class
        # (a member a hair below the axis direction normalizes near (0, 1) otherwise).
        first = {}
        for i, k in enumerate(self.cls):
            first.setdefault(k, (self.sq[i][3], self.sq[i][4]))
        if self.axis:
            first[0] = (F(1), F(0))
        turned = []
        for i, (ident, x, y, c, s) in enumerate(self.sq):
            dc, ds = first[self.cls[i]]
            best = max(((c, s), (-s, c), (-c, -s), (s, -c)), key=lambda b: b[0] * dc + b[1] * ds)
            turned.append((ident, x, y, best[0], best[1]))
        self.sq = turned
        self._first = first
        self.first_var_class = 1 if self.axis else 0
        self.nvar = 1 + 2 * self.n + 2 * (self.nclass - self.first_var_class)
        self.names = ["L"]
        for (ident, *_rest) in self.sq:
            self.names += [f"x{ident}", f"y{ident}"]
        for k in range(self.first_var_class, self.nclass):
            self.names += [f"c{k}", f"s{k}"]
        # witness point: class direction from the class's first member
        self.z0 = [wit["side"]]
        for (_i, x, y, _c, _s) in self.sq:
            self.z0 += [x, y]
        self.class_dir = dict(self._first)
        for k in range(self.first_var_class, self.nclass):
            self.z0 += list(self.class_dir[k])

    def xv(self, i):
        return 1 + 2 * i

    def yv(self, i):
        return 2 + 2 * i

    def cv(self, k):
        return 1 + 2 * self.n + 2 * (k - self.first_var_class)

    def dirpoly(self, i):
        k = self.cls[i]
        if self.axis and k == 0:
            return const(1), const(0)
        return var(self.cv(k)), var(self.cv(k) + 1)

    def normal(self, i, m):
        c, s = self.dirpoly(i)
        return ((c, s), (pscale(s, -1), c), (pscale(c, -1), pscale(s, -1)), (s, pscale(c, -1)))[m]

    def wall_row(self, i, j):
        c, s = self.dirpoly(i)
        h = pscale(padd(c, s), HALF)
        coord = var(self.xv(i)) if j < 2 else var(self.yv(i))
        if j in (0, 2):
            return padd(coord, h, F(-1))
        return padd(padd(var(0), coord, F(-1)), h, F(-1))

    def pair_row(self, a, b, m, sigma, tau):
        nx, ny = self.normal(a, m)
        dx = padd(var(self.xv(b)), var(self.xv(a)), F(-1))
        dy = padd(var(self.yv(b)), var(self.yv(a)), F(-1))
        row = padd(pmul(nx, dx), pmul(ny, dy))
        if self.cls[a] == self.cls[b]:
            return padd(row, const(-1))
        cb, sb = self.dirpoly(b)
        nu = padd(pmul(nx, cb), pmul(ny, sb))
        nv = padd(pmul(ny, cb), pmul(nx, sb), F(-1))
        row = padd(row, nu, F(sigma, 2))
        row = padd(row, nv, F(tau, 2))
        return padd(row, const(-HALF))

    def circle_row(self, k):
        c, s = var(self.cv(k)), var(self.cv(k) + 1)
        return padd(padd(pmul(c, c), pmul(s, s)), const(-1))

    def pin_row(self, v):
        return padd(var(v), const(-self.z0[v]))


def measure(model):
    """Every wall clearance and near-pair separation of the witness, exactly.

    Returns (walls, pairs): walls as (clearance, i, j); pairs as
    (gap, a, b, m, sigma, tau, second) with a the owner of the best axis and `second`
    the best separation over the axes not parallel or perpendicular to it (None for a
    pair of one class, whose axes are all parallel or perpendicular).
    """
    sq, side, cls = model.sq, model.wit["side"], model.cls
    walls = []
    for i, s in enumerate(sq):
        for j, cl in enumerate(W.wall_clearances(s, side)):
            walls.append((cl, i, j))
    pairs = []
    for i, j in W.near_pairs(sq):
        seps = sorted(W.separations(sq[i], sq[j]), key=lambda t: t[0], reverse=True)
        gap, owner, m = seps[0]
        a, b = (i, j) if owner == 0 else (j, i)
        nx, ny = W.normals(sq[a][3], sq[a][4])[m]
        cb, sb = sq[b][3], sq[b][4]
        nu, nv = nx * cb + ny * sb, -nx * sb + ny * cb
        sigma = -1 if nu > 0 else 1
        tau = -1 if nv > 0 else 1
        if cls[i] == cls[j]:
            second = None
            # the perpendicular axis: a corner-to-corner touch would make it small too
            perp = max(t[0] for t in seps if t[1] == owner and t[2] % 2 != m % 2)
            second = perp
        else:
            second = max(t[0] for t in seps if t[1] != owner)
        pairs.append((gap, a, b, m, sigma, tau, second, nu == 0 or nv == 0))
    return walls, pairs


def spectrum_threshold(values, ceiling=F(1, 10**6)):
    """The contact threshold of a witness, read from its spectrum of small separations.

    `values` are the non-negative separations and clearances; zeros are contacts. The
    positive values below `ceiling` are sorted, and their median is the witness's
    padding level (contacts are the majority of the small separations). The threshold
    is the geometric middle of the widest ratio between neighbours of which the lower
    is at or above the median, the upper neighbour being allowed to be the least value
    at or above the ceiling. With fewer than two positive values below the ceiling the
    threshold is ceiling**2.
    Returns (threshold as Fraction, low neighbour, high neighbour).
    """
    small = sorted(v for v in values if 0 < v < ceiling)
    above = sorted(v for v in values if v >= ceiling)
    if len(small) < 2:
        return ceiling * ceiling, None, None
    pos = small + above[:1]
    logs = [math.log10(v.numerator) - math.log10(v.denominator) for v in pos]
    start = (len(small) - 1) // 2
    best, at = -1.0, None
    for k in range(start, len(pos) - 1):
        if logs[k + 1] - logs[k] > best:
            best, at = logs[k + 1] - logs[k], k
    if at is None:
        return ceiling * ceiling, None, None
    mid = (logs[at] + logs[at + 1]) / 2
    return F(10) ** math.floor(mid), pos[at], pos[at + 1]
