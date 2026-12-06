"""Clean-room exact rational verifier for Joost de Winter's n=264 certificate (#1127 Part 2).

Uses Python standard library only (`fractions.Fraction`, `decimal.Decimal`, etc.).
Implements two independent exact geometric methods sharing only the certificate parser:
  - Method A: Separating-axis theorem on unit-square centres and edge directions,
    deciding all 1,056 wall inequalities and all 34,716 unordered pairs with no
    bounding-box filter and no numerical tolerance.
  - Method B: Exact Sutherland-Hodgman convex polygon clipping on corners in `Fraction`,
    checking exact intersection area == 0 on every pair and exact corner containment
    on every wall.

Also validates exact identity between `n264.cert` and `n264.yaml`, computes exact
uniform contraction factor lambda*, and runs self-tests plus sharp positive and
negative controls.
"""

from __future__ import annotations

import hashlib
import json
import math
import re
import sys
import time
from dataclasses import dataclass
from decimal import ROUND_CEILING, Decimal, localcontext
from fractions import Fraction
from pathlib import Path
from typing import Any

HALF = Fraction(1, 2)
RATIONAL_RE = re.compile(r"^-?[0-9]+(?:/[1-9][0-9]*)?$")
INT_RE = re.compile(r"^[0-9]+$")


@dataclass(frozen=True)
class CertRow:
    """One parsed row `(x, y, t)` from an `evand-cert` file."""

    index: int
    x: Fraction
    y: Fraction
    t: Fraction


@dataclass(frozen=True)
class CertData:
    """Parsed certificate payload and provenance metadata."""

    sha256: str
    byte_length: int
    comment_lines: tuple[str, ...]
    n: int
    side: Fraction
    rows: tuple[CertRow, ...]
    integer_scalar_count: int
    fraction_scalar_count: int
    unreduced_scalar_count: int


@dataclass(frozen=True)
class SquareGeom:
    """Exact unit square represented by centre `(x, y)` and orthonormal basis `(u, v)`."""

    index: int
    x: Fraction
    y: Fraction
    ux: Fraction
    uy: Fraction
    vx: Fraction
    vy: Fraction
    half_extent: Fraction


@dataclass(frozen=True)
class MethodAResult:
    """Exact wall and pair decision from Method A (separating axes)."""

    wall_count: int
    wall_violations: tuple[dict[str, Any], ...]
    wall_zero_contacts: tuple[dict[str, Any], ...]
    min_positive_wall: dict[str, Any] | None
    x_min: Fraction
    x_max: Fraction
    y_min: Fraction
    y_max: Fraction
    pair_count: int
    pair_overlaps: tuple[dict[str, Any], ...]
    pair_touching: tuple[dict[str, Any], ...]
    min_margin: Fraction
    min_margin_pair: tuple[int, int]
    min_positive_margin: Fraction | None
    min_positive_margin_pair: tuple[int, int] | None
    margins_by_decade: dict[str, int]
    near_pair_count_1e8: int
    unit_norm_ok: bool
    distinct_square_count: int
    lambda_star: Fraction
    lambda_binding_pair: tuple[int, int]
    contraction_margin: Fraction


@dataclass(frozen=True)
class MethodBResult:
    """Exact wall and pair decision from Method B (corner bounds and polygon clipping)."""

    wall_count: int
    wall_violations: tuple[dict[str, Any], ...]
    wall_clearances_match_a: bool
    pair_count: int
    clipped_pairs: int
    aabb_disjoint_pairs: int
    pair_overlaps: tuple[dict[str, Any], ...]
    all_pairs_agreed_with_a: bool


def parse_rational_token(token: str) -> tuple[Fraction, bool, bool]:
    """Parse a strict rational token `p` or `p/q` (`q > 0`).

    Returns `(value, is_integer_form, is_reduced)`.
    """
    if not RATIONAL_RE.fullmatch(token):
        raise ValueError(f"invalid rational token: {token!r}")
    if "/" not in token:
        return Fraction(int(token), 1), True, True
    num_s, den_s = token.split("/", 1)
    num = int(num_s)
    den = int(den_s)
    reduced = math.gcd(abs(num), den) == 1
    return Fraction(num, den), False, reduced


def parse_cert_bytes(raw: bytes, expected_n: int | None = None) -> CertData:
    """Parse an ASCII `evand-cert` byte stream strictly."""
    try:
        text = raw.decode("ascii")
    except UnicodeDecodeError as exc:
        raise ValueError(f"certificate is not valid ASCII: {exc}") from exc

    sha256 = hashlib.sha256(raw).hexdigest()
    comments: list[str] = []
    data_lines: list[str] = []
    for raw_line in text.splitlines():
        stripped = raw_line.strip()
        if not stripped:
            continue
        if stripped.startswith("#"):
            comments.append(raw_line)
        else:
            data_lines.append(stripped)

    if not data_lines:
        raise ValueError("missing header line")

    header_tokens = data_lines[0].split()
    if len(header_tokens) != 2:
        raise ValueError(f"header must have 2 tokens, got {len(header_tokens)}")
    if not INT_RE.fullmatch(header_tokens[0]):
        raise ValueError(f"invalid square count token: {header_tokens[0]!r}")
    n = int(header_tokens[0])
    if n <= 0:
        raise ValueError(f"square count must be positive, got {n}")
    if expected_n is not None and n != expected_n:
        raise ValueError(f"expected n={expected_n}, got n={n}")

    side, s_is_int, s_is_red = parse_rational_token(header_tokens[1])
    if side <= 0:
        raise ValueError(f"container side must be positive, got {side}")

    int_count = 1 if s_is_int else 0
    frac_count = 0 if s_is_int else 1
    unred_count = 0 if s_is_red else 1

    row_lines = data_lines[1:]
    if len(row_lines) != n:
        raise ValueError(f"expected {n} square rows, found {len(row_lines)}")

    rows: list[CertRow] = []
    for idx, line in enumerate(row_lines, start=1):
        tokens = line.split()
        if len(tokens) != 3:
            raise ValueError(f"row {idx}: expected 3 tokens, got {len(tokens)}")
        x, xi, xr = parse_rational_token(tokens[0])
        y, yi, yr = parse_rational_token(tokens[1])
        t, ti, tr = parse_rational_token(tokens[2])
        for is_int, is_red in ((xi, xr), (yi, yr), (ti, tr)):
            if is_int:
                int_count += 1
            else:
                frac_count += 1
            if not is_red:
                unred_count += 1
        rows.append(CertRow(index=idx, x=x, y=y, t=t))

    return CertData(
        sha256=sha256,
        byte_length=len(raw),
        comment_lines=tuple(comments),
        n=n,
        side=side,
        rows=tuple(rows),
        integer_scalar_count=int_count,
        fraction_scalar_count=frac_count,
        unreduced_scalar_count=unred_count,
    )


