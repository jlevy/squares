"""Lane r1112: the certificate's definition, read from format M, in exact rationals.

Written from SOUNDNESS.md's statement of the theorem (the Claim, lemma N0, lemma D, lemma
C1) and the JSON layout of the file. It imports nothing from this repository and shares
no code with sqverify-fast or with the source's programs.

A format M file gives n, L, B, a proof_net {step D, last m}, total_mass, an empty points
list, and rows {"rectangle": [x0, y0, x1, y1], "mass": w}. The measure is each row's
mass spread evenly over the row's eight images under the symmetry group of [0, L]^2.
Direction r has half-angle tangent t_r = r D, cosine (1 - t^2)/(1 + t^2), sine
2t/(1 + t^2). The centre domain at r is [rho(a_r), L - rho(a_r)]^2 with
a_r = max(0, t_r - D/2) and rho(a) = (1 + 2a - a^2)/(2(1 + a^2)); by the quarter turn
about the centre it suffices to cover [L/2, L - rho(a_r)]^2.
"""

from __future__ import annotations

import gzip
import hashlib
import json
import math
from dataclasses import dataclass, replace
from fractions import Fraction as F
from pathlib import Path


def frac(token: object) -> F:
    """An exact rational from a JSON token: "p/q", a decimal string, or an integer."""
    if isinstance(token, bool):
        raise TypeError("a boolean is not a number")
    if isinstance(token, int):
        return F(token)
    if isinstance(token, str):
        return F(token)
    raise TypeError(f"not an exact token: {token!r}")


@dataclass(frozen=True)
class Cert:
    n: int
    side: F
    core: F
    step: F | None
    last: int | None
    total_mass: F
    rows: tuple[tuple[F, F, F, F, F], ...]  # x0, y0, x1, y1, mass
    points: int
    raw_sha256: str
    json_sha256: str


def load(path: str | Path) -> Cert:
    data = Path(path).read_bytes()
    raw = hashlib.sha256(data).hexdigest()
    text = gzip.decompress(data) if data[:2] == b"\x1f\x8b" else data
    doc = json.loads(text)
    net = doc.get("proof_net")
    rows = tuple(
        (*(frac(v) for v in row["rectangle"]), frac(row["mass"])) for row in doc["rectangles"]
    )
    return Cert(
        n=int(doc["n"]),
        side=frac(doc["L"]),
        core=frac(doc["B"]),
        step=frac(net["step"]) if net else None,
        last=int(net["last"]) if net else None,
        total_mass=frac(doc["total_mass"]),
        rows=rows,  # type: ignore[arg-type]
        points=len(doc.get("points", [])),
        raw_sha256=raw,
        json_sha256=hashlib.sha256(text).hexdigest(),
    )


def write(cert: Cert, path: str | Path) -> None:
    """Write a certificate (a mutant) in the format's layout, gzip with no timestamp."""

    def tok(v: F) -> str:
        return str(v.numerator) if v.denominator == 1 else f"{v.numerator}/{v.denominator}"

    doc: dict[str, object] = {"n": cert.n, "L": tok(cert.side), "B": tok(cert.core)}
    if cert.step is not None:
        doc["proof_net"] = {"step": tok(cert.step), "last": cert.last}
    doc["total_mass"] = tok(cert.total_mass)
    doc["points"] = []
    doc["rectangles"] = [
        {"rectangle": [tok(v) for v in row[:4]], "mass": tok(row[4])} for row in cert.rows
    ]
    text = json.dumps(doc, indent=1).encode()
    with Path(path).open("wb") as raw, gzip.GzipFile(fileobj=raw, mode="wb", mtime=0) as out:
        out.write(text)


# ---------------------------------------------------------------- mutants


def scaled_masses(cert: Cert, factor: F) -> Cert:
    rows = tuple((*row[:4], row[4] * factor) for row in cert.rows)
    return replace(cert, rows=rows, total_mass=sum((r[4] for r in rows), F(0)))


def dilated(cert: Cert, factor: F, core: F, step: F, last: int) -> Cert:
    """Every coordinate and the side times `factor`, masses unchanged, a new core and net."""
    rows = tuple((*(v * factor for v in row[:4]), row[4]) for row in cert.rows)
    return replace(cert, side=cert.side * factor, core=core, step=step, last=last, rows=rows)


# ---------------------------------------------------------------- the measure


