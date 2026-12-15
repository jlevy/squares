#!/usr/bin/env python3
"""Synthetic self-tests K0a-K0f for clean-room checkers before Commit 2 (Checker Freeze).

Runs purely on synthetic data BEFORE downloading or reading squares28-proof.zip.
"""

from __future__ import annotations

from fractions import Fraction
import json
from pathlib import Path
import random
import subprocess
import sys

from r1260_cover import compile_cover, run_cover, write_conservative_input
from r1260_local import (
    LinearConstraint,
    RInterval,
    SquarePoseIV,
    check_axis_persistence,
    isolate_unique_root,
    verify_dual_contraction,
    verify_packing_feasibility,
)
from r1260_premises import (
    Rect,
    complete_d4_and_check,
    exact_pose_capture,
)


def test_k0a() -> dict[str, object]:
    """Uniform measure on shifted board [-1/10, 29/10]^2 (side 3) with mass 9 -> capture = 1."""
    lo, hi = Fraction(-1, 10), Fraction(29, 10)
    r = Rect(lo, lo, hi, hi, Fraction(9))
    poses = [
        (Fraction(14, 10), Fraction(14, 10), Fraction(0)),
        (Fraction(24, 10), Fraction(24, 10), Fraction(0)),
        (Fraction(14, 10), Fraction(14, 10), Fraction(1, 3)),
        (Fraction(18, 10), Fraction(12, 10), Fraction(2, 5)),
    ]
    vals = [exact_pose_capture([r], cx, cy, t) for cx, cy, t in poses]
    ok = all(v == Fraction(1) for v in vals)
    return {"id": "K0a", "ok": ok, "captures": [str(v) for v in vals]}


def test_k0b() -> dict[str, object]:
    """D4 completion & deduplication + exact D4 invariance across all 8 images of a pose."""
    lo, hi = Fraction(0), Fraction(4)
    rows = [
        Rect(Fraction(1), Fraction(1), Fraction(3), Fraction(3), Fraction(1)),       # 1 image (center)
        Rect(Fraction(0), Fraction(0), Fraction(1), Fraction(1), Fraction(1, 2)),    # 4 images (corners)
        Rect(Fraction(0), Fraction(1), Fraction(1), Fraction(2), Fraction(1, 4)),    # 8 images (generic)
    ]
    ok, errs, completed, meta = complete_d4_and_check(rows, lo, hi, n_squares=28, dedup_mode="unique")
    assert ok and not errs
    count_ok = len(completed) == 13 and meta["total_mass_exact"] == "5"
    # Check exact capture invariance under D4 for a generic pose
    cx, cy, t = Fraction(23, 10), Fraction(27, 10), Fraction(1, 5)
    base_cap = exact_pose_capture(completed, cx, cy, t)
    s = lo + hi
    # 4 reflections of center + swap with angle flip t -> (1-t)/(1+t) (pi/2 - theta)
    t_flip = (1 - t) / (1 + t)
    sym_poses = [
        (cx, cy, t),
        (s - cx, cy, t_flip),
        (cx, s - cy, t_flip),
        (s - cx, s - cy, t),
        (cy, cx, t_flip),
        (s - cy, cx, t),
        (cy, s - cx, t),
        (s - cy, s - cx, t_flip),
    ]
    caps = [exact_pose_capture(completed, px, py, pt) for px, py, pt in sym_poses]
    inv_ok = all(c == base_cap for c in caps)
    return {
        "id": "K0b",
        "ok": count_ok and inv_ok,
        "completed_count": len(completed),
        "total_mass": meta["total_mass_exact"],
        "base_capture": str(base_cap),
        "all_8_identical": inv_ok,
    }