def frac_to_decimal_str(value: Fraction, places: int = 36) -> str:
    """Render an exact Fraction to a fixed-precision decimal string."""
    with localcontext() as ctx:
        ctx.prec = max(places + 30, 80)
        dec = Decimal(value.numerator) / Decimal(value.denominator)
        return f"{dec:.{places}f}"


def frac_ceil_decimal_str(value: Fraction, places: int) -> str:
    """Compute the exact decimal ceiling of a Fraction at `places` decimal places."""
    scale = 10**places
    scaled = value * scale
    num = scaled.numerator
    den = scaled.denominator
    ceil_int = (num + den - 1) // den if num >= 0 else num // den
    with localcontext() as ctx:
        ctx.prec = max(places + 30, 60)
        q = Decimal(10) ** (-places)
        return str((Decimal(ceil_int) / Decimal(scale)).quantize(q, rounding=ROUND_CEILING))


def frac_to_float_str(value: Fraction, sig: int = 12) -> str:
    """Format a Fraction in compact scientific or fixed notation for reporting."""
    if value == 0:
        return "0"
    with localcontext() as ctx:
        ctx.prec = max(sig + 20, 40)
        dec = Decimal(value.numerator) / Decimal(value.denominator)
        return f"{dec:.{sig}g}"


def build_squares_method_a(rows: tuple[CertRow, ...]) -> tuple[list[SquareGeom], bool]:
    """Construct exact unit squares from half-angle tangents and verify unit norm."""
    squares: list[SquareGeom] = []
    unit_ok = True
    for row in rows:
        t2 = row.t * row.t
        denom = 1 + t2
        ux = (1 - t2) / denom
        uy = (2 * row.t) / denom
        vx = -uy
        vy = ux
        if ux * ux + uy * uy != 1 or vx * vx + vy * vy != 1 or ux * vx + uy * vy != 0:
            unit_ok = False
        half_ext = (abs(ux) + abs(uy)) * HALF
        squares.append(
            SquareGeom(
                index=row.index,
                x=row.x,
                y=row.y,
                ux=ux,
                uy=uy,
                vx=vx,
                vy=vy,
                half_extent=half_ext,
            )
        )
    return squares, unit_ok


def square_corners_exact(sq: SquareGeom) -> tuple[tuple[Fraction, Fraction], ...]:
    """Return the four exact vertices in counter-clockwise order."""
    hx_u = sq.ux * HALF
    hy_u = sq.uy * HALF
    hx_v = sq.vx * HALF
    hy_v = sq.vy * HALF
    return (
        (sq.x - hx_u - hx_v, sq.y - hy_u - hy_v),
        (sq.x + hx_u - hx_v, sq.y + hy_u - hy_v),
        (sq.x + hx_u + hx_v, sq.y + hy_u + hy_v),
        (sq.x - hx_u + hx_v, sq.y - hy_u + hy_v),
    )


