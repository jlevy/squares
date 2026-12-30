"""Exact geometry of unit-square packings, written for this stage 4 review.

Written from the mathematics and the certificate formats alone. No verification code
of the project (``sqpack``, ``devtools``) or of the producer (Evan Daniel's
``search/exact/verify_cert.py``, Ender Bailey's programs) was read or imported. Standard
library only: ``fractions``, ``json``, ``re``, ``gzip``.

A square is its centre ``(x, y)`` and its unit edge direction ``e = (c, s)``; its other
edge direction is ``f = (-s, c)``. It is a unit square exactly when ``c^2 + s^2 = 1``.
Its corners are ``p + (+-e +- f) / 2``.

Two decisions are made for every pair, by different arithmetic:

* **Method A, separating axes.** For closed convex polygons ``P``, ``Q`` with nonempty
  interiors, ``int P`` and ``int Q`` meet iff ``0`` lies in ``int(P - Q)``, and
  ``P - Q`` is a convex polygon whose edge normals are edge normals of ``P`` or ``Q``.
  So the interiors are disjoint iff, along one of the four edge normals ``u`` of the two
  squares, ``|u . (q - p)| >= r_P(u) + r_Q(u)``, where ``r(u) = (|u . e| + |u . f|) / 2``
  is the half-width of a square's projection. ``sat_separation`` returns the largest
  ``|u . d| - r_P(u) - r_Q(u)`` over the four normals: interiors are disjoint iff it is
  ``>= 0``, the pair touches when it is ``0``, and when it is positive it is a lower
  bound on the Euclidean distance (each ``u`` is an exact unit vector).
* **Method B, clipping.** ``Q`` is clipped by the four closed half-planes of ``P``
  (Sutherland-Hodgman, exact), and the area of ``P n Q`` is taken by the shoelace
  formula. ``P n Q`` is convex and ``int(P n Q) = int P n int Q``, so the interiors are
  disjoint iff that area is ``0``.

Containment in ``[0, S]^2`` is decided on the four corners themselves.
"""

from __future__ import annotations

import gzip
import json
import re
from dataclasses import dataclass, field
from fractions import Fraction
from pathlib import Path

RATIONAL = re.compile(r"^(-?)(\d+)(?:/(\d+))?$")
DECIMAL = re.compile(r"^(-?)(\d+)\.(\d+)(?:[eE]([+-]?\d+))?$")


def rat(token: str) -> Fraction:
    """Read an exact rational written ``p/q`` or as an integer, optionally quoted."""
    tok = token.strip()
    if len(tok) >= 2 and tok[0] == tok[-1] and tok[0] in "'\"":
        tok = tok[1:-1]
    m = RATIONAL.match(tok)
    if not m:
        raise ValueError(f"not an exact rational: {token!r}")
    num = int(m.group(2))
    den = int(m.group(3)) if m.group(3) is not None else 1
    if den == 0:
        raise ValueError(f"zero denominator: {token!r}")
    value = Fraction(num, den)
    return -value if m.group(1) else value


def dec(token: str) -> Fraction:
    """Read a decimal string exactly (used only for the KKT point, which decides nothing)."""
    tok = token.strip()
    m = DECIMAL.match(tok)
    if not m:
        return rat(tok)
    sign, whole, frac, exp = m.groups()
    value = Fraction(int(whole + frac), 10 ** len(frac))
    if exp:
        e = int(exp)
        value = value * (Fraction(10) ** e)
    return -value if sign else value


@dataclass(frozen=True)
class Square:
    x: Fraction
    y: Fraction
    c: Fraction
    s: Fraction
    t: Fraction | None = None  # the half-angle tangent, where the certificate gives one


def from_half_angle(x: Fraction, y: Fraction, t: Fraction) -> Square:
    """The square with centre (x, y) and edge direction ((1-t^2)/(1+t^2), 2t/(1+t^2))."""
    d = 1 + t * t
    return Square(x, y, (1 - t * t) / d, 2 * t / d, t)


@dataclass
class Packing:
    n: int
    side: Fraction
    squares: list[Square]
    source: str
    form: str
    notes: list[str] = field(default_factory=list)


# --------------------------------------------------------------------------- parsers


def read_evand_cert(path: str | Path) -> Packing:
    """Evan Daniel's text format: comment lines '#', then 'n S', then n rows 'x y t'."""
    text = Path(path).read_text(encoding="ascii")
    body = [ln for ln in text.splitlines() if ln.strip() and not ln.lstrip().startswith("#")]
    head = body[0].split()
    if len(head) != 2 or not head[0].isdigit():
        raise ValueError(f"bad header line: {body[0]!r}")
    n = int(head[0])
    side = rat(head[1])
    rows = body[1:]
    if len(rows) != n:
        raise ValueError(f"header says {n} squares, file has {len(rows)} rows")
    squares = []
    for k, row in enumerate(rows):
        fields = row.split()
        if len(fields) != 3:
            raise ValueError(f"row {k}: expected 3 fields, got {len(fields)}")
        x, y, t = (rat(v) for v in fields)
        squares.append(from_half_angle(x, y, t))
    comments = [ln for ln in text.splitlines() if ln.lstrip().startswith("#")]
    return Packing(n, side, squares, str(path), "evand-cert (n S / x y t)", comments)


