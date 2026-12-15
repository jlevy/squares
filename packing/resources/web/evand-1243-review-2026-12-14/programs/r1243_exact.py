#!/usr/bin/env python3
"""Clean-room exact rational certificate verifier for Stage 4 review lane r1243 (#1243).

Standard library only (Python 3.14). Written from the geometric specification before
fetching the submission repository or reading any third-party verification program.

Two independent exact pairwise interior-disjointness deciders share only the exact
rational square corners:
  - Method A: Separating Axis Theorem over the four unit edge normals of each pair.
  - Method B: Exact axis-parallel bounding-box separation + exact Sutherland-Hodgman
    polygon clipping and exact shoelace area.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import re
import time
from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path
from typing import Any

Point = tuple[Fraction, Fraction]
Corners = tuple[Point, Point, Point, Point]

_RATIONAL_RE = re.compile(r"^[+-]?(?:\d+(?:/\d+)?|\d+\.\d+)$")
_SKIP_DIST = Fraction(3, 2)  # 3/2 > sqrt(2), so max(|dx|,|dy|) >= 3/2 implies d^2 >= 9/4 > 2
_SKIP_GAP_SAFE = Fraction(1, 12)  # 1/12 < 3/2 - sqrt(2) ~= 0.085786


class CertFormatError(ValueError):
    """Raised when a certificate file violates strict format or cardinality rules."""


@dataclass(frozen=True)
class Square:
    index: int
    cx: Fraction
    cy: Fraction
    t: Fraction
    ux: Fraction
    uy: Fraction
    corners: Corners
    min_x: Fraction
    max_x: Fraction
    min_y: Fraction
    max_y: Fraction


def parse_rational(token: str) -> Fraction:
    """Strictly parse an integer, rational p/q, or terminating decimal into Fraction."""
    if not _RATIONAL_RE.match(token):
        raise CertFormatError(f"Invalid rational token: {token!r}")
    if "/" in token:
        num_s, den_s = token.split("/", 1)
        den = int(den_s)
        if den <= 0:
            raise CertFormatError(f"Non-positive denominator in token: {token!r}")
        return Fraction(int(num_s), den)
    return Fraction(token)


def parse_cert_text(
    text: str,
    expected_n: int | None = None,
) -> tuple[int, Fraction, list[tuple[Fraction, Fraction, Fraction]]]:
    """Strictly parse an exact half-angle tangent .cert file."""
    lines: list[tuple[int, str]] = []
    for lineno, raw in enumerate(text.splitlines(), start=1):
        stripped = raw.strip()
        if not stripped or stripped.startswith("#"):
            continue
        lines.append((lineno, stripped))

    if not lines:
        raise CertFormatError("Empty certificate (no header line)")

    hdr_lineno, hdr_text = lines[0]
    hdr_parts = hdr_text.split()
    if len(hdr_parts) != 2:
        raise CertFormatError(
            f"Line {hdr_lineno}: expected 2 header tokens (<n> <side>), got {len(hdr_parts)}"
        )
    if not re.fullmatch(r"\d+", hdr_parts[0]):
        raise CertFormatError(f"Line {hdr_lineno}: non-integer square count {hdr_parts[0]!r}")
    declared_n = int(hdr_parts[0])
    if declared_n <= 0:
        raise CertFormatError(f"Line {hdr_lineno}: non-positive count {declared_n}")
    if expected_n is not None and declared_n != expected_n:
        raise CertFormatError(
            f"Line {hdr_lineno}: declared count {declared_n} != expected {expected_n}"
        )

    side = parse_rational(hdr_parts[1])
    if side <= 0:
        raise CertFormatError(f"Line {hdr_lineno}: non-positive side {side}")

    data_lines = lines[1:]
    if len(data_lines) != declared_n:
        raise CertFormatError(
            f"Row count mismatch: header declares {declared_n}, found {len(data_lines)} rows"
        )

    rows: list[tuple[Fraction, Fraction, Fraction]] = []
    for lineno, row_text in data_lines:
        parts = row_text.split()
        if len(parts) != 3:
            raise CertFormatError(
                f"Line {lineno}: expected 3 tokens (<x> <y> <t>), got {len(parts)}"
            )
        rows.append((parse_rational(parts[0]), parse_rational(parts[1]), parse_rational(parts[2])))

    return declared_n, side, rows


def build_square(index: int, cx: Fraction, cy: Fraction, t: Fraction) -> Square:
    """Construct exact CCW corners of a unit square at (cx, cy) with half-angle tangent t."""
    denom = 1 + t * t
    ux = (1 - t * t) / denom
    uy = (2 * t) / denom
    vx = -uy
    vy = ux
    half = Fraction(1, 2)
    hx_u, hy_u = ux * half, uy * half
    hx_v, hy_v = vx * half, vy * half
    c0 = (cx - hx_u - hx_v, cy - hy_u - hy_v)
    c1 = (cx + hx_u - hx_v, cy + hy_u - hy_v)
    c2 = (cx + hx_u + hx_v, cy + hy_u + hy_v)
    c3 = (cx - hx_u + hx_v, cy - hy_u + hy_v)
    corners: Corners = (c0, c1, c2, c3)
    xs = (c0[0], c1[0], c2[0], c3[0])
    ys = (c0[1], c1[1], c2[1], c3[1])
    return Square(
        index=index,
        cx=cx,
        cy=cy,
        t=t,
        ux=ux,
        uy=uy,
        corners=corners,
        min_x=min(xs),
        max_x=max(xs),
        min_y=min(ys),
        max_y=max(ys),
    )


def build_square_from_corners(index: int, corners: Corners) -> Square:
    """Build a Square directly from four corners (used for negative shape controls)."""
    c0, c1, c2, c3 = corners
    cx = (c0[0] + c1[0] + c2[0] + c3[0]) / 4
    cy = (c0[1] + c1[1] + c2[1] + c3[1]) / 4
    ux = c1[0] - c0[0]
    uy = c1[1] - c0[1]
    xs = (c0[0], c1[0], c2[0], c3[0])
    ys = (c0[1], c1[1], c2[1], c3[1])
    return Square(
        index=index,
        cx=cx,
        cy=cy,
        t=Fraction(0),
        ux=ux,
        uy=uy,
        corners=corners,
        min_x=min(xs),
        max_x=max(xs),
        min_y=min(ys),
        max_y=max(ys),
    )


def check_unit_square(corners: Corners) -> tuple[bool, str]:
    """Verify four CCW corners form an exact unit square (parallelogram, orthogonal, unit edges)."""
    c0, c1, c2, c3 = corners
    e0 = (c1[0] - c0[0], c1[1] - c0[1])
    e1 = (c2[0] - c1[0], c2[1] - c1[1])
    e2 = (c3[0] - c2[0], c3[1] - c2[1])
    e3 = (c0[0] - c3[0], c0[1] - c3[1])
    if e0[0] + e2[0] != 0 or e0[1] + e2[1] != 0 or e1[0] + e3[0] != 0 or e1[1] + e3[1] != 0:
        return False, "not a parallelogram"
    dot = e0[0] * e1[0] + e0[1] * e1[1]
    if dot != 0:
        return False, "edges not perpendicular"
    len0_sq = e0[0] * e0[0] + e0[1] * e0[1]
    len1_sq = e1[0] * e1[0] + e1[1] * e1[1]
    if len0_sq != 1 or len1_sq != 1:
        return False, f"edge squared lengths ({len0_sq}, {len1_sq}) != (1, 1)"
    cross = e0[0] * e1[1] - e0[1] * e1[0]
    if cross != 1:
        return False, f"orientation cross product {cross} != 1"
    return True, "ok"


def check_walls(squares: list[Square], side: Fraction) -> dict[str, Any]:
    """Check exact containment of every square corner in [0, side]^2."""
    neg = 0
    zero = 0
    pos = 0
    violations: list[dict[str, Any]] = []
    min_slack: Fraction | None = None
    min_slack_info: dict[str, Any] | None = None
    max_x_all: Fraction | None = None
    max_y_all: Fraction | None = None
    min_x_all: Fraction | None = None
    min_y_all: Fraction | None = None

    for sq in squares:
        slacks = (
            ("left", sq.min_x),
            ("right", side - sq.max_x),
            ("bottom", sq.min_y),
            ("top", side - sq.max_y),
        )
        if max_x_all is None or sq.max_x > max_x_all:
            max_x_all = sq.max_x
        if max_y_all is None or sq.max_y > max_y_all:
            max_y_all = sq.max_y
        if min_x_all is None or sq.min_x < min_x_all:
            min_x_all = sq.min_x
        if min_y_all is None or sq.min_y < min_y_all:
            min_y_all = sq.min_y

        for wall_name, slack in slacks:
            if slack < 0:
                neg += 1
                if len(violations) < 20:
                    violations.append(
                        {"square": sq.index, "wall": wall_name, "slack_float": float(slack)}
                    )
            elif slack == 0:
                zero += 1
            else:
                pos += 1
            if min_slack is None or slack < min_slack:
                min_slack = slack
                min_slack_info = {"square": sq.index, "wall": wall_name}

    assert max_x_all is not None and max_y_all is not None
    assert min_x_all is not None and min_y_all is not None
    assert min_slack is not None and min_slack_info is not None
    return {
        "ok": neg == 0,
        "negative": neg,
        "zero": zero,
        "positive": pos,
        "min_slack": min_slack,
        "min_slack_info": min_slack_info,
        "max_extent": max(max_x_all, max_y_all),
        "min_coord": min(min_x_all, min_y_all),
        "violations": violations,
    }


def pair_gap_method_a(a: Square, b: Square) -> tuple[Fraction, Point]:
    """Exact Separating Axis gap over the 4 unit edge normals derived from corners.

    Returns (max_gap, best_normal) where best_normal points from A toward B on the
    separating axis (or least-penetration axis when max_gap < 0).
    """
    ac = a.corners
    bc = b.corners
    normals: tuple[Point, Point, Point, Point] = (
        (ac[1][0] - ac[0][0], ac[1][1] - ac[0][1]),
        (ac[3][0] - ac[0][0], ac[3][1] - ac[0][1]),
        (bc[1][0] - bc[0][0], bc[1][1] - bc[0][1]),
        (bc[3][0] - bc[0][0], bc[3][1] - bc[0][1]),
    )
    best_gap: Fraction | None = None
    best_normal: Point = normals[0]
    for nx, ny in normals:
        pa0 = ac[0][0] * nx + ac[0][1] * ny
        pa1 = ac[1][0] * nx + ac[1][1] * ny
        pa2 = ac[2][0] * nx + ac[2][1] * ny
        pa3 = ac[3][0] * nx + ac[3][1] * ny
        a_min = min(pa0, pa1, pa2, pa3)
        a_max = max(pa0, pa1, pa2, pa3)

        pb0 = bc[0][0] * nx + bc[0][1] * ny
        pb1 = bc[1][0] * nx + bc[1][1] * ny
        pb2 = bc[2][0] * nx + bc[2][1] * ny
        pb3 = bc[3][0] * nx + bc[3][1] * ny
        b_min = min(pb0, pb1, pb2, pb3)
        b_max = max(pb0, pb1, pb2, pb3)

        g_pos = b_min - a_max  # B is ahead of A along +n
        g_neg = a_min - b_max  # A is ahead of B along +n (so B is ahead along -n)
        if g_pos >= g_neg:
            gap = g_pos
            oriented_n = (nx, ny)
        else:
            gap = g_neg
            oriented_n = (-nx, -ny)
        if best_gap is None or gap > best_gap:
            best_gap = gap
            best_normal = oriented_n
    assert best_gap is not None
    return best_gap, best_normal


def _cross(ax: Fraction, ay: Fraction, bx: Fraction, by: Fraction) -> Fraction:
    return ax * by - ay * bx


def clip_intersection_twice_area_method_b(a_corners: Corners, b_corners: Corners) -> Fraction:
    """Exact Sutherland-Hodgman polygon clipping of B against CCW polygon A; return 2*Area."""
    poly: list[Point] = list(b_corners)
    for k in range(4):
        ex1, ey1 = a_corners[k]
        ex2, ey2 = a_corners[(k + 1) % 4]
        edx = ex2 - ex1
        edy = ey2 - ey1
        if not poly:
            return Fraction(0)
        out: list[Point] = []
        m = len(poly)
        prev = poly[m - 1]
        prev_s = _cross(edx, edy, prev[0] - ex1, prev[1] - ey1)
        for cur in poly:
            cur_s = _cross(edx, edy, cur[0] - ex1, cur[1] - ey1)
            if cur_s >= 0:
                if prev_s < 0:
                    t = prev_s / (prev_s - cur_s)
                    out.append((prev[0] + t * (cur[0] - prev[0]), prev[1] + t * (cur[1] - prev[1])))
                out.append(cur)
            elif prev_s >= 0:
                t = prev_s / (prev_s - cur_s)
                out.append((prev[0] + t * (cur[0] - prev[0]), prev[1] + t * (cur[1] - prev[1])))
            prev = cur
            prev_s = cur_s
        poly = out

    if len(poly) < 3:
        return Fraction(0)
    twice_area = Fraction(0)
    m = len(poly)
    for k in range(m):
        x1, y1 = poly[k]
        x2, y2 = poly[(k + 1) % m]
        twice_area += x1 * y2 - y1 * x2
    return twice_area


def check_pairs_both_methods(
    squares: list[Square],
    *,
    force_no_skip: bool = False,
) -> dict[str, Any]:
    """Run Method A and Method B on all unordered pairs and verify zero disagreements."""
    n = len(squares)
    total_pairs = n * (n - 1) // 2

    # Method A
    a_strict = 0
    a_touching = 0
    a_overlapping: list[tuple[int, int, Fraction, Point]] = []
    a_skipped = 0
    a_evaluated = 0
    min_gap: Fraction | None = None
    min_pair: tuple[int, int] | None = None
    min_normal: Point | None = None

    use_skip = (not force_no_skip) and n > 32

    for i in range(n):
        si = squares[i]
        cxi, cyi = si.cx, si.cy
        for j in range(i + 1, n):
            sj = squares[j]
            if use_skip:
                dx = cxi - sj.cx
                if dx < 0:
                    dx = -dx
                if dx >= _SKIP_DIST:
                    a_skipped += 1
                    a_strict += 1
                    continue
                dy = cyi - sj.cy
                if dy < 0:
                    dy = -dy
                if dy >= _SKIP_DIST:
                    a_skipped += 1
                    a_strict += 1
                    continue
            a_evaluated += 1
            gap, normal = pair_gap_method_a(si, sj)
            if gap < 0:
                a_overlapping.append((i, j, gap, normal))
            elif gap == 0:
                a_touching += 1
            else:
                a_strict += 1
            if min_gap is None or gap < min_gap:
                min_gap = gap
                min_pair = (i, j)
                min_normal = normal

    # Safety fallback: if skipped > 0 and observed min_gap is not provably below 3/2 - sqrt(2),
    # re-run without skip so min_gap is always the true exact global minimum.
    if use_skip and a_skipped > 0 and (min_gap is None or min_gap >= _SKIP_GAP_SAFE):
        return check_pairs_both_methods(squares, force_no_skip=True)

    # Method B (independent: shares only corners / exact bounding boxes)
    b_box_separated = 0
    b_clipped_zero = 0
    b_overlapping: list[tuple[int, int, Fraction]] = []

    for i in range(n):
        si = squares[i]
        for j in range(i + 1, n):
            sj = squares[j]
            if (
                si.max_x <= sj.min_x
                or sj.max_x <= si.min_x
                or si.max_y <= sj.min_y
                or sj.max_y <= si.min_y
            ):
                b_box_separated += 1
                continue
            twice_area = clip_intersection_twice_area_method_b(si.corners, sj.corners)
            if twice_area > 0:
                b_overlapping.append((i, j, twice_area))
            elif twice_area < 0:
                raise RuntimeError(f"Negative clipped area for pair ({i}, {j}): {twice_area}")
            else:
                b_clipped_zero += 1

    set_a = {(i, j) for i, j, _, _ in a_overlapping}
    set_b = {(i, j) for i, j, _ in b_overlapping}
    disagreements = sorted(set_a ^ set_b)

    return {
        "total_pairs": total_pairs,
        "method_a": {
            "ok": len(a_overlapping) == 0,
            "strict": a_strict,
            "touching": a_touching,
            "overlapping_count": len(a_overlapping),
            "overlapping_pairs": [
                {"i": i, "j": j, "gap_float": float(g)} for i, j, g, _ in a_overlapping[:20]
            ],
            "skipped_by_linf_3_2": a_skipped,
            "evaluated_normals": a_evaluated,
            "min_gap": min_gap,
            "min_pair": min_pair,
            "min_normal": min_normal,
        },
        "method_b": {
            "ok": len(b_overlapping) == 0,
            "box_separated": b_box_separated,
            "clipped_zero_area": b_clipped_zero,
            "overlapping_count": len(b_overlapping),
            "overlapping_pairs": [
                {"i": i, "j": j, "twice_area_float": float(a)} for i, j, a in b_overlapping[:20]
            ],
        },
        "disagreements": disagreements,
        "ok": len(a_overlapping) == 0 and len(b_overlapping) == 0 and len(disagreements) == 0,
    }


def verify_squares(
    squares: list[Square],
    side: Fraction,
    *,
    force_no_skip: bool = False,
) -> dict[str, Any]:
    """Verify H3 (unit squares), H4 (walls), and H5 (Methods A and B)."""
    bad_shapes: list[dict[str, Any]] = []
    for sq in squares:
        ok_shape, reason = check_unit_square(sq.corners)
        if not ok_shape:
            bad_shapes.append({"square": sq.index, "reason": reason})

    walls = check_walls(squares, side)
    pairs = check_pairs_both_methods(squares, force_no_skip=force_no_skip)
    valid = (len(bad_shapes) == 0) and walls["ok"] and pairs["ok"]
    return {
        "verdict": "VALID" if valid else "INVALID",
        "valid": valid,
        "n": len(squares),
        "side": side,
        "unit_squares_ok": len(bad_shapes) == 0,
        "bad_shapes": bad_shapes[:20],
        "walls": walls,
        "pairs": pairs,
    }


def ceil_decimal(q: Fraction, places: int) -> str:
    """Exact decimal string of q rounded upward to `places` fractional digits."""
    scale = 10**places
    scaled = q * scale
    # ceil(num / den) for positive or negative integers
    num, den = scaled.numerator, scaled.denominator
    ceiled = -((-num) // den)
    sign = "-" if ceiled < 0 else ""
    ceiled_abs = abs(ceiled)
    int_part, frac_part = divmod(ceiled_abs, scale)
    return f"{sign}{int_part}.{frac_part:0{places}d}"


def trunc_decimal(q: Fraction, places: int) -> str:
    """Exact decimal string of q truncated toward zero to `places` fractional digits."""
    scale = 10**places
    sign = "-" if q < 0 else ""
    qa = abs(q)
    scaled = qa * scale
    floored = scaled.numerator // scaled.denominator
    int_part, frac_part = divmod(floored, scale)
    return f"{sign}{int_part}.{frac_part:0{places}d}"


def uniform_contraction(squares: list[Square], side: Fraction) -> dict[str, Any]:
    """Compute exact uniform contraction factor lambda* about origin and boxed side L'."""
    n = len(squares)
    lambda_star = Fraction(0)
    binding_pair: tuple[int, int] | None = None

    for i in range(n):
        si = squares[i]
        axi, ayi = si.ux, si.uy
        cxi, cyi = si.cx, si.cy
        for j in range(i + 1, n):
            sj = squares[j]
            dx = sj.cx - cxi
            dy = sj.cy - cyi
            axj, ayj = sj.ux, sj.uy
            # Threshold T = (1 + |u_i . u_j| + |u_i x u_j|) / 2
            dot = abs(axi * axj + ayi * ayj)
            cross = abs(axi * ayj - ayi * axj)
            thresh = (1 + dot + cross) / 2
            m_val = max(
                abs(dx * axi + dy * ayi),
                abs(-dx * ayi + dy * axi),
                abs(dx * axj + dy * ayj),
                abs(-dx * ayj + dy * axj),
            )
            if m_val == 0:
                return {"error": "coincident centres", "pair": (i, j)}
            ratio = thresh / m_val
            if ratio > lambda_star:
                lambda_star = ratio
                binding_pair = (i, j)

    # Contract centres by lambda_star, keep orientations, translate to corner, box.
    min_x: Fraction | None = None
    max_x: Fraction | None = None
    min_y: Fraction | None = None
    max_y: Fraction | None = None
    for sq in squares:
        hx = (abs(sq.ux) + abs(sq.uy)) / 2
        cx_new = sq.cx * lambda_star
        cy_new = sq.cy * lambda_star
        x0, x1 = cx_new - hx, cx_new + hx
        y0, y1 = cy_new - hx, cy_new + hx
        if min_x is None or x0 < min_x:
            min_x = x0
        if max_x is None or x1 > max_x:
            max_x = x1
        if min_y is None or y0 < min_y:
            min_y = y0
        if max_y is None or y1 > max_y:
            max_y = y1

    assert min_x is not None and max_x is not None and min_y is not None and max_y is not None
    contracted_side = max(max_x - min_x, max_y - min_y)
    return {
        "lambda_star": lambda_star,
        "binding_pair": binding_pair,
        "contracted_side": contracted_side,
        "margin": side - contracted_side,
        "shift": (-min_x, -min_y),
    }