def decide_method_a(
    side: Fraction, rows: tuple[CertRow, ...]
) -> tuple[MethodAResult, dict[tuple[int, str], Fraction]]:
    """Run Method A: exact Fraction separating-axis check on all walls and all pairs."""
    squares, unit_ok = build_squares_method_a(rows)

    wall_clearances: dict[tuple[int, str], Fraction] = {}
    wall_violations: list[dict[str, Any]] = []
    wall_zero_contacts: list[dict[str, Any]] = []
    min_pos_wall_val: Fraction | None = None
    min_pos_wall_info: dict[str, Any] | None = None

    x_min = squares[0].x - squares[0].half_extent
    x_max = squares[0].x + squares[0].half_extent
    y_min = squares[0].y - squares[0].half_extent
    y_max = squares[0].y + squares[0].half_extent

    for sq in squares:
        sq_xmin = sq.x - sq.half_extent
        sq_xmax = sq.x + sq.half_extent
        sq_ymin = sq.y - sq.half_extent
        sq_ymax = sq.y + sq.half_extent
        x_min = min(x_min, sq_xmin)
        x_max = max(x_max, sq_xmax)
        y_min = min(y_min, sq_ymin)
        y_max = max(y_max, sq_ymax)

        checks = (
            ("left", sq_xmin),
            ("right", side - sq_xmax),
            ("bottom", sq_ymin),
            ("top", side - sq_ymax),
        )
        for wall_name, clr in checks:
            wall_clearances[(sq.index, wall_name)] = clr
            if clr < 0:
                wall_violations.append(
                    {
                        "square": sq.index,
                        "wall": wall_name,
                        "clearance_approx": frac_to_float_str(clr),
                    }
                )
            elif clr == 0:
                wall_zero_contacts.append({"square": sq.index, "wall": wall_name})
            elif min_pos_wall_val is None or clr < min_pos_wall_val:
                min_pos_wall_val = clr
                min_pos_wall_info = {
                    "square": sq.index,
                    "wall": wall_name,
                    "clearance_approx": frac_to_float_str(clr),
                    "clearance_exact": f"{clr.numerator}/{clr.denominator}",
                }

    distinct_sets = {frozenset(square_corners_exact(sq)) for sq in squares}

    pair_count = 0
    pair_overlaps: list[dict[str, Any]] = []
    pair_touching: list[dict[str, Any]] = []
    min_margin: Fraction | None = None
    min_margin_pair: tuple[int, int] = (0, 0)
    min_pos_margin: Fraction | None = None
    min_pos_margin_pair: tuple[int, int] | None = None
    near_1e8 = 0
    decade_counts: dict[str, int] = {
        "negative": 0,
        "exact_zero": 0,
        "lt_1e-50": 0,
        "1e-50_to_1e-30": 0,
        "1e-30_to_1e-20": 0,
        "1e-20_to_1e-10": 0,
        "1e-10_to_1e-8": 0,
        "1e-8_to_1e-5": 0,
        "ge_1e-5": 0,
    }
    thresh_1e50 = Fraction(1, 10**50)
    thresh_1e30 = Fraction(1, 10**30)
    thresh_1e20 = Fraction(1, 10**20)
    thresh_1e10 = Fraction(1, 10**10)
    thresh_1e8 = Fraction(1, 10**8)
    thresh_1e5 = Fraction(1, 10**5)

    # Exact uniform contraction factor lambda* over all pairs (centres scaled by lambda).
    lambda_star = Fraction(0)
    lambda_binding_pair = (0, 0)

    n = len(squares)
    for i in range(n):
        si = squares[i]
        for j in range(i + 1, n):
            sj = squares[j]
            pair_count += 1
            dx = sj.x - si.x
            dy = sj.y - si.y

            # Dot products between basis vectors of i and j.
            # Note: u_i . u_j = v_i . v_j and u_i . v_j = -(v_i . u_j).
            c_rel = abs(si.ux * sj.ux + si.uy * sj.uy)
            s_rel = abs(si.ux * sj.vx + si.uy * sj.vy)
            # Required centre projection along any of the 4 edge axes is identical:
            # 1/2 + (|a . u_o| + |a . v_o|) / 2 = (1 + c_rel + s_rel) / 2.
            req = (1 + c_rel + s_rel) * HALF

            # Projections of centre difference onto all four axes: u_i, v_i, u_j, v_j.
            p1 = abs(si.ux * dx + si.uy * dy)
            p2 = abs(si.vx * dx + si.vy * dy)
            p3 = abs(sj.ux * dx + sj.uy * dy)
            p4 = abs(sj.vx * dx + sj.vy * dy)
            max_proj = max(p1, p2, p3, p4)

            margin = max_proj - req
            if max_proj > 0:
                pair_lambda = req / max_proj
                if pair_lambda > lambda_star:
                    lambda_star = pair_lambda
                    lambda_binding_pair = (si.index, sj.index)
            else:
                # Identical centres: cannot be separated by any positive scaling.
                lambda_star = Fraction(10**9)
                lambda_binding_pair = (si.index, sj.index)

            if min_margin is None or margin < min_margin:
                min_margin = margin
                min_margin_pair = (si.index, sj.index)

            if margin < 0:
                decade_counts["negative"] += 1
                pair_overlaps.append(
                    {
                        "pair": [si.index, sj.index],
                        "margin_approx": frac_to_float_str(margin),
                    }
                )
            elif margin == 0:
                decade_counts["exact_zero"] += 1
                near_1e8 += 1
                pair_touching.append({"pair": [si.index, sj.index]})
            else:
                if min_pos_margin is None or margin < min_pos_margin:
                    min_pos_margin = margin
                    min_pos_margin_pair = (si.index, sj.index)
                if margin <= thresh_1e8:
                    near_1e8 += 1
                if margin < thresh_1e50:
                    decade_counts["lt_1e-50"] += 1
                elif margin < thresh_1e30:
                    decade_counts["1e-50_to_1e-30"] += 1
                elif margin < thresh_1e20:
                    decade_counts["1e-30_to_1e-20"] += 1
                elif margin < thresh_1e10:
                    decade_counts["1e-20_to_1e-10"] += 1
                elif margin <= thresh_1e8:
                    decade_counts["1e-10_to_1e-8"] += 1
                elif margin < thresh_1e5:
                    decade_counts["1e-8_to_1e-5"] += 1
                else:
                    decade_counts["ge_1e-5"] += 1

    assert min_margin is not None

    # Exact side after uniform contraction of centres by lambda* (keeping square sizes = 1):
    if lambda_star <= 1:
        cx_min = min(lambda_star * sq.x - sq.half_extent for sq in squares)
        cx_max = max(lambda_star * sq.x + sq.half_extent for sq in squares)
        cy_min = min(lambda_star * sq.y - sq.half_extent for sq in squares)
        cy_max = max(lambda_star * sq.y + sq.half_extent for sq in squares)
        contracted_side = max(cx_max - cx_min, cy_max - cy_min)
        contraction_margin = side - contracted_side
    else:
        contraction_margin = Fraction(0)

    result = MethodAResult(
        wall_count=len(wall_clearances),
        wall_violations=tuple(wall_violations),
        wall_zero_contacts=tuple(wall_zero_contacts),
        min_positive_wall=min_pos_wall_info,
        x_min=x_min,
        x_max=x_max,
        y_min=y_min,
        y_max=y_max,
        pair_count=pair_count,
        pair_overlaps=tuple(pair_overlaps),
        pair_touching=tuple(pair_touching),
        min_margin=min_margin,
        min_margin_pair=min_margin_pair,
        min_positive_margin=min_pos_margin,
        min_positive_margin_pair=min_pos_margin_pair,
        margins_by_decade=decade_counts,
        near_pair_count_1e8=near_1e8,
        unit_norm_ok=unit_ok,
        distinct_square_count=len(distinct_sets),
        lambda_star=lambda_star,
        lambda_binding_pair=lambda_binding_pair,
        contraction_margin=contraction_margin,
    )
    return result, wall_clearances


