"""Synthetic self-tests (K0a-K0h) run BEFORE Commit 2 (Checker Freeze).

Tests all clean-room programs on synthetic inputs ONLY (never touching the real
submission files).
"""

from __future__ import annotations

import json
import random
import subprocess
import tempfile
from fractions import Fraction
from pathlib import Path
from typing import Any

from r1226_decide import compile_decider, decide_certificate, serialize_rects
from r1226_exact import (
    common_octagon_halfplanes,
    exact_capture_octagon,
    exact_capture_unit_square,
    unit_dir_from_t,
    unit_square_halfplanes,
)
from r1226_premises import (
    COORD_SCALE,
    EPS_DEN,
    MASS_SCALE,
    UNIT_SCALE,
    PremiseError,
    Rect,
    ceil_frac,
    check_angles_data,
    check_measure_data,
    floor_frac,
)
from r1226_supp import QSqrt2, verify_barrier_tiles, verify_restricted_charges


def test_k0a_uniform_capture() -> dict[str, Any]:
    side = Fraction(6)
    m = Fraction(29)
    rects = [Rect(Fraction(0), Fraction(0), side, side, m)]
    expected = m / (side * side)
    poses = [
        (Fraction(3), Fraction(3), Fraction(0)),
        (Fraction(7, 2), Fraction(15, 4), Fraction(1, 5)),
        (Fraction(4), Fraction(4), Fraction(2, 5)),
        (Fraction(2), Fraction(9, 2), Fraction(7, 20)),
    ]
    for cx, cy, t in poses:
        got = exact_capture_unit_square(rects, cx, cy, t)
        assert got == expected, f"K0a mismatch: {got} != {expected}"
    return {"id": "K0a", "ok": True, "poses_checked": len(poses)}


def test_k0b_octagon_inclusion() -> dict[str, Any]:
    # Verify octagon vertices lie inside rotated unit square across several intervals.
    intervals = [
        (Fraction(0), Fraction(83, 200 * 64)),
        (Fraction(83 * 10, 200 * 64), Fraction(83 * 11, 200 * 64)),
        (Fraction(83 * 63, 200 * 64), Fraction(83 * 64, 200 * 64)),
    ]
    checked = 0
    for a, b in intervals:
        t0 = (a + b) / 2
        delta_bound = (b - a) / (1 + a * a)
        eps = Fraction(ceil_frac(delta_bound * EPS_DEN), EPS_DEN)
        # Vertices of |u|+eps|v|<=1/2, |v|+eps|u|<=1/2 in midpoint frame:
        # (±1/2, 0), (0, ±1/2), (±1/(2(1+eps)), ±1/(2(1+eps)))
        q = Fraction(1, 2) / (1 + eps)
        verts_uv = [
            (Fraction(1, 2), Fraction(0)),
            (Fraction(-1, 2), Fraction(0)),
            (Fraction(0), Fraction(1, 2)),
            (Fraction(0), Fraction(-1, 2)),
            (q, q),
            (q, -q),
            (-q, q),
            (-q, -q),
        ]
        c0, s0 = unit_dir_from_t(t0)
        # Check at a, b, and midpoint t0.
        for t in (a, (a + t0) / 2, t0, (t0 + b) / 2, b):
            hps = unit_square_halfplanes(Fraction(0), Fraction(0), t)
            for u, v in verts_uv:
                x = c0 * u - s0 * v
                y = s0 * u + c0 * v
                for ha, hb, hc in hps:
                    assert ha * x + hb * y <= hc, f"K0b vertex outside square at t={t}"
                checked += 1
        # Check octagon area <= 1
        rect = Rect(Fraction(-1), Fraction(-1), Fraction(1), Fraction(1), Fraction(4))
        area = exact_capture_octagon([rect], Fraction(0), Fraction(0), t0, eps)
        assert area <= 1 and area > Fraction(99, 100)
    return {"id": "K0b", "ok": True, "vertex_checks": checked}


def test_k0c_d4_symmetry() -> dict[str, Any]:
    l_int = 6 * UNIT_SCALE
    data = {
        "side": "6",
        "rects": [
            [1 * UNIT_SCALE, 2 * UNIT_SCALE, 3 * UNIT_SCALE, 4 * UNIT_SCALE, 10 * UNIT_SCALE],
            [0, 0, 2 * UNIT_SCALE, 1 * UNIT_SCALE, 5 * UNIT_SCALE],
        ],
    }
    side, all_rects, _, _ = check_measure_data(data, n=30)
    cx, cy, t = Fraction(7, 2), Fraction(17, 4), Fraction(1, 4)
    base = exact_capture_unit_square(all_rects, cx, cy, t)
    # 8 dihedral images of the pose (reflecting center and orientation appropriately).
    # Note: reflecting across x=L/2 negates angle (t -> -t); swapping x<->y sends theta -> pi/2 - theta.
    # For a square, angle -theta is identical to pi/2 - theta! And pi/2 - theta has tan((pi/2-theta)/2) = (1-t)/(1+t).
    t_comp = (1 - t) / (1 + t)
    images = [
        (cx, cy, t),
        (side - cx, cy, t_comp),
        (cx, side - cy, t_comp),
        (side - cx, side - cy, t),
        (cy, cx, t_comp),
        (side - cy, cx, t),
        (cy, side - cx, t),
        (side - cy, side - cx, t_comp),
    ]
    for ix, iy, it in images:
        val = exact_capture_unit_square(all_rects, ix, iy, it)
        assert val == base, f"K0c symmetry mismatch at {(ix, iy, it)}: {val} != {base}"
    return {"id": "K0c", "ok": True, "base_exact": str(base)}


