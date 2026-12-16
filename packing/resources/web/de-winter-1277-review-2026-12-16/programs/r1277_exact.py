#!/usr/bin/env python3
"""Exact rational decision of a Witness/v2 packing of unit squares (review lane r1277).

Written from the Witness/v2 schema alone, before the files of issue 1277 or any program
of their source was cloned or read. It imports nothing of ``sqpack``, of the earlier
review packets, or of the source; PyYAML parses the text and every number afterwards is
a ``fractions.Fraction``.

A file proves ``s(n) <= S`` when all of these hold, and each is decided exactly:

- H1: it states ``n`` squares and holds exactly ``n`` records, rational scalars, unit
  ``square_size``;
- H2: every record is a unit square, either a centre with a basis ``(a, b)``,
  ``a^2 + b^2 = 1``, or four corners that form a parallelogram with perpendicular edges
  of squared length 1;
- H3: every corner lies in the closed box ``[0, S]^2``;
- H4: every two squares have disjoint interiors.

H4 is decided twice from the corners. Method A projects both squares on the four edge
directions, which are unit vectors, and takes the largest gap; interiors are disjoint
iff that gap is at least 0 (the separating-axis theorem for two convex polygons, whose
candidate axes are the edge normals). Method B clips one square by the four half-planes
of the other (Sutherland-Hodgman) and takes twice the shoelace area of what is left;
interiors meet iff the area is positive. The two share the corners and nothing else.

Pairs whose centres are 2 or more apart are not projected: each square lies in the disc
of radius ``sqrt(2)/2`` about its centre, so they are at least ``2 - sqrt(2)`` apart and
their best edge-normal gap exceeds ``2/5``. The least gap reported is therefore the
least over all pairs whenever it is below ``2/5``.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
import time
from fractions import Fraction
from pathlib import Path
from typing import Any

import yaml

type Point = tuple[Fraction, Fraction]
type Square = tuple[Point, Point, Point, Point]

HALF = Fraction(1, 2)
_RATIONAL = re.compile(r"-?\d+(?:/[1-9]\d*|\.\d+)?")
CONTRACT = "packing.squares:Witness/v2"


class Refused(ValueError):
    """The file is not a Witness/v2 packing this program can decide."""


def rational(token: object, label: str) -> Fraction:
    """Read an integer, ``p/q`` or finite decimal; anything else is refused."""
    if isinstance(token, bool) or not isinstance(token, (str, int)):
        raise Refused(f"{label}: not a rational literal ({type(token).__name__})")
    text = str(token)
    if not _RATIONAL.fullmatch(text):
        raise Refused(f"{label}: not a rational literal")
    return Fraction(text)


def _point(value: object, label: str) -> Point:
    if not isinstance(value, list) or len(value) != 2:
        raise Refused(f"{label}: not a pair")
    return (rational(value[0], label), rational(value[1], label))


def squares_of(witness: dict[str, Any]) -> tuple[int, Fraction, list[Square], list[str]]:
    """Build the corners of every record; H1 and H2 problems are returned, not raised."""
    problems: list[str] = []
    n = witness.get("n")
    if isinstance(n, bool) or not isinstance(n, int) or n < 1:
        raise Refused("n is not a positive integer")
    side = rational(witness.get("side"), "side")
    if side <= 0:
        raise Refused("side is not positive")
    if rational(witness.get("square_size"), "square_size") != 1:
        raise Refused("square_size is not 1")
    scalar = witness.get("scalar")
    if not isinstance(scalar, dict) or scalar.get("kind") != "rational":
        raise Refused("scalar kind is not rational")
    coordinates = witness.get("coordinates")
    origin = coordinates.get("origin") if isinstance(coordinates, dict) else None
    if origin == "lower-left":
        shift = Fraction(0)
    elif origin == "container-center":
        shift = side / 2
    else:
        raise Refused("coordinate origin is neither lower-left nor container-center")
    representation = witness.get("representation")
    records = witness.get("squares")
    if not isinstance(records, list):
        raise Refused("squares is not a list")
    if len(records) != n:
        problems.append(f"cardinality: n = {n} but {len(records)} records")
    squares: list[Square] = []
    for index, record in enumerate(records):
        if not isinstance(record, dict):
            raise Refused(f"square {index}: not a mapping")
        if representation == "center-basis":
            cx, cy = _point(record.get("center"), f"square {index} center")
            a, b = _point(record.get("basis"), f"square {index} basis")
            if a * a + b * b != 1:
                problems.append(f"square {index}: basis is not a unit vector")
            ux, uy = a / 2, b / 2
            vx, vy = -b / 2, a / 2
            corners = (
                (cx - ux - vx, cy - uy - vy),
                (cx + ux - vx, cy + uy - vy),
                (cx + ux + vx, cy + uy + vy),
                (cx - ux + vx, cy - uy + vy),
            )
        elif representation == "corners":
            raw = record.get("corners")
            if not isinstance(raw, list) or len(raw) != 4:
                raise Refused(f"square {index}: not four corners")
            p = [_point(value, f"square {index} corner") for value in raw]
            corners = (p[0], p[1], p[2], p[3])
        else:
            raise Refused(f"representation {representation!r} is not decided here")
        corners = tuple((x + shift, y + shift) for x, y in corners)  # type: ignore[assignment]
        problem = unit_square_problem(corners)
        if problem is not None:
            problems.append(f"square {index}: {problem}")
        squares.append(corners)
    return n, side, squares, problems


def unit_square_problem(square: Square) -> str | None:
    """H2 from the corners alone, whichever representation stated them."""
    p0, p1, p2, p3 = square
    e0 = (p1[0] - p0[0], p1[1] - p0[1])
    e1 = (p3[0] - p0[0], p3[1] - p0[1])
    if (p0[0] + p2[0], p0[1] + p2[1]) != (p1[0] + p3[0], p1[1] + p3[1]):
        return "corners are not a parallelogram"
    if e0[0] * e0[0] + e0[1] * e0[1] != 1 or e1[0] * e1[0] + e1[1] * e1[1] != 1:
        return "an edge does not have length 1"
    if e0[0] * e1[0] + e0[1] * e1[1] != 0:
        return "edges are not perpendicular"
    return None


def _frame(square: Square) -> tuple[Point, Point, Point]:
    """Centre and the two edge vectors, which are unit once H2 holds."""
    p0, p1, p2, p3 = square
    centre = ((p0[0] + p2[0]) / 2, (p0[1] + p2[1]) / 2)
    return centre, (p1[0] - p0[0], p1[1] - p0[1]), (p3[0] - p0[0], p3[1] - p0[1])


def gap_a(first: Square, second: Square) -> Fraction:
    """Method A: the largest gap between the two squares over the four edge directions."""
    c1, u1, v1 = _frame(first)
    c2, u2, v2 = _frame(second)
    dx, dy = c2[0] - c1[0], c2[1] - c1[1]
    best: Fraction | None = None
    for axis, (ou, ov) in ((u1, (u2, v2)), (v1, (u2, v2)), (u2, (u1, v1)), (v2, (u1, v1))):
        reach = HALF + (abs(ou[0] * axis[0] + ou[1] * axis[1]) + abs(ov[0] * axis[0] + ov[1] * axis[1])) / 2
        gap = abs(dx * axis[0] + dy * axis[1]) - reach
        if best is None or gap > best:
            best = gap
    assert best is not None
    return best


def _ccw(square: Square) -> list[Point]:
    p0, p1, _, p3 = square
    cross = (p1[0] - p0[0]) * (p3[1] - p0[1]) - (p1[1] - p0[1]) * (p3[0] - p0[0])
    return list(square) if cross > 0 else list(reversed(square))


def twice_area_b(first: Square, second: Square) -> Fraction:
    """Method B: twice the area of the intersection of the two closed squares."""
    clip = _ccw(first)
    polygon = _ccw(second)
    for k in range(4):
        a, b = clip[k], clip[(k + 1) % 4]
        ex, ey = b[0] - a[0], b[1] - a[1]

        def inside(point: Point, a: Point = a, ex: Fraction = ex, ey: Fraction = ey) -> Fraction:
            return ex * (point[1] - a[1]) - ey * (point[0] - a[0])

        kept: list[Point] = []
        for m, current in enumerate(polygon):
            previous = polygon[m - 1]
            sc, sp = inside(current), inside(previous)
            if (sc > 0 and sp < 0) or (sc < 0 and sp > 0):
                t = sp / (sp - sc)
                kept.append(
                    (previous[0] + t * (current[0] - previous[0]), previous[1] + t * (current[1] - previous[1]))
                )
            if sc >= 0:
                kept.append(current)
        polygon = kept
        if len(polygon) < 3:
            return Fraction(0)
    area = Fraction(0)
    for m, current in enumerate(polygon):
        previous = polygon[m - 1]
        area += previous[0] * current[1] - current[0] * previous[1]
    return abs(area)


def _box(square: Square) -> tuple[Fraction, Fraction, Fraction, Fraction]:
    xs = [p[0] for p in square]
    ys = [p[1] for p in square]
    return min(xs), max(xs), min(ys), max(ys)


def decide(n: int, side: Fraction, squares: list[Square], problems: list[str]) -> dict[str, Any]:
    """H1 to H4 for squares already built. ``valid`` is true iff nothing failed."""
    failures = list(problems)
    if len(squares) != n and not any(text.startswith("cardinality") for text in failures):
        failures.append(f"cardinality: n = {n} but {len(squares)} squares")
    boxes = [_box(square) for square in squares]
    wall_clear: Fraction | None = None
    wall_square = -1
    for index, (x0, x1, y0, y1) in enumerate(boxes):
        clear = min(x0, y0, side - x1, side - y1)
        if wall_clear is None or clear < wall_clear:
            wall_clear, wall_square = clear, index
        if clear < 0:
            failures.append(f"square {index}: outside the box by {float(-clear):.3e}")
    extent_x = max(box[1] for box in boxes) - min(box[0] for box in boxes)
    extent_y = max(box[3] for box in boxes) - min(box[2] for box in boxes)
    centres = [_frame(square)[0] for square in squares]
    order = sorted(range(len(squares)), key=lambda k: centres[k][0])
    near = clipped = touching = overlaps = disagreements = 0
    least: Fraction | None = None
    least_pair = (-1, -1)
    for position, i in enumerate(order):
        for j in order[position + 1 :]:
            dx = centres[j][0] - centres[i][0]
            if dx >= 2:
                break
            dy = centres[j][1] - centres[i][1]
            if dx * dx + dy * dy >= 4:
                continue
            near += 1
            lo, hi = (i, j) if i < j else (j, i)
            gap = gap_a(squares[lo], squares[hi])
            if least is None or gap < least:
                least, least_pair = gap, (lo, hi)
            if gap == 0:
                touching += 1
            a, b = boxes[lo], boxes[hi]
            boxes_meet = a[0] <= b[1] and b[0] <= a[1] and a[2] <= b[3] and b[2] <= a[3]
            if boxes_meet:
                clipped += 1
                overlap_b = twice_area_b(squares[lo], squares[hi]) > 0
            else:
                overlap_b = False
            if overlap_b != (gap < 0):
                disagreements += 1
                failures.append(f"pair ({lo}, {hi}): methods A and B disagree")
            if gap < 0 or overlap_b:
                overlaps += 1
                failures.append(f"pair ({lo}, {hi}): interiors meet, gap {float(gap):.3e}")
    total = len(squares) * (len(squares) - 1) // 2
    return {
        "valid": not failures,
        "n_declared": n,
        "squares": len(squares),
        "side": side,
        "extent_x": extent_x,
        "extent_y": extent_y,
        "least_wall_clearance": wall_clear,
        "least_wall_square": wall_square,
        "pairs_total": total,
        "pairs_far": total - near,
        "pairs_projected_a": near,
        "pairs_clipped_b": clipped,
        "touching_pairs": touching,
        "overlapping_pairs": overlaps,
        "method_disagreements": disagreements,
        "least_pair_gap": least,
        "least_pair": least_pair,
        "tilted_squares": sum(1 for s in squares if s[0][1] != s[1][1] and s[0][0] != s[1][0]),
        "failures": failures,
    }


def witness_of(text: str) -> dict[str, Any]:
    """The ``witness`` mapping of a Witness/v2 document."""
    document = yaml.load(text, Loader=getattr(yaml, "CSafeLoader", yaml.SafeLoader))  # noqa: S506
    if not isinstance(document, dict):
        raise Refused("document is not a mapping")
    metadata = document.get("softschema")
    witness = document.get("witness")
    if not isinstance(metadata, dict) or metadata.get("contract") != CONTRACT:
        raise Refused(f"contract is not {CONTRACT}")
    if not isinstance(witness, dict):
        raise Refused("no witness mapping")
    return witness


def decide_text(text: str) -> dict[str, Any]:
    """Decide one document; a document that cannot be read is an invalid packing."""
    try:
        n, side, squares, problems = squares_of(witness_of(text))
    except Refused as error:
        return {"valid": False, "failures": [f"refused: {error}"]}
    return decide(n, side, squares, problems)


def ceiling(value: Fraction, places: int = 12) -> str:
    """The least decimal of ``places`` places that is at least ``value``."""
    scaled = -((-value.numerator * 10**places) // value.denominator)
    digits = str(scaled).rjust(places + 1, "0")
    return f"{digits[:-places]}.{digits[-places:]}"


def decimal(value: Fraction, places: int = 40) -> str:
    """``value`` truncated toward zero at ``places`` places."""
    sign = "-" if value < 0 else ""
    scaled = abs(value.numerator) * 10**places // value.denominator
    digits = str(scaled).rjust(places + 1, "0")
    return f"{sign}{digits[:-places]}.{digits[-places:]}"


def terminating_places(value: Fraction) -> int | None:
    """Decimal places of ``value`` if it is a terminating decimal, else None."""
    d, twos, fives = value.denominator, 0, 0
    while d % 2 == 0:
        d, twos = d // 2, twos + 1
    while d % 5 == 0:
        d, fives = d // 5, fives + 1
    return max(twos, fives) if d == 1 else None


def scientific(value: Fraction, digits: int = 7) -> str:
    """``value`` in scientific notation, truncated toward zero, exact up to that."""
    if value == 0:
        return "0"
    sign = "-" if value < 0 else ""
    magnitude = abs(value)
    exponent = len(str(magnitude.numerator)) - len(str(magnitude.denominator))
    while magnitude < Fraction(10) ** exponent:
        exponent -= 1
    while magnitude >= Fraction(10) ** (exponent + 1):
        exponent += 1
    mantissa = magnitude / Fraction(10) ** exponent
    scaled = mantissa.numerator * 10 ** (digits - 1) // mantissa.denominator
    text = str(scaled)
    return f"{sign}{text[0]}.{text[1:]}e{exponent:+03d}"


def jsonable(result: dict[str, Any]) -> dict[str, Any]:
    """A decision with every Fraction written as an exact string and a short reading."""
    out: dict[str, Any] = {}
    for key, value in result.items():
        if isinstance(value, Fraction):
            out[key] = scientific(value) if key not in ("side", "extent_x", "extent_y") else decimal(value)
            out[f"{key}_exact"] = f"{value.numerator}/{value.denominator}"
        elif isinstance(value, tuple):
            out[key] = list(value)
        else:
            out[key] = value
    if isinstance(result.get("side"), Fraction):
        out["side_ceiling_12"] = ceiling(result["side"])
        out["side_terminating_places"] = terminating_places(result["side"])
    return out


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("witnesses", nargs="+", type=Path)
    parser.add_argument("--out", type=Path)
    args = parser.parse_args(argv)
    receipts = []
    for path in args.witnesses:
        data = path.read_bytes()
        started = time.perf_counter()
        result = jsonable(decide_text(data.decode("utf-8")))
        result = {
            "file": path.name,
            "bytes": len(data),
            "sha256": hashlib.sha256(data).hexdigest(),
            **result,
            "seconds": round(time.perf_counter() - started, 2),
        }
        receipts.append(result)
        print(
            path.name,
            "VALID" if result["valid"] else "INVALID",
            result.get("side_ceiling_12"),
            f"least gap {result.get('least_pair_gap')}",
            f"wall {result.get('least_wall_clearance')}",
            f"{result['seconds']} s",
        )
    if args.out:
        args.out.write_text(json.dumps(receipts, indent=2) + "\n", encoding="utf-8")
    return 0 if all(r["valid"] for r in receipts) else 1


if __name__ == "__main__":
    sys.exit(main())
