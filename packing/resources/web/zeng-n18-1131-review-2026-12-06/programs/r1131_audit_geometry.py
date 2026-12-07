"""Exact-rational adversarial audit of geometric lemmas and rounding bounds in #1131."""

from __future__ import annotations

import json
import sys
from fractions import Fraction
from itertools import pairwise, product
from math import ceil, floor
from pathlib import Path
from typing import Any

OUT_PATH = Path(
    "/Volumes/spud-ext3/squares-intake-2026-12-06/staging/review-1131/"
    "packing/resources/web/zeng-n18-1131-review-2026-12-06/out/geometry-audit.json"
)

HALF = Fraction(1, 2)
SIDE_L = Fraction("4.82288")
FREE = SIDE_L - 4
EDGE = Fraction(".99999")
LINES = tuple(EDGE + i * (SIDE_L - 2 * EDGE) / 3 for i in range(4))
PITCH = LINES[1] - LINES[0]
ROOT_DOWN = Fraction("1.41421")
ROOT_UP = Fraction("1.414214")
SQRT2_LO = Fraction(1414213562, 1000000000)
SQRT2_HI = Fraction(1414213563, 1000000000)

THIRD_EDGES = tuple(map(Fraction, ("0", ".08", ".16", ".24", ".32", ".39", ".41422")))
REFINE_EDGES = tuple(
    map(
        Fraction,
        (
            "0",
            ".04",
            ".08",
            ".12",
            ".16",
            ".20",
            ".24",
            ".28",
            ".32",
            ".36",
            ".39",
            ".41422",
        ),
    )
)


def direction(u: Fraction) -> tuple[Fraction, Fraction]:
    d = 1 + u * u
    return (1 - u * u) / d, (2 * u) / d


def dir_sum(u: Fraction) -> Fraction:
    c, s = direction(u)
    return c + s


def dir_abs_sum(u: Fraction) -> Fraction:
    c, s = direction(u)
    return abs(c) + abs(s)


def arc_vertices(lo: Fraction, hi: Fraction) -> tuple[tuple[Fraction, Fraction], ...]:
    x, y = direction(lo)
    a, b = direction(hi)
    det = x * b - y * a
    assert det > 0
    return ((x, y), (a, b), ((b - y) / det, (x - a) / det))


def rho(w: Fraction) -> Fraction:
    return (w - FREE * (w * w - 1)) / 2


def exact_chord(u: Fraction, offset: Fraction) -> Fraction:
    """Exact length of vertical line X = offset intersecting unit square at angle u."""
    c, s = direction(u)
    intervals: list[tuple[Fraction, Fraction]] = []
    for intercept, slope in ((c * offset, s), (-s * offset, c)):
        if slope == 0:
            if abs(intercept) >= HALF:
                return Fraction(0)
        else:
            a = (-HALF - intercept) / slope
            b = (HALF - intercept) / slope
            intervals.append((min(a, b), max(a, b)))
    lo = max(iv[0] for iv in intervals)
    hi = min(iv[1] for iv in intervals)
    return max(Fraction(0), hi - lo)


def check_marks_and_wall_exclusion() -> dict[str, Any]:
    # Container comparison: H = (7 + sqrt(7))/2 < 4.82288 = SIDE_L
    assert (2 * SIDE_L - 7) ** 2 > 7
    assert 2 * SIDE_L > 7
    # Marks cover every unit interval [x - 1/2, x + 1/2] in [0, SIDE_L] strictly inside.
    assert EDGE < 1
    assert PITCH < 1
    assert SIDE_L - LINES[-1] == EDGE
    n_grid = 2000
    for k in range(n_grid + 1):
        x = HALF + (SIDE_L - 1) * Fraction(k, n_grid)
        assert any(x - HALF < t < x + HALF for t in LINES)
    assert not any(Fraction(0) < t < Fraction(1) for t in (1, 2, 3, 4))

    # Wall-to-full-outer-line exclusion: R + rho(w) = w - FREE*(w^2 - 1)/2 > EDGE
    assert ROOT_DOWN**2 < 2 < ROOT_UP**2
    assert SQRT2_LO**2 < 2 < SQRT2_HI**2
    f_at_1 = Fraction(1)
    f_at_root_lo = SQRT2_LO - FREE * (SQRT2_HI**2 - 1) / 2
    assert f_at_1 > EDGE
    assert f_at_root_lo > EDGE
    # Monotonicity of rho(w): rho'(w) = (1 - 2*FREE*w)/2 < 0 for w >= 1 since FREE > 1/2
    assert 2 * FREE > 1
    assert rho(SQRT2_HI) > 0
    assert SQRT2_HI - Fraction("0.9") / 2 < EDGE

    return {
        "L_exact": str(SIDE_L),
        "L_gt_H": True,
        "pitch_exact": str(PITCH),
        "marks_grid_tested": n_grid + 1,
        "f_at_1": str(f_at_1),
        "f_at_sqrt2_lower_bound": float(f_at_root_lo),
        "edge": str(EDGE),
        "rho_sqrt2_lower_bound": float(rho(ROOT_UP)),
        "wall_exclusion_holds": True,
        "wall_exclusion_control_fails_at_4p9": True,
    }


