#!/usr/bin/env python3
"""Clean-room exact rational, outward-interval, number-field, and 2D polygon geometry engine.

Written strictly before downloading or reading any file from DrTorkal-s17-submission.zip.
Pure Python 3.14 standard library only (fractions.Fraction, math.isqrt).
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from fractions import Fraction
from typing import Sequence


# ---------- Exact outward-rounded rational interval arithmetic ----------

def _sqrt_bounds(x: Fraction, prec_bits: int = 100) -> tuple[Fraction, Fraction]:
    """Rigorous rational lower and upper bounds for sqrt(x), x >= 0."""
    if x < 0:
        raise ValueError(f"sqrt of negative rational: {x}")
    if x == 0:
        return Fraction(0), Fraction(0)
    a, b = x.numerator, x.denominator
    # x = (a * b * 2^(2k)) / (b * 2^k)^2
    k = prec_bits
    scaled = (a * b) << (2 * k)
    r = math.isqrt(scaled)
    den = b << k
    lo = Fraction(r, den)
    hi = lo if r * r == scaled else Fraction(r + 1, den)
    return lo, hi


def _factorial_list(n: int) -> list[int]:
    out = [1]
    for i in range(1, n + 1):
        out.append(out[-1] * i)
    return out


_FACT = _factorial_list(80)


def _sin_point_bounds(x: Fraction, terms: int = 22) -> tuple[Fraction, Fraction]:
    """Rigorous bounds on sin(x) for |x| <= 4 using alternating Taylor series."""
    if abs(x) > 4:
        raise ValueError(f"|x|={abs(x)} exceeds Taylor range 4")
    if x == 0:
        return Fraction(0), Fraction(0)
    s = Fraction(0)
    xp = x
    x2 = x * x
    for k in range(terms):
        term = xp / _FACT[2 * k + 1]
        if k % 2 == 1:
            term = -term
        s += term
        xp *= x2
    # Remainder bounded by |x|^(2*terms + 1) / (2*terms + 1)! (actually even tighter when |x| <= 4,
    # since |x|^2 / ((2k+2)(2k+3)) < 16 / (46*47) < 0.01, so alternating series theorem applies!)
    rem = abs(xp) / _FACT[2 * terms + 1]
    return s - rem, s + rem


def _cos_point_bounds(x: Fraction, terms: int = 22) -> tuple[Fraction, Fraction]:
    """Rigorous bounds on cos(x) for |x| <= 4 using alternating Taylor series."""
    if abs(x) > 4:
        raise ValueError(f"|x|={abs(x)} exceeds Taylor range 4")
    if x == 0:
        return Fraction(1), Fraction(1)
    s = Fraction(0)
    xp = Fraction(1)
    x2 = x * x
    for k in range(terms):
        term = xp / _FACT[2 * k]
        if k % 2 == 1:
            term = -term
        s += term
        xp *= x2
    rem = abs(xp) / _FACT[2 * terms]
    return s - rem, s + rem


def _atan_small_bounds(x: Fraction, terms: int = 35) -> tuple[Fraction, Fraction]:
    """Rigorous bounds on atan(x) for |x| <= 1/2 using alternating Taylor series."""
    if abs(x) > Fraction(1, 2):
        raise ValueError("atan_small requires |x| <= 1/2")
    s = Fraction(0)
    xp = x
    x2 = x * x
    for k in range(terms):
        term = xp / (2 * k + 1)
        if k % 2 == 1:
            term = -term
        s += term
        xp *= x2
    rem = abs(xp) / (2 * terms + 1)
    return s - rem, s + rem


def pi_iv(terms: int = 35) -> Iv:
    """Machin's formula pi = 16*atan(1/5) - 4*atan(1/239) in exact outward rational intervals."""
    a5 = Iv(*_atan_small_bounds(Fraction(1, 5), terms=terms))
    a239 = Iv(*_atan_small_bounds(Fraction(1, 239), terms=terms))
    return a5 * Iv.const(16) - a239 * Iv.const(4)


def outward_round(x: Fraction, max_den_bits: int) -> tuple[Fraction, Fraction]:
    """Round x outward to dyadic rationals with denominator 2^max_den_bits."""
    scale = 1 << max_den_bits
    q, r = divmod(x.numerator * scale, x.denominator)
    lo = Fraction(q, scale)
    hi = lo if r == 0 else Fraction(q + 1, scale)
    return lo, hi