def clip_polygon_area_twice(
    subject: tuple[tuple[Fraction, Fraction], ...],
    clipper: tuple[tuple[Fraction, Fraction], ...],
) -> Fraction:
    """Return twice the exact intersection area of two CCW convex polygons."""
    poly: list[tuple[Fraction, Fraction]] = list(subject)
    m = len(clipper)
    for k in range(m):
        if not poly:
            return Fraction(0)
        ax, ay = clipper[k]
        bx, by = clipper[(k + 1) % m]
        ex = bx - ax
        ey = by - ay

        next_poly: list[tuple[Fraction, Fraction]] = []
        prev_pt = poly[-1]
        prev_val = ex * (prev_pt[1] - ay) - ey * (prev_pt[0] - ax)
        for curr_pt in poly:
            curr_val = ex * (curr_pt[1] - ay) - ey * (curr_pt[0] - ax)
            if (prev_val < 0 < curr_val) or (curr_val < 0 < prev_val):
                frac = prev_val / (prev_val - curr_val)
                ix = prev_pt[0] + frac * (curr_pt[0] - prev_pt[0])
                iy = prev_pt[1] + frac * (curr_pt[1] - prev_pt[1])
                next_poly.append((ix, iy))
            if curr_val >= 0:
                next_poly.append(curr_pt)
            prev_pt = curr_pt
            prev_val = curr_val
        poly = next_poly

    if len(poly) < 3:
        return Fraction(0)
    twice_area = Fraction(0)
    p_len = len(poly)
    for k in range(p_len):
        x1, y1 = poly[k]
        x2, y2 = poly[(k + 1) % p_len]
        twice_area += x1 * y2 - y1 * x2
    return abs(twice_area)


def decide_method_b(
    side: Fraction,
    rows: tuple[CertRow, ...],
    method_a_walls: dict[tuple[int, str], Fraction],
    method_a_overlaps: set[tuple[int, int]],
) -> MethodBResult:
    """Run Method B: independent corner construction, corner wall checks, exact clipping."""
    polys: list[
        tuple[
            int,
            tuple[tuple[Fraction, Fraction], ...],
            tuple[Fraction, Fraction, Fraction, Fraction],
        ]
    ] = []
    wall_violations: list[dict[str, Any]] = []
    walls_match = True

    for row in rows:
        # Independent corner construction directly from `(x, y, t)`.
        d = 1 + row.t * row.t
        c = (1 - row.t * row.t) / d
        s = (2 * row.t) / d
        corners = (
            (row.x + (-c + s) * HALF, row.y + (-s - c) * HALF),
            (row.x + (c + s) * HALF, row.y + (s - c) * HALF),
            (row.x + (c - s) * HALF, row.y + (s + c) * HALF),
            (row.x + (-c - s) * HALF, row.y + (-s + c) * HALF),
        )
        xs = [pt[0] for pt in corners]
        ys = [pt[1] for pt in corners]
        xmin, xmax = min(xs), max(xs)
        ymin, ymax = min(ys), max(ys)

        b_checks = (
            ("left", xmin),
            ("right", side - xmax),
            ("bottom", ymin),
            ("top", side - ymax),
        )
        for wall_name, clr in b_checks:
            if method_a_walls[(row.index, wall_name)] != clr:
                walls_match = False
            if clr < 0:
                wall_violations.append(
                    {
                        "square": row.index,
                        "wall": wall_name,
                        "clearance_approx": frac_to_float_str(clr),
                    }
                )
        polys.append((row.index, corners, (xmin, xmax, ymin, ymax)))

    pair_count = 0
    clipped_pairs = 0
    aabb_disjoint = 0
    overlaps: list[dict[str, Any]] = []
    b_overlap_set: set[tuple[int, int]] = set()

    n = len(polys)
    for i in range(n):
        idx_i, poly_i, (xmin_i, xmax_i, ymin_i, ymax_i) = polys[i]
        for j in range(i + 1, n):
            idx_j, poly_j, (xmin_j, xmax_j, ymin_j, ymax_j) = polys[j]
            pair_count += 1
            if xmax_i <= xmin_j or xmax_j <= xmin_i or ymax_i <= ymin_j or ymax_j <= ymin_i:
                aabb_disjoint += 1
                continue
            clipped_pairs += 1
            twice_area = clip_polygon_area_twice(poly_j, poly_i)
            if twice_area > 0:
                b_overlap_set.add((idx_i, idx_j))
                overlaps.append(
                    {
                        "pair": [idx_i, idx_j],
                        "area_approx": frac_to_float_str(twice_area * HALF),
                    }
                )

    return MethodBResult(
        wall_count=4 * n,
        wall_violations=tuple(wall_violations),
        wall_clearances_match_a=walls_match,
        pair_count=pair_count,
        clipped_pairs=clipped_pairs,
        aabb_disjoint_pairs=aabb_disjoint,
        pair_overlaps=tuple(overlaps),
        all_pairs_agreed_with_a=(b_overlap_set == method_a_overlaps),
    )