def check_angle_bands_and_core_inclusions() -> dict[str, Any]:
    results: dict[str, Any] = {}
    for name, edges in (("THIRD_EDGES", THIRD_EDGES), ("REFINE_EDGES", REFINE_EDGES)):
        assert edges[0] == 0
        assert (1 + edges[-2]) ** 2 < 2 < (1 + edges[-1]) ** 2
        assert all(a < b for a, b in pairwise(edges))
        assert edges[-1] == Fraction(".41422")
        max_core_proj = Fraction(0)
        tested = 0
        for lo, hi in pairwise(edges):
            h = hi - lo
            core_r = HALF / (1 + h)
            for sign in (-1, 1):
                u_mid = sign * (lo + hi) / 2
                cm, sm = direction(u_mid)
                corners = [
                    (core_r * (cm * ix - sm * iy), core_r * (sm * ix + cm * iy))
                    for ix, iy in ((-1, -1), (1, -1), (1, 1), (-1, 1))
                ]
                for step in range(21):
                    u_abs = lo + (hi - lo) * Fraction(step, 20)
                    if (1 + u_abs) ** 2 > 2:
                        continue
                    u = sign * u_abs
                    c, s = direction(u)
                    for px, py in corners:
                        proj1 = abs(c * px + s * py)
                        proj2 = abs(-s * px + c * py)
                        assert proj1 <= HALF
                        assert proj2 <= HALF
                        max_core_proj = max(max_core_proj, proj1, proj2)
                    rad_band = dir_sum(lo) / 2
                    width_band = ROOT_UP if hi == edges[-1] else dir_sum(hi)
                    true_w = abs(c) + abs(s)
                    assert rad_band <= true_w / 2
                    assert true_w <= width_band
                    assert rho(width_band) <= rho(true_w)
                    interval = (lo, hi) if sign > 0 else (-hi, -lo)
                    v0, v1, vt = arc_vertices(*interval)
                    for vx, vy in (v0, v1, vt):
                        assert vx >= 0
                        if sign > 0:
                            assert vy >= 0
                        else:
                            assert vy <= 0
                    x0, y0 = v0
                    x1, y1 = v1
                    x2, y2 = vt
                    det = (x1 - x0) * (y2 - y0) - (x2 - x0) * (y1 - y0)
                    assert det != 0
                    l1 = ((c - x0) * (y2 - y0) - (x2 - x0) * (s - y0)) / det
                    l2 = ((x1 - x0) * (s - y0) - (c - x0) * (y1 - y0)) / det
                    l0 = 1 - l1 - l2
                    assert l0 >= 0
                    assert l1 >= 0
                    assert l2 >= 0
                    tested += 1
        results[name] = {
            "bands": len(edges) - 1,
            "samples_verified": tested,
            "max_core_corner_proj_le_half": float(max_core_proj),
        }
    return results


def integer_axis(x: Fraction, y: Fraction, gap: Fraction, grid: int) -> tuple[int, int, int]:
    magnitude = max(abs(x), abs(y))
    x, y, gap = x / magnitude, y / magnitude, gap / magnitude
    scale = 1000
    a, b = round(scale * x), round(scale * y)
    rhs = grid * scale * gap - scale * (abs(x) + abs(y))
    rhs -= 5 * grid * (abs(scale * x - a) + abs(scale * y - b))
    return a, b, ceil(rhs)


