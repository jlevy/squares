"""Clean-room exact premises checker for issue #1226 rectangle-measure certificates.

Written strictly from the mathematical specifications in the prose READMEs and PDF
notes before inspecting any executable source file in either submission archive.
"""

from __future__ import annotations

import json
import math
from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path
from typing import Any

UNIT_SCALE = 10**10
EPS_DEN = 10**9
COORD_SCALE = 1 << 30
DENS_SCALE = 1 << 32
MASS_SCALE = 1 << 48


class PremiseError(ValueError):
    """Raised when a certificate fails an exact mathematical premise."""

    def __init__(self, code: str, message: str) -> None:
        super().__init__(f"{code}: {message}")
        self.code = code
        self.message = message


@dataclass(frozen=True)
class Rect:
    x0: Fraction
    y0: Fraction
    x1: Fraction
    y1: Fraction
    mass: Fraction

    @property
    def area(self) -> Fraction:
        return (self.x1 - self.x0) * (self.y1 - self.y0)

    @property
    def density(self) -> Fraction:
        return self.mass / self.area


@dataclass(frozen=True)
class AngleInterval:
    index: int
    k: int
    j: int
    a: Fraction
    b: Fraction
    t0: Fraction
    c_num: int
    s_num: int
    d_den: int
    delta_bound: Fraction
    eps_num: int
    h_a: Fraction
    bx0: int
    bx1: int


def _require_int(val: Any, code: str, desc: str) -> int:
    if isinstance(val, bool) or not isinstance(val, int):
        raise PremiseError(code, f"{desc} must be an integer, got {type(val).__name__}")
    return val


def floor_frac(x: Fraction) -> int:
    return x.numerator // x.denominator