def verify_yaml_matches_cert(yaml_path: Path, cert: CertData) -> dict[str, Any]:
    """Parse `n264.yaml` using standard library only and verify exact equality with `cert`."""
    raw = yaml_path.read_bytes()
    sha256 = hashlib.sha256(raw).hexdigest()
    text = raw.decode("utf-8")

    n_val: int | None = None
    side_val: Fraction | None = None
    square_size_val: Fraction | None = None
    squares_parsed: list[tuple[int, Fraction, Fraction, Fraction, Fraction]] = []

    lines = text.splitlines()
    i = 0
    while i < len(lines):
        line = lines[i].strip()
        if line.startswith("n: "):
            n_val = int(line.split(": ", 1)[1].strip("'\""))
        elif line.startswith("side: "):
            side_val, _, _ = parse_rational_token(line.split(": ", 1)[1].strip("'\""))
        elif line.startswith("square_size: "):
            square_size_val, _, _ = parse_rational_token(line.split(": ", 1)[1].strip("'\""))
        elif line.startswith("- id: "):
            sq_id = int(line.split(": ", 1)[1].strip())
            if (
                i + 6 >= len(lines)
                or lines[i + 1].strip() != "center:"
                or lines[i + 4].strip() != "basis:"
            ):
                raise ValueError(f"unexpected YAML structure at square {sq_id}")
            cx, _, _ = parse_rational_token(
                lines[i + 2].strip().removeprefix("- ").strip("'\"")
            )
            cy, _, _ = parse_rational_token(
                lines[i + 3].strip().removeprefix("- ").strip("'\"")
            )
            bx, _, _ = parse_rational_token(
                lines[i + 5].strip().removeprefix("- ").strip("'\"")
            )
            by, _, _ = parse_rational_token(
                lines[i + 6].strip().removeprefix("- ").strip("'\"")
            )
            squares_parsed.append((sq_id, cx, cy, bx, by))
            i += 7
            continue
        i += 1

    cert_squares, _ = build_squares_method_a(cert.rows)
    mismatches: list[str] = []
    if n_val != cert.n:
        mismatches.append(f"n mismatch: yaml={n_val}, cert={cert.n}")
    if side_val != cert.side:
        mismatches.append("side mismatch")
    if square_size_val != Fraction(1):
        mismatches.append(f"square_size mismatch: {square_size_val}")
    if len(squares_parsed) != len(cert_squares):
        mismatches.append(
            f"square count mismatch: {len(squares_parsed)} vs {len(cert_squares)}"
        )
    else:
        for (sq_id, cx, cy, bx, by), csq in zip(squares_parsed, cert_squares, strict=True):
            if sq_id != csq.index:
                mismatches.append(f"id mismatch at {csq.index}: {sq_id}")
            if bx * bx + by * by != 1:
                mismatches.append(f"unit norm failed in yaml at {sq_id}")
            if (cx, cy, bx, by) != (csq.x, csq.y, csq.ux, csq.uy):
                mismatches.append(f"geometry mismatch at square {sq_id}")

    return {
        "path": yaml_path.name,
        "sha256": sha256,
        "bytes": len(raw),
        "parsed_squares": len(squares_parsed),
        "exact_match_with_cert": len(mismatches) == 0,
        "mismatches": mismatches,
    }


def describe_tilts(rows: tuple[CertRow, ...]) -> dict[str, Any]:
    """Summarize square orientations from half-angle tangents."""
    axis_aligned_zero = 0
    axis_aligned_pm1 = 0
    tilted_gt_0p01_deg = 0
    tilted_near_zero = 0
    max_reduced_deg = 0.0
    max_reduced_sq = 0
    for row in rows:
        if row.t == 0:
            axis_aligned_zero += 1
            continue
        if abs(row.t) == 1:
            axis_aligned_pm1 += 1
            continue
        theta_deg = math.degrees(2.0 * math.atan(float(row.t))) % 90.0
        reduced_deg = min(theta_deg, 90.0 - theta_deg)
        if reduced_deg > max_reduced_deg:
            max_reduced_deg = reduced_deg
            max_reduced_sq = row.index
        if reduced_deg > 0.01:
            tilted_gt_0p01_deg += 1
        elif reduced_deg < 1e-8:
            tilted_near_zero += 1
    return {
        "axis_aligned_t_zero": axis_aligned_zero,
        "axis_aligned_t_pm1": axis_aligned_pm1,
        "axis_aligned_total": axis_aligned_zero + axis_aligned_pm1,
        "non_axis_aligned_total": len(rows) - (axis_aligned_zero + axis_aligned_pm1),
        "tilted_gt_0p01_deg": tilted_gt_0p01_deg,
        "tilted_lt_1e-8_deg": tilted_near_zero,
        "max_reduced_tilt_deg": round(max_reduced_deg, 6),
        "max_reduced_tilt_square": max_reduced_sq,
    }


