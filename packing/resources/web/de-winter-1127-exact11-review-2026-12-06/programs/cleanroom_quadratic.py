"""Clean-room exact quadratic-field verifier for n=234 and n=261 (#1127 Part 1).

Verifies n234.json, n234-witness.yaml, n261.minpoly.json, n261-exact.yaml, and
n261-rational.yaml in exact Q(sqrt(7)), Q(sqrt(337)), and Q arithmetic with zero
tolerance and no distance filter.
"""

from __future__ import annotations

import hashlib
import json
import math
import pathlib
import sys
import time
from dataclasses import dataclass
from decimal import Decimal, localcontext
from fractions import Fraction
from typing import Any

import yaml

INNER_ROOT = pathlib.Path("/Volumes/spud-ext3/tmp/r1127_exact11/inner")
OUT_PATH = pathlib.Path(
    "/Volumes/spud-ext3/squares-intake-2026-12-06/staging/review-1127-exact11/"
    "packing/resources/web/de-winter-1127-exact11-review-2026-12-06/out/"
    "cleanroom-quadratic-receipt.json"
)


@dataclass(frozen=True, slots=True)
class Quad:
    """Exact element a + b*sqrt(d) in Q(sqrt(d)) with positive non-square d."""

    a: Fraction
    b: Fraction
    d: int

    def __add__(self, other: Quad) -> Quad:
        if self.d != other.d:
            raise ValueError("Field mismatch")
        return Quad(self.a + other.a, self.b + other.b, self.d)

    def __sub__(self, other: Quad) -> Quad:
        if self.d != other.d:
            raise ValueError("Field mismatch")
        return Quad(self.a - other.a, self.b - other.b, self.d)

    def __neg__(self) -> Quad:
        return Quad(-self.a, -self.b, self.d)

    def __mul__(self, other: Quad) -> Quad:
        if self.d != other.d:
            raise ValueError("Field mismatch")
        return Quad(
            self.a * other.a + self.d * self.b * other.b,
            self.a * other.b + self.b * other.a,
            self.d,
        )

    def __truediv__(self, other: Quad) -> Quad:
        if self.d != other.d:
            raise ValueError("Field mismatch")
        norm = other.a * other.a - self.d * other.b * other.b
        if norm == 0:
            raise ZeroDivisionError("Division by zero in Q(sqrt(d))")
        inv = Quad(other.a / norm, -other.b / norm, self.d)
        return self * inv

    def sign(self) -> int:
        if self.a == 0 and self.b == 0:
            return 0
        if self.b == 0:
            return 1 if self.a > 0 else -1
        if self.a == 0:
            return 1 if self.b > 0 else -1
        if (self.a > 0) == (self.b > 0):
            return 1 if self.a > 0 else -1
        lhs = self.a * self.a
        rhs = self.d * self.b * self.b
        if lhs == rhs:
            raise AssertionError("Non-square d produced zero norm")
        if self.a > 0:
            return 1 if lhs > rhs else -1
        return 1 if rhs > lhs else -1

    def abs_val(self) -> Quad:
        return -self if self.sign() < 0 else self

    def __lt__(self, other: Quad) -> bool:
        return (self - other).sign() < 0

    def __le__(self, other: Quad) -> bool:
        return (self - other).sign() <= 0

    def __gt__(self, other: Quad) -> bool:
        return (self - other).sign() > 0

    def __ge__(self, other: Quad) -> bool:
        return (self - other).sign() >= 0

    def to_float(self) -> float:
        return float(self.a) + float(self.b) * math.sqrt(self.d)

    def to_decimal_str(self, digits: int = 12) -> str:
        with localcontext() as ctx:
            ctx.prec = max(100, digits + 60)
            da = Decimal(self.a.numerator) / Decimal(self.a.denominator)
            db = Decimal(self.b.numerator) / Decimal(self.b.denominator)
            val = da + db * Decimal(self.d).sqrt()
            return f"{val:.{digits}g}"

    def to_pair(self) -> list[str]:
        return [str(self.a), str(self.b)]


def q_const(val: Fraction | int | str, d: int) -> Quad:
    return Quad(Fraction(val), Fraction(0), d)


