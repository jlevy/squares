#!/usr/bin/env python3
"""Control K2 of the stage 4 review of issue 1357: Ellsworth's packing at the claimed
side, decided exactly in the number field Q(t).

The standing witness of this repository gives 28 centres and angles as decimals. This
program finds, for each coordinate, an element of Q(t) with small coefficients that the
decimal approximates, takes each tilted square's axes as the rational point
((1 - t^2)/(1 + t^2), 2t/(1 + t^2)) of the unit circle or its mirror, and then decides
in Q(t), with exact zero tests and exact signs:

- every closed square lies in [0, s]^2, s = (7 + 6t - t^2)/(1 + 2t - t^2);
- every two squares have disjoint interiors, by a separating axis among the four edge
  normals of the pair (for convex polygons in the plane that test is exact).

The recognition is a search; the decision that follows it is the proof, and it holds for
the exact configuration the receipt prints whatever the search did. The receipt also
measures how far that configuration is from the witness's decimals.

Usage: python3 -I r1357_packing.py WITNESS_FILE --json OUT
Standard library only. Written before the source was cloned.
"""

from __future__ import annotations

import argparse
from fractions import Fraction
import json
import math
from pathlib import Path
import re
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))

from r1357_algebra import field  # noqa: E402
from r1357_field import Elem, Field, recognize  # noqa: E402

Square = tuple[Elem, Elem, Elem, Elem]  # centre x, centre y, unit axis (ux, uy)


def load_witness(path: Path) -> tuple[str, list[tuple[int, str, str, str]]]:
    text = path.read_text(encoding="utf-8")
    side = re.search(r"\n  side: '([^']+)'", text)
    rows = re.findall(r"- id: (\d+)\n\s+center:\n\s+- '([^']+)'\n\s+- '([^']+)'\n\s+angle: '([^']+)'", text)
    if not side or len(rows) != 28:
        raise ValueError("the witness does not hold a side and 28 squares")
    return side.group(1), [(int(i), x, y, a) for i, x, y, a in rows]


def claimed_side(k: Field) -> Elem:
    t = k.t
    return (7 + 6 * t - t * t) / (1 + 2 * t - t * t)


def tilt(k: Field) -> tuple[Elem, Elem]:
    t = k.t
    return (1 - t * t) / (1 + t * t), 2 * t / (1 + t * t)


def _pi(digits: int) -> Fraction:
    def atan_inv(n: int) -> Fraction:
        total, term, j = Fraction(0), Fraction(1, n), 0
        while abs(term) > Fraction(1, 10 ** (digits + 5)):
            total += term / (2 * j + 1) * (-1) ** j
            term /= n * n
            j += 1
        return total

    return 16 * atan_inv(5) - 4 * atan_inv(239)