def ceil_frac(x: Fraction) -> int:
    return -((-x.numerator) // x.denominator)


def half_width_h(t: Fraction) -> Fraction:
    """Exact tile half-extent h(t) = (1 + 2t - t^2) / (2 (1 + t^2)) for t = tan(theta/2)."""
    return (1 + 2 * t - t * t) / (2 * (1 + t * t))


def d4_images_int(
    x0: int, y0: int, x1: int, y1: int, l_int: int
) -> list[tuple[int, int, int, int]]:
    """Eight dihedral images of [x0, x1] x [y0, y1] inside [0, l_int]^2."""
    base = [
        (x0, y0, x1, y1),
        (l_int - x1, y0, l_int - x0, y1),
        (x0, l_int - y1, x1, l_int - y0),
        (l_int - x1, l_int - y1, l_int - x0, l_int - y0),
    ]
    out: list[tuple[int, int, int, int]] = []
    for a, b, c, d in base:
        out.append((a, b, c, d))
        out.append((b, a, d, c))
    return out


def check_measure_data(
    data: Any, n: int = 30
) -> tuple[Fraction, list[Rect], list[Rect], dict[str, Any]]:
    """Validate measure.json in exact rationals and return (L, all_rects, quadrant_rects, report)."""
    if not isinstance(data, dict):
        raise PremiseError("MEASURE_SCHEMA", "measure.json root must be an object")
    if set(data.keys()) != {"side", "rects"}:
        raise PremiseError(
            "MEASURE_SCHEMA", f"unexpected keys in measure.json: {sorted(data.keys())}"
        )

    side_raw = data["side"]
    if not isinstance(side_raw, (str, int)):
        raise PremiseError("SIDE_TYPE", f"side must be string or int, got {type(side_raw).__name__}")
    try:
        side = Fraction(str(side_raw))
    except Exception as exc:
        raise PremiseError("SIDE_PARSE", f"invalid side {side_raw!r}") from exc
    if side <= 0:
        raise PremiseError("SIDE_NONPOSITIVE", f"side must be positive, got {side}")

    l_scaled = side * UNIT_SCALE
    if l_scaled.denominator != 1:
        raise PremiseError("SIDE_GRID", f"side * 10^10 is not an integer: {l_scaled}")
    l_int = l_scaled.numerator

    rows = data["rects"]
    if not isinstance(rows, list) or len(rows) == 0:
        raise PremiseError("RECTS_EMPTY", "rects must be a non-empty list")

    total_mass_int = 0
    coalesced_int: dict[tuple[int, int, int, int], int] = {}

    for idx, row in enumerate(rows):
        if not isinstance(row, list) or len(row) != 5:
            raise PremiseError("ROW_SHAPE", f"row {idx} must have 5 entries")
        x0 = _require_int(row[0], "ROW_INT", f"row {idx} x0")
        y0 = _require_int(row[1], "ROW_INT", f"row {idx} y0")
        x1 = _require_int(row[2], "ROW_INT", f"row {idx} x1")
        y1 = _require_int(row[3], "ROW_INT", f"row {idx} y1")
        m = _require_int(row[4], "ROW_INT", f"row {idx} mass")

        if x0 < 0 or y0 < 0 or x1 > l_int or y1 > l_int:
            raise PremiseError(
                "RECT_OUTSIDE_BOARD",
                f"row {idx} [{x0},{x1}]x[{y0},{y1}] outside [0,{l_int}]^2",
            )
        if x0 >= x1 or y0 >= y1:
            raise PremiseError(
                "RECT_DEGENERATE",
                f"row {idx} has non-positive width or height: [{x0},{x1}]x[{y0},{y1}]",
            )
        if m <= 0:
            raise PremiseError("MASS_NONPOSITIVE", f"row {idx} mass must be > 0, got {m}")

        total_mass_int += m
        for img in d4_images_int(x0, y0, x1, y1, l_int):
            coalesced_int[img] = coalesced_int.get(img, 0) + m

    total_mass = Fraction(total_mass_int, UNIT_SCALE)
    if total_mass >= n:
        raise PremiseError(
            "TOTAL_MASS_GE_N", f"total mass {total_mass} >= {n} (cannot yield contradiction)"
        )

    # Verify D4 invariance and exact mass conservation on coalesced map.
    sum_expanded = 0
    for (x0, y0, x1, y1), m8 in coalesced_int.items():
        sum_expanded += m8
        for img in d4_images_int(x0, y0, x1, y1, l_int):
            if coalesced_int.get(img) != m8:
                raise PremiseError("SYMMETRY_BROKEN", f"expanded measure not D4-invariant at {img}")
    if sum_expanded != 8 * total_mass_int:
        raise PremiseError("MASS_CONSERVATION", "expanded mass sum mismatch")

    all_rects: list[Rect] = []
    # Conservative quadrant filter: unit square circumradius is sqrt(2)/2 < 3/4.
    # A tile centered in [L/2, L]^2 lies strictly inside [L/2 - 3/4, L]^2.
    quad_cut = side / 2 - Fraction(3, 4)
    quad_rects: list[Rect] = []
    max_area_rho_bits = 0

    for (x0, y0, x1, y1), m8 in sorted(coalesced_int.items()):
        r = Rect(
            x0=Fraction(x0, UNIT_SCALE),
            y0=Fraction(y0, UNIT_SCALE),
            x1=Fraction(x1, UNIT_SCALE),
            y1=Fraction(y1, UNIT_SCALE),
            mass=Fraction(m8, 8 * UNIT_SCALE),
        )
        all_rects.append(r)
        if r.x1 > quad_cut and r.y1 > quad_cut:
            quad_rects.append(r)
        ix0 = ceil_frac(r.x0 * COORD_SCALE)
        ix1 = floor_frac(r.x1 * COORD_SCALE)
        iy0 = ceil_frac(r.y0 * COORD_SCALE)
        iy1 = floor_frac(r.y1 * COORD_SCALE)
        if ix1 > ix0 and iy1 > iy0:
            rho_int = floor_frac(r.density * DENS_SCALE)
            prod = 2 * (ix1 - ix0) * (iy1 - iy0) * rho_int
            if prod > 0:
                max_area_rho_bits = max(max_area_rho_bits, prod.bit_length())

    # Also compute exact strict quadrant-relevant count (distance < sqrt(2)/2) for reporting.
    strict_quad_count = 0
    half_l = side / 2
    for r in all_rects:
        dx = max(Fraction(0), half_l - r.x1)
        dy = max(Fraction(0), half_l - r.y1)
        # Disjoint from every tile centered in [L/2, L]^2 if dx >= sqrt(2)/2 or dy >= sqrt(2)/2
        # or dx^2 + dy^2 >= 1/2 (actually max(dx, dy) >= sqrt(2)/2 suffices; circumradius^2 = 1/2).
        if dx * dx + dy * dy < Fraction(1, 2):
            strict_quad_count += 1

    report = {
        "side_exact": str(side),
        "side_decimal": f"{float(side):.10f}",
        "n": n,
        "input_rows": len(rows),
        "coalesced_rects": len(all_rects),
        "quadrant_rects_3quarter_cut": len(quad_rects),
        "quadrant_rects_circumradius": strict_quad_count,
        "total_mass_exact": str(total_mass),
        "total_mass_deficit_exact": str(Fraction(n) - total_mass),
        "max_area_rho_bits": max_area_rho_bits,
        "int128_area_product_safe": max_area_rho_bits <= 125,
        "ok": True,
    }
    return side, all_rects, quad_rects, report


def check_angles_data(
    data: Any, side: Fraction
) -> tuple[list[AngleInterval], dict[str, Any]]:
    """Validate angles.json in exact rationals and build exact interval parameters."""
    if not isinstance(data, list) or len(data) == 0:
        raise PremiseError("ANGLES_EMPTY", "angles.json must be a non-empty list")

    intervals: list[AngleInterval] = []
    prev_b: Fraction | None = None
    max_d_den = 0
    max_eps_num = 0
    min_k = None
    max_k = 0
    max_plane_bits = 0
    max_coord_int = ceil_frac(side * COORD_SCALE) + COORD_SCALE

    for idx, item in enumerate(data):
        if not isinstance(item, list) or len(item) != 2:
            raise PremiseError("ANGLE_SHAPE", f"angle entry {idx} must be [k, j]")
        k = _require_int(item[0], "ANGLE_INT", f"angle {idx} k")
        j = _require_int(item[1], "ANGLE_INT", f"angle {idx} j")
        if k <= 0:
            raise PremiseError("ANGLE_K_NONPOSITIVE", f"angle {idx} k={k} <= 0")
        if j < 0:
            raise PremiseError("ANGLE_J_NEGATIVE", f"angle {idx} j={j} < 0")

        a = Fraction(83 * j, 200 * k)
        b = Fraction(83 * (j + 1), 200 * k)

        if idx == 0:
            if a != 0:
                raise PremiseError("ANGLE_START_NONZERO", f"first interval starts at {a} != 0")
        else:
            assert prev_b is not None
            if a < prev_b:
                raise PremiseError(
                    "ANGLE_OVERLAP", f"interval {idx} starts at {a} < previous end {prev_b}"
                )
            if a > prev_b:
                raise PremiseError(
                    "ANGLE_GAP", f"gap between interval {idx - 1} end {prev_b} and {idx} start {a}"
                )
        prev_b = b

        t0 = (a + b) / 2
        p, q = t0.numerator, t0.denominator
        c_raw = q * q - p * p
        s_raw = 2 * p * q
        d_raw = q * q + p * p
        g = math.gcd(math.gcd(abs(c_raw), abs(s_raw)), d_raw)
        c_num = c_raw // g
        s_num = s_raw // g
        d_den = d_raw // g
        if c_num * c_num + s_num * s_num != d_den * d_den:
            raise PremiseError("UNIT_VECTOR_FAIL", f"interval {idx} unit vector identity failed")

        # Exact derivative upper bound: |2 atan(t) - 2 atan(t0)| <= (b - a) / (1 + a^2).
        delta_bound = (b - a) / (1 + a * a)
        eps_num = ceil_frac(delta_bound * EPS_DEN)
        if eps_num <= 0 or eps_num >= EPS_DEN:
            raise PremiseError("EPS_RANGE", f"interval {idx} eps_num={eps_num} out of (0, {EPS_DEN})")

        # Outward-rounded center box [L/2, L - h(a)]^2 at scale 2^30.
        # Note: a < sqrt(2) - 1 must hold for the interval to overlap [0, sqrt(2) - 1].
        if idx > 0 and (1 + a) * (1 + a) >= 2:
            raise PremiseError("ANGLE_REDUNDANT_PAST_END", f"interval {idx} starts past sqrt(2)-1")
        h_a = half_width_h(a)
        bx0 = floor_frac((side / 2) * COORD_SCALE)
        bx1 = ceil_frac((side - h_a) * COORD_SCALE)
        if bx1 < bx0:
            raise PremiseError("CENTER_BOX_EMPTY", f"interval {idx} center box empty")

        # Check __int128 plane test bound: |A*dx| + |B*dy| <= 4 * EPS_DEN * d_den * max_coord_int.
        bound_val = 4 * EPS_DEN * d_den * max_coord_int
        max_plane_bits = max(max_plane_bits, bound_val.bit_length())
        max_d_den = max(max_d_den, d_den)
        max_eps_num = max(max_eps_num, eps_num)
        min_k = k if min_k is None else min(min_k, k)
        max_k = max(max_k, k)

        intervals.append(
            AngleInterval(
                index=idx,
                k=k,
                j=j,
                a=a,
                b=b,
                t0=t0,
                c_num=c_num,
                s_num=s_num,
                d_den=d_den,
                delta_bound=delta_bound,
                eps_num=eps_num,
                h_a=h_a,
                bx0=bx0,
                bx1=bx1,
            )
        )

    assert prev_b is not None
    if (1 + prev_b) * (1 + prev_b) < 2:
        raise PremiseError(
            "ANGLE_SHORT_COVER",
            f"last interval ends at {prev_b}, (1+b)^2 = {(1 + prev_b)**2} < 2",
        )

    report = {
        "interval_count": len(intervals),
        "start_exact": str(intervals[0].a),
        "end_exact": str(prev_b),
        "end_plus_one_sq_exact": str((1 + prev_b) ** 2),
        "covers_sqrt2_minus_1": (1 + prev_b) ** 2 >= 2,
        "min_k": min_k,
        "max_k": max_k,
        "max_direction_den": max_d_den,
        "max_eps_num": max_eps_num,
        "max_plane_eval_bits": max_plane_bits,
        "int128_plane_eval_safe": max_plane_bits <= 125,
        "ok": True,
    }
    return intervals, report


def load_and_check(
    measure_path: Path, angles_path: Path, n: int = 30
) -> tuple[Fraction, list[Rect], list[Rect], list[AngleInterval], dict[str, Any]]:
    m_data = json.loads(measure_path.read_text(encoding="utf-8"))
    a_data = json.loads(angles_path.read_text(encoding="utf-8"))
    side, all_rects, quad_rects, m_rep = check_measure_data(m_data, n=n)
    intervals, a_rep = check_angles_data(a_data, side=side)
    return side, all_rects, quad_rects, intervals, {"measure": m_rep, "angles": a_rep, "ok": True}


def main() -> None:
    import argparse

    ap = argparse.ArgumentParser(description="Check #1226 certificate premises in exact rationals.")
    ap.add_argument("measure_json", type=Path)
    ap.add_argument("angles_json", type=Path)
    ap.add_argument("--out", type=Path, default=None)
    args = ap.parse_args()

    _, _, _, _, rep = load_and_check(args.measure_json, args.angles_json)
    text = json.dumps(rep, indent=2) + "\n"
    if args.out is not None:
        args.out.write_text(text, encoding="utf-8")
    print(text, end="")


if __name__ == "__main__":
    main()
