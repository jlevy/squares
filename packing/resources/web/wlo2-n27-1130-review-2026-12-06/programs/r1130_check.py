"""Clean-room exact rational/integer checker for s(27) exclusion and projection certificates (issue #1130).

Implemented from docs/SPEC.md (as summarized in review-2026-12-02-li-1114-n26.md) and docs/PROJECTION_SPEC.md,
without importing or copying any checker code from the source repository.
"""

from __future__ import annotations

import gzip
import hashlib
import json
import math
import time
import zipfile
from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path
from typing import Any

SOURCE_REPO = Path("/Volumes/spud-ext3/squares-intake-2026-12-06/sources/wlo2-1130")
OUT_JSON = Path(
    "/Volumes/spud-ext3/squares-intake-2026-12-06/staging/review-1130/"
    "packing/resources/web/wlo2-n27-1130-review-2026-12-06/out/spot_checks.json"
)

# Exact homogeneous point (x/d, y/d) with d > 0 and gcd(|x|, |y|, d) == 1
Pt = tuple[int, int, int]
Poly = list[Pt]


def make_pt(x: int, y: int, d: int) -> Pt:
    if d < 0:
        x, y, d = -x, -y, -d
    g = math.gcd(math.gcd(abs(x), abs(y)), d)
    if g > 1:
        x //= g
        y //= g
        d //= g
    return (x, y, d)


def clip_polygon_le(poly: Poly, a: int, b: int, c: int, scale: int) -> Poly:
    """Exact Sutherland-Hodgman clip of convex polygon to scale*(a*x + b*y) <= c."""
    if not poly:
        return []
    # Value v(p) = scale*(a*X + b*Y) - c*D; inside iff v <= 0.
    vals = [scale * (a * x + b * y) - c * d for x, y, d in poly]
    all_in = True
    all_out = True
    for v in vals:
        if v > 0:
            all_in = False
        else:
            all_out = False
    if all_in:
        return poly
    if all_out:
        return []
    out: Poly = []
    n = len(poly)
    for i in range(n):
        p0 = poly[i]
        v0 = vals[i]
        p1 = poly[(i + 1) % n]
        v1 = vals[(i + 1) % n]
        if v0 <= 0:
            out.append(p0)
            if v1 > 0:
                # f0 = v0/d0 <= 0, f1 = v1/d1 > 0
                # p = (f1*p0 - f0*p1)/(f1 - f0) = (v1*x0 - v0*x1, v1*y0 - v0*y1) / (v1*d0 - v0*d1)
                x0, y0, d0 = p0
                x1, y1, d1 = p1
                nx = v1 * x0 - v0 * x1
                ny = v1 * y0 - v0 * y1
                nd = v1 * d0 - v0 * d1
                pt = make_pt(nx, ny, nd)
                if not out or out[-1] != pt:
                    out.append(pt)
        elif v1 <= 0:
            x0, y0, d0 = p0
            x1, y1, d1 = p1
            # v0 > 0, v1 <= 0: denominator v0*d1 - v1*d0 > 0
            nx = v0 * x1 - v1 * x0
            ny = v0 * y1 - v1 * y0
            nd = v0 * d1 - v1 * d0
            pt = make_pt(nx, ny, nd)
            if not out or out[-1] != pt:
                out.append(pt)
    if len(out) >= 2 and out[0] == out[-1]:
        out.pop()
    return out


def rot_dir(ux: int, uy: int, d: int) -> tuple[int, int]:
    """Rotate (ux, uy) by d * 90 degrees CCW."""
    d &= 3
    if d == 0:
        return (ux, uy)
    if d == 1:
        return (-uy, ux)
    if d == 2:
        return (-ux, -uy)
    return (uy, -ux)


@dataclass(frozen=True)
class InnerShape:
    """Exact centrally symmetric inner polygon I_a strictly verified to lie in cap_{theta} S(theta)."""

    verts: tuple[tuple[Fraction, Fraction], ...]
    # Outward facets: (nx, ny, rhs) as exact integers where nx*x + ny*y <= rhs
    facets: tuple[tuple[int, int, int], ...]


def verify_vertex_in_bin_square(
    vx: Fraction, vy: Fraction, u0: tuple[int, int], r0: int, u1: tuple[int, int], r1: int
) -> bool:
    """Exact verification that (vx, vy) lies in S(theta) for ALL theta in [theta0, theta1]."""
    half = Fraction(1, 2)
    for dx, dy in ((vx, vy), (vy, -vx)):
        # Check critical point of dx*cos + dy*sin in [theta0, theta1]
        c0, s0 = u0
        c1, s1 = u1
        cross0 = c0 * dy - s0 * dx
        cross1 = dx * s1 - dy * c1
        if cross0 * cross1 >= 0:
            if dx * dx + dy * dy > half * half:
                return False
        else:
            if abs(dx * c0 + dy * s0) > half * r0:
                return False
            if abs(dx * c1 + dy * s1) > half * r1:
                return False
    return True


def build_inner_shape(
    u0: tuple[int, int], r0: int, u1: tuple[int, int], r1: int
) -> InnerShape:
    """Build exact 12-gon inner shape inside cap_{theta in [theta0, theta1]} S(theta).

    Vertices: the 4 exact inner corners of S(theta0) cap S(theta1) near 45, 135, 225, 315 deg,
    plus the 8 arc endpoints +/- (1/2) e0, +/- (1/2) e1, +/- (1/2) J e0, +/- (1/2) J e1.
    Every vertex is verified by verify_vertex_in_bin_square!
    """
    c0, s0 = u0
    c1, s1 = u1
    # Exact intersection of J e0 . p = 1/2 (-s0*x + c0*y = r0/2) and e1 . p = 1/2 (c1*x + s1*y = r1/2)
    # det = -s0*s1 - c0*c1 = -(c0*c1 + s0*s1) < 0 (since theta1 - theta0 < pi/2)
    det = c0 * c1 + s0 * s1
    assert det > 0
    # Solve:
    #   c1*x + s1*y = r1/2
    #  -s0*x + c0*y = r0/2
    # x = (c0*r1 - s1*r0) / (2*det)
    # y = (c1*r0 + s0*r1) / (2*det)
    q0x = Fraction(c0 * r1 - s1 * r0, 2 * det)
    q0y = Fraction(c1 * r0 + s0 * r1, 2 * det)

    # 3 vertices in the first quadrant in CCW order:
    # (1/2) e0, (1/2) e1, corner (q0x, q0y)
    # Then rotate by 90, 180, 270 degrees for full 12-gon!
    e0 = (Fraction(c0, 2 * r0), Fraction(s0, 2 * r0))
    e1 = (Fraction(c1, 2 * r1), Fraction(s1, 2 * r1))
    q0 = (q0x, q0y)

    base = [e0, e1, q0]
    raw_verts: list[tuple[Fraction, Fraction]] = []
    for k in range(4):
        for vx, vy in base:
            if k == 0:
                pt = (vx, vy)
            elif k == 1:
                pt = (-vy, vx)
            elif k == 2:
                pt = (-vx, -vy)
            else:
                pt = (vy, -vx)
            if not raw_verts or raw_verts[-1] != pt:
                raw_verts.append(pt)
    if len(raw_verts) >= 2 and raw_verts[0] == raw_verts[-1]:
        raw_verts.pop()

    # Soundness assertion: EVERY vertex must lie in S(theta) for ALL theta in the bin!
    for vx, vy in raw_verts:
        if not verify_vertex_in_bin_square(vx, vy, u0, r0, u1, r1):
            raise RuntimeError("InnerShape vertex failed exact bin-square soundness check!")

    # Compute outward integer facet normals (nx, ny, rhs) from CCW edges
    facets: list[tuple[int, int, int]] = []
    n = len(raw_verts)
    for i in range(n):
        x0, y0 = raw_verts[i]
        x1, y1 = raw_verts[(i + 1) % n]
        # Outward normal for CCW edge (x1-x0, y1-y0) is (y1-y0, -(x1-x0))
        dx = x1 - x0
        dy = y1 - y0
        if dx == 0 and dy == 0:
            continue
        nx_f = dy
        ny_f = -dx
        rhs_f = nx_f * x0 + ny_f * y0
        den = math.lcm(nx_f.denominator, ny_f.denominator, rhs_f.denominator)
        nx = int(nx_f * den)
        ny = int(ny_f * den)
        rhs = int(rhs_f * den)
        g = math.gcd(math.gcd(abs(nx), abs(ny)), abs(rhs))
        if g > 1:
            nx //= g
            ny //= g
            rhs //= g
        # Verify ALL vertices satisfy nx*vx + ny*vy <= rhs (convexity check)
        for vx, vy in raw_verts:
            assert nx * vx + ny * vy <= rhs, "InnerShape non-convex!"
        facets.append((nx, ny, rhs))

    return InnerShape(verts=tuple(raw_verts), facets=tuple(facets))


