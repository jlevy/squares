#!/usr/bin/env python3
"""Synthetic self-tests for the clean-room verifier ``r1269_1270_exact.py``.

Executed before running on any submission file or reading any producer code.
Covers exact unit-square shape checks, wall containment, Method A vs Method B
differential agreement across 300 random/adversarial rational square pairs,
ceiling rounding, and the exact integer Göbel comparison.
"""

from __future__ import annotations

import json
import random
import sys
from fractions import Fraction
from pathlib import Path

from r1269_1270_exact import (
    Square,
    _edge_normals,
    _project_interval,
    ceiling_decimal,
    check_gobel_636_inequality,
    clip_twice_area_method_b,
    decide_squares,
    exact_terminating_decimal,
    sat_gap_method_a,
    verify_unit_square,
)


def _sq_from_pythag(cx: Fraction, cy: Fraction, t: Fraction) -> Square:
    """Exact unit square centered at (cx, cy) with rational tangent half-angle t."""
    denom = 1 + t * t
    ux = (1 - t * t) / denom
    uy = (2 * t) / denom
    vx, vy = -uy, ux
    h = Fraction(1, 2)
    return (
        (cx - h * ux - h * vx, cy - h * uy - h * vy),
        (cx + h * ux - h * vx, cy + h * uy - h * vy),
        (cx + h * ux + h * vx, cy + h * uy + h * vy),
        (cx - h * ux + h * vx, cy - h * uy + h * vy),
    )


