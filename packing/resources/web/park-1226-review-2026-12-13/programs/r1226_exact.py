"""Clean-room exact rational polygon-clipping capture evaluator and float pose finder.

Evaluates exact captured mass of a rectangle measure inside either an exact unit square
or a common octagon |u| + eps|v| <= 1/2, |v| + eps|u| <= 1/2 using exact Fractions.
"""

from __future__ import annotations

import math
import random
from fractions import Fraction
from typing import Sequence

from r1226_premises import Rect, half_width_h

Point = tuple[Fraction, Fraction]
HalfPlane = tuple[Fraction, Fraction, Fraction]  # A*x + B*y <= C


def unit_dir_from_t(t: Fraction) -> tuple[Fraction, Fraction]:
    """Exact rational unit vector (cos theta, sin theta) for t = tan(theta/2)."""
    d = 1 + t * t
    return (1 - t * t) / d, (2 * t) / d


def unit_square_halfplanes(
    cx: Fraction, cy: Fraction, t: Fraction
) -> list[HalfPlane]:
    """Four exact half-planes A*x + B*y <= C of the unit square centered at (cx, cy)."""
    c, s = unit_dir_from_t(t)
    half = Fraction(1, 2)
    # u = c*(x - cx) + s*(y - cy) in [-1/2, 1/2]
    # v = -s*(x - cx) + c*(y - cy) in [-1/2, 1/2]
    u0 = c * cx + s * cy
    v0 = -s * cx + c * cy
    return [
        (c, s, half + u0),
        (-c, -s, half - u0),
        (-s, c, half + v0),
        (s, -c, half - v0),
    ]


def common_octagon_halfplanes(
    cx: Fraction, cy: Fraction, t0: Fraction, eps: Fraction
) -> list[HalfPlane]:
    """Eight exact half-planes of |u| + eps|v| <= 1/2 and |v| + eps|u| <= 1/2."""
    c, s = unit_dir_from_t(t0)
    half = Fraction(1, 2)
    u0 = c * cx + s * cy
    v0 = -s * cx + c * cy
    planes: list[HalfPlane] = []
    # su * u + sv * eps * v <= 1/2
    for su in (1, -1):
        for sv in (1, -1):
            a = su * c + sv * eps * (-s)
            b = su * s + sv * eps * c
            rhs = half + su * u0 + sv * eps * v0
            planes.append((a, b, rhs))
    # sv * v + su * eps * u <= 1/2
    for sv in (1, -1):
        for su in (1, -1):
            a = sv * (-s) + su * eps * c
            b = sv * c + su * eps * s
            rhs = half + sv * v0 + su * eps * u0
            planes.append((a, b, rhs))
    return planes


def clip_polygon_halfplane(poly: list[Point], hp: HalfPlane) -> list[Point]:
    """Exact Sutherland-Hodgman clipping of convex polygon by A*x + B*y <= C."""
    if not poly:
        return []
    a, b, c = hp
    out: list[Point] = []
    n = len(poly)
    for i in range(n):
        p1 = poly[i]
        p2 = poly[(i + 1) % n]
        v1 = a * p1[0] + b * p1[1] - c
        v2 = a * p2[0] + b * p2[1] - c
        in1 = v1 <= 0
        in2 = v2 <= 0
        if in1 and in2:
            out.append(p2)
        elif in1 and not in2:
            denom = v1 - v2  # > 0
            t = v1 / denom
            out.append((p1[0] + t * (p2[0] - p1[0]), p1[1] + t * (p2[1] - p1[1])))
        elif not in1 and in2:
            denom = v1 - v2  # < 0
            t = v1 / denom
            out.append((p1[0] + t * (p2[0] - p1[0]), p1[1] + t * (p2[1] - p1[1])))
            out.append(p2)
    return out


def polygon_area(poly: Sequence[Point]) -> Fraction:
    """Exact shoelace area of a simple polygon."""
    n = len(poly)
    if n < 3:
        return Fraction(0)
    acc = Fraction(0)
    for i in range(n):
        x1, y1 = poly[i]
        x2, y2 = poly[(i + 1) % n]
        acc += x1 * y2 - x2 * y1
    return abs(acc) / 2