def read_bailey_json(path: str | Path) -> Packing:
    """Ender Bailey's square-packing-certificate/1: side and per square x, y, t strings."""
    doc = json.loads(Path(path).read_text(encoding="utf-8"))
    if doc.get("format") != "square-packing-certificate/1":
        raise ValueError(f"unexpected format {doc.get('format')!r}")
    n = int(doc["n"])
    side = rat(doc["side"])
    squares = [from_half_angle(rat(e["x"]), rat(e["y"]), rat(e["t"])) for e in doc["squares"]]
    if len(squares) != n:
        raise ValueError(f"n = {n} but {len(squares)} squares")
    return Packing(n, side, squares, str(path), "square-packing-certificate/1 (x, y, t)")


def _strip_scalar(v: str) -> str:
    v = v.strip()
    if len(v) >= 2 and v[0] == v[-1] and v[0] in "'\"":
        v = v[1:-1]
    return v


def read_center_basis_yaml(path: str | Path) -> Packing:
    """A Witness/v2 file in the center-basis representation, read by a strict line parser.

    Accepts exactly the block layout these files use: ``witness:`` at column 0, its keys at
    two spaces, ``squares:`` items as ``  - id: K`` with ``center:`` and ``basis:`` lists
    of two scalars each at four spaces. Anything else inside ``squares`` is refused.
    """
    raw = Path(path).read_bytes()
    if str(path).endswith(".gz"):
        raw = gzip.decompress(raw)
    lines = raw.decode("utf-8").splitlines()
    try:
        start = lines.index("witness:")
    except ValueError as exc:
        raise ValueError("no top-level 'witness:' block") from exc
    keys: dict[str, str] = {}
    k = start + 1
    squares_at = None
    while k < len(lines):
        ln = lines[k]
        if ln and not ln.startswith(" "):
            break
        m = re.match(r"^  ([a-z_]+):(.*)$", ln)
        if m:
            keys.setdefault(m.group(1), m.group(2).strip())
            if m.group(1) == "squares":
                squares_at = k
                break
        k += 1
    if squares_at is None:
        raise ValueError("no 'squares:' key")
    if keys.get("representation") != "center-basis":
        raise ValueError(f"representation is {keys.get('representation')!r}")
    n = int(keys["n"])
    side = rat(_strip_scalar(keys["side"]))
    squares: list[Square] = []
    k = squares_at + 1
    ids: list[int] = []
    while k < len(lines):
        ln = lines[k]
        if re.match(r"^  - id: ", ln):
            ids.append(int(ln.split(":", 1)[1].strip()))
            if lines[k + 1] != "    center:" or lines[k + 4] != "    basis:":
                raise ValueError(f"unexpected layout at line {k + 1}")
            vals = []
            for j in (k + 2, k + 3, k + 5, k + 6):
                if not lines[j].startswith("    - "):
                    raise ValueError(f"unexpected scalar line {j + 1}: {lines[j]!r}")
                vals.append(rat(_strip_scalar(lines[j][6:])))
            squares.append(Square(vals[0], vals[1], vals[2], vals[3]))
            k += 7
            continue
        if re.match(r"^  [a-z_]+:", ln) or (ln and not ln.startswith(" ")):
            break
        raise ValueError(f"unexpected line {k + 1} in squares: {ln!r}")
    if len(squares) != n:
        raise ValueError(f"n = {n} but {len(squares)} squares")
    if ids != list(range(1, n + 1)):
        raise ValueError("ids do not run 1..n in file order")
    return Packing(n, side, squares, str(path), "Witness/v2 center-basis (own line parser)")


# --------------------------------------------------------------------------- geometry


def corners(q: Square) -> tuple[tuple[Fraction, Fraction], ...]:
    """The four corners p + (e + f)/2, p + (-e + f)/2, p + (-e - f)/2, p + (e - f)/2 (CCW)."""
    hc, hs = q.c / 2, q.s / 2
    return (
        (q.x + hc - hs, q.y + hs + hc),
        (q.x - hc - hs, q.y - hs + hc),
        (q.x - hc + hs, q.y - hs - hc),
        (q.x + hc + hs, q.y + hs - hc),
    )


def is_unit(q: Square) -> bool:
    return q.c * q.c + q.s * q.s == 1


