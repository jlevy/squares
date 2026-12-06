"""C1: an exact check, in Q(sqrt 2), of a packing of unit squares at angles 0 and 45 degrees.

Written by review lane r1114 before any program of the source was opened; standard
library only.

Usage:
  python -I r1114_packing.py --coords FILE.json --out OUT.json [--subset i,j,...]

FILE.json is one of the source's search/a1_local/coords_*.json files, read as data: a
list `squares`, each with `angle_deg` in {0, 45} and the centre as cx_a + cx_b*sqrt(2),
cy_a + cy_b*sqrt(2) with rational strings. The side is U = (7 + 3 sqrt 2)/2.

Checks: every square lies in [0, U]^2; every pair has disjoint interiors, by the
separating-axis test on the four edge directions of the two squares (two convex polygons
have disjoint interiors exactly when one of their edge normals separates them with a
non-negative gap). Counts the pairs in contact (largest gap zero) and the wall contacts.

Controls (always run, reported in the output): the side lowered by 10^-30; each touching
pair closed by 10^-30 of the centre difference; a square duplicated. Each must be refused.
"""

from __future__ import annotations

import argparse
import json
import sys
from fractions import Fraction as F
from pathlib import Path


class Q2:
    """a + b sqrt 2 with rational a, b."""

    __slots__ = ("a", "b")

    def __init__(self, a, b=0) -> None:
        self.a = F(a)
        self.b = F(b)

    def __add__(self, o):
        o = o if isinstance(o, Q2) else Q2(o)
        return Q2(self.a + o.a, self.b + o.b)

    __radd__ = __add__

    def __neg__(self):
        return Q2(-self.a, -self.b)

    def __sub__(self, o):
        o = o if isinstance(o, Q2) else Q2(o)
        return Q2(self.a - o.a, self.b - o.b)

    def __rsub__(self, o):
        return Q2(o) - self

    def __mul__(self, o):
        o = o if isinstance(o, Q2) else Q2(o)
        return Q2(self.a * o.a + 2 * self.b * o.b, self.a * o.b + self.b * o.a)

    __rmul__ = __mul__

    def sign(self) -> int:
        a, b = self.a, self.b
        if b == 0:
            return (a > 0) - (a < 0)
        if a == 0:
            return (b > 0) - (b < 0)
        if a > 0 and b > 0:
            return 1
        if a < 0 and b < 0:
            return -1
        # opposite signs: compare a^2 with 2 b^2
        d = a * a - 2 * b * b
        s = (d > 0) - (d < 0)
        return s if a > 0 else -s

    def abs(self):
        return self if self.sign() >= 0 else -self

    def __float__(self) -> float:
        return float(self.a) + float(self.b) * 2 ** 0.5

    def __repr__(self) -> str:
        return f"{self.a}+{self.b}*sqrt2"


R2 = Q2(0, 1)
HALF = Q2(F(1, 2))
U_SIDE = Q2(F(7, 2), F(3, 2))


def extent(angle: int):
    """Half-width of the square along the x (or y) axis."""
    return HALF if angle == 0 else Q2(0, F(1, 2))


def gap(s1, s2):
    """The largest separation of two squares over their edge directions, scaled so that
    its sign is exact: max over axes n of |n.(c1 - c2)| - r1(n) - r2(n)."""
    (x1, y1, a1), (x2, y2, a2) = s1, s2
    dx, dy = x1 - x2, y1 - y2
    best = None
    for ang in {a1, a2}:
        if ang == 0:
            # axes (1,0), (0,1): radius 1/2 for an aligned square, sqrt2/2 for a tilted one
            r = extent(a1) + extent(a2)
            vals = [dx.abs() - r, dy.abs() - r]
        else:
            # axes (1,1)/sqrt2, (-1,1)/sqrt2, multiplied through by sqrt2:
            # radius*sqrt2 is sqrt2/2 for a tilted square and 1 for an aligned one
            def rad(a):
                return Q2(0, F(1, 2)) if a == 45 else Q2(1)
            r = rad(a1) + rad(a2)
            # divide by sqrt2 afterwards: g/sqrt2 = g*sqrt2/2
            vals = [((dx + dy).abs() - r) * Q2(0, F(1, 2)), ((dy - dx).abs() - r) * Q2(0, F(1, 2))]
        for v in vals:
            if best is None or (v - best).sign() > 0:
                best = v
    return best


