"""Do the author's starting boxes cover every position and every slope? An exact check.

    r1550_driver dump TABLE.dat | python3 -I r1550_startcover.py -

Written for the stage 4 review of issue 1550. The second of the three changes the
author lists for his verify.cpp is a new way to make the starting boxes, and the
folder has no proof text for it. This program reads the charts and the starting
boxes that his makeStart builds (printed by r1550_driver, which calls it
unchanged) and decides, in exact rationals, whether

    every (x, y, t) with 0 < t <= 1 and R(t) <= x, y <= S/2,
    R(t) = (1 + t) / (2 sqrt(1 + t^2)),

lies in a starting box. It shares no code with verify.cpp.

A chart is two lines in t; a box is a pair of charts, a part [x0, x1] of the first,
a part [y0, y1] of the second and a range of slopes [t0, t1]. At slope t it is the
rectangle

    X(x0, t) <= x <= X(x1, t),   X(l, t) = (1 - l)(a0 + b0 t) + l (a1 + b1 t),

and the same for y. All numbers are integers in units of 2^-40.

Method. The slopes are cut at every end of a range that occurs. On one piece
[u, v] of that cut the boxes whose range contains it are grouped by range; each
group must have one of two shapes, which the program finds and does not assume:

  FULL    the group is every pair of a set I of x-intervals and a set J of
          y-intervals;
  L       there are an x-interval wx and a y-interval wy such that the group is
          every pair with x-interval wx or y-interval wy.

An interval i "chains to" j on [u, v] if lo_j(t) <= hi_i(t) at t = u and at t = v,
hence, both being linear in t, on all of [u, v]. A set of intervals covers
[A(t), S/2] on [u, v] if some chain starts at an interval with lo <= A at both ends
and ends at one with hi >= S/2 at both ends (a point x is then in the first
interval of the chain whose hi is at least x). For A = R the test at the two ends
is enough because R is concave and lo is linear; lo <= R(t) is decided without a
square root, as lo <= 0 or (2 lo)^2 (1 + t^2) <= (1 + t)^2.

The piece is covered if
  (a) a FULL group covers [R, S/2] in x and in y; or
  (b) an L group has lo <= R for wx and for wy and covers [R, S/2] in x and in y,
      and a FULL group covers [hi_wx, S/2] in x and [hi_wy, S/2] in y: a point
      with x <= hi_wx lies in wx and in some y-interval of the L group, likewise
      with y <= hi_wy, and any other point lies in the FULL group.

Exit 0 only if every piece is covered and the pieces run from 0 to 1.
What it does not decide: anything about the bound that is then computed for a box.
"""

from __future__ import annotations

import sys
from collections import defaultdict
from fractions import Fraction