@dataclass(frozen=True)
class Iv:
    lo: Fraction
    hi: Fraction

    def __post_init__(self) -> None:
        if self.lo > self.hi:
            raise ValueError(f"Empty interval: [{self.lo}, {self.hi}]")

    @staticmethod
    def const(v: int | Fraction) -> Iv:
        f = Fraction(v)
        return Iv(f, f)

    def width(self) -> Fraction:
        return self.hi - self.lo

    def mid(self) -> Fraction:
        return (self.lo + self.hi) / 2

    def contains(self, x: int | Fraction) -> bool:
        f = Fraction(x)
        return self.lo <= f <= self.hi

    def tighten_bits(self, bits: int = 128) -> Iv:
        lo = outward_round(self.lo, bits)[0] if self.lo.denominator.bit_length() > bits else self.lo
        hi = outward_round(self.hi, bits)[1] if self.hi.denominator.bit_length() > bits else self.hi
        return Iv(lo, hi)

    def __neg__(self) -> Iv:
        return Iv(-self.hi, -self.lo)

    def __add__(self, other: Iv) -> Iv:
        return Iv(self.lo + other.lo, self.hi + other.hi)

    def __sub__(self, other: Iv) -> Iv:
        return Iv(self.lo - other.hi, self.hi - other.lo)

    def __mul__(self, other: Iv) -> Iv:
        p = (self.lo * other.lo, self.lo * other.hi, self.hi * other.lo, self.hi * other.hi)
        return Iv(min(p), max(p))

    def __truediv__(self, other: Iv) -> Iv:
        if other.lo <= 0 <= other.hi:
            raise ZeroDivisionError(f"Interval division by zero-containing {other}")
        inv = Iv(Fraction(1) / other.hi, Fraction(1) / other.lo)
        return self * inv

    def abs(self) -> Iv:
        if self.lo >= 0:
            return self
        if self.hi <= 0:
            return -self
        return Iv(Fraction(0), max(-self.lo, self.hi))

    def sq(self) -> Iv:
        if self.lo >= 0:
            return Iv(self.lo * self.lo, self.hi * self.hi)
        if self.hi <= 0:
            return Iv(self.hi * self.hi, self.lo * self.lo)
        m = max(-self.lo, self.hi)
        return Iv(Fraction(0), m * m)

    def sqrt(self, prec_bits: int = 100) -> Iv:
        if self.lo < 0:
            raise ValueError(f"sqrt of interval containing negatives: {self}")
        lo = _sqrt_bounds(self.lo, prec_bits)[0]
        hi = _sqrt_bounds(self.hi, prec_bits)[1]
        return Iv(lo, hi)

    def sin(self, terms: int = 20) -> Iv:
        """Rigorous enclosure of sin(x) for x in [-pi/2, pi] (or any subinterval of [-4, 4])."""
        pi = pi_iv()
        half_pi = pi * Iv.const(Fraction(1, 2))
        if self.lo < -4 or self.hi > 4:
            raise ValueError("sin interval outside [-4, 4]")
        a_lo, a_hi = _sin_point_bounds(self.lo, terms)
        b_lo, b_hi = _sin_point_bounds(self.hi, terms)
        lo = min(a_lo, b_lo)
        hi = max(a_hi, b_hi)
        # Check if critical points -pi/2 or +pi/2 might lie in [self.lo, self.hi]
        if self.lo <= half_pi.hi and self.hi >= half_pi.lo:
            hi = Fraction(1)
        if self.lo <= -half_pi.lo and self.hi >= -half_pi.hi:
            lo = Fraction(-1)
        # Also check +/- 3*pi/2 if reachable (3*pi/2 > 4.71 > 4, not in [-4, 4])
        return Iv(max(Fraction(-1), lo), min(Fraction(1), hi))

    def cos(self, terms: int = 20) -> Iv:
        """Rigorous enclosure of cos(x) for x in [-4, 4]."""
        pi = pi_iv()
        if self.lo < -4 or self.hi > 4:
            raise ValueError("cos interval outside [-4, 4]")
        a_lo, a_hi = _cos_point_bounds(self.lo, terms)
        b_lo, b_hi = _cos_point_bounds(self.hi, terms)
        lo = min(a_lo, b_lo)
        hi = max(a_hi, b_hi)
        if self.lo <= 0 <= self.hi:
            hi = Fraction(1)
        if self.lo <= pi.hi and self.hi >= pi.lo:
            lo = Fraction(-1)
        if self.lo <= -pi.lo and self.hi >= -pi.hi:
            lo = Fraction(-1)
        return Iv(max(Fraction(-1), lo), min(Fraction(1), hi))

    def tan(self, terms: int = 20) -> Iv:
        return self.sin(terms) / self.cos(terms)