def check(squares, side) -> dict:
    wall_fail = 0
    wall_contacts = 0
    for x, y, a in squares:
        e = extent(a)
        for lo in (x - e, y - e):
            s = lo.sign()
            wall_fail += s < 0
            wall_contacts += s == 0
        for hi in (side - x - e, side - y - e):
            s = hi.sign()
            wall_fail += s < 0
            wall_contacts += s == 0
    overlaps = []
    touching = []
    n = len(squares)
    for i in range(n):
        for j in range(i + 1, n):
            s = gap(squares[i], squares[j]).sign()
            if s < 0:
                overlaps.append((i, j))
            elif s == 0:
                touching.append((i, j))
    return {"wall_failures": int(wall_fail), "wall_contacts": int(wall_contacts),
            "pairs": n * (n - 1) // 2, "overlaps": overlaps, "touching": touching,
            "valid": wall_fail == 0 and not overlaps}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--coords", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--subset")
    args = ap.parse_args()
    raw = json.loads(args.coords.read_text())
    squares = []
    for sq in raw["squares"]:
        ang = sq["angle_deg"]
        if ang not in (0, 45):
            raise ValueError("angle must be 0 or 45 degrees")
        squares.append((Q2(F(sq["cx_a"]), F(sq["cx_b"])), Q2(F(sq["cy_a"]), F(sq["cy_b"])), ang))
    if args.subset:
        keep = [int(t) for t in args.subset.split(",")]
        squares = [squares[i] for i in keep]
    base = check(squares, U_SIDE)
    eps = F(1, 10 ** 30)
    controls = {}
    controls["side_lowered"] = not check(squares, U_SIDE - eps)["valid"]
    closed_refused = 0
    for i, j in base["touching"]:
        xi, yi, ai = squares[i]
        xj, yj, aj = squares[j]
        moved = list(squares)
        moved[j] = (xj + (xi - xj) * eps, yj + (yi - yj) * eps, aj)
        closed_refused += (i, j) in check(moved, U_SIDE)["overlaps"]
    controls["touching_pairs_closed_refused"] = f"{closed_refused} of {len(base['touching'])}"
    controls["duplicate_refused"] = not check(squares + [squares[0]], U_SIDE)["valid"]
    all_refused = controls["side_lowered"] and closed_refused == len(base["touching"]) \
        and controls["duplicate_refused"]
    verdict = ("PACKING_VALID" if base["valid"] else "PACKING_INVALID") + \
        (" ALL_CONTROLS_REFUSED" if all_refused else " CONTROL_ACCEPTED")
    report = {"verdict": verdict, "file": args.coords.name, "squares": len(squares),
              "tilted": sum(1 for s in squares if s[2] == 45), "side": "(7+3*sqrt2)/2",
              "wall_failures": base["wall_failures"], "wall_contacts": base["wall_contacts"],
              "pairs": base["pairs"], "overlaps": base["overlaps"],
              "touching_pairs": len(base["touching"]), "touching": base["touching"],
              "controls": controls}
    args.out.write_text(json.dumps(report, indent=1, sort_keys=True) + "\n")
    sys.stdout.write(f"{verdict} squares={len(squares)} walls_ok={base['wall_failures'] == 0} "
                     f"pairs={base['pairs']} touching={len(base['touching'])} "
                     f"wall_contacts={base['wall_contacts']}\n")
    return 0 if base["valid"] and all_refused else 1


if __name__ == "__main__":
    sys.exit(main())
