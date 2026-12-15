"""Clean-room negative control suite (C01-C12 from controls-plan.json)."""

from __future__ import annotations

import json
import pathlib
import time
from fractions import Fraction
from typing import Any

from cleanroom_geometry import verify_packing_json
from cleanroom_poly_galois import (
    certify_galois_sd,
    certify_root_isolation_arb,
    factor_degrees_mod_p,
    poly_content_and_stats,
    verify_n240_side_bridge,
)


def run_all_controls(unpacked_root: pathlib.Path) -> dict[str, Any]:
    t0 = time.perf_counter()
    dir_1247 = unpacked_root / "Squaremath-Polynomials-206-240-292" / "Squaremath-Polynomials-206-240-292"
    dir_308 = unpacked_root / "Squaremath-Polynomials-308" / "Squaremath-Polynomials-308"

    p292_data = json.loads((dir_1247 / "n206-292" / "polynomial292.json").read_text())
    p292_asc = list(reversed([int(c) for c in p292_data["coefficients_descending"]]))
    lo292, hi292 = [int(v) for v in p292_data["interval_numerators"]]
    den292 = int(p292_data["interval_denominator"])

    controls: dict[str, Any] = {}

    # C01: Non-primitive scaling 2 * P_292
    st_c01 = poly_content_and_stats([2 * c for c in p292_asc])
    controls["C01"] = {
        "refused": (not st_c01["primitive"]) and st_c01["content"] == 2,
        "content": st_c01["content"],
    }

    # C02: Reducible product (W + 1) * P_292
    red_c02 = [0] * (len(p292_asc) + 1)
    for k, c in enumerate(p292_asc):
        red_c02[k] += c
        red_c02[k + 1] += c
    recs_c02 = [factor_degrees_mod_p(red_c02, q) for q in [101, 103, 107, 109]]
    cert_c02 = certify_galois_sd(len(red_c02) - 1, recs_c02)
    controls["C02"] = {
        "refused": (not cert_c02["certified_sd"]) and (not cert_c02.get("irreducible", True)),
        "reason": cert_c02["reason"],
        "surviving_subset_sums": cert_c02.get("surviving_subset_sums", [])[:5],
    }

    # C03: Prime dividing leading coefficient a_59 (71165165824 is even -> p = 2 | a_59)
    rec_c03 = factor_degrees_mod_p(p292_asc, 2)
    controls["C03"] = {
        "refused": (not rec_c03["ok"]) and rec_c03["reason"] == "bad_reduction_divides_lc",
        "reason": rec_c03.get("reason"),
    }

    # C04: Repeated-factor polynomial (W^2 + 3W + 5)^2 = W^4 + 6W^3 + 19W^2 + 30W + 25
    rec_c04 = factor_degrees_mod_p([25, 30, 19, 6, 1], 101)
    controls["C04"] = {
        "refused": (not rec_c04["ok"]) and rec_c04["reason"] == "not_squarefree_mod_p",
        "reason": rec_c04.get("reason"),
    }

    # C05: Prime witness set lacking odd permutation (even-only primes for P_292)
    rec_p29 = factor_degrees_mod_p(p292_asc, 29)
    even_recs = [rec_p29]
    for cand_p in [101, 103, 107, 109, 113, 127, 131, 137, 139, 149, 151, 157, 163, 167, 173]:
        r = factor_degrees_mod_p(p292_asc, cand_p)
        if r["ok"] and not r["odd_permutation"]:
            even_recs.append(r)
            if len(even_recs) >= 6:
                break
    cert_c05 = certify_galois_sd(59, even_recs)
    controls["C05"] = {
        "refused": (not cert_c05["certified_sd"])
        and cert_c05["reason"] in {"no_odd_permutation", "no_jordan_prime_cycle"},
        "reason": cert_c05["reason"],
        "primes_tested": [r["prime"] for r in even_recs],
    }

    # C06: Constant-term mutation a_0 -> a_0 + max(1, |a_0| // 10^30) fails root isolation
    mut_c06 = list(p292_asc)
    mut_c06[0] += max(1, abs(mut_c06[0]) // (10**30))
    iso_c06 = certify_root_isolation_arb(mut_c06, lo292, hi292, den292)
    controls["C06"] = {
        "refused": not iso_c06["isolated"],
        "sign_lo": iso_c06.get("sign_lo"),
        "sign_hi": iso_c06.get("sign_hi"),
    }

    # C07: Shifted root-free interval (lo + 1, hi + 1) / den292 refused
    iso_c07 = certify_root_isolation_arb(p292_asc, lo292 + 1000, hi292 + 1000, den292)
    controls["C07"] = {
        "refused": not iso_c07["isolated"],
        "sign_lo": iso_c07.get("sign_lo"),
        "sign_hi": iso_c07.get("sign_hi"),
    }

    # C08: Container side shrunk by 1e-30 on n=292 refused by wall checker
    g_c08 = verify_packing_json(dir_1247 / "n206-292" / "packing292.json", shrink_side=1e-30)
    controls["C08"] = {
        "refused": (not g_c08["ok"]) and g_c08["geometry"]["walls_fail"] > 0,
        "walls_fail": g_c08["geometry"]["walls_fail"],
    }

    # C09: Duplicated square 0 -> 1 on n=292 refused by pair checker
    g_c09 = verify_packing_json(dir_1247 / "n206-292" / "packing292.json", duplicate_sq0_to_1=True)
    controls["C09"] = {
        "refused": (not g_c09["ok"]) and g_c09["geometry"]["pairs_fail"] > 0,
        "pairs_fail": g_c09["geometry"]["pairs_fail"],
    }

    # C10: Krawczyk center perturbed by 1e-30 on n=292 refused by Krawczyk
    g_c10 = verify_packing_json(dir_1247 / "n206-292" / "packing292.json", perturb_center=1e-30)
    controls["C10"] = {
        "refused": (not g_c10["ok"]) and g_c10["stage"] == "krawczyk",
        "stage": g_c10.get("stage"),
    }

    # C11: Corrupted P_240 + 1 refused by exact Z[S] quadratic side bridge
    p240_data = json.loads((dir_1247 / "n240" / "polynomial240.json").read_text())
    ang240_data = json.loads((dir_1247 / "n240" / "angular240.json").read_text())
    p240_asc = list(reversed([int(c) for c in p240_data["coefficients_descending"]]))
    ang240_asc = [int(c) for c in ang240_data["coefficients_ascending"]]
    mut_p240 = list(p240_asc)
    mut_p240[0] += 1
    br_c11 = verify_n240_side_bridge(ang240_asc, mut_p240)
    controls["C11"] = {
        "refused": not br_c11["ok"],
        "exact_match_all_coefficients": br_c11.get("exact_match_all_coefficients"),
    }

    # C12: Cross-issue check on #1248 n=308 vs #1243 new n=308 bound (17.993415893337) vs T-354 (#1135)
    iv308 = json.loads((dir_308 / "intervals.json").read_text())["308"]
    lo308_prefix = Fraction(iv308["lower_endpoint"][:40])
    bound_1243 = Fraction("17.993415893337")
    bound_t354 = Fraction(17995554047368946461081105844977, 10**30)
    diff_above_1243 = float(lo308_prefix - bound_1243)
    gap_below_t354 = float(bound_t354 - lo308_prefix)
    controls["C12"] = {
        "refused": diff_above_1243 > 2e-3 and 0 < gap_below_t354 < 1e-16,
        "exceeds_1243_by": diff_above_1243,
        "gap_below_T354_1135": gap_below_t354,
        "belongs_to": "T-354 (#1135), NOT #1243",
    }

    all_refused = all(c["refused"] for c in controls.values())
    return {
        "all_controls_passed": all_refused,
        "passed_count": sum(1 for c in controls.values() if c["refused"]),
        "total_count": len(controls),
        "controls": controls,
        "elapsed_s": round(time.perf_counter() - t0, 3),
    }


if __name__ == "__main__":
    root = pathlib.Path("/Volumes/spud-ext3/tmp/review-1247-1248/unpacked")
    res = run_all_controls(root)
    print(json.dumps(res, indent=2))