def run_selftests() -> dict[str, Any]:
    """Run synthetic unit tests verifying exact acceptance and refusal semantics."""
    eps = Fraction(1, 10**50)
    results: list[dict[str, Any]] = []

    def check_case(
        name: str,
        side: Fraction,
        rows: tuple[CertRow, ...],
        *,
        expect_ok: bool,
    ) -> None:
        res_a, walls_a = decide_method_a(side, rows)
        overlap_set_a = {
            (int(item["pair"][0]), int(item["pair"][1])) for item in res_a.pair_overlaps
        }
        res_b = decide_method_b(side, rows, walls_a, overlap_set_a)
        ok_a = res_a.unit_norm_ok and not res_a.wall_violations and not res_a.pair_overlaps
        ok_b = not res_b.wall_violations and not res_b.pair_overlaps
        passed = (
            ok_a == expect_ok
            and ok_b == expect_ok
            and res_b.wall_clearances_match_a
            and res_b.all_pairs_agreed_with_a
        )
        results.append(
            {"name": name, "expect_ok": expect_ok, "actual_ok": ok_a, "passed": passed}
        )

    # 1. Exact edge touch of two unit squares in [0, 2]^2.
    check_case(
        "two_touching_axis_aligned",
        Fraction(2),
        (CertRow(1, HALF, HALF, Fraction(0)), CertRow(2, Fraction(3, 2), HALF, Fraction(0))),
        expect_ok=True,
    )
    # 2. Overlap by 10^-50.
    check_case(
        "two_overlapping_1e-50",
        Fraction(2),
        (
            CertRow(1, HALF, HALF, Fraction(0)),
            CertRow(2, Fraction(3, 2) - eps, HALF, Fraction(0)),
        ),
        expect_ok=False,
    )
    # 3. Wall overshoot by 10^-50.
    check_case(
        "wall_overshoot_1e-50",
        Fraction(2) - eps,
        (CertRow(1, HALF, HALF, Fraction(0)), CertRow(2, Fraction(3, 2), HALF, Fraction(0))),
        expect_ok=False,
    )
    # 4. Exact 3-4-5 rotated squares touching along tilted edge (t = 1/3 -> c=4/5, s=3/5).
    t_345 = Fraction(1, 3)
    # half_extent = 7/10; place sq1 at (7/10, 7/10), sq2 shifted by u=(4/5, 3/5).
    check_case(
        "tilted_345_exact_touch",
        Fraction(3),
        (
            CertRow(1, Fraction(7, 10), Fraction(7, 10), t_345),
            CertRow(
                2, Fraction(7, 10) + Fraction(4, 5), Fraction(7, 10) + Fraction(3, 5), t_345
            ),
        ),
        expect_ok=True,
    )
    # 5. Tilted 3-4-5 squares overlapping by 10^-50.
    check_case(
        "tilted_345_overlap_1e-50",
        Fraction(3),
        (
            CertRow(1, Fraction(7, 10), Fraction(7, 10), t_345),
            CertRow(
                2,
                Fraction(7, 10) + Fraction(4, 5) - eps,
                Fraction(7, 10) + Fraction(3, 5),
                t_345,
            ),
        ),
        expect_ok=False,
    )
    # 6. Exact corner-to-corner touch of axis-aligned squares.
    check_case(
        "corner_to_corner_touch",
        Fraction(2),
        (
            CertRow(1, HALF, HALF, Fraction(0)),
            CertRow(2, Fraction(3, 2), Fraction(3, 2), Fraction(0)),
        ),
        expect_ok=True,
    )
    # 7. Reader refusal controls.
    bad_inputs = {
        "non_ascii": b"# bad \xe2\x80\x94 dash\n1 2\n1/2 1/2 0\n",
        "zero_denom": b"1 2\n1/0 1/2 0\n",
        "nan_token": b"1 2\nnan 1/2 0\n",
        "negative_side": b"1 -2\n1/2 1/2 0\n",
        "wrong_row_count": b"2 2\n1/2 1/2 0\n",
        "extra_token": b"1 2\n1/2 1/2 0 1\n",
    }
    for name, payload in bad_inputs.items():
        refused = False
        try:
            parse_cert_bytes(payload)
        except ValueError:
            refused = True
        results.append(
            {"name": f"reader_refuse_{name}", "expect_refused": True, "passed": refused}
        )

    all_ok = all(bool(item["passed"]) for item in results)
    return {
        "passed": sum(1 for r in results if r["passed"]),
        "total": len(results),
        "all_passed": all_ok,
        "cases": results,
    }


