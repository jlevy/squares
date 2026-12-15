#!/usr/bin/env python3
"""Clean-room exact rational verifier for Witness/v2 square-packing files.

Written and self-tested before reading any producer verification code in
``JoostdeWinter/square-packing`` (issues #1269 and #1270). Shares zero code
with ``sqpack`` or with the submission repository.

All geometric and algebraic decisions use Python's exact arbitrary-precision
``fractions.Fraction`` and ``int`` arithmetic. Pairwise interior disjointness
is decided by two independent exact methods sharing only the verified corners:

- Method A: exact axis-aligned bounding-box (AABB) strict separation filter
  plus exact 4-axis Separating Axis Theorem (SAT) on every pair whose AABB gap
  is strictly below ``1/2``.
- Method B: exact Sutherland-Hodgman polygon clipping and exact twice-shoelace
  area on every pair whose closed AABBs touch or overlap (``aabb_gap <= 0``),
  cross-checked against Method A for zero disagreements.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import re
import sys
import time
from dataclasses import dataclass
from decimal import Decimal, localcontext
from fractions import Fraction
from pathlib import Path
from typing import Any

import yaml

type Point = tuple[Fraction, Fraction]
type Square = tuple[Point, Point, Point, Point]
type AABB = tuple[Fraction, Fraction, Fraction, Fraction]

_RATIONAL_RE = re.compile(r"^[+-]?(?:\d+(?:/\d+)?|\d+\.\d+)$")
_HALF = Fraction(1, 2)
_SAT_AABB_CUTOFF = Fraction(1, 2)


def parse_exact_rational(token: object, label: str) -> Fraction:
    """Strictly parse a rational string (integer, a/b, or finite decimal)."""
    if type(token) is not str:
        raise ValueError(f"{label}: expected rational string, got {type(token).__name__}")
    if not _RATIONAL_RE.match(token):
        raise ValueError(f"{label}: invalid rational literal {token!r}")
    if "/" in token:
        _, denom = token.split("/", 1)
        if int(denom) == 0:
            raise ValueError(f"{label}: zero denominator")
    return Fraction(token)


def exact_terminating_decimal(value: Fraction) -> str | None:
    """Return exact decimal string if value has denominator 2^a * 5^b, else None."""
    d = value.denominator
    twos = 0
    while d % 2 == 0:
        d //= 2
        twos += 1
    fives = 0
    while d % 5 == 0:
        d //= 5
        fives += 1
    if d != 1:
        return None
    places = max(twos, fives)
    scale_num = value.numerator * (2 ** (places - twos)) * (5 ** (places - fives))
    sign = "-" if scale_num < 0 else ""
    digits = str(abs(scale_num))
    if places == 0:
        return f"{sign}{digits}"
    if len(digits) <= places:
        digits = digits.zfill(places + 1)
    int_part = digits[:-places]
    frac_part = digits[-places:].rstrip("0")
    if not frac_part:
        return f"{sign}{int_part}"
    return f"{sign}{int_part}.{frac_part}"


def decimal_approx(value: Fraction, places: int = 30) -> str:
    """Format a Fraction to ``places`` decimal places (exact truncated/rounded view)."""
    with localcontext() as ctx:
        ctx.prec = max(80, places + 30)
        q = Decimal(value.numerator) / Decimal(value.denominator)
        return f"{q:.{places}f}"


def ceiling_decimal(value: Fraction, places: int = 12) -> tuple[str, Fraction]:
    """Exact upward rounding of a rational to ``places`` decimal places."""
    scale = 10**places
    scaled_num = value.numerator * scale
    ceil_int = -(-scaled_num // value.denominator)
    exact_ceil = Fraction(ceil_int, scale)
    step = Fraction(1, scale)
    if not (exact_ceil - step < value <= exact_ceil):
        raise AssertionError("ceiling inequality violated")
    sign = "-" if ceil_int < 0 else ""
    digits = str(abs(ceil_int)).zfill(places + 1)
    text = f"{sign}{digits[:-places]}.{digits[-places:]}"
    return text, exact_ceil


def format_fraction_short(value: Fraction) -> str:
    """Format exact rational; if huge, provide scientific approximation alongside exactness."""
    if value == 0:
        return "0"
    term = exact_terminating_decimal(value)
    if term is not None and len(term) <= 80:
        return term
    # Compute exact scientific notation to 12 sig figs via Decimal
    with localcontext() as ctx:
        ctx.prec = 80
        d = Decimal(value.numerator) / Decimal(value.denominator)
        return f"{d:.12e}"


def parse_witness_v2(
    path: Path,
) -> tuple[dict[str, Any], list[Square], Fraction, list[str]]:
    """Parse a Witness/v2 rational YAML file strictly without importing sqpack."""
    raw_bytes = path.read_bytes()
    sha256 = hashlib.sha256(raw_bytes).hexdigest()
    doc = yaml.load(raw_bytes.decode("utf-8"), Loader=yaml.CSafeLoader)
    if not isinstance(doc, dict):
        raise ValueError("top-level YAML document must be a mapping")
    meta = doc.get("softschema")
    witness = doc.get("witness")
    if not isinstance(meta, dict) or not isinstance(witness, dict):
        raise ValueError("expected softschema and witness mappings")
    if meta.get("contract") != "packing.squares:Witness/v2":
        raise ValueError(f"unsupported contract: {meta.get('contract')!r}")
    if meta.get("envelope") not in (None, "witness"):
        raise ValueError(f"unexpected envelope: {meta.get('envelope')!r}")

    if witness.get("square_size") != "1":
        raise ValueError(f"expected square_size='1', got {witness.get('square_size')!r}")
    scalar = witness.get("scalar")
    if scalar != {"kind": "rational"}:
        raise ValueError(f"expected rational scalar, got {scalar!r}")

    coords = witness.get("coordinates")
    if not isinstance(coords, dict):
        raise ValueError("missing coordinates block")
    origin = coords.get("origin")
    if origin not in ("lower-left", "container-center"):
        raise ValueError(f"unsupported origin: {origin!r}")
    if coords.get("axes") != "x-right-y-up":
        raise ValueError(f"unsupported axes: {coords.get('axes')!r}")
    if coords.get("angle_unit") != "not-applicable":
        raise ValueError(f"expected angle_unit='not-applicable', got {coords.get('angle_unit')!r}")

    n = witness.get("n")
    raw_squares = witness.get("squares")
    if type(n) is not int or n < 1:
        raise ValueError(f"invalid n: {n!r}")
    if not isinstance(raw_squares, list) or len(raw_squares) != n:
        raise ValueError(
            f"cardinality mismatch: declared n={n}, got {len(raw_squares) if isinstance(raw_squares, list) else type(raw_squares).__name__}"
        )

    side = parse_exact_rational(witness.get("side"), "witness.side")
    if side <= 0:
        raise ValueError(f"non-positive side: {side}")
    shift = side / 2 if origin == "container-center" else Fraction(0)

    rep = witness.get("representation")
    if rep not in ("corners", "center-basis"):
        raise ValueError(f"unsupported rational representation: {rep!r}")

    seen_ids: set[Any] = set()
    squares: list[Square] = []
    parse_failures: list[str] = []

    for idx, entry in enumerate(raw_squares):
        if not isinstance(entry, dict):
            raise ValueError(f"square[{idx}] is not a mapping")
        sq_id = entry.get("id")
        if sq_id is None or (type(sq_id) not in (int, str)):
            raise ValueError(f"square[{idx}] has invalid id {sq_id!r}")
        if sq_id in seen_ids:
            raise ValueError(f"duplicate square id {sq_id!r}")
        seen_ids.add(sq_id)

        if rep == "corners":
            raw_corners = entry.get("corners")
            if not isinstance(raw_corners, list) or len(raw_corners) != 4:
                raise ValueError(f"square[{idx}] must have 4 corners")
            pts: list[Point] = []
            for c_idx, pt in enumerate(raw_corners):
                if not isinstance(pt, list) or len(pt) != 2:
                    raise ValueError(f"square[{idx}].corners[{c_idx}] must be [x, y]")
                px = parse_exact_rational(pt[0], f"sq[{idx}].c[{c_idx}].x") + shift
                py = parse_exact_rational(pt[1], f"sq[{idx}].c[{c_idx}].y") + shift
                pts.append((px, py))
            squares.append((pts[0], pts[1], pts[2], pts[3]))
        else:
            raw_center = entry.get("center")
            raw_basis = entry.get("basis")
            if (
                not isinstance(raw_center, list)
                or len(raw_center) != 2
                or not isinstance(raw_basis, list)
                or len(raw_basis) != 2
            ):
                raise ValueError(f"square[{idx}] must have 2-element center and basis")
            cx = parse_exact_rational(raw_center[0], f"sq[{idx}].center.x") + shift
            cy = parse_exact_rational(raw_center[1], f"sq[{idx}].center.y") + shift
            ux = parse_exact_rational(raw_basis[0], f"sq[{idx}].basis.x")
            uy = parse_exact_rational(raw_basis[1], f"sq[{idx}].basis.y")
            if ux * ux + uy * uy != 1:
                parse_failures.append(f"square {idx} (id={sq_id}) basis norm^2 != 1")
            vx, vy = -uy, ux
            hx_u, hy_u = ux * _HALF, uy * _HALF
            hx_v, hy_v = vx * _HALF, vy * _HALF
            p0 = (cx - hx_u - hx_v, cy - hy_u - hy_v)
            p1 = (cx + hx_u - hx_v, cy + hy_u - hy_v)
            p2 = (cx + hx_u + hx_v, cy + hy_u + hy_v)
            p3 = (cx - hx_u + hx_v, cy - hy_u + hy_v)
            squares.append((p0, p1, p2, p3))

    info = {
        "file": str(path),
        "bytes": len(raw_bytes),
        "sha256": sha256,
        "id": witness.get("id"),
        "n": n,
        "representation": rep,
        "origin": origin,
    }
    return info, squares, side, parse_failures


def _sub(a: Point, b: Point) -> Point:
    return (a[0] - b[0], a[1] - b[1])


def _dot(a: Point, b: Point) -> Fraction:
    return a[0] * b[0] + a[1] * b[1]


def _cross(a: Point, b: Point) -> Fraction:
    return a[0] * b[1] - a[1] * b[0]


def verify_unit_square(sq: Square, idx: int) -> tuple[Square, list[str], bool]:
    """Verify exact unit square geometry; return CCW-ordered corners, failures, was_cw."""
    failures: list[str] = []
    edges = [_sub(sq[(k + 1) % 4], sq[k]) for k in range(4)]
    for k, e in enumerate(edges):
        if _dot(e, e) != 1:
            failures.append(f"square {idx} edge {k} squared length != 1")
        if _dot(e, edges[(k + 1) % 4]) != 0:
            failures.append(f"square {idx} corner {(k + 1) % 4} not right angle")
    if edges[0] != (-edges[2][0], -edges[2][1]) or edges[1] != (-edges[3][0], -edges[3][1]):
        failures.append(f"square {idx} does not close as a parallelogram")
    orient = _cross(edges[0], edges[1])
    was_cw = False
    if orient == 1:
        ccw = sq
    elif orient == -1:
        was_cw = True
        ccw = (sq[0], sq[3], sq[2], sq[1])
    else:
        failures.append(f"square {idx} signed area {orient} not +/-1")
        ccw = sq
    return ccw, failures, was_cw


def _aabb(sq: Square) -> AABB:
    xs = (sq[0][0], sq[1][0], sq[2][0], sq[3][0])
    ys = (sq[0][1], sq[1][1], sq[2][1], sq[3][1])
    return (min(xs), max(xs), min(ys), max(ys))


def _aabb_gap(a: AABB, b: AABB) -> Fraction:
    return max(b[0] - a[1], a[0] - b[1], b[2] - a[3], a[2] - b[3])


def _edge_normals(sq: Square) -> tuple[Point, Point]:
    e0 = _sub(sq[1], sq[0])
    e1 = _sub(sq[2], sq[1])
    return ((-e0[1], e0[0]), (-e1[1], e1[0]))


def _project_interval(sq: Square, normal: Point) -> tuple[Fraction, Fraction]:
    v0 = _dot(sq[0], normal)
    v1 = _dot(sq[1], normal)
    v2 = _dot(sq[2], normal)
    v3 = _dot(sq[3], normal)
    return (min(v0, v1, v2, v3), max(v0, v1, v2, v3))


def sat_gap_method_a(
    sq_a: Square,
    sq_b: Square,
    own_a: tuple[tuple[Point, tuple[Fraction, Fraction]], tuple[Point, tuple[Fraction, Fraction]]],
    own_b: tuple[tuple[Point, tuple[Fraction, Fraction]], tuple[Point, tuple[Fraction, Fraction]]],
) -> Fraction:
    """Method A: exact 4-axis SAT gap (negative iff interiors overlap)."""
    best: Fraction | None = None
    for normal, (alo, ahi) in own_a:
        blo, bhi = _project_interval(sq_b, normal)
        g1 = blo - ahi
        g2 = alo - bhi
        g = g1 if g1 >= g2 else g2
        if best is None or g > best:
            best = g
    for normal, (blo, bhi) in own_b:
        alo, ahi = _project_interval(sq_a, normal)
        g1 = blo - ahi
        g2 = alo - bhi
        g = g1 if g1 >= g2 else g2
        if best is None or g > best:
            best = g
    assert best is not None
    return best


def clip_twice_area_method_b(ccw_a: Square, ccw_b: Square) -> Fraction:
    """Method B: exact Sutherland-Hodgman polygon clipping; returns 2 * Area(A cap B)."""
    poly: list[Point] = list(ccw_b)
    for k in range(4):
        if not poly:
            return Fraction(0)
        p = ccw_a[k]
        q = ccw_a[(k + 1) % 4]
        edge = _sub(q, p)
        nxt: list[Point] = []
        prev = poly[-1]
        prev_side = _cross(edge, _sub(prev, p))
        for curr in poly:
            curr_side = _cross(edge, _sub(curr, p))
            if curr_side >= 0:
                if prev_side < 0:
                    t = prev_side / (prev_side - curr_side)
                    nxt.append((prev[0] + t * (curr[0] - prev[0]), prev[1] + t * (curr[1] - prev[1])))
                nxt.append(curr)
            elif prev_side >= 0:
                t = prev_side / (prev_side - curr_side)
                nxt.append((prev[0] + t * (curr[0] - prev[0]), prev[1] + t * (curr[1] - prev[1])))
            prev = curr
            prev_side = curr_side
        poly = nxt
    if len(poly) < 3:
        return Fraction(0)
    twice_area = Fraction(0)
    m = len(poly)
    for k in range(m):
        x1, y1 = poly[k]
        x2, y2 = poly[(k + 1) % m]
        twice_area += x1 * y2 - x2 * y1
    return twice_area


@dataclass(frozen=True, slots=True)
class ExactDecision:
    """Full exact verification receipt for one square-packing configuration."""

    valid: bool
    n: int
    side: Fraction
    all_pairs: int
    aabb_strict_skipped: int
    sat_evaluated: int
    method_b_clipped: int
    method_disagreements: int
    overlapping_pairs: int
    touching_pairs: int
    strict_pairs: int
    wall_violations: int
    wall_contacts: int
    cw_squares: int
    axis_aligned_squares: int
    tilted_squares: int
    tilt_classes: int
    max_corner_denom_digits: int
    min_wall_clearance: Fraction
    min_wall_detail: dict[str, Any]
    min_pair_gap: Fraction | None
    min_pair_indices: tuple[int, int] | None
    failures: tuple[str, ...]
    elapsed_seconds: float

    def to_dict(self) -> dict[str, Any]:
        ceil12_str, _ = ceiling_decimal(self.side, 12)
        term = exact_terminating_decimal(self.side)
        return {
            "verdict": "VALID" if self.valid else "INVALID",
            "valid": self.valid,
            "n": self.n,
            "side_exact_rational": f"{self.side.numerator}/{self.side.denominator}",
            "side_exact_decimal": term,
            "side_decimal_30": decimal_approx(self.side, 30),
            "side_ceiling_12": ceil12_str,
            "all_pairs": self.all_pairs,
            "aabb_strict_skipped": self.aabb_strict_skipped,
            "sat_evaluated": self.sat_evaluated,
            "method_b_clipped": self.method_b_clipped,
            "method_disagreements": self.method_disagreements,
            "overlapping_pairs": self.overlapping_pairs,
            "touching_pairs": self.touching_pairs,
            "strict_pairs": self.strict_pairs,
            "wall_violations": self.wall_violations,
            "wall_contacts": self.wall_contacts,
            "cw_squares": self.cw_squares,
            "axis_aligned_squares": self.axis_aligned_squares,
            "tilted_squares": self.tilted_squares,
            "tilt_classes": self.tilt_classes,
            "max_corner_denom_digits": self.max_corner_denom_digits,
            "min_wall_clearance_approx": format_fraction_short(self.min_wall_clearance),
            "min_wall_clearance_exact": f"{self.min_wall_clearance.numerator}/{self.min_wall_clearance.denominator}",
            "min_wall_detail": self.min_wall_detail,
            "min_pair_gap_approx": (
                format_fraction_short(self.min_pair_gap)
                if self.min_pair_gap is not None
                else None
            ),
            "min_pair_gap_exact": (
                f"{self.min_pair_gap.numerator}/{self.min_pair_gap.denominator}"
                if self.min_pair_gap is not None
                else None
            ),
            "min_pair_indices_0based": list(self.min_pair_indices)
            if self.min_pair_indices is not None
            else None,
            "failure_count": len(self.failures),
            "failures": list(self.failures[:25]),
            "elapsed_seconds": round(self.elapsed_seconds, 4),
        }


def decide_squares(
    squares: list[Square],
    side: Fraction,
    *,
    extra_failures: list[str] | None = None,
    sat_aabb_cutoff: Fraction = _SAT_AABB_CUTOFF,
) -> ExactDecision:
    """Independently decide exact validity of rational unit squares in [0, side]^2."""
    t0 = time.perf_counter()
    n = len(squares)
    failures: list[str] = list(extra_failures or [])
    if n < 1:
        failures.append("empty packing")
    if side <= 0:
        failures.append(f"side must be positive, got {side}")

    ccw_squares: list[Square] = []
    cw_count = 0
    axis_aligned = 0
    tilted = 0
    tilt_keys: set[tuple[Fraction, Fraction]] = set()
    max_denom_digits = 0

    for i, sq in enumerate(squares):
        ccw, sq_fails, was_cw = verify_unit_square(sq, i)
        failures.extend(sq_fails)
        if was_cw:
            cw_count += 1
        ccw_squares.append(ccw)
        for px, py in ccw:
            max_denom_digits = max(
                max_denom_digits,
                len(str(px.denominator)),
                len(str(py.denominator)),
            )
        e0 = _sub(ccw[1], ccw[0])
        ax, ay = abs(e0[0]), abs(e0[1])
        if (ax == 1 and ay == 0) or (ax == 0 and ay == 1):
            axis_aligned += 1
        else:
            tilted += 1
            # Canonical direction modulo quarter-turn: (max(|dx|,|dy|), min(|dx|,|dy|))
            tilt_keys.add((max(ax, ay), min(ax, ay)))

    # Box containment
    wall_violations = 0
    wall_contacts = 0
    min_wall_clearance: Fraction | None = None
    min_wall_detail: dict[str, Any] = {}
    for i, sq in enumerate(ccw_squares):
        for c_idx, (px, py) in enumerate(sq):
            for wall_name, clr in (
                ("x>=0", px),
                ("y>=0", py),
                ("x<=S", side - px),
                ("y<=S", side - py),
            ):
                if clr < 0:
                    wall_violations += 1
                    if len(failures) < 50:
                        failures.append(f"square {i} corner {c_idx} violates {wall_name}")
                elif clr == 0:
                    wall_contacts += 1
                if min_wall_clearance is None or clr < min_wall_clearance:
                    min_wall_clearance = clr
                    min_wall_detail = {"square_0based": i, "corner": c_idx, "wall": wall_name}

    if min_wall_clearance is None:
        min_wall_clearance = Fraction(0)

    # Precompute AABBs and own SAT projections
    aabbs = [_aabb(sq) for sq in ccw_squares]
    own_projs = [
        (
            (normals[0], _project_interval(sq, normals[0])),
            (normals[1], _project_interval(sq, normals[1])),
        )
        for sq in ccw_squares
        for normals in (_edge_normals(sq),)
    ]

    all_pairs = n * (n - 1) // 2
    aabb_strict_skipped = 0
    sat_evaluated = 0
    method_b_clipped = 0
    method_disagreements = 0
    overlapping_pairs = 0
    touching_pairs = 0
    strict_pairs = 0
    min_pair_gap: Fraction | None = None
    min_pair_indices: tuple[int, int] | None = None

    for i in range(n):
        aabb_i = aabbs[i]
        sq_i = ccw_squares[i]
        own_i = own_projs[i]
        for j in range(i + 1, n):
            ag = _aabb_gap(aabb_i, aabbs[j])
            if ag >= sat_aabb_cutoff:
                aabb_strict_skipped += 1
                strict_pairs += 1
                continue
            sat_evaluated += 1
            gap = sat_gap_method_a(sq_i, ccw_squares[j], own_i, own_projs[j])
            if min_pair_gap is None or gap < min_pair_gap:
                min_pair_gap = gap
                min_pair_indices = (i, j)
            if gap < 0:
                overlapping_pairs += 1
                if len(failures) < 50:
                    failures.append(f"squares {i} and {j} overlap (Method A)")
            elif gap == 0:
                touching_pairs += 1
            else:
                strict_pairs += 1

            # Method B on every pair whose closed AABBs touch or overlap
            if ag <= 0:
                method_b_clipped += 1
                twice_area = clip_twice_area_method_b(sq_i, ccw_squares[j])
                if (gap < 0) != (twice_area > 0):
                    method_disagreements += 1
                    failures.append(
                        f"Method A vs Method B disagreement on pair ({i}, {j}): "
                        f"sat_gap={gap}, twice_area={twice_area}"
                    )

    if aabb_strict_skipped + sat_evaluated != all_pairs:
        failures.append("internal pair accounting mismatch")
    if method_disagreements > 0:
        failures.append(f"{method_disagreements} Method A / Method B disagreements")

    elapsed = time.perf_counter() - t0
    return ExactDecision(
        valid=(len(failures) == 0),
        n=n,
        side=side,
        all_pairs=all_pairs,
        aabb_strict_skipped=aabb_strict_skipped,
        sat_evaluated=sat_evaluated,
        method_b_clipped=method_b_clipped,
        method_disagreements=method_disagreements,
        overlapping_pairs=overlapping_pairs,
        touching_pairs=touching_pairs,
        strict_pairs=strict_pairs,
        wall_violations=wall_violations,
        wall_contacts=wall_contacts,
        cw_squares=cw_count,
        axis_aligned_squares=axis_aligned,
        tilted_squares=tilted,
        tilt_classes=len(tilt_keys),
        max_corner_denom_digits=max_denom_digits,
        min_wall_clearance=min_wall_clearance,
        min_wall_detail=min_wall_detail,
        min_pair_gap=min_pair_gap,
        min_pair_indices=min_pair_indices,
        failures=tuple(failures),
        elapsed_seconds=elapsed,
    )


def verify_file(path: Path) -> dict[str, Any]:
    """Parse and independently exact-verify one Witness/v2 file."""
    info, squares, side, parse_failures = parse_witness_v2(path)
    decision = decide_squares(squares, side, extra_failures=parse_failures)
    return {
        "custody": info,
        "decision": decision.to_dict(),
    }


def check_gobel_636_inequality(side: Fraction) -> dict[str, Any]:
    """Exact integer proof of side < 13 + 9*sqrt(2) via (side - 13)^2 < 162."""
    p, q = side.numerator, side.denominator
    gt_13 = p > 13 * q
    lhs = (p - 13 * q) ** 2
    rhs = 162 * (q**2)
    diff = rhs - lhs  # strictly > 0 iff (L - 13)^2 < 162
    with localcontext() as ctx:
        ctx.prec = 80
        gobel_dec = Decimal(13) + Decimal(9) * Decimal(2).sqrt()
        side_dec = Decimal(p) / Decimal(q)
        margin_dec = gobel_dec - side_dec
    return {
        "gobel_exact_form": "13 + 9*sqrt(2)",
        "gobel_decimal_30": f"{gobel_dec:.30f}",
        "side_gt_13": gt_13,
        "strictly_below_gobel": bool(gt_13 and diff > 0),
        "exact_integer_margin_162q2_minus_p_minus_13q_sq": str(diff),
        "margin_decimal_30": f"{margin_dec:.30f}",
        "margin_decimal_12": f"{margin_dec:.12f}",
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Clean-room Witness/v2 exact rational verifier.")
    parser.add_argument("witnesses", nargs="+", type=Path)
    parser.add_argument("--json-out", type=Path, default=None)
    args = parser.parse_args(argv)

    results = []
    all_valid = True
    for wp in args.witnesses:
        rec = verify_file(wp)
        if rec["decision"]["n"] == 636:
            _, _, side, _ = parse_witness_v2(wp)
            rec["gobel_comparison"] = check_gobel_636_inequality(side)
        results.append(rec)
        if not rec["decision"]["valid"]:
            all_valid = False
        sys.stdout.write(
            f"{rec['decision']['verdict']} n={rec['decision']['n']} "
            f"ceil12={rec['decision']['side_ceiling_12']} "
            f"pairs={rec['decision']['all_pairs']} "
            f"(sat={rec['decision']['sat_evaluated']}, clip={rec['decision']['method_b_clipped']}, "
            f"disagree={rec['decision']['method_disagreements']}) "
            f"min_wall={rec['decision']['min_wall_clearance_approx']} "
            f"min_gap={rec['decision']['min_pair_gap_approx']} "
            f"t={rec['decision']['elapsed_seconds']}s\n"
        )

    if args.json_out is not None:
        args.json_out.parent.mkdir(parents=True, exist_ok=True)
        args.json_out.write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")
    return 0 if all_valid else 1


if __name__ == "__main__":
    raise SystemExit(main())