def normals(p: Square, q: Square):
    return ((p.c, p.s), (-p.s, p.c), (q.c, q.s), (-q.s, q.c))


def half_width(q: Square, ux: Fraction, uy: Fraction) -> Fraction:
    return (abs(ux * q.c + uy * q.s) + abs(-ux * q.s + uy * q.c)) / 2


def sat_separation(p: Square, q: Square) -> tuple[Fraction, int]:
    """Method A: the largest separation over the four edge normals, and which normal."""
    dx, dy = q.x - p.x, q.y - p.y
    best: Fraction | None = None
    which = -1
    for k, (ux, uy) in enumerate(normals(p, q)):
        sep = abs(ux * dx + uy * dy) - half_width(p, ux, uy) - half_width(q, ux, uy)
        if best is None or sep > best:
            best, which = sep, k
    assert best is not None
    return best, which


def _cross(a, b, z) -> Fraction:
    return (b[0] - a[0]) * (z[1] - a[1]) - (b[1] - a[1]) * (z[0] - a[0])


def clip_area(p: Square, q: Square) -> Fraction:
    """Method B: the exact area of P n Q, by clipping Q with P's four half-planes."""
    clip = corners(p)
    poly = list(corners(q))
    for k in range(4):
        a, b = clip[k], clip[(k + 1) % 4]
        out = []
        m = len(poly)
        for j in range(m):
            cur, nxt = poly[j], poly[(j + 1) % m]
            vc, vn = _cross(a, b, cur), _cross(a, b, nxt)
            if vc >= 0:
                out.append(cur)
            if (vc > 0 > vn) or (vc < 0 < vn):
                lam = vc / (vc - vn)
                out.append((cur[0] + lam * (nxt[0] - cur[0]), cur[1] + lam * (nxt[1] - cur[1])))
        poly = out
        if not poly:
            return Fraction(0)
    twice = Fraction(0)
    m = len(poly)
    for j in range(m):
        x1, y1 = poly[j]
        x2, y2 = poly[(j + 1) % m]
        twice += x1 * y2 - x2 * y1
    return abs(twice) / 2


def point_segment_dist2(z, a, b) -> Fraction:
    """Exact squared distance from point z to segment ab."""
    abx, aby = b[0] - a[0], b[1] - a[1]
    azx, azy = z[0] - a[0], z[1] - a[1]
    den = abx * abx + aby * aby
    lam = (azx * abx + azy * aby) / den
    lam = max(Fraction(0), min(Fraction(1), lam))
    dx, dy = azx - lam * abx, azy - lam * aby
    return dx * dx + dy * dy


def dist2_disjoint(p: Square, q: Square) -> Fraction:
    """Squared Euclidean distance between two squares with disjoint interiors.

    For two convex polygons that do not overlap, the distance is attained between a vertex
    of one and an edge of the other. Exact; used for reporting only.
    """
    cp, cq = corners(p), corners(q)
    best = None
    for z in cp:
        for k in range(4):
            d = point_segment_dist2(z, cq[k], cq[(k + 1) % 4])
            best = d if best is None or d < best else best
    for z in cq:
        for k in range(4):
            d = point_segment_dist2(z, cp[k], cp[(k + 1) % 4])
            best = d if best is None or d < best else best
    assert best is not None
    return best


# --------------------------------------------------------------------------- decision


@dataclass
class Verdict:
    accepted: bool
    n: int
    side: Fraction
    non_unit: list[int]
    outside: list[int]
    min_wall: Fraction
    min_wall_at: tuple[int, str]
    wall_coords_on_wall: int
    extent_x: tuple[Fraction, Fraction]
    extent_y: tuple[Fraction, Fraction]
    pairs: int
    overlaps_a: list[tuple[int, int]]
    overlaps_b: list[tuple[int, int]]
    touching_a: list[tuple[int, int]]
    disagreements: list[tuple[int, int]]
    disc_decided: int
    disc_disagreements: list[tuple[int, int]]
    min_sep: Fraction
    min_sep_pair: tuple[int, int]
    min_sep_normal: int
    method_b_pairs: int
    seps: dict[tuple[int, int], Fraction]

    def summary(self) -> dict:
        def f(v: Fraction) -> str:
            return f"{v.numerator}/{v.denominator}" if v.denominator != 1 else str(v.numerator)

        return {
            "accepted": self.accepted,
            "n": self.n,
            "side": f(self.side),
            "side_float": float(self.side),
            "non_unit_squares": self.non_unit,
            "squares_outside": self.outside,
            "least_wall_clearance": f(self.min_wall),
            "least_wall_clearance_float": float(self.min_wall),
            "least_wall_clearance_at": list(self.min_wall_at),
            "corner_coordinates_on_a_wall": self.wall_coords_on_wall,
            "extent_x": [f(self.extent_x[0]), f(self.extent_x[1])],
            "extent_y": [f(self.extent_y[0]), f(self.extent_y[1])],
            "slack_x": float(self.side - (self.extent_x[1] - self.extent_x[0])),
            "slack_y": float(self.side - (self.extent_y[1] - self.extent_y[0])),
            "pairs_tested_method_a": self.pairs,
            "pairs_tested_method_b": self.method_b_pairs,
            "overlapping_pairs_method_a": [list(p) for p in self.overlaps_a],
            "overlapping_pairs_method_b": [list(p) for p in self.overlaps_b],
            "touching_pairs_method_a": [list(p) for p in self.touching_a],
            "method_a_b_disagreements": [list(p) for p in self.disagreements],
            "pairs_decided_by_disc_filter": self.disc_decided,
            "disc_filter_disagreements": [list(p) for p in self.disc_disagreements],
            "least_pair_separation": f(self.min_sep),
            "least_pair_separation_float": float(self.min_sep),
            "least_pair_separation_pair_0based": list(self.min_sep_pair),
            "least_pair_separation_normal": ["e_i", "f_i", "e_j", "f_j"][self.min_sep_normal],
        }