# ---------- Exact & Interval Square Packing SAT Verifier ----------

def verify_packing_exact(
    side: Fraction,
    poses: Sequence[tuple[Fraction, Fraction, Fraction, Fraction]],
) -> dict:
    """Exact rational SAT + wall + unit-circle verifier for unit-square packings.

    poses: list of (x, y, c, s) with center (x, y) and orientation (c, s) = (cos, sin).
    """
    n = len(poses)
    non_unit: list[int] = []
    wall_violations: list[dict] = []
    wall_contacts = 0
    min_wall_margin: Fraction | None = None

    for i, (x, y, c, s) in enumerate(poses):
        if c * c + s * s != 1:
            non_unit.append(i)
        h = (abs(c) + abs(s)) / 2
        margins = [x - h, side - x - h, y - h, side - y - h]
        for w_idx, m in enumerate(margins):
            if min_wall_margin is None or m < min_wall_margin:
                min_wall_margin = m
            if m < 0:
                wall_violations.append({"square": i, "wall": w_idx, "margin": str(m)})
            elif m == 0:
                wall_contacts += 1

    pair_violations: list[dict] = []
    pair_contacts = 0
    min_pair_margin: Fraction | None = None

    for i in range(n):
        xi, yi, ci, si = poses[i]
        for j in range(i + 1, n):
            xj, yj, cj, sj = poses[j]
            dx, dy = xj - xi, yj - yi
            normals = [(ci, si), (-si, ci), (cj, sj), (-sj, cj)]
            best_gap: Fraction | None = None
            for ux, uy in normals:
                proj = abs(dx * ux + dy * uy)
                hi = (abs(ci * ux + si * uy) + abs(-si * ux + ci * uy)) / 2
                hj = (abs(cj * ux + sj * uy) + abs(-sj * ux + cj * uy)) / 2
                gap = proj - hi - hj
                if best_gap is None or gap > best_gap:
                    best_gap = gap
            assert best_gap is not None
            if min_pair_margin is None or best_gap < min_pair_margin:
                min_pair_margin = best_gap
            if best_gap < 0:
                pair_violations.append({"i": i, "j": j, "margin": str(best_gap)})
            elif best_gap == 0:
                pair_contacts += 1

    valid = (not non_unit) and (not wall_violations) and (not pair_violations)
    return {
        "n": n,
        "valid": valid,
        "non_unit_indices": non_unit,
        "wall_checks": 4 * n,
        "wall_violations": wall_violations,
        "wall_contacts": wall_contacts,
        "min_wall_margin": str(min_wall_margin) if min_wall_margin is not None else None,
        "pair_checks": n * (n - 1) // 2,
        "pair_violations": pair_violations,
        "pair_contacts": pair_contacts,
        "min_pair_margin": str(min_pair_margin) if min_pair_margin is not None else None,
    }


def verify_packing_interval(
    side: Iv,
    poses: Sequence[tuple[Iv, Iv, Iv, Iv]],
) -> dict:
    """Outward-interval SAT + wall + unit-circle verifier."""
    n = len(poses)
    non_unit: list[int] = []
    wall_definite_fail: list[dict] = []
    wall_ambiguous: list[dict] = []
    pair_definite_fail: list[dict] = []
    pair_ambiguous: list[dict] = []
    one = Iv.const(1)
    half = Iv.const(Fraction(1, 2))

    for i, (x, y, c, s) in enumerate(poses):
        norm2 = c.sq() + s.sq()
        if not norm2.contains(1):
            non_unit.append(i)
        h = (c.abs() + s.abs()) * half
        margins = [x - h, side - x - h, y - h, side - y - h]
        for w_idx, m in enumerate(margins):
            if m.hi < 0:
                wall_definite_fail.append({"square": i, "wall": w_idx, "hi": float(m.hi)})
            elif m.lo < 0:
                wall_ambiguous.append(
                    {"square": i, "wall": w_idx, "lo": float(m.lo), "hi": float(m.hi)}
                )

    for i in range(n):
        xi, yi, ci, si = poses[i]
        for j in range(i + 1, n):
            xj, yj, cj, sj = poses[j]
            dx, dy = xj - xi, yj - yi
            normals = [(ci, si), (-si, ci), (cj, sj), (-sj, cj)]
            best_lo: Fraction | None = None
            best_hi: Fraction | None = None
            for ux, uy in normals:
                proj = (dx * ux + dy * uy).abs()
                hi_ext = ((ci * ux + si * uy).abs() + (-si * ux + ci * uy).abs()) * half
                hj_ext = ((cj * ux + sj * uy).abs() + (-sj * ux + cj * uy).abs()) * half
                gap = proj - hi_ext - hj_ext
                if best_lo is None or gap.lo > best_lo:
                    best_lo = gap.lo
                if best_hi is None or gap.hi > best_hi:
                    best_hi = gap.hi
            assert best_lo is not None and best_hi is not None
            if best_hi < 0:
                pair_definite_fail.append({"i": i, "j": j, "hi": float(best_hi)})
            elif best_lo < 0:
                pair_ambiguous.append(
                    {"i": i, "j": j, "lo": float(best_lo), "hi": float(best_hi)}
                )

    certified_strict_or_contact = (
        not non_unit
        and not wall_definite_fail
        and not wall_ambiguous
        and not pair_definite_fail
        and not pair_ambiguous
    )
    return {
        "n": n,
        "certified_valid": certified_strict_or_contact,
        "non_unit_indices": non_unit,
        "wall_definite_fail": wall_definite_fail,
        "wall_ambiguous_count": len(wall_ambiguous),
        "pair_definite_fail": pair_definite_fail,
        "pair_ambiguous_count": len(pair_ambiguous),
    }