def test_k0c() -> dict[str, object]:
    """Premises checker refuses all synthetic defects by named error code."""
    lo, hi = Fraction(0), Fraction(4)
    cases = [
        ("TOTAL_MASS_GE_N", [Rect(lo, lo, hi, hi, Fraction(28))]),
        ("NONPOSITIVE_MASS", [Rect(lo, lo, hi, hi, Fraction(0))]),
        ("INVALID_RECT", [Rect(Fraction(2), Fraction(0), Fraction(1), Fraction(1), Fraction(1))]),
        ("OUTSIDE_BOARD", [Rect(Fraction(-1, 10), Fraction(0), Fraction(1), Fraction(1), Fraction(1))]),
        ("MASS_CONFLICT", [
            Rect(Fraction(0), Fraction(0), Fraction(1), Fraction(1), Fraction(1)),
            Rect(Fraction(3), Fraction(3), Fraction(4), Fraction(4), Fraction(2)),
        ]),
    ]
    results = {}
    all_ok = True
    for expected_code, rows in cases:
        ok, errs, _, _ = complete_d4_and_check(rows, lo, hi, n_squares=28, dedup_mode="unique")
        matched = (not ok) and any(e.startswith(expected_code) for e in errs)
        results[expected_code] = {"refused": not ok, "errors": errs, "matched": matched}
        if not matched:
            all_ok = False
    return {"id": "K0c", "ok": all_ok, "cases": results}


def test_k0d(work_dir: Path) -> dict[str, object]:
    """Clean-room C++17 verifier PASS on valid synthetic measure (density 1.05) and FAIL on 0.999."""
    lo, hi = Fraction(0), Fraction(5, 2)  # side 2.5, area 6.25
    # Partition into 4 quadrants to exercise multi-rect active-list + banking
    rects_ok = [
        Rect(Fraction(0), Fraction(0), Fraction(5, 4), Fraction(5, 4), Fraction(105, 100) * Fraction(25, 16)),
        Rect(Fraction(5, 4), Fraction(0), Fraction(5, 2), Fraction(5, 4), Fraction(105, 100) * Fraction(25, 16)),
        Rect(Fraction(0), Fraction(5, 4), Fraction(5, 4), Fraction(5, 2), Fraction(105, 100) * Fraction(25, 16)),
        Rect(Fraction(5, 4), Fraction(5, 4), Fraction(5, 2), Fraction(5, 2), Fraction(105, 100) * Fraction(25, 16)),
    ]
    res_pass = run_cover(rects_ok, lo, hi, work_dir=work_dir, threads=2, intervals=16)
    res_fail = run_cover(
        rects_ok, lo, hi, work_dir=work_dir, threads=2, intervals=16,
        mass_factor=Fraction(999, 1050), node_cap=50000,
    )
    ok = res_pass["status"] == "PASS" and res_fail["status"] == "FAIL"
    return {
        "id": "K0d",
        "ok": ok,
        "pass_run": {"status": res_pass["status"], "nodes": res_pass["nodes"], "leaves": res_pass["leaves"]},
        "fail_run": {"status": res_fail["status"], "nodes": res_fail["nodes"]},
    }


def test_k0e(work_dir: Path) -> dict[str, object]:
    """Soundness check: C++17 single-box lower bound <= exact Fraction capture on 200 synthetic poses."""
    lo, hi = Fraction(0), Fraction(4)
    rng = random.Random(12600)
    # Build 20 random positive-area rectangles inside [0, 4]^2
    rects: list[Rect] = []
    for _ in range(20):
        x0 = Fraction(rng.randint(0, 32), 10)
        y0 = Fraction(rng.randint(0, 32), 10)
        w = Fraction(rng.randint(1, 8), 10)
        h = Fraction(rng.randint(1, 8), 10)
        m = Fraction(rng.randint(1, 20), 10)
        rects.append(Rect(x0, y0, x0 + w, y0 + h, m))

    prog_dir = Path(__file__).resolve().parent
    bin_path = work_dir / "r1260_cover_bin"
    compile_cover(prog_dir / "r1260_cover.cpp", bin_path)
    inp_path = work_dir / "k0e_input.txt"
    sx = 1_000_000_000
    sm = 1_000_000_000_000_000
    write_conservative_input(rects, lo, hi, inp_path, sx=sx, sm=sm)

    violations = 0
    max_gap = 0.0
    n_cases = 200
    # Test 40 random pose boxes x 5 sample poses (4 corners + center) = 200 exact checks
    for b_idx in range(40):
        bx0 = Fraction(rng.randint(80, 280), 100)
        by0 = Fraction(rng.randint(80, 280), 100)
        bw = Fraction(rng.randint(0, 4), 1000)
        bh = Fraction(rng.randint(0, 4), 1000)
        bt0 = Fraction(rng.randint(0, 40000), 100000)
        btw = Fraction(rng.randint(0, 200), 100000)
        bx1, by1, bt1 = bx0 + bw, by0 + bh, min(Fraction(41421, 100000), bt0 + btw)

        proc = subprocess.run(
            [
                str(bin_path), str(inp_path), "--eval-box",
                str(int(bx0 * sx)), str(int(bx1 * sx)),
                str(int(by0 * sx)), str(int(by1 * sx)),
                str(int(bt0 * 1_000_000_000)), str(int(bt1 * 1_000_000_000)),
            ],
            capture_output=True, text=True, check=True,
        )
        lb_frac = Fraction(json.loads(proc.stdout)["lb"], sm)
        sample_poses = [
            (bx0, by0, bt0),
            (bx1, by0, bt1),
            (bx0, by1, bt1),
            (bx1, by1, bt0),
            ((bx0 + bx1) / 2, (by0 + by1) / 2, (bt0 + bt1) / 2),
        ]
        for px, py, pt in sample_poses:
            ex = exact_pose_capture(rects, px, py, pt)
            if lb_frac > ex:
                violations += 1
            else:
                gap = float(ex - lb_frac)
                if gap > max_gap:
                    max_gap = gap

    inp_path.unlink(missing_ok=True)
    return {
        "id": "K0e",
        "ok": violations == 0,
        "cases_checked": n_cases,
        "soundness_violations": violations,
        "max_conservative_gap": round(max_gap, 6),
    }


