"""Clean-room exact rational geometry, measure premises, and derivation checker for #1246.

Written blind in Commit 2 before downloading or inspecting SquarePacking-LowerBounds.zip
or any author code. Uses only the Python 3.14 standard library (exact ``fractions.Fraction``).
"""

from __future__ import annotations

import math
import re
from dataclasses import dataclass
from fractions import Fraction
from typing import Any

_INT_RE = re.compile(r"^[+-]?[0-9]+$")
_FRAC_RE = re.compile(r"^[+-]?[0-9]+/[0-9]+$")
_DEC_RE = re.compile(r"^[+-]?(?:[0-9]+\.[0-9]*|\.[0-9]+)$")


def parse_exact_rational(raw: str | int) -> Fraction:
    """Parse an integer, p/q rational, or terminating decimal string strictly."""
    if isinstance(raw, bool):
        raise TypeError(f"boolean is not a rational: {raw!r}")
    if isinstance(raw, int):
        return Fraction(raw)
    if not isinstance(raw, str):
        raise TypeError(f"expected str or int, got {type(raw).__name__}")
    s = raw.strip()
    if not s:
        raise ValueError("empty rational string")
    if _INT_RE.match(s):
        return Fraction(int(s), 1)
    if _FRAC_RE.match(s):
        num_s, den_s = s.split("/", 1)
        den = int(den_s)
        if den <= 0:
            raise ValueError(f"non-positive denominator in {raw!r}")
        return Fraction(int(num_s), den)
    if _DEC_RE.match(s):
        return Fraction(s)
    raise ValueError(f"malformed rational/decimal string: {raw!r}")


def is_terminating_decimal_str(raw: str) -> bool:
    """Return True iff raw is a strict integer or terminating decimal string."""
    s = raw.strip()
    return bool(_INT_RE.match(s) or _DEC_RE.match(s))


def fraction_is_terminating_decimal(val: Fraction) -> bool:
    """Return True iff reduced denominator divides 2^a * 5^b."""
    d = val.denominator
    while d % 2 == 0:
        d //= 2
    while d % 5 == 0:
        d //= 5
    return d == 1


@dataclass(frozen=True)
class RectRow:
    x0: Fraction
    y0: Fraction
    x1: Fraction
    y1: Fraction
    mass: Fraction


@dataclass(frozen=True)
class ExpandedRect:
    x0: Fraction
    y0: Fraction
    x1: Fraction
    y1: Fraction
    mass: Fraction
    density: Fraction


@dataclass(frozen=True)
class FieldSpec:
    n: int
    side: Fraction
    frame: Fraction
    rows: tuple[RectRow, ...]
    declared_total: Fraction | None = None


def d4_images(
    x0: Fraction,
    y0: Fraction,
    x1: Fraction,
    y1: Fraction,
    frame: Fraction,
) -> list[tuple[Fraction, Fraction, Fraction, Fraction]]:
    """Return all 8 D4 symmetry images of [x0, x1] x [y0, y1] inside [0, frame]^2."""
    fx0, fx1 = frame - x1, frame - x0
    fy0, fy1 = frame - y1, frame - y0
    return [
        (x0, y0, x1, y1),
        (fx0, y0, fx1, y1),
        (x0, fy0, x1, fy1),
        (fx0, fy0, fx1, fy1),
        (y0, x0, y1, x1),
        (fy0, x0, fy1, x1),
        (y0, fx0, y1, fx1),
        (fy0, fx0, fy1, fx1),
    ]