def parse_quad_coeff(raw: Any, d: int) -> Quad:
    if isinstance(raw, (int, str)):
        return Quad(Fraction(raw), Fraction(0), d)
    if isinstance(raw, list):
        if len(raw) == 0:
            return Quad(Fraction(0), Fraction(0), d)
        if len(raw) == 1:
            return Quad(Fraction(raw[0]), Fraction(0), d)
        if len(raw) == 2:
            return Quad(Fraction(raw[0]), Fraction(raw[1]), d)
    raise ValueError(f"Unsupported quadratic coefficient: {raw!r}")


@dataclass(frozen=True, slots=True)
class QSquare:
    """Unit square with center (cx, cy) and unit basis u=(ux, uy), v=(-uy, ux)."""

    cx: Quad
    cy: Quad
    ux: Quad
    uy: Quad
    vx: Quad
    vy: Quad
    corners: tuple[tuple[Quad, Quad], tuple[Quad, Quad], tuple[Quad, Quad], tuple[Quad, Quad]]
    ax_lo: float
    ax_hi: float
    ay_lo: float
    ay_hi: float


def build_qsquare(cx: Quad, cy: Quad, ux: Quad, uy: Quad) -> QSquare:
    d = cx.d
    half = q_const(Fraction(1, 2), d)
    vx = -uy
    vy = ux
    # Exact unit-square checks
    one = q_const(1, d)
    zero = q_const(0, d)
    if ux * ux + uy * uy != one:
        raise ValueError("Basis vector u is not unit length")
    if vx * vx + vy * vy != one:
        raise ValueError("Basis vector v is not unit length")
    if ux * vx + uy * vy != zero:
        raise ValueError("Basis vectors u and v are not orthogonal")

    hx = half * (ux.abs_val() + vx.abs_val())
    hy = half * (uy.abs_val() + vy.abs_val())
    # Cyclic corners p, q, r, s
    p = (cx - half * ux - half * vx, cy - half * uy - half * vy)
    q = (cx + half * ux - half * vx, cy + half * uy - half * vy)
    r = (cx + half * ux + half * vx, cy + half * uy + half * vy)
    s = (cx - half * ux + half * vx, cy - half * uy + half * vy)
    # Cross-check cyclic polygon identities
    qpx, qpy = q[0] - p[0], q[1] - p[1]
    spx, spy = s[0] - p[0], s[1] - p[1]
    rqx, rqy = r[0] - q[0], r[1] - q[1]
    if qpx * qpx + qpy * qpy != one or spx * spx + spy * spy != one:
        raise ValueError("Corner edge length is not 1")
    if qpx * spx + qpy * spy != zero:
        raise ValueError("Corner edges are not perpendicular")
    if rqx != spx or rqy != spy:
        raise ValueError("Opposite edges do not match")

    # Fast conservative float AABB for ordering axes ONLY (all proofs are exact!)
    return QSquare(
        cx=cx,
        cy=cy,
        ux=ux,
        uy=uy,
        vx=vx,
        vy=vy,
        corners=(p, q, r, s),
        ax_lo=(cx - hx).to_float(),
        ax_hi=(cx + hx).to_float(),
        ay_lo=(cy - hy).to_float(),
        ay_hi=(cy + hy).to_float(),
    )