# ---------- Exact Number-Field Arithmetic Q[alpha]/(Q(alpha)) ----------

class NumberField:
    """Exact arithmetic in Q(alpha) = Q[x]/(minpoly(x)) with real root enclosure."""

    def __init__(self, minpoly_asc: Sequence[int], root_lo: Fraction, root_hi: Fraction) -> None:
        self.minpoly = [Fraction(c) for c in minpoly_asc]
        while self.minpoly and self.minpoly[-1] == 0:
            self.minpoly.pop()
        self.deg = len(self.minpoly) - 1
        self.root_lo = root_lo
        self.root_hi = root_hi
        self._fa = self._eval_poly_pt(self.minpoly, root_lo)
        self._fb = self._eval_poly_pt(self.minpoly, root_hi)
        if self._fa * self._fb >= 0:
            raise ValueError("minpoly does not change sign on [root_lo, root_hi]")

    @staticmethod
    def _eval_poly_pt(p: Sequence[Fraction], x: Fraction) -> Fraction:
        acc = Fraction(0)
        for c in reversed(p):
            acc = acc * x + c
        return acc

    @staticmethod
    def _eval_poly_iv(p: Sequence[Fraction], x: Iv) -> Iv:
        acc = Iv.const(0)
        for c in reversed(p):
            acc = acc * x + Iv.const(c)
        return acc

    def refine(self, steps: int = 40) -> None:
        a, b = self.root_lo, self.root_hi
        fa = self._fa
        for _ in range(steps):
            m = (a + b) / 2
            fm = self._eval_poly_pt(self.minpoly, m)
            if fm == 0:
                a = b = m
                break
            if (fa > 0) == (fm > 0):
                a, fa = m, fm
            else:
                b = m
        self.root_lo, self.root_hi, self._fa = a, b, fa

    def reduce(self, p: list[Fraction]) -> list[Fraction]:
        rem = list(p)
        while rem and rem[-1] == 0:
            rem.pop()
        lb = self.minpoly[-1]
        while len(rem) - 1 >= self.deg:
            shift = len(rem) - 1 - self.deg
            coeff = rem[-1] / lb
            for i in range(self.deg + 1):
                rem[shift + i] -= coeff * self.minpoly[i]
            while rem and rem[-1] == 0:
                rem.pop()
        return rem

    def add(self, a: Sequence[Fraction], b: Sequence[Fraction]) -> list[Fraction]:
        n = max(len(a), len(b))
        r = [(a[i] if i < len(a) else Fraction(0)) + (b[i] if i < len(b) else Fraction(0)) for i in range(n)]
        return self.reduce(r)

    def sub(self, a: Sequence[Fraction], b: Sequence[Fraction]) -> list[Fraction]:
        n = max(len(a), len(b))
        r = [(a[i] if i < len(a) else Fraction(0)) - (b[i] if i < len(b) else Fraction(0)) for i in range(n)]
        return self.reduce(r)

    def mul(self, a: Sequence[Fraction], b: Sequence[Fraction]) -> list[Fraction]:
        if not a or not b:
            return []
        r = [Fraction(0)] * (len(a) + len(b) - 1)
        for i, ai in enumerate(a):
            if ai:
                for j, bj in enumerate(b):
                    r[i + j] += ai * bj
        return self.reduce(r)

    def sign(self, a: Sequence[Fraction]) -> int:
        """Exact sign (-1, 0, +1) of a(alpha), assuming minpoly is irreducible over Q."""
        r = self.reduce(list(a))
        if not r:
            return 0
        for _ in range(15):
            iv = self._eval_poly_iv(r, Iv(self.root_lo, self.root_hi))
            if iv.lo > 0:
                return 1
            if iv.hi < 0:
                return -1
            self.refine(50)
        raise RuntimeError("Failed to determine sign of nonzero number-field element")

    def nf_abs(self, a: Sequence[Fraction]) -> list[Fraction]:
        s = self.sign(a)
        if s < 0:
            return [-c for c in a]
        return list(a)


