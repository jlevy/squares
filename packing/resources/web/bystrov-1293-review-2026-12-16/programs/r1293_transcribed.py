"""Control K6: the Lean predicate `Admissible`, transcribed, against `r1293_upper`.

Written after the source was read (it transcribes `ConjectureLab/Pack18/Coordinates.lean`),
so it is not one of the frozen clean-room programs. It evaluates the predicate by a
different method from `r1293_upper`, in 120-digit decimal arithmetic and not exactly:

- ``place x y t u v = (x + u cos t - v sin t, y + u sin t + v cos t)``;
- containment: every ``place`` with ``|u| <= 1/2`` and ``|v| <= 1/2`` has both coordinates in
  ``[0, L]``. ``place`` is affine in ``(u, v)``, so this holds exactly when it holds at the
  four corners;
- disjointness: no point is ``place_i u v`` with ``|u|, |v| < 1/2`` and also ``place_j a b``
  with ``|a|, |b| < 1/2``. Two open convex sets meet exactly when the intersection of their
  closures has positive area, so square ``i`` is clipped by the four half-planes of square
  ``j`` (Sutherland-Hodgman) and the area of what is left is compared with ``10^-90``.

It reads the JSON of `r1293_upper` and repeats that program's three runs: the construction,
the box lowered by ``--shrink``, and each square moved by ``--nudge`` toward the box centre
along each axis. A decision here is a threshold on a 120-digit number, which separates an
exact contact (area below ``10^-100``) from a ``10^-30`` overlap: an edge pushed into an
edge leaves area near ``10^-30``, a corner pushed into an edge leaves area near ``10^-60``,
which is why the threshold is ``10^-90`` (the first run used ``10^-60`` and miscounted the
corner contacts as free).
"""

from __future__ import annotations

import argparse
import json
import sys
from decimal import Decimal, getcontext
from fractions import Fraction
from pathlib import Path

getcontext().prec = 120
EPS = Decimal(10) ** -90
HALF = Decimal(1) / 2
Point = tuple[Decimal, Decimal]
Pose = tuple[Decimal, Decimal, Decimal, Decimal]


def num(pair: list[str], root: Decimal) -> Decimal:
    a, b = Fraction(pair[0]), Fraction(pair[1])
    return Decimal(a.numerator) / a.denominator + Decimal(b.numerator) / b.denominator * root


def place(p: Pose, u: Decimal, v: Decimal) -> Point:
    x, y, c, s = p
    return (x + u * c - v * s, y + u * s + v * c)


def corners(p: Pose) -> list[Point]:
    return [place(p, u, v) for u, v in ((-HALF, -HALF), (HALF, -HALF), (HALF, HALF), (-HALF, HALF))]


def contained(p: Pose, side: Decimal) -> bool:
    return all(-EPS <= t <= side + EPS for q in corners(p) for t in q)


def common_area(p: Pose, q: Pose) -> Decimal:
    poly = corners(p)
    x, y, c, s = q
    for nx, ny in ((c, s), (-c, -s), (-s, c), (s, -c)):
        # keep the points with n.(pt - centre) <= 1/2
        f = [nx * (a - x) + ny * (b - y) - HALF for a, b in poly]
        out: list[Point] = []
        for k, pt in enumerate(poly):
            nxt, fk, fn = poly[(k + 1) % len(poly)], f[k], f[(k + 1) % len(poly)]
            if fk <= 0:
                out.append(pt)
            if (fk < 0 < fn) or (fn < 0 < fk):
                t = fk / (fk - fn)
                out.append((pt[0] + t * (nxt[0] - pt[0]), pt[1] + t * (nxt[1] - pt[1])))
        poly = out
        if len(poly) < 3:
            return Decimal(0)
    area = sum(poly[k][0] * poly[(k + 1) % len(poly)][1] - poly[(k + 1) % len(poly)][0] * poly[k][1]
               for k in range(len(poly)))
    return abs(area) / 2


def admissible(side: Decimal, poses: list[Pose]) -> tuple[bool, Decimal]:
    worst = Decimal(0)
    ok = all(contained(p, side) for p in poses)
    for i in range(len(poses)):
        for j in range(len(poses)):
            if i != j:
                worst = max(worst, common_area(poses[i], poses[j]))
    return ok and worst <= EPS, worst


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("packing")
    ap.add_argument("--shrink", default="1/1000000000000000000000000000000")
    ap.add_argument("--nudge", default="1/1000000000000000000000000000000")
    ap.add_argument("--json")
    a = ap.parse_args(argv)
    data = json.loads(Path(a.packing).read_text())
    root = Decimal(int(data["d"])).sqrt()
    side = num(data["side"], root)
    poses: list[Pose] = [(num(q["x"], root), num(q["y"], root), num(q["c"], root), num(q["s"], root))
                         for q in data["squares"]]
    dec = lambda t: Decimal(Fraction(t).numerator) / Fraction(t).denominator  # noqa: E731
    ok, worst = admissible(side, poses)
    ok_shrunk, _ = admissible(side - dec(a.shrink), poses)
    e = dec(a.nudge)
    free: list[int] = []
    for i, p in enumerate(poses):
        for axis in (0, 1):
            if p[axis] == side / 2:
                continue
            step = e if p[axis] < side / 2 else -e
            moved = (p[0] + step, p[1], p[2], p[3]) if axis == 0 else (p[0], p[1] + step, p[2], p[3])
            if admissible(side, poses[:i] + [moved] + poses[i + 1:])[0] and i not in free:
                free.append(i)
    rep = {"precision_digits": getcontext().prec, "threshold": "1e-90",
           "admissible_at_side": ok, "largest_common_area": f"{worst:.3E}",
           "admissible_with_side_lowered": ok_shrunk, "shrink": a.shrink, "nudge": a.nudge,
           "squares_with_a_free_inward_move": free}
    text = json.dumps(rep, indent=1, sort_keys=True)
    if a.json:
        Path(a.json).write_text(text + "\n")
    print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