def check_field_premises(spec: FieldSpec) -> dict[str, Any]:
    """Verify exact D4 rectangle-measure premises and return expanded coalesced rects."""
    errors: list[str] = []
    if spec.n < 1:
        errors.append("INVALID_N")
    if spec.side <= 0:
        errors.append("INVALID_SIDE")
    if spec.frame <= 0:
        errors.append("INVALID_FRAME")
    if not spec.rows:
        errors.append("EMPTY_ROWS")

    total = Fraction(0)
    coalesced: dict[tuple[Fraction, Fraction, Fraction, Fraction], Fraction] = {}
    for idx, r in enumerate(spec.rows):
        if r.x0 >= r.x1 or r.y0 >= r.y1:
            errors.append(f"DEGENERATE_RECT:{idx}")
        if r.x0 < 0 or r.y0 < 0 or r.x1 > spec.frame or r.y1 > spec.frame:
            errors.append(f"RECT_OUT_OF_FRAME:{idx}")
        if r.mass <= 0:
            errors.append(f"NONPOSITIVE_MASS:{idx}")
        total += r.mass
        eighth = r.mass / 8
        for img in d4_images(r.x0, r.y0, r.x1, r.y1, spec.frame):
            coalesced[img] = coalesced.get(img, Fraction(0)) + eighth

    if spec.declared_total is not None and total != spec.declared_total:
        errors.append("DECLARED_TOTAL_MISMATCH")
    if total >= spec.n:
        errors.append("TOTAL_MASS_GE_N")

    # Verify exact D4 symmetry of the coalesced expansion and mass conservation.
    exp_total = sum(coalesced.values(), Fraction(0))
    if exp_total != total:
        errors.append("EXPANSION_MASS_MISMATCH")
    sym_ok = True
    for (x0, y0, x1, y1), m in coalesced.items():
        for img in d4_images(x0, y0, x1, y1, spec.frame):
            if coalesced.get(img) != m:
                sym_ok = False
                break
        if not sym_ok:
            break
    if not sym_ok:
        errors.append("EXPANSION_NOT_D4_SYMMETRIC")

    # Handle concentric board vs frame.
    offset = (spec.side - spec.frame) / 2
    cropped_mass = Fraction(0)
    board_rects: list[ExpandedRect] = []
    if not errors:
        for (x0, y0, x1, y1), m in sorted(coalesced.items()):
            bx0, by0, bx1, by1 = x0 + offset, y0 + offset, x1 + offset, y1 + offset
            area = (x1 - x0) * (y1 - y0)
            dens = m / area
            if spec.frame <= spec.side:
                board_rects.append(ExpandedRect(bx0, by0, bx1, by1, m, dens))
            else:
                cx0 = max(Fraction(0), bx0)
                cy0 = max(Fraction(0), by0)
                cx1 = min(spec.side, bx1)
                cy1 = min(spec.side, by1)
                if cx0 < cx1 and cy0 < cy1:
                    c_area = (cx1 - cx0) * (cy1 - cy0)
                    c_mass = dens * c_area
                    cropped_mass += m - c_mass
                    board_rects.append(ExpandedRect(cx0, cy0, cx1, cy1, c_mass, dens))
                else:
                    cropped_mass += m

    return {
        "ok": len(errors) == 0,
        "errors": errors,
        "n": spec.n,
        "side": str(spec.side),
        "frame": str(spec.frame),
        "input_rows": len(spec.rows),
        "expanded_rects": len(coalesced),
        "board_rects": len(board_rects),
        "total_mass": str(total),
        "n_minus_total": str(Fraction(spec.n) - total),
        "n_minus_total_float": float(Fraction(spec.n) - total),
        "cropped_outside_board_mass": str(cropped_mass),
        "d4_symmetric": sym_ok,
        "rects": board_rects,
    }


def half_extent(t: Fraction) -> Fraction:
    """Exact half-extent rho(t) = (cos theta + sin theta)/2 for t = tan(theta/2)."""
    return (1 + 2 * t - t * t) / (2 * (1 + t * t))


def cos_sin_from_t(t: Fraction) -> tuple[Fraction, Fraction]:
    """Exact rational (cos theta, sin theta) for t = tan(theta/2)."""
    denom = 1 + t * t
    return (1 - t * t) / denom, (2 * t) / denom