def verify_quad_packing(
    squares: list[QSquare],
    side: Quad,
    *,
    cross_check_corners: bool = True,
) -> dict[str, Any]:
    """Exact verification of walls and all pairs in Q(sqrt(d))."""
    d = side.d
    zero = q_const(0, d)
    half = q_const(Fraction(1, 2), d)
    if side <= zero:
        return {"ok": False, "reason": "nonpositive side"}

    wall_violations = 0
    wall_contacts = 0
    min_wall_margin: Quad | None = None
    min_wall_info: tuple[int, str] | None = None

    # Exact AABB extents for every square
    ex_lo: list[Quad] = []
    ex_hi: list[Quad] = []
    ey_lo: list[Quad] = []
    ey_hi: list[Quad] = []

    for idx, sq in enumerate(squares):
        hx = half * (sq.ux.abs_val() + sq.vx.abs_val())
        hy = half * (sq.uy.abs_val() + sq.vy.abs_val())
        xlo, xhi = sq.cx - hx, sq.cx + hx
        ylo, yhi = sq.cy - hy, sq.cy + hy
        ex_lo.append(xlo)
        ex_hi.append(xhi)
        ey_lo.append(ylo)
        ey_hi.append(yhi)

        # Cross-check with exact corners
        if cross_check_corners:
            cxs = [c[0] for c in sq.corners]
            cys = [c[1] for c in sq.corners]
            c_xlo = min(cxs)
            c_xhi = max(cxs)
            c_ylo = min(cys)
            c_yhi = max(cys)
            if c_xlo != xlo or c_xhi != xhi or c_ylo != ylo or c_yhi != yhi:
                raise AssertionError(f"Corner/half-extent mismatch on square {idx}")

        walls = [
            ("left", xlo),
            ("right", side - xhi),
            ("bottom", ylo),
            ("top", side - yhi),
        ]
        for wname, margin in walls:
            sg = margin.sign()
            if sg < 0:
                wall_violations += 1
            elif sg == 0:
                wall_contacts += 1
            if min_wall_margin is None or margin < min_wall_margin:
                min_wall_margin = margin
                min_wall_info = (idx, wname)

    n = len(squares)
    total_pairs = n * (n - 1) // 2
    pair_overlaps = 0
    pair_contacts = 0
    aabb_separated = 0
    edge_axis_needed = 0
    corner_disagreements = 0
    first_overlap: tuple[int, int] | None = None
    first_contact: tuple[int, int, tuple[Quad, Quad]] | None = None
    min_pair_margin: Quad | None = None
    min_pair_ids: tuple[int, int] | None = None

    for i in range(n):
        si = squares[i]
        xlo_i, xhi_i = ex_lo[i], ex_hi[i]
        ylo_i, yhi_i = ey_lo[i], ey_hi[i]
        for j in range(i + 1, n):
            sj = squares[j]
            # Exact coordinate-axis separation check first (fast exact SAT on (1,0) and (0,1))
            mx1 = ex_lo[j] - xhi_i
            mx2 = xlo_i - ex_hi[j]
            my1 = ey_lo[j] - yhi_i
            my2 = ylo_i - ey_hi[j]
            coord_best = mx1
            coord_best = max(coord_best, mx2)
            coord_best = max(coord_best, my1)
            coord_best = max(coord_best, my2)

            if coord_best.sign() > 0:
                aabb_separated += 1
                if min_pair_margin is None or coord_best < min_pair_margin:
                    min_pair_margin = coord_best
                    min_pair_ids = (i, j)
                continue

            # Otherwise test all four exact edge normals of squares i and j
            edge_axis_needed += 1
            dx = sj.cx - si.cx
            dy = sj.cy - si.cy
            axes = [
                (si.ux, si.uy),
                (si.vx, si.vy),
                (sj.ux, sj.uy),
                (sj.vx, sj.vy),
            ]
            best_m: Quad | None = None
            best_axis: tuple[Quad, Quad] = axes[0]
            for ax, ay in axes:
                proj_c = (dx * ax + dy * ay).abs_val()
                hi = half * (
                    (si.ux * ax + si.uy * ay).abs_val() + (si.vx * ax + si.vy * ay).abs_val()
                )
                hj = half * (
                    (sj.ux * ax + sj.uy * ay).abs_val() + (sj.vx * ax + sj.vy * ay).abs_val()
                )
                m = proj_c - hi - hj
                if best_m is None or m > best_m:
                    best_m = m
                    best_axis = (ax, ay)

            assert best_m is not None
            # Cross-check Method B: exact corner-projection intervals on best_axis
            if cross_check_corners:
                ax, ay = best_axis
                pi_vals = [c[0] * ax + c[1] * ay for c in si.corners]
                pj_vals = [c[0] * ax + c[1] * ay for c in sj.corners]
                m_b1 = min(pj_vals) - max(pi_vals)
                m_b2 = min(pi_vals) - max(pj_vals)
                m_b = max(m_b1, m_b2)
                if m_b != best_m:
                    corner_disagreements += 1

            sg = best_m.sign()
            if sg < 0:
                pair_overlaps += 1
                if first_overlap is None:
                    first_overlap = (i, j)
            elif sg == 0:
                pair_contacts += 1
                if first_contact is None:
                    first_contact = (i, j, best_axis)

            if min_pair_margin is None or best_m < min_pair_margin:
                min_pair_margin = best_m
                min_pair_ids = (i, j)

    return {
        "ok": wall_violations == 0 and pair_overlaps == 0 and corner_disagreements == 0,
        "n": n,
        "total_pairs": total_pairs,
        "wall_checks": 4 * n,
        "wall_violations": wall_violations,
        "wall_contacts": wall_contacts,
        "min_wall_margin": min_wall_margin.to_pair() if min_wall_margin is not None else None,
        "min_wall_info": list(min_wall_info) if min_wall_info is not None else None,
        "pair_overlaps": pair_overlaps,
        "pair_contacts": pair_contacts,
        "aabb_separated": aabb_separated,
        "edge_axis_needed": edge_axis_needed,
        "corner_disagreements": corner_disagreements,
        "min_pair_margin": min_pair_margin.to_pair() if min_pair_margin is not None else None,
        "min_pair_ids": list(min_pair_ids) if min_pair_ids is not None else None,
        "first_overlap": list(first_overlap) if first_overlap is not None else None,
        "first_contact_pair": [first_contact[0], first_contact[1]]
        if first_contact is not None
        else None,
    }