def verify_packing_nf(
    nf: NumberField,
    side_nf: Sequence[Fraction],
    poses_nf: Sequence[tuple[Sequence[Fraction], Sequence[Fraction], Sequence[Fraction], Sequence[Fraction]]],
) -> dict:
    """Exact algebraic SAT + wall + unit-circle verifier in Q(alpha)."""
    n = len(poses_nf)
    one = [Fraction(1)]
    half = [Fraction(1, 2)]
    non_unit: list[int] = []
    wall_violations: list[dict] = []
    wall_exact_contacts = 0
    pair_violations: list[dict] = []
    pair_exact_contacts = 0

    for i, (x, y, c, s) in enumerate(poses_nf):
        norm_err = nf.sub(nf.add(nf.mul(c, c), nf.mul(s, s)), one)
        if norm_err:
            non_unit.append(i)
        h = nf.mul(half, nf.add(nf.nf_abs(c), nf.nf_abs(s)))
        margins = [
            nf.sub(x, h),
            nf.sub(nf.sub(side_nf, x), h),
            nf.sub(y, h),
            nf.sub(nf.sub(side_nf, y), h),
        ]
        for w_idx, m in enumerate(margins):
            sg = nf.sign(m)
            if sg < 0:
                wall_violations.append({"square": i, "wall": w_idx})
            elif sg == 0:
                wall_exact_contacts += 1

    for i in range(n):
        xi, yi, ci, si = poses_nf[i]
        neg_si = [-v for v in si]
        for j in range(i + 1, n):
            xj, yj, cj, sj = poses_nf[j]
            neg_sj = [-v for v in sj]
            dx = nf.sub(xj, xi)
            dy = nf.sub(yj, yi)
            normals = [(ci, si), (neg_si, ci), (cj, sj), (neg_sj, cj)]
            best_sign = -1
            for ux, uy in normals:
                proj = nf.nf_abs(nf.add(nf.mul(dx, ux), nf.mul(dy, uy)))
                hi = nf.mul(
                    half,
                    nf.add(
                        nf.nf_abs(nf.add(nf.mul(ci, ux), nf.mul(si, uy))),
                        nf.nf_abs(nf.add(nf.mul(neg_si, ux), nf.mul(ci, uy))),
                    ),
                )
                hj = nf.mul(
                    half,
                    nf.add(
                        nf.nf_abs(nf.add(nf.mul(cj, ux), nf.mul(sj, uy))),
                        nf.nf_abs(nf.add(nf.mul(neg_sj, ux), nf.mul(cj, uy))),
                    ),
                )
                gap = nf.sub(nf.sub(proj, hi), hj)
                sg = nf.sign(gap)
                if sg > best_sign:
                    best_sign = sg
                    if best_sign == 1:
                        break
            if best_sign < 0:
                pair_violations.append({"i": i, "j": j})
            elif best_sign == 0:
                pair_exact_contacts += 1

    return {
        "n": n,
        "valid": (not non_unit) and (not wall_violations) and (not pair_violations),
        "non_unit_indices": non_unit,
        "wall_checks": 4 * n,
        "wall_violations": wall_violations,
        "wall_exact_contacts": wall_exact_contacts,
        "pair_checks": n * (n - 1) // 2,
        "pair_violations": pair_violations,
        "pair_exact_contacts": pair_exact_contacts,
    }


# ---------- Exact 2D Convex Polygon, Strip-Sweep Cover, and Capacity-1 Verifier ----------

Point = tuple[Fraction, Fraction]
Polygon = list[Point]


def cross(o: Point, a: Point, b: Point) -> Fraction:
    return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])