def verify_angular_bin_inscribed_square(a: Fraction, b: Fraction) -> dict[str, Any]:
    """Verify exact inscribed-square core lemma B = 1 - 2z on tangent bin [a, b]."""
    if a < 0 or b <= a:
        return {"ok": False, "error": "INVALID_BIN"}
    m = (a + b) / 2
    z1 = (m - a) / (1 + a * m)
    z2 = (b - m) / (1 + b * m)
    z = max(z1, z2)
    b_side = 1 - 2 * z
    lhs = b_side * (1 + 2 * z - z * z)
    rhs = 1 + z * z
    ok = (0 < b_side < 1) and (lhs < rhs)
    return {"ok": ok, "m": m, "z": z, "B": b_side}


def verify_angular_cover(intervals: list[tuple[Fraction, Fraction]]) -> dict[str, Any]:
    """Verify exact contiguity of half-angle tangent intervals over [0, sqrt(2)-1]."""
    if not intervals:
        return {"ok": False, "error": "EMPTY_COVER"}
    if intervals[0][0] > 0:
        return {"ok": False, "error": "DOES_NOT_START_AT_ZERO"}
    prev_b = intervals[0][0]
    for idx, (a, b) in enumerate(intervals):
        if b <= a:
            return {"ok": False, "error": f"DEGENERATE_INTERVAL:{idx}"}
        if a > prev_b:
            return {"ok": False, "error": f"ANGULAR_GAP:{idx}"}
        prev_b = max(prev_b, b)
    if (1 + prev_b) ** 2 < 2:
        return {"ok": False, "error": "DOES_NOT_REACH_SQRT2_MINUS_1"}
    return {"ok": True, "count": len(intervals), "end_t": str(prev_b)}


def unit_square_vertices(
    cx: Fraction, cy: Fraction, t: Fraction
) -> list[tuple[Fraction, Fraction]]:
    """CCW exact vertices of the unit square centered at (cx, cy) with t = tan(theta/2)."""
    c, s = cos_sin_from_t(t)
    h = Fraction(1, 2)
    local = [(h, -h), (h, h), (-h, h), (-h, -h)]
    return [(cx + c * u - s * v, cy + s * u + c * v) for u, v in local]


def inscribed_square_vertices(
    cx: Fraction, cy: Fraction, t0: Fraction, side_b: Fraction
) -> list[tuple[Fraction, Fraction]]:
    """CCW exact vertices of a square of side side_b at (cx, cy), angle t0."""
    c, s = cos_sin_from_t(t0)
    h = side_b / 2
    local = [(h, -h), (h, h), (-h, h), (-h, -h)]
    return [(cx + c * u - s * v, cy + s * u + c * v) for u, v in local]


def octagon_vertices(
    cx: Fraction, cy: Fraction, t0: Fraction, eps: Fraction
) -> list[tuple[Fraction, Fraction]]:
    """CCW exact vertices of common octagon Q = {|u|+eps|v|<=1/2, |v|+eps|u|<=1/2}."""
    if eps < 0 or eps >= 1:
        raise ValueError(f"invalid eps={eps}")
    c, s = cos_sin_from_t(t0)
    h = Fraction(1, 2)
    d = Fraction(1, 2) / (1 + eps)
    local = [
        (h, Fraction(0)),
        (d, d),
        (Fraction(0), h),
        (-d, d),
        (-h, Fraction(0)),
        (-d, -d),
        (Fraction(0), -h),
        (d, -d),
    ]
    return [(cx + c * u - s * v, cy + s * u + c * v) for u, v in local]


def _clip_halfplane(
    poly: list[tuple[Fraction, Fraction]],
    axis: int,
    bound: Fraction,
    *,
    keep_ge: bool,
) -> list[tuple[Fraction, Fraction]]:
    if not poly:
        return []
    out: list[tuple[Fraction, Fraction]] = []
    n = len(poly)
    for i in range(n):
        p1 = poly[i]
        p2 = poly[(i + 1) % n]
        v1 = p1[axis]
        v2 = p2[axis]
        in1 = (v1 >= bound) if keep_ge else (v1 <= bound)
        in2 = (v2 >= bound) if keep_ge else (v2 <= bound)
        if in1:
            out.append(p1)
        if in1 != in2:
            t = (bound - v1) / (v2 - v1)
            other = 1 - axis
            o_val = p1[other] + t * (p2[other] - p1[other])
            inter = (bound, o_val) if axis == 0 else (o_val, bound)
            out.append(inter)
    return out


