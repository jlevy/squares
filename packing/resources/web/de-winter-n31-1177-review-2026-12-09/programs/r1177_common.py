"""Lane r1177: format M, bins, strips and exact captures, in exact rationals.

Adapted from lane r1112's clean-room module (written from SOUNDNESS.md's statement of the
theorem and the JSON layout of a format M file). It imports nothing from this repository
and shares no code with sqverify-fast or with the source's programs.

The old board is K = [0, L]^2 and carries the measure: each row's mass spread evenly
over the row's eight images under the symmetry group of K. The new board is
K' = [-eta, L + eta]^2. A bin (a, b, node, core) is a set of half-angle tangents [a, b]
with a node and a core side such that every unit square whose half-angle tangent lies in
[a, b] contains the concentric closed square of side `core` at tangent `node`.
"""

from __future__ import annotations

import gzip
import hashlib
import json
import math
from dataclasses import dataclass, replace
from fractions import Fraction as F
from pathlib import Path

Rect = tuple[F, F, F, F, F]  # x0, y0, x1, y1, density (expanded) or mass (rows)
RHO_CAP = F(70711, 100000)  # above 1/sqrt 2, the largest half-width of a unit square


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
class Cert:
    n: int
    side: F
    core: F
    step: F | None
    last: int | None
    total_mass: F
    rows: tuple[Rect, ...]  # x0, y0, x1, y1, mass
    points: int
    raw_sha256: str
    json_sha256: str


def load(path: str | Path) -> Cert:
    data = Path(path).read_bytes()
    raw = hashlib.sha256(data).hexdigest()
    text = gzip.decompress(data) if data[:2] == b"\x1f\x8b" else data
    doc = json.loads(text)
    net = doc.get("proof_net")
    rows: list[Rect] = []
    for row in doc["rectangles"]:
        x0, y0, x1, y1 = (frac(v) for v in row["rectangle"])
        rows.append((x0, y0, x1, y1, frac(row["mass"])))
    return Cert(
        n=int(doc["n"]),
        side=frac(doc["L"]),
        core=frac(doc["B"]),
        step=frac(net["step"]) if net else None,
        last=int(net["last"]) if net else None,
        total_mass=frac(doc["total_mass"]),
        rows=tuple(rows),
        points=len(doc.get("points", [])),
        raw_sha256=raw,
        json_sha256=hashlib.sha256(text).hexdigest(),
    )


def scaled_masses(cert: Cert, factor: F) -> Cert:
    rows = tuple((r[0], r[1], r[2], r[3], r[4] * factor) for r in cert.rows)
    return replace(cert, rows=rows, total_mass=sum((r[4] for r in rows), F(0)))


def expand(cert: Cert) -> list[Rect]:
    """The merged expansion: (x0, y0, x1, y1, density), coincident images summed."""
    side = cert.side
    merged: dict[tuple[F, F, F, F], F] = {}
    for x0, y0, x1, y1, mass in cert.rows:
        area = (x1 - x0) * (y1 - y0)
        if area <= 0:
            raise ValueError("a row with no area")
        dens = mass / 8 / area
        for a0, b0, a1, b1 in ((x0, y0, x1, y1), (y0, x0, y1, x1)):
            for fx in (False, True):
                for fy in (False, True):
                    p0, p1 = (side - a1, side - a0) if fx else (a0, a1)
                    q0, q1 = (side - b1, side - b0) if fy else (b0, b1)
                    key = (p0, q0, p1, q1)
                    merged[key] = merged.get(key, F(0)) + dens
    return [(k[0], k[1], k[2], k[3], dens) for k, dens in merged.items()]


def measure_premises(cert: Cert) -> dict[str, object]:
    out: dict[str, object] = {}
    total = sum((row[4] for row in cert.rows), F(0))
    out["mass_is_sum"] = total == cert.total_mass
    out["mass_below_n"] = F(0) < total < cert.n
    out["total_mass"] = tok(total)
    out["n_minus_mass"] = tok(cert.n - total)
    out["no_points"] = cert.points == 0
    out["rows_inside"] = all(
        0 <= x0 < x1 <= cert.side and 0 <= y0 < y1 <= cert.side and m > 0 for x0, y0, x1, y1, m in cert.rows
    )
    expanded = expand(cert)
    out["expanded_rectangles"] = len(expanded)
    out["expanded_mass_is_total"] = sum(((r[2] - r[0]) * (r[3] - r[1]) * r[4] for r in expanded), F(0)) == total
    keys = "mass_is_sum mass_below_n no_points rows_inside expanded_mass_is_total".split()
    out["ok"] = all(out[k] is True for k in keys)
    return out


# ---------------------------------------------------------------- bins


@dataclass(frozen=True)
class Bin:
    key: int
    a: F
    b: F
    node: F
    core: F


def cos_sin(t: F) -> tuple[F, F]:
    return (1 - t * t) / (1 + t * t), 2 * t / (1 + t * t)


def rho(a: F) -> F:
    """The half-width (cos + sin)/2 of a unit square at half-angle tangent a."""
    return (1 + 2 * a - a * a) / (2 * (1 + a * a))


def below_fold(t: F) -> bool:
    """t <= sqrt 2 - 1 = tan(pi/8), for t >= 0."""
    return t * t + 2 * t - 1 <= 0


def bin_premise(b: Bin) -> dict[str, object]:
    """The exact premise under which the core at the node lies in every square of the bin."""
    out: dict[str, object] = {"key": b.key}
    out["ordered"] = F(0) <= b.a <= b.node <= b.b and b.a < b.b
    out["meets_fold"] = below_fold(b.a)
    out["core_in_unit"] = F(0) < b.core < 1
    z = max((b.node - b.a) / (1 + b.a * b.node), (b.b - b.node) / (1 + b.b * b.node))
    out["z"] = tok(z)
    out["z_below_fold"] = below_fold(z)
    extent = b.core * (1 + 2 * z - z * z) / (1 + z * z)
    out["extent"] = tok(extent)
    out["extent_below_one"] = extent < 1
    out["node_below_half"] = b.node <= F(1, 2)
    keys = "ordered meets_fold core_in_unit z_below_fold extent_below_one node_below_half".split()
    out["ok"] = all(out[k] is True for k in keys)
    return out


def net_bins(step: F, last: int, core: F) -> list[Bin]:
    """The declared net's bins: node r D, tangents within D/2 of it."""
    return [Bin(r, max(F(0), r * step - step / 2), r * step + step / 2, r * step, core) for r in range(last + 1)]


def split_bin(b: Bin, parts: int, core: F) -> list[Bin]:
    """`parts` equal sub-bins of [a, b], each with its midpoint as node and the given core."""
    width = (b.b - b.a) / parts
    out: list[Bin] = []
    for i in range(parts):
        lo, hi = b.a + i * width, b.a + (i + 1) * width
        out.append(Bin(b.key * 1000 + i, lo, hi, (lo + hi) / 2, core))
    return out


def strip(b: Bin, side: F, eta: F) -> tuple[F, F, F, F]:
    """W(bin): the centres of every folded square of the bin that crosses the wall x = side."""
    rho_hi = rho(b.b) if below_fold(b.b) else RHO_CAP
    low = rho(b.a)
    return side - rho_hi, side + eta - low, low - eta, side + eta - low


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


def capture_parts(rects: list[Rect], side: F, t: F, cx: F, cy: F) -> list[F]:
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


def capture(rects: list[Rect], side: F, t: F, cx: F, cy: F) -> F:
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