def poly_area(poly: Sequence[Point]) -> Fraction:
    if len(poly) < 3:
        return Fraction(0)
    acc = Fraction(0)
    n = len(poly)
    for i in range(n):
        x1, y1 = poly[i]
        x2, y2 = poly[(i + 1) % n]
        acc += x1 * y2 - x2 * y1
    return acc / 2


def poly_ensure_ccw(poly: Sequence[Point]) -> Polygon:
    pts = list(poly)
    if poly_area(pts) < 0:
        pts.reverse()
    return pts


def poly_clip_halfplane(poly: Sequence[Point], a: Fraction, b: Fraction, c: Fraction) -> Polygon:
    """Clip convex polygon to half-plane a*x + b*y <= c."""
    if not poly:
        return []
    out: Polygon = []
    n = len(poly)
    for i in range(n):
        p1 = poly[i]
        p2 = poly[(i + 1) % n]
        v1 = a * p1[0] + b * p1[1] - c
        v2 = a * p2[0] + b * p2[1] - c
        in1 = v1 <= 0
        in2 = v2 <= 0
        if in1:
            out.append(p1)
        if in1 != in2:
            t = v1 / (v1 - v2)
            ix = p1[0] + t * (p2[0] - p1[0])
            iy = p1[1] + t * (p2[1] - p1[1])
            out.append((ix, iy))
    # Deduplicate consecutive identical vertices
    clean: Polygon = []
    for p in out:
        if not clean or p != clean[-1]:
            clean.append(p)
    if len(clean) > 1 and clean[0] == clean[-1]:
        clean.pop()
    return clean


def poly_diameter_sq(poly: Sequence[Point]) -> Fraction:
    best = Fraction(0)
    n = len(poly)
    for i in range(n):
        x1, y1 = poly[i]
        for j in range(i + 1, n):
            x2, y2 = poly[j]
            d2 = (x2 - x1) ** 2 + (y2 - y1) ** 2
            if d2 > best:
                best = d2
    return best


def _seg_intersect_x(p1: Point, p2: Point, q1: Point, q2: Point) -> Fraction | None:
    """Return x-coordinate of intersection of closed segments p1-p2 and q1-q2 if non-parallel."""
    dx1, dy1 = p2[0] - p1[0], p2[1] - p1[1]
    dx2, dy2 = q2[0] - q1[0], q2[1] - q1[1]
    det = dx1 * dy2 - dy1 * dx2
    if det == 0:
        return None
    rx, ry = q1[0] - p1[0], q1[1] - p1[1]
    t = (rx * dy2 - ry * dx2) / det
    u = (rx * dy1 - ry * dx1) / det
    if 0 <= t <= 1 and 0 <= u <= 1:
        return p1[0] + t * dx1
    return None


def _poly_y_slice(poly: Sequence[Point], x: Fraction) -> tuple[Fraction, Fraction] | None:
    """Exact [y_min, y_max] intersection of convex polygon with vertical line X = x."""
    ys: list[Fraction] = []
    n = len(poly)
    for i in range(n):
        p1 = poly[i]
        p2 = poly[(i + 1) % n]
        if p1[0] == x and p2[0] == x:
            ys.append(p1[1])
            ys.append(p2[1])
        elif (p1[0] <= x <= p2[0]) or (p2[0] <= x <= p1[0]):
            if p1[0] != p2[0]:
                t = (x - p1[0]) / (p2[0] - p1[0])
                ys.append(p1[1] + t * (p2[1] - p1[1]))
    if not ys:
        return None
    return min(ys), max(ys)