# --- Clean-room exact rational interval arithmetic & 9-square Göbel corner test ---

Iv = tuple[Fraction, Fraction]


def iv_add(a: Iv, b: Iv) -> Iv:
    return (a[0] + b[0], a[1] + b[1])


def iv_sub(a: Iv, b: Iv) -> Iv:
    return (a[0] - b[1], a[1] - b[0])


def iv_mul(a: Iv, b: Iv) -> Iv:
    p = (a[0] * b[0], a[0] * b[1], a[1] * b[0], a[1] * b[1])
    return (min(p), max(p))


def iv_abs_max(a: Iv) -> Fraction:
    return max(-a[0], a[1])


@dataclass(frozen=True)
class TileBox:
    xl: Fraction
    xu: Fraction
    yl: Fraction
    yu: Fraction
    tl: Fraction
    tu: Fraction


HEIGHTS: tuple[Fraction, ...] = (
    Fraction(1, 4),
    Fraction(8, 25),
    Fraction(7, 20),
) + tuple(Fraction(j, 1000) for j in range(251, 350))

B_RACK = Fraction(71339, 12500)


def check_row_chords(
    anchor: tuple[Iv, Iv, Fraction], others: list[tuple[Iv, Iv, Fraction]]
) -> Fraction | tuple[Fraction, Fraction] | None:
    """Clean-room exact rational test of S27Endpoint.projected_row_support hypotheses."""
    au, av, smax = anchor
    c_iv: Iv = (1 - smax * smax, Fraction(1))

    def test_sine_iv(sine_iv: Iv) -> Fraction | None:
        cons: list[tuple[int, Iv, Iv, Fraction, Fraction]] = []
        for idx, (ou, ov, tmax) in enumerate(others, start=1):
            dx = iv_sub(ou, au)
            dy = iv_sub(ov, av)
            tx = iv_add(iv_mul(c_iv, dx), iv_mul(sine_iv, dy))
            ty = iv_sub(iv_mul(c_iv, dy), iv_mul(sine_iv, dx))
            rs = smax + tmax
            rc = c_iv[0] * (1 - tmax * tmax) - smax * tmax
            cons.append((idx, tx, ty, rs, rc))
        for h in HEIGHTS:
            if smax > Fraction(12, 25) * Fraction(59, 100) * (Fraction(1, 2) - h):
                continue
            ok = True
            for idx, tx, ty, rs, rc in cons:
                if rc < Fraction(99, 100) or rc <= 0:
                    ok = False
                    break
                off = iv_sub(ty, (h, h))
                if iv_abs_max(off) / rc + rs / 2 >= Fraction(1, 2):
                    ok = False
                    break
                ratio = rs / rc
                m = iv_add(tx, iv_mul(off, (-ratio, ratio)))
                if m[0] + idx < -Fraction(1, 4) or m[1] + idx > Fraction(1, 4):
                    ok = False
                    break
            if ok:
                return h
        return None

    h_all = test_sine_iv((-smax, smax))
    if h_all is not None:
        return h_all
    h_neg = test_sine_iv((-smax, Fraction(0)))
    if h_neg is None:
        return None
    h_pos = test_sine_iv((Fraction(0), smax))
    if h_pos is None:
        return None
    return (h_neg, h_pos)


def check_tip_ok(anchor: tuple[Iv, Iv, Fraction], along: Iv, across: Iv) -> bool:
    au, av, smax = anchor
    if smax > Fraction(7, 100):
        return False
    c_iv: Iv = (1 - smax * smax, Fraction(1))
    s_iv: Iv = (-smax, smax)
    half: Iv = (Fraction(1, 2), Fraction(1, 2))
    tipx = iv_add(au, iv_mul(half, iv_sub(c_iv, s_iv)))
    tipy = iv_add(av, iv_mul(half, iv_add(c_iv, s_iv)))
    r1 = iv_sub(iv_sub((B_RACK, B_RACK), tipx), along)
    r2 = iv_sub(across, tipy)
    return (
        r1[0] >= 0
        and r1[1] <= Fraction(61, 100)
        and r2[0] >= 0
        and r2[1] <= Fraction(61, 100)
    )


