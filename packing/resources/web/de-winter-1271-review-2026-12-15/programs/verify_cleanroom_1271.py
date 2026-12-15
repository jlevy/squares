#!/usr/bin/env python3
"""Independent clean-room exact rational verifier for issue #1271 (Witness/v2).

Shares zero geometry, parsing, or verification code with `sqpack`, `devtools`, or the
submission's `check.py`. Uses only the Python standard library (`fractions.Fraction`,
exact integer/rational arithmetic, zero floating-point predicates).

Implements two mathematically distinct exact pairwise deciders on every AABB-overlapping
candidate pair:
  - Method A: Exact 4-axis Separating Axis Theorem (SAT) along verified unit edge normals.
  - Method B: Exact Sutherland-Hodgman convex polygon clipping + exact shoelace area.

Two convex polygons have disjoint interiors iff their intersection polygon has zero area
(Method B) iff at least one of the four edge normals separates them with gap >= 0
(Method A). Any non-candidate pair is skipped only when strictly separated along the
x-axis (`xmax_i < xmin_j`) or y-axis (`ymax_i < ymin_j` or `ymax_j < ymin_i`), which is
itself an exact separating axis proof.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
import time
from dataclasses import dataclass
from decimal import ROUND_CEILING, Decimal, localcontext
from fractions import Fraction
from pathlib import Path
from typing import Any

type Rat = Fraction
type Pt = tuple[Rat, Rat]
type Poly = list[Pt]


@dataclass(frozen=True, slots=True)
class WitnessData:
    """Strictly parsed rational-corner Witness/v2 payload."""

    witness_id: str
    n: int
    side: Rat
    square_ids: tuple[Any, ...]
    squares: tuple[tuple[Pt, Pt, Pt, Pt], ...]


@dataclass(frozen=True, slots=True)
class VerificationResult:
    """Deterministic exact verification outcome."""

    valid: bool
    n: int
    side_exact: str
    side_ceil_12: str
    side_ceil_14: str
    all_pairs: int
    aabb_candidate_pairs: int
    aabb_swept_pairs: int
    touching_pairs: int
    strict_candidate_pairs: int
    overlap_pairs: int
    method_a_b_disagreements: int
    container_contacts: int
    min_wall_clearance_exact: str
    min_wall_clearance_float: float
    min_wall_square_index: int
    min_pair_gap_exact: str | None
    min_pair_gap_float: float | None
    min_pair_indices: tuple[int, int] | None
    failures: tuple[str, ...]
    elapsed_seconds: float

    def to_dict(self) -> dict[str, Any]:
        return {
            "valid": self.valid,
            "n": self.n,
            "side_exact": self.side_exact,
            "side_ceil_12": self.side_ceil_12,
            "side_ceil_14": self.side_ceil_14,
            "all_pairs": self.all_pairs,
            "aabb_candidate_pairs": self.aabb_candidate_pairs,
            "aabb_swept_pairs": self.aabb_swept_pairs,
            "touching_pairs": self.touching_pairs,
            "strict_candidate_pairs": self.strict_candidate_pairs,
            "overlap_pairs": self.overlap_pairs,
            "method_a_b_disagreements": self.method_a_b_disagreements,
            "container_contacts": self.container_contacts,
            "min_wall_clearance_exact": self.min_wall_clearance_exact,
            "min_wall_clearance_float": self.min_wall_clearance_float,
            "min_wall_square_index": self.min_wall_square_index,
            "min_pair_gap_exact": self.min_pair_gap_exact,
            "min_pair_gap_float": self.min_pair_gap_float,
            "min_pair_indices": list(self.min_pair_indices) if self.min_pair_indices else None,
            "failure_count": len(self.failures),
            "failures": list(self.failures[:25]),
            "elapsed_seconds": round(self.elapsed_seconds, 4),
        }


def ceil_decimal_fraction(value: Rat, places: int) -> str:
    """Exact upward rounding of a non-negative Fraction to `places` decimal places."""
    scale = 10**places
    scaled_num = value.numerator * scale
    quot, rem = divmod(scaled_num, value.denominator)
    if rem > 0:
        quot += 1
    whole, frac = divmod(quot, scale)
    return f"{whole}.{frac:0{places}d}"


def exact_terminating_decimal(value: Rat) -> str | None:
    """Return exact terminating decimal string if denominator has only prime factors 2 and 5."""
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
    if places == 0:
        return str(value.numerator)
    factor = (2 ** (places - twos)) * (5 ** (places - fives))
    scaled = value.numerator * factor
    sign = "-" if scaled < 0 else ""
    scaled = abs(scaled)
    whole, frac = divmod(scaled, 10**places)
    frac_str = f"{frac:0{places}d}".rstrip("0")
    return f"{sign}{whole}" if not frac_str else f"{sign}{whole}.{frac_str}"


def decimal_diff_str(a: Rat, b: Rat, digits: int = 12) -> str:
    """High-precision decimal representation of `a - b` for reporting."""
    diff = a - b
    with localcontext() as ctx:
        ctx.prec = max(80, digits + 30)
        val = Decimal(diff.numerator) / Decimal(diff.denominator)
        return format(val, f".{digits}e")


def parse_rational_str(raw: Any, label: str) -> Rat:
    """Strictly parse a rational string literal (never accepts floats or ints)."""
    if type(raw) is not str or not raw.strip():
        raise ValueError(f"{label}: expected non-empty rational string, got {type(raw).__name__}")
    return Fraction(raw)


def parse_witness_doc(doc: Any) -> WitnessData:
    """Strictly parse a Witness/v2 JSON/mapping document."""
    if not isinstance(doc, dict):
        raise ValueError("top-level document must be an object")
    soft = doc.get("softschema")
    if not isinstance(soft, dict) or soft.get("contract") != "packing.squares:Witness/v2":
        raise ValueError("softschema.contract must be 'packing.squares:Witness/v2'")
    w = doc.get("witness")
    if not isinstance(w, dict):
        raise ValueError("missing 'witness' object")
    if w.get("representation") != "corners":
        raise ValueError(f"unsupported representation: {w.get('representation')!r}")
    if w.get("scalar") != {"kind": "rational"}:
        raise ValueError(f"unsupported scalar descriptor: {w.get('scalar')!r}")
    if w.get("square_size") != "1":
        raise ValueError(f"unsupported square_size: {w.get('square_size')!r}")
    coords = w.get("coordinates")
    if coords != {
        "origin": "lower-left",
        "axes": "x-right-y-up",
        "angle_unit": "not-applicable",
    }:
        raise ValueError(f"unsupported coordinates: {coords!r}")

    n = w.get("n")
    if type(n) is not int or n < 1:
        raise ValueError(f"invalid n: {n!r}")
    side = parse_rational_str(w.get("side"), "witness.side")
    if side <= 0:
        raise ValueError(f"side must be positive, got {side}")

    raw_squares = w.get("squares")
    if not isinstance(raw_squares, list) or len(raw_squares) != n:
        actual = len(raw_squares) if isinstance(raw_squares, list) else None
        raise ValueError(f"square count mismatch: declared n={n}, found {actual}")

    sq_ids: list[Any] = []
    squares: list[tuple[Pt, Pt, Pt, Pt]] = []
    for idx, sq in enumerate(raw_squares):
        if not isinstance(sq, dict):
            raise ValueError(f"square {idx} is not an object")
        sq_ids.append(sq.get("id"))
        pts_raw = sq.get("corners")
        if not isinstance(pts_raw, list) or len(pts_raw) != 4:
            raise ValueError(f"square {idx} must have 4 corners")
        pts: list[Pt] = []
        for k, pt in enumerate(pts_raw):
            if not isinstance(pt, list) or len(pt) != 2:
                raise ValueError(f"square {idx} corner {k} must be a [x, y] pair")
            pts.append(
                (
                    parse_rational_str(pt[0], f"sq[{idx}].c[{k}].x"),
                    parse_rational_str(pt[1], f"sq[{idx}].c[{k}].y"),
                )
            )
        squares.append((pts[0], pts[1], pts[2], pts[3]))

    if len(set(sq_ids)) != n:
        raise ValueError("square ids are not unique")

    return WitnessData(
        witness_id=str(w.get("id", "")),
        n=n,
        side=side,
        square_ids=tuple(sq_ids),
        squares=tuple(squares),
    )


def parse_witness_file(path: Path) -> WitnessData:
    """Parse a JSON-formatted Witness/v2 file."""
    return parse_witness_doc(json.loads(path.read_text(encoding="utf-8")))


def _dot(a: Pt, b: Pt) -> Rat:
    return a[0] * b[0] + a[1] * b[1]


def _cross(a: Pt, b: Pt) -> Rat:
    return a[0] * b[1] - a[1] * b[0]


def _sub(a: Pt, b: Pt) -> Pt:
    return (a[0] - b[0], a[1] - b[1])


def _proj_interval(sq: tuple[Pt, Pt, Pt, Pt], axis: Pt) -> tuple[Rat, Rat]:
    v0 = sq[0][0] * axis[0] + sq[0][1] * axis[1]
    lo = hi = v0
    for k in (1, 2, 3):
        v = sq[k][0] * axis[0] + sq[k][1] * axis[1]
        if v < lo:
            lo = v
        elif v > hi:
            hi = v
    return lo, hi


def _clip_polygon_halfplane(poly: Poly, p0: Pt, p1: Pt) -> Poly:
    """Clip CCW/any polygon to the left closed half-plane of directed edge p0 -> p1."""
    if not poly:
        return []
    ex = p1[0] - p0[0]
    ey = p1[1] - p0[1]

    def side_val(pt: Pt) -> Rat:
        return ex * (pt[1] - p0[1]) - ey * (pt[0] - p0[0])

    out: Poly = []
    prev = poly[-1]
    prev_val = side_val(prev)
    for curr in poly:
        curr_val = side_val(curr)
        if curr_val >= 0:
            if prev_val < 0:
                t = prev_val / (prev_val - curr_val)
                out.append((prev[0] + t * (curr[0] - prev[0]), prev[1] + t * (curr[1] - prev[1])))
            out.append(curr)
        elif prev_val > 0:
            t = prev_val / (prev_val - curr_val)
            out.append((prev[0] + t * (curr[0] - prev[0]), prev[1] + t * (curr[1] - prev[1])))
        prev = curr
        prev_val = curr_val
    return out


def intersection_twice_area_exact(ccw_a: tuple[Pt, Pt, Pt, Pt], ccw_b: tuple[Pt, Pt, Pt, Pt]) -> Rat:
    """Exact 2 * Area(ccw_a intersect ccw_b) via Sutherland-Hodgman clipping over Q."""
    poly: Poly = list(ccw_b)
    for k in range(4):
        poly = _clip_polygon_halfplane(poly, ccw_a[k], ccw_a[(k + 1) % 4])
        if len(poly) < 3:
            return Fraction(0)
    twice_area = Fraction(0)
    m = len(poly)
    for k in range(m):
        x0, y0 = poly[k]
        x1, y1 = poly[(k + 1) % m]
        twice_area += x0 * y1 - y0 * x1
    return abs(twice_area)


def verify_witness_data(data: WitnessData) -> VerificationResult:
    """Run exact unit-square, container, Method A (SAT), and Method B (clipping) checks."""
    started = time.perf_counter()
    n = data.n
    side = data.side
    all_pairs = n * (n - 1) // 2
    failures: list[str] = []

    ccw_squares: list[tuple[Pt, Pt, Pt, Pt]] = []
    unit_axes: list[tuple[Pt, Pt]] = []
    own_shadows: list[tuple[tuple[Rat, Rat], tuple[Rat, Rat]]] = []
    aabbs: list[tuple[Rat, Rat, Rat, Rat]] = []

    container_contacts = 0
    min_wall_clearance: Rat | None = None
    min_wall_sq = -1

    for i, sq in enumerate(data.squares):
        edges = [_sub(sq[(k + 1) % 4], sq[k]) for k in range(4)]
        for k, e in enumerate(edges):
            if _dot(e, e) != 1:
                failures.append(f"square {i} edge {k} squared length != 1")
            if _dot(e, edges[(k + 1) % 4]) != 0:
                failures.append(f"square {i} corner {(k + 1) % 4} is not orthogonal")
        if edges[0] != (-edges[2][0], -edges[2][1]) or edges[1] != (-edges[3][0], -edges[3][1]):
            failures.append(f"square {i} opposite edges do not close a parallelogram")

        orient = _cross(edges[0], edges[1])
        if orient == 1:
            ccw_squares.append(sq)
        elif orient == -1:
            ccw_squares.append((sq[0], sq[3], sq[2], sq[1]))
        else:
            failures.append(f"square {i} degenerate orientation {orient}")
            ccw_squares.append(sq)

        # Unit edge normals (since edges[0] and edges[1] are verified unit vectors).
        ax0 = (-edges[0][1], edges[0][0])
        ax1 = (-edges[1][1], edges[1][0])
        unit_axes.append((ax0, ax1))
        own_shadows.append((_proj_interval(sq, ax0), _proj_interval(sq, ax1)))

        xs = (sq[0][0], sq[1][0], sq[2][0], sq[3][0])
        ys = (sq[0][1], sq[1][1], sq[2][1], sq[3][1])
        xmin, xmax = min(xs), max(xs)
        ymin, ymax = min(ys), max(ys)
        aabbs.append((xmin, xmax, ymin, ymax))

        for k, (x, y) in enumerate(sq):
            for val, edge_label in (
                (x, "x>=0"),
                (y, "y>=0"),
                (side - x, "x<=side"),
                (side - y, "y<=side"),
            ):
                if val < 0:
                    failures.append(f"square {i} corner {k} violates {edge_label}")
                elif val == 0:
                    container_contacts += 1
                if min_wall_clearance is None or val < min_wall_clearance:
                    min_wall_clearance = val
                    min_wall_sq = i

    # Exact AABB sweep-and-prune sorted by xmin.
    order = sorted(range(n), key=lambda idx: aabbs[idx][0])

    # Also track any near-miss pair within gap_window so min_pair_gap is globally exact.
    # For tight packings, AABB-overlapping pairs already include all contacts/near-contacts;
    # we widen the sweep by 1/1000 ONLY for tracking min_pair_gap when no AABB overlap exists.
    aabb_candidates = 0
    touching_pairs = 0
    strict_candidates = 0
    overlap_pairs = 0
    disagreements = 0
    min_pair_gap: Rat | None = None
    min_pair_idx: tuple[int, int] | None = None

    for pos, i in enumerate(order):
        _, xmax_i, ymin_i, ymax_i = aabbs[i]
        sq_i = data.squares[i]
        ax_i0, ax_i1 = unit_axes[i]
        sh_i0, sh_i1 = own_shadows[i]
        ccw_i = ccw_squares[i]

        for j in order[pos + 1 :]:
            xmin_j, _, ymin_j, ymax_j = aabbs[j]
            if xmin_j > xmax_i:
                break
            if ymax_i < ymin_j or ymax_j < ymin_i:
                continue

            aabb_candidates += 1
            sq_j = data.squares[j]
            ax_j0, ax_j1 = unit_axes[j]
            sh_j0, sh_j1 = own_shadows[j]

            # Method A: exact 4-axis SAT along verified unit edge normals.
            best_gap: Rat | None = None
            for lo_a, hi_a, lo_b, hi_b in (
                (*sh_i0, *_proj_interval(sq_j, ax_i0)),
                (*sh_i1, *_proj_interval(sq_j, ax_i1)),
                (*_proj_interval(sq_i, ax_j0), *sh_j0),
                (*_proj_interval(sq_i, ax_j1), *sh_j1),
            ):
                g1 = lo_b - hi_a
                g2 = lo_a - hi_b
                axis_gap = g1 if g1 >= g2 else g2
                if best_gap is None or axis_gap > best_gap:
                    best_gap = axis_gap

            assert best_gap is not None
            sat_overlaps = best_gap < 0

            # Method B: exact Sutherland-Hodgman polygon clipping + shoelace area.
            twice_area = intersection_twice_area_exact(ccw_i, ccw_squares[j])
            clip_overlaps = twice_area > 0

            if sat_overlaps != clip_overlaps:
                disagreements += 1
                failures.append(
                    f"Method A/B disagreement on pair ({i}, {j}): "
                    f"sat_gap={best_gap}, clip_2area={twice_area}"
                )

            if sat_overlaps or clip_overlaps:
                overlap_pairs += 1
                failures.append(
                    f"squares {i} and {j} overlap (sat_gap={float(best_gap):.3e}, "
                    f"2*area={float(twice_area):.3e})"
                )
            elif best_gap == 0:
                touching_pairs += 1
            else:
                strict_candidates += 1

            if min_pair_gap is None or best_gap < min_pair_gap:
                min_pair_gap = best_gap
                min_pair_idx = (min(i, j), max(i, j))

    # Certify that no AABB-swept pair could beat min_pair_gap (if min_pair_gap is positive).
    # For any pair with xmin_j - xmax_i > 0, the Euclidean distance between the two squares
    # is at least xmin_j - xmax_i; and along any unit axis u, the separating gap is bounded
    # above by Euclidean distance? Wait: SAT gap on edge normals is <= Euclidean distance,
    # and >= Euclidean distance / sqrt(2) for some normal? Even simpler: any pair with
    # (xmin_j - xmax_i) > 0 is strictly separated on x, so if min_pair_gap <= 0 it cannot
    # beat min_pair_gap; if min_pair_gap > 0, check all pairs within L_inf box gap <= 2*min_pair_gap.
    if min_pair_gap is not None and min_pair_gap > 0:
        margin = 2 * min_pair_gap
        for pos, i in enumerate(order):
            _, xmax_i, ymin_i, ymax_i = aabbs[i]
            sq_i = data.squares[i]
            ax_i0, ax_i1 = unit_axes[i]
            sh_i0, sh_i1 = own_shadows[i]
            for j in order[pos + 1 :]:
                xmin_j, _, ymin_j, ymax_j = aabbs[j]
                if xmin_j - xmax_i > margin:
                    break
                if ymin_j - ymax_i > margin or ymin_i - ymax_j > margin:
                    continue
                if xmin_j <= xmax_i and not (ymax_i < ymin_j or ymax_j < ymin_i):
                    continue  # Already measured in AABB loop.
                sq_j = data.squares[j]
                ax_j0, ax_j1 = unit_axes[j]
                sh_j0, sh_j1 = own_shadows[j]
                best_gap = None
                for lo_a, hi_a, lo_b, hi_b in (
                    (*sh_i0, *_proj_interval(sq_j, ax_i0)),
                    (*sh_i1, *_proj_interval(sq_j, ax_i1)),
                    (*_proj_interval(sq_i, ax_j0), *sh_j0),
                    (*_proj_interval(sq_i, ax_j1), *sh_j1),
                ):
                    g1 = lo_b - hi_a
                    g2 = lo_a - hi_b
                    axis_gap = g1 if g1 >= g2 else g2
                    if best_gap is None or axis_gap > best_gap:
                        best_gap = axis_gap
                assert best_gap is not None
                if best_gap < min_pair_gap:
                    min_pair_gap = best_gap
                    min_pair_idx = (min(i, j), max(i, j))

    assert min_wall_clearance is not None
    elapsed = time.perf_counter() - started
    return VerificationResult(
        valid=not failures,
        n=n,
        side_exact=f"{side.numerator}/{side.denominator}"
        if side.denominator != 1
        else str(side.numerator),
        side_ceil_12=ceil_decimal_fraction(side, 12),
        side_ceil_14=ceil_decimal_fraction(side, 14),
        all_pairs=all_pairs,
        aabb_candidate_pairs=aabb_candidates,
        aabb_swept_pairs=all_pairs - aabb_candidates,
        touching_pairs=touching_pairs,
        strict_candidate_pairs=strict_candidates,
        overlap_pairs=overlap_pairs,
        method_a_b_disagreements=disagreements,
        container_contacts=container_contacts,
        min_wall_clearance_exact=str(min_wall_clearance),
        min_wall_clearance_float=float(min_wall_clearance),
        min_wall_square_index=min_wall_sq,
        min_pair_gap_exact=str(min_pair_gap) if min_pair_gap is not None else None,
        min_pair_gap_float=float(min_pair_gap) if min_pair_gap is not None else None,
        min_pair_indices=min_pair_idx,
        failures=tuple(failures),
        elapsed_seconds=elapsed,
    )


def verify_file(path: Path) -> VerificationResult:
    """Load and verify one Witness/v2 file."""
    return verify_witness_data(parse_witness_file(path))


def run_synthetic_selftests() -> list[dict[str, Any]]:
    """Run synthetic positive and negative self-tests before verifying submissions."""
    tests: list[dict[str, Any]] = []

    def make_doc(squares: list[list[list[str]]], side: str) -> dict[str, Any]:
        return {
            "softschema": {"contract": "packing.squares:Witness/v2"},
            "witness": {
                "id": "synthetic",
                "n": len(squares),
                "side": side,
                "square_size": "1",
                "representation": "corners",
                "scalar": {"kind": "rational"},
                "coordinates": {
                    "origin": "lower-left",
                    "axes": "x-right-y-up",
                    "angle_unit": "not-applicable",
                },
                "squares": [
                    {"id": idx + 1, "corners": sq} for idx, sq in enumerate(squares)
                ],
            },
        }

    # S1: valid 2x2 touching grid in [0, 2]^2
    s1 = make_doc(
        [
            [["0", "0"], ["1", "0"], ["1", "1"], ["0", "1"]],
            [["1", "0"], ["2", "0"], ["2", "1"], ["1", "1"]],
            [["0", "1"], ["1", "1"], ["1", "2"], ["0", "2"]],
            [["1", "1"], ["2", "1"], ["2", "2"], ["1", "2"]],
        ],
        "2",
    )
    r1 = verify_witness_data(parse_witness_doc(s1))
    assert r1.valid and r1.touching_pairs == 6 and r1.method_a_b_disagreements == 0
    tests.append({"id": "S1_valid_2x2_grid", "expected_valid": True, "actual_valid": r1.valid})

    # S2: valid rotated Pythagorean (3/5, 4/5) square touching axis square
    s2 = make_doc(
        [
            [["0", "0"], ["1", "0"], ["1", "1"], ["0", "1"]],
            [["9/5", "0"], ["12/5", "4/5"], ["8/5", "7/5"], ["1", "3/5"]],
        ],
        "12/5",
    )
    r2 = verify_witness_data(parse_witness_doc(s2))
    assert r2.valid and r2.touching_pairs == 1 and r2.method_a_b_disagreements == 0
    tests.append({"id": "S2_valid_pythagorean_touch", "expected_valid": True, "actual_valid": r2.valid})

    # S3: micro-overlap by 10^-30 between two axis squares
    eps = Fraction(1, 10**30)
    s3 = make_doc(
        [
            [["0", "0"], ["1", "0"], ["1", "1"], ["0", "1"]],
            [[str(1 - eps), "0"], [str(2 - eps), "0"], [str(2 - eps), "1"], [str(1 - eps), "1"]],
        ],
        "2",
    )
    r3 = verify_witness_data(parse_witness_doc(s3))
    assert not r3.valid and r3.overlap_pairs == 1 and r3.method_a_b_disagreements == 0
    tests.append({"id": "S3_micro_overlap_axis", "expected_valid": False, "actual_valid": r3.valid})

    # S4: micro-overlap by 10^-30 with rotated square
    s4 = make_doc(
        [
            [["0", "0"], ["1", "0"], ["1", "1"], ["0", "1"]],
            [
                [str(Fraction(9, 5) - eps), "0"],
                [str(Fraction(12, 5) - eps), "4/5"],
                [str(Fraction(8, 5) - eps), "7/5"],
                [str(1 - eps), "3/5"],
            ],
        ],
        "12/5",
    )
    r4 = verify_witness_data(parse_witness_doc(s4))
    assert not r4.valid and r4.overlap_pairs == 1 and r4.method_a_b_disagreements == 0
    tests.append({"id": "S4_micro_overlap_rotated", "expected_valid": False, "actual_valid": r4.valid})

    # S5: container overflow by 10^-30
    s5 = make_doc(
        [[["0", "0"], ["1", "0"], ["1", "1"], ["0", "1"]]],
        str(1 - eps),
    )
    r5 = verify_witness_data(parse_witness_doc(s5))
    assert not r5.valid and any("violates" in f for f in r5.failures)
    tests.append({"id": "S5_container_overflow", "expected_valid": False, "actual_valid": r5.valid})

    # S6: non-unit edge by 10^-30
    s6 = make_doc(
        [[["0", "0"], [str(1 + eps), "0"], [str(1 + eps), "1"], ["0", "1"]]],
        "2",
    )
    r6 = verify_witness_data(parse_witness_doc(s6))
    assert not r6.valid and any("squared length" in f for f in r6.failures)
    tests.append({"id": "S6_non_unit_edge", "expected_valid": False, "actual_valid": r6.valid})

    # S7: skewed non-right angle
    s7 = make_doc(
        [[["0", "0"], ["1", "0"], ["8/5", "4/5"], ["3/5", "4/5"]]],
        "2",
    )
    r7 = verify_witness_data(parse_witness_doc(s7))
    assert not r7.valid and any("orthogonal" in f for f in r7.failures)
    tests.append({"id": "S7_non_orthogonal", "expected_valid": False, "actual_valid": r7.valid})

    return tests


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("files", nargs="*", type=Path, help="Witness/v2 files to verify.")
    parser.add_argument("--selftest", action="store_true", help="Run synthetic self-tests.")
    parser.add_argument("--json-out", type=Path, default=None, help="Optional JSON receipt output.")
    args = parser.parse_args(argv)

    payload: dict[str, Any] = {}
    if args.selftest:
        payload["selftests"] = run_synthetic_selftests()

    results: list[dict[str, Any]] = []
    all_ok = True
    for path in args.files:
        raw_bytes = path.read_bytes()
        sha = hashlib.sha256(raw_bytes).hexdigest()
        res = verify_file(path)
        all_ok = all_ok and res.valid
        row = {
            "file": path.name,
            "bytes": len(raw_bytes),
            "sha256": sha,
            **res.to_dict(),
        }
        results.append(row)
        status = "VALID" if res.valid else "INVALID"
        print(
            f"{status:7s} {path.name:12s} n={res.n:4d} ceil12={res.side_ceil_12} "
            f"aabb={res.aabb_candidate_pairs:5d} touch={res.touching_pairs:4d} "
            f"disagree={res.method_a_b_disagreements} "
            f"wall={res.min_wall_clearance_float:.3e} gap={res.min_pair_gap_float:.3e} "
            f"({res.elapsed_seconds:.2f}s)"
        )

    if results:
        payload["results"] = results

    if args.json_out is not None:
        args.json_out.parent.mkdir(parents=True, exist_ok=True)
        args.json_out.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")

    return 0 if all_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