def verify_cover_exact(
    box: tuple[Fraction, Fraction, Fraction, Fraction],
    cells: Sequence[Sequence[Point]],
) -> dict:
    """Exact vertical-strip sweep deciding whether union(cells) covers closed box [x0,x1]x[y0,y1].

    Returns covered=True or an exact rational uncovered witness point (wx, wy).
    """
    x0, y0, x1, y1 = box
    # Collect all segments (box edges + all cell edges)
    segs: list[tuple[Point, Point]] = [
        ((x0, y0), (x1, y0)),
        ((x1, y0), (x1, y1)),
        ((x1, y1), (x0, y1)),
        ((x0, y1), (x0, y0)),
    ]
    xs: set[Fraction] = {x0, x1}
    norm_cells = [poly_ensure_ccw(c) for c in cells]
    for poly in norm_cells:
        m = len(poly)
        for i in range(m):
            p1 = poly[i]
            p2 = poly[(i + 1) % m]
            segs.append((p1, p2))
            if x0 <= p1[0] <= x1:
                xs.add(p1[0])

    # Pairwise segment intersections (only those within [x0, x1])
    ns = len(segs)
    for i in range(ns):
        a1, a2 = segs[i]
        ax_lo, ax_hi = (a1[0], a2[0]) if a1[0] <= a2[0] else (a2[0], a1[0])
        if ax_hi < x0 or ax_lo > x1:
            continue
        for j in range(i + 1, ns):
            b1, b2 = segs[j]
            bx_lo, bx_hi = (b1[0], b2[0]) if b1[0] <= b2[0] else (b2[0], b1[0])
            if bx_hi < ax_lo or bx_lo > ax_hi:
                continue
            ix = _seg_intersect_x(a1, a2, b1, b2)
            if ix is not None and x0 <= ix <= x1:
                xs.add(ix)

    sorted_xs = sorted(xs)
    strips_checked = 0
    for k in range(len(sorted_xs) - 1):
        xa, xb = sorted_xs[k], sorted_xs[k + 1]
        if xa == xb:
            continue
        xm = (xa + xb) / 2
        strips_checked += 1
        intervals: list[tuple[Fraction, Fraction]] = []
        for poly in norm_cells:
            sl = _poly_y_slice(poly, xm)
            if sl is not None:
                lo = max(y0, sl[0])
                hi = min(y1, sl[1])
                if lo <= hi:
                    intervals.append((lo, hi))
        if not intervals:
            return {
                "covered": False,
                "strips_checked": strips_checked,
                "uncovered_witness": [str(xm), str((y0 + y1) / 2)],
            }
        intervals.sort()
        cur_lo, cur_hi = intervals[0]
        if cur_lo > y0:
            return {
                "covered": False,
                "strips_checked": strips_checked,
                "uncovered_witness": [str(xm), str((y0 + cur_lo) / 2)],
            }
        for lo, hi in intervals[1:]:
            if lo > cur_hi:
                return {
                    "covered": False,
                    "strips_checked": strips_checked,
                    "uncovered_witness": [str(xm), str((cur_hi + lo) / 2)],
                }
            if hi > cur_hi:
                cur_hi = hi
        if cur_hi < y1:
            return {
                "covered": False,
                "strips_checked": strips_checked,
                "uncovered_witness": [str(xm), str((cur_hi + y1) / 2)],
            }

    return {
        "covered": True,
        "num_cells": len(norm_cells),
        "critical_x_count": len(sorted_xs),
        "strips_checked": strips_checked,
    }


def _poly_diff_support_iv(
    poly1: Sequence[Point], poly2: Sequence[Point], ux: Iv, uy: Iv
) -> Iv:
    """Rigorous translation-invariant enclosure of {(p2 - p1) . u : p1 in poly1, p2 in poly2}."""
    lo: Fraction | None = None
    hi: Fraction | None = None
    for x1, y1 in poly1:
        for x2, y2 in poly2:
            v = Iv.const(x2 - x1) * ux + Iv.const(y2 - y1) * uy
            if lo is None or v.lo < lo:
                lo = v.lo
            if hi is None or v.hi > hi:
                hi = v.hi
    assert lo is not None and hi is not None
    return Iv(lo, hi)


