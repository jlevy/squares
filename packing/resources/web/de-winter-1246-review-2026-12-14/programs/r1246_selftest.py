"""Synthetic self-test suite K0a-K0i for clean-room checkers of lane r1246.

Runs on synthetic inputs BEFORE downloading or inspecting SquarePacking-LowerBounds.zip.
"""

from __future__ import annotations

import argparse
import ctypes
import json
import random
import sys
from fractions import Fraction
from pathlib import Path
from typing import Any

from r1246_decide_core import (
    MASS_SCALE,
    SCALE,
    CRect,
    build_inner_lattice_octagon,
    compile_core,
    decide_field,
    encode_rects,
    load_core_lib,
)
from r1246_exact import (
    FieldSpec,
    RectRow,
    check_border,
    check_deletion,
    check_field_premises,
    check_tiling,
    clip_polygon_to_rect,
    exact_capture,
    octagon_vertices,
    parse_exact_rational,
    polygon_area,
    unit_square_vertices,
    verify_angular_bin_inscribed_square,
)
from r1246_frontier import ExactSurd, parse_exact_surd


def test_k0a() -> dict[str, Any]:
    assert parse_exact_rational("42") == Fraction(42)
    assert parse_exact_rational("11.472815") == Fraction(11472815, 1000000)
    assert parse_exact_rational("7369/1250") == Fraction(7369, 1250)
    bad = ["", "nan", "inf", "1e-5", "3/0", "1/-2", "abc", "1.2.3"]
    rejected = 0
    for s in bad:
        try:
            parse_exact_rational(s)
        except ValueError:
            rejected += 1
    assert rejected == len(bad)
    return {"ok": True, "rejected": rejected}


def test_k0b_k0c() -> dict[str, Any]:
    side = Fraction(3, 2)
    good = FieldSpec(
        n=3,
        side=side,
        frame=side,
        rows=(RectRow(Fraction(0), Fraction(0), side, side, Fraction(909, 400)),),
        declared_total=Fraction(909, 400),
    )
    res = check_field_premises(good)
    assert res["ok"]
    assert res["d4_symmetric"]
    assert res["expanded_rects"] == 1

    bad_specs = [
        (
            "TOTAL_MASS_GE_N",
            FieldSpec(
                3,
                side,
                side,
                (RectRow(Fraction(0), Fraction(0), side, side, Fraction(3)),),
            ),
        ),
        (
            "TOTAL_MASS_GE_N",
            FieldSpec(
                3,
                side,
                side,
                (RectRow(Fraction(0), Fraction(0), side, side, Fraction(31, 10)),),
            ),
        ),
        (
            "NONPOSITIVE_MASS:0",
            FieldSpec(
                3,
                side,
                side,
                (RectRow(Fraction(0), Fraction(0), side, side, Fraction(0)),),
            ),
        ),
        (
            "DEGENERATE_RECT:0",
            FieldSpec(
                3,
                side,
                side,
                (RectRow(Fraction(1), Fraction(0), Fraction(1), side, Fraction(1)),),
            ),
        ),
        (
            "RECT_OUT_OF_FRAME:0",
            FieldSpec(
                3,
                side,
                side,
                (RectRow(Fraction(0), Fraction(0), Fraction(2), side, Fraction(1)),),
            ),
        ),
    ]
    refused: list[str] = []
    for code, sp in bad_specs:
        r = check_field_premises(sp)
        assert not r["ok"]
        assert code in r["errors"], f"expected {code}, got {r['errors']}"
        refused.append(code)
    return {"ok": True, "refused": refused}


def test_k0d() -> dict[str, Any]:
    sq0 = unit_square_vertices(Fraction(1), Fraction(1), Fraction(0))
    assert polygon_area(sq0) == Fraction(1)
    sq345 = unit_square_vertices(Fraction(2), Fraction(2), Fraction(1, 3))
    assert polygon_area(sq345) == Fraction(1)
    clipped = clip_polygon_to_rect(sq0, Fraction(1), Fraction(1), Fraction(2), Fraction(2))
    assert polygon_area(clipped) == Fraction(1, 4)
    oct1 = octagon_vertices(Fraction(2), Fraction(2), Fraction(1, 3), Fraction(1, 10))
    assert polygon_area(oct1) == Fraction(10, 11)
    assert verify_angular_bin_inscribed_square(Fraction(0), Fraction(1, 1000))["ok"]
    return {"ok": True}