def run_controls(cert: CertData, res_a: MethodAResult) -> dict[str, Any]:
    """Run sharp negative and positive controls on the certificate itself."""
    controls: list[dict[str, Any]] = []
    eps = Fraction(1, 10**30)
    one_ulp = Fraction(1, cert.side.denominator)

    def eval_variant(
        name: str,
        side: Fraction,
        rows: tuple[CertRow, ...],
        *,
        expect_accept: bool,
    ) -> None:
        va, wa = decide_method_a(side, rows)
        ov_a = {(int(p["pair"][0]), int(p["pair"][1])) for p in va.pair_overlaps}
        vb = decide_method_b(side, rows, wa, ov_a)
        accepted_a = va.unit_norm_ok and not va.wall_violations and not va.pair_overlaps
        accepted_b = not vb.wall_violations and not vb.pair_overlaps
        as_expected = (
            accepted_a == expect_accept
            and accepted_b == expect_accept
            and vb.wall_clearances_match_a
            and vb.all_pairs_agreed_with_a
        )
        controls.append(
            {
                "name": name,
                "expect_accept": expect_accept,
                "accepted_a": accepted_a,
                "accepted_b": accepted_b,
                "methods_agree": vb.wall_clearances_match_a and vb.all_pairs_agreed_with_a,
                "wall_violations": len(va.wall_violations),
                "pair_overlaps": len(va.pair_overlaps),
                "min_margin_approx": frac_to_float_str(va.min_margin),
                "passed": as_expected,
            }
        )

    # C1: Side lowered by 10^-30 (must refuse on wall).
    eval_variant("side_minus_1e-30", cert.side - eps, cert.rows, expect_accept=False)

    # C1b: Side lowered by 6e-59, just past the exact 5e-59 top/right padding (must refuse).
    eval_variant(
        "side_minus_6e-59",
        cert.side - Fraction(6, 10**59),
        cert.rows,
        expect_accept=False,
    )

    # C2: Side lowered by 1 unit of its own denominator (2e-67 < 5e-59 padding).
    top_or_right_touch = any(c["wall"] in {"top", "right"} for c in res_a.wall_zero_contacts)
    eval_variant(
        "side_minus_1_denom_unit",
        cert.side - one_ulp,
        cert.rows,
        expect_accept=not top_or_right_touch,
    )

    # C3: Tightest pair closed past contact by 10^-30 along line of centres (must refuse).
    i_min, j_min = res_a.min_margin_pair
    ri = cert.rows[i_min - 1]
    rj = cert.rows[j_min - 1]
    # Scale relative vector by exact factor so max_proj shrinks below req by eps.
    sq_list, _ = build_squares_method_a(cert.rows)
    si = sq_list[i_min - 1]
    sj = sq_list[j_min - 1]
    dx = sj.x - si.x
    dy = sj.y - si.y
    c_rel = abs(si.ux * sj.ux + si.uy * sj.uy)
    s_rel = abs(si.ux * sj.vx + si.uy * sj.vy)
    req = (1 + c_rel + s_rel) * HALF
    max_proj = max(
        abs(si.ux * dx + si.uy * dy),
        abs(si.vx * dx + si.vy * dy),
        abs(sj.ux * dx + sj.uy * dy),
        abs(sj.vx * dx + sj.vy * dy),
    )
    # Scaling (dx, dy) by alpha = (req - eps) / max_proj yields exact margin -eps.
    alpha = (req - eps) / max_proj
    rows_pair_overlap = list(cert.rows)
    rows_pair_overlap[j_min - 1] = CertRow(
        index=rj.index,
        x=ri.x + alpha * dx,
        y=ri.y + alpha * dy,
        t=rj.t,
    )
    eval_variant(
        f"tightest_pair_{i_min}_{j_min}_overlap_1e-30",
        cert.side,
        tuple(rows_pair_overlap),
        expect_accept=False,
    )

    # C4: Duplicate square (row 264 replaced by copy of row 1).
    rows_dup = list(cert.rows)
    rows_dup[-1] = CertRow(index=cert.n, x=cert.rows[0].x, y=cert.rows[0].y, t=cert.rows[0].t)
    eval_variant("duplicate_row1_into_row264", cert.side, tuple(rows_dup), expect_accept=False)

    # C5: Negate tilt of most tilted square (must refuse).
    tilt_info = describe_tilts(cert.rows)
    tilt_sq = int(tilt_info["max_reduced_tilt_square"])
    rows_neg_one = list(cert.rows)
    rt = cert.rows[tilt_sq - 1]
    rows_neg_one[tilt_sq - 1] = CertRow(index=rt.index, x=rt.x, y=rt.y, t=-rt.t)
    eval_variant(
        f"negate_tilt_square_{tilt_sq}", cert.side, tuple(rows_neg_one), expect_accept=False
    )

    # C6: Uniform contraction by lambda* - 10^-30 (re-centred in box, must refuse on overlap).
    lam_below = res_a.lambda_star - eps
    rows_contracted = tuple(
        CertRow(index=r.index, x=lam_below * r.x, y=lam_below * r.y, t=r.t) for r in cert.rows
    )
    eval_variant(
        "uniform_contraction_below_lambda_star", cert.side, rows_contracted, expect_accept=False
    )

    # C7: Positive control — mirror image across x = S/2 (x -> S - x, t -> -t).
    rows_mirror = tuple(
        CertRow(index=r.index, x=cert.side - r.x, y=r.y, t=-r.t) for r in cert.rows
    )
    eval_variant("symmetry_mirror_x", cert.side, rows_mirror, expect_accept=True)

    # C8: Positive control — 180-degree rotation around box centre.
    rows_rot180 = tuple(
        CertRow(index=r.index, x=cert.side - r.x, y=cert.side - r.y, t=r.t) for r in cert.rows
    )
    eval_variant("symmetry_rot180", cert.side, rows_rot180, expect_accept=True)

    # C9: Positive control — reversed row order.
    rows_rev = tuple(
        CertRow(index=idx, x=r.x, y=r.y, t=r.t)
        for idx, r in enumerate(reversed(cert.rows), start=1)
    )
    eval_variant("row_order_reversed", cert.side, rows_rev, expect_accept=True)

    all_passed = all(bool(c["passed"]) for c in controls)
    return {
        "passed": sum(1 for c in controls if c["passed"]),
        "total": len(controls),
        "all_passed": all_passed,
        "top_or_right_touch": top_or_right_touch,
        "cases": controls,
    }


