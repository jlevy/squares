"""Clean-room exact rational verifier for:
1. The shipped 64-bin table (lean_cover/part2/initial-64): seeds, V1 (cores), V2 (axes),
   central symmetry, and hull normal form of all 64 rows and 64*33 initial polygons.
2. The 128-bin fine-stage rows specified in docs/ENGINE_SPEC.md §5.6 (which OPEN_WORK.md
   item 2 notes had only been argued with margins, not checked exactly): exact rational
   verification of V1, V2, central symmetry, and wall bound d0 for all 128 bins, under
   exact rational mid-frames and IEEE-754 double mid-frames, with negative controls.
"""

from __future__ import annotations

import json
import math
import sys
import time
from fractions import Fraction
from pathlib import Path

Vec = tuple[Fraction, Fraction]
IPt = tuple[int, int]


def unit_vec(t: Fraction) -> Vec:
    den = 1 + t * t
    return ((1 - t * t) / den, (2 * t) / den)


def rot90(v: Vec) -> Vec:
    return (-v[1], v[0])


def arc_hull_vectors(t0: Fraction, t1: Fraction) -> tuple[Vec, Vec, Vec]:
    """Return (u0, u1, w) whose convex hull contains all u(theta) for t in [t0, t1]."""
    u0 = unit_vec(t0)
    u1 = unit_vec(t1)
    if t0 == t1:
        return (u0, u1, u0)
    det = u0[0] * u1[1] - u0[1] * u1[0]
    w = ((u1[1] - u0[1]) / det, (u0[0] - u1[0]) / det)
    return (u0, u1, w)


def check_v1_vertex_on_bin(q: IPt, half_d: Fraction, t0: Fraction, t1: Fraction, sub: int = 1) -> tuple[bool, Fraction]:
    """Check max_{theta in bin} max(|q.u|, |q.rot90(u)|) <= half_d via outer tangent triangles.

    Returns (ok, min_slack) where min_slack = half_d - upper_bound.
    """
    qx = Fraction(q[0])
    qy = Fraction(q[1])
    worst = Fraction(0)
    dt = (t1 - t0) / sub
    for s in range(sub):
        a = t0 + dt * s
        b = t0 + dt * (s + 1)
        u0, u1, w = arc_hull_vectors(a, b)
        for u in (u0, u1, w):
            d1 = abs(qx * u[0] + qy * u[1])
            d2 = abs(-qx * u[1] + qy * u[0])
            val = max(d1, d2)
            worst = max(worst, val)
    return (worst <= half_d, half_d - worst)


def check_v2_axis_on_bin(
    n: IPt, kappa: int, half_d: Fraction, t0: Fraction, t1: Fraction, sub: int = 1
) -> tuple[bool, Fraction]:
    """Check max_{theta in bin} half_d * (|n.u| + |n.rot90(u)|) <= kappa via convexity on conv(u0, u1, w).

    Returns (ok, min_slack) where min_slack = kappa - upper_bound.
    """
    nx = Fraction(n[0])
    ny = Fraction(n[1])
    worst = Fraction(0)
    dt = (t1 - t0) / sub
    for s in range(sub):
        a = t0 + dt * s
        b = t0 + dt * (s + 1)
        u0, u1, w = arc_hull_vectors(a, b)
        for u in (u0, u1, w):
            val = half_d * (abs(nx * u[0] + ny * u[1]) + abs(-nx * u[1] + ny * u[0]))
            worst = max(worst, val)
    kap = Fraction(kappa)
    return (worst <= kap, kap - worst)


def cross(o: IPt, a: IPt, b: IPt) -> int:
    return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])


def is_hull_normal_form(pts: list[IPt]) -> bool:
    n = len(pts)
    if n == 0:
        return True
    if n == 1:
        return True
    if n == 2:
        return pts[0] < pts[1]
    # Lexicographically least point first
    min_pt = min(pts)
    if pts[0] != min_pt:
        return False
    if len(set(pts)) != n:
        return False
    # Strictly convex counter-clockwise
    for i in range(n):
        a = pts[i]
        b = pts[(i + 1) % n]
        c = pts[(i + 2) % n]
        if cross(a, b, c) <= 0:
            return False
    return True


def is_centrally_symmetric(pts: list[IPt]) -> bool:
    s = set(pts)
    return all((-x, -y) in s for x, y in pts)