def test_k0f() -> dict[str, object]:
    """Exact root isolation of Ellsworth's degree-6 minimal polynomial + synthetic 4-square isolation test."""
    # P(s) = s^6 - 24s^5 + 212s^4 - 812s^3 + 1025s^2 + 882s - 1615
    coeffs = [-1615, 882, 1025, -812, 212, -24, 1]
    root = isolate_unique_root(
        coeffs,
        Fraction(582444461667405, 10**14),
        Fraction(582444461667406, 10**14),
        tol=Fraction(1, 10**60),
    )
    root_ok = (
        root.width < Fraction(1, 10**60)
        and str(float(root.lo)).startswith("5.824444616674059")
    )

    # Synthetic 4 unit squares jammed in [0, 2]^2 at centers (0.5, 0.5), (1.5, 0.5), (0.5, 1.5), (1.5, 1.5), theta=0
    side = RInterval.exact(2)
    poses = [
        SquarePoseIV(RInterval.exact(Fraction(1, 2)), RInterval.exact(Fraction(1, 2)), RInterval.exact(1), RInterval.exact(0)),
        SquarePoseIV(RInterval.exact(Fraction(3, 2)), RInterval.exact(Fraction(1, 2)), RInterval.exact(1), RInterval.exact(0)),
        SquarePoseIV(RInterval.exact(Fraction(1, 2)), RInterval.exact(Fraction(3, 2)), RInterval.exact(1), RInterval.exact(0)),
        SquarePoseIV(RInterval.exact(Fraction(3, 2)), RInterval.exact(Fraction(3, 2)), RInterval.exact(1), RInterval.exact(0)),
    ]
    feas = verify_packing_feasibility(side, poses)

    # Check axis persistence for the 4 touching parallel pairs on r0=0.05, tau0=0.05
    active_pairs = [
        (0, 1, ("u_i", "u_j")),
        (2, 3, ("u_i", "u_j")),
        (0, 2, ("v_i", "v_j")),
        (1, 3, ("v_i", "v_j")),
    ]
    pers = check_axis_persistence(poses, active_pairs, Fraction(5, 100), Fraction(5, 100))

    # Build exact V-corner wall constraints + pair constraints for 4 squares in [0, 2]^2:
    # For each square i touching left/right wall at x_i*=0.5 or 1.5:
    #   x_0 - (|cos d0| + |sin d0|)/2 >= 0 => dx_0 +/- (1/2) sin(d0) + (1 - cos d0)/2 >= 0
    #   (1 - cos d0)/2 <= tau^2 / 4!
    # Similarly for pairs (0, 1): (x1 - x0)*cos(d0) + (y1 - y0)*sin(d0) - (1 + |cos(d1-d0)| + |sin(d1-d0)|)/2 >= 0
    # Notice: dx1 - dx0 +/- (1/2)(s1 - s0) + rem >= 0 with rem <= r*tau + 2*tau^2!
    dim = 12
    z0 = RInterval.exact(0)
    cons: list[LinearConstraint] = []

    def add_con(lbl: str, entries: dict[int, Fraction], qrr: Fraction, qrt: Fraction, qtt: Fraction) -> None:
        vec = [z0] * dim
        for idx, val in entries.items():
            vec[idx] = RInterval.exact(val)
        cons.append(LinearConstraint(lbl, tuple(vec), qrr, qrt, qtt))

    # Walls: 2 V-branches per touching wall (8 walls x 2 = 16 constraints)
    # Sq 0: left (dx0 >= 0), bottom (dy0 >= 0)
    for sq, sign_x, sign_y in [(0, 1, 1), (1, -1, 1), (2, 1, -1), (3, -1, -1)]:
        for sgn_a in (1, -1):
            add_con(f"wx_{sq}_{sgn_a}", {3 * sq: Fraction(sign_x), 3 * sq + 2: Fraction(sgn_a, 2)},
                    Fraction(0), Fraction(0), Fraction(1, 4))
            add_con(f"wy_{sq}_{sgn_a}", {3 * sq + 1: Fraction(sign_y), 3 * sq + 2: Fraction(sgn_a, 2)},
                    Fraction(0), Fraction(0), Fraction(1, 4))
    # Pairs: (0,1) dx1 - dx0 >= 0, (2,3) dx3 - dx2 >= 0, (0,2) dy2 - dy0 >= 0, (1,3) dy3 - dy1 >= 0
    # Index 16..19 (sum of left/right wall + pair pins every dx, dy, and +/- s!)
    add_con("p01", {0: Fraction(-1), 3: Fraction(1)}, Fraction(0), Fraction(2), Fraction(2))
    add_con("p23", {6: Fraction(-1), 9: Fraction(1)}, Fraction(0), Fraction(2), Fraction(2))
    add_con("p02", {1: Fraction(-1), 7: Fraction(1)}, Fraction(0), Fraction(2), Fraction(2))
    add_con("p13", {4: Fraction(-1), 10: Fraction(1)}, Fraction(0), Fraction(2), Fraction(2))

    # Build 24 nonnegative dual rows (2*12) certifying isolation of all 12 coordinates!
    # Map constraint indices:
    # sq=0: 0: dx0+s0/2, 1: dy0+s0/2, 2: dx0-s0/2, 3: dy0-s0/2
    # sq=1: 4: -dx1+s1/2, 5: dy1+s1/2, 6: -dx1-s1/2, 7: dy1-s1/2
    # sq=2: 8: dx2+s2/2, 9: -dy2+s2/2, 10: dx2-s2/2, 11: -dy2-s2/2
    # sq=3: 12: -dx3+s3/2, 13: -dy3+s3/2, 14: -dx3-s3/2, 15: -dy3-s3/2
    # 16: dx1-dx0, 17: dx3-dx2, 18: dy2-dy0, 19: dy3-dy1
    m = len(cons)
    def mk_row(weights: dict[int, Fraction]) -> list[Fraction]:
        r = [Fraction(0)] * m
        for k, v in weights.items():
            r[k] = v
        return r

    # Notice: (0)+(2) => 2 dx0 >= 0, (4)+(6) => -2 dx1 >= 0, and (16) => dx1 - dx0 >= 0!
    # So:
    # -dx0 >= -(1/2)(4+6) - (16) => -dx0: {4: 1/2, 6: 1/2, 16: 1} gives -dx0 >= ... (bounds +dx0 <= rem!)
    # +dx0: {0: 1/2, 2: 1/2} gives +dx0 >= ... (bounds -dx0 <= rem!)
    # And for s0: (0)+(4+6)/2+(16) gives +s0/2 >= ... (bounds -s0 <= rem!), (2)+(4+6)/2+(16) gives -s0/2 >= ... (bounds +s0 <= rem!)
    dual_rows = [
        # sq 0: +dx0, -dx0, +dy0, -dy0, +s0, -s0
        mk_row({4: Fraction(1, 2), 6: Fraction(1, 2), 16: Fraction(1)}),
        mk_row({0: Fraction(1, 2), 2: Fraction(1, 2)}),
        mk_row({9: Fraction(1, 2), 11: Fraction(1, 2), 18: Fraction(1)}),
        mk_row({1: Fraction(1, 2), 3: Fraction(1, 2)}),
        mk_row({2: Fraction(1), 4: Fraction(1, 2), 6: Fraction(1, 2), 16: Fraction(1)}),
        mk_row({0: Fraction(1), 4: Fraction(1, 2), 6: Fraction(1, 2), 16: Fraction(1)}),
        # sq 1: +dx1, -dx1, +dy1, -dy1, +s1, -s1
        mk_row({4: Fraction(1, 2), 6: Fraction(1, 2)}),
        mk_row({0: Fraction(1, 2), 2: Fraction(1, 2), 16: Fraction(1)}),
        mk_row({13: Fraction(1, 2), 15: Fraction(1, 2), 19: Fraction(1)}),
        mk_row({5: Fraction(1, 2), 7: Fraction(1, 2)}),
        mk_row({6: Fraction(1), 0: Fraction(1, 2), 2: Fraction(1, 2), 16: Fraction(1)}),
        mk_row({4: Fraction(1), 0: Fraction(1, 2), 2: Fraction(1, 2), 16: Fraction(1)}),
        # sq 2: +dx2, -dx2, +dy2, -dy2, +s2, -s2
        mk_row({12: Fraction(1, 2), 14: Fraction(1, 2), 17: Fraction(1)}),
        mk_row({8: Fraction(1, 2), 10: Fraction(1, 2)}),
        mk_row({9: Fraction(1, 2), 11: Fraction(1, 2)}),
        mk_row({1: Fraction(1, 2), 3: Fraction(1, 2), 18: Fraction(1)}),
        mk_row({10: Fraction(1), 12: Fraction(1, 2), 14: Fraction(1, 2), 17: Fraction(1)}),
        mk_row({8: Fraction(1), 12: Fraction(1, 2), 14: Fraction(1, 2), 17: Fraction(1)}),
        # sq 3: +dx3, -dx3, +dy3, -dy3, +s3, -s3
        mk_row({12: Fraction(1, 2), 14: Fraction(1, 2)}),
        mk_row({8: Fraction(1, 2), 10: Fraction(1, 2), 17: Fraction(1)}),
        mk_row({13: Fraction(1, 2), 15: Fraction(1, 2)}),
        mk_row({5: Fraction(1, 2), 7: Fraction(1, 2), 19: Fraction(1)}),
        mk_row({14: Fraction(1), 8: Fraction(1, 2), 10: Fraction(1, 2), 17: Fraction(1)}),
        mk_row({12: Fraction(1), 8: Fraction(1, 2), 10: Fraction(1, 2), 17: Fraction(1)}),
    ]

    cont_pass = verify_dual_contraction(4, cons, dual_rows, Fraction(1, 20), Fraction(1, 20))
    # Negative control: negate one multiplier
    bad_rows = [list(r) for r in dual_rows]
    bad_rows[0][16] = Fraction(-1)
    cont_neg = verify_dual_contraction(4, cons, bad_rows, Fraction(1, 20), Fraction(1, 20))
    # Negative control: oversized neighbourhood where quadratic term exceeds 1
    cont_big = verify_dual_contraction(4, cons, dual_rows, Fraction(1, 2), Fraction(1, 2))

    ok = (
        root_ok
        and feas["ok"]
        and pers["all_other_axes_strictly_negative"]
        and cont_pass["ok"]
        and (not cont_neg["ok"])
        and (not cont_big["ok"])
    )
    return {
        "id": "K0f",
        "ok": ok,
        "ellsworth_root_lo": float(root.lo),
        "ellsworth_root_width_lt_1e60": root.width < Fraction(1, 10**60),
        "synthetic_4sq_feasible": feas["ok"],
        "synthetic_axis_persistence": pers["all_other_axes_strictly_negative"],
        "synthetic_contraction_pass": cont_pass["ok"],
        "synthetic_neg_mult_refused": not cont_neg["ok"],
        "synthetic_oversized_refused": not cont_big["ok"],
    }


def main() -> int:
    work_dir = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("/Volumes/spud-ext3/tmp/review-1260/selftest")
    out_path = Path(sys.argv[2]) if len(sys.argv) > 2 else None
    work_dir.mkdir(parents=True, exist_ok=True)

    tests = [
        test_k0a(),
        test_k0b(),
        test_k0c(),
        test_k0d(work_dir),
        test_k0e(work_dir),
        test_k0f(),
    ]
    summary = {
        "all_passed": all(t["ok"] for t in tests),
        "tests": tests,
    }
    text = json.dumps(summary, indent=2)
    if out_path:
        out_path.write_text(text + "\n", encoding="utf-8")
    else:
        print(text)
    return 0 if summary["all_passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