def orientation_summary(squares: list[Square]) -> dict[str, Any]:
    """Summarize axis-parallel vs tilted square counts and distinct orientation classes."""
    axis_parallel = 0
    tilted = 0
    classes: dict[str, int] = {}
    for sq in squares:
        # Reduce orientation modulo quarter-turn to angle in [0, 90) degrees.
        u_x, u_y = float(sq.ux), float(sq.uy)
        ang = math.degrees(math.atan2(u_y, u_x)) % 90.0
        if sq.ux == 0 or sq.uy == 0:
            axis_parallel += 1
        else:
            tilted += 1
            key = f"{ang:.6f}"
            classes[key] = classes.get(key, 0) + 1
    sorted_classes = sorted(classes.items(), key=lambda kv: (-kv[1], kv[0]))
    return {
        "axis_parallel": axis_parallel,
        "tilted": tilted,
        "distinct_tilted_classes_6dp": len(sorted_classes),
        "top_tilted_classes_deg": sorted_classes[:10],
    }


def serialize_result(res: dict[str, Any], *, sha256: str | None = None, path: str | None = None) -> dict[str, Any]:
    """Convert exact Fraction fields into JSON-safe receipt dictionary."""
    side: Fraction = res["side"]
    walls = res["walls"]
    pairs = res["pairs"]
    ma = pairs["method_a"]
    mb = pairs["method_b"]
    min_gap: Fraction | None = ma["min_gap"]
    out: dict[str, Any] = {
        "path": path,
        "sha256": sha256,
        "verdict": res["verdict"],
        "valid": res["valid"],
        "n": res["n"],
        "side_exact": f"{side.numerator}/{side.denominator}",
        "side_digits_den": len(str(side.denominator)),
        "side_ceil_12": ceil_decimal(side, 12),
        "side_trunc_30": trunc_decimal(side, 30),
        "side_ceil_30": ceil_decimal(side, 30),
        "unit_squares_ok": res["unit_squares_ok"],
        "bad_shapes": res["bad_shapes"],
        "walls": {
            "ok": walls["ok"],
            "negative": walls["negative"],
            "zero": walls["zero"],
            "positive": walls["positive"],
            "min_slack_float": float(walls["min_slack"]),
            "min_slack_exact": f"{walls['min_slack'].numerator}/{walls['min_slack'].denominator}",
            "min_slack_info": walls["min_slack_info"],
            "max_extent_diff_float": float(side - walls["max_extent"]),
            "min_coord_float": float(walls["min_coord"]),
            "violations": walls["violations"],
        },
        "pairs": {
            "total_pairs": pairs["total_pairs"],
            "ok": pairs["ok"],
            "disagreements": pairs["disagreements"],
            "method_a": {
                "ok": ma["ok"],
                "strict": ma["strict"],
                "touching": ma["touching"],
                "overlapping_count": ma["overlapping_count"],
                "overlapping_pairs": ma["overlapping_pairs"],
                "skipped_by_linf_3_2": ma["skipped_by_linf_3_2"],
                "evaluated_normals": ma["evaluated_normals"],
                "min_gap_float": None if min_gap is None else float(min_gap),
                "min_gap_exact": None if min_gap is None else f"{min_gap.numerator}/{min_gap.denominator}",
                "min_pair": list(ma["min_pair"]) if ma["min_pair"] is not None else None,
            },
            "method_b": mb,
        },
    }
    return out


