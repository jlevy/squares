#!/usr/bin/env python3
"""Control K9, first part, of the stage 4 review of issue 1357: the covering lemma that
the whole reduction to 9,094 cases rests on, decided again from its statement.

Lemma (PROOF.md, section 2). On the board of side B = 5.82445, every unit square has one
of the 32 marks at distance below 0.4995 from its centre in the maximum norm of its own
axes. Since 0.4995 < 1/2, that mark is strictly inside the square.

This program follows the route the exposition describes, in its own code and in exact
rational arithmetic. Angles reduce to [0, pi/4] by a quarter turn of the frame and one
reflection of the board. For N = 4096 and every k with (2N + 2k - 1)^2 <= 8N^2 it takes
the rational frame (C, D)/E = (N^2 - k^2, 2Nk)/(N^2 + k^2), bounds the centre of any
square whose half-angle tangent is within 1/(2N) of k/N by
H = B/2 - max(1/2, (C + D)/(2E) - 1/(2N)) in each board coordinate, and shows that the
closed boxes of radius 0.4992 about the marks, taken in the rational frame, cover that
domain: in each vertical slab between consecutive box sides, every gap between the
boxes that span the slab is weakly separated from the domain along one of its sides.
Passing from the rational frame to the true one multiplies the distance by at most
1 + 1/N, and 0.4992 (1 + 1/N) < 0.4995.

It also runs two controls that must be refused: the same cover without mark 0, and with
radius 0.45.

Usage: python3 -I r1357_cover.py --json OUT
Standard library only. Written after reading the source's prose and before opening any
of its programs.
"""

from __future__ import annotations

import argparse
from fractions import Fraction
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))

from r1357_marks import BOARD, marks  # noqa: E402

N = 4096
RADIUS = Fraction(4992, 10000)


def directions() -> list[int]:
    out = [k for k in range(N) if (2 * N + 2 * k - 1) ** 2 <= 8 * N * N]
    if out != list(range(len(out))) or (2 * N + 2 * out[-1] + 1) ** 2 < 8 * N * N:
        raise ArithmeticError("the directions do not reach tan(pi/8)")
    return out


def uncovered(k: int, pts: list[tuple[Fraction, Fraction]], radius: Fraction) -> tuple[int, list[object] | None]:
    """Gaps tested at direction k, and the first gap that meets the domain, if any."""
    c, d, e = N * N - k * k, 2 * N * k, N * N + k * k
    cos, sin = Fraction(c, e), Fraction(d, e)
    half = BOARD / 2 - max(Fraction(1, 2), Fraction(c + d, 2 * e) - Fraction(1, 2 * N))
    reach = half * (cos + sin)
    boxes = [(cos * x + sin * y, -sin * x + cos * y) for x, y in pts]
    sides = [(cos, -sin), (-cos, sin), (sin, cos), (-sin, -cos)]
    cuts = sorted({-reach, reach} | {v for bx, _ in boxes for v in (bx - radius, bx + radius) if -reach < v < reach})
    tested = 0
    for left, right in zip(cuts, cuts[1:]):
        spans = sorted((by - radius, by + radius) for bx, by in boxes if bx - radius <= left and right <= bx + radius)
        gaps: list[tuple[Fraction, Fraction]] = []
        top = -reach
        for low, high in spans:
            if low > top:
                gaps.append((top, min(low, reach)))
            top = max(top, high)
            if top >= reach:
                break
        if top < reach:
            gaps.append((top, reach))
        for low, high in gaps:
            if low >= high:
                continue
            tested += 1
            corners = [(left, low), (left, high), (right, low), (right, high)]
            if not any(min(wx * px + wy * py for px, py in corners) >= half for wx, wy in sides):
                return tested, [k, str(left), str(right), str(low), str(high)]
    return tested, None


def run(pts: list[tuple[Fraction, Fraction]], radius: Fraction, stop_at_first: bool) -> dict[str, object]:
    ks = directions()
    tested = 0
    failures: list[list[object]] = []
    for k in ks:
        count, bad = uncovered(k, pts, radius)
        tested += count
        if bad is not None:
            failures.append(bad)
            if stop_at_first:
                break
    return {"directions": len(ks), "gaps_tested": tested, "failures": failures[:5], "covered": not failures}


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--json", type=Path, required=True)
    args = parser.parse_args()
    pts = marks()
    full = run(pts, RADIUS, stop_at_first=False)
    without_corner = run(pts[1:], RADIUS, stop_at_first=True)
    small_radius = run(pts, Fraction(45, 100), stop_at_first=True)
    checks = {
        "1,698 directions": full["directions"] == 1698,
        "every gap of every direction is outside the centre domain": full["covered"] is True,
        "0.4992 (1 + 1/N) < 0.4995 < 1/2": RADIUS * (1 + Fraction(1, N)) < Fraction(4995, 10000) < Fraction(1, 2),
        "control: without mark 0 the cover is refused": without_corner["covered"] is False,
        "control: with radius 0.45 the cover is refused": small_radius["covered"] is False,
    }
    receipt = {
        "program": "r1357_cover.py",
        "N": N,
        "radius": str(RADIUS),
        "cover": full,
        "control_without_mark_0": without_corner,
        "control_radius_0.45": small_radius,
        "checks": checks,
        "verdict": "ACCEPTED" if all(checks.values()) else "REFUSED",
    }
    args.json.write_text(json.dumps(receipt, indent=1) + "\n", encoding="utf-8")
    for name, ok in checks.items():
        print(f"{'ok  ' if ok else 'FAIL'} {name}")
    print(f"gaps tested: {full['gaps_tested']}")
    print(receipt["verdict"])
    return 0 if receipt["verdict"] == "ACCEPTED" else 1


if __name__ == "__main__":
    raise SystemExit(main())