def load_n234() -> tuple[list[QSquare], Quad, dict[str, Any]]:
    p_json = INNER_ROOT / "n234/n234.json"
    p_yaml = INNER_ROOT / "n234/n234-witness.yaml"
    data = json.loads(p_json.read_text())
    d = 7
    assert math.isqrt(d) ** 2 != d
    side = parse_quad_coeff(data["side"], d)
    expected_side = Quad(Fraction(29, 2), Fraction(1, 2), d)
    assert side == expected_side
    # Check 4*S^2 - 116*S + 834 == 0
    poly_val = q_const(4, d) * side * side - q_const(116, d) * side + q_const(834, d)
    assert poly_val == q_const(0, d)

    squares: list[QSquare] = []
    tilted_count = 0
    upright_count = 0
    for row in data["squares"]:
        cx = parse_quad_coeff(row[0], d)
        cy = parse_quad_coeff(row[1], d)
        ux = parse_quad_coeff(row[2], d)
        uy = parse_quad_coeff(row[3], d)
        if uy.sign() == 0 and ux == q_const(1, d):
            upright_count += 1
        else:
            tilted_count += 1
        squares.append(build_qsquare(cx, cy, ux, uy))

    # Cross-check n234-witness.yaml
    yw = yaml.safe_load(p_yaml.read_text())["witness"]
    y_side = parse_quad_coeff(yw["side"], d)
    yaml_mismatches = 0
    if y_side != side or len(yw["squares"]) != len(squares):
        yaml_mismatches += 1
    for sq, yrow in zip(squares, yw["squares"], strict=True):
        ycx = parse_quad_coeff(yrow["center"][0], d)
        ycy = parse_quad_coeff(yrow["center"][1], d)
        yux = parse_quad_coeff(yrow["basis"][0], d)
        yuy = parse_quad_coeff(yrow["basis"][1], d)
        if (ycx, ycy, yux, yuy) != (sq.cx, sq.cy, sq.ux, sq.uy):
            yaml_mismatches += 1

    # Compare against main T-101/T-155 and #1135
    main_fm = yaml.safe_load(
        pathlib.Path("/Users/levy/wrk/github/squares/packing/frontier/n-234.md")
        .read_text()
        .split("---", 2)[1]
    )["packing"]
    s_main = Fraction(main_fm["verified_upper_bound"]["exact_form"])
    s_1135 = Fraction(1580455497748178104131245456063, 10**29)
    diff_main = q_const(s_main, d) - side
    diff_1135 = side - q_const(s_1135, d)
    assert diff_main.sign() > 0
    assert diff_1135.sign() > 0

    meta = {
        "json_sha256": hashlib.sha256(p_json.read_bytes()).hexdigest(),
        "yaml_sha256": hashlib.sha256(p_yaml.read_bytes()).hexdigest(),
        "side_exact": side.to_pair(),
        "side_decimal_30": side.to_decimal_str(32),
        "upright_count": upright_count,
        "tilted_count": tilted_count,
        "yaml_minimal_polynomial": yw["scalar"]["minimal_polynomial"],
        "yaml_isolating_interval": yw["scalar"]["isolating_interval"],
        "yaml_coordinate_mismatches": yaml_mismatches,
        "strictly_below_main_T101": diff_main.sign() > 0,
        "gap_below_main_T101_sci": diff_main.to_decimal_str(12),
        "strictly_above_1135": diff_1135.sign() > 0,
        "gap_above_1135_sci": diff_1135.to_decimal_str(12),
    }
    return squares, side, meta