def clip_rect_exact(rect: Rect, halfplanes: Sequence[HalfPlane]) -> Fraction:
    """Exact intersection area of axis-aligned rect with half-plane intersection."""
    poly: list[Point] = [
        (rect.x0, rect.y0),
        (rect.x1, rect.y0),
        (rect.x1, rect.y1),
        (rect.x0, rect.y1),
    ]
    for hp in halfplanes:
        poly = clip_polygon_halfplane(poly, hp)
        if len(poly) < 3:
            return Fraction(0)
    return polygon_area(poly)


def exact_capture_unit_square(
    rects: Sequence[Rect], cx: Fraction, cy: Fraction, t: Fraction
) -> Fraction:
    """Exact rational mass captured by the unit square at (cx, cy, t)."""
    hps = unit_square_halfplanes(cx, cy, t)
    h = half_width_h(t)
    xmin, xmax = cx - h, cx + h
    ymin, ymax = cy - h, cy + h
    total = Fraction(0)
    for r in rects:
        if r.x1 <= xmin or r.x0 >= xmax or r.y1 <= ymin or r.y0 >= ymax:
            continue
        # Fast full-containment check on the 4 corners.
        if (
            r.x0 >= xmin
            and r.x1 <= xmax
            and r.y0 >= ymin
            and r.y1 <= ymax
            and all(
                a * x + b * y <= c
                for a, b, c in hps
                for x in (r.x0, r.x1)
                for y in (r.y0, r.y1)
            )
        ):
            total += r.mass
            continue
        area = clip_rect_exact(r, hps)
        if area > 0:
            total += r.density * area
    return total


def exact_capture_octagon(
    rects: Sequence[Rect],
    cx: Fraction,
    cy: Fraction,
    t0: Fraction,
    eps: Fraction,
) -> Fraction:
    """Exact rational mass captured by the common octagon at (cx, cy, t0, eps)."""
    hps = common_octagon_halfplanes(cx, cy, t0, eps)
    rad = Fraction(3, 4)  # > sqrt(2)/2
    xmin, xmax = cx - rad, cx + rad
    ymin, ymax = cy - rad, cy + rad
    total = Fraction(0)
    for r in rects:
        if r.x1 <= xmin or r.x0 >= xmax or r.y1 <= ymin or r.y0 >= ymax:
            continue
        if all(
            a * x + b * y <= c
            for a, b, c in hps
            for x in (r.x0, r.x1)
            for y in (r.y0, r.y1)
        ):
            total += r.mass
            continue
        area = clip_rect_exact(r, hps)
        if area > 0:
            total += r.density * area
    return total


def _clip_rect_float(
    x0: float,
    y0: float,
    x1: float,
    y1: float,
    hps: Sequence[tuple[float, float, float]],
) -> float:
    poly = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    for a, b, c in hps:
        out: list[tuple[float, float]] = []
        n = len(poly)
        for i in range(n):
            p1 = poly[i]
            p2 = poly[(i + 1) % n]
            v1 = a * p1[0] + b * p1[1] - c
            v2 = a * p2[0] + b * p2[1] - c
            if v1 <= 0.0 and v2 <= 0.0:
                out.append(p2)
            elif v1 <= 0.0 < v2:
                t = v1 / (v1 - v2)
                out.append((p1[0] + t * (p2[0] - p1[0]), p1[1] + t * (p2[1] - p1[1])))
            elif v2 <= 0.0 < v1:
                t = v1 / (v1 - v2)
                out.append((p1[0] + t * (p2[0] - p1[0]), p1[1] + t * (p2[1] - p1[1])))
                out.append(p2)
        poly = out
        if len(poly) < 3:
            return 0.0
    acc = 0.0
    n = len(poly)
    for i in range(n):
        x_a, y_a = poly[i]
        x_b, y_b = poly[(i + 1) % n]
        acc += x_a * y_b - x_b * y_a
    return abs(acc) * 0.5