def expand(cert: Cert, *, images: bool = True) -> list[tuple[F, F, F, F, F]]:
    """The merged expansion: (x0, y0, x1, y1, density), coincident images summed."""
    side = cert.side
    merged: dict[tuple[F, F, F, F], F] = {}
    for x0, y0, x1, y1, mass in cert.rows:
        area = (x1 - x0) * (y1 - y0)
        if area <= 0:
            raise ValueError("a row with no area")
        if not images:
            merged[x0, y0, x1, y1] = merged.get((x0, y0, x1, y1), F(0)) + mass / area
            continue
        dens = mass / 8 / area
        for a0, b0, a1, b1 in ((x0, y0, x1, y1), (y0, x0, y1, x1)):
            for fx in (False, True):
                for fy in (False, True):
                    p0, p1 = (side - a1, side - a0) if fx else (a0, a1)
                    q0, q1 = (side - b1, side - b0) if fy else (b0, b1)
                    key = (p0, q0, p1, q1)
                    merged[key] = merged.get(key, F(0)) + dens
    return [(*key, dens) for key, dens in merged.items()]


# ---------------------------------------------------------------- the net


def tangent(cert: Cert, r: int) -> F:
    assert cert.step is not None
    return r * cert.step


def cos_sin(t: F) -> tuple[F, F]:
    return (1 - t * t) / (1 + t * t), 2 * t / (1 + t * t)


def rho(a: F) -> F:
    return (1 + 2 * a - a * a) / (2 * (1 + a * a))


def domain_upper(cert: Cert, r: int) -> F:
    """U_r = L - rho(a_r), the per-bin domain's upper end (lemma D, format M)."""
    assert cert.step is not None
    a = max(F(0), tangent(cert, r) - cert.step / 2)
    return cert.side - rho(a)


def premises(cert: Cert) -> dict[str, object]:
    """Every exact premise of the theorem but the coverage. `ok` is their conjunction."""
    out: dict[str, object] = {}
    side, core = cert.side, cert.core
    total = sum((row[4] for row in cert.rows), F(0))
    out["mass_is_sum"] = total == cert.total_mass
    out["mass_below_n"] = F(0) < total < cert.n
    out["n_minus_mass"] = str(cert.n - total)
    out["no_points"] = cert.points == 0
    out["rows_inside"] = all(
        0 <= x0 < x1 <= side and 0 <= y0 < y1 <= side and m > 0 for x0, y0, x1, y1, m in cert.rows
    )
    out["core_in_unit"] = F(0) < core < 1
    out["side_admits_core"] = side * side >= 2 * core * core
    if cert.step is None or cert.last is None:
        out["net_declared"] = False
        out["ok"] = False
        return out
    d, m = cert.step, cert.last
    tmax = m * d
    out["net_declared"] = True
    out["N0a"] = d > 0 and 2 <= m + 1 <= 2**16
    out["N0b"] = core * (1 + d) < 1
    out["N0b_value"] = str(core * (1 + d))
    out["N0c"] = tmax * tmax + 2 * tmax - 1 > 0
    out["N0c_value"] = str(tmax * tmax + 2 * tmax - 1)
    out["N0c_previous_node_short"] = (tmax - d) ** 2 + 2 * (tmax - d) - 1 <= 0
    out["N0d"] = tmax <= F(1, 2)
    out["N0e"] = d * d < 4 and core * (1 + d / (1 - d * d / 4)) < 1
    out["N0e_value"] = str(core * (1 + d / (1 - d * d / 4)))
    z = d / 2
    out["sharp_extent"] = str(core * (1 + 2 * z - z * z) / (1 + z * z))
    out["domains_nonempty"] = all(domain_upper(cert, r) > side / 2 for r in (0, m))
    keys = (
        "mass_is_sum mass_below_n no_points rows_inside core_in_unit side_admits_core "
        "N0a N0b N0c N0d N0e domains_nonempty"
    ).split()
    out["ok"] = all(out[k] is True for k in keys)
    return out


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


def core_polygon(core: F, c: F, s: F, cx: F, cy: F) -> list[tuple[F, F]]:
    h = core / 2
    return [
        (cx + h * (su * c - sv * s), cy + h * (su * s + sv * c))
        for su, sv in ((1, 1), (-1, 1), (-1, -1), (1, -1))
    ]


def capture(
    rects: list[tuple[F, F, F, F, F]], core: F, t: F, cx: F, cy: F, *, parts: bool = False
) -> F | list[F]:
    """The measure of the closed core of side `core` at half-angle tangent t, centre (cx, cy)."""
    c, s = cos_sin(t)
    square = core_polygon(core, c, s, cx, cy)
    xs = [p[0] for p in square]
    ys = [p[1] for p in square]
    xlo, xhi, ylo, yhi = min(xs), max(xs), min(ys), max(ys)
    total = F(0)
    each: list[F] = []
    for x0, y0, x1, y1, dens in rects:
        if x1 <= xlo or x0 >= xhi or y1 <= ylo or y0 >= yhi:
            if parts:
                each.append(F(0))
            continue
        poly = square
        for axis, bound, below in ((0, x1, True), (0, x0, False), (1, y1, True), (1, y0, False)):
            poly = _clip(poly, axis, bound, below)
            if len(poly) < 3:
                break
        got = dens * _area(poly) if len(poly) >= 3 else F(0)
        total += got
        if parts:
            each.append(got)
    return each if parts else total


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