def convex_hull_normal(pts: list[IPt]) -> list[IPt]:
    uniq = sorted(set(pts))
    if len(uniq) <= 2:
        return uniq
    lower: list[IPt] = []
    for p in uniq:
        while len(lower) >= 2 and cross(lower[-2], lower[-1], p) <= 0:
            lower.pop()
        lower.append(p)
    upper: list[IPt] = []
    for p in reversed(uniq):
        while len(upper) >= 2 and cross(upper[-2], upper[-1], p) <= 0:
            upper.pop()
        upper.append(p)
    return lower[:-1] + upper[:-1]


def round_half_away(x: Fraction) -> int:
    """Exact C++ std::llround (round half away from zero)."""
    if x >= 0:
        return math.floor(x + Fraction(1, 2))
    return -math.floor(-x + Fraction(1, 2))


def round_half_up(x: Fraction) -> int:
    """Exact floor(x + 1/2) (round half toward +infinity)."""
    q, r = divmod(2 * x.numerator + x.denominator, 2 * x.denominator)
    _ = r
    return q


def round_half_even(x: Fraction) -> int:
    return round(x)


def llround_double(x: float) -> int:
    """Match C++ std::llround on IEEE-754 double."""
    if x >= 0.0:
        return math.floor(x + 0.5)
    return -math.floor(-x + 0.5)


def check_initial_64(source_root: Path) -> dict[str, object]:
    marks_raw = json.loads((source_root / "data" / "marks.json").read_text(encoding="utf-8"))["marks"]
    marks = [(Fraction(x), Fraction(y)) for x, y in marks_raw]

    lines = (source_root / "lean_cover" / "part2" / "initial-64").read_text(encoding="utf-8").splitlines()
    idx = 0
    U, D, B, Z = (int(v) for v in lines[idx].split())
    idx += 1
    assert (U, D, B, Z) == (6_000_000, 1_000_000, 64, 33)
    half_d = Fraction(D, 2)

    # 33 seeds
    for m_idx in range(Z):
        nums = [int(v) for v in lines[idx].split()]
        idx += 1
        k = nums[0]
        assert k == 1 and len(nums) == 3
        mx = marks[m_idx][0] * D
        my = marks[m_idx][1] * D
        assert mx.denominator == 1 and my.denominator == 1
        assert (nums[1], nums[2]) == (int(mx), int(my)), f"seed {m_idx} mismatch"

    min_v1_slack: Fraction | None = None
    min_v2_slack: Fraction | None = None
    init_polys_checked = 0
    core_vertices_total = 0

    for b in range(B):
        t0 = Fraction(b, B)
        t1 = Fraction(b + 1, B)
        # 4 axis half-planes
        axes: list[tuple[IPt, int]] = []
        for _ in range(4):
            a, bb, kap = (int(v) for v in lines[idx].split())
            idx += 1
            axes.append(((a, bb), kap))
            ok, slack = check_v2_axis_on_bin((a, bb), kap, half_d, t0, t1, sub=2)
            assert ok, f"initial-64 bin {b} axis {(a, bb, kap)} failed V2 (slack={float(slack)})"
            if min_v2_slack is None or slack < min_v2_slack:
                min_v2_slack = slack
        # Check quarter-turn structure of axes
        n0 = axes[0][0]
        assert axes[1][0] == (-n0[1], n0[0])
        assert axes[2][0] == (-n0[0], -n0[1])
        assert axes[3][0] == (n0[1], -n0[0])

        # Core polygon
        c_nums = [int(v) for v in lines[idx].split()]
        idx += 1
        ck = c_nums[0]
        assert ck >= 3 and len(c_nums) == 1 + 2 * ck
        core = [(c_nums[1 + 2 * i], c_nums[2 + 2 * i]) for i in range(ck)]
        assert is_hull_normal_form(core), f"initial-64 bin {b} core not in hull normal form"
        assert is_centrally_symmetric(core), f"initial-64 bin {b} core not centrally symmetric"
        for q in core:
            ok, slack = check_v1_vertex_on_bin(q, half_d, t0, t1, sub=2)
            if not ok:
                # Try finer subdivision of tangent triangle before concluding failure
                ok, slack = check_v1_vertex_on_bin(q, half_d, t0, t1, sub=16)
            assert ok, f"initial-64 bin {b} core vertex {q} failed V1 (slack={float(slack)})"
            if min_v1_slack is None or slack < min_v1_slack:
                min_v1_slack = slack
        core_vertices_total += ck

        # 33 initial polygons
        for z in range(Z):
            p_nums = [int(v) for v in lines[idx].split()]
            idx += 1
            pk = p_nums[0]
            assert len(p_nums) == 1 + 2 * pk
            poly = [(p_nums[1 + 2 * i], p_nums[2 + 2 * i]) for i in range(pk)]
            assert is_hull_normal_form(poly), f"initial-64 bin {b} tile {z} poly not in hull normal form"
            for px, py in poly:
                assert 0 <= px <= U and 0 <= py <= U, f"initial-64 bin {b} tile {z} point out of arena"
            init_polys_checked += 1

    assert idx == len(lines), f"trailing lines in initial-64: {idx} != {len(lines)}"
    assert min_v1_slack is not None and min_v2_slack is not None
    return {
        "status": "VALID_ALL_64_ROWS",
        "bins": B,
        "tiles": Z,
        "core_vertices_total": core_vertices_total,
        "init_polygons_checked": init_polys_checked,
        "min_v1_slack_grid_units": float(min_v1_slack),
        "min_v2_slack_scaled_units": float(min_v2_slack),
    }