def float_capture_unit_square(
    frects: Sequence[tuple[float, float, float, float, float, float]],
    cx: float,
    cy: float,
    t: float,
) -> float:
    """Fast float approximation of unit-square capture for candidate search only."""
    d = 1.0 + t * t
    c = (1.0 - t * t) / d
    s = (2.0 * t) / d
    h = 0.5 * (c + s)
    xmin, xmax = cx - h, cx + h
    ymin, ymax = cy - h, cy + h
    u0 = c * cx + s * cy
    v0 = -s * cx + c * cy
    hps = (
        (c, s, 0.5 + u0),
        (-c, -s, 0.5 - u0),
        (-s, c, 0.5 + v0),
        (s, -c, 0.5 - v0),
    )
    total = 0.0
    for x0, y0, x1, y1, mass, dens in frects:
        if x1 <= xmin or x0 >= xmax or y1 <= ymin or y0 >= ymax:
            continue
        if (
            c * x1 + s * y1 <= 0.5 + u0
            and -c * x0 - s * y0 <= 0.5 - u0
            and -s * x0 + c * y1 <= 0.5 + v0
            and s * x1 - c * y0 <= 0.5 - v0
        ):
            total += mass
            continue
        area = _clip_rect_float(x0, y0, x1, y1, hps)
        if area > 0.0:
            total += dens * area
    return total


def search_weak_poses(
    rects: Sequence[Rect], side: Fraction, seed: int = 1226, samples: int = 400
) -> list[tuple[float, float, float, float]]:
    """Heuristic search for low-capture legal unit-square poses in [L/2, L-h(t)]^2."""
    frects = [
        (float(r.x0), float(r.y0), float(r.x1), float(r.y1), float(r.mass), float(r.density))
        for r in rects
    ]
    rng = random.Random(seed)
    side_f = float(side)
    t_max = math.sqrt(2.0) - 1.0
    candidates: list[tuple[float, float, float, float]] = []

    # Include structured corner/wall/45-deg poses plus random samples.
    for t in (0.0, 0.05, 0.1, 0.2, 0.3, t_max - 1e-9):
        h = (1.0 + 2.0 * t - t * t) / (2.0 * (1.0 + t * t))
        lo = side_f * 0.5
        hi = side_f - h
        for cx in (lo, hi, 0.5 * (lo + hi)):
            for cy in (lo, hi, 0.5 * (lo + hi)):
                val = float_capture_unit_square(frects, cx, cy, t)
                candidates.append((val, cx, cy, t))

    for _ in range(samples):
        t = rng.uniform(0.0, t_max)
        h = (1.0 + 2.0 * t - t * t) / (2.0 * (1.0 + t * t))
        lo = side_f * 0.5
        hi = side_f - h
        cx = rng.uniform(lo, hi)
        cy = rng.uniform(lo, hi)
        val = float_capture_unit_square(frects, cx, cy, t)
        candidates.append((val, cx, cy, t))

    candidates.sort(key=lambda x: x[0])

    # Local coordinate descent from top 12 candidates.
    refined: list[tuple[float, float, float, float]] = []
    for val, cx, cy, t in candidates[:12]:
        step_xy = 0.05
        step_t = 0.02
        for _ in range(18):
            improved = False
            for dcx, dcy, dt in (
                (step_xy, 0.0, 0.0),
                (-step_xy, 0.0, 0.0),
                (0.0, step_xy, 0.0),
                (0.0, -step_xy, 0.0),
                (0.0, 0.0, step_t),
                (0.0, 0.0, -step_t),
            ):
                nt = min(max(0.0, t + dt), t_max)
                h = (1.0 + 2.0 * nt - nt * nt) / (2.0 * (1.0 + nt * nt))
                lo = side_f * 0.5
                hi = side_f - h
                ncx = min(max(lo, cx + dcx), hi)
                ncy = min(max(lo, cy + dcy), hi)
                nv = float_capture_unit_square(frects, ncx, ncy, nt)
                if nv < val:
                    val, cx, cy, t = nv, ncx, ncy, nt
                    improved = True
            if not improved:
                step_xy *= 0.5
                step_t *= 0.5
        refined.append((val, cx, cy, t))

    refined.sort(key=lambda x: x[0])
    return refined