def main(argv: list[str]) -> int:
    """Entry point: verify `n264.cert`, `n264.yaml`, self-tests, and controls."""
    if len(argv) != 4:
        sys.stderr.write("usage: clean_verify_n264.py <n264.cert> <n264.yaml> <receipt.json>\n")
        return 2

    cert_path = Path(argv[1])
    yaml_path = Path(argv[2])
    out_path = Path(argv[3])

    t0 = time.monotonic()
    selftest = run_selftests()
    t_self = time.monotonic() - t0

    t1 = time.monotonic()
    raw_bytes = cert_path.read_bytes()
    cert = parse_cert_bytes(raw_bytes, expected_n=264)
    res_a, walls_a = decide_method_a(cert.side, cert.rows)
    overlap_set_a = {(int(p["pair"][0]), int(p["pair"][1])) for p in res_a.pair_overlaps}
    res_b = decide_method_b(cert.side, cert.rows, walls_a, overlap_set_a)
    yaml_check = verify_yaml_matches_cert(yaml_path, cert)
    tilts = describe_tilts(cert.rows)
    t_verify = time.monotonic() - t1

    t2 = time.monotonic()
    controls = run_controls(cert, res_a)
    t_ctrl = time.monotonic() - t2

    verdict_ok = (
        selftest["all_passed"]
        and res_a.unit_norm_ok
        and res_a.distinct_square_count == cert.n
        and not res_a.wall_violations
        and not res_a.pair_overlaps
        and not res_b.wall_violations
        and not res_b.pair_overlaps
        and res_b.wall_clearances_match_a
        and res_b.all_pairs_agreed_with_a
        and bool(yaml_check["exact_match_with_cert"])
        and controls["all_passed"]
    )

    x_extent = res_a.x_max - res_a.x_min
    y_extent = res_a.y_max - res_a.y_min
    ceil_12 = frac_ceil_decimal_str(cert.side, 12)
    ceil_12_gap = Fraction(ceil_12) - cert.side

    receipt: dict[str, Any] = {
        "verdict": "ACCEPT" if verdict_ok else "REFUSE",
        "cert_file": {
            "name": cert_path.name,
            "sha256": cert.sha256,
            "bytes": cert.byte_length,
            "comment_lines": list(cert.comment_lines),
            "n": cert.n,
            "integer_scalars": cert.integer_scalar_count,
            "fraction_scalars": cert.fraction_scalar_count,
            "unreduced_scalars": cert.unreduced_scalar_count,
        },
        "side": {
            "exact": f"{cert.side.numerator}/{cert.side.denominator}",
            "numerator_digits": len(str(cert.side.numerator)),
            "denominator_digits": len(str(cert.side.denominator)),
            "decimal_60": frac_to_decimal_str(cert.side, 60),
            "ceil_12": ceil_12,
            "ceil_12_gap_approx": frac_to_float_str(ceil_12_gap),
            "ceil_14": frac_ceil_decimal_str(cert.side, 14),
            "ceil_16": frac_ceil_decimal_str(cert.side, 16),
        },
        "method_a": {
            "unit_norm_ok": res_a.unit_norm_ok,
            "distinct_squares": res_a.distinct_square_count,
            "wall_count": res_a.wall_count,
            "wall_violations": list(res_a.wall_violations),
            "wall_zero_contacts": list(res_a.wall_zero_contacts),
            "min_positive_wall": res_a.min_positive_wall,
            "x_min_approx": frac_to_float_str(res_a.x_min),
            "side_minus_x_max_approx": frac_to_float_str(cert.side - res_a.x_max),
            "y_min_approx": frac_to_float_str(res_a.y_min),
            "side_minus_y_max_approx": frac_to_float_str(cert.side - res_a.y_max),
            "x_extent_gap_approx": frac_to_float_str(cert.side - x_extent),
            "y_extent_gap_approx": frac_to_float_str(cert.side - y_extent),
            "pair_count": res_a.pair_count,
            "pair_overlaps": list(res_a.pair_overlaps),
            "pair_touching_count": len(res_a.pair_touching),
            "pair_touching": list(res_a.pair_touching),
            "min_margin_approx": frac_to_float_str(res_a.min_margin),
            "min_margin_exact": f"{res_a.min_margin.numerator}/{res_a.min_margin.denominator}",
            "min_margin_pair": list(res_a.min_margin_pair),
            "min_positive_margin_approx": (
                frac_to_float_str(res_a.min_positive_margin)
                if res_a.min_positive_margin is not None
                else None
            ),
            "min_positive_margin_pair": (
                list(res_a.min_positive_margin_pair)
                if res_a.min_positive_margin_pair is not None
                else None
            ),
            "near_pair_count_1e8": res_a.near_pair_count_1e8,
            "margins_by_decade": res_a.margins_by_decade,
            "lambda_star_exact": (
                f"{res_a.lambda_star.numerator}/{res_a.lambda_star.denominator}"
            ),
            "one_minus_lambda_star_approx": frac_to_float_str(1 - res_a.lambda_star),
            "lambda_binding_pair": list(res_a.lambda_binding_pair),
            "contraction_margin_exact": (
                f"{res_a.contraction_margin.numerator}/{res_a.contraction_margin.denominator}"
            ),
            "contraction_margin_approx": frac_to_float_str(res_a.contraction_margin),
        },
        "method_b": {
            "wall_count": res_b.wall_count,
            "wall_violations": list(res_b.wall_violations),
            "wall_clearances_match_a": res_b.wall_clearances_match_a,
            "pair_count": res_b.pair_count,
            "clipped_pairs": res_b.clipped_pairs,
            "aabb_disjoint_pairs": res_b.aabb_disjoint_pairs,
            "pair_overlaps": list(res_b.pair_overlaps),
            "all_pairs_agreed_with_a": res_b.all_pairs_agreed_with_a,
        },
        "tilts": tilts,
        "yaml_consistency": yaml_check,
        "selftest": selftest,
        "controls": controls,
        "timings_wall_seconds": {
            "selftest": round(t_self, 3),
            "verify": round(t_verify, 3),
            "controls": round(t_ctrl, 3),
        },
    }

    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")

    summary = (
        f"{receipt['verdict']} n={cert.n} side={frac_to_decimal_str(cert.side, 20)} "
        f"ceil12={ceil_12} pairs={res_a.pair_count} touching={len(res_a.pair_touching)} "
        f"overlaps_a={len(res_a.pair_overlaps)} overlaps_b={len(res_b.pair_overlaps)} "
        f"walls_bad_a={len(res_a.wall_violations)} walls_bad_b={len(res_b.wall_violations)} "
        f"min_margin={frac_to_float_str(res_a.min_margin)} pair={list(res_a.min_margin_pair)} "
        f"yaml_match={yaml_check['exact_match_with_cert']} "
        f"selftest={selftest['passed']}/{selftest['total']} "
        f"controls={controls['passed']}/{controls['total']} "
        f"wall={t_verify:.1f}s+{t_ctrl:.1f}s\n"
    )
    sys.stdout.write(summary)
    return 0 if verdict_ok else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
