"""Lane r1185: fields, the slit transform, bins and exact captures, in exact rationals.

Adapted from this repository's r1177_common.py (itself lane r1112's clean-room module).
It imports nothing from this repository and shares no code with the source's programs;
the slit transform is written from the sentence of the package's README that states it.

A field file holds rows (x0, y0, x1, y1, mass) on the board [0, T1]^2; each row's mass is
spread evenly, as a uniform density, over the row's eight images under the symmetry group
of the board. A measure here is a `Mu`: a board side and a list of rectangles
(x0, y0, x1, y1, density) inside [0, side]^2.

The slit transform with seam sigma and width w cuts the board [0, T1]^2 at x and y in
{sigma, T1 - sigma} and moves the pieces apart by w, leaving four empty strips, on the
board of side T1 + 2w.
"""

from __future__ import annotations

import functools
import gzip
import hashlib
import json
import math
from dataclasses import dataclass
from fractions import Fraction as F
from pathlib import Path

Rect = tuple[F, F, F, F, F]  # x0, y0, x1, y1, density (in a Mu) or mass (rows of a field)
TMAX = F(259, 625)  # 0.4144, above sqrt 2 - 1
LEVEL0 = 296  # bins of level 0, each of width 7/5000


def frac(token: object) -> F:
    """An exact rational from a JSON token: "p/q", a decimal string, or an integer."""
    if isinstance(token, bool):
        raise TypeError("a boolean is not a number")
    if isinstance(token, int):
        return F(token)
    if isinstance(token, str):
        return F(token)
    raise TypeError(f"not an exact token: {token!r}")


def tok(v: F) -> str:
    return str(v.numerator) if v.denominator == 1 else f"{v.numerator}/{v.denominator}"


@dataclass(frozen=True)
class Field:
    n: int
    side: F
    declared_total: F
    rows: tuple[Rect, ...]  # x0, y0, x1, y1, mass
    points: int
    raw_sha256: str


def load_field(path: str | Path) -> Field:
    data = Path(path).read_bytes()
    raw = hashlib.sha256(data).hexdigest()
    text = gzip.decompress(data) if data[:2] == b"\x1f\x8b" else data
    doc = json.loads(text)
    rows: list[Rect] = []
    for row in doc["rectangles"]:
        x0, y0, x1, y1 = (frac(v) for v in row["rectangle"])
        rows.append((x0, y0, x1, y1, frac(row["mass"])))
    return Field(
        n=int(doc["n"]),
        side=frac(doc["L"]),
        declared_total=frac(doc["total_mass"]),
        rows=tuple(rows),
        points=len(doc.get("points", [])),
        raw_sha256=raw,
    )


def field_premises(field: Field) -> dict[str, object]:
    out: dict[str, object] = {}
    total = sum((row[4] for row in field.rows), F(0))
    out["rows"] = len(field.rows)
    out["mass_is_declared"] = total == field.declared_total
    out["mass_below_n"] = F(0) < total < field.n
    out["total_mass"] = tok(total)
    out["n_minus_mass"] = tok(field.n - total)
    out["no_points"] = field.points == 0
    out["rows_inside_with_positive_mass"] = all(
        0 <= x0 < x1 <= field.side and 0 <= y0 < y1 <= field.side and m > 0 for x0, y0, x1, y1, m in field.rows
    )
    keys = "mass_is_declared mass_below_n no_points rows_inside_with_positive_mass".split()
    out["ok"] = all(out[k] is True for k in keys)
    return out


@dataclass(frozen=True)
class Mu:
    side: F
    rects: tuple[Rect, ...]  # x0, y0, x1, y1, density


def expand(field: Field, factor: F = F(1)) -> Mu:
    """The eight images of every row, coincident images summed, every mass times `factor`."""
    side = field.side
    merged: dict[tuple[F, F, F, F], F] = {}
    for x0, y0, x1, y1, mass in field.rows:
        area = (x1 - x0) * (y1 - y0)
        if area <= 0:
            raise ValueError("a row with no area")
        dens = mass * factor / 8 / area
        for a0, b0, a1, b1 in ((x0, y0, x1, y1), (y0, x0, y1, x1)):
            for fx in (False, True):
                for fy in (False, True):
                    p0, p1 = (side - a1, side - a0) if fx else (a0, a1)
                    q0, q1 = (side - b1, side - b0) if fy else (b0, b1)
                    key = (p0, q0, p1, q1)
                    merged[key] = merged.get(key, F(0)) + dens
    return Mu(side, tuple((k[0], k[1], k[2], k[3], dens) for k, dens in merged.items()))


def _pieces(lo: F, hi: F, side: F, sigma: F, w: F) -> list[tuple[F, F]]:
    """The images of [lo, hi] under the slit map of one coordinate, as intervals."""
    cuts = [F(0), sigma, side - sigma, side]
    out: list[tuple[F, F]] = []
    for block in range(3):
        a, b = max(lo, cuts[block]), min(hi, cuts[block + 1])
        if a < b:
            out.append((a + block * w, b + block * w))
    return out