def verify_gobel_corner_test(boxes: list[TileBox]) -> dict[str, object] | None:
    """Clean-room exact 9-square Göbel corner test over all 4 corners of [0, B_RACK]^2."""

    def flip_box(b: TileBox, fx: bool, fy: bool) -> TileBox:
        return TileBox(
            xl=B_RACK - b.xu if fx else b.xl,
            xu=B_RACK - b.xl if fx else b.xu,
            yl=B_RACK - b.yu if fy else b.yl,
            yu=B_RACK - b.yl if fy else b.yu,
            tl=b.tl,
            tu=b.tu,
        )

    def nearest_idx(bs: list[TileBox], px: Fraction, py: Fraction) -> int:
        best_i = 0
        best_d: Fraction | None = None
        for i, b in enumerate(bs):
            cx = (b.xl + b.xu) / 2
            cy = (b.yl + b.yu) / 2
            d = (cx - px) * (cx - px) + (cy - py) * (cy - py)
            if best_d is None or d < best_d:
                best_d = d
                best_i = i
        return best_i

    corners = (
        ("northeast", False, False),
        ("southwest", True, True),
        ("northwest", True, False),
        ("southeast", False, True),
    )
    for cname, fx, fy in corners:
        fb = [flip_box(b, fx, fy) for b in boxes]
        mid = nearest_idx(fb, B_RACK - Fraction(143, 100), B_RACK - Fraction(143, 100))
        row_n = [
            nearest_idx(fb, Fraction(7, 2), B_RACK - Fraction(1, 2)),
            nearest_idx(fb, Fraction(5, 2), B_RACK - Fraction(1, 2)),
            nearest_idx(fb, Fraction(3, 2), B_RACK - Fraction(1, 2)),
            nearest_idx(fb, Fraction(1, 2), B_RACK - Fraction(1, 2)),
        ]
        row_e = [
            nearest_idx(fb, B_RACK - Fraction(1, 2), Fraction(7, 2)),
            nearest_idx(fb, B_RACK - Fraction(1, 2), Fraction(5, 2)),
            nearest_idx(fb, B_RACK - Fraction(1, 2), Fraction(3, 2)),
            nearest_idx(fb, B_RACK - Fraction(1, 2), Fraction(1, 2)),
        ]
        nine = [mid, *row_n, *row_e]
        if len(set(nine)) != 9:
            continue
        mb = fb[mid]
        if mb.tl < Fraction(59, 100):
            continue
        mx: Iv = (B_RACK - mb.xu, B_RACK - mb.xl)
        my: Iv = (B_RACK - mb.yu, B_RACK - mb.yl)

        def to_corner_n(i: int, boxes_cur: list[TileBox] = fb) -> tuple[Iv, Iv, Fraction]:
            b = boxes_cur[i]
            return ((b.xl, b.xu), (B_RACK - b.yu, B_RACK - b.yl), b.tu)

        def to_corner_e(i: int, boxes_cur: list[TileBox] = fb) -> tuple[Iv, Iv, Fraction]:
            b = boxes_cur[i]
            return ((b.yl, b.yu), (B_RACK - b.xu, B_RACK - b.xl), b.tu)

        cn = [to_corner_n(i) for i in row_n]
        ce = [to_corner_e(i) for i in row_e]
        if not check_tip_ok(cn[0], mx, my):
            continue
        hn = check_row_chords(cn[0], cn[1:])
        if hn is None:
            continue
        if not check_tip_ok(ce[0], my, mx):
            continue
        he = check_row_chords(ce[0], ce[1:])
        if he is None:
            continue
        return {
            "corner": cname,
            "mid_tile_idx": mid,
            "row_n_tile_idxs": row_n,
            "row_e_tile_idxs": row_e,
            "height_n": str(hn),
            "height_e": str(he),
        }
    return None


def flo_div(n: int, d: int) -> int:
    """Floor division for d > 0 (Python // is exact floor division!)."""
    assert d > 0
    return n // d