def main(argv: list[str]) -> int:
    fh = sys.stdin if argv[0] == "-" else open(argv[0])
    head = fh.readline().split()
    if head[0] == "the":
        print("the driver printed:", " ".join(head))
        return 2
    side, u, one = int(head[1]), int(head[3]), int(head[5])
    charts = {}
    groups: dict = defaultdict(set)
    nbox = 0
    for line in fh:
        p = line.split()
        if p[0] == "C":
            charts[int(p[1])] = tuple(int(v) for v in p[2:6])
        elif p[0] == "B":
            cx, cy, x0, x1, y0, y1, t0, t1 = (int(v) for v in p[1:])
            groups[(t0, t1)].add(((cx, x0, x1), (cy, y0, y1)))
            nbox += 1
    half = Fraction(side, 2 * u)  # S/2, as a number
    ONE = one

    def pos(chart: int, l: int, t: Fraction) -> Fraction:
        a0, b0, a1, b1 = charts[chart]
        lam = Fraction(l, ONE)
        return ((1 - lam) * (Fraction(a0, ONE) + Fraction(b0, ONE) * t)) + lam * (Fraction(a1, ONE) + Fraction(b1, ONE) * t)

    def below_r(x: Fraction, t: Fraction) -> bool:
        return x <= 0 or (2 * x) ** 2 * (1 + t * t) <= (1 + t) ** 2

    cuts = sorted({t for g in groups for t in g})
    problems = []
    if cuts[0] != 0 or cuts[-1] != ONE:
        problems.append(f"the ranges of slopes run from {cuts[0]} to {cuts[-1]}, not from 0 to 2^40")
    shapes = defaultdict(int)
    shape_of = {}
    for g, pairs in groups.items():
        xs = {p[0] for p in pairs}
        ys = {p[1] for p in pairs}
        if len(pairs) == len(xs) * len(ys):
            shape_of[g] = ("FULL", xs, ys, None, None)
            continue
        # L: the x-interval paired with every y-interval, and the y-interval paired with every x-interval
        by_x = defaultdict(set)
        by_y = defaultdict(set)
        for a, b in pairs:
            by_x[a].add(b)
            by_y[b].add(a)
        wx = [a for a in xs if by_x[a] == ys]
        wy = [b for b in ys if by_y[b] == xs]
        if len(wx) == 1 and len(wy) == 1 and pairs == {(wx[0], b) for b in ys} | {(a, wy[0]) for a in xs}:
            shape_of[g] = ("L", xs, ys, wx[0], wy[0])
        else:
            shape_of[g] = ("OTHER", xs, ys, None, None)
            problems.append(f"the boxes of the range {g} are neither every pair nor an L")

    def ends(iv, tu: Fraction, tv: Fraction):
        c, l0, l1 = iv
        return (pos(c, l0, tu), pos(c, l0, tv), pos(c, l1, tu), pos(c, l1, tv))

    def covers(ivs, tu, tv, start_ok) -> bool:
        """A chain from an interval accepted by start_ok to one that reaches S/2, on [tu, tv]."""
        e = {iv: ends(iv, tu, tv) for iv in ivs}
        todo = [iv for iv in ivs if start_ok(e[iv])]
        seen = set(todo)
        order = sorted(ivs, key=lambda iv: (e[iv][0], e[iv][1]))
        while todo:
            i = todo.pop()
            lo_u, lo_v, hi_u, hi_v = e[i]
            if hi_u >= half and hi_v >= half:
                return True
            for j in order:
                if j in seen:
                    continue
                if e[j][0] > hi_u:
                    break  # sorted by lo at tu: no later interval can chain at tu
                if e[j][1] <= hi_v:
                    seen.add(j)
                    todo.append(j)
        return False

    pieces = 0
    for a, b in zip(cuts, cuts[1:]):
        tu, tv = Fraction(a, ONE), Fraction(b, ONE)
        pieces += 1
        active = [g for g in groups if g[0] <= a and b <= g[1]]
        wall = lambda e: below_r(e[0], tu) and below_r(e[1], tv)  # noqa: E731
        done = None
        for g in active:
            kind, xs, ys, _wx, _wy = shape_of[g]
            if kind == "FULL" and covers(xs, tu, tv, wall) and covers(ys, tu, tv, wall):
                done = "FULL"
                break
        if done is None:
            for g in active:
                kind, xs, ys, wx, wy = shape_of[g]
                if kind != "L":
                    continue
                ex, ey = ends(wx, tu, tv), ends(wy, tu, tv)
                if not (wall(ex) and wall(ey) and covers(xs, tu, tv, wall) and covers(ys, tu, tv, wall)):
                    continue
                from_x = lambda e, ex=ex: e[0] <= ex[2] and e[1] <= ex[3]  # noqa: E731
                from_y = lambda e, ey=ey: e[0] <= ey[2] and e[1] <= ey[3]  # noqa: E731
                for f in active:
                    k2, xs2, ys2, _a, _b = shape_of[f]
                    if k2 == "FULL" and covers(xs2, tu, tv, from_x) and covers(ys2, tu, tv, from_y):
                        done = "L+FULL"
                        break
                if done:
                    break
        if done is None:
            problems.append(f"slopes [{a}, {b}] / 2^40: not shown to be covered ({len(active)} ranges of boxes contain it)")
        else:
            shapes[done] += 1
    ok = not problems
    print(
        f"side {side}/{u}: {len(charts)} charts, {nbox} starting boxes in {len(groups)} ranges of slopes; "
        f"{pieces} pieces of (0, 1], covered by one full group {shapes['FULL']}, by an L and a full group {shapes['L+FULL']}: "
        f"{'COVERED' if ok else 'NOT SHOWN TO BE COVERED'}"
    )
    for p in problems[:10]:
        print("   ", p)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