def slit(mu: Mu, sigma: F, w: F) -> Mu:
    """Cut at sigma and side - sigma in each coordinate and move the pieces apart by w."""
    if not (0 < sigma < mu.side - sigma and w >= 0):
        raise ValueError("the seams must be ordered and the width nonnegative")
    out: list[Rect] = []
    for x0, y0, x1, y1, dens in mu.rects:
        for a0, a1 in _pieces(x0, x1, mu.side, sigma, w):
            for b0, b1 in _pieces(y0, y1, mu.side, sigma, w):
                out.append((a0, b0, a1, b1, dens))
    return Mu(mu.side + 2 * w, tuple(out))


def pad(mu: Mu, e: F) -> Mu:
    """The same measure on the board enlarged by e on every side (controls)."""
    return Mu(mu.side + 2 * e, tuple((x0 + e, y0 + e, x1 + e, y1 + e, d) for x0, y0, x1, y1, d in mu.rects))


def total_mass(mu: Mu) -> F:
    return sum(((r[2] - r[0]) * (r[3] - r[1]) * r[4] for r in mu.rects), F(0))


def symmetric(mu: Mu) -> bool:
    """Whether the list of rectangles is carried to itself, densities included, by the
    transposition and by x -> side - x, which generate the eight symmetries of the board.

    This is sufficient for the measure to be invariant and is not necessary: a measure
    written with different rectangles on the two sides of a mirror would be refused.
    """
    side = mu.side
    table: dict[tuple[F, F, F, F], F] = {}
    for x0, y0, x1, y1, dens in mu.rects:
        key = (x0, y0, x1, y1)
        table[key] = table.get(key, F(0)) + dens
    for (x0, y0, x1, y1), dens in table.items():
        if table.get((y0, x0, y1, x1)) != dens or table.get((side - x1, y0, side - x0, y1)) != dens:
            return False
    return True


def mu_premises(mu: Mu, n: int, want_total: F | None, strips: list[tuple[F, F]]) -> dict[str, object]:
    """Exact facts about a measure: support, sign, total, empty strips, symmetry."""
    out: dict[str, object] = {"rectangles": len(mu.rects), "side": tok(mu.side)}
    out["inside_board"] = all(0 <= r[0] < r[2] <= mu.side and 0 <= r[1] < r[3] <= mu.side for r in mu.rects)
    out["densities_positive"] = all(r[4] > 0 for r in mu.rects)
    total = total_mass(mu)
    out["total_mass"] = tok(total)
    out["n_minus_total"] = tok(n - total)
    out["total_below_n"] = total < n
    out["total_is_wanted"] = True if want_total is None else total == want_total
    out["strips"] = [[tok(a), tok(b)] for a, b in strips]
    out["strips_empty"] = all(
        (r[2] <= a or r[0] >= b) and (r[3] <= a or r[1] >= b) for r in mu.rects for a, b in strips
    )
    out["symmetric"] = symmetric(mu)
    keys = "inside_board densities_positive total_below_n total_is_wanted strips_empty symmetric".split()
    out["ok"] = all(out[k] is True for k in keys)
    return out


def slit_strips(side1: F, sigma: F, w: F) -> list[tuple[F, F]]:
    """The two open coordinate intervals the slit transform leaves empty."""
    return [(sigma, sigma + w), (side1 - sigma + w, side1 - sigma + 2 * w)] if w > 0 else []


# ---------------------------------------------------------------- bins


@dataclass(frozen=True)
class Bin:
    level: int
    index: int
    a: F
    b: F
    node: F
    core: F


def cos_sin(t: F) -> tuple[F, F]:
    return (1 - t * t) / (1 + t * t), 2 * t / (1 + t * t)


@functools.lru_cache(maxsize=400_000)
def rho(a: F) -> F:
    """The half-width (cos + sin)/2 of a unit square at half-angle tangent a."""
    return (1 + 2 * a - a * a) / (2 * (1 + a * a))


def below_fold(t: F) -> bool:
    """t <= sqrt 2 - 1 = tan(pi/8), for t >= 0."""
    return t * t + 2 * t - 1 <= 0


@functools.lru_cache(maxsize=200_000)
def tree_bin(level: int, index: int, core: F | None = None) -> Bin:
    """Bin `index` of level `level`: LEVEL0 * 4^level equal bins of [0, TMAX], core 1 - 2z."""
    count = LEVEL0 * 4**level
    if not 0 <= index < count:
        raise ValueError("no such bin")
    a, b = TMAX * index / count, TMAX * (index + 1) / count
    node = (a + b) / 2
    z = max((node - a) / (1 + a * node), (b - node) / (1 + b * node))
    return Bin(level, index, a, b, node, 1 - 2 * z if core is None else core)