def _cos_sin(x: Fraction, digits: int) -> tuple[Fraction, Fraction]:
    cos, sin, term, j = Fraction(0), Fraction(0), Fraction(1), 0
    while abs(term) > Fraction(1, 10 ** (digits + 5)):
        if j % 2 == 0:
            cos += term * (-1) ** (j // 2)
        else:
            sin += term * (-1) ** (j // 2)
        j += 1
        term = term * x / j
    return cos, sin


def exact_coordinate(k: Field, text: str, side: Elem) -> tuple[Elem, str]:
    x = Fraction(text)
    digits = len(text.split(".")[1]) if "." in text else 0
    tol = Fraction(1, 10 ** max(min(digits, 57) - 2, 0)) if digits else Fraction(0)
    for b in (0, 1):
        base = side * b
        low, high = base.enclose(70)
        half = round((x - (low + high) / 2) * 2)
        cand = base + Fraction(half, 2)
        low, high = cand.enclose(70)
        if abs((low + high) / 2 - x) <= tol:
            return cand, "half-integer" if b == 0 else "side plus half-integer"
    places = min(digits, 40)
    cand = recognize(k, text[: text.index(".") + 1 + places], guard=3)
    if cand is None:
        raise ValueError(f"no element of Q(t) found for {text[:20]}")
    low, high = cand.enclose(70)
    if abs((low + high) / 2 - x) > tol or max(c.denominator for c in cand.rep) > 1000:
        raise ValueError(f"the element found for {text[:20]} does not reproduce the decimal")
    return cand, "integer relation at 40 places"


def exact_axis(k: Field, text: str) -> tuple[Elem, Elem, str]:
    """The unit axis of a square at the witness's angle, as a point of Q(t)^2."""
    c, sn = tilt(k)
    if Fraction(text) == 0:
        return k.const(1), k.const(0), "parallel"
    theta = Fraction(text) % 90
    low, high = c.enclose(30)
    phi = math.degrees(math.acos(float((low + high) / 2)))
    if abs(float(theta) - (90 - phi)) < 1e-9:
        return sn, c, "tilted, 90 degrees less 2 arctan t"
    if abs(float(theta) - phi) < 1e-9:
        return c, sn, "tilted, 2 arctan t"
    raise ValueError(f"angle {text[:20]} is neither 0 nor 2 arctan t modulo quarter turns")


def angle_error(text: str, ux: Elem, uy: Elem) -> Fraction:
    """max(|cos - ux|, |sin - uy|) for the decimal angle in degrees, to 60 places."""
    cos, sin = _cos_sin(Fraction(text) * _pi(70) / 180, 70)
    xs, ys = ux.enclose(70), uy.enclose(70)
    return max(abs(cos - (xs[0] + xs[1]) / 2), abs(sin - (ys[0] + ys[1]) / 2))


def build(k: Field, rows: list[tuple[int, str, str, str]]) -> tuple[list[Square], dict[str, object]]:
    side = claimed_side(k)
    squares: list[Square] = []
    centre_dev, angle_dev = Fraction(0), Fraction(0)
    how: dict[str, int] = {}
    kinds: dict[str, int] = {}
    cache: dict[str, tuple[Elem, str]] = {}
    for _, xt, yt, at in rows:
        pair = []
        for text in (xt, yt):
            if text not in cache:
                cache[text] = exact_coordinate(k, text, side)
            elem, method = cache[text]
            how[method] = how.get(method, 0) + 1
            low, high = elem.enclose(70)
            centre_dev = max(centre_dev, abs((low + high) / 2 - Fraction(text)))
            pair.append(elem)
        ux, uy, kind = exact_axis(k, at)
        kinds[kind] = kinds.get(kind, 0) + 1
        if ux * ux + uy * uy != 1:
            raise ArithmeticError("axis is not a unit vector")
        angle_dev = max(angle_dev, angle_error(at, ux, uy))
        squares.append((pair[0], pair[1], ux, uy))
    measure = {
        "coordinates_by_method": how,
        "squares_by_kind": kinds,
        "largest_centre_deviation_from_witness": f"{float(centre_dev):.3e}",
        "largest_axis_deviation_from_witness": f"{float(angle_dev):.3e}",
    }
    return squares, measure


def reach(axis: tuple[Elem, Elem], square: Square) -> Elem:
    """Half the width of a unit square along a unit axis."""
    nx, ny = axis
    _, _, ux, uy = square
    return (abs(nx * ux + ny * uy) + abs(-nx * uy + ny * ux)) * Fraction(1, 2)


def verify(squares: list[Square], side: Elem) -> dict[str, object]:
    k = side.field
    ex, ey = (k.const(1), k.const(0)), (k.const(0), k.const(1))
    outside: list[list[object]] = []
    wall_contacts: list[list[object]] = []
    for i, sq in enumerate(squares):
        for name, slack in (
            ("left", sq[0] - reach(ex, sq)),
            ("right", side - sq[0] - reach(ex, sq)),
            ("bottom", sq[1] - reach(ey, sq)),
            ("top", side - sq[1] - reach(ey, sq)),
        ):
            sign = slack.sign()
            if sign < 0:
                outside.append([i + 1, name])
            elif sign == 0:
                wall_contacts.append([i + 1, name])
    overlaps: list[list[int]] = []
    pair_contacts: list[list[object]] = []
    smallest_gap: Elem | None = None
    for i in range(len(squares)):
        for j in range(i + 1, len(squares)):
            a, b = squares[i], squares[j]
            dx, dy = b[0] - a[0], b[1] - a[1]
            best: Elem | None = None
            zero_axes = 0
            for nx, ny in ((a[2], a[3]), (-a[3], a[2]), (b[2], b[3]), (-b[3], b[2])):
                gap = abs(nx * dx + ny * dy) - reach((nx, ny), a) - reach((nx, ny), b)
                if gap.is_zero():
                    zero_axes += 1
                if best is None or (gap - best).sign() > 0:
                    best = gap
            assert best is not None
            sign = best.sign()
            if sign < 0:
                overlaps.append([i + 1, j + 1])
            elif sign == 0:
                parallel = (a[2] * b[3] - a[3] * b[2]).is_zero() or (a[2] * b[2] + a[3] * b[3]).is_zero()
                pair_contacts.append([i + 1, j + 1, "parallel" if parallel else "oblique", zero_axes])
            elif smallest_gap is None or (best - smallest_gap).sign() < 0:
                smallest_gap = best
    return {
        "valid": not outside and not overlaps,
        "squares": len(squares),
        "pairs_decided": len(squares) * (len(squares) - 1) // 2,
        "outside": outside,
        "overlaps": overlaps,
        "wall_contacts": wall_contacts,
        "pair_contacts": pair_contacts,
        "smallest_positive_pair_gap": None if smallest_gap is None else smallest_gap.decimal(20),
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("witness_file", type=Path)
    parser.add_argument("--json", type=Path, required=True)
    args = parser.parse_args()
    k = field()
    side_text, rows = load_witness(args.witness_file)
    squares, measure = build(k, rows)
    side = claimed_side(k)
    result = verify(squares, side)
    contacts = result["pair_contacts"]
    assert isinstance(contacts, list)
    receipt = {
        "program": "r1357_packing.py",
        "field": "Q(t), t the root in (27/100, 28/100) of t^6+8t^5-13t^4-4t^3+3t^2-4t+1",
        "side_in_power_basis": [str(c) for c in side.rep],
        "witness_side": side_text,
        "measure": measure,
        "exact_squares": [
            {"id": rows[i][0], "x": [str(c) for c in sq[0].rep], "y": [str(c) for c in sq[1].rep],
             "ux": [str(c) for c in sq[2].rep], "uy": [str(c) for c in sq[3].rep]}
            for i, sq in enumerate(squares)
        ],
        "decision": result,
        "counts": {
            "wall_contacts": len(result["wall_contacts"]),  # type: ignore[arg-type]
            "pair_contacts": len(contacts),
            "pair_contacts_parallel": sum(1 for c in contacts if c[2] == "parallel"),
            "pair_contacts_oblique": sum(1 for c in contacts if c[2] == "oblique"),
        },
        "sign_decisions": k.sign_calls,
        "verdict": "VALID" if result["valid"] else "INVALID",
    }
    args.json.write_text(json.dumps(receipt, indent=1) + "\n", encoding="utf-8")
    print(json.dumps({"measure": measure, "counts": receipt["counts"], "verdict": receipt["verdict"]}, indent=1))
    return 0 if result["valid"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