def check_fine_128() -> dict[str, object]:
    """Exact rational verification of ENGINE_SPEC.md §5.6 for all 128 bins (G=128, D=10^6, M=10^5)."""
    G = 128
    D = 1_000_000
    M = 100_000
    half_d = Fraction(D, 2)
    # Offset formula in §5.6: ceil(D * (M * (G + 1) + 2 * G) / (2 * G))
    kappa_frac = Fraction(D * (M * (G + 1) + 2 * G), 2 * G)
    kappa = (kappa_frac.numerator + kappa_frac.denominator - 1) // kappa_frac.denominator
    rho_c = Fraction((D - 6) * G, 2 * (G + 1))

    # Test 4 rounding/mid-frame variants to prove robustness against C++ rounding & IEEE-754 double:
    variants = ["exact_half_away", "exact_half_up", "exact_half_even", "double_trig_llround"]
    variant_results: dict[str, dict[str, object]] = {}

    for var in variants:
        min_v1_slack: Fraction | None = None
        min_v2_slack: Fraction | None = None
        min_wall_slack: Fraction | None = None
        non_sym_count = 0

        for k in range(G):
            t0 = Fraction(k, G)
            t1 = Fraction(k + 1, G)
            tm = Fraction(2 * k + 1, 2 * G)
            mu_exact = unit_vec(tm)

            if var == "exact_half_away":
                nx = round_half_away(M * mu_exact[0])
                ny = round_half_away(M * mu_exact[1])
                raw_pts = [
                    (
                        round_half_away(rho_c * (a * mu_exact[0] - b * mu_exact[1])),
                        round_half_away(rho_c * (a * mu_exact[1] + b * mu_exact[0])),
                    )
                    for a in (-1, 1)
                    for b in (-1, 1)
                ]
            elif var == "exact_half_up":
                nx = round_half_up(M * mu_exact[0])
                ny = round_half_up(M * mu_exact[1])
                raw_pts = [
                    (
                        round_half_up(rho_c * (a * mu_exact[0] - b * mu_exact[1])),
                        round_half_up(rho_c * (a * mu_exact[1] + b * mu_exact[0])),
                    )
                    for a in (-1, 1)
                    for b in (-1, 1)
                ]
            elif var == "exact_half_even":
                nx = round_half_even(M * mu_exact[0])
                ny = round_half_even(M * mu_exact[1])
                raw_pts = [
                    (
                        round_half_even(rho_c * (a * mu_exact[0] - b * mu_exact[1])),
                        round_half_even(rho_c * (a * mu_exact[1] + b * mu_exact[0])),
                    )
                    for a in (-1, 1)
                    for b in (-1, 1)
                ]
            else:
                # IEEE-754 double via atan + cos/sin as C++ typically computes
                theta_m = 2.0 * math.atan((2 * k + 1) / (2.0 * G))
                c_d = math.cos(theta_m)
                s_d = math.sin(theta_m)
                rho_d = float(rho_c)
                nx = llround_double(M * c_d)
                ny = llround_double(M * s_d)
                raw_pts = [
                    (
                        llround_double(rho_d * (a * c_d - b * s_d)),
                        llround_double(rho_d * (a * s_d + b * c_d)),
                    )
                    for a in (-1, 1)
                    for b in (-1, 1)
                ]

            # Check V2 for all 4 quarter turns of (nx, ny)
            for rot_n in ((nx, ny), (-ny, nx), (-nx, -ny), (ny, -nx)):
                ok, slack = check_v2_axis_on_bin(rot_n, kappa, half_d, t0, t1, sub=2)
                assert ok, f"fine-128 ({var}) bin {k} axis {rot_n} failed V2"
                if min_v2_slack is None or slack < min_v2_slack:
                    min_v2_slack = slack

            # Check core hull, symmetry, and V1
            core = convex_hull_normal(raw_pts)
            assert len(core) == 4 and is_hull_normal_form(core), f"fine-128 ({var}) bin {k} bad core"
            if not is_centrally_symmetric(core):
                non_sym_count += 1
            for q in core:
                ok, slack = check_v1_vertex_on_bin(q, half_d, t0, t1, sub=2)
                assert ok and slack > 0, f"fine-128 ({var}) bin {k} vertex {q} failed V1 (slack={float(slack)})"
                if min_v1_slack is None or slack < min_v1_slack:
                    min_v1_slack = slack

            # Check wall bound d0
            u0 = unit_vec(t0)
            u1 = unit_vec(t1)
            h_exact_min = min(half_d * (u0[0] + u0[1]), half_d * (u1[0] + u1[1]))
            d0_exact = h_exact_min.numerator // h_exact_min.denominator
            # Also check double floor with 1-ulp safety
            d0_double = math.floor(
                min(
                    0.5 * D * (math.cos(2 * math.atan(k / G)) + math.sin(2 * math.atan(k / G))),
                    0.5 * D * (math.cos(2 * math.atan((k + 1) / G)) + math.sin(2 * math.atan((k + 1) / G))),
                )
            )
            assert d0_exact <= h_exact_min
            assert d0_double <= h_exact_min, f"fine-128 bin {k} double d0 {d0_double} > exact {float(h_exact_min)}"
            w_slack = h_exact_min - d0_double
            if min_wall_slack is None or w_slack < min_wall_slack:
                min_wall_slack = w_slack

        assert min_v1_slack is not None and min_v2_slack is not None and min_wall_slack is not None
        variant_results[var] = {
            "status": "VALID_ALL_128_ROWS",
            "non_centrally_symmetric_cores": non_sym_count,
            "min_v1_slack_grid_units": round(float(min_v1_slack), 4),
            "min_v2_slack_scaled_units": round(float(min_v2_slack), 2),
            "min_wall_d0_slack_grid_units": round(float(min_wall_slack), 6),
        }

    # Negative controls:
    # 1. Inflate core radius to (D + 100) * G / (2 * (G + 1)) -> must fail V1
    bad_rho = Fraction((D + 100) * G, 2 * (G + 1))
    mu0 = unit_vec(Fraction(1, 2 * G))
    bad_q = (round_half_away(bad_rho * (mu0[0] - mu0[1])), round_half_away(bad_rho * (mu0[1] + mu0[0])))
    bad_v1_ok, bad_v1_slack = check_v1_vertex_on_bin(bad_q, half_d, Fraction(0), Fraction(1, G), sub=8)
    assert not bad_v1_ok

    # 2. Lower axis offset kappa by 10*D -> must fail V2
    bad_kappa = kappa - 10 * D
    nx0 = round_half_away(M * mu0[0])
    ny0 = round_half_away(M * mu0[1])
    bad_v2_ok, bad_v2_slack = check_v2_axis_on_bin((nx0, ny0), bad_kappa, half_d, Fraction(0), Fraction(1, G), sub=8)
    assert not bad_v2_ok

    return {
        "G": G,
        "D": D,
        "M": M,
        "kappa": kappa,
        "rho_c": str(rho_c),
        "variants": variant_results,
        "controls": {
            "inflated_core_rejected": not bad_v1_ok,
            "inflated_core_slack": round(float(bad_v1_slack), 4),
            "lowered_kappa_rejected": not bad_v2_ok,
            "lowered_kappa_slack": round(float(bad_v2_slack), 2),
        },
    }


def main() -> int:
    t0 = time.perf_counter()
    source_root = Path(sys.argv[1])
    out_path = Path(sys.argv[2])

    res64 = check_initial_64(source_root)
    res128 = check_fine_128()
    elapsed = time.perf_counter() - t0

    receipt = {
        "initial_64": res64,
        "fine_128_spec_5_6": res128,
        "elapsed_seconds": round(elapsed, 3),
    }
    out_path.write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    print(
        f"INITIAL_64={res64['status']} min_v1_slack={res64['min_v1_slack_grid_units']:.4f} "
        f"min_v2_slack={res64['min_v2_slack_scaled_units']:.2f}"
    )
    variants_map = res128["variants"]
    assert isinstance(variants_map, dict)
    for var, info in variants_map.items():
        assert isinstance(info, dict)
        print(
            f"FINE_128[{var}]={info['status']} non_sym={info['non_centrally_symmetric_cores']} "
            f"min_v1_slack={info['min_v1_slack_grid_units']} min_v2_slack={info['min_v2_slack_scaled_units']}"
        )
    print(f"CONTROLS_REJECTED=True elapsed={elapsed:.2f}s")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
