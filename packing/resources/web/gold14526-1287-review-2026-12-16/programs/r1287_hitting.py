"""Exact check that a finite mark set hits every unit tile of a square board.

Clean-room program of review lane r1287, written from the statement alone before any
file of the reviewed attachment was fetched. Standard library only.

Statement decided. Board ``[0, L]^2``; marks ``m_1..m_k`` (rational points); contraction
factor ``w`` in ``(0, 1]``. HIT(L, w): for every angle ``theta`` and every centre ``c``
such that the closed unit square of direction ``theta`` centred at ``c`` lies in the
board, some mark lies in the closed square of side ``w`` with the same centre and
direction. With ``w < 1`` such a mark is interior to the tile.

Method. A square is unchanged by a quarter turn, so ``theta`` runs over ``[0, pi/2]``,
parametrized by ``t = tan(theta/2)`` in ``[0, 1]`` with the rational direction
``u(t) = ((1-t^2)/(1+t^2), 2t/(1+t^2))``. On ``[t0, t1]`` let ``alpha`` be the angle
between ``u(t0)`` and ``u(t1)``; ``tan(alpha) = cross/dot`` is rational and
``delta <= tan(delta)``. A mark ``m`` lies in the ``w``-square at ``(c, theta0+delta)``
when ``q = R(-theta0)(m - c)`` has ``|R(-delta) q|_inf <= w/2``. Rotating ``q`` by
``delta`` moves it by at most ``|q|_2 * delta``, and ``|q|_inf <= w/2`` gives
``|q|_2 <= w/sqrt(2)``; so ``|q|_inf <= r := w/2 - (w/sqrt 2) tan(alpha)`` suffices for
the whole interval (``1/sqrt 2`` is replaced by the rational upper bound 70711/100000).
The centres allowed at any angle of the interval lie in ``[hmin, L-hmin]^2``, where
``h(theta) = (cos theta + sin theta)/2`` is concave on the quarter turn, so its least
value on the interval is at an end. The interval is accepted when the 21 squares of
half-width ``r`` and direction ``u(t0)`` centred at the marks cover that domain, which is
decided by exact subtraction of convex polygons in ``Fraction``. No symmetry is assumed.

An interval that is not accepted is first tested for an exact counterexample at ``t0``
and at ``t1`` (full half-width ``w/2``, exact domain): a point interior to an uncovered
piece is a pose with no mark in its closed ``w``-square, re-verified by direct exact
evaluation. Otherwise the interval is bisected, down to a floor, below which the verdict
is ``undecided``.

Verdicts: ``accepted`` is a proof of HIT(L, w); ``refused`` carries an exact unhit pose;
``undecided`` proves nothing.
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from fractions import Fraction as F

INV_SQRT2_UP = F(70711, 100000)
assert 2 * INV_SQRT2_UP * INV_SQRT2_UP > 1

Point = tuple[F, F]
Poly = list[Point]
HalfPlane = tuple[F, F, F]


def direction(t: F) -> Point:
    d = 1 + t * t
    return ((1 - t * t) / d, 2 * t / d)


def clip(poly: Poly, a: F, b: F, c: F) -> Poly:
    """Part of the convex polygon with ``a x + b y <= c``."""
    out: Poly = []
    n = len(poly)
    for i in range(n):
        p = poly[i]
        q = poly[(i + 1) % n]
        fp = a * p[0] + b * p[1] - c
        fq = a * q[0] + b * q[1] - c
        if fp <= 0:
            out.append(p)
        if (fp < 0 < fq) or (fq < 0 < fp):
            s = fp / (fp - fq)
            out.append((p[0] + s * (q[0] - p[0]), p[1] + s * (q[1] - p[1])))
    return out


def area2(poly: Poly) -> F:
    total = F(0)
    n = len(poly)
    for i in range(n):
        p = poly[i]
        q = poly[(i + 1) % n]
        total += p[0] * q[1] - q[0] * p[1]
    return total


def positive(poly: Poly) -> bool:
    return len(poly) >= 3 and area2(poly) > 0


def square_halfplanes(m: Point, u: Point, r: F) -> list[HalfPlane]:
    cx, sx = u
    base1 = cx * m[0] + sx * m[1]
    base2 = -sx * m[0] + cx * m[1]
    return [
        (cx, sx, base1 + r),
        (-cx, -sx, -base1 + r),
        (-sx, cx, base2 + r),
        (sx, -cx, -base2 + r),
    ]


def subtract(pieces: list[Poly], hps: list[HalfPlane]) -> list[Poly]:
    """Closure of ``union(pieces) minus the closed square``, as convex pieces."""
    out: list[Poly] = []
    for piece in pieces:
        untouched = False
        for a, b, c in hps:
            if all(a * p[0] + b * p[1] - c >= 0 for p in piece):
                untouched = True
                break
        if untouched:
            out.append(piece)
            continue
        cur = piece
        for a, b, c in hps:
            outside = clip(cur, -a, -b, -c)
            if positive(outside):
                out.append(outside)
            cur = clip(cur, a, b, c)
            if not positive(cur):
                break
    return out


def uncovered(marks: list[Point], u: Point, r: F, lo: F, hi: F) -> list[Poly]:
    pieces: list[Poly] = [[(lo, lo), (hi, lo), (hi, hi), (lo, hi)]]
    for m in marks:
        pieces = subtract(pieces, square_halfplanes(m, u, r))
        if not pieces:
            break
    return pieces


def half_extent(u: Point) -> F:
    return (abs(u[0]) + abs(u[1])) / 2


def pose_unhit(marks: list[Point], side: F, w: F, c: Point, u: Point) -> bool:
    """Exact: the unit tile at ``(c, u)`` is in the board and no mark is in its w-square."""
    h = half_extent(u)
    if not (h <= c[0] <= side - h and h <= c[1] <= side - h):
        return False
    for m in marks:
        dx = m[0] - c[0]
        dy = m[1] - c[1]
        a = abs(u[0] * dx + u[1] * dy)
        b = abs(-u[1] * dx + u[0] * dy)
        if max(a, b) <= w / 2:
            return False
    return True


def interior_point(poly: Poly) -> Point:
    n = len(poly)
    return (sum((p[0] for p in poly), F(0)) / n, sum((p[1] for p in poly), F(0)) / n)


def counterexample(marks: list[Point], side: F, w: F, t: F) -> dict[str, str] | None:
    u = direction(t)
    h = half_extent(u)
    if h >= side - h:
        return None
    for piece in uncovered(marks, u, w / 2, h, side - h):
        c = interior_point(piece)
        if pose_unhit(marks, side, w, c, u):
            return {"t": str(t), "cos": str(u[0]), "sin": str(u[1]), "cx": str(c[0]), "cy": str(c[1])}
    return None


def check_hitting(
    marks: list[Point],
    side: F,
    w: F,
    *,
    initial: int = 8,
    max_depth: int = 22,
    deadline: float | None = None,
) -> dict[str, object]:
    stats: dict[str, object] = {"leaves": 0, "max_depth": 0, "tests": 0}
    stack: list[tuple[F, F, int]] = [(F(k, initial), F(k + 1, initial), 0) for k in reversed(range(initial))]
    least_r = None
    while stack:
        if deadline is not None and time.monotonic() > deadline:
            return {"verdict": "undecided", "reason": "deadline", **stats}
        t0, t1, depth = stack.pop()
        u0 = direction(t0)
        u1 = direction(t1)
        dot = u0[0] * u1[0] + u0[1] * u1[1]
        cross = u0[0] * u1[1] - u0[1] * u1[0]
        ok = False
        if dot > 0:
            r = w / 2 - w * INV_SQRT2_UP * (cross / dot)
            hmin = min(half_extent(u0), half_extent(u1))
            if hmin >= side - hmin:
                if hmin > side - hmin:
                    ok = True
            elif r > 0:
                stats["tests"] = int(stats["tests"]) + 1  # type: ignore[call-overload]
                if not uncovered(marks, u0, r, hmin, side - hmin):
                    ok = True
                    if least_r is None or r < least_r:
                        least_r = r
        if ok:
            stats["leaves"] = int(stats["leaves"]) + 1  # type: ignore[call-overload]
            stats["max_depth"] = max(int(stats["max_depth"]), depth)  # type: ignore[call-overload]
            continue
        for t in (t0, t1):
            witness = counterexample(marks, side, w, t)
            if witness is not None:
                return {"verdict": "refused", "unhit_pose": witness, **stats}
        if depth >= max_depth:
            return {"verdict": "undecided", "reason": "depth floor", "t0": str(t0), "t1": str(t1), **stats}
        mid = (t0 + t1) / 2
        stack.append((mid, t1, depth + 1))
        stack.append((t0, mid, depth + 1))
    return {"verdict": "accepted", "least_half_width_used": str(least_r), **stats}


def load_marks(path: str, scale: F, shift: F) -> list[Point]:
    with open(path, encoding="utf-8") as fh:
        raw = json.load(fh)
    return [(F(str(x)) * scale + shift, F(str(y)) * scale + shift) for x, y in raw]


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("marks", help="JSON list of [x, y]; decimal strings or integers")
    ap.add_argument("--side", required=True, help="board side L as a rational")
    ap.add_argument("--w", required=True, help="contraction factor as a rational")
    ap.add_argument("--scale", default="1", help="multiply mark coordinates by this")
    ap.add_argument("--shift", default="0", help="then add this to both coordinates")
    ap.add_argument("--max-depth", type=int, default=22)
    ap.add_argument("--minutes", type=float, default=30.0)
    ap.add_argument("--out")
    args = ap.parse_args()
    side = F(args.side)
    w = F(args.w)
    marks = load_marks(args.marks, F(args.scale), F(args.shift))
    start = time.monotonic()
    result = check_hitting(marks, side, w, max_depth=args.max_depth, deadline=start + 60 * args.minutes)
    result.update({"side": str(side), "w": str(w), "marks": len(marks), "seconds": round(time.monotonic() - start, 2)})
    text = json.dumps(result, indent=2)
    if args.out:
        with open(args.out, "w", encoding="utf-8") as fh:
            fh.write(text + "\n")
    print(text)
    return 0 if result["verdict"] == "accepted" else 1


if __name__ == "__main__":
    sys.exit(main())
