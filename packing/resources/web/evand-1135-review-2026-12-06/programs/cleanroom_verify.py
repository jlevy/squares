"""Clean-room exact rational verifier for Evan Daniel's issue #1135 certificates.

Uses only Python's standard library (`fractions.Fraction` and exact integers).
Imports nothing from `sqpack`, `devtools`, or `evand/square-packing`.

Checks:
1. SHA-256 digests of all 16 certificates (8 primary + 8 regularized) against issue #1135,
   plus MIT LICENSE at commit e4fa0bc3cf12b7a3212a53608415cac8f541c0d8.
2. Strict ASCII parsing of headers (`n S`) and rows (`x y t`).
3. Unit norm identity `u_x^2 + u_y^2 = 1`, orthogonality `u . v = 0`, and shoelace area `= 1`.
4. Exact container wall containment in `[0, S]^2` via both half-extents and explicit corners.
5. Exact pairwise interior disjointness on every unordered pair (no distance filter,
   no tolerance) by Method A (separating-axis theorem in `fractions.Fraction`) and
   cross-checked by Method B (exact rational corner AABB + Sutherland-Hodgman convex
   clipping area in `fractions.Fraction`).
6. Self-tests on known analytical configurations and malformed inputs.
7. Sharp negative controls (side shrinkage by 1e-30 past extent, tightest pair closed 1e-30 past
   contact, least-clearance square pushed 1e-30 past its wall, duplicate square, outside square,
   and reversed rotation sense `t -> -t`) on all 16 certificates.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import re
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass
from decimal import Decimal, getcontext
from fractions import Fraction
from pathlib import Path
from typing import Any

# Expected SHA-256 digests published in jlevy/squares#1135 (pinned commit e4fa0bc3).
ISSUE_1135_CERTS: tuple[tuple[int, str, bool, str, str], ...] = (
    (
        209,
        "s209_1204.cert",
        True,
        "580180f557d5fec601aa2a92fb35b4a52163a8925477e0f589d63720cc2462ff",
        "14.941322441260",
    ),
    (
        209,
        "s209_1204_regularized.cert",
        False,
        "a5553c9116bf3989bab0d154751df57738f38524936ac943229c4c66db242e47",
        "14.941322441260",
    ),
    (
        229,
        "s229_1204.cert",
        True,
        "04d7f86a9e61a22e761528b422fe1ff5ddba4b1c10abf72c2d00b64eff2bbe76",
        "15.649818082210",
    ),
    (
        229,
        "s229_1204_regularized.cert",
        False,
        "5ab786a907a676c29f61c4bdc3136a5fcf95fffbd737358719c4ea00a7028f83",
        "15.649818082210",
    ),
    (
        234,
        "s234_1204.cert",
        True,
        "707fec4a7cbb958989463b280dff44e3b4691ca2c042b580a7f98415557d9758",
        "15.804554977482",
    ),
    (
        234,
        "s234_1204_regularized.cert",
        False,
        "8f9c2e2a7d0a6821dd785b4518b8fc55474cc5f363f2062967ab7d0b5d9f54ec",
        "15.804554977482",
    ),
    (
        240,
        "s240_1204.cert",
        True,
        "c842b715b075157c8f7490b7fb8d3f0935de9e3b42924c9452deb0241470fba6",
        "15.964593587537",
    ),
    (
        240,
        "s240_1204_regularized.cert",
        False,
        "7b8d6dffe6e0b3902127c6506ae733e60d168ccc3da963a1b151551626dd671e",
        "15.964593587537",
    ),
    (
        261,
        "s261_1204.cert",
        True,
        "dc478d0deca4d654f37d2de8857db6e13c90dd6c9eef9f72b9670fd9c8a8d9bb",
        "16.671025212809",
    ),
    (
        261,
        "s261_1204_regularized.cert",
        False,
        "71ffd10c5fcda332c91be2bab6533aede5fd9ec7e260809a3f9ca3c2636b46b3",
        "16.671025212809",
    ),
    (
        271,
        "s271_1204.cert",
        True,
        "44ce4c6c947b9d2aae3ed6fb968a10ea303589e206906e6e332738b4c7a376e5",
        "16.948940028372",
    ),
    (
        271,
        "s271_1204_regularized.cert",
        False,
        "851ee9d69d809cc4573ed3bf2b7376090b34ca51eb0a19f2e0b9ecf687f44309",
        "16.948940028372",
    ),
    (
        273,
        "s273_1204.cert",
        True,
        "533d987ccdc5ba2f08181e25eca3c1509d5d14c2398a13e18059a5bc50c89788",
        "16.978119363431",
    ),
    (
        273,
        "s273_1204_regularized.cert",
        False,
        "eeb5184965c96737cf54d24cd330f36cdd1586d4cbcea0235b7d1ac7b19a5c0d",
        "16.978119363431",
    ),
    (
        308,
        "s308_1204.cert",
        True,
        "0cf03bf52b5c820cae83dcc2abefdffa302c4549e25366d2499c18f2b03aedbc",
        "17.995554047369",
    ),
    (
        308,
        "s308_1204_regularized.cert",
        False,
        "aaa68a044470b7c4b96fe4ac29fc35482839459eeb1c48e07e73750a78589ef4",
        "17.995554047369",
    ),
)

_RATIONAL_RE = re.compile(r"^-?[0-9]+(?:/[1-9][0-9]*)?$")
_INT_RE = re.compile(r"^[1-9][0-9]*$")
_HALF = Fraction(1, 2)
_EPS_PAST = Fraction(1, 10**30)


def _emit(line: str) -> None:
    sys.stdout.write(f"{line}\n")
    sys.stdout.flush()


class ParseError(ValueError):
    """Raised when a certificate violates strict format rules."""


@dataclass(frozen=True)
class CertRow:
    index: int  # 1-based square index
    line_no: int  # 1-based file line number
    x: Fraction
    y: Fraction
    t: Fraction


@dataclass(frozen=True)
class ParsedCert:
    n: int
    side: Fraction
    comments: tuple[str, ...]
    rows: tuple[CertRow, ...]


@dataclass(frozen=True)
class SquareGeom:
    index: int
    line_no: int
    cx: Fraction
    cy: Fraction
    ux: Fraction
    uy: Fraction
    vx: Fraction
    vy: Fraction
    half_extent: Fraction
    min_x: Fraction
    max_x: Fraction
    min_y: Fraction
    max_y: Fraction
    corners: tuple[tuple[Fraction, Fraction], ...]


def parse_rational(token: str) -> Fraction:
    """Parse a strict integer or p/q rational token (q > 0)."""
    if not _RATIONAL_RE.match(token):
        raise ParseError(f"invalid rational token: {token!r}")
    if "/" in token:
        num_s, den_s = token.split("/", 1)
        return Fraction(int(num_s), int(den_s))
    return Fraction(int(token), 1)


def parse_cert_bytes(raw: bytes, *, expected_n: int | None = None) -> ParsedCert:
    """Parse an ASCII LF-terminated certificate strictly."""
    try:
        text = raw.decode("ascii")
    except UnicodeDecodeError as exc:
        raise ParseError("certificate is not pure ASCII") from exc
    if "\r" in text:
        raise ParseError("CRLF or CR line endings are not permitted")
    if not text.endswith("\n"):
        raise ParseError("certificate must end with a single LF newline")

    lines = text.split("\n")[:-1]
    comments: list[str] = []
    header_idx: int | None = None
    for idx, line in enumerate(lines):
        if line.startswith("#"):
            comments.append(line)
            continue
        header_idx = idx
        break

    if header_idx is None:
        raise ParseError("missing header line")

    header_tokens = lines[header_idx].split(" ")
    if len(header_tokens) != 2 or any(tok == "" for tok in header_tokens):
        raise ParseError(f"malformed header line: {lines[header_idx]!r}")
    if not _INT_RE.match(header_tokens[0]):
        raise ParseError(f"invalid count in header: {header_tokens[0]!r}")
    n = int(header_tokens[0])
    if expected_n is not None and n != expected_n:
        raise ParseError(f"count mismatch: header has {n}, expected {expected_n}")
    side = parse_rational(header_tokens[1])
    if side <= 0:
        raise ParseError(f"side must be positive, got {side}")

    row_lines = lines[header_idx + 1 :]
    if len(row_lines) != n:
        raise ParseError(f"row count mismatch: found {len(row_lines)}, header says {n}")

    rows: list[CertRow] = []
    for offset, line in enumerate(row_lines):
        line_no = header_idx + 2 + offset
        if line == "" or line.startswith("#"):
            raise ParseError(f"unexpected blank or comment line at line {line_no}")
        tokens = line.split(" ")
        if len(tokens) != 3 or any(tok == "" for tok in tokens):
            raise ParseError(f"malformed row at line {line_no}: {line!r}")
        x = parse_rational(tokens[0])
        y = parse_rational(tokens[1])
        t = parse_rational(tokens[2])
        rows.append(CertRow(index=offset + 1, line_no=line_no, x=x, y=y, t=t))

    return ParsedCert(n=n, side=side, comments=tuple(comments), rows=tuple(rows))


def _shoelace_area(poly: list[tuple[Fraction, Fraction]]) -> Fraction:
    if len(poly) < 3:
        return Fraction(0)
    total = Fraction(0)
    m = len(poly)
    for k in range(m):
        x1, y1 = poly[k]
        x2, y2 = poly[(k + 1) % m]
        total += x1 * y2 - x2 * y1
    return abs(total) * _HALF


def build_square(row: CertRow, *, reverse_sense: bool = False) -> SquareGeom:
    """Build exact unit-square geometry from rational (x, y, t) and verify unit norm."""
    t = -row.t if reverse_sense else row.t
    t2 = t * t
    denom = 1 + t2
    ux = (1 - t2) / denom
    uy = (2 * t) / denom
    vx = -uy
    vy = ux

    # Explicit unit-norm and orthogonality verification in Fraction.
    if ux * ux + uy * uy != 1:
        raise ValueError(f"square {row.index} failed unit norm check")
    if vx * vx + vy * vy != 1 or ux * vx + uy * vy != 0:
        raise ValueError(f"square {row.index} failed orthonormal basis check")

    half_ext = (abs(ux) + abs(uy)) * _HALF

    # Explicit 4 corners in CCW order: (+u+v), (-u+v), (-u-v), (+u-v) scaled by 1/2.
    hu_x = ux * _HALF
    hu_y = uy * _HALF
    hv_x = vx * _HALF
    hv_y = vy * _HALF
    corners = (
        (row.x + hu_x + hv_x, row.y + hu_y + hv_y),
        (row.x - hu_x + hv_x, row.y - hu_y + hv_y),
        (row.x - hu_x - hv_x, row.y - hu_y - hv_y),
        (row.x + hu_x - hv_x, row.y + hu_y - hv_y),
    )

    if _shoelace_area(list(corners)) != 1:
        raise ValueError(f"square {row.index} failed exact shoelace area = 1 check")

    xs = [c[0] for c in corners]
    ys = [c[1] for c in corners]
    min_x, max_x = min(xs), max(xs)
    min_y, max_y = min(ys), max(ys)

    if min_x != row.x - half_ext or max_x != row.x + half_ext:
        raise ValueError(f"square {row.index} x-extent mismatch: corners vs half-extent")
    if min_y != row.y - half_ext or max_y != row.y + half_ext:
        raise ValueError(f"square {row.index} y-extent mismatch: corners vs half-extent")

    return SquareGeom(
        index=row.index,
        line_no=row.line_no,
        cx=row.x,
        cy=row.y,
        ux=ux,
        uy=uy,
        vx=vx,
        vy=vy,
        half_extent=half_ext,
        min_x=min_x,
        max_x=max_x,
        min_y=min_y,
        max_y=max_y,
        corners=corners,
    )


def sat_pair_margin(
    sq_i: SquareGeom, sq_j: SquareGeom
) -> tuple[Fraction, tuple[Fraction, Fraction]]:
    """Exact separating-axis margin m_ij and best unit axis (a_x, a_y) in Fraction.

    m_ij > 0: strictly separated.
    m_ij == 0: touching (disjoint interiors).
    m_ij < 0: overlapping interiors.
    """
    dx = sq_j.cx - sq_i.cx
    dy = sq_j.cy - sq_i.cy

    # Dot products between orthonormal bases of i and j.
    # Since u_i, v_i and u_j, v_j are 2D rotations:
    # u_i . u_j = v_i . v_j = c_rel, u_i . v_j = -(v_i . u_j) = s_rel
    c_rel = sq_i.ux * sq_j.ux + sq_i.uy * sq_j.uy
    s_rel = sq_i.ux * sq_j.vx + sq_i.uy * sq_j.vy
    proj_sum = (abs(c_rel) + abs(s_rel)) * _HALF
    threshold = _HALF + proj_sum

    # Four edge normals: u_i, v_i, u_j, v_j.
    m0 = abs(sq_i.ux * dx + sq_i.uy * dy) - threshold
    best_m = m0
    best_axis = (sq_i.ux, sq_i.uy)

    m1 = abs(sq_i.vx * dx + sq_i.vy * dy) - threshold
    if m1 > best_m:
        best_m = m1
        best_axis = (sq_i.vx, sq_i.vy)

    m2 = abs(sq_j.ux * dx + sq_j.uy * dy) - threshold
    if m2 > best_m:
        best_m = m2
        best_axis = (sq_j.ux, sq_j.uy)

    m3 = abs(sq_j.vx * dx + sq_j.vy * dy) - threshold
    if m3 > best_m:
        best_m = m3
        best_axis = (sq_j.vx, sq_j.vy)

    return best_m, best_axis


def _clip_polygon_halfplane(
    poly: list[tuple[Fraction, Fraction]],
    p1: tuple[Fraction, Fraction],
    p2: tuple[Fraction, Fraction],
) -> list[tuple[Fraction, Fraction]]:
    """Clip a CCW polygon by the closed left half-plane of directed edge p1 -> p2."""
    if not poly:
        return []
    ex = p2[0] - p1[0]
    ey = p2[1] - p1[1]

    def signed_side(pt: tuple[Fraction, Fraction]) -> Fraction:
        return ex * (pt[1] - p1[1]) - ey * (pt[0] - p1[0])

    out: list[tuple[Fraction, Fraction]] = []
    prev = poly[-1]
    prev_val = signed_side(prev)
    for curr in poly:
        curr_val = signed_side(curr)
        if curr_val >= 0:
            if prev_val < 0:
                denom = curr_val - prev_val
                t = (-prev_val) / denom
                ix = prev[0] + t * (curr[0] - prev[0])
                iy = prev[1] + t * (curr[1] - prev[1])
                out.append((ix, iy))
            out.append(curr)
        elif prev_val >= 0:
            denom = prev_val - curr_val
            t = prev_val / denom
            out.append((prev[0] + t * (curr[0] - prev[0]), prev[1] + t * (curr[1] - prev[1])))
        prev = curr
        prev_val = curr_val
    return out


def clip_intersection_area(sq_i: SquareGeom, sq_j: SquareGeom) -> Fraction:
    """Method B: exact intersection area of two closed unit squares in Fraction.

    If exact-Fraction AABBs are separated or touch only at a boundary line, the
    intersection has area 0 identically; otherwise runs exact Sutherland-Hodgman
    clipping of square j against the four CCW edges of square i.
    """
    if (
        sq_i.max_x <= sq_j.min_x
        or sq_j.max_x <= sq_i.min_x
        or sq_i.max_y <= sq_j.min_y
        or sq_j.max_y <= sq_i.min_y
    ):
        return Fraction(0)
    poly = list(sq_j.corners)
    ci = sq_i.corners
    for k in range(4):
        poly = _clip_polygon_halfplane(poly, ci[k], ci[(k + 1) % 4])
        if len(poly) < 3:
            return Fraction(0)
    return _shoelace_area(poly)


def frac_to_decimal_str(val: Fraction, digits: int = 35) -> str:
    """Format a Fraction as a decimal string with `digits` fractional places (rounded)."""
    getcontext().prec = max(digits + 40, 80)
    dec = Decimal(val.numerator) / Decimal(val.denominator)
    return f"{dec:.{digits}f}"


def ceiling_decimal(val: Fraction, places: int = 12) -> str:
    """Exact rational ceiling to `places` decimal places."""
    scale = 10**places
    scaled = val * scale
    ceil_int = math.ceil(scaled)
    whole, frac = divmod(ceil_int, scale)
    return f"{whole}.{frac:0{places}d}"


def decide_packing(
    side: Fraction,
    rows: tuple[CertRow, ...],
    *,
    reverse_sense: bool = False,
    check_clip_all_aabb: bool = True,
) -> dict[str, Any]:
    """Decide a packing by Method A (full O(n^2) SAT) and Method B (corners + clipping)."""
    t0 = time.perf_counter()
    squares = [build_square(r, reverse_sense=reverse_sense) for r in rows]
    n = len(squares)

    # Wall containment checks.
    min_wall_clearance: Fraction | None = None
    min_wall_info: dict[str, Any] = {}
    wall_violations = 0
    wall_contacts = 0
    global_min_x = squares[0].min_x
    global_max_x = squares[0].max_x
    global_min_y = squares[0].min_y
    global_max_y = squares[0].max_y

    for sq in squares:
        global_min_x = min(global_min_x, sq.min_x)
        global_max_x = max(global_max_x, sq.max_x)
        global_min_y = min(global_min_y, sq.min_y)
        global_max_y = max(global_max_y, sq.max_y)
        wall_checks = (
            ("left", sq.min_x),
            ("right", side - sq.max_x),
            ("bottom", sq.min_y),
            ("top", side - sq.max_y),
        )
        for wall_name, clearance in wall_checks:
            if clearance < 0:
                wall_violations += 1
            elif clearance == 0:
                wall_contacts += 1
            if min_wall_clearance is None or clearance < min_wall_clearance:
                min_wall_clearance = clearance
                min_wall_info = {
                    "square": sq.index,
                    "line": sq.line_no,
                    "wall": wall_name,
                    "clearance_exact": f"{clearance.numerator}/{clearance.denominator}",
                    "clearance_float": float(clearance),
                }

    # Pairwise checks: full O(n^2) SAT (no distance filter) + Method B cross-check.
    pair_count = 0
    sat_overlaps = 0
    sat_touching = 0
    clip_overlaps = 0
    aabb_overlap_pairs = 0
    method_disagreements = 0
    min_pair_gap: Fraction | None = None
    min_pair_info: dict[str, Any] = {}
    min_pair_axis: tuple[Fraction, Fraction] = (Fraction(1), Fraction(0))

    for i in range(n):
        sq_i = squares[i]
        for j in range(i + 1, n):
            sq_j = squares[j]
            pair_count += 1
            margin, axis = sat_pair_margin(sq_i, sq_j)
            if margin < 0:
                sat_overlaps += 1
            elif margin == 0:
                sat_touching += 1

            if min_pair_gap is None or margin < min_pair_gap:
                min_pair_gap = margin
                min_pair_axis = axis
                min_pair_info = {
                    "squares": [sq_i.index, sq_j.index],
                    "lines": [sq_i.line_no, sq_j.line_no],
                    "gap_exact": f"{margin.numerator}/{margin.denominator}",
                    "gap_float": float(margin),
                }

            if check_clip_all_aabb:
                aabb_hit = not (
                    sq_i.max_x <= sq_j.min_x
                    or sq_j.max_x <= sq_i.min_x
                    or sq_i.max_y <= sq_j.min_y
                    or sq_j.max_y <= sq_i.min_y
                )
                if aabb_hit:
                    aabb_overlap_pairs += 1
                area = clip_intersection_area(sq_i, sq_j)
                if area > 0:
                    clip_overlaps += 1
                if (margin < 0) != (area > 0):
                    method_disagreements += 1

    elapsed = time.perf_counter() - t0
    valid = (
        wall_violations == 0
        and sat_overlaps == 0
        and clip_overlaps == 0
        and method_disagreements == 0
    )

    return {
        "valid": valid,
        "n": n,
        "pairs_checked": pair_count,
        "aabb_overlap_pairs_clipped": aabb_overlap_pairs,
        "wall_violations": wall_violations,
        "wall_contacts": wall_contacts,
        "sat_overlaps": sat_overlaps,
        "sat_touching": sat_touching,
        "clip_overlaps": clip_overlaps,
        "method_disagreements": method_disagreements,
        "min_wall": min_wall_info,
        "min_pair": min_pair_info,
        "_min_pair_axis": min_pair_axis,
        "_min_pair_gap": min_pair_gap,
        "_min_wall_clearance": min_wall_clearance,
        "_extent_max": max(global_max_x, global_max_y),
        "_extent_x": [global_min_x, global_max_x],
        "_extent_y": [global_min_y, global_max_y],
        "extent": {
            "x_min_float": float(global_min_x),
            "x_max_float": float(global_max_x),
            "y_min_float": float(global_min_y),
            "y_max_float": float(global_max_y),
            "span_x_float": float(global_max_x - global_min_x),
            "span_y_float": float(global_max_y - global_min_y),
            "side_minus_max_coord_float": float(side - max(global_max_x, global_max_y)),
        },
        "elapsed_seconds": round(elapsed, 3),
    }


def _strip_private(result: dict[str, Any]) -> dict[str, Any]:
    return {k: v for k, v in result.items() if not k.startswith("_")}


def run_sharp_controls(cert: ParsedCert, base_res: dict[str, Any]) -> dict[str, Any]:
    """Run sharp and gross negative controls on a verified certificate."""
    controls: dict[str, Any] = {}
    rows = list(cert.rows)
    side = cert.side

    # C1: side lowered to exact max corner coordinate (accepted) and 1e-30 below it (refused).
    max_coord: Fraction = base_res["_extent_max"]
    c1_contact = decide_packing(max_coord, cert.rows, check_clip_all_aabb=False)
    c1_past = decide_packing(max_coord - _EPS_PAST, cert.rows, check_clip_all_aabb=False)
    controls["C1_side_contact"] = {
        "expected_valid": True,
        "actual_valid": c1_contact["valid"],
        "wall_contacts": c1_contact["wall_contacts"],
        "passed": c1_contact["valid"] and c1_contact["wall_contacts"] >= 1,
    }
    controls["C1_side_past_1e-30"] = {
        "expected_valid": False,
        "actual_valid": c1_past["valid"],
        "wall_violations": c1_past["wall_violations"],
        "passed": (not c1_past["valid"]) and c1_past["wall_violations"] >= 1,
    }

    # C2: tightest pair closed to 1e-30 past contact along its separating axis.
    i_idx, j_idx = base_res["min_pair"]["squares"]
    sq_i_row = rows[i_idx - 1]
    sq_j_row = rows[j_idx - 1]
    ax, ay = base_res["_min_pair_axis"]
    gap: Fraction = base_res["_min_pair_gap"]
    # Choose sign of axis pointing from i toward j.
    dx = sq_j_row.x - sq_i_row.x
    dy = sq_j_row.y - sq_i_row.y
    if ax * dx + ay * dy < 0:
        ax, ay = -ax, -ay
    shift = gap + _EPS_PAST
    mutated_c2 = list(rows)
    mutated_c2[j_idx - 1] = CertRow(
        index=sq_j_row.index,
        line_no=sq_j_row.line_no,
        x=sq_j_row.x - shift * ax,
        y=sq_j_row.y - shift * ay,
        t=sq_j_row.t,
    )
    sq_i_geom = build_square(mutated_c2[i_idx - 1])
    sq_j_geom = build_square(mutated_c2[j_idx - 1])
    c2_sat_margin, _ = sat_pair_margin(sq_i_geom, sq_j_geom)
    c2_clip_area = clip_intersection_area(sq_i_geom, sq_j_geom)
    controls["C2_tightest_pair_past_1e-30"] = {
        "expected_valid": False,
        "squares": [i_idx, j_idx],
        "sat_margin_float": float(c2_sat_margin),
        "clip_area_positive": c2_clip_area > 0,
        "actual_valid": (c2_sat_margin >= 0) and (c2_clip_area == 0),
        "passed": (c2_sat_margin < 0) and (c2_clip_area > 0),
    }

    # C3: least-clearance square pushed 1e-30 past its tightest wall.
    w_sq_idx = base_res["min_wall"]["square"]
    w_name = base_res["min_wall"]["wall"]
    w_clear: Fraction = base_res["_min_wall_clearance"]
    w_row = rows[w_sq_idx - 1]
    w_shift = w_clear + _EPS_PAST
    nx, ny = w_row.x, w_row.y
    if w_name == "left":
        nx -= w_shift
    elif w_name == "right":
        nx += w_shift
    elif w_name == "bottom":
        ny -= w_shift
    else:
        ny += w_shift
    mutated_sq = build_square(
        CertRow(index=w_row.index, line_no=w_row.line_no, x=nx, y=ny, t=w_row.t)
    )
    wall_ok = (
        mutated_sq.min_x >= 0
        and mutated_sq.max_x <= side
        and mutated_sq.min_y >= 0
        and mutated_sq.max_y <= side
    )
    controls["C3_wall_past_1e-30"] = {
        "expected_valid": False,
        "square": w_sq_idx,
        "wall": w_name,
        "actual_valid": wall_ok,
        "passed": not wall_ok,
    }

    # G1: duplicate square (last replaced by copy of first).
    g1_rows = list(rows)
    g1_rows[-1] = CertRow(
        index=rows[-1].index,
        line_no=rows[-1].line_no,
        x=rows[0].x,
        y=rows[0].y,
        t=rows[0].t,
    )
    g1_sq0 = build_square(g1_rows[0])
    g1_sqlast = build_square(g1_rows[-1])
    g1_margin, _ = sat_pair_margin(g1_sq0, g1_sqlast)
    g1_area = clip_intersection_area(g1_sq0, g1_sqlast)
    controls["G1_duplicate_square"] = {
        "expected_valid": False,
        "sat_margin_exact": f"{g1_margin.numerator}/{g1_margin.denominator}",
        "clip_area_exact": f"{g1_area.numerator}/{g1_area.denominator}",
        "passed": g1_margin == -1 and g1_area == 1,
    }

    # G2: square 1 placed outside box at x = -1.
    g2_sq = build_square(
        CertRow(
            index=rows[0].index,
            line_no=rows[0].line_no,
            x=Fraction(-1),
            y=rows[0].y,
            t=rows[0].t,
        )
    )
    controls["G2_outside_container"] = {
        "expected_valid": False,
        "min_x_float": float(g2_sq.min_x),
        "passed": g2_sq.min_x < 0,
    }

    # G3: reversed rotation sense t -> -t across the whole packing.
    g3_res = decide_packing(side, cert.rows, reverse_sense=True, check_clip_all_aabb=True)
    controls["G3_reversed_sense"] = {
        "expected_valid": False,
        "actual_valid": g3_res["valid"],
        "sat_overlaps": g3_res["sat_overlaps"],
        "clip_overlaps": g3_res["clip_overlaps"],
        "method_disagreements": g3_res["method_disagreements"],
        "passed": (
            (not g3_res["valid"])
            and g3_res["sat_overlaps"] > 0
            and g3_res["sat_overlaps"] == g3_res["clip_overlaps"]
            and g3_res["method_disagreements"] == 0
        ),
    }

    all_passed = all(c["passed"] for c in controls.values())
    return {"all_passed": all_passed, "controls": controls}


def run_self_tests() -> dict[str, Any]:
    """Hold parser, Method A, and Method B to analytical ground-truth cases."""
    checks: list[dict[str, Any]] = []

    def record(name: str, *, ok: bool, detail: str = "") -> None:
        checks.append({"name": name, "passed": ok, "detail": detail})

    # 1. Edge-to-edge aligned squares: touching, separated by 1e-30, overlapping by 1e-30.
    s_a = build_square(CertRow(1, 3, Fraction(1, 2), Fraction(1, 2), Fraction(0)))
    s_b_touch = build_square(CertRow(2, 4, Fraction(3, 2), Fraction(1, 2), Fraction(0)))
    s_b_sep = build_square(
        CertRow(2, 4, Fraction(3, 2) + _EPS_PAST, Fraction(1, 2), Fraction(0))
    )
    s_b_ov = build_square(
        CertRow(2, 4, Fraction(3, 2) - _EPS_PAST, Fraction(1, 2), Fraction(0))
    )
    m_touch, _ = sat_pair_margin(s_a, s_b_touch)
    record("aligned_touch", ok=m_touch == 0 and clip_intersection_area(s_a, s_b_touch) == 0)
    m_sep, _ = sat_pair_margin(s_a, s_b_sep)
    record(
        "aligned_sep_1e-30",
        ok=m_sep == _EPS_PAST and clip_intersection_area(s_a, s_b_sep) == 0,
    )
    m_ov, _ = sat_pair_margin(s_a, s_b_ov)
    record(
        "aligned_overlap_1e-30",
        ok=m_ov == -_EPS_PAST and clip_intersection_area(s_a, s_b_ov) == _EPS_PAST,
    )

    # 2. Corner-to-corner aligned squares.
    s_c_touch = build_square(CertRow(2, 4, Fraction(3, 2), Fraction(3, 2), Fraction(0)))
    m_ct, _ = sat_pair_margin(s_a, s_c_touch)
    record("corner_touch", ok=m_ct == 0 and clip_intersection_area(s_a, s_c_touch) == 0)

    # 3. 3-4-5 rotated square (t = 1/2 -> u = (3/5, 4/5), half-extent = 7/10).
    s_rot = build_square(CertRow(1, 3, Fraction(7, 10), Fraction(7, 10), Fraction(1, 2)))
    record(
        "rot_345_unit_and_extent",
        ok=(
            s_rot.ux == Fraction(3, 5)
            and s_rot.uy == Fraction(4, 5)
            and s_rot.min_x == 0
            and s_rot.min_y == 0
            and s_rot.max_x == Fraction(7, 5)
            and s_rot.max_y == Fraction(7, 5)
        ),
    )
    # Aligned square placed touching right vertex of 3-4-5 square at x = 7/5.
    s_adj_touch = build_square(CertRow(2, 4, Fraction(19, 10), Fraction(7, 10), Fraction(0)))
    s_adj_ov = build_square(
        CertRow(2, 4, Fraction(19, 10) - _EPS_PAST, Fraction(7, 10), Fraction(0))
    )
    m_rt, _ = sat_pair_margin(s_rot, s_adj_touch)
    m_ro, _ = sat_pair_margin(s_rot, s_adj_ov)
    record(
        "rot_345_vertex_touch",
        ok=m_rt == 0 and clip_intersection_area(s_rot, s_adj_touch) == 0,
    )
    record(
        "rot_345_vertex_overlap",
        ok=m_ro < 0 and clip_intersection_area(s_rot, s_adj_ov) > 0,
    )

    # 4. Duplicate square -> margin -1, area 1.
    m_dup, _ = sat_pair_margin(s_rot, s_rot)
    record("duplicate_square", ok=m_dup == -1 and clip_intersection_area(s_rot, s_rot) == 1)

    # 5. Malformed inputs refused by strict parser.
    bad_inputs: tuple[tuple[str, bytes], ...] = (
        ("non_ascii", b"# \xe2\x80\x94\n1 1\n1/2 1/2 0\n"),
        ("crlf", b"# ok\r\n1 1\r\n1/2 1/2 0\r\n"),
        ("no_final_lf", b"# ok\n1 1\n1/2 1/2 0"),
        ("count_mismatch", b"# ok\n2 2\n1/2 1/2 0\n"),
        ("decimal_token", b"# ok\n1 1.0\n0.5 0.5 0\n"),
        ("zero_denom", b"# ok\n1 1\n1/0 1/2 0\n"),
        ("leading_plus", b"# ok\n1 1\n+1/2 1/2 0\n"),
        ("four_tokens", b"# ok\n1 1\n1/2 1/2 0 0\n"),
        ("blank_line", b"# ok\n1 1\n\n1/2 1/2 0\n"),
        ("negative_side", b"# ok\n1 -1\n1/2 1/2 0\n"),
    )
    for label, payload in bad_inputs:
        refused = False
        try:
            parse_cert_bytes(payload)
        except ParseError:
            refused = True
        record(f"parser_refuses_{label}", ok=refused)

    passed = sum(1 for c in checks if c["passed"])
    return {
        "all_passed": passed == len(checks),
        "passed": passed,
        "total": len(checks),
        "checks": checks,
    }


def verify_one_cert(
    entry: tuple[int, str, bool, str, str],
    candidates_dir_str: str,
) -> dict[str, Any]:
    """Worker entrypoint: verify digest, exact packing, and sharp controls for one file."""
    n, filename, is_primary, expected_sha, expected_ceil12 = entry
    path = Path(candidates_dir_str) / filename
    raw = path.read_bytes()
    actual_sha = hashlib.sha256(raw).hexdigest()
    sha_match = actual_sha == expected_sha

    cert = parse_cert_bytes(raw, expected_n=n)
    base_res = decide_packing(cert.side, cert.rows, check_clip_all_aabb=True)
    ctrl_res = run_sharp_controls(cert, base_res)
    ceil12 = ceiling_decimal(cert.side, 12)
    ceil16 = ceiling_decimal(cert.side, 16)
    side_dec30 = frac_to_decimal_str(cert.side, 30)

    return {
        "n": n,
        "filename": filename,
        "is_primary": is_primary,
        "bytes": len(raw),
        "sha256_expected": expected_sha,
        "sha256_actual": actual_sha,
        "sha256_match": sha_match,
        "header_comment": cert.comments[0] if cert.comments else "",
        "side_exact": f"{cert.side.numerator}/{cert.side.denominator}",
        "side_decimal_30": side_dec30,
        "side_ceil_12": ceil12,
        "side_ceil_12_matches_issue": ceil12 == expected_ceil12,
        "side_ceil_16": ceil16,
        "verification": _strip_private(base_res),
        "controls": ctrl_res,
    }


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Clean-room exact rational verification for issue #1135."
    )
    parser.add_argument(
        "--source-dir",
        required=True,
        help="Path to extracted evand/square-packing root (containing LICENSE and search/...).",
    )
    parser.add_argument(
        "--out",
        required=True,
        help="Path to write JSON receipt.",
    )
    parser.add_argument(
        "--workers",
        type=int,
        default=4,
        help="Worker processes for parallel certificate verification.",
    )
    args = parser.parse_args()

    t_start = time.perf_counter()
    source_dir = Path(args.source_dir)
    candidates_dir = source_dir / "search" / "packer" / "candidates"
    license_path = source_dir / "LICENSE"

    # 1. Self-tests first.
    selftest = run_self_tests()
    _emit(
        f"SELF_TEST passed={selftest['passed']}/{selftest['total']} ok={selftest['all_passed']}"
    )
    if not selftest["all_passed"]:
        return 1

    # 2. License verification.
    lic_bytes = license_path.read_bytes()
    lic_text = lic_bytes.decode("utf-8")
    lic_sha = hashlib.sha256(lic_bytes).hexdigest()
    lic_info = {
        "path": "LICENSE",
        "bytes": len(lic_bytes),
        "sha256": lic_sha,
        "is_mit": ("MIT License" in lic_text and "Copyright (c) 2026 Evan Daniel" in lic_text),
        "first_lines": lic_text.splitlines()[:4],
    }
    _emit(f"LICENSE is_mit={lic_info['is_mit']} sha256={lic_sha}")

    # 3. Verify all 16 certificates in parallel.
    results: list[dict[str, Any]] = []
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        futures = [
            pool.submit(verify_one_cert, entry, str(candidates_dir))
            for entry in ISSUE_1135_CERTS
        ]
        for fut in futures:
            rec = fut.result()
            results.append(rec)
            ver = rec["verification"]
            ctrl = rec["controls"]
            _emit(
                f"CERT {rec['filename']}: sha_ok={rec['sha256_match']} "
                f"valid={ver['valid']} pairs={ver['pairs_checked']} "
                f"min_wall={ver['min_wall']['clearance_float']:.3e} "
                f"min_pair={ver['min_pair']['gap_float']:.3e} "
                f"controls_ok={ctrl['all_passed']} ({ver['elapsed_seconds']}s)"
            )

    # 4. Check primary vs regularized side equality at every n.
    by_n: dict[int, dict[str, dict[str, Any]]] = {}
    for rec in results:
        kind = "primary" if rec["is_primary"] else "regularized"
        by_n.setdefault(rec["n"], {})[kind] = rec

    reg_side_comparisons: dict[str, Any] = {}
    for n, pair in sorted(by_n.items()):
        p_side = pair["primary"]["side_exact"]
        r_side = pair["regularized"]["side_exact"]
        reg_side_comparisons[str(n)] = {
            "primary_side": p_side,
            "regularized_side": r_side,
            "identical_exact_side": p_side == r_side,
        }

    all_ok = (
        selftest["all_passed"]
        and lic_info["is_mit"]
        and all(
            r["sha256_match"]
            and r["verification"]["valid"]
            and r["controls"]["all_passed"]
            and r["side_ceil_12_matches_issue"]
            for r in results
        )
        and all(c["identical_exact_side"] for c in reg_side_comparisons.values())
    )

    receipt = {
        "schema": "evand-1135-cleanroom-receipt/v1",
        "source_commit": "e4fa0bc3cf12b7a3212a53608415cac8f541c0d8",
        "python_version": sys.version,
        "all_passed": all_ok,
        "total_wall_seconds": round(time.perf_counter() - t_start, 3),
        "self_test": selftest,
        "license": lic_info,
        "regularized_side_equality": reg_side_comparisons,
        "certificates": results,
    }

    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    _emit(f"DONE all_passed={all_ok} wall={receipt['total_wall_seconds']}s out={out_path}")
    return 0 if all_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
