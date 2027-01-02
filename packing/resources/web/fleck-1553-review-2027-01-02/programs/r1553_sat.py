#!/usr/bin/env python3
"""A second exact check of an `x y t` packing, written by lane-r1553 before the reporter's
script was run and sharing no code with it or with this repository.

Standard library only, `Fraction` throughout. Each line is `x y t`: a centre and
t = tan(theta/2), so the unit square's edge direction is the rational unit vector
u = ((1 - t^2)/(1 + t^2), 2t/(1 + t^2)). The four corners are centre +- u/2 +- v/2 with
v = (-u_y, u_x).

Refusals before any geometry: a line count other than N, a line that is not three plain
decimals separated by single spaces, a repeated pose.

Disjointness is decided by cross products on the corners, not by projected half-widths:
two convex polygons have disjoint interiors exactly when some edge of one has every
corner of the other on its outer side or on its line. For each ordered pair and each of
the four counter-clockwise edges a -> b, the least of cross(b - a, p - a) over the other
square's corners p is that edge's clearance, negated: the pair's gap is the greatest over
the eight edges of min_p(-cross), which for unit edges is a distance, and the pair
overlaps exactly when it is negative. Touching (gap 0) is allowed.

The side is max(x extent, y extent) of all corners. The verdict holds when the count is
N, no pair overlaps and the side is at most CLAIM; the packing, translated by its least
corner, then lies in [0, side]^2.

    python3 -I r1553_sat.py FILE N CLAIM [OUT.json]
"""

from __future__ import annotations

import json
import re
import sys
from fractions import Fraction
from pathlib import Path

DECIMAL = re.compile(r"-?(?:0|[1-9][0-9]*)(?:\.[0-9]+)?\Z")
Point = tuple[Fraction, Fraction]


def read(path: Path, n: int) -> list[tuple[Fraction, Fraction, Fraction]]:
    text = path.read_bytes().decode("ascii")
    if not text.endswith("\n"):
        message = "no final line feed"
        raise ValueError(message)
    lines = text[:-1].split("\n")
    if len(lines) != n:
        message = f"{len(lines)} lines, not {n}"
        raise ValueError(message)
    poses = []
    for number, line in enumerate(lines, start=1):
        fields = line.split(" ")
        if len(fields) != 3 or any(DECIMAL.fullmatch(field) is None for field in fields):
            message = f"line {number} is not three plain decimals"
            raise ValueError(message)
        x, y, t = (Fraction(field) for field in fields)
        poses.append((x, y, t))
    if len(set(poses)) != n:
        message = "a pose is repeated"
        raise ValueError(message)
    return poses


def corners(x: Fraction, y: Fraction, t: Fraction) -> list[Point]:
    d = 1 + t * t
    ux, uy = (1 - t * t) / d / 2, t / d
    return [
        (x - ux + uy, y - uy - ux),
        (x + ux + uy, y + uy - ux),
        (x + ux - uy, y + uy + ux),
        (x - ux - uy, y - uy + ux),
    ]


def edge_clearance(first: list[Point], second: list[Point]) -> Fraction:
    best: Fraction | None = None
    for k in range(4):
        ax, ay = first[k]
        bx, by = first[(k + 1) % 4]
        ex, ey = bx - ax, by - ay
        if ex * ex + ey * ey != 1:
            message = "an edge is not of unit length"
            raise ArithmeticError(message)
        outward = min(-(ex * (py - ay) - ey * (px - ax)) for px, py in second)
        if best is None or outward > best:
            best = outward
    assert best is not None
    return best


def gap(first: list[Point], second: list[Point]) -> Fraction:
    return max(edge_clearance(first, second), edge_clearance(second, first))


def decide(path: Path, n: int, claim: Fraction) -> dict[str, object]:
    poses = read(path, n)
    squares = [corners(*pose) for pose in poses]
    least: tuple[Fraction, int, int] | None = None
    overlaps = 0
    tested = 0
    for i in range(n):
        for j in range(i + 1, n):
            dx, dy = poses[j][0] - poses[i][0], poses[j][1] - poses[i][1]
            if dx * dx + dy * dy > 3:
                continue
            tested += 1
            value = gap(squares[i], squares[j])
            overlaps += value < 0
            if least is None or value < least[0]:
                least = (value, i + 1, j + 1)
    xs = [x for square in squares for x, _ in square]
    ys = [y for square in squares for _, y in square]
    side = max(max(xs) - min(xs), max(ys) - min(ys))
    assert least is not None
    return {
        "n": n,
        "pairs_within_reach": tested,
        "overlapping_pairs": overlaps,
        "least_gap": str(least[0]),
        "least_gap_float": float(least[0]),
        "least_gap_pair_lines": [least[1], least[2]],
        "corner_min": [str(min(xs)), str(min(ys))],
        "corner_max": [str(max(xs)), str(max(ys))],
        "x_extent": str(max(xs) - min(xs)),
        "y_extent": str(max(ys) - min(ys)),
        "side": str(side),
        "claim": str(claim),
        "side_at_most_claim": side <= claim,
        "corners_in_zero_to_claim_as_posted": min(xs) >= 0
        and min(ys) >= 0
        and max(xs) <= claim
        and max(ys) <= claim,
        "accepted": overlaps == 0 and side <= claim,
    }


def main() -> int:
    path, n, claim = Path(sys.argv[1]), int(sys.argv[2]), Fraction(sys.argv[3])
    try:
        result = decide(path, n, claim)
    except (ValueError, ArithmeticError) as error:
        result = {"accepted": False, "refused": str(error)}
    text = json.dumps(result, indent=2) + "\n"
    if len(sys.argv) > 4:
        Path(sys.argv[4]).write_text(text, encoding="utf-8")
    sys.stdout.write(text)
    return 0 if result["accepted"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
