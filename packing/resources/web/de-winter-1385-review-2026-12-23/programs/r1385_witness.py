"""Lane r1385: read a house witness of main and measure its contacts exactly.

A witness (`packing/witnesses/known-best/n-NNN.yaml`, Witness/v2, representation
center-basis, rational scalars) gives each unit square by its centre and a unit basis
vector. This module reads it into Fractions, normalizes each basis vector by quarter
turns to the first quadrant (c > 0, s >= 0), groups the squares into angle classes, and
measures every wall clearance and every pair separation exactly.

It decides nothing about the source; it reads only files of main.
"""

from __future__ import annotations

import math
from fractions import Fraction as F

HALF = F(1, 2)


def read_witness(path):
    import yaml  # PyYAML, from the project environment

    with open(path, encoding="utf-8") as handle:
        w = yaml.safe_load(handle)["witness"]
    if w["representation"] != "center-basis" or w["scalar"]["kind"] != "rational":
        raise SystemExit(f"{path}: not a rational center-basis witness")
    if F(str(w["square_size"])) != 1:
        raise SystemExit(f"{path}: square size is not 1")
    squares = []
    for sq in w["squares"]:
        x, y = (F(str(v)) for v in sq["center"])
        bx, by = (F(str(v)) for v in sq["basis"])
        if bx * bx + by * by != 1:
            raise SystemExit(f"{path}: square {sq['id']} basis is not a unit vector")
        squares.append((sq["id"], x, y, *normalize(bx, by)))
    return {"id": w["id"], "n": int(w["n"]), "side": F(str(w["side"])), "squares": squares}


def normalize(bx, by):
    """The quarter-turn image of (bx, by) with bx > 0 and by >= 0."""
    for _ in range(4):
        if bx > 0 and by >= 0:
            return bx, by
        bx, by = -by, bx
    raise SystemExit("basis vector cannot be normalized")


def angle_classes(squares, tol):
    """Single-linkage classes of the normalized directions, joined below `tol`.

    The distance between two directions is the smaller of |cross| and |dot|, so a
    direction just above 0 and one just below a quarter turn are close. Class 0 is the
    class of the axis-aligned direction (1, 0) when a square has exactly that basis.
    Returns (class index per square, list of member lists, smallest distance between
    two classes, largest distance joined).
    """
    dirs = sorted({(c, s) for (_i, _x, _y, c, s) in squares}, key=lambda d: (d[1], d[0]))
    parent = list(range(len(dirs)))

    def find(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a

    joined, apart = F(0), None
    dist = {}
    for i in range(len(dirs)):
        for j in range(i + 1, len(dirs)):
            cr = abs(dirs[i][0] * dirs[j][1] - dirs[i][1] * dirs[j][0])
            dt = abs(dirs[i][0] * dirs[j][0] + dirs[i][1] * dirs[j][1])
            dist[i, j] = min(cr, dt)
            if dist[i, j] < tol:
                parent[find(i)] = find(j)
    for (i, j), d in dist.items():
        if find(i) == find(j):
            if d < tol:
                joined = max(joined, d)
        else:
            apart = d if apart is None else min(apart, d)
    roots = []
    for i in range(len(dirs)):
        r = find(i)
        if r not in roots:
            roots.append(r)
    # class 0 first if the exact direction (1, 0) exists
    axis = [find(i) for i, d in enumerate(dirs) if d == (F(1), F(0))]
    if axis:
        roots.remove(axis[0])
        roots.insert(0, axis[0])
    index = {dirs[i]: roots.index(find(i)) for i in range(len(dirs))}
    cls = [index[(c, s)] for (_i, _x, _y, c, s) in squares]
    return cls, bool(axis), apart, joined


def wall_clearances(sq, side):
    """The four wall clearances of one square: left, right, bottom, top."""
    _i, x, y, c, s = sq
    h = (abs(c) + abs(s)) / 2
    return (x - h, side - x - h, y - h, side - y - h)


def normals(c, s):
    """The four outward edge normals u, v, -u, -v of a square with basis (c, s)."""
    return ((c, s), (-s, c), (-c, -s), (s, -c))


def separations(a, b):
    """The eight separations of squares a, b: (value, owner, normal index).

    Owner 0 means the axis is a normal of a and the value is the least of
    n.(q - p_a) - 1/2 over the corners q of b; owner 1 swaps the roles. The squares
    have disjoint interiors exactly when some value is >= 0.
    """
    out = []
    for owner, (p, q) in enumerate(((a, b), (b, a))):
        _ip, xp, yp, cp, sp = p
        _iq, xq, yq, cq, sq = q
        for m, (nx, ny) in enumerate(normals(cp, sp)):
            reach = (abs(nx * cq + ny * sq) + abs(-nx * sq + ny * cq)) / 2
            out.append((nx * (xq - xp) + ny * (yq - yp) - reach - HALF, owner, m))
    return out


def near_pairs(squares, reach=1.45):
    """Index pairs whose centres are within `reach` (floats; sqrt(2) < 1.4143)."""
    pts = [(float(x), float(y)) for (_i, x, y, _c, _s) in squares]
    cells = {}
    for k, (x, y) in enumerate(pts):
        cells.setdefault((math.floor(x / 1.5), math.floor(y / 1.5)), []).append(k)
    pairs = []
    for (cx, cy), members in cells.items():
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                for j in cells.get((cx + dx, cy + dy), ()):
                    for i in members:
                        if i < j and math.hypot(pts[i][0] - pts[j][0], pts[i][1] - pts[j][1]) < reach:
                            pairs.append((i, j))
    return sorted(pairs)