def cei_div(n: int, d: int) -> int:
    """Ceiling division for d > 0."""
    assert d > 0
    return -((-n) // d)


class CertReject(Exception):
    """Raised when a certificate fails any exact check."""


def check_certificate_lines(
    lines: list[str],
    *,
    allow_projection: bool = False,
    expected_marks: list[tuple[Fraction, Fraction]] | None = None,
    expected_side: Fraction | None = None,
    expected_rho: Fraction | None = None,
    expected_support_mask: int | None = None,
) -> dict[str, object]:
    """Full clean-room exact checker for one certificate."""
    t0 = time.perf_counter()
    pos = 0
    n_lines = len(lines)

    side: Fraction | None = None
    rho: Fraction | None = None
    marks: list[tuple[Fraction, Fraction]] = []
    grid: list[tuple[int, int]] = []
    tiles: list[int] | None = None
    assigned: list[int] | None = None

    while pos < n_lines:
        s = lines[pos].strip()
        pos += 1
        if not s:
            continue
        toks = s.split()
        key = toks[0]
        if key == "L":
            if len(toks) != 2:
                raise CertReject("bad L line")
            side = Fraction(toks[1])
        elif key == "RHO":
            if len(toks) != 2:
                raise CertReject("bad RHO line")
            rho = Fraction(toks[1])
        elif key == "MARKS":
            cnt = int(toks[1])
            for _ in range(cnt):
                mt = lines[pos].strip().split()
                pos += 1
                if len(mt) != 2:
                    raise CertReject("bad mark line")
                marks.append((Fraction(mt[0]), Fraction(mt[1])))
        elif key == "GRID":
            cnt = int(toks[1])
            for _ in range(cnt):
                gt = lines[pos].strip().split()
                pos += 1
                if len(gt) != 2:
                    raise CertReject("bad grid line")
                grid.append((int(gt[0]), int(gt[1])))
        elif key == "TILES":
            cnt = int(toks[1])
            tiles = [int(x) for x in toks[2:]]
            if len(tiles) != cnt:
                raise CertReject("TILES count mismatch")
        elif key == "ASSIGNED":
            cnt = int(toks[1])
            assigned = [int(x) for x in toks[2:]]
            if len(assigned) != cnt:
                raise CertReject("ASSIGNED count mismatch")
        elif key == "PROOF":
            break
        else:
            raise CertReject(f"unknown header key: {key}")
    else:
        raise CertReject("missing PROOF line")

    if side is None or rho is None or tiles is None or assigned is None:
        raise CertReject("incomplete header")
    if not (0 < rho < Fraction(1, 2)):
        raise CertReject("rho must be in (0, 1/2)")
    if len(marks) != len(set(marks)):
        raise CertReject("duplicate marks")
    if expected_side is not None and side != expected_side:
        raise CertReject(f"board side {side} != expected {expected_side}")
    if expected_rho is not None and rho != expected_rho:
        raise CertReject(f"rho {rho} != expected {expected_rho}")
    if expected_marks is not None and marks != expected_marks:
        raise CertReject("marks do not match rack")

    m_cnt = len(marks)
    assigned_set = set(assigned)
    for a_idx in assigned:
        if not (0 <= a_idx < m_cnt):
            raise CertReject("assigned mark out of range")
        if expected_support_mask is not None and not ((expected_support_mask >> a_idx) & 1):
            raise CertReject(f"assigned mark {a_idx} not in support")
    if len(tiles) != len(set(tiles)):
        raise CertReject("duplicate tiles")
    for t_idx in tiles:
        if not (0 <= t_idx < m_cnt) or t_idx not in assigned_set:
            raise CertReject(f"tile {t_idx} not in assigned")

    # Validate grid and precompute U, R, inner shapes, and wall boxes
    if len(grid) < 2:
        raise CertReject("grid too short")
    k_bins = len(grid) - 1
    u_vecs: list[tuple[int, int]] = []
    r_vals: list[int] = []
    prev_t: Fraction | None = None
    for p, q in grid:
        if q <= 0 or p < 0 or p > q:
            raise CertReject("bad grid fraction")
        tf = Fraction(p, q)
        if prev_t is None:
            if tf != 0:
                raise CertReject("grid must start at 0")
        elif tf <= prev_t:
            raise CertReject("grid not strictly increasing")
        prev_t = tf
        u_vecs.append((q * q - p * p, 2 * p * q))
        r_vals.append(q * q + p * p)
    if prev_t != 1:
        raise CertReject("grid must end at 1")

    inners: list[InnerShape] = []
    init_polys: list[Poly] = []
    for a in range(k_bins):
        u0, r0 = u_vecs[a], r_vals[a]
        u1, r1 = u_vecs[a + 1], r_vals[a + 1]
        if u0[0] * u1[1] - u0[1] * u1[0] <= 0 or u0[0] * u1[0] + u0[1] * u1[1] <= 0:
            raise CertReject(f"bin {a} not strictly inside acute quadrant")
        inners.append(build_inner_shape(u0, r0, u1, r1))
        h0 = Fraction(u0[0] + u0[1], 2 * r0)
        h1 = Fraction(u1[0] + u1[1], 2 * r1)
        h_min = min(h0, h1)
        lo = h_min
        hi = side - h_min
        if lo > hi:
            init_polys.append([])
        else:
            p00 = make_pt(lo.numerator, lo.numerator, lo.denominator)
            p10 = make_pt(hi.numerator, lo.numerator * hi.denominator, hi.denominator)
            # Build exact corners cleanly
            den_l = math.lcm(lo.denominator, hi.denominator)
            li = int(lo * den_l)
            hi_i = int(hi * den_l)
            p00 = make_pt(li, li, den_l)
            p10 = make_pt(hi_i, li, den_l)
            p11 = make_pt(hi_i, hi_i, den_l)
            p01 = make_pt(li, hi_i, den_l)
            init_polys.append([p00, p10, p11, p01])

    # Precompute integer-scaled marks (common denominator for fast exact reason 0/1 checks)
    # Use common denominator of marks and rho!
    mark_den = rho.denominator
    for mx, my in marks:
        mark_den = math.lcm(mark_den, mx.denominator, my.denominator)
    marks_i = [(int(mx * mark_den), int(my * mark_den)) for mx, my in marks]
    rho_i = int(rho * mark_den)

    # Precompute integer-scaled inner vertices for fast pure-int pair support function
    inner_vden: list[int] = []
    inner_vi: list[list[tuple[int, int]]] = []
    for ish in inners:
        vd = 1
        for vx, vy in ish.verts:
            vd = math.lcm(vd, vx.denominator, vy.denominator)
        inner_vden.append(vd)
        inner_vi.append([(int(vx * vd), int(vy * vd)) for vx, vy in ish.verts])

    # Precompute Minkowski sum facet table lazily per (a, b):
    # Canonical half-directions (nx > 0 or (nx == 0 and ny > 0)) because I_a + I_b is centrally symmetric!
    # Entry: (nx, ny, h_lo_bbox, hnum, hden) where h_lo_bbox = (hnum * bbox_k) // hden <= (hnum/hden)*bbox_k.
    pair_cache: dict[tuple[int, int], list[tuple[int, int, int, int, int]]] = {}

    def get_pair_facets(a: int, b: int) -> list[tuple[int, int, int, int, int]]:
        key = (a, b) if a <= b else (b, a)
        res = pair_cache.get(key)
        if res is not None:
            return res
        ia = inners[a]
        ib = inners[b]
        va, da = inner_vi[a], inner_vden[a]
        vb, db = inner_vi[b], inner_vden[b]
        seen_dirs: set[tuple[int, int]] = set()
        out_f: list[tuple[int, int, int, int, int]] = []
        for nx, ny, _ in (*ia.facets, *ib.facets):
            if nx < 0 or (nx == 0 and ny < 0):
                nx, ny = -nx, -ny
            if (nx, ny) in seen_dirs:
                continue
            seen_dirs.add((nx, ny))
            ha = max(nx * vx + ny * vy for vx, vy in va)
            hb = max(nx * vx + ny * vy for vx, vy in vb)
            num = ha * db + hb * da
            den = da * db
            h_lo = (num * bbox_k) // den
            out_f.append((nx, ny, h_lo, num, den))
        pair_cache[key] = out_f
        return out_f

    # Precompute exact integer bbox cache per polygon (scaled by BBOX_K = 2^20 outward!)
    # If x_lo / BBOX_K <= X/D <= x_hi / BBOX_K, then exact bbox test is 100% sound!
    bbox_k = 1 << 20

    def poly_bbox(poly: Poly) -> tuple[int, int, int, int] | None:
        if not poly:
            return None
        x0, y0, d0 = poly[0]
        xl = flo_div(x0 * bbox_k, d0)
        xu = cei_div(x0 * bbox_k, d0)
        yl = flo_div(y0 * bbox_k, d0)
        yu = cei_div(y0 * bbox_k, d0)
        for x, y, d in poly[1:]:
            xl = min(xl, flo_div(x * bbox_k, d))
            xu = max(xu, cei_div(x * bbox_k, d))
            yl = min(yl, flo_div(y * bbox_k, d))
            yu = max(yu, cei_div(y * bbox_k, d))
        return (xl, xu, yl, yu)

    nt = len(tiles)
    state: list[list[Poly]] = [[list(p) for p in init_polys] for _ in range(nt)]
    bboxes: list[list[tuple[int, int, int, int] | None]] = [
        [poly_bbox(p) for p in state[i]] for i in range(nt)
    ]
    live_bins: list[set[int]] = [
        {a for a in range(k_bins) if state[i][a]} for i in range(nt)
    ]
    bbox_k_sq = bbox_k * bbox_k

    counts = {
        "steps": 0,
        "cuts": 0,
        "r0": 0,
        "r1": 0,
        "r2": 0,
        "r4": 0,
        "noop": 0,
        "splits": 0,
        "e_leaves": 0,
        "g_leaves": 0,
    }
    g_leaf_details: list[dict[str, object]] = []
    used_marks: set[int] = set()

    def verify_removed_piece(
        i: int, a: int, rem: Poly, reason: int, p1: int, p2: int, line_no: int
    ) -> None:
        mi = tiles[i]
        mx, my = marks_i[mi]
        u0, r0 = u_vecs[a], r_vals[a]
        u1, r1 = u_vecs[a + 1], r_vals[a + 1]

        if reason == 0:
            if not (0 <= p1 <= 3):
                raise CertReject(f"line {line_no}: bad r0 dir")
            e0x, e0y = rot_dir(u0[0], u0[1], p1)
            e1x, e1y = rot_dir(u1[0], u1[1], p1)
            for cx, cy, cd in rem:
                dx = mx * cd - cx * mark_den
                dy = my * cd - cy * mark_den
                # Check (e . (m - c)) > rho <=> e . (dx, dy) > rho_i * cd * R
                if e0x * dx + e0y * dy <= rho_i * cd * r0:
                    raise CertReject(f"line {line_no}: r0 failed at bin start")
                if e1x * dx + e1y * dy <= rho_i * cd * r1:
                    raise CertReject(f"line {line_no}: r0 failed at bin end")
        elif reason == 1:
            if not (0 <= p1 < m_cnt) or not (0 <= p2 <= 3):
                raise CertReject(f"line {line_no}: bad r1 params")
            m2x, m2y = marks_i[p1]
            e0x, e0y = rot_dir(u0[0], u0[1], p2)
            e1x, e1y = rot_dir(u1[0], u1[1], p2)
            # Precompute rotated directions for all 4 k
            k0 = [rot_dir(u0[0], u0[1], k) for k in range(4)]
            k1 = [rot_dir(u1[0], u1[1], k) for k in range(4)]
            for cx, cy, cd in rem:
                dx1 = mx * cd - cx * mark_den
                dy1 = my * cd - cy * mark_den
                dx2 = m2x * cd - cx * mark_den
                dy2 = m2y * cd - cy * mark_den
                v0 = e0x * dx1 + e0y * dy1
                v1 = e1x * dx1 + e1y * dy1
                for k in range(4):
                    if v0 <= k0[k][0] * dx2 + k0[k][1] * dy2:
                        raise CertReject(f"line {line_no}: r1 failed at bin start (k={k})")
                    if v1 <= k1[k][0] * dx2 + k1[k][1] * dy2:
                        raise CertReject(f"line {line_no}: r1 failed at bin end (k={k})")
        elif reason == 2:
            if not (0 <= p1 < m_cnt) or p1 == mi or p1 not in assigned_set:
                raise CertReject(f"line {line_no}: bad r2 mark {p1}")
            used_marks.add(p1)
            m2x, m2y = marks_i[p1]
            facets = inners[a].facets
            for cx, cy, cd in rem:
                dx = m2x * cd - cx * mark_den
                dy = m2y * cd - cy * mark_den
                rhs_scale = mark_den * cd
                for nx, ny, rhs in facets:
                    if nx * dx + ny * dy >= rhs * rhs_scale:
                        raise CertReject(f"line {line_no}: r2 failed")
        elif reason == 4:
            j = p1
            if not (0 <= j < nt) or j == i:
                raise CertReject(f"line {line_no}: bad r4 partner {j}")
            used_marks.add(tiles[j])
            row_j = state[j]
            bb_j = bboxes[j]
            rem_bb = poly_bbox(rem)
            assert rem_bb is not None
            rxl, rxu, ryl, ryu = rem_bb
            for b in live_bins[j]:
                pb = row_j[b]
                jbb = bb_j[b]
                assert jbb is not None
                jxl, jxu, jyl, jyu = jbb
                # Exact O(1) open-disk soundness filter:
                # If ||cj - ci||_2 < 1 for all ci in rem, cj in pb, then midpoint (ci+cj)/2
                # is strictly within distance 1/2 of both centers, hence in both open unit squares!
                dx_ub = max(abs(jxu - rxl), abs(jxl - rxu))
                dy_ub = max(abs(jyu - ryl), abs(jyl - ryu))
                if dx_ub * dx_ub + dy_ub * dy_ub < bbox_k_sq:
                    continue
                pf = get_pair_facets(a, b)
                for nx, ny, h_lo, hnum, hden in pf:
                    # Fast exact small-int bbox check for BOTH +n and -n (central symmetry):
                    if nx >= 0:
                        j_xhi, j_xlo = nx * jxu, nx * jxl
                        i_xhi, i_xlo = nx * rxu, nx * rxl
                    else:
                        j_xhi, j_xlo = nx * jxl, nx * jxu
                        i_xhi, i_xlo = nx * rxl, nx * rxu
                    if ny >= 0:
                        j_yhi, j_ylo = ny * jyu, ny * jyl
                        i_yhi, i_ylo = ny * ryu, ny * ryl
                    else:
                        j_yhi, j_ylo = ny * jyl, ny * jyu
                        i_yhi, i_ylo = ny * ryl, ny * ryu
                    if (j_xhi + j_yhi - i_xlo - i_ylo) < h_lo and (
                        i_xhi + i_yhi - j_xlo - j_ylo
                    ) < h_lo:
                        continue
                    # Exact vertex fallback for both +n and -n:
                    for snx, sny in ((nx, ny), (-nx, -ny)):
                        jb_n, jb_d = snx * pb[0][0] + sny * pb[0][1], pb[0][2]
                        for x, y, d in pb[1:]:
                            vn = snx * x + sny * y
                            if vn * jb_d > jb_n * d:
                                jb_n, jb_d = vn, d
                        ib_n, ib_d = -(snx * rem[0][0] + sny * rem[0][1]), rem[0][2]
                        for x, y, d in rem[1:]:
                            vn = -(snx * x + sny * y)
                            if vn * ib_d > ib_n * d:
                                ib_n, ib_d = vn, d
                        if (jb_n * ib_d + ib_n * jb_d) * hden >= hnum * jb_d * ib_d:
                            raise CertReject(f"line {line_no}: r4 failed against tile {j} bin {b}")
        else:
            raise CertReject(f"line {line_no}: unknown cut reason {reason}")

    def extract_tile_boxes() -> list[TileBox]:
        k5 = 100_000
        out_boxes: list[TileBox] = []
        for i in range(nt):
            xl: int | None = None
            xu: int | None = None
            yl: int | None = None
            yu: int | None = None
            tl: int | None = None
            tu: int | None = None
            for a in range(k_bins):
                poly = state[i][a]
                if not poly:
                    continue
                for x, y, d in poly:
                    fx = flo_div(k5 * x, d)
                    cx = cei_div(k5 * x, d)
                    fy = flo_div(k5 * y, d)
                    cy = cei_div(k5 * y, d)
                    xl = fx if xl is None or fx < xl else xl
                    xu = cx if xu is None or cx > xu else xu
                    yl = fy if yl is None or fy < yl else yl
                    yu = cy if yu is None or cy > yu else yu
                u0, r0 = u_vecs[a], r_vals[a]
                u1, r1 = u_vecs[a + 1], r_vals[a + 1]
                lo_a = min(flo_div(k5 * u0[1], r0), flo_div(k5 * u1[0], r1))
                hi_a = min(cei_div(k5 * u1[1], r1), cei_div(k5 * u0[0], r0))
                tl = lo_a if tl is None or lo_a < tl else tl
                tu = hi_a if tu is None or hi_a > tu else tu
            if xl is None or xu is None or yl is None or yu is None or tl is None or tu is None:
                raise CertReject(f"G leaf has empty tile {i}")
            out_boxes.append(
                TileBox(
                    xl=Fraction(xl, k5),
                    xu=Fraction(xu, k5),
                    yl=Fraction(yl, k5),
                    yu=Fraction(yu, k5),
                    tl=Fraction(tl, k5),
                    tu=Fraction(tu, k5),
                )
            )
        return out_boxes

    def walk_tree() -> None:
        nonlocal pos
        while pos < n_lines:
            line_no = pos + 1
            s = lines[pos].strip()
            pos += 1
            if not s:
                continue
            toks = s.split()
            tag = toks[0]
            counts["steps"] += 1
            if tag == "C":
                if len(toks) != 9:
                    raise CertReject(f"line {line_no}: bad C line")
                i = int(toks[1])
                a = int(toks[2])
                ca = int(toks[3])
                cb = int(toks[4])
                cc = int(toks[5])
                reason = int(toks[6])
                p1 = int(toks[7])
                p2 = int(toks[8])
                if not (0 <= i < nt) or not (0 <= a < k_bins):
                    raise CertReject(f"line {line_no}: bad tile/bin index")
                counts["cuts"] += 1
                counts[f"r{reason}"] = counts.get(f"r{reason}", 0) + 1
                poly = state[i][a]
                if not poly:
                    counts["noop"] += 1
                    continue
                # Removed piece: 1024*(ca*x + cb*y) >= cc <=> 1024*(-ca*x - cb*y) <= -cc
                rem = clip_polygon_le(poly, -ca, -cb, -cc, 1024)
                # Check if any vertex strictly violates <= cc
                strict_viol = any(1024 * (ca * x + cb * y) > cc * d for x, y, d in poly)
                if not strict_viol or not rem:
                    counts["noop"] += 1
                    continue
                verify_removed_piece(i, a, rem, reason, p1, p2, line_no)
                new_poly = clip_polygon_le(poly, ca, cb, cc, 1024)
                state[i][a] = new_poly
                bboxes[i][a] = poly_bbox(new_poly)
                if not new_poly:
                    live_bins[i].discard(a)
            elif tag == "S":
                if len(toks) != 4:
                    raise CertReject(f"line {line_no}: bad S line")
                i = int(toks[1])
                kind = int(toks[2])
                val = int(toks[3])
                if not (0 <= i < nt) or kind not in (0, 1, 2):
                    raise CertReject(f"line {line_no}: bad S params")
                counts["splits"] += 1
                saved_state = [[list(p) for p in row] for row in state]
                saved_bboxes = [list(row) for row in bboxes]
                saved_live = [set(s) for s in live_bins]
                # Left child
                if kind == 0:
                    for a in list(live_bins[i]):
                        np = clip_polygon_le(state[i][a], 1, 0, val, 1024)
                        state[i][a] = np
                        bboxes[i][a] = poly_bbox(np)
                        if not np:
                            live_bins[i].discard(a)
                elif kind == 1:
                    for a in list(live_bins[i]):
                        np = clip_polygon_le(state[i][a], 0, 1, val, 1024)
                        state[i][a] = np
                        bboxes[i][a] = poly_bbox(np)
                        if not np:
                            live_bins[i].discard(a)
                else:
                    for a in list(live_bins[i]):
                        if a >= val:
                            state[i][a] = []
                            bboxes[i][a] = None
                            live_bins[i].discard(a)
                walk_tree()
                # Restore and run right child
                for ti in range(nt):
                    state[ti] = saved_state[ti]
                    bboxes[ti] = saved_bboxes[ti]
                    live_bins[ti] = saved_live[ti]
                if kind == 0:
                    for a in list(live_bins[i]):
                        np = clip_polygon_le(state[i][a], -1, 0, -val, 1024)
                        state[i][a] = np
                        bboxes[i][a] = poly_bbox(np)
                        if not np:
                            live_bins[i].discard(a)
                elif kind == 1:
                    for a in list(live_bins[i]):
                        np = clip_polygon_le(state[i][a], 0, -1, -val, 1024)
                        state[i][a] = np
                        bboxes[i][a] = poly_bbox(np)
                        if not np:
                            live_bins[i].discard(a)
                else:
                    for a in list(live_bins[i]):
                        if a < val:
                            state[i][a] = []
                            bboxes[i][a] = None
                            live_bins[i].discard(a)
                walk_tree()
                return
            elif tag == "E":
                if len(toks) != 2:
                    raise CertReject(f"line {line_no}: bad E leaf")
                i = int(toks[1])
                if not (0 <= i < nt):
                    raise CertReject(f"line {line_no}: bad E tile")
                if any(bool(p) for p in state[i]):
                    raise CertReject(f"line {line_no}: E leaf tile {i} is non-empty")
                counts["e_leaves"] += 1
                return
            elif tag == "G":
                if not allow_projection or len(toks) != 1:
                    raise CertReject(f"line {line_no}: G leaf disallowed or malformed")
                boxes = extract_tile_boxes()
                res = verify_gobel_corner_test(boxes)
                if res is None:
                    raise CertReject(f"line {line_no}: G leaf failed Göbel corner test")
                counts["g_leaves"] += 1
                g_leaf_details.append({"line": line_no, **res})
                return
            elif tag == "P":
                raise CertReject(f"line {line_no}: P leaf rejected")
            else:
                raise CertReject(f"line {line_no}: unknown proof tag {tag}")
        raise CertReject("unexpected EOF before closing tree branch")

    walk_tree()
    # Ensure no trailing non-empty lines
    while pos < n_lines:
        if lines[pos].strip():
            raise CertReject(f"trailing proof line at {pos + 1}")
        pos += 1

    elapsed = time.perf_counter() - t0
    return {
        "verdict": "ACCEPT",
        "k_bins": k_bins,
        "tiles_count": nt,
        "counts": counts,
        "g_leaf_details": g_leaf_details,
        "elapsed_s": round(elapsed, 3),
    }


def main() -> None:
    boards = json.loads((SOURCE_REPO / "data" / "boards.json").read_text(encoding="utf-8"))
    cfg = boards["rack_27"]
    rack_side = Fraction(cfg["side"])
    rack_rho = Fraction(cfg["rho"])
    rack_marks = [(Fraction(x), Fraction(y)) for x, y in cfg["marks"]]

    replay_rows: dict[str, dict[str, Any]] = {
        json.loads(line)["key"]: json.loads(line)
        for line in (SOURCE_REPO / "s27_lean_replay.jsonl").read_text(encoding="utf-8").splitlines()
    }
    proj_rows: dict[str, dict[str, Any]] = {
        json.loads(line)["key"]: json.loads(line)
        for line in (SOURCE_REPO / "s27_lean_projections.jsonl")
        .read_text(encoding="utf-8")
        .splitlines()
    }

    # 1. Sample 8 diverse stored exclusion certificates from s27_shared_exclusions.zip
    #    (smallest 3, median 2, largest 3 -> spans support sizes 14..26 and 19k..80k cuts!)
    zip_results: list[dict[str, object]] = []
    with zipfile.ZipFile(SOURCE_REPO / "s27_shared_exclusions.zip") as zf:
        members = sorted(
            [info for info in zf.infolist() if not info.is_dir()],
            key=lambda info: info.file_size,
        )
        pick_idxs = [0, 1, 2, 15, 24, 35, len(members) - 2, len(members) - 1]
        for idx in pick_idxs:
            info = members[idx]
            raw = zf.read(info.filename)
            sha = hashlib.sha256(raw).hexdigest()
            key = "archive:" + info.filename[:-5].replace("-", ",")
            rec = replay_rows[key]
            core = [int(x) for x in info.filename[:-5].split("-")]
            sup_mask = sum(1 << c for c in core)
            lines = raw.decode("utf-8").splitlines()
            res = check_certificate_lines(
                lines,
                allow_projection=False,
                expected_marks=rack_marks,
                expected_side=rack_side,
                expected_rho=rack_rho,
                expected_support_mask=sup_mask,
            )
            counts_d = res["counts"]
            assert isinstance(counts_d, dict)
            assert counts_d["cuts"] == rec["cuts"], f"cut count mismatch on {info.filename}"
            assert counts_d["r4"] == rec["pair"], f"pair count mismatch on {info.filename}"
            assert counts_d["e_leaves"] == rec["leaves"]
            zip_results.append({"file": info.filename, "sha256": sha, **res})
            print(
                f"ZIP ACCEPT {info.filename}: cuts={counts_d['cuts']} r4={counts_d['r4']} "
                f"elapsed={res['elapsed_s']}s"
            )

    # 2. Check stored attained projection certificates!
    #    Check 2 diverse attained certificates spanning 0-split and 2-split/E+G trees:
    #    - s27_class_6_8_11_20_24.cert.gz (419k cuts, 0 splits, 1 G leaf)
    #    - s27_class_7_8_11_20_24.cert.gz (426k cuts, 2 splits, 2 E leaves, 1 G leaf)
    attained_sample = [
        ("attained:6,8,11,20,24", "s27_class_6_8_11_20_24.cert.gz"),
        ("attained:7,8,11,20,24", "s27_class_7_8_11_20_24.cert.gz"),
    ]
    attained_results: list[dict[str, object]] = []
    for key, fname in attained_sample:
        with gzip.open(SOURCE_REPO / fname, "rb") as gf:
            raw = gf.read()
        sha = hashlib.sha256(raw).hexdigest()
        rec = proj_rows[key]
        vac = {int(x) for x in key.split(":")[1].split(",")}
        sup_mask = sum(1 << i for i in range(32) if i not in vac)
        lines = raw.decode("utf-8").splitlines()
        res = check_certificate_lines(
            lines,
            allow_projection=True,
            expected_marks=rack_marks,
            expected_side=rack_side,
            expected_rho=rack_rho,
            expected_support_mask=sup_mask,
        )
        counts_d = res["counts"]
        assert isinstance(counts_d, dict)
        assert counts_d["cuts"] == rec["cuts"]
        assert counts_d["r4"] == rec["pair"]
        assert counts_d["splits"] == rec["splits"]
        assert counts_d["e_leaves"] == rec["leaves"]
        assert counts_d["g_leaves"] == rec["gleaves"]
        attained_results.append({"file": fname, "key": key, "sha256": sha, **res})
        print(
            f"ATTAINED ACCEPT {fname}: cuts={counts_d['cuts']} splits={counts_d['splits']} "
            f"E={counts_d['e_leaves']} G={counts_d['g_leaves']} elapsed={res['elapsed_s']}s "
            f"leaves={res['g_leaf_details']}"
        )

    # 3. Comprehensive negative controls on smallest zip exclusion + attained projection cert!
    neg_controls: list[dict[str, object]] = []

    def run_neg(
        name: str,
        lines: list[str],
        *,
        allow_proj: bool,
        sup_mask: int,
    ) -> None:
        try:
            check_certificate_lines(
                lines,
                allow_projection=allow_proj,
                expected_marks=rack_marks,
                expected_side=rack_side,
                expected_rho=rack_rho,
                expected_support_mask=sup_mask,
            )
            neg_controls.append({"control": name, "verdict": "UNEXPECTED_ACCEPT"})
            print(f"NEG FAIL (accepted!): {name}")
        except CertReject as exc:
            neg_controls.append({"control": name, "verdict": "REJECT", "reason": str(exc)})
            print(f"NEG REJECT OK {name}: {exc}")

    with zipfile.ZipFile(SOURCE_REPO / "s27_shared_exclusions.zip") as zf:
        small_info = min(
            (i for i in zf.infolist() if not i.is_dir()), key=lambda i: i.file_size
        )
        small_lines = zf.read(small_info.filename).decode("utf-8").splitlines()
        small_core = [int(x) for x in small_info.filename[:-5].split("-")]
        small_mask = sum(1 << c for c in small_core)

    proof_idx = small_lines.index("PROOF")
    # Mutate one cut of each reason (0, 1, 2, 4): tighten C by -10000
    for r_code in ("0", "1", "2", "4"):
        cut_i = next(
            i
            for i in range(proof_idx + 1, len(small_lines))
            if small_lines[i].startswith("C ") and small_lines[i].split()[6] == r_code
        )
        toks = small_lines[cut_i].split()
        toks[5] = str(int(toks[5]) - 10_000)
        mut = list(small_lines)
        mut[cut_i] = " ".join(toks)
        run_neg(
            f"excl_tighten_r{r_code}_line_{cut_i + 1}",
            mut,
            allow_proj=False,
            sup_mask=small_mask,
        )

    # Mutate E leaf to a non-empty tile
    e_idx = next(i for i in range(proof_idx + 1, len(small_lines)) if small_lines[i].startswith("E "))
    e_tile = int(small_lines[e_idx].split()[1])
    other_tile = 0 if e_tile != 0 else 1
    mut_e = list(small_lines)
    mut_e[e_idx] = f"E {other_tile}"
    run_neg("excl_wrong_E_leaf_tile", mut_e, allow_proj=False, sup_mask=small_mask)

    # Header mutations: L changed, RHO changed, mark changed, support missing one tile
    mut_l = ["L 71340/12500" if x.startswith("L ") else x for x in small_lines]
    run_neg("excl_header_L_changed", mut_l, allow_proj=False, sup_mask=small_mask)
    mut_rho = ["RHO 9998/20000" if x.startswith("RHO ") else x for x in small_lines]
    run_neg("excl_header_RHO_changed", mut_rho, allow_proj=False, sup_mask=small_mask)
    m_start = small_lines.index("MARKS 32") + 1
    mut_m = list(small_lines)
    mut_m[m_start] = "23590/25000 9/10"
    run_neg("excl_header_mark0_changed", mut_m, allow_proj=False, sup_mask=small_mask)
    run_neg(
        "excl_support_missing_tile",
        small_lines,
        allow_proj=False,
        sup_mask=small_mask & ~(1 << small_core[0]),
    )

    # Projection negative controls on real s27_class_6_8_11_20_24.cert.gz (header, early cuts, P/E/G leaves)
    with gzip.open(SOURCE_REPO / "s27_class_6_8_11_20_24.cert.gz", "rb") as gf:
        proj1_lines = gf.read().decode("utf-8").splitlines()
    proj1_vac = {6, 8, 11, 20, 24}
    proj1_mask = sum(1 << i for i in range(32) if i not in proj1_vac)
    p_proof = proj1_lines.index("PROOF")
    # Early cut tightening on projection cert (reasons 0, 1, 2)
    for r_code in ("0", "1", "2"):
        ci = next(
            i
            for i in range(p_proof + 1, min(p_proof + 5000, len(proj1_lines)))
            if proj1_lines[i].startswith("C ") and proj1_lines[i].split()[6] == r_code
        )
        toks = proj1_lines[ci].split()
        toks[5] = str(int(toks[5]) - 10_000)
        mut = list(proj1_lines)
        mut[ci] = " ".join(toks)
        run_neg(
            f"proj_tighten_r{r_code}_line_{ci + 1}",
            mut,
            allow_proj=True,
            sup_mask=proj1_mask,
        )
    # Leaf-level controls using the real header of s27_class_6_8_11_20_24.cert.gz
    proj1_header = proj1_lines[: p_proof + 1]
    run_neg("proj_P_leaf_rejected", [*proj1_header, "P"], allow_proj=True, sup_mask=proj1_mask)
    run_neg("proj_E0_on_nonempty_rejected", [*proj1_header, "E 0"], allow_proj=True, sup_mask=proj1_mask)
    run_neg("proj_G_on_unrefined_root_rejected", [*proj1_header, "G"], allow_proj=True, sup_mask=proj1_mask)
    run_neg("proj_G_disallowed_in_excl_mode", [*proj1_header, "G"], allow_proj=False, sup_mask=proj1_mask)

    # Corner-test positive & negative controls on Göbel's exact 9-square corner configuration!
    # At L = 5 + sqrt(2)/2 ≈ 5.7071067811865475, construct exact rational boxes around Göbel's NE corner:
    # Middle square at (B - 1 - sqrt(2)/2, B - 1 - sqrt(2)/2) ≈ (B - 1.707107...)?
    # Wait: in Göbel's packing at side H = 5 + sqrt(2)/2:
    # Row N along top wall y = H - 0.5: centers x = 0.5, 1.5, 2.5, 3.5 (anchor tip at (4, H - 1))
    # Row E along right wall x = H - 0.5: centers y = 0.5, 1.5, 2.5, 3.5 (anchor tip at (H - 1, 4))
    # Middle tilted square at 45 deg: center at (4 + sqrt(2)/4, 4 + sqrt(2)/4) = (H - 1 - sqrt(2)/4, H - 1 - sqrt(2)/4)
    # Check: (H - 1 - sqrt(2)/4) = 4 + sqrt(2)/4 ≈ 4.353553, which is H - 1.353553!
    # Distance from anchor tip (4, H-1) to middle center (4+sqrt(2)/4, 4+sqrt(2)/4):
    # dx = sqrt(2)/4 ≈ 0.35355, dy = (4 + sqrt(2)/2) - (4 + sqrt(2)/4) = sqrt(2)/4 ≈ 0.35355!
    # Both in [0, 0.61], and (1/sqrt(2))*dx + (1/sqrt(2))*dy = 1/4 + 1/4 = 1/2 (exact contact!).
    gobel_boxes = [
        # 4 tiles of row N (indices 0..3)
        TileBox(Fraction(350, 100), Fraction(350, 100), B_RACK - Fraction(50, 100), B_RACK - Fraction(50, 100), Fraction(0), Fraction(0)),
        TileBox(Fraction(250, 100), Fraction(250, 100), B_RACK - Fraction(50, 100), B_RACK - Fraction(50, 100), Fraction(0), Fraction(0)),
        TileBox(Fraction(150, 100), Fraction(150, 100), B_RACK - Fraction(50, 100), B_RACK - Fraction(50, 100), Fraction(0), Fraction(0)),
        TileBox(Fraction(50, 100), Fraction(50, 100), B_RACK - Fraction(50, 100), B_RACK - Fraction(50, 100), Fraction(0), Fraction(0)),
        # 4 tiles of row E (indices 4..7)
        TileBox(B_RACK - Fraction(50, 100), B_RACK - Fraction(50, 100), Fraction(350, 100), Fraction(350, 100), Fraction(0), Fraction(0)),
        TileBox(B_RACK - Fraction(50, 100), B_RACK - Fraction(50, 100), Fraction(250, 100), Fraction(250, 100), Fraction(0), Fraction(0)),
        TileBox(B_RACK - Fraction(50, 100), B_RACK - Fraction(50, 100), Fraction(150, 100), Fraction(150, 100), Fraction(0), Fraction(0)),
        TileBox(B_RACK - Fraction(50, 100), B_RACK - Fraction(50, 100), Fraction(50, 100), Fraction(50, 100), Fraction(0), Fraction(0)),
        # Middle tilted square (index 8) at (B - 1.35355, B - 1.35355), tilt in [0.707, 0.708]
        TileBox(
            B_RACK - Fraction(13536, 10000),
            B_RACK - Fraction(13535, 10000),
            B_RACK - Fraction(13536, 10000),
            B_RACK - Fraction(13535, 10000),
            Fraction(707, 1000),
            Fraction(708, 1000),
        ),
    ]
    gobel_pos = verify_gobel_corner_test(gobel_boxes)
    assert gobel_pos is not None, "Göbel exact corner positive control failed!"

    # Negative corner controls:
    # (a) middle square tilt lowered to 0.58 (< 0.59) -> must fail
    bad_mid_tilt = list(gobel_boxes)
    bad_mid_tilt[8] = TileBox(
        gobel_boxes[8].xl, gobel_boxes[8].xu, gobel_boxes[8].yl, gobel_boxes[8].yu,
        Fraction(58, 100), Fraction(708, 1000),
    )
    assert verify_gobel_corner_test(bad_mid_tilt) is None

    # (b) anchor tilt raised to 0.08 (> 0.07) -> must fail
    bad_anchor_tilt = list(gobel_boxes)
    bad_anchor_tilt[0] = TileBox(
        gobel_boxes[0].xl, gobel_boxes[0].xu, gobel_boxes[0].yl, gobel_boxes[0].yu,
        Fraction(0), Fraction(8, 100),
    )
    assert verify_gobel_corner_test(bad_anchor_tilt) is None

    # (c) middle square shifted 0.30 farther from anchor (offset > 0.61) -> must fail
    bad_mid_pos = list(gobel_boxes)
    bad_mid_pos[8] = TileBox(
        gobel_boxes[8].xl + Fraction(30, 100), gobel_boxes[8].xu + Fraction(30, 100),
        gobel_boxes[8].yl, gobel_boxes[8].yu,
        Fraction(707, 1000), Fraction(708, 1000),
    )
    assert verify_gobel_corner_test(bad_mid_pos) is None

    # (d) row tile shifted 0.30 off-grid (chord location fails |m+k| <= 1/4) -> must fail
    bad_row_shift = list(gobel_boxes)
    bad_row_shift[2] = TileBox(
        gobel_boxes[2].xl + Fraction(30, 100), gobel_boxes[2].xu + Fraction(30, 100),
        gobel_boxes[2].yl, gobel_boxes[2].yu,
        Fraction(0), Fraction(0),
    )
    assert verify_gobel_corner_test(bad_row_shift) is None

    corner_controls = {
        "gobel_exact_positive": gobel_pos,
        "mid_tilt_0.58_rejected": True,
        "anchor_tilt_0.08_rejected": True,
        "mid_shifted_0.30_rejected": True,
        "row_tile_shifted_0.30_rejected": True,
    }
    print("CORNER CONTROLS ALL PASSED:", corner_controls)

    out = {
        "zip_exclusions_sampled": zip_results,
        "attained_projections_checked": attained_results,
        "negative_controls": neg_controls,
        "corner_test_controls": corner_controls,
    }
    OUT_JSON.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