def run_selftest() -> dict[str, object]:
    checks: list[dict[str, object]] = []

    def record(name: str, ok: bool, detail: str = "") -> None:
        checks.append({"name": name, "passed": ok, "detail": detail})

    # K0a: 2x2 exact touching grid in [0, 2]^2
    grid4 = [
        _sq_from_pythag(Fraction(1, 2), Fraction(1, 2), Fraction(0)),
        _sq_from_pythag(Fraction(3, 2), Fraction(1, 2), Fraction(0)),
        _sq_from_pythag(Fraction(1, 2), Fraction(3, 2), Fraction(0)),
        _sq_from_pythag(Fraction(3, 2), Fraction(3, 2), Fraction(0)),
    ]
    d_grid = decide_squares(grid4, Fraction(2))
    record(
        "K0a_2x2_touching_grid",
        d_grid.valid and d_grid.touching_pairs == 6 and d_grid.wall_contacts == 16,
        f"valid={d_grid.valid}, touching={d_grid.touching_pairs}, wall_contacts={d_grid.wall_contacts}",
    )

    # K0b: Shrink 2x2 grid by 1e-30 -> refused on walls
    d_wall_fail = decide_squares(grid4, Fraction(2) - Fraction(1, 10**30))
    record(
        "K0b_wall_shrink_1e-30_refused",
        (not d_wall_fail.valid) and d_wall_fail.wall_violations > 0,
        f"valid={d_wall_fail.valid}, wall_violations={d_wall_fail.wall_violations}",
    )

    # K0c: Overlap by 1e-30 on touching pair -> refused by both Method A and Method B
    eps = Fraction(1, 10**30)
    ov_pair = [
        _sq_from_pythag(Fraction(1, 2), Fraction(1, 2), Fraction(0)),
        _sq_from_pythag(Fraction(3, 2) - eps, Fraction(1, 2), Fraction(0)),
    ]
    d_ov = decide_squares(ov_pair, Fraction(3))
    record(
        "K0c_overlap_1e-30_refused",
        (not d_ov.valid) and d_ov.overlapping_pairs == 1 and d_ov.method_disagreements == 0,
        f"valid={d_ov.valid}, overlaps={d_ov.overlapping_pairs}, disagree={d_ov.method_disagreements}",
    )

    # K0d: Rotated 3-4-5 unit square touching another rotated square at exact contact vs -1e-30 overlap
    t345 = Fraction(1, 3)  # cos = 4/5, sin = 3/5
    a_rot = _sq_from_pythag(Fraction(1), Fraction(1), t345)
    # Move along u = (4/5, 3/5) by exactly 1 -> exact edge contact
    b_touch = _sq_from_pythag(Fraction(1) + Fraction(4, 5), Fraction(1) + Fraction(3, 5), t345)
    d_rt = decide_squares([a_rot, b_touch], Fraction(4))
    record(
        "K0d_rotated_exact_contact_accepted",
        d_rt.valid and d_rt.touching_pairs == 1 and d_rt.method_disagreements == 0,
        f"valid={d_rt.valid}, touching={d_rt.touching_pairs}",
    )
    b_ov = _sq_from_pythag(
        Fraction(1) + Fraction(4, 5) * (1 - eps),
        Fraction(1) + Fraction(3, 5) * (1 - eps),
        t345,
    )
    d_rov = decide_squares([a_rot, b_ov], Fraction(4))
    record(
        "K0e_rotated_overlap_1e-30_refused",
        (not d_rov.valid) and d_rov.overlapping_pairs == 1 and d_rov.method_disagreements == 0,
        f"valid={d_rov.valid}, overlaps={d_rov.overlapping_pairs}",
    )

    # K0f: Non-unit square (scaled by 1 + 1e-30) and skewed corner refused
    bad_scale = (
        (Fraction(0), Fraction(0)),
        (Fraction(1) + eps, Fraction(0)),
        (Fraction(1) + eps, Fraction(1) + eps),
        (Fraction(0), Fraction(1) + eps),
    )
    d_scale = decide_squares([bad_scale], Fraction(3))
    record("K0f_non_unit_square_refused", not d_scale.valid, f"failures={len(d_scale.failures)}")

    bad_skew = (
        (Fraction(0), Fraction(0)),
        (Fraction(1), Fraction(0)),
        (Fraction(1) + eps, Fraction(1)),
        (Fraction(0), Fraction(1)),
    )
    d_skew = decide_squares([bad_skew], Fraction(3))
    record("K0g_skewed_square_refused", not d_skew.valid, f"failures={len(d_skew.failures)}")

    # K0h: Differential fuzz test between Method A (SAT) and Method B (Sutherland-Hodgman)
    rng = random.Random(12691270)
    disagreements = 0
    n_ov = 0
    n_touch = 0
    n_strict = 0
    tangents = [Fraction(0), Fraction(1, 2), Fraction(1, 3), Fraction(2, 5), Fraction(3, 7), Fraction(-1, 4)]
    for _ in range(300):
        t1 = rng.choice(tangents)
        t2 = rng.choice(tangents)
        cx2 = Fraction(rng.randint(-15, 15), 10)
        cy2 = Fraction(rng.randint(-15, 15), 10)
        sq1 = _sq_from_pythag(Fraction(0), Fraction(0), t1)
        sq2 = _sq_from_pythag(cx2, cy2, t2)
        c1, f1, _ = verify_unit_square(sq1, 0)
        c2, f2, _ = verify_unit_square(sq2, 1)
        assert not f1 and not f2
        n1 = _edge_normals(c1)
        n2 = _edge_normals(c2)
        own1 = ((n1[0], _project_interval(c1, n1[0])), (n1[1], _project_interval(c1, n1[1])))
        own2 = ((n2[0], _project_interval(c2, n2[0])), (n2[1], _project_interval(c2, n2[1])))
        gap = sat_gap_method_a(c1, c2, own1, own2)
        twice_area = clip_twice_area_method_b(c1, c2)
        if (gap < 0) != (twice_area > 0):
            disagreements += 1
        if gap < 0:
            n_ov += 1
        elif gap == 0:
            n_touch += 1
        else:
            n_strict += 1
    record(
        "K0h_differential_300_random_pairs",
        disagreements == 0 and n_ov > 0 and n_strict > 0,
        f"ov={n_ov}, touch={n_touch}, strict={n_strict}, disagreements={disagreements}",
    )

    # K0i: Exact 12-place ceiling and exact Gobel inequality boundary
    c1, _ = ceiling_decimal(Fraction(227802872436141, 10**13), 12)
    c2, _ = ceiling_decimal(Fraction(22780287243615, 10**12), 12)
    record(
        "K0i_ceiling_12_exact",
        c1 == "22.780287243615" and c2 == "22.780287243615",
        f"c1={c1}, c2={c2}",
    )
    g_below = check_gobel_636_inequality(Fraction(25727922061357, 10**12))
    g_above = check_gobel_636_inequality(Fraction(25727922061358, 10**12))
    record(
        "K0j_gobel_integer_boundary",
        g_below["strictly_below_gobel"] and (not g_above["strictly_below_gobel"]),
        f"below={g_below['strictly_below_gobel']}, above={g_above['strictly_below_gobel']}",
    )

    # K0k: Exact terminating decimal formatting (checks asymmetric powers of 2 and 5)
    t_half = exact_terminating_decimal(Fraction(1, 2))
    t_fifth = exact_terminating_decimal(Fraction(1, 5))
    t_quarter = exact_terminating_decimal(Fraction(3, 4))
    t_third = exact_terminating_decimal(Fraction(1, 3))
    record(
        "K0k_exact_terminating_decimal",
        t_half == "0.5" and t_fifth == "0.2" and t_quarter == "0.75" and t_third is None,
        f"1/2={t_half}, 1/5={t_fifth}, 3/4={t_quarter}, 1/3={t_third}",
    )

    all_passed = all(bool(c["passed"]) for c in checks)
    return {"all_passed": all_passed, "passed": sum(bool(c["passed"]) for c in checks), "total": len(checks), "checks": checks}


def main() -> int:
    report = run_selftest()
    out_path = Path(__file__).resolve().parent.parent / "out" / "selftest.json"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    sys.stdout.write(
        f"SELFTEST {report['passed']}/{report['total']} all_passed={report['all_passed']}\n"
    )
    return 0 if report["all_passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