def load_n261() -> tuple[list[QSquare], Quad, dict[str, Any]]:
    p_json = INNER_ROOT / "n261/n261.minpoly.json"
    p_yaml = INNER_ROOT / "n261/witness-v2/n261-exact.yaml"
    data = json.loads(p_json.read_text())
    d = 337
    assert math.isqrt(d) ** 2 != d
    assert data["field"]["f"] == [-337, 0, 1]
    t_lo = Fraction(data["field"]["t_interval"][0])
    t_hi = Fraction(data["field"]["t_interval"][1])
    assert t_lo > 0
    assert t_lo < t_hi
    assert t_lo * t_lo < d < t_hi * t_hi

    side = parse_quad_coeff(data["S"]["in_K"], d)
    assert side == Quad(Fraction(15, 2), Fraction(1, 2), d)
    # Check S^2 - 15*S - 28 == 0
    poly = data["S"]["poly"]
    assert poly == [-28, -15, 1]
    assert side * side - q_const(15, d) * side - q_const(28, d) == q_const(0, d)
    # Check S in S.interval
    s_lo = Fraction(data["S"]["interval"][0])
    s_hi = Fraction(data["S"]["interval"][1])
    assert q_const(s_lo, d) < side < q_const(s_hi, d)
    # Other root (15 - sqrt(337))/2 < 0 < side
    other_root = Quad(Fraction(15, 2), Fraction(-1, 2), d)
    assert other_root.sign() < 0

    one = q_const(1, d)
    two = q_const(2, d)
    squares: list[QSquare] = []
    upright_count = 0
    tilted_count = 0
    distinct_u: set[tuple[str, str]] = set()
    m_nonzero = 0
    for row in data["squares"]:
        if row.get("m", 0) != 0:
            m_nonzero += 1
        cx = parse_quad_coeff(row["x"], d)
        cy = parse_quad_coeff(row["y"], d)
        u = parse_quad_coeff(row["u"], d)
        distinct_u.add((str(u.a), str(u.b)))
        denom = one + u * u
        assert denom.sign() > 0
        ux = (one - u * u) / denom
        uy = (two * u) / denom
        if u.sign() == 0:
            upright_count += 1
        else:
            tilted_count += 1
        squares.append(build_qsquare(cx, cy, ux, uy))

    # Cross-check n261-exact.yaml
    yw = yaml.safe_load(p_yaml.read_text())["witness"]
    y_side = parse_quad_coeff(yw["side"], d)
    yaml_mismatches = 0
    if y_side != side or len(yw["squares"]) != len(squares):
        yaml_mismatches += 1
    for sq, yrow in zip(squares, yw["squares"], strict=True):
        ycx = parse_quad_coeff(yrow["center"][0], d)
        ycy = parse_quad_coeff(yrow["center"][1], d)
        yux = parse_quad_coeff(yrow["basis"][0], d)
        yuy = parse_quad_coeff(yrow["basis"][1], d)
        if (ycx, ycy, yux, yuy) != (sq.cx, sq.cy, sq.ux, sq.uy):
            yaml_mismatches += 1

    # Compare against main T-174 (from n-261.md) and #1135
    main_fm = yaml.safe_load(
        pathlib.Path("/Users/levy/wrk/github/squares/packing/frontier/n-261.md")
        .read_text()
        .split("---", 2)[1]
    )["packing"]
    s_main = Fraction(main_fm["verified_upper_bound"]["exact_form"])
    s_1135 = Fraction(16671025212808222243424797933341, 10**30)
    diff_main = q_const(s_main, d) - side
    diff_1135 = side - q_const(s_1135, d)
    assert diff_main.sign() > 0
    assert diff_1135.sign() > 0

    meta = {
        "json_sha256": hashlib.sha256(p_json.read_bytes()).hexdigest(),
        "yaml_sha256": hashlib.sha256(p_yaml.read_bytes()).hexdigest(),
        "side_exact": side.to_pair(),
        "side_decimal_30": side.to_decimal_str(32),
        "upright_count": upright_count,
        "tilted_count": tilted_count,
        "distinct_u": sorted(distinct_u),
        "m_nonzero": m_nonzero,
        "yaml_minimal_polynomial": yw["scalar"]["minimal_polynomial"],
        "yaml_isolating_interval": yw["scalar"]["isolating_interval"],
        "yaml_coordinate_mismatches": yaml_mismatches,
        "strictly_below_main_T174": diff_main.sign() > 0,
        "gap_below_main_T174_sci": diff_main.to_decimal_str(12),
        "strictly_above_1135": diff_1135.sign() > 0,
        "gap_above_1135_sci": diff_1135.to_decimal_str(12),
    }
    return squares, side, meta


