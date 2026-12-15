#!/usr/bin/env python3
"""Pre-registered synthetic self-tests and negative controls (K01-K12) for r1253 clean-room checkers.

Runs strictly BEFORE downloading or reading DrTorkal-s17-submission.zip.
"""

from __future__ import annotations

import argparse
import json
import sys
from fractions import Fraction
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cleanroom_galois_s18 as gal
import cleanroom_geometry as geo


def run_all_controls() -> dict:
    results: list[dict] = []

    # K01: Bidwell P(s) from packing/frontier/n-017.md -> S_18, unique root in (4.67, 4.68), matches H-255
    g1 = gal.certify_galois_sn(gal.BIDWELL_P_ASC, prime_limit=5000)
    r1 = gal.isolate_and_bisect_root(
        gal.BIDWELL_P_ASC, Fraction(467, 100), Fraction(468, 100), bits=240
    )
    h1 = gal.verify_h255_to_bidwell_identity()
    p_lo, p_hi = Fraction(*r1["bisected_lo_frac"]), Fraction(*r1["bisected_hi_frac"])
    h_lo, h_hi = Fraction(*h1["L_lo_exact"]), Fraction(*h1["L_hi_exact"])
    k01_ok = (
        g1["certified_galois_S_n"]
        and r1["roots_in_open_interval_by_sturm"] == 1
        and h1["gcd_Q_degree"] == 18
        and h1["Q_divides_resultant"]
        and h1["Q_divides_cleared_P"]
        and max(p_lo, h_lo) <= min(p_hi, h_hi)
    )
    results.append({
        "id": "K01",
        "expected": "PASS",
        "passed": k01_ok,
        "detail": {
            "p_18": g1["witness_n_cycle"],
            "p_1_17": g1["witness_1_and_n_minus_1"],
            "p_2": g1["witness_transposition_from_cycle"],
            "L_prefix": r1["bisected_lo_65d"][:30],
            "total_real_roots": r1["total_real_roots_by_sturm"],
        },
    })

    # K02: Reducible degree-18 polynomial (s^2 - 2)(s^16 + s + 1)
    p_reducible = gal.z_mul([-2, 0, 1], [1, 1] + [0] * 14 + [1])
    g2 = gal.certify_galois_sn(p_reducible, prime_limit=500)
    k02_ok = (not g2["certified_irreducible_over_Q"]) and (not g2["certified_galois_S_n"])
    results.append({
        "id": "K02",
        "expected": "REJECT_REDUCIBLE",
        "passed": k02_ok,
        "detail": {"certified_irreducible": g2["certified_irreducible_over_Q"]},
    })

    # K03: Cyclotomic Phi_19(s) = 1 + s + ... + s^18 (irreducible, Gal = C_18)
    phi19 = [1] * 19
    g3 = gal.certify_galois_sn(phi19, prime_limit=1000)
    k03_ok = g3["certified_irreducible_over_Q"] and (not g3["certified_galois_S_n"])
    results.append({
        "id": "K03",
        "expected": "REJECT_NOT_S18",
        "passed": k03_ok,
        "detail": {
            "certified_irreducible": g3["certified_irreducible_over_Q"],
            "witness_n_cycle": g3["witness_n_cycle"],
            "witness_1_and_n_minus_1": g3["witness_1_and_n_minus_1"],
            "witness_transposition": g3["witness_transposition_from_cycle"],
        },
    })

    # K04: Alternating A_4 polynomial x^4 + 8x + 12 (square discriminant, no transposition)
    a4_poly = [12, 8, 0, 0, 1]
    g4 = gal.certify_galois_sn(a4_poly, prime_limit=1000)
    k04_ok = (
        g4["witness_1_and_n_minus_1"] is not None
        and g4["witness_transposition_from_cycle"] is None
        and (not g4["certified_galois_S_n"])
    )
    results.append({
        "id": "K04",
        "expected": "REJECT_NO_TRANSPOSITION",
        "passed": k04_ok,
        "detail": {
            "witness_1_and_n_minus_1": g4["witness_1_and_n_minus_1"],
            "witness_transposition": g4["witness_transposition_from_cycle"],
        },
    })

    # K05: Imprimitive solvable polynomial x^18 - 2
    imp_poly = [-2] + [0] * 17 + [1]
    g5 = gal.certify_galois_sn(imp_poly, prime_limit=1000)
    k05_ok = not g5["certified_galois_S_n"]
    results.append({
        "id": "K05",
        "expected": "REJECT_NOT_S18",
        "passed": k05_ok,
        "detail": {
            "witness_n_cycle": g5["witness_n_cycle"],
            "witness_1_and_n_minus_1": g5["witness_1_and_n_minus_1"],
            "witness_transposition": g5["witness_transposition_from_cycle"],
        },
    })

    # K06: Exact 4x4 grid (16 squares in [0, 4]^2) + rotated 2-square interval packing
    grid16 = [
        (Fraction(2 * ix + 1, 2), Fraction(2 * iy + 1, 2), Fraction(1), Fraction(0))
        for ix in range(4)
        for iy in range(4)
    ]
    v6a = geo.verify_packing_exact(Fraction(4), grid16)
    # 2 squares rotated by pi/4 inside [0, 2*sqrt(2)]^2? Even tighter: one at (1/sqrt(2), 1/sqrt(2)),
    # one at (2/sqrt(2), 2/sqrt(2))? Wait: 2 squares rotated 45 deg separated along (1,1) by sqrt(2) ->
    # centers at (1/sqrt(2), 1/sqrt(2)) and (2/sqrt(2), 2/sqrt(2)) have distance 1 -> overlap? No,
    # half-extent along (1,1)/sqrt(2) is 1/2! Wait: along edge normal (1/sqrt(2), 1/sqrt(2)), half-extent is 1/2!
    # So centers (1/sqrt(2), 1/sqrt(2)) and (3/(2*sqrt(2)) + 0.01, ...) -- let's use exact center separation
    # along x-axis: two 45-deg squares in [0, 2*sqrt(2)] x [0, sqrt(2)] with centers at (1/sqrt(2), 1/sqrt(2))
    # and (3/sqrt(2), 1/sqrt(2)) have exact horizontal separation 2/sqrt(2) = sqrt(2) > 1 (gap = sqrt(2)-1 > 0!).
    inv_s2 = geo.Iv.const(1) / geo.Iv.const(2).sqrt()
    s2 = geo.Iv.const(2).sqrt()
    pad = geo.Iv.const(Fraction(1, 10**20))
    rot2 = [
        (inv_s2 + pad, inv_s2 + pad, inv_s2, inv_s2),
        (inv_s2 * geo.Iv.const(3) + pad * geo.Iv.const(2), inv_s2 + pad, inv_s2, inv_s2),
    ]
    side_rot2 = s2 * geo.Iv.const(2) + pad * geo.Iv.const(4)
    v6b = geo.verify_packing_interval(side_rot2, rot2)
    # Also test exact NumberField verifier on sqrt(2) with exact contacts!
    nf2 = geo.NumberField([-2, 0, 1], Fraction(14, 10), Fraction(15, 10))
    # 1/sqrt(2) = (1/2)*alpha; side = 2*alpha; centers at (1/2*alpha, 1/2*alpha) and (3/2*alpha, 1/2*alpha)
    a_half = [Fraction(0), Fraction(1, 2)]
    a_three_half = [Fraction(0), Fraction(3, 2)]
    side_nf = [Fraction(0), Fraction(2)]
    v6c = geo.verify_packing_nf(
        nf2,
        side_nf,
        [(a_half, a_half, a_half, a_half), (a_three_half, a_half, a_half, a_half)],
    )
    k06_ok = (
        v6a["valid"]
        and v6a["wall_contacts"] == 16
        and v6a["pair_contacts"] == 42  # 24 edge-adjacent + 18 corner-touching pairs
        and v6b["certified_valid"]
        and v6c["valid"]
        and v6c["wall_exact_contacts"] == 4
        and v6c["pair_exact_contacts"] == 1
    )
    results.append({
        "id": "K06",
        "expected": "PASS",
        "passed": k06_ok,
        "detail": {"grid16_contacts": v6a["pair_contacts"], "rot2_iv": v6b["certified_valid"], "rot2_nf": v6c},
    })

    # K07: Overlap by 10^-30 refused
    eps = Fraction(1, 10**30)
    bad_overlap = [
        (Fraction(1, 2), Fraction(1, 2), Fraction(1), Fraction(0)),
        (Fraction(3, 2) - eps, Fraction(1, 2), Fraction(1), Fraction(0)),
    ]
    v7 = geo.verify_packing_exact(Fraction(3), bad_overlap)
    k07_ok = (not v7["valid"]) and len(v7["pair_violations"]) == 1
    results.append({
        "id": "K07",
        "expected": "REJECT_OVERLAP",
        "passed": k07_ok,
        "detail": {"pair_violations": v7["pair_violations"]},
    })

    # K08: Wall breach by 10^-30 refused
    bad_wall = [(Fraction(1, 2) - eps, Fraction(1, 2), Fraction(1), Fraction(0))]
    v8 = geo.verify_packing_exact(Fraction(2), bad_wall)
    k08_ok = (not v8["valid"]) and len(v8["wall_violations"]) == 1
    results.append({
        "id": "K08",
        "expected": "REJECT_WALL",
        "passed": k08_ok,
        "detail": {"wall_violations": v8["wall_violations"]},
    })

    # K09: Non-unit orientation refused
    bad_unit = [(Fraction(1), Fraction(1), Fraction(1) + Fraction(1, 10**20), Fraction(0))]
    v9 = geo.verify_packing_exact(Fraction(3), bad_unit)
    k09_ok = (not v9["valid"]) and v9["non_unit_indices"] == [0]
    results.append({
        "id": "K09",
        "expected": "REJECT_NON_UNIT",
        "passed": k09_ok,
        "detail": {"non_unit_indices": v9["non_unit_indices"]},
    })

    # K10: Valid 2x2 cover passes; puncturing a 10^-12 hole fails with witness
    def rect(x0: Fraction, y0: Fraction, x1: Fraction, y1: Fraction) -> geo.Polygon:
        return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]

    box2 = (Fraction(0), Fraction(0), Fraction(2), Fraction(2))
    good_cover = [
        rect(Fraction(0), Fraction(0), Fraction(1), Fraction(1)),
        rect(Fraction(1), Fraction(0), Fraction(2), Fraction(1)),
        rect(Fraction(0), Fraction(1), Fraction(1), Fraction(2)),
        rect(Fraction(1), Fraction(1), Fraction(2), Fraction(2)),
    ]
    c10a = geo.verify_cover_exact(box2, good_cover)
    hole = Fraction(1, 10**12)
    bad_cover = [
        rect(Fraction(0), Fraction(0), Fraction(1) - hole, Fraction(1)),
        rect(Fraction(1), Fraction(0), Fraction(2), Fraction(1)),
        rect(Fraction(0), Fraction(1), Fraction(1), Fraction(2)),
        rect(Fraction(1), Fraction(1), Fraction(2), Fraction(2)),
    ]
    c10b = geo.verify_cover_exact(box2, bad_cover)
    k10_ok = c10a["covered"] and (not c10b["covered"]) and ("uncovered_witness" in c10b)
    results.append({
        "id": "K10",
        "expected": "PASS_AND_REJECT_HOLE",
        "passed": k10_ok,
        "detail": {"good": c10a, "bad": c10b},
    })

    # K11: Capacity-1 positive (wall cell from exp-247) and negative (oversized interior & wall cells)
    # Interior square of side 71/100 (diameter = 0.71*sqrt(2) = 1.004 > 1) far from walls -> NOT capacity 1
    big_interior = rect(Fraction(2), Fraction(2), Fraction(271, 100), Fraction(271, 100))
    cap_bad_int = geo.verify_cell_capacity_one(Fraction(5), big_interior, max_depth=8)
    # Corner cell of side 79/100 in U=4.676 (from n-017.md exp-247) -> MUST certify capacity <= 1!
    good_corner = rect(Fraction(1, 2), Fraction(1, 2), Fraction(129, 100), Fraction(129, 100))
    cap_good_corner = geo.verify_cell_capacity_one(Fraction(1169, 250), good_corner, max_depth=10)
    # Oversized wall cell of width 1.01, depth 0.5 -> can hold 2 axis-aligned squares!
    bad_wall_cell = rect(Fraction(1), Fraction(1, 2), Fraction(201, 100), Fraction(1))
    cap_bad_wall = geo.verify_cell_capacity_one(Fraction(5), bad_wall_cell, max_depth=8)
    k11_ok = (
        (not cap_bad_int["capacity_le_1"])
        and cap_good_corner["capacity_le_1"]
        and (not cap_bad_wall["capacity_le_1"])
    )
    results.append({
        "id": "K11",
        "expected": "REJECT_CAPACITY",
        "passed": k11_ok,
        "detail": {
            "bad_interior": cap_bad_int["capacity_le_1"],
            "good_corner_exp247": cap_good_corner,
            "bad_wall": cap_bad_wall["capacity_le_1"],
        },
    })

    # K12: Interval arithmetic soundness
    pi = geo.pi_iv()
    s_pi6 = (pi * geo.Iv.const(Fraction(1, 6))).sin()
    c_pi3 = (pi * geo.Iv.const(Fraction(1, 3))).cos()
    t_pi4 = (pi * geo.Iv.const(Fraction(1, 4))).tan()
    ang = geo.Iv(Fraction(3, 10), Fraction(4, 10))
    pyth = ang.sin().sq() + ang.cos().sq()
    # Note: interval dependency makes pyth wider than 1, so check point interval!
    pt_ang = geo.Iv.const(Fraction(37, 100))
    pyth_pt = pt_ang.sin().sq() + pt_ang.cos().sq()
    k12_ok = (
        s_pi6.contains(Fraction(1, 2))
        and float(s_pi6.width()) < 1e-25
        and c_pi3.contains(Fraction(1, 2))
        and float(c_pi3.width()) < 1e-25
        and t_pi4.contains(Fraction(1))
        and float(t_pi4.width()) < 1e-25
        and pyth.contains(Fraction(1))
        and pyth_pt.contains(Fraction(1))
        and float(pyth_pt.width()) < 1e-25
    )
    results.append({
        "id": "K12",
        "expected": "PASS",
        "passed": k12_ok,
        "detail": {
            "sin_pi6_width": float(s_pi6.width()),
            "cos_pi3_width": float(c_pi3.width()),
            "tan_pi4_width": float(t_pi4.width()),
            "pyth_pt_width": float(pyth_pt.width()),
        },
    })

    all_passed = all(r["passed"] for r in results)
    return {
        "lane": "r1253",
        "all_passed": all_passed,
        "passed_count": sum(1 for r in results if r["passed"]),
        "total_count": len(results),
        "controls": results,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", required=True)
    args = parser.parse_args(argv)
    receipt = run_all_controls()
    with open(args.out, "w", encoding="utf-8") as fh:
        json.dump(receipt, fh, indent=2)
        fh.write("\n")
    print(f"SELFTEST passed={receipt['passed_count']}/{receipt['total_count']} all_passed={receipt['all_passed']}")
    for r in receipt["controls"]:
        if not r["passed"]:
            print("  FAILED:", r["id"], r)
    return 0 if receipt["all_passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