@functools.lru_cache(maxsize=200_000)
def bin_premise(b: Bin) -> dict[str, object]:
    """The exact premise under which the core at the node lies in every square of the bin."""
    out: dict[str, object] = {"level": b.level, "index": b.index}
    out["ordered"] = F(0) <= b.a < b.node < b.b
    out["core_in_unit"] = F(0) < b.core < 1
    z = max((b.node - b.a) / (1 + b.a * b.node), (b.b - b.node) / (1 + b.b * b.node))
    out["z_below_fold"] = below_fold(z)
    extent = b.core * (1 + 2 * z - z * z) / (1 + z * z)
    out["extent_below_one"] = extent < 1
    out["node_below_half"] = b.node <= F(1, 2)
    keys = "ordered core_in_unit z_below_fold extent_below_one node_below_half".split()
    out["ok"] = all(out[k] is True for k in keys)
    return out


def tree_premises() -> dict[str, object]:
    """Facts about the tree that do not depend on a bin."""
    return {
        "tmax": tok(TMAX),
        "tmax_above_fold": not below_fold(TMAX),
        "level0_bins": LEVEL0,
        "level0_width": tok(TMAX / LEVEL0),
    }


# ---------------------------------------------------------------- exact capture


def _clip(poly: list[tuple[F, F]], axis: int, bound: F, keep_below: bool) -> list[tuple[F, F]]:
    """Sutherland-Hodgman against one axis-parallel half-plane, exact."""
    out: list[tuple[F, F]] = []
    count = len(poly)
    for i in range(count):
        p, q = poly[i], poly[(i + 1) % count]
        pin = p[axis] <= bound if keep_below else p[axis] >= bound
        qin = q[axis] <= bound if keep_below else q[axis] >= bound
        if pin:
            out.append(p)
        if pin != qin:
            lam = (bound - p[axis]) / (q[axis] - p[axis])
            out.append((p[0] + lam * (q[0] - p[0]), p[1] + lam * (q[1] - p[1])))
    return out


def _area(poly: list[tuple[F, F]]) -> F:
    total = F(0)
    count = len(poly)
    for i in range(count):
        p, q = poly[i], poly[(i + 1) % count]
        total += p[0] * q[1] - q[0] * p[1]
    return abs(total) / 2


def square_polygon(side: F, c: F, s: F, cx: F, cy: F) -> list[tuple[F, F]]:
    h = side / 2
    return [(cx + h * (su * c - sv * s), cy + h * (su * s + sv * c)) for su, sv in ((1, 1), (-1, 1), (-1, -1), (1, -1))]


def capture_parts(rects: tuple[Rect, ...] | list[Rect], side: F, t: F, cx: F, cy: F) -> list[F]:
    """Per rectangle, the measure it gives the closed square of side `side` at tangent t, centre (cx, cy)."""
    c, s = cos_sin(t)
    square = square_polygon(side, c, s, cx, cy)
    xs = [p[0] for p in square]
    ys = [p[1] for p in square]
    xlo, xhi, ylo, yhi = min(xs), max(xs), min(ys), max(ys)
    each: list[F] = []
    for x0, y0, x1, y1, dens in rects:
        if x1 <= xlo or x0 >= xhi or y1 <= ylo or y0 >= yhi:
            each.append(F(0))
            continue
        poly = square
        for axis, bound, below in ((0, x1, True), (0, x0, False), (1, y1, True), (1, y0, False)):
            poly = _clip(poly, axis, bound, below)
            if len(poly) < 3:
                break
        each.append(dens * _area(poly) if len(poly) >= 3 else F(0))
    return each


def capture(rects: tuple[Rect, ...] | list[Rect], side: F, t: F, cx: F, cy: F) -> F:
    return sum(capture_parts(rects, side, t, cx, cy), F(0))


def inside_board(side: F, t: F, cx: F, cy: F, lo: F, hi: F) -> bool:
    """Whether the closed square of side `side` at tangent t, centre (cx, cy), lies in [lo, hi]^2."""
    c, s = cos_sin(t)
    return all(lo <= p[0] <= hi and lo <= p[1] <= hi for p in square_polygon(side, c, s, cx, cy))


# ---------------------------------------------------------------- directed floats


def f_dn(v: F) -> float:
    """The largest binary64 not above v."""
    x = float(v)
    return x if F(x) <= v else math.nextafter(x, -math.inf)


def f_up(v: F) -> float:
    """The smallest binary64 not below v."""
    x = float(v)
    return x if F(x) >= v else math.nextafter(x, math.inf)


def sha256_file(path: str | Path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def dump(doc: object, path: str | Path) -> None:
    Path(path).write_text(json.dumps(doc, indent=1) + "\n")
