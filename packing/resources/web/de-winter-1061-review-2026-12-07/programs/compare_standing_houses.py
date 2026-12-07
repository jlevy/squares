"""Compare #1061 exact algebraic realizations against standing houses and #1037 n295.cert.

Computes for all 12 counts (11 requested + dependency-only 259):
1. Exact side difference (standing_house_side - exact_algebraic_side) using 150-digit
   exact rational bisection of S.poly and exact gmpy2.mpq house bounds.
2. Whether the 12-place upward-rounded display ceiling changes.
3. Exact comparison of n = 295 against #1037's retained GeiserX rational certificate
   (geiserx-exact-1037-2026-11-22/source/rational/n295.cert.gz), settling the open
   gain comparison noted in think-l9fk.
4. Optimal D4 pose-by-pose correspondence (bijectivity, max center move across all
   squares and across non-free squares, max orientation turn mod 90 deg) against
   main's standing witness (and against #1037's n295.cert.gz at n = 295).
"""

from __future__ import annotations

import gzip
import json
import math
import pathlib
import sys
import time
from typing import Any

import gmpy2
from gmpy2 import mpq, mpz
import mpmath
import yaml

COUNTS_ALL: tuple[int, ...] = (109, 129, 172, 175, 199, 237, 259, 262, 268, 269, 292, 295)
DEPENDENCY_ONLY: frozenset[int] = frozenset({259})


def log(msg: str) -> None:
    sys.stdout.write(msg + "\n")
    sys.stdout.flush()


def eval_zpoly_at_mpq_sign(coeffs_asc: list[Any], x: Any) -> int:
    p = x.numerator
    q = x.denominator
    d = len(coeffs_asc) - 1
    acc = coeffs_asc[d]
    q_pow = mpz(1)
    for k in range(d - 1, -1, -1):
        q_pow *= q
        acc = acc * p + coeffs_asc[k] * q_pow
    return 1 if acc > 0 else (-1 if acc < 0 else 0)


def refine_root(coeffs_asc: list[Any], lo_str: str, hi_str: str, bits: int = 500) -> tuple[Any, Any]:
    lo = mpq(lo_str)
    hi = mpq(hi_str)
    s_lo = eval_zpoly_at_mpq_sign(coeffs_asc, lo)
    s_hi = eval_zpoly_at_mpq_sign(coeffs_asc, hi)
    assert s_lo * s_hi < 0
    target = mpq(1, mpz(1) << bits)
    while (hi - lo) > target:
        mid = (lo + hi) / 2
        if eval_zpoly_at_mpq_sign(coeffs_asc, mid) == s_lo:
            lo = mid
        else:
            hi = mid
    return lo, hi


def eval_float_poly(coeffs_str: list[str], t: float) -> float:
    acc = 0.0
    t_pow = 1.0
    for s in coeffs_str:
        c = float(mpq(s))
        acc += c * t_pow
        t_pow *= t
    return acc


def d4_transform(x: float, y: float, ang_deg: float, sym: int) -> tuple[float, float, float]:
    """Apply one of the 8 D4 symmetries to centered coordinates (x, y) and angle mod 90 deg."""
    # sym in 0..7: sym = 4*flip + rot
    flip = sym // 4
    rot = sym % 4
    if flip:
        x = -x
        ang_deg = (-ang_deg) % 90.0
    for _ in range(rot):
        x, y = -y, x
        ang_deg = (ang_deg + 90.0) % 90.0
    return x, y, ang_deg % 90.0


def angle_diff_mod90(a: float, b: float) -> float:
    d = abs((a - b) % 90.0)
    return min(d, 90.0 - d)


def match_poses_d4(
    poses_a: list[tuple[float, float, float, bool]],
    poses_b: list[tuple[float, float, float]],
) -> dict[str, Any]:
    """Find best D4 symmetry matching poses_a (centered, with free flag) to poses_b (centered)."""
    n = len(poses_a)
    assert len(poses_b) == n
    best: dict[str, Any] | None = None

    for sym in range(8):
        ta = [(*d4_transform(x, y, ang, sym), free) for (x, y, ang, free) in poses_a]
        # Nearest-neighbor matching from ta to poses_b
        used: set[int] = set()
        one_to_one = True
        max_dist = 0.0
        max_nonfree_dist = 0.0
        max_ang = 0.0
        max_nonfree_ang = 0.0
        sum_dist = 0.0

        for x1, y1, a1, is_free in ta:
            best_j = -1
            best_d2 = float("inf")
            for j, (x2, y2, _) in enumerate(poses_b):
                d2 = (x1 - x2) ** 2 + (y1 - y2) ** 2
                if d2 < best_d2:
                    best_d2 = d2
                    best_j = j
            if best_j in used:
                one_to_one = False
            used.add(best_j)
            d = math.sqrt(best_d2)
            ad = angle_diff_mod90(a1, poses_b[best_j][2])
            sum_dist += d
            if d > max_dist:
                max_dist = d
            if ad > max_ang:
                max_ang = ad
            if not is_free:
                if d > max_nonfree_dist:
                    max_nonfree_dist = d
                if ad > max_nonfree_ang:
                    max_nonfree_ang = ad

        cand = {
            "d4_symmetry_index": sym,
            "one_to_one": one_to_one,
            "matched_unique": len(used),
            "max_center_move": max_dist,
            "max_nonfree_center_move": max_nonfree_dist,
            "mean_center_move": sum_dist / n,
            "max_turn_deg_mod90": max_ang,
            "max_nonfree_turn_deg_mod90": max_nonfree_ang,
        }
        if best is None or (
            (not best["one_to_one"] and cand["one_to_one"])
            or (best["one_to_one"] == cand["one_to_one"] and cand["mean_center_move"] < best["mean_center_move"])
        ):
            best = cand

    assert best is not None
    return best