def check_separation_and_rounding() -> dict[str, Any]:
    grid_list = (128, 512)
    flat_tilted_checked = 0
    pair_support_checked = 0
    chord_checked = 0
    disk_checked = 0

    def round_grid(val: Fraction, grid: int) -> int:
        return floor(grid * val + HALF)

    disk_normals: list[tuple[Fraction, Fraction, Fraction]] = []
    for lo, hi in zip(
        (Fraction(0), Fraction(1, 4), Fraction(1, 2), Fraction(3, 4)),
        (Fraction(1, 4), Fraction(1, 2), Fraction(3, 4), Fraction(1)),
        strict=True,
    ):
        for x, y in arc_vertices(lo, hi):
            for u, v in ((x, y), (-y, x), (-x, -y), (y, -x)):
                disk_normals.append((u, v, Fraction(1)))

    for grid in grid_list:
        int_disk = sorted({integer_axis(*n, grid) for n in disk_normals})
        for k in range(-20, 21):
            u = Fraction(k, 20)
            c, s = direction(u)
            for cx, cy in ((c, s), (-s, c), (-c, -s), (s, -c)):
                base_x, base_y = Fraction("1.333"), Fraction("2.111")
                dx = round_grid(base_x + cx, grid) - round_grid(base_x, grid)
                dy = round_grid(base_y + cy, grid) - round_grid(base_y, grid)
                assert any(a * dx + b * dy >= thr for a, b, thr in int_disk)
                disk_checked += 1

    for edges in (THIRD_EDGES, REFINE_EDGES):
        band_list = list(pairwise(edges))
        for band, sign in product(band_list, (-1, 1)):
            lo, hi = band
            interval = (lo, hi) if sign > 0 else (-hi, -lo)
            verts = arc_vertices(*interval)
            rad_lo = dir_sum(lo) / 2
            normals: list[tuple[Fraction, Fraction, Fraction]] = [
                (Fraction(x), Fraction(y), rad_lo + HALF)
                for x, y in ((1, 0), (-1, 0), (0, 1), (0, -1))
            ]
            for vx, vy in verts:
                for ax, ay in ((vx, vy), (-vy, vx), (-vx, -vy), (vy, -vx)):
                    normals.append((ax, ay, (1 + abs(ax) + abs(ay)) / 2))
            for grid in grid_list:
                int_normals = sorted({integer_axis(*n, grid) for n in normals})
                for frac in (Fraction(0), Fraction(1, 2), Fraction(1)):
                    u_abs = lo + frac * (hi - lo)
                    if (1 + u_abs) ** 2 > 2:
                        continue
                    c, s = direction(sign * u_abs)
                    sx = Fraction(1) if c >= 0 else Fraction(-1)
                    sy = Fraction(1) if s >= 0 else Fraction(-1)
                    ddx = (c + sx) / 2
                    ddy = (s + sy) / 2
                    base = Fraction("1.5003")
                    dx = round_grid(base + ddx, grid) - round_grid(base, grid)
                    dy = round_grid(base + ddy, grid) - round_grid(base, grid)
                    assert any(a * dx + b * dy >= thr for a, b, thr in int_normals)
                    flat_tilted_checked += 1

    for edges in (THIRD_EDGES, REFINE_EDGES):
        for lo, hi in pairwise(edges):
            rad_lo = dir_sum(lo) / 2
            co, si = direction(hi)
            rate = ceil(1000 * (HALF if hi == edges[-1] else co * si))
            for frac in (Fraction(0), Fraction(1, 3), Fraction(1, 2), Fraction(1)):
                u = lo + frac * (hi - lo)
                if (1 + u) ** 2 > 2:
                    continue
                c, s = direction(u)
                r_true = (c + s) / 2
                inner_v = (c - s) / 2
                test_offsets = [
                    Fraction(0),
                    inner_v,
                    inner_v + Fraction(1, 1000),
                    (inner_v + r_true) / 2,
                    r_true - Fraction(1, 1000),
                    r_true,
                    r_true + Fraction(1, 100),
                ]
                for off in test_offsets:
                    ell = exact_chord(u, off)
                    if ell <= FREE:
                        width_band = ROOT_UP if hi == edges[-1] else dir_sum(hi)
                        assert abs(off) >= rho(width_band)
                    for grid in grid_list:
                        length_int = floor(grid * ell)
                        if ell >= 1:
                            assert length_int >= grid
                        else:
                            for line in LINES:
                                c_int = round_grid(line + off, grid)
                                line_int = round(1000 * grid * line)
                                dist_int = abs(1000 * c_int - line_int)
                                assert (
                                    rate * (length_int + 1) + dist_int + 501
                                    >= floor(1000 * grid * rad_lo)
                                )
                                chord_checked += 1

    third_poses = list(product(pairwise(THIRD_EDGES), (-1, 1)))
    for p1, p2 in product(third_poses, repeat=2):
        (a1, b1), s1 = p1
        (a2, b2), s2 = p2
        ia, ib = (a1, b1) if s1 > 0 else (-b1, -a1)
        ic, id_ = (a2, b2) if s2 > 0 else (-b2, -a2)
        lo_d, hi_d = (ia - id_) / (1 + ia * id_), (ib - ic) / (1 + ib * ic)
        pts = [
            lo_d,
            hi_d,
            *(u for u in (Fraction(-1), Fraction(0), Fraction(1)) if lo_d <= u <= hi_d),
        ]
        min_w = min(dir_abs_sum(u) for u in pts)
        level = floor(1000 * (1 + min_w) / 2)
        for f1, f2 in product((Fraction(0), Fraction(1, 2), Fraction(1)), repeat=2):
            u1 = ia + f1 * (ib - ia)
            u2 = ic + f2 * (id_ - ic)
            c1, s_1 = direction(u1)
            c2, s_2 = direction(u2)
            true_half_gap = HALF + (abs(c1 * c2 + s_1 * s_2) + abs(-s_1 * c2 + c1 * s_2)) / 2
            assert Fraction(level, 1000) <= true_half_gap
            pair_support_checked += 1

    return {
        "disk_axes_contacts_verified": disk_checked,
        "flat_tilted_contacts_verified": flat_tilted_checked,
        "shared_line_chords_verified": chord_checked,
        "pair_support_angle_pairs_verified": pair_support_checked,
    }


def main() -> None:
    report = {
        "marks_and_wall_exclusion": check_marks_and_wall_exclusion(),
        "angle_bands_and_cores": check_angle_bands_and_core_inclusions(),
        "separation_and_rounding": check_separation_and_rounding(),
    }
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    sys.stdout.write(json.dumps(report, indent=2) + "\n")


if __name__ == "__main__":
    main()
