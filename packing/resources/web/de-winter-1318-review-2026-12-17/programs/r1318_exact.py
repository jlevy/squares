#!/usr/bin/env python3
"""Clean-room exact verifier for the review of issue 1318 (Route 2).

Written by lane-r1318 after the folder's READMEs and data files were read and before any
program of the source was opened. It imports the Python standard library only: nothing
of sqpack, devtools, the earlier review packets or the source. Every decision is made in
`int` and `fractions.Fraction`; no float takes part in any comparison.

Two input formats, both as the folder's READMEs state them:

  pin       text. Line 1 is `n H D`; the container is [0, H/D]^2. Each further row
            `x y t` is a unit square with centre (x/D, y/D) and edge direction
            u = ((D^2 - t^2)/(D^2 + t^2), 2Dt/(D^2 + t^2)), which has u.u = 1 identically.
  witness   a Witness/v2 document with `representation: corners` and rational strings,
            written as JSON (the folder's files are JSON-compatible YAML, so the json
            module reads them and no YAML parser is shared with Route 1).

A third entry point, `from_center_basis`, takes an already parsed mapping in the
`center-basis` representation; the driver uses it for this repository's standing files.

What is decided, per packing:

  H1  the stated count equals the number of squares, and ids run 1..n
  H2  every square is a unit square: with corners p0..p3 and e0 = p1 - p0, e1 = p2 - p1,
      e0.e0 = 1, e1.e1 = 1, e0.e1 = 0, p3 - p2 = -e0, p0 - p3 = -e1
  H3  every corner lies in the closed square [0, S]^2
  H4  every unordered pair has disjoint interiors. With d2 the squared distance of the
      two centres:
        d2 at least 2   decided by the filter: each square lies in the closed disc of
                        radius sqrt(2)/2 about its centre, so the interiors are disjoint.
                        For 2 at most d2 below 8 the gap is still measured by Method A,
                        which must agree; at d2 at least 8 the gap on one of the first
                        square's axes is at least 2 - 1/2 - sqrt(2)/2, above 3/4.
        d2 below 2      Method A, the separating-axis test on the four edge directions:
                        the pair's best gap is the largest, over those four unit axes, of
                        the distance between the two shadows; interiors are disjoint
                        exactly when it is not negative.
      Method B decides again every pair with d2 below 8 whose closed bounding boxes
      meet: the first square is clipped by the four half-planes of the second
      (Sutherland-Hodgman) and twice the area of the result is computed; the interiors
      meet exactly when it is positive. A disagreement between A and B, or between A and
      the filter, is reported and makes the packing invalid here.

    python3 -I r1318_exact.py --selftest [--json-out FILE]
    python3 -I r1318_exact.py --pin FILE | --witness FILE [--json-out FILE]
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import time
from fractions import Fraction
from math import lcm
from pathlib import Path
from typing import Any

F = Fraction
Point = tuple[F, F]
Quad = tuple[Point, Point, Point, Point]

INTEGER = re.compile(r"-?(0|[1-9][0-9]*)")
RATIONAL = re.compile(r"-?(0|[1-9][0-9]*)(/[1-9][0-9]*)?")
HALF = F(1, 2)


class Refused(Exception):  # noqa: N818
    """The input is not a packing this program can read."""


def rational(value: object) -> F:
    """A rational from a string `p` or `p/q` of decimal digits. Nothing else is read."""
    if not isinstance(value, str) or not RATIONAL.fullmatch(value):
        message = f"not a rational string: {value!r:.60}"
        raise Refused(message)
    return F(value)


def integer(token: str) -> int:
    if not INTEGER.fullmatch(token):
        message = f"not an integer token: {token!r:.60}"
        raise Refused(message)
    return int(token)


def sub(p: Point, q: Point) -> Point:
    return (p[0] - q[0], p[1] - q[1])


def dot(p: Point, q: Point) -> F:
    return p[0] * q[0] + p[1] * q[1]


def cross(p: Point, q: Point) -> F:
    return p[0] * q[1] - p[1] * q[0]


def quad_from_pose(centre: Point, u: Point) -> Quad:
    """The square with this centre and edge direction u, counter-clockwise."""
    hx, hy = u[0] * HALF, u[1] * HALF
    kx, ky = -hy, hx
    cx, cy = centre
    return (
        (cx - hx - kx, cy - hy - ky),
        (cx + hx - kx, cy + hy - ky),
        (cx + hx + kx, cy + hy + ky),
        (cx - hx + kx, cy - hy + ky),
    )


class Packing:
    """A stated count, a side, the squares as four corners each, and what was read."""

    def __init__(
        self, stated_n: int, side: F, quads: list[Quad], notes: dict[str, Any]
    ) -> None:
        self.stated_n = stated_n
        self.side = side
        self.quads = quads
        self.notes = notes
        self.problems: list[str] = []


def parse_pin(text: str) -> Packing:
    rows = [line.split() for line in text.splitlines() if line.strip()]
    if not rows or len(rows[0]) != 3:
        message = "pin header is not `n H D`"
        raise Refused(message)
    n, h, d = (integer(token) for token in rows[0])
    if d <= 0:
        message = "pin denominator is not positive"
        raise Refused(message)
    quads: list[Quad] = []
    zero_t = 0
    d2 = d * d
    largest_t = 0
    for index, row in enumerate(rows[1:]):
        if len(row) != 3:
            message = f"pin row {index} is not `x y t`"
            raise Refused(message)
        x, y, t = (integer(token) for token in row)
        t2 = t * t
        u = (F(d2 - t2, d2 + t2), F(2 * d * t, d2 + t2))
        quads.append(quad_from_pose((F(x, d), F(y, d)), u))
        zero_t += t == 0
        largest_t = max(largest_t, abs(t))
    notes = {
        "format": "pin",
        "common_denominator": str(d),
        "side_numerator": str(h),
        "rows": len(quads),
        "rows_with_t_zero": zero_t,
        "largest_abs_t_over_d": str(F(largest_t, d)),
    }
    return Packing(n, F(h, d), quads, notes)


def _witness_body(document: object) -> dict[str, Any]:
    if not isinstance(document, dict):
        message = "witness document is not a mapping"
        raise Refused(message)
    inner = document.get("witness", document)
    if not isinstance(inner, dict):
        message = "witness envelope is not a mapping"
        raise Refused(message)
    if inner.get("square_size") != "1":
        message = f"square_size is {inner.get('square_size')!r}, not '1'"
        raise Refused(message)
    if (inner.get("scalar") or {}).get("kind") != "rational":
        message = "scalar kind is not rational"
        raise Refused(message)
    coordinates = inner.get("coordinates") or {}
    if coordinates.get("origin") != "lower-left" or coordinates.get("axes") != "x-right-y-up":
        message = "coordinates are not lower-left, x-right-y-up"
        raise Refused(message)
    if not isinstance(inner.get("n"), int) or isinstance(inner.get("n"), bool):
        message = "n is not an integer"
        raise Refused(message)
    if not isinstance(inner.get("squares"), list):
        message = "squares is not a list"
        raise Refused(message)
    return inner


def _ids_in_order(squares: list[Any]) -> bool:
    return all(isinstance(s, dict) and s.get("id") == k for k, s in enumerate(squares, start=1))


def parse_witness_corners(document: object) -> Packing:
    inner = _witness_body(document)
    if inner.get("representation") != "corners":
        message = "representation is not corners"
        raise Refused(message)
    quads: list[Quad] = []
    for index, square in enumerate(inner["squares"]):
        corners = square.get("corners") if isinstance(square, dict) else None
        if not isinstance(corners, list) or len(corners) != 4:
            message = f"square {index} does not have four corners"
            raise Refused(message)
        points: list[Point] = []
        for corner in corners:
            if not isinstance(corner, list) or len(corner) != 2:
                message = f"square {index} has a corner that is not a pair"
                raise Refused(message)
            points.append((rational(corner[0]), rational(corner[1])))
        quads.append((points[0], points[1], points[2], points[3]))
    packing = Packing(inner["n"], rational(inner["side"]), quads, {"format": "witness-corners"})
    if not _ids_in_order(inner["squares"]):
        packing.problems.append("ids do not run 1..n in file order")
    return packing


def from_center_basis(document: object) -> Packing:
    inner = _witness_body(document)
    if inner.get("representation") != "center-basis":
        message = "representation is not center-basis"
        raise Refused(message)
    quads: list[Quad] = []
    for index, square in enumerate(inner["squares"]):
        centre = square.get("center") if isinstance(square, dict) else None
        basis = square.get("basis") if isinstance(square, dict) else None
        if not isinstance(centre, list) or not isinstance(basis, list):
            message = f"square {index} has no centre or basis"
            raise Refused(message)
        if len(centre) != 2 or len(basis) != 2:
            message = f"square {index} has a centre or basis that is not a pair"
            raise Refused(message)
        u = (rational(basis[0]), rational(basis[1]))
        quads.append(quad_from_pose((rational(centre[0]), rational(centre[1])), u))
    packing = Packing(
        inner["n"], rational(inner["side"]), quads, {"format": "witness-center-basis"}
    )
    if not _ids_in_order(inner["squares"]):
        packing.problems.append("ids do not run 1..n in file order")
    return packing


def parse_witness_json(text: str) -> Packing:
    try:
        document = json.loads(text)
    except json.JSONDecodeError as error:
        message = f"witness is not JSON: {error}"
        raise Refused(message) from error
    return parse_witness_corners(document)


def unit_square_problem(quad: Quad) -> str | None:
    p0, p1, p2, p3 = quad
    e0, e1, e2, e3 = sub(p1, p0), sub(p2, p1), sub(p3, p2), sub(p0, p3)
    if dot(e0, e0) != 1 or dot(e1, e1) != 1:
        return "an edge is not of unit length"
    if dot(e0, e1) != 0:
        return "two edges are not perpendicular"
    if e2 != (-e0[0], -e0[1]) or e3 != (-e1[0], -e1[1]):
        return "the four corners do not close a parallelogram"
    return None


def counter_clockwise(quad: Quad) -> Quad:
    p0, p1, p2, p3 = quad
    if cross(sub(p1, p0), sub(p2, p1)) < 0:
        return (p0, p3, p2, p1)
    return quad


def shadow(quad: Quad, axis: Point) -> tuple[F, F]:
    values = [dot(point, axis) for point in quad]
    return min(values), max(values)


def best_gap(a: Quad, b: Quad, axes_a: tuple[Point, Point], axes_b: tuple[Point, Point]) -> F:
    """Method A: the largest distance between the two shadows over the four unit axes."""
    best: F | None = None
    for axis in (*axes_a, *axes_b):
        alo, ahi = shadow(a, axis)
        blo, bhi = shadow(b, axis)
        gap = max(blo - ahi, alo - bhi)
        if best is None or gap > best:
            best = gap
    assert best is not None
    return best


def twice_clipped_area(subject: Quad, clip: Quad) -> F:
    """Method B: twice the area of the intersection of two counter-clockwise squares."""
    polygon: list[Point] = list(subject)
    for k in range(4):
        a, b = clip[k], clip[(k + 1) % 4]
        edge = sub(b, a)
        kept: list[Point] = []
        for index, end in enumerate(polygon):
            start = polygon[index - 1]
            side_start, side_end = cross(edge, sub(start, a)), cross(edge, sub(end, a))
            if (side_start < 0) != (side_end < 0):
                ratio = side_start / (side_start - side_end)
                kept.append(
                    (
                        start[0] + ratio * (end[0] - start[0]),
                        start[1] + ratio * (end[1] - start[1]),
                    )
                )
            if side_end >= 0:
                kept.append(end)
        polygon = kept
        if len(polygon) < 3:
            return F(0)
    return sum((cross(polygon[index - 1], point) for index, point in enumerate(polygon)), F(0))


def boxes_meet(a: Quad, b: Quad) -> bool:
    for k in (0, 1):
        alo, ahi = min(p[k] for p in a), max(p[k] for p in a)
        blo, bhi = min(p[k] for p in b), max(p[k] for p in b)
        if ahi < blo or bhi < alo:
            return False
    return True


def decimal_text(value: F, places: int) -> str:
    """The value truncated toward zero at `places` decimals, as text."""
    sign = "-" if value < 0 else ""
    scaled = abs(value.numerator) * 10**places // value.denominator
    whole, fraction = divmod(scaled, 10**places)
    return f"{sign}{whole}.{fraction:0{places}d}"


def ceil_at(value: F, places: int) -> F:
    return F(-((-value.numerator * 10**places) // value.denominator), 10**places)


def decide(packing: Packing) -> dict[str, Any]:
    started = time.perf_counter()
    problems = list(packing.problems)
    side = packing.side
    n = len(packing.quads)
    if packing.stated_n != n:
        problems.append(f"stated count {packing.stated_n} is not the {n} squares present")
    if side <= 0:
        problems.append("side is not positive")

    quads: list[Quad] = []
    not_unit = 0
    for index, quad in enumerate(packing.quads):
        problem = unit_square_problem(quad)
        if problem is not None:
            not_unit += 1
            if not_unit <= 4:
                problems.append(f"square {index}: {problem}")
        quads.append(counter_clockwise(quad))

    least_wall: F | None = None
    wall_contacts = 0
    corners_outside = 0
    for index, quad in enumerate(quads):
        for x, y in quad:
            for clearance in (x, y, side - x, side - y):
                if least_wall is None or clearance < least_wall:
                    least_wall = clearance
                if clearance == 0:
                    wall_contacts += 1
                elif clearance < 0:
                    corners_outside += 1
                    if corners_outside <= 4:
                        problems.append(f"square {index} has a corner outside the container")

    # Centres on one common denominator, so the distance filter is integer arithmetic.
    centres = [((q[0][0] + q[2][0]) * HALF, (q[0][1] + q[2][1]) * HALF) for q in quads]
    common = lcm(*(c.denominator for centre in centres for c in centre)) if centres else 1
    xs = [int(centre[0] * common) for centre in centres]
    ys = [int(centre[1] * common) for centre in centres]
    two, eight = 2 * common * common, 8 * common * common
    axes = [(sub(q[1], q[0]), sub(q[2], q[1])) for q in quads]

    counts = {
        "pairs_total": n * (n - 1) // 2,
        "filter_d2_ge_8": 0,
        "filter_d2_ge_2_gap_measured": 0,
        "axes_d2_lt_2": 0,
        "method_b_clipped": 0,
        "method_b_boxes_apart": 0,
        "touching_pairs": 0,
        "overlapping_pairs": 0,
        "method_ab_disagreements": 0,
        "filter_a_disagreements": 0,
    }
    least_gap: F | None = None
    least_pair: tuple[int, int] | None = None
    overlaps: list[list[int]] = []
    for i in range(n):
        xi, yi, qi, ai = xs[i], ys[i], quads[i], axes[i]
        for j in range(i + 1, n):
            dx, dy = xs[j] - xi, ys[j] - yi
            d2 = dx * dx + dy * dy
            if d2 >= eight:
                counts["filter_d2_ge_8"] += 1
                continue
            qj = quads[j]
            gap = best_gap(qi, qj, ai, axes[j])
            overlap_a = gap < 0
            if d2 >= two:
                counts["filter_d2_ge_2_gap_measured"] += 1
                if overlap_a:
                    counts["filter_a_disagreements"] += 1
            else:
                counts["axes_d2_lt_2"] += 1
            if boxes_meet(qi, qj):
                counts["method_b_clipped"] += 1
                overlap_b = twice_clipped_area(qi, qj) > 0
            else:
                counts["method_b_boxes_apart"] += 1
                overlap_b = False
            if overlap_a != overlap_b:
                counts["method_ab_disagreements"] += 1
            if overlap_a or overlap_b:
                counts["overlapping_pairs"] += 1
                if len(overlaps) < 6:
                    overlaps.append([i, j])
            elif gap == 0:
                counts["touching_pairs"] += 1
            if least_gap is None or gap < least_gap:
                least_gap, least_pair = gap, (i, j)

    decided = (
        counts["filter_d2_ge_8"]
        + counts["filter_d2_ge_2_gap_measured"]
        + counts["axes_d2_lt_2"]
    )
    if decided != counts["pairs_total"]:
        problems.append("not every pair was decided")
    if counts["overlapping_pairs"]:
        problems.append(f"{counts['overlapping_pairs']} overlapping pairs, first {overlaps}")
    if counts["method_ab_disagreements"] or counts["filter_a_disagreements"]:
        problems.append("the pair predicates disagree")
    # The least gap over measured pairs is the least over all pairs when it is below 3/4.
    gap_is_global = least_gap is not None and least_gap < F(3, 4)
    return {
        "valid": not problems,
        "problems": problems,
        "n": n,
        "stated_n": packing.stated_n,
        "side": str(side),
        "side_decimal_40": decimal_text(side, 40) if side > 0 else None,
        "side_ceil12": decimal_text(ceil_at(side, 12), 12) if side > 0 else None,
        "squares_not_unit": not_unit,
        "corner_coordinates_outside": corners_outside,
        "wall_contacts": wall_contacts,
        "least_wall_clearance": None if least_wall is None else str(least_wall),
        "least_pair_gap": None if least_gap is None else str(least_gap),
        "least_pair_gap_is_global": gap_is_global,
        "least_pair": None if least_pair is None else list(least_pair),
        **counts,
        "centre_common_denominator_digits": len(str(common)),
        "notes": packing.notes,
        "seconds": round(time.perf_counter() - started, 2),
    }


# --- synthetic self-tests, K0a to K0i of controls-plan.json -------------------------------

TINY = F(1, 10**40)


def _corners_document(side: F, quads: list[Quad], stated: int | None = None) -> str:
    squares = [
        {"id": k, "corners": [[str(x), str(y)] for x, y in quad]}
        for k, quad in enumerate(quads, start=1)
    ]
    return json.dumps(
        {
            "witness": {
                "n": len(quads) if stated is None else stated,
                "side": str(side),
                "square_size": "1",
                "representation": "corners",
                "scalar": {"kind": "rational"},
                "coordinates": {"origin": "lower-left", "axes": "x-right-y-up"},
                "squares": squares,
            }
        }
    )


def _axis(cx: F | int, cy: F | int) -> Quad:
    return quad_from_pose((F(cx), F(cy)), (F(1), F(0)))


def _tilted(lowest: Point) -> Quad:
    """A square with edge direction (3/5, 4/5) whose lowest corner is the given point."""
    quad = quad_from_pose((F(0), F(0)), (F(3, 5), F(4, 5)))
    low = min(quad, key=lambda p: p[1])
    return tuple((x - low[0] + lowest[0], y - low[1] + lowest[1]) for x, y in quad)  # type: ignore[return-value]


def selftests() -> list[dict[str, Any]]:
    half = F(1, 2)
    results: list[dict[str, Any]] = []

    def record(name: str, outcome: dict[str, Any], *, valid: bool, extra: bool = True) -> None:
        ok = outcome["valid"] == valid and extra
        results.append(
            {
                "id": name,
                "expected": "accepted" if valid else "refused",
                "valid": outcome["valid"],
                "problems": outcome["problems"][:2],
                "passed": ok,
                "method_ab_disagreements": outcome.get("method_ab_disagreements"),
                "overlapping_pairs": outcome.get("overlapping_pairs"),
                "touching_pairs": outcome.get("touching_pairs"),
                "filter_d2_ge_2_gap_measured": outcome.get("filter_d2_ge_2_gap_measured"),
                "least_pair_gap": outcome.get("least_pair_gap"),
                "least_wall_clearance": outcome.get("least_wall_clearance"),
            }
        )

    def run(text: str) -> dict[str, Any]:
        try:
            return decide(parse_witness_json(text))
        except Refused as error:
            return {"valid": False, "problems": [f"refused at load: {error}"]}

    grid = [
        _axis(half, half),
        _axis(half + 1, half),
        _axis(half, half + 1),
        _axis(half + 1, half + 1),
    ]
    out = run(_corners_document(F(2), grid))
    record(
        "K0a_grid",
        out,
        valid=True,
        extra=out.get("touching_pairs") == 6 and out.get("wall_contacts") == 16,
    )

    # The same grid through the pin reader: D = 2, centres 1/2 and 3/2, t = 0.
    out = decide(parse_pin("4 4 2\n1 1 0\n3 1 0\n1 3 0\n3 3 0\n"))
    record(
        "K0a_grid_pin",
        out,
        valid=True,
        extra=out.get("touching_pairs") == 6 and out["side"] == "2",
    )

    # A pin row with t/D = 1/2 has edge direction (3/5, 4/5); compare with the corner form.
    pin = parse_pin("1 6 2\n3 3 1\n")
    same = set(pin.quads[0]) == set(quad_from_pose((F(3, 2), F(3, 2)), (F(3, 5), F(4, 5))))
    out = decide(pin)
    record("K0b_pin_rotation_datum", out, valid=True, extra=same)

    base = _axis(F(2), half)
    touch = _tilted((F(2), F(1)))
    out = run(_corners_document(F(4), [base, touch]))
    record(
        "K0b_rotated_touch",
        out,
        valid=True,
        extra=out.get("least_pair_gap") == "0" and out.get("touching_pairs") == 1,
    )

    out = run(_corners_document(F(4), [base, _axis(F(3) - TINY, half)]))
    record(
        "K0c_tiny_overlap",
        out,
        valid=False,
        extra=out.get("overlapping_pairs") == 1 and out.get("method_ab_disagreements") == 0,
    )

    out = run(_corners_document(F(4), [base, _tilted((F(2), 1 - TINY))]))
    record(
        "K0d_rotated_overlap",
        out,
        valid=False,
        extra=out.get("overlapping_pairs") == 1
        and out.get("method_ab_disagreements") == 0
        and out.get("corner_coordinates_outside") == 0
        and out.get("least_pair_gap") == str(-TINY),
    )

    out = run(_corners_document(F(2), [_axis(half, half), _axis(half + 1 + TINY, half)]))
    record("K0e_outside", out, valid=False, extra=out.get("corner_coordinates_outside") == 2)

    p0, p1, p2, p3 = base
    stretched: Quad = (p0, (p1[0] + TINY, p1[1]), (p2[0] + TINY, p2[1]), p3)
    out = run(_corners_document(F(4), [stretched]))
    record("K0f_not_unit", out, valid=False, extra=out.get("squares_not_unit") == 1)

    lean = (F(3, 5), F(4, 5))
    rhombus: Quad = (
        p0,
        p1,
        (p1[0] + lean[0], p1[1] + lean[1]),
        (p0[0] + lean[0], p0[1] + lean[1]),
    )
    out = run(_corners_document(F(4), [rhombus]))
    record(
        "K0f_rhombus",
        out,
        valid=False,
        extra=out.get("squares_not_unit") == 1 and "perpendicular" in out["problems"][0],
    )

    out = run(_corners_document(F(2), grid, stated=5))
    record("K0g_count", out, valid=False)

    out = run(_corners_document(F(4), [base, base]))
    record(
        "K0h_identical",
        out,
        valid=False,
        extra=out.get("overlapping_pairs") == 1 and out.get("method_ab_disagreements") == 0,
    )

    out = run(_corners_document(F(2), [_axis(half, half), _axis(half + 1, half + 1)]))
    record(
        "K0i_far_filter",
        out,
        valid=True,
        extra=out.get("filter_d2_ge_2_gap_measured") == 1 and out.get("axes_d2_lt_2") == 0,
    )

    out = run(_corners_document(F(2), grid).replace('"side": "2"', '"side": "2.0"'))
    record("K0j_decimal_refused", out, valid=False)
    return results


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--selftest", action="store_true")
    parser.add_argument("--pin", type=Path)
    parser.add_argument("--witness", type=Path)
    parser.add_argument("--json-out", type=Path)
    args = parser.parse_args()
    if args.selftest:
        results = selftests()
        passed = sum(r["passed"] for r in results)
        payload: dict[str, Any] = {
            "program": "r1318_exact.py",
            "python": sys.version.split()[0],
            "selftests": results,
            "passed": passed,
            "total": len(results),
            "all_passed": passed == len(results),
        }
        ok = passed == len(results)
    else:
        if (args.pin is None) == (args.witness is None):
            parser.error("give exactly one of --pin and --witness")
        try:
            if args.pin is not None:
                packing = parse_pin(args.pin.read_text(encoding="ascii"))
            else:
                packing = parse_witness_json(args.witness.read_text(encoding="utf-8"))
            payload = decide(packing)
        except Refused as error:
            payload = {"valid": False, "problems": [f"refused at load: {error}"]}
        ok = bool(payload["valid"])
    text = json.dumps(payload, indent=1) + "\n"
    if args.json_out:
        args.json_out.write_text(text, encoding="utf-8")
        sys.stdout.write(f"valid={ok} wrote {args.json_out}\n")
    else:
        sys.stdout.write(text)
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
