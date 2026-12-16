"""Exact check of a packing of unit squares with coordinates in Q(sqrt d).

Clean-room program of the stage 4 review of issue 1293. Written before any file of the
source was opened; it knows nothing of the source's formats. The poses are transcribed by
hand into this program's JSON.

Input JSON::

    {"d": 7, "side": ["7/2", "1/2"],
     "squares": [{"x": [a, b], "y": [a, b], "c": [a, b], "s": [a, b]}, ...]}

Every number is a pair ``[a, b]`` of rational strings meaning ``a + b sqrt d``. A square
has centre ``(x, y)`` and unit edge direction ``(c, s)``: it is the set of points ``p``
with ``|(p - centre).(c, s)| <= 1/2`` and ``|(p - centre).(-s, c)| <= 1/2``.

Checks, all exact:

- ``c^2 + s^2 = 1`` for every square;
- containment in the closed box ``[0, side]^2``: the half-extent of the square along
  each axis is ``(|c| + |s|)/2``;
- for each pair, disjoint interiors: two convex polygons have disjoint interiors exactly
  when one of the edge normals of either is a separating axis in the non-strict sense.
  For unit squares that is one of four directions ``u``, with the test
  ``|u.(cj - ci)| >= (h_i(u) + h_j(u))``, ``h(u) = (|u.e1| + |u.e2|)/2``.

The sign of ``a + b sqrt d`` is decided from the signs of ``a``, ``b`` and ``a^2 - d
b^2``. ``--shrink E`` lowers the side by the rational ``E``; ``--nudge E`` moves each
square in turn by ``E`` toward the box centre along each axis and reports which moves the
packing refuses. ``--text OUT`` writes binary64 ``x y degrees`` lines.
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from fractions import Fraction
from pathlib import Path


class Q:
    """a + b sqrt(d), d a fixed squarefree positive integer."""

    __slots__ = ("a", "b", "d")

    def __init__(self, a: Fraction | int | str, b: Fraction | int | str, d: int) -> None:
        self.a, self.b, self.d = Fraction(a), Fraction(b), d

    def __add__(self, o: "Q") -> "Q":
        return Q(self.a + o.a, self.b + o.b, self.d)

    def __sub__(self, o: "Q") -> "Q":
        return Q(self.a - o.a, self.b - o.b, self.d)

    def __neg__(self) -> "Q":
        return Q(-self.a, -self.b, self.d)

    def __mul__(self, o: "Q") -> "Q":
        return Q(self.a * o.a + self.d * self.b * o.b, self.a * o.b + self.b * o.a, self.d)

    def scale(self, k: Fraction | int) -> "Q":
        return Q(self.a * k, self.b * k, self.d)

    def sign(self) -> int:
        sa = (self.a > 0) - (self.a < 0)
        sb = (self.b > 0) - (self.b < 0)
        if sb == 0:
            return sa
        if sa == 0:
            return sb
        if sa == sb:
            return sa
        # opposite signs: compare a^2 with d b^2
        t = self.a * self.a - self.d * self.b * self.b
        st = (t > 0) - (t < 0)
        return sa * st

    def abs(self) -> "Q":
        return self if self.sign() >= 0 else -self

    def is_zero(self) -> bool:
        return self.a == 0 and self.b == 0

    def __float__(self) -> float:
        return float(self.a) + float(self.b) * math.sqrt(self.d)

    def __repr__(self) -> str:
        return f"{self.a}+{self.b}r{self.d}"


def load(path: str) -> tuple[int, Q, list[dict[str, Q]]]:
    data = json.loads(Path(path).read_text())
    d = int(data["d"])
    q = lambda p: Q(p[0], p[1], d)  # noqa: E731
    return d, q(data["side"]), [{k: q(sq[k]) for k in "xycs"} for sq in data["squares"]]


def half_extent(sq: dict[str, Q], ux: Q, uy: Q) -> Q:
    c, s = sq["c"], sq["s"]
    e1 = (ux * c + uy * s).abs()
    e2 = (uy * c - ux * s).abs()
    return (e1 + e2).scale(Fraction(1, 2))


def check(d: int, side: Q, sqs: list[dict[str, Q]]) -> dict:
    one, zero = Q(1, 0, d), Q(0, 0, d)
    problems: list[str] = []
    wall_contacts = 0
    for i, sq in enumerate(sqs):
        if not (sq["c"] * sq["c"] + sq["s"] * sq["s"] - one).is_zero():
            problems.append(f"square {i}: direction is not a unit vector")
            continue
        hx = half_extent(sq, one, zero)
        hy = half_extent(sq, zero, one)
        for name, lo, hi in (("x", sq["x"] - hx, sq["x"] + hx), ("y", sq["y"] - hy, sq["y"] + hy)):
            if lo.sign() < 0:
                problems.append(f"square {i}: below 0 in {name}")
            if (side - hi).sign() < 0:
                problems.append(f"square {i}: above the side in {name}")
            wall_contacts += (lo.sign() == 0) + ((side - hi).sign() == 0)
    pairs = contacts = 0
    min_gap = None
    if not any("unit vector" in p for p in problems):
        for i in range(len(sqs)):
            for j in range(i + 1, len(sqs)):
                pairs += 1
                a, b = sqs[i], sqs[j]
                dx, dy = b["x"] - a["x"], b["y"] - a["y"]
                best = None
                for sq in (a, b):
                    for ux, uy in ((sq["c"], sq["s"]), (-sq["s"], sq["c"])):
                        gap = (ux * dx + uy * dy).abs() - half_extent(a, ux, uy) - half_extent(b, ux, uy)
                        if best is None or (gap - best).sign() > 0:
                            best = gap
                assert best is not None
                sg = best.sign()
                if sg < 0:
                    problems.append(f"pair {i},{j}: interiors overlap (best axis gap {float(best):.3e})")
                contacts += sg == 0
                if min_gap is None or float(best) < min_gap:
                    min_gap = float(best)
    return {
        "squares": len(sqs),
        "pairs_checked": pairs,
        "pair_contacts": contacts,
        "wall_contacts": wall_contacts,
        "least_best_axis_gap_float": min_gap,
        "problems": problems,
        "accepted": not problems,
    }


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("packing")
    ap.add_argument("--shrink", default="0")
    ap.add_argument("--nudge")
    ap.add_argument("--text")
    ap.add_argument("--json")
    a = ap.parse_args(argv)
    d, side, sqs = load(a.packing)
    side = side - Q(Fraction(a.shrink), 0, d)
    rep = check(d, side, sqs)
    rep["d"] = d
    rep["side"] = repr(side)
    rep["side_float"] = float(side)
    rep["tilted"] = sum(1 for sq in sqs if not sq["c"].is_zero() and not sq["s"].is_zero())
    if a.nudge:
        e = Q(Fraction(a.nudge), 0, d)
        half = side.scale(Fraction(1, 2))
        free: list[int] = []
        for i, sq in enumerate(sqs):
            blocked_all = True
            for axis in "xy":
                moved = dict(sq)
                toward = (half - sq[axis]).sign()
                if toward == 0:
                    continue
                moved[axis] = sq[axis] + (e if toward > 0 else -e)
                trial = sqs[:i] + [moved] + sqs[i + 1 :]
                if check(d, side, trial)["accepted"]:
                    blocked_all = False
            if not blocked_all:
                free.append(i)
        rep["nudge"] = a.nudge
        rep["squares_with_a_free_inward_move"] = free
    if a.text:
        lines = []
        for sq in sqs:
            deg = math.degrees(math.atan2(float(sq["s"]), float(sq["c"]))) % 90.0
            lines.append(f"{float(sq['x'])!r} {float(sq['y'])!r} {deg!r}")
        Path(a.text).write_text("\n".join(lines) + "\n")
    text = json.dumps(rep, indent=1, sort_keys=True)
    if a.json:
        Path(a.json).write_text(text + "\n")
    print(text)
    return 0 if rep["accepted"] else 1


if __name__ == "__main__":
    sys.exit(main())