def test_k0d_premises_refusals() -> dict[str, Any]:
    good_m = {"side": "6", "rects": [[0, 0, 6 * UNIT_SCALE, 6 * UNIT_SCALE, 29 * UNIT_SCALE]]}
    good_a = [[1, 0]]  # covers [0, 83/200] = [0, 0.415], (1.415)^2 = 2.002225 >= 2
    side, _, _, _ = check_measure_data(good_m)
    check_angles_data(good_a, side)

    bad_measures = [
        ("TOTAL_MASS_GE_N", {"side": "6", "rects": [[0, 0, 6 * UNIT_SCALE, 6 * UNIT_SCALE, 30 * UNIT_SCALE]]}),
        ("MASS_NONPOSITIVE", {"side": "6", "rects": [[0, 0, 6 * UNIT_SCALE, 6 * UNIT_SCALE, 0]]}),
        ("RECT_DEGENERATE", {"side": "6", "rects": [[2, 0, 2, 6 * UNIT_SCALE, 1]]}),
        ("RECT_OUTSIDE_BOARD", {"side": "6", "rects": [[0, 0, 6 * UNIT_SCALE + 1, 6 * UNIT_SCALE, 1]]}),
    ]
    for expected_code, bm in bad_measures:
        try:
            check_measure_data(bm)
            raise AssertionError(f"Expected {expected_code}")
        except PremiseError as e:
            assert e.code == expected_code, f"Got {e.code}, expected {expected_code}"

    bad_angles = [
        ("ANGLE_START_NONZERO", [[2, 1]]),
        ("ANGLE_GAP", [[4, 0], [4, 2], [4, 3]]),
        ("ANGLE_OVERLAP", [[4, 0], [4, 0], [4, 1], [4, 2], [4, 3]]),
        ("ANGLE_SHORT_COVER", [[4, 0], [4, 1], [4, 2]]),
    ]
    for expected_code, ba in bad_angles:
        try:
            check_angles_data(ba, side)
            raise AssertionError(f"Expected {expected_code}")
        except PremiseError as e:
            assert e.code == expected_code, f"Got {e.code}, expected {expected_code}"

    return {"id": "K0d", "ok": True, "refusals_verified": len(bad_measures) + len(bad_angles)}


def test_k0e_c_decider_pass_and_refuse() -> dict[str, Any]:
    # Synthetic board L = 5.0 (area 25): uniform mass 29 => density 29/25 = 1.16 > 1.
    # Every common octagon on a fine interval has area > 0.99, so captured mass > 1.14 > 1 (PASS).
    # Scaled by 25/29 * 999/1000 => density 0.999 < 1 (FAIL/REFUSED).
    m_data = {"side": "5", "rects": [[0, 0, 5 * UNIT_SCALE, 5 * UNIT_SCALE, 29 * UNIT_SCALE]]}
    a_data = [[16, j] for j in range(16)]
    side, _, quad_rects, _ = check_measure_data(m_data)
    intervals, _ = check_angles_data(a_data, side)

    res_pass = decide_certificate(quad_rects, intervals, workers=2)
    assert res_pass["status"] == "PASS", f"K0e valid synthetic field failed: {res_pass}"

    fail_factor = Fraction(25, 29) * Fraction(999, 1000)
    res_fail = decide_certificate(
        quad_rects, intervals, workers=1, indices=[0], mass_factor=fail_factor, max_nodes_per_interval=5000
    )
    assert res_fail["status"] == "FAIL", f"K0e 0.999 field unexpectedly passed: {res_fail}"
    return {"id": "K0e", "ok": True, "pass_nodes": res_pass["total_nodes"], "fail_status": res_fail["failed_sample"][0]["status"]}