def decide(pk: Packing, method_b: bool = True) -> Verdict:
    """Decide that pk is a packing of pk.n unit squares in [0, side]^2, exactly."""
    sq = pk.squares
    side = pk.side
    non_unit = [k for k, q in enumerate(sq) if not is_unit(q)]
    outside = []
    min_wall: Fraction | None = None
    min_wall_at = (-1, "")
    on_wall = 0
    xs, ys = [], []
    for k, q in enumerate(sq):
        cs = corners(q)
        for cx, cy in cs:
            xs.append(cx)
            ys.append(cy)
            on_wall += (cx == 0) + (cx == side) + (cy == 0) + (cy == side)
        lo_x, hi_x = min(c[0] for c in cs), max(c[0] for c in cs)
        lo_y, hi_y = min(c[1] for c in cs), max(c[1] for c in cs)
        for value, wall in ((lo_x, "left"), (lo_y, "bottom"), (side - hi_x, "right"), (side - hi_y, "top")):
            if min_wall is None or value < min_wall:
                min_wall, min_wall_at = value, (k, wall)
            if value < 0:
                outside.append(k)
    assert min_wall is not None
    overlaps_a, overlaps_b, touching, disagree, disc_dis = [], [], [], [], []
    disc = 0
    min_sep: Fraction | None = None
    min_pair = (-1, -1)
    min_normal = -1
    seps: dict[tuple[int, int], Fraction] = {}
    pairs = 0
    b_pairs = 0
    for i in range(len(sq)):
        for j in range(i + 1, len(sq)):
            pairs += 1
            sep, which = sat_separation(sq[i], sq[j])
            seps[(i, j)] = sep
            if min_sep is None or sep < min_sep:
                min_sep, min_pair, min_normal = sep, (i, j), which
            a_disjoint = sep >= 0
            if sep < 0:
                overlaps_a.append((i, j))
            elif sep == 0:
                touching.append((i, j))
            dx, dy = sq[j].x - sq[i].x, sq[j].y - sq[i].y
            if dx * dx + dy * dy >= 2:
                disc += 1
                if not a_disjoint:
                    disc_dis.append((i, j))
            if method_b:
                b_pairs += 1
                area = clip_area(sq[i], sq[j])
                b_disjoint = area == 0
                if not b_disjoint:
                    overlaps_b.append((i, j))
                if a_disjoint != b_disjoint:
                    disagree.append((i, j))
    if min_sep is None:  # fewer than two squares: no pair to decide
        min_sep = Fraction(0)
        min_pair = (-1, -1)
    accepted = (
        len(sq) == pk.n
        and not non_unit
        and not outside
        and not overlaps_a
        and (not method_b or not overlaps_b)
        and not disagree
        and not disc_dis
    )
    return Verdict(
        accepted=accepted,
        n=len(sq),
        side=side,
        non_unit=non_unit,
        outside=sorted(set(outside)),
        min_wall=min_wall,
        min_wall_at=min_wall_at,
        wall_coords_on_wall=on_wall,
        extent_x=(min(xs), max(xs)),
        extent_y=(min(ys), max(ys)),
        pairs=pairs,
        overlaps_a=overlaps_a,
        overlaps_b=overlaps_b,
        touching_a=touching,
        disagreements=disagree,
        disc_decided=disc,
        disc_disagreements=disc_dis,
        min_sep=min_sep,
        min_sep_pair=min_pair,
        min_sep_normal=min_normal,
        method_b_pairs=b_pairs,
        seps=seps,
    )


def fstr(v: Fraction) -> str:
    return f"{v.numerator}/{v.denominator}" if v.denominator != 1 else str(v.numerator)