def test_k0e() -> dict[str, Any]:
    assert check_deletion(
        126,
        125,
        premise_val=Fraction(112847, 10000),
        premise_strict=True,
        claimed_val=Fraction(112847, 10000),
        claimed_strict=True,
    )["ok"]
    assert not check_deletion(
        125,
        126,
        premise_val=Fraction(11),
        premise_strict=True,
        claimed_val=Fraction(11),
        claimed_strict=True,
    )["ok"]
    assert not check_deletion(
        126,
        125,
        premise_val=Fraction(11),
        premise_strict=False,
        claimed_val=Fraction(11),
        claimed_strict=True,
    )["ok"]
    assert check_border(
        117,
        138,
        1,
        premise_val=Fraction(1200326, 100405),
        premise_strict=False,
        claimed_val=Fraction(1099921, 100405),
        claimed_strict=False,
    )["ok"]
    assert not check_border(
        117,
        139,
        1,
        premise_val=Fraction(12),
        premise_strict=True,
        claimed_val=Fraction(11),
        claimed_strict=True,
    )["ok"]
    assert not check_border(
        117,
        138,
        1,
        premise_val=Fraction(12),
        premise_strict=False,
        claimed_val=Fraction(11),
        claimed_strict=True,
    )["ok"]
    assert check_border(
        180,
        267,
        3,
        premise_val=Fraction(165, 10),
        premise_strict=True,
        claimed_val=Fraction(135, 10),
        claimed_strict=True,
    )["ok"]
    assert not check_border(
        180,
        268,
        3,
        premise_val=Fraction(165, 10),
        premise_strict=True,
        claimed_val=Fraction(135, 10),
        claimed_strict=True,
    )["ok"]
    assert check_tiling(
        10,
        40,
        2,
        premise_val=Fraction(13),
        premise_strict=True,
        claimed_val=Fraction(13, 2),
        claimed_strict=True,
    )["ok"]
    assert not check_tiling(
        10,
        41,
        2,
        premise_val=Fraction(13),
        premise_strict=True,
        claimed_val=Fraction(13, 2),
        claimed_strict=True,
    )["ok"]
    return {"ok": True}


def test_k0f_k0g() -> dict[str, Any]:
    side = Fraction(3, 2)
    good = FieldSpec(
        n=3,
        side=side,
        frame=side,
        rows=(RectRow(Fraction(0), Fraction(0), side, side, Fraction(2295, 1000)),),
    )
    res_good = decide_field(good, initial_bins=16, workers=2)
    assert res_good["ok"], res_good
    assert res_good["status"] == "DECIDED", res_good

    bad1 = FieldSpec(
        n=3,
        side=side,
        frame=side,
        rows=(RectRow(Fraction(0), Fraction(0), side, side, Fraction(22275, 10000)),),
    )
    res_bad1 = decide_field(
        bad1, initial_bins=8, workers=1, max_nodes_per_iv=2000, max_ang_splits=1
    )
    assert not res_bad1["ok"], res_bad1
    assert res_bad1["status"] == "NOT_DECIDED", res_bad1

    bad2 = FieldSpec(
        n=3,
        side=side,
        frame=Fraction(7, 5),
        rows=(
            RectRow(Fraction(0), Fraction(0), Fraction(7, 5), Fraction(7, 5), Fraction(21, 10)),
        ),
    )
    res_bad2 = decide_field(
        bad2, initial_bins=8, workers=1, max_nodes_per_iv=2000, max_ang_splits=1
    )
    assert not res_bad2["ok"], res_bad2
    assert res_bad2["status"] == "NOT_DECIDED", res_bad2

    return {
        "ok": True,
        "good_nodes": res_good["nodes"],
        "good_least_float": res_good["least_accepted_float"],
        "bad1_status": res_bad1["status"],
        "bad2_status": res_bad2["status"],
    }