def verify_cell_capacity_one(
    container_side: Fraction,
    cell: Sequence[Point],
    max_depth: int = 12,
    strict: bool = False,
) -> dict:
    """Certify that at most one unit square in [0, container_side]^2 has center in `cell`.

    First tries exact diameter < 1; otherwise runs exact outward-interval branch-and-bound
    over (theta_1, theta_2) in [0, pi/2]^2 with wall-clipped subpolygons of `cell`.
    If strict=False, checks interior-disjoint squares (gap >= 0 impossible => max gap < 0).
    """
    poly = poly_ensure_ccw(cell)
    d2 = poly_diameter_sq(poly)
    if d2 < 1:
        return {
            "capacity_le_1": True,
            "method": "diameter_lt_1",
            "diameter_sq": str(d2),
            "diameter_float": math.sqrt(float(d2)),
        }

    # Exact outward-interval B&B over (theta1, theta2) in [0, pi/2]^2, using symmetry theta1 <= theta2
    pi = pi_iv(terms=18)
    half_pi = pi * Iv.const(Fraction(1, 2))
    # Slightly widen upper endpoint to exact rational >= pi/2 so [0, hi_q] covers [0, pi/2]
    hi_q = outward_round(half_pi.hi, 32)[1]
    half = Iv.const(Fraction(1, 2))

    # Stack items: (t1_lo, t1_hi, t2_lo, t2_hi, depth)
    stack: list[tuple[Fraction, Fraction, Fraction, Fraction, int]] = [
        (Fraction(0), hi_q, Fraction(0), hi_q, 0)
    ]
    leaves_pruned = 0
    nodes_visited = 0

    def wall_clip(p: Polygon, t_iv: Iv) -> Polygon:
        # Min of (cos t + sin t)/2 on [t_lo, t_hi] subset [0, pi/2] is at endpoints (concave!)
        c_lo, _ = _cos_point_bounds(t_iv.lo, terms=14)
        s_lo, _ = _sin_point_bounds(t_iv.lo, terms=14)
        c_hi, _ = _cos_point_bounds(min(t_iv.hi, half_pi.hi), terms=14)
        s_hi, _ = _sin_point_bounds(min(t_iv.hi, half_pi.hi), terms=14)
        h_min = min(c_lo + s_lo, c_hi + s_hi) / 2
        # Round h_min down to clean dyadic to keep denominators small and sound (outer clip!)
        h_min_r = outward_round(h_min, 24)[0]
        q = poly_clip_halfplane(p, Fraction(-1), Fraction(0), -h_min_r)
        q = poly_clip_halfplane(q, Fraction(1), Fraction(0), container_side - h_min_r)
        q = poly_clip_halfplane(q, Fraction(0), Fraction(-1), -h_min_r)
        q = poly_clip_halfplane(q, Fraction(0), Fraction(1), container_side - h_min_r)
        return q

    while stack:
        t1a, t1b, t2a, t2b, depth = stack.pop()
        if t1a > t2b:
            continue
        nodes_visited += 1
        I1 = Iv(t1a, t1b)
        I2 = Iv(t2a, t2b)
        P1 = wall_clip(poly, I1)
        if not P1:
            leaves_pruned += 1
            continue
        P2 = wall_clip(poly, I2)
        if not P2:
            leaves_pruned += 1
            continue

        c1, s1 = I1.cos(terms=14).tighten_bits(48), I1.sin(terms=14).tighten_bits(48)
        c2, s2 = I2.cos(terms=14).tighten_bits(48), I2.sin(terms=14).tighten_bits(48)
        dtheta = I2 - I1
        cd = dtheta.cos(terms=14).tighten_bits(48)
        sd = dtheta.sin(terms=14).tighten_bits(48)
        # Exact relative half-extent: for a unit square rotated by dtheta relative to normal,
        # half-extent is (|cos(dtheta)| + |sin(dtheta)|)/2 >= 1/2.
        h_rel = (cd.abs() + sd.abs()) * half
        h_self = half
        normals_and_extents = [
            (c1, s1, h_self, h_rel),
            (-s1, c1, h_self, h_rel),
            (c2, s2, h_rel, h_self),
            (-s2, c2, h_rel, h_self),
        ]

        # If every normal has max_possible_gap < 0, then NO disjoint pair exists in I1 x I2!
        all_overlap = True
        for ux, uy, h1, h2 in normals_and_extents:
            diff = _poly_diff_support_iv(P1, P2, ux, uy).abs()
            max_gap = diff.hi - h1.lo - h2.lo
            if (max_gap >= 0) if not strict else (max_gap > 0):
                all_overlap = False
                break

        if all_overlap:
            leaves_pruned += 1
            continue

        if depth >= max_depth:
            return {
                "capacity_le_1": False,
                "method": "interval_bb_unpruned",
                "diameter_sq": str(d2),
                "nodes_visited": nodes_visited,
                "unpruned_box": [float(t1a), float(t1b), float(t2a), float(t2b)],
            }

        # Split widest angle interval
        if (t1b - t1a) >= (t2b - t2a):
            m = (t1a + t1b) / 2
            stack.append((t1a, m, t2a, t2b, depth + 1))
            stack.append((m, t1b, t2a, t2b, depth + 1))
        else:
            m = (t2a + t2b) / 2
            stack.append((t1a, t1b, t2a, m, depth + 1))
            stack.append((t1a, t1b, m, t2b, depth + 1))

    return {
        "capacity_le_1": True,
        "method": "interval_bb_wall_clipped",
        "diameter_sq": str(d2),
        "diameter_float": math.sqrt(float(d2)),
        "nodes_visited": nodes_visited,
        "leaves_pruned": leaves_pruned,
    }