def load_known_best_poses(yaml_path: pathlib.Path) -> tuple[Any, list[tuple[float, float, float]]]:
    data = yaml.safe_load(yaml_path.read_text())["witness"]
    side = mpq(str(data["side"]))
    half_s = float(side) / 2.0
    poses: list[tuple[float, float, float]] = []
    for sq in data["squares"]:
        cx = float(mpq(str(sq["center"][0]))) - half_s
        cy = float(mpq(str(sq["center"][1]))) - half_s
        bx = float(mpq(str(sq["basis"][0])))
        by = float(mpq(str(sq["basis"][1])))
        ang = math.degrees(math.atan2(by, bx)) % 90.0
        poses.append((cx, cy, ang))
    return side, poses


def load_cert_poses(cert_gz_path: pathlib.Path) -> tuple[Any, list[tuple[float, float, float]]]:
    lines = [
        ln.strip()
        for ln in gzip.decompress(cert_gz_path.read_bytes()).decode().splitlines()
        if ln.strip()
    ]
    n_str, side_str = lines[0].split()
    n = int(n_str)
    side = mpq(side_str)
    xs: list[float] = []
    ys: list[float] = []
    angs: list[float] = []
    for ln in lines[1 : n + 1]:
        x_s, y_s, t_s = ln.split()
        x = float(mpq(x_s))
        y = float(mpq(y_s))
        u = float(mpq(t_s))
        ang = math.degrees(2.0 * math.atan(u)) % 90.0
        xs.append(x)
        ys.append(y)
        angs.append(ang)
    # Center using box midpoint (works whether coordinates are in [0, S] or [-S/2, S/2])
    mid_x = 0.5 * (min(xs) + max(xs))
    mid_y = 0.5 * (min(ys) + max(ys))
    poses = [(x - mid_x, y - mid_y, a) for x, y, a in zip(xs, ys, angs, strict=True)]
    return side, poses


def ceil_12(q: Any) -> str:
    """12-place upward-rounded decimal display string for exact mpq."""
    scale = mpz(10**12)
    scaled = q * scale
    num = scaled.numerator
    den = scaled.denominator
    # ceiling division for positive rational
    q_int = (num + den - 1) // den
    whole, frac = divmod(int(q_int), 10**12)
    return f"{whole}.{frac:012d}"