def verify_n261_rational_yaml(quad_side: Quad) -> dict[str, Any]:
    p_yaml = INNER_ROOT / "n261/witness-v2/n261-rational.yaml"
    yw = yaml.safe_load(p_yaml.read_text())["witness"]
    side_f = Fraction(yw["side"])
    d = 337
    # Reuse exact rational arithmetic by embedding in Q(sqrt(337)) with b=0 (exact Fraction!)
    side = q_const(side_f, d)
    squares: list[QSquare] = []
    for row in yw["squares"]:
        cx = q_const(Fraction(row["center"][0]), d)
        cy = q_const(Fraction(row["center"][1]), d)
        ux = q_const(Fraction(row["basis"][0]), d)
        uy = q_const(Fraction(row["basis"][1]), d)
        squares.append(build_qsquare(cx, cy, ux, uy))
    res = verify_quad_packing(squares, side, cross_check_corners=True)
    gap = side - quad_side
    res["yaml_sha256"] = hashlib.sha256(p_yaml.read_bytes()).hexdigest()
    res["side_fraction"] = str(side_f)
    res["strictly_above_quadratic_side"] = gap.sign() > 0
    res["gap_above_quadratic_sci"] = gap.to_decimal_str(12)
    return res


def run_negative_controls(
    name: str,
    squares: list[QSquare],
    side: Quad,
    first_contact_pair: list[int] | None,
) -> dict[str, Any]:
    d = side.d
    eps = q_const(Fraction(1, 10**30), d)
    results: dict[str, Any] = {}

    # 1. Side shrunk by 1e-30
    r1 = verify_quad_packing(squares, side - eps, cross_check_corners=False)
    results["side_shrunk_1e-30"] = {
        "rejected": not r1["ok"],
        "wall_violations": r1["wall_violations"],
    }

    # 2. Duplicate square 0 into last square
    dup = list(squares)
    dup[-1] = squares[0]
    r2 = verify_quad_packing(dup, side, cross_check_corners=False)
    results["duplicate_square"] = {
        "rejected": not r2["ok"],
        "pair_overlaps": r2["pair_overlaps"],
    }

    # 3. Shift touching pair 1e-30 past contact along separating normal
    if first_contact_pair is not None:
        i, j = first_contact_pair
        si, sj = squares[i], squares[j]
        # Find exact contact axis
        half = q_const(Fraction(1, 2), d)
        dx, dy = sj.cx - si.cx, sj.cy - si.cy
        chosen_axis: tuple[Quad, Quad] | None = None
        for ax, ay in [(si.ux, si.uy), (si.vx, si.vy), (sj.ux, sj.uy), (sj.vx, sj.vy)]:
            proj = (dx * ax + dy * ay).abs_val()
            hi = half * (
                (si.ux * ax + si.uy * ay).abs_val() + (si.vx * ax + si.vy * ay).abs_val()
            )
            hj = half * (
                (sj.ux * ax + sj.uy * ay).abs_val() + (sj.vx * ax + sj.vy * ay).abs_val()
            )
            if (proj - hi - hj).sign() == 0:
                chosen_axis = (ax, ay)
                break
        assert chosen_axis is not None
        ax, ay = chosen_axis
        sign_dir = 1 if (dx * ax + dy * ay).sign() >= 0 else -1
        shift = -eps if sign_dir > 0 else eps
        moved = list(squares)
        moved[j] = build_qsquare(sj.cx + shift * ax, sj.cy + shift * ay, sj.ux, sj.uy)
        r3 = verify_quad_packing(moved, side, cross_check_corners=False)
        results["contact_pair_pushed_1e-30"] = {
            "pair": [i, j],
            "rejected": not r3["ok"],
            "pair_overlaps": r3["pair_overlaps"],
        }

    # 4. Reversed rotation sense (uy -> -uy)
    flipped = [build_qsquare(sq.cx, sq.cy, sq.ux, -sq.uy) for sq in squares]
    r4 = verify_quad_packing(flipped, side, cross_check_corners=False)
    results["reversed_rotation_sense"] = {
        "rejected": not r4["ok"],
        "pair_overlaps": r4["pair_overlaps"],
        "wall_violations": r4["wall_violations"],
    }

    # 5. Move a wall-touching square 1e-30 past left wall
    wall_moved = list(squares)
    s0 = squares[0]
    wall_moved[0] = build_qsquare(s0.cx - eps, s0.cy, s0.ux, s0.uy)
    r5 = verify_quad_packing(wall_moved, side, cross_check_corners=False)
    results["square0_shifted_left_1e-30"] = {
        "rejected": not r5["ok"],
        "wall_violations": r5["wall_violations"],
    }

    all_rejected = all(v["rejected"] for v in results.values())
    return {"case": name, "all_controls_rejected": all_rejected, "controls": results}