def verify_cert_file(path: Path, expected_n: int | None = None) -> tuple[dict[str, Any], list[Square], Fraction]:
    """Read, hash, parse, and verify a single .cert file."""
    t0 = time.perf_counter()
    raw_bytes = path.read_bytes()
    digest = hashlib.sha256(raw_bytes).hexdigest()
    text = raw_bytes.decode("utf-8")
    _, side, rows = parse_cert_text(text, expected_n=expected_n)
    squares = [build_square(i, x, y, t) for i, (x, y, t) in enumerate(rows)]
    res = verify_squares(squares, side)
    dt = time.perf_counter() - t0
    receipt = serialize_result(res, sha256=digest, path=path.name)
    receipt["bytes"] = len(raw_bytes)
    receipt["orientations"] = orientation_summary(squares)
    receipt["max_corner_den_digits"] = max(
        len(str(coord.denominator))
        for sq in squares
        for pt in sq.corners
        for coord in pt
    )
    receipt["elapsed_sec"] = round(dt, 3)
    return receipt, squares, side


def main() -> None:
    parser = argparse.ArgumentParser(description="Clean-room exact verifier for #1243 .cert files")
    parser.add_argument("--cert", type=Path, help="Single .cert file to verify")
    parser.add_argument("--expected-n", type=int, default=None, help="Expected square count")
    parser.add_argument("--out", type=Path, default=None, help="Optional JSON receipt output path")
    args = parser.parse_args()

    if args.cert is None:
        parser.error("--cert is required")

    receipt, _, _ = verify_cert_file(args.cert, expected_n=args.expected_n)
    if args.out is not None:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    print(
        f"CHECK file={receipt['path']} n={receipt['n']} verdict={receipt['verdict']} "
        f"ceil12={receipt['side_ceil_12']} min_gap={receipt['pairs']['method_a']['min_gap_float']:.3e} "
        f"min_wall={receipt['walls']['min_slack_float']:.3e} dt={receipt['elapsed_sec']}s"
    )


if __name__ == "__main__":
    main()