def test_k0h() -> dict[str, Any]:
    """200-sample soundness audit against exact Fraction polygon clipping."""
    rng = random.Random(20261214)
    lib_path = compile_core()
    lib = load_core_lib(lib_path)

    side = Fraction(5)
    rows = []
    for _ in range(12):
        x0 = Fraction(rng.randint(0, 40), 10)
        y0 = Fraction(rng.randint(0, 40), 10)
        x1 = min(side, x0 + Fraction(rng.randint(1, 15), 10))
        y1 = min(side, y0 + Fraction(rng.randint(1, 15), 10))
        m = Fraction(rng.randint(5, 50), 100)
        rows.append(RectRow(x0, y0, x1, y1, m))
    spec = FieldSpec(n=30, side=side, frame=side, rows=tuple(rows))
    prem = check_field_premises(spec)
    assert prem["ok"]
    rects = prem["rects"]
    encoded = encode_rects(rects)
    c_rects = (CRect * len(encoded))(*[CRect(*r) for r in encoded])

    max_gap = 0.0
    checked = 0
    for _ in range(200):
        idx = rng.randint(0, 127)
        a = Fraction(83, 200) * idx / 128
        b = Fraction(83, 200) * (idx + 1) / 128
        vx, vy, t0, eps = build_inner_lattice_octagon(a, b)
        c_vx = (ctypes.c_int64 * 8)(*vx)
        c_vy = (ctypes.c_int64 * 8)(*vy)

        bx0 = Fraction(rng.randint(250, 410), 100)
        by0 = Fraction(rng.randint(250, 410), 100)
        w = Fraction(rng.randint(1, 20), 200)
        h = Fraction(rng.randint(1, 20), 200)
        cx_f = [bx0, bx0 + w, bx0 + w]
        cy_f = [by0, by0, by0 + h]
        c_cx = (ctypes.c_int64 * 3)(*[int(x * SCALE) for x in cx_f])
        c_cy = (ctypes.c_int64 * 3)(*[int(y * SCALE) for y in cy_f])

        lb_int = lib.single_triangle_bound(len(encoded), c_rects, c_vx, c_vy, c_cx, c_cy)
        lb_frac = Fraction(lb_int, MASS_SCALE)

        u1 = rng.randint(0, 100)
        u2 = rng.randint(0, 100 - u1)
        u3 = 100 - u1 - u2
        px = (u1 * cx_f[0] + u2 * cx_f[1] + u3 * cx_f[2]) / 100
        py = (u1 * cy_f[0] + u2 * cy_f[1] + u3 * cy_f[2]) / 100
        t_rand = a + (b - a) * Fraction(rng.randint(0, 100), 100)

        oct_exact = exact_capture(rects, octagon_vertices(px, py, t0, eps))
        sq_exact = exact_capture(rects, unit_square_vertices(px, py, t_rand))
        assert lb_frac <= oct_exact, (
            f"UNSOUND vs octagon: lb={float(lb_frac)} > oct={float(oct_exact)}"
        )
        assert lb_frac <= sq_exact, (
            f"UNSOUND vs unit square: lb={float(lb_frac)} > sq={float(sq_exact)}"
        )
        max_gap = max(max_gap, float(oct_exact - lb_frac))
        checked += 1

    return {"ok": True, "checked": checked, "max_conservative_gap": round(max_gap, 9)}


def test_k0i() -> dict[str, Any]:
    s1 = parse_exact_surd("4 + sqrt(2)/2")
    assert s1 is not None
    assert s1.compare_fraction(Fraction(470710678, 100000000)) > 0
    assert s1.compare_fraction(Fraction(470710679, 100000000)) < 0
    s2 = ExactSurd(Fraction(1, 2), Fraction(1, 2), 2)
    assert s2.compare_fraction(Fraction(120710678, 100000000)) > 0
    return {"ok": True}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()

    report = {
        "K0a": test_k0a(),
        "K0b_K0c": test_k0b_k0c(),
        "K0d": test_k0d(),
        "K0e": test_k0e(),
        "K0f_K0g": test_k0f_k0g(),
        "K0h": test_k0h(),
        "K0i": test_k0i(),
    }
    assert all(v["ok"] for v in report.values())
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    sys.stdout.write(json.dumps(report, indent=2) + "\n")


if __name__ == "__main__":
    main()