def test_k0f_c_vs_exact_octagon_lower_bound() -> dict[str, Any]:
    rng = random.Random(12260)
    rects: list[Rect] = []
    for _ in range(200):
        x0 = Fraction(rng.randint(0, 4000), 1000)
        y0 = Fraction(rng.randint(0, 4000), 1000)
        x1 = x0 + Fraction(rng.randint(50, 1500), 1000)
        y1 = y0 + Fraction(rng.randint(50, 1500), 1000)
        mass = Fraction(rng.randint(10, 500), 1000)
        rects.append(Rect(x0, y0, x1, y1, mass))

    # Interval [a, b] = [83*5/(200*128), 83*6/(200*128)]
    a = Fraction(83 * 5, 200 * 128)
    b = Fraction(83 * 6, 200 * 128)
    t0 = (a + b) / 2
    p, q = t0.numerator, t0.denominator
    import math
    c_raw, s_raw, d_raw = q * q - p * p, 2 * p * q, q * q + p * p
    g = math.gcd(math.gcd(abs(c_raw), abs(s_raw)), d_raw)
    c_num, s_num, d_den = c_raw // g, s_raw // g, d_raw // g
    eps_num = ceil_frac(((b - a) / (1 + a * a)) * EPS_DEN)
    eps = Fraction(eps_num, EPS_DEN)

    rect_body = serialize_rects(rects)
    lines = [f"RECTS {len(rects)} 0\n", rect_body]
    queries: list[tuple[int, int, int]] = []
    for i, r in enumerate(rects):
        # Pick center near rectangle so we get partial overlaps.
        cx_f = (r.x0 + r.x1) / 2 + Fraction(rng.randint(-400, 400), 1000)
        cy_f = (r.y0 + r.y1) / 2 + Fraction(rng.randint(-400, 400), 1000)
        cx_i = floor_frac(cx_f * COORD_SCALE)
        cy_i = floor_frac(cy_f * COORD_SCALE)
        queries.append((i, cx_i, cy_i))
        lines.append(f"CORNER {i} {i} {c_num} {s_num} {d_den} {eps_num} {cx_i} {cy_i}\n")
    lines.append("END\n")

    with tempfile.TemporaryDirectory(prefix="r1226_k0f_") as td:
        bin_path = str(compile_decider(Path(td)))
        proc = subprocess.run([bin_path], input="".join(lines), capture_output=True, text=True, check=True)

    c_vals: dict[int, int] = {}
    for line in proc.stdout.splitlines():
        parts = line.split()
        if len(parts) == 4 and parts[0] == "CORNERRES":
            c_vals[int(parts[1])] = int(parts[3])

    max_gap = 0.0
    non_zero = 0
    for i, cx_i, cy_i in queries:
        exact = exact_capture_octagon(
            [rects[i]], Fraction(cx_i, COORD_SCALE), Fraction(cy_i, COORD_SCALE), t0, eps
        )
        c_lb = Fraction(c_vals[i], MASS_SCALE)
        assert c_lb <= exact, f"K0f SOUNDNESS VIOLATION at {i}: C={float(c_lb)} > exact={float(exact)}"
        if exact > 0:
            non_zero += 1
        gap = float(exact - c_lb)
        if gap > max_gap:
            max_gap = gap
    assert max_gap < 1e-6, f"K0f gap too large: {max_gap}"
    return {"id": "K0f", "ok": True, "tested": len(queries), "nonzero_overlaps": non_zero, "max_gap": max_gap}


def test_k0g_supp1_refusal() -> dict[str, Any]:
    zero_cert = [[[0, 0, 0, 0]], [[0]]]
    res = verify_restricted_charges(zero_cert)
    assert not res["ok"], "K0g zero charges unexpectedly passed"
    return {"id": "K0g", "ok": True, "reason": res["reason"]}


def test_k0h_supp2_qsqrt2_sweep() -> dict[str, Any]:
    hs = QSqrt2.from_val(3)
    # Two overlapping unit squares at (0,0) and (1/2, 0) => depth 2; add a third at (1/4, 0) => depth 3.
    t2 = [
        ("S", QSqrt2.from_val(0), QSqrt2.from_val(0), 1),
        ("S", QSqrt2.from_val(Fraction(1, 2)), QSqrt2.from_val(0), 1),
    ]
    r2 = verify_barrier_tiles(hs, t2)
    assert r2["ok"] and r2["max_interior_depth"] == 2
    t3 = t2 + [("S", QSqrt2.from_val(Fraction(1, 4)), QSqrt2.from_val(0), 1)]
    r3 = verify_barrier_tiles(hs, t3)
    assert r3["ok"] and r3["max_interior_depth"] == 3
    return {"id": "K0h", "ok": True, "depth2": r2["max_interior_depth"], "depth3": r3["max_interior_depth"]}


def main() -> None:
    import argparse

    ap = argparse.ArgumentParser(description="Run synthetic self-tests K0a-K0h before Checker Freeze.")
    ap.add_argument("--out", type=Path, default=None)
    args = ap.parse_args()

    results = [
        test_k0a_uniform_capture(),
        test_k0b_octagon_inclusion(),
        test_k0c_d4_symmetry(),
        test_k0d_premises_refusals(),
        test_k0e_c_decider_pass_and_refuse(),
        test_k0f_c_vs_exact_octagon_lower_bound(),
        test_k0g_supp1_refusal(),
        test_k0h_supp2_qsqrt2_sweep(),
    ]
    summary = {"all_ok": all(r["ok"] for r in results), "tests": results}
    text = json.dumps(summary, indent=2) + "\n"
    if args.out is not None:
        args.out.write_text(text, encoding="utf-8")
    print(text, end="")


if __name__ == "__main__":
    main()