def main() -> None:
    t0 = time.perf_counter()
    repo = pathlib.Path(__file__).resolve().parents[5]
    source_root = repo / "packing/resources/web/de-winter-1060-1063-2026-11-21"
    out_dir = pathlib.Path(__file__).resolve().parents[1] / "out"
    out_dir.mkdir(parents=True, exist_ok=True)

    results: dict[str, Any] = {}
    for n in COUNTS_ALL:
        gz_path = source_root / f"algebraic/n{n}/n{n}.minpoly.json.gz"
        d = json.loads(gzip.decompress(gz_path.read_bytes()))
        s_poly = [mpz(c) for c in d["S"]["poly"]]
        s_lo, s_hi = refine_root(s_poly, d["S"]["interval"][0], d["S"]["interval"][1], bits=500)

        # Load case frontmatter & standing witness
        case_path = repo / f"packing/frontier/n-{n:03d}.md"
        fm = yaml.safe_load(case_path.read_text().split("---")[1])["packing"]
        rub = fm["reported_upper_bound"]
        vub = fm["verified_upper_bound"]
        house_side = mpq(str(vub["exact_form"]))
        _, house_poses = load_known_best_poses(repo / f"packing/witnesses/known-best/n-{n:03d}.yaml")

        # If house_side lies inside the 500-bit bracket, refine until separated
        bits = 500
        while s_lo <= house_side <= s_hi and bits < 4000:
            bits *= 2
            s_lo, s_hi = refine_root(s_poly, str(s_lo), str(s_hi), bits=bits)

        # Extract float poses of algebraic witness centered in [-S/2, S/2]
        t_approx = float(d["field"]["t_approx"])
        half_s = float(s_lo) / 2.0
        alg_poses: list[tuple[float, float, float, bool]] = []
        for sq in d["squares"]:
            x = eval_float_poly(sq["x"], t_approx) - half_s
            y = eval_float_poly(sq["y"], t_approx) - half_s
            u = eval_float_poly(sq["u"], t_approx)
            ang = math.degrees(2.0 * math.atan(u)) % 90.0
            alg_poses.append((x, y, ang, bool(sq.get("free", False))))

        gain_lo = house_side - s_hi
        gain_hi = house_side - s_lo
        if gain_lo > 0:
            relation = "strictly-below-main-house"
        elif gain_hi < 0:
            relation = "strictly-above-main-house"
        else:
            relation = "undecided"

        with mpmath.workprec(300):
            mid_q = (gain_lo + gain_hi) / 2
            gain_mid = mpmath.mpf(int(mid_q.numerator)) / mpmath.mpf(int(mid_q.denominator))
            gain_str = mpmath.nstr(gain_mid, 10)

        # Check 12-place upward display ceiling
        alg_ceil_lo = ceil_12(s_lo)
        alg_ceil_hi = ceil_12(s_hi)
        assert alg_ceil_lo == alg_ceil_hi
        house_ceil = ceil_12(house_side)

        pose_match_main = match_poses_d4(alg_poses, house_poses)

        entry: dict[str, Any] = {
            "n": n,
            "dependency_only": n in DEPENDENCY_ONLY,
            "main_house_credit": {
                "found_by": rub.get("found_by"),
                "improved_by": rub.get("improved_by"),
                "source_key": rub.get("source_key"),
            },
            "main_house_ceil_12": house_ceil,
            "alg_ceil_12": alg_ceil_hi,
            "display_12_changes_vs_main": (alg_ceil_hi != house_ceil),
            "relation_vs_main_house": relation,
            "gain_below_main_house": gain_str,
            "pose_match_vs_main": pose_match_main,
        }

        if n == 295:
            cert_path = (
                repo
                / "packing/resources/web/geiserx-exact-1037-2026-11-22/source/rational/n295.cert.gz"
            )
            c_side, c_poses = load_cert_poses(cert_path)
            cg_lo = c_side - s_hi
            cg_hi = c_side - s_lo
            if cg_lo > 0:
                c_rel = "strictly-below-1037-geiserx-cert"
            elif cg_hi < 0:
                c_rel = "strictly-above-1037-geiserx-cert"
            else:
                c_rel = "undecided"
            with mpmath.workprec(300):
                cg_mid_q = (cg_lo + cg_hi) / 2
                cg_mid = mpmath.mpf(int(cg_mid_q.numerator)) / mpmath.mpf(
                    int(cg_mid_q.denominator)
                )
                cg_str = mpmath.nstr(cg_mid, 10)
            entry["comparison_vs_1037_geiserx_cert"] = {
                "cert_path": "packing/resources/web/geiserx-exact-1037-2026-11-22/source/rational/n295.cert.gz",
                "cert_ceil_12": ceil_12(c_side),
                "display_12_changes_vs_1037": (alg_ceil_hi != ceil_12(c_side)),
                "relation": c_rel,
                "gain_below_1037_cert": cg_str,
                "pose_match_vs_1037": match_poses_d4(alg_poses, c_poses),
            }

        results[str(n)] = entry
        log(
            f"n={n:3d}: {relation} by {gain_str} | "
            f"12dp_change={entry['display_12_changes_vs_main']} | "
            f"main_match_1to1={pose_match_main['one_to_one']} "
            f"max_nonfree_move={pose_match_main['max_nonfree_center_move']:.3e} "
            f"max_move={pose_match_main['max_center_move']:.3e}"
        )
        if n == 295:
            c295 = entry["comparison_vs_1037_geiserx_cert"]
            pm = c295["pose_match_vs_1037"]
            log(
                f"  n=295 vs #1037 GeiserX cert: {c295['relation']} by {c295['gain_below_1037_cert']} | "
                f"12dp_change={c295['display_12_changes_vs_1037']} | "
                f"match_1to1={pm['one_to_one']} max_nonfree_move={pm['max_nonfree_center_move']:.3e} "
                f"max_move={pm['max_center_move']:.3e}"
            )

    payload = {
        "schema": "standing-comparison-1061-v1",
        "issue": 1061,
        "bead": "think-l9fk",
        "elapsed_seconds": round(time.perf_counter() - t0, 3),
        "counts": results,
    }
    (out_dir / "standing-comparison-receipt.json").write_text(
        json.dumps(payload, indent=2) + "\n"
    )
    log(f"Comparison receipt written in {payload['elapsed_seconds']:.2f}s")


if __name__ == "__main__":
    main()