def clip_polygon_to_rect(
    poly: list[tuple[Fraction, Fraction]],
    x0: Fraction,
    y0: Fraction,
    x1: Fraction,
    y1: Fraction,
) -> list[tuple[Fraction, Fraction]]:
    """Exact Sutherland-Hodgman clipping of a polygon to [x0, x1] x [y0, y1]."""
    p = _clip_halfplane(poly, 0, x0, keep_ge=True)
    p = _clip_halfplane(p, 0, x1, keep_ge=False)
    p = _clip_halfplane(p, 1, y0, keep_ge=True)
    return _clip_halfplane(p, 1, y1, keep_ge=False)


def polygon_area(poly: list[tuple[Fraction, Fraction]]) -> Fraction:
    """Exact shoelace area of a simple polygon."""
    if len(poly) < 3:
        return Fraction(0)
    acc = Fraction(0)
    n = len(poly)
    for i in range(n):
        x1, y1 = poly[i]
        x2, y2 = poly[(i + 1) % n]
        acc += x1 * y2 - x2 * y1
    return abs(acc) / 2


def exact_capture(
    rects: list[ExpandedRect],
    poly: list[tuple[Fraction, Fraction]],
) -> Fraction:
    """Exact rational mass captured by polygon poly from expanded rectangles."""
    if len(poly) < 3:
        return Fraction(0)
    px0 = min(p[0] for p in poly)
    px1 = max(p[0] for p in poly)
    py0 = min(p[1] for p in poly)
    py1 = max(p[1] for p in poly)
    total = Fraction(0)
    for r in rects:
        if r.x1 <= px0 or r.x0 >= px1 or r.y1 <= py0 or r.y0 >= py1:
            continue
        clipped = clip_polygon_to_rect(poly, r.x0, r.y0, r.x1, r.y1)
        if len(clipped) >= 3:
            total += r.density * polygon_area(clipped)
    return total


def check_unit_square_legal(cx: Fraction, cy: Fraction, t: Fraction, side: Fraction) -> bool:
    """Exact check that rotated unit square at (cx, cy, t) lies inside [0, side]^2."""
    verts = unit_square_vertices(cx, cy, t)
    return all(0 <= vx <= side and 0 <= vy <= side for vx, vy in verts)


# --- Exact derivation rules ---


def check_deletion(
    n: int,
    m: int,
    *,
    premise_val: Fraction,
    premise_strict: bool,
    claimed_val: Fraction,
    claimed_strict: bool,
) -> dict[str, Any]:
    """Check deletion monotonicity: m <= n => s(m) <= s(n)."""
    errors: list[str] = []
    if not (1 <= m <= n):
        errors.append("INVALID_DELETION_ORDER")
    if claimed_val > premise_val:
        errors.append("CLAIMED_EXCEEDS_PREMISE")
    if claimed_val == premise_val and claimed_strict and not premise_strict:
        errors.append("STRICT_FROM_NONSTRICT")
    return {"ok": len(errors) == 0, "errors": errors, "rule": "deletion", "n": n, "m": m}


def check_border(
    n: int,
    m: int,
    t: int,
    *,
    premise_val: Fraction,
    premise_strict: bool,
    claimed_val: Fraction,
    claimed_strict: bool,
) -> dict[str, Any]:
    """Check t-layer integer border: k=isqrt(n), m<=n+(k+t)^2-k^2 => s(n)>=s(m)-t."""
    errors: list[str] = []
    if n < 1 or m < 1 or t < 1:
        errors.append("INVALID_BORDER_PARAMS")
    k = math.isqrt(n) if n >= 1 else 0
    max_m = n + (k + t) ** 2 - k * k
    if m > max_m:
        errors.append("BORDER_COUNT_EXCEEDS_MAX")
    rhs = premise_val - t
    if claimed_val > rhs:
        errors.append("CLAIMED_EXCEEDS_BORDER_RHS")
    if claimed_val == rhs and claimed_strict and not premise_strict:
        errors.append("STRICT_FROM_NONSTRICT")
    return {
        "ok": len(errors) == 0,
        "errors": errors,
        "rule": "border",
        "n": n,
        "m": m,
        "t": t,
        "k": k,
        "max_m": max_m,
    }