def run_self_tests() -> dict[str, Any]:
    """Synthetic self-tests in Q(sqrt(7)) and Q(sqrt(337))."""
    passed = 0
    for d in (7, 337):
        s1 = build_qsquare(
            q_const(Fraction(1, 2), d),
            q_const(Fraction(1, 2), d),
            q_const(1, d),
            q_const(0, d),
        )
        s2 = build_qsquare(
            q_const(Fraction(3, 2), d),
            q_const(Fraction(1, 2), d),
            q_const(1, d),
            q_const(0, d),
        )
        r_ok = verify_quad_packing([s1, s2], q_const(2, d))
        assert r_ok["ok"]
        assert r_ok["pair_contacts"] == 1
        passed += 1

        eps = q_const(Fraction(1, 10**30), d)
        s2_ov = build_qsquare(
            q_const(Fraction(3, 2), d) - eps,
            q_const(Fraction(1, 2), d),
            q_const(1, d),
            q_const(0, d),
        )
        r_bad = verify_quad_packing([s1, s2_ov], q_const(2, d))
        assert not r_bad["ok"]
        assert r_bad["pair_overlaps"] == 1
        passed += 1

        # Exact irrational sign test
        x = Quad(Fraction(18), Fraction(-1), 337)  # 18 - sqrt(337) < 0
        y = Quad(Fraction(19), Fraction(-1), 337)  # 19 - sqrt(337) > 0
        assert x.sign() == -1
        assert y.sign() == 1
        passed += 1
    return {"passed": passed, "ok": passed == 6}


def main() -> None:
    t0 = time.monotonic()
    self_tests = run_self_tests()

    sq234, side234, meta234 = load_n234()
    res234 = verify_quad_packing(sq234, side234, cross_check_corners=True)
    ctrl234 = run_negative_controls("n234", sq234, side234, res234["first_contact_pair"])

    sq261, side261, meta261 = load_n261()
    res261 = verify_quad_packing(sq261, side261, cross_check_corners=True)
    ctrl261 = run_negative_controls("n261", sq261, side261, res261["first_contact_pair"])

    res261_rat = verify_n261_rational_yaml(side261)

    elapsed = time.monotonic() - t0
    out = {
        "wall_seconds": round(elapsed, 3),
        "self_tests": self_tests,
        "n234": {"meta": meta234, "geometry": res234, "controls": ctrl234},
        "n261": {
            "meta": meta261,
            "geometry": res261,
            "controls": ctrl261,
            "rational_yaml": res261_rat,
        },
    }
    OUT_PATH.write_text(json.dumps(out, indent=2) + "\n")
    sys.stdout.write(f"Done in {elapsed:.3f}s\n")
    sys.stdout.write(
        f"n234 ok: {res234['ok']} walls: {res234['wall_contacts']} "
        f"pairs: {res234['pair_contacts']} controls: {ctrl234['all_controls_rejected']}\n"
    )
    sys.stdout.write(
        f"n261 ok: {res261['ok']} walls: {res261['wall_contacts']} "
        f"pairs: {res261['pair_contacts']} controls: {ctrl261['all_controls_rejected']}\n"
    )
    sys.stdout.write(
        f"n261 rational yaml ok: {res261_rat['ok']} "
        f"gap: {res261_rat['gap_above_quadratic_sci']}\n"
    )


if __name__ == "__main__":
    main()
