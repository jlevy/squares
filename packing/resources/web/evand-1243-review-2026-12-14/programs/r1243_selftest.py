#!/usr/bin/env python3
"""Synthetic self-tests (K0a-K0f) for clean-room checker r1243_exact.py.

Runs strictly on synthetic data before freezing Commit 2 and before fetching the submission.
"""

from __future__ import annotations

import argparse
import json
import random
import sys
import time
from fractions import Fraction
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import r1243_exact as ex

EPS = Fraction(1, 10**30)


def _record(records: list[dict], cid: str, name: str, passed: bool, detail: str = "") -> None:
    records.append({"control": cid, "name": name, "passed": passed, "detail": detail})


def run_selftests() -> dict:
    t0 = time.perf_counter()
    records: list[dict] = []

    # K0a: Valid synthetic packings
    # 1. Four touching axis-parallel squares in [0, 2]^2
    sq4 = [
        ex.build_square(0, Fraction(1, 2), Fraction(1, 2), Fraction(0)),
        ex.build_square(1, Fraction(3, 2), Fraction(1, 2), Fraction(0)),
        ex.build_square(2, Fraction(1, 2), Fraction(3, 2), Fraction(0)),
        ex.build_square(3, Fraction(3, 2), Fraction(3, 2), Fraction(0)),
    ]
    r = ex.verify_squares(sq4, Fraction(2))
    _record(
        records,
        "K0a",
        "4_axis_touching",
        r["valid"]
        and r["walls"]["zero"] == 8
        and r["pairs"]["method_a"]["touching"] == 6
        and r["pairs"]["method_a"]["strict"] == 0
        and len(r["pairs"]["disagreements"]) == 0,
        f"touching={r['pairs']['method_a']['touching']} wall_zero={r['walls']['zero']}",
    )

    # 2. Four padded axis-parallel squares with 1e-30 margin
    sq4p = [
        ex.build_square(0, Fraction(1, 2) + EPS, Fraction(1, 2) + EPS, Fraction(0)),
        ex.build_square(1, Fraction(3, 2) + 2 * EPS, Fraction(1, 2) + EPS, Fraction(0)),
        ex.build_square(2, Fraction(1, 2) + EPS, Fraction(3, 2) + 2 * EPS, Fraction(0)),
        ex.build_square(3, Fraction(3, 2) + 2 * EPS, Fraction(3, 2) + 2 * EPS, Fraction(0)),
    ]
    r = ex.verify_squares(sq4p, Fraction(2) + 3 * EPS)
    _record(
        records,
        "K0a",
        "4_axis_padded_1e-30",
        r["valid"]
        and r["walls"]["zero"] == 0
        and r["walls"]["min_slack"] == EPS
        and r["pairs"]["method_a"]["touching"] == 0
        and r["pairs"]["method_a"]["min_gap"] == EPS,
        f"min_gap={float(r['pairs']['method_a']['min_gap']):.3e}",
    )

    # 3. Two 3-4-5 rotated squares (t = 1/3 -> u = (4/5, 3/5)) in exact contact
    t_345 = Fraction(1, 3)
    # Half-extent along x and y is (4/5 + 3/5)/2 = 7/10
    sq2r = [
        ex.build_square(0, Fraction(7, 10), Fraction(7, 10), t_345),
        ex.build_square(1, Fraction(7, 10) + Fraction(4, 5), Fraction(7, 10) + Fraction(3, 5), t_345),
    ]
    # Max x = 7/10 + 4/5 + 7/10 = 11/5; max y = 7/10 + 3/5 + 7/10 = 2
    r = ex.verify_squares(sq2r, Fraction(11, 5))
    _record(
        records,
        "K0a",
        "2_rotated_345_touching",
        r["valid"] and r["pairs"]["method_a"]["touching"] == 1 and r["walls"]["zero"] == 3,
        f"touching={r['pairs']['method_a']['touching']} wall_zero={r['walls']['zero']}",
    )

    # 4. Mixed orientation (t = 1/2 and t = -1/3) separated strictly
    sq2m = [
        ex.build_square(0, Fraction(1), Fraction(1), Fraction(1, 2)),
        ex.build_square(1, Fraction(5, 2), Fraction(1), Fraction(-1, 3)),
    ]
    r = ex.verify_squares(sq2m, Fraction(4))
    _record(
        records,
        "K0a",
        "2_mixed_angles_valid",
        r["valid"] and r["pairs"]["method_a"]["strict"] == 1 and r["pairs"]["method_b"]["ok"],
        f"min_gap={float(r['pairs']['method_a']['min_gap']):.6f}",
    )

    # K0b: Sharp 1e-30 negative perturbations
    # 1. Pair overlap by 1e-30 on rotated 3-4-5 pair
    sq2r_ov = [
        sq2r[0],
        ex.build_square(
            1,
            Fraction(7, 10) + Fraction(4, 5) - EPS * Fraction(4, 5),
            Fraction(7, 10) + Fraction(3, 5) - EPS * Fraction(3, 5),
            t_345,
        ),
    ]
    r = ex.verify_squares(sq2r_ov, Fraction(11, 5))
    _record(
        records,
        "K0b",
        "rotated_overlap_1e-30",
        (not r["valid"])
        and r["pairs"]["method_a"]["overlapping_count"] == 1
        and r["pairs"]["method_b"]["overlapping_count"] == 1
        and len(r["pairs"]["disagreements"]) == 0,
        f"gap={float(r['pairs']['method_a']['min_gap']):.3e}",
    )

    # 2. Side shrunk by 1e-30 below extent
    r = ex.verify_squares(sq2r, Fraction(11, 5) - EPS)
    _record(
        records,
        "K0b",
        "side_shrink_1e-30",
        (not r["valid"]) and r["walls"]["negative"] == 1 and r["pairs"]["ok"],
        f"wall_neg={r['walls']['negative']}",
    )

    # 3. Corner across x=0 by 1e-30
    sq2r_left = [
        ex.build_square(0, Fraction(7, 10) - EPS, Fraction(7, 10), t_345),
        sq2r[1],
    ]
    r = ex.verify_squares(sq2r_left, Fraction(11, 5))
    _record(
        records,
        "K0b",
        "left_wall_1e-30",
        (not r["valid"]) and r["walls"]["negative"] == 1,
        f"min_slack={float(r['walls']['min_slack']):.3e}",
    )

    # K0c: Format, count, duplicate, non-positive side, non-unit square
    bad_texts = [
        ("missing_row", "2 3\n1/2 1/2 0\n"),
        ("extra_row", "1 3\n1/2 1/2 0\n3/2 1/2 0\n"),
        ("extra_token", "1 3\n1/2 1/2 0 0\n"),
        ("zero_side", "1 0\n1/2 1/2 0\n"),
        ("neg_side", "1 -2\n1/2 1/2 0\n"),
        ("float_sci", "1 1e1\n0.5 0.5 0\n"),
        ("zero_den", "1 3\n1/0 1/2 0\n"),
    ]
    for name, txt in bad_texts:
        refused = False
        try:
            ex.parse_cert_text(txt)
        except ex.CertFormatError:
            refused = True
        _record(records, "K0c", f"parse_refuse_{name}", refused, "")

    # Wrong expected_n
    refused = False
    try:
        ex.parse_cert_text("1 2\n1/2 1/2 0\n", expected_n=2)
    except ex.CertFormatError:
        refused = True
    _record(records, "K0c", "parse_refuse_expected_n_mismatch", refused, "")

    # Duplicate square
    r = ex.verify_squares([sq4[0], sq4[0]], Fraction(2))
    _record(
        records,
        "K0c",
        "duplicate_square_refused",
        (not r["valid"])
        and r["pairs"]["method_a"]["overlapping_count"] == 1
        and r["pairs"]["method_b"]["overlapping_count"] == 1,
        "",
    )

    # Non-unit square (shrunk by 1 - 1e-30 so it fits strictly, caught ONLY by shape check)
    c0, c1, c2, c3 = sq4[0].corners
    scale_down = 1 - EPS
    shrunk_corners = tuple(
        (sq4[0].cx + (px - sq4[0].cx) * scale_down, sq4[0].cy + (py - sq4[0].cy) * scale_down)
        for px, py in (c0, c1, c2, c3)
    )
    sq_bad = ex.build_square_from_corners(0, shrunk_corners)  # type: ignore[arg-type]
    r = ex.verify_squares([sq_bad], Fraction(2))
    _record(
        records,
        "K0c",
        "non_unit_shrunk_1e-30_refused",
        (not r["valid"]) and (not r["unit_squares_ok"]) and r["walls"]["ok"] and r["pairs"]["ok"],
        str(r["bad_shapes"]),
    )

    # Non-parallelogram (one corner moved by 1e-30)
    skew_corners = ((c0[0] + EPS, c0[1]), c1, c2, c3)
    sq_skew = ex.build_square_from_corners(0, skew_corners)
    r = ex.verify_squares([sq_skew], Fraction(2))
    _record(
        records,
        "K0c",
        "non_parallelogram_1e-30_refused",
        (not r["valid"]) and (not r["unit_squares_ok"]),
        str(r["bad_shapes"]),
    )

    # K0d: 400 random + adversarial rational pairs differentially tested (Method A vs Method B)
    rng = random.Random(124301)
    disagreements_k0d = 0
    overlaps_k0d = 0
    touching_k0d = 0
    strict_k0d = 0
    for idx in range(400):
        t1 = Fraction(rng.randint(-12, 12), rng.randint(1, 12))
        t2 = Fraction(rng.randint(-12, 12), rng.randint(1, 12))
        s1 = ex.build_square(0, Fraction(0), Fraction(0), t1)
        if idx < 100:
            # Force adversarial near-contact / exact-contact / 1e-30 overlap
            dx = Fraction(rng.randint(-15, 15), 10)
            dy = Fraction(rng.randint(-15, 15), 10)
            s2_init = ex.build_square(1, dx, dy, t2)
            gap0, nrm = ex.pair_gap_method_a(s1, s2_init)
            mode = idx % 3
            if mode == 0:
                shift = -gap0  # exact contact
            elif mode == 1:
                shift = -gap0 - EPS  # 1e-30 overlap
            else:
                shift = -gap0 + EPS  # 1e-30 separated
            s2 = ex.build_square(1, dx + shift * nrm[0], dy + shift * nrm[1], t2)
        else:
            dx = Fraction(rng.randint(-18, 18), 10)
            dy = Fraction(rng.randint(-18, 18), 10)
            s2 = ex.build_square(1, dx, dy, t2)

        gap, _ = ex.pair_gap_method_a(s1, s2)
        if (
            s1.max_x <= s2.min_x
            or s2.max_x <= s1.min_x
            or s1.max_y <= s2.min_y
            or s2.max_y <= s1.min_y
        ):
            ta = Fraction(0)
        else:
            ta = ex.clip_intersection_twice_area_method_b(s1.corners, s2.corners)
        a_ov = gap < 0
        b_ov = ta > 0
        if a_ov != b_ov:
            disagreements_k0d += 1
        if a_ov:
            overlaps_k0d += 1
        elif gap == 0:
            touching_k0d += 1
        else:
            strict_k0d += 1

    _record(
        records,
        "K0d",
        "400_pairs_method_a_vs_b",
        disagreements_k0d == 0 and overlaps_k0d > 50 and strict_k0d > 50 and touching_k0d >= 30,
        f"disagreements={disagreements_k0d} ov={overlaps_k0d} touch={touching_k0d} strict={strict_k0d}",
    )

    # K0e: Quarter-turn half-angle tangent equivalence
    t_base = Fraction(5, 17)
    s_base = ex.build_square(0, Fraction(3, 2), Fraction(7, 4), t_base)
    equiv_ts = [
        (1 + t_base) / (1 - t_base),
        -Fraction(1, 1) / t_base,
        (t_base - 1) / (t_base + 1),
    ]
    all_equiv = True
    for tk in equiv_ts:
        sk = ex.build_square(0, Fraction(3, 2), Fraction(7, 4), tk)
        if set(sk.corners) != set(s_base.corners):
            all_equiv = False
    _record(records, "K0e", "quarter_turn_tangent_equivalence", all_equiv, "")

    # K0f: Exact 12-place ceiling & contraction self-test
    q_exact = Fraction("12.951440609832")
    c_exact = ex.ceil_decimal(q_exact, 12)
    c_plus = ex.ceil_decimal(q_exact + EPS, 12)
    c_minus = ex.ceil_decimal(q_exact - EPS, 12)
    _record(
        records,
        "K0f",
        "exact_12_place_ceiling",
        c_exact == "12.951440609832"
        and c_plus == "12.951440609833"
        and c_minus == "12.951440609832",
        f"exact={c_exact} plus={c_plus} minus={c_minus}",
    )

    # Contraction self-test on sq4p: uniform contraction closes the 1e-30 padding
    ctr = ex.uniform_contraction(sq4p, Fraction(2) + 3 * EPS)
    _record(
        records,
        "K0f",
        "uniform_contraction_synthetic",
        ctr["contracted_side"] == Fraction(2) and ctr["margin"] == 3 * EPS,
        f"contracted_side={ctr['contracted_side']} margin={float(ctr['margin']):.3e}",
    )

    passed = sum(1 for rec in records if rec["passed"])
    total = len(records)
    return {
        "lane": "r1243",
        "passed": passed,
        "total": total,
        "all_passed": passed == total,
        "elapsed_sec": round(time.perf_counter() - t0, 3),
        "records": records,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Run K0a-K0f synthetic self-tests")
    parser.add_argument("--out", type=Path, required=True, help="JSON output receipt path")
    args = parser.parse_args()

    res = run_selftests()
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(res, indent=2) + "\n", encoding="utf-8")
    print(f"SELFTEST {res['passed']}/{res['total']} all_passed={res['all_passed']} dt={res['elapsed_sec']}s")
    if not res["all_passed"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