def check_tiling(
    n: int,
    m: int,
    q: int,
    *,
    premise_val: Fraction,
    premise_strict: bool,
    claimed_val: Fraction,
    claimed_strict: bool,
) -> dict[str, Any]:
    """Check q-fold tiling: s(q^2 n) <= q s(n), so m <= q^2 n => s(n) >= s(m)/q."""
    errors: list[str] = []
    if n < 1 or m < 1 or q < 2:
        errors.append("INVALID_TILING_PARAMS")
    if m > q * q * n:
        errors.append("TILING_COUNT_EXCEEDS_MAX")
    rhs = premise_val / q
    if claimed_val > rhs:
        errors.append("CLAIMED_EXCEEDS_TILING_RHS")
    if claimed_val == rhs and claimed_strict and not premise_strict:
        errors.append("STRICT_FROM_NONSTRICT")
    return {"ok": len(errors) == 0, "errors": errors, "rule": "tiling", "n": n, "m": m, "q": q}


def check_periodic_array(
    *,
    k_sub: int,
    m_rows: int,
    beta: Fraction,
    corner: list[list[int]],
    wall: list[list[int]],
    unit_scale: Fraction,
) -> dict[str, Any]:
    """Exact premise checker for Karakuş-style periodic corner-and-wall density arrays."""
    errors: list[str] = []
    if len(corner) != m_rows or any(len(row) != m_rows for row in corner):
        errors.append("CORNER_SHAPE_MISMATCH")
    if len(wall) != m_rows or any(len(row) != k_sub for row in wall):
        errors.append("WALL_SHAPE_MISMATCH")
    if errors:
        return {"ok": False, "errors": errors}

    if any(v < 0 for row in corner for v in row) or any(v < 0 for row in wall for v in row):
        errors.append("NEGATIVE_CELL_DENSITY")

    for i in range(m_rows):
        for j in range(i + 1, m_rows):
            if corner[i][j] != corner[j][i]:
                errors.append("CORNER_NOT_SYMMETRIC")
                break
        if "CORNER_NOT_SYMMETRIC" in errors:
            break

    for i in range(m_rows):
        if wall[i] != list(reversed(wall[i])):
            errors.append("WALL_ROW_NOT_REVERSAL_INVARIANT")
            break

    cell_area = Fraction(1, k_sub * k_sub)
    t_band = Fraction(m_rows, k_sub)
    wall_mass = sum(sum(row) for row in wall) * unit_scale * cell_area
    if wall_mass != t_band:
        errors.append("WALL_PERIOD_MASS_NE_T")

    corner_mass = sum(sum(row) for row in corner) * unit_scale * cell_area
    r_supp = t_band + Fraction(3, 2)
    saving = 4 * (t_band * t_band - corner_mass - r_supp * r_supp * beta)

    # Row cumulative surpluses E_i for upright 1x1 wall tiles at depth i/K.
    row_avg = [Fraction(sum(row), k_sub) * unit_scale for row in wall]
    e_vals: list[Fraction] = []
    for i in range(m_rows):
        s_val = Fraction(0)
        for d in range(k_sub):
            idx = i + d
            s_val += row_avg[idx] if idx < m_rows else Fraction(1)
        e_i = s_val / k_sub - 1
        e_vals.append(e_i)
        if e_i < 0:
            errors.append(f"NEGATIVE_E_ROW:{i}")

    return {
        "ok": len(errors) == 0,
        "errors": errors,
        "T": str(t_band),
        "wall_mass": str(wall_mass),
        "corner_mass": str(corner_mass),
        "saving": str(saving),
        "min_E": str(min(e_vals)),
    }
