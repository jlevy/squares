"""Clean-room master verification runner for issues #1247 (206, 240, 292) and #1248 (71, 273, 304, 308).

Executes all polynomial, root-isolation, global real-root count (where feasible within budget),
author-prime + fresh-prime S_d Galois certification, Krawczyk contact-system certification,
zero-tolerance geometry, pose identity against standing main house witnesses, algebraic bridges,
and all 12 negative controls C01-C12, writing JSON receipts to `out/`.
"""

from __future__ import annotations

import json
import pathlib
import sys
import time
from fractions import Fraction
from typing import Any

sys.set_int_max_str_digits(0)

from cleanroom_controls import run_all_controls
from cleanroom_geometry import (
    compare_pose_to_house_yaml,
    verify_n71_system,
    verify_packing_json,
)
from cleanroom_poly_galois import (
    certify_galois_sd,
    certify_root_isolation_arb,
    count_real_roots_bernstein_rigorous,
    count_real_roots_flint_exact,
    decode_bin_poly_ascending,
    factor_degrees_mod_p,
    find_fresh_sd_witnesses,
    poly_content_and_stats,
    verify_n240_side_bridge,
    verify_n304_mod_and_eval,
)


def _parse_decimal_cell(lower_str: str, dec_places: int) -> tuple[int, int, int]:
    """Parse '16.9781...' with `dec_places` digits after '.' into (lo_num, hi_num, 10^dec_places)."""
    whole, frac = lower_str.split(".")
    assert len(frac) == dec_places, f"Expected {dec_places} decimals, got {len(frac)}"
    lo_num = int(whole + frac)
    return lo_num, lo_num + 1, 10**dec_places


def _exact_gap_str(house_frac: Fraction, lo_num: int, hi_num: int, den: int) -> dict[str, Any]:
    g_lo = house_frac - Fraction(hi_num, den)
    g_hi = house_frac - Fraction(lo_num, den)
    return {
        "strictly_below_house": g_lo > 0,
        "gap_approx": float((g_lo + g_hi) / 2),
        "gap_min": float(g_lo),
        "gap_max": float(g_hi),
    }


def run_issue_1247(unpacked: pathlib.Path, repo_root: pathlib.Path) -> dict[str, Any]:
    t0 = time.perf_counter()
    base = unpacked / "Squaremath-Polynomials-206-240-292" / "Squaremath-Polynomials-206-240-292"
    iv_all = json.loads((base / "intervals.json").read_text())
    out: dict[str, Any] = {"issue": 1247, "cases": {}}

    # Exact standing house fractions on main + #1243 stated bounds:
    house_240 = Fraction(3991148396884170024037178446587, 250000000000000000000000000000)
    bound_1243_206 = Fraction("14.860133426996")
    bound_1243_292 = Fraction("17.589053943332")

    # --- n = 292 (deg 59) ---
    print("[1247] Verifying n=292 (deg 59)...", flush=True)
    p292_j = json.loads((base / "n206-292" / "polynomial292.json").read_text())
    p292_asc = list(reversed([int(c) for c in p292_j["coefficients_descending"]]))
    lo292, hi292 = [int(v) for v in p292_j["interval_numerators"]]
    den292 = int(p292_j["interval_denominator"])
    auth_primes_292 = [int(pr) for pr, _ in p292_j["factor_degrees"]]
    auth_recs_292 = [factor_degrees_mod_p(p292_asc, pr) for pr in auth_primes_292]
    auth_match_292 = all(
        r["ok"] and r["factor_degrees"] == sorted(ds)
        for r, (_, ds) in zip(auth_recs_292, p292_j["factor_degrees"], strict=True)
    )
    fresh_292 = find_fresh_sd_witnesses(p292_asc, set(auth_primes_292), 2003)
    iso_292 = certify_root_isolation_arb(p292_asc, lo292, hi292, den292)
    roots_292 = count_real_roots_flint_exact(p292_asc, lo292, hi292, den292)
    geom_292 = verify_packing_json(base / "n206-292" / "packing292.json")
    out["cases"]["292"] = {
        "claimed": iv_all["292"],
        "stats": poly_content_and_stats(p292_asc),
        "author_primes_match": auth_match_292,
        "author_sd_cert": certify_galois_sd(59, auth_recs_292),
        "fresh_sd_cert": fresh_292["cert"],
        "fresh_records": fresh_292["records"],
        "root_isolation": iso_292,
        "global_real_roots": roots_292,
        "gap_below_1243_bound": _exact_gap_str(bound_1243_292, lo292, hi292, den292),
        "geometry": {k: v for k, v in geom_292.items() if k not in {"centers_mid", "dirs_mid"}},
    }

    # --- n = 206 (deg 508) ---
    print("[1247] Verifying n=206 (deg 508)...", flush=True)
    p206_j = json.loads((base / "n206-292" / "polynomial206.json").read_text())
    p206_asc = list(reversed([int(c) for c in p206_j["coefficients_descending"]]))
    lo206, hi206 = [int(v) for v in p206_j["interval_numerators"]]
    den206 = int(p206_j["interval_denominator"])
    auth_primes_206 = [int(pr) for pr, _ in p206_j["factor_degrees"]]
    auth_recs_206 = [factor_degrees_mod_p(p206_asc, pr) for pr in auth_primes_206]
    auth_match_206 = all(
        r["ok"] and r["factor_degrees"] == sorted(ds)
        for r, (_, ds) in zip(auth_recs_206, p206_j["factor_degrees"], strict=True)
    )
    fresh_206 = find_fresh_sd_witnesses(p206_asc, set(auth_primes_206), 2003)
    iso_206 = certify_root_isolation_arb(p206_asc, lo206, hi206, den206)
    roots_206 = count_real_roots_flint_exact(p206_asc, lo206, hi206, den206)
    geom_206 = verify_packing_json(base / "n206-292" / "packing206.json")
    out["cases"]["206"] = {
        "claimed": iv_all["206"],
        "stats": poly_content_and_stats(p206_asc),
        "author_primes_match": auth_match_206,
        "author_sd_cert": certify_galois_sd(508, auth_recs_206),
        "fresh_sd_cert": fresh_206["cert"],
        "fresh_records": fresh_206["records"],
        "root_isolation": iso_206,
        "global_real_roots": roots_206,
        "gap_below_1243_bound": _exact_gap_str(bound_1243_206, lo206, hi206, den206),
        "geometry": {k: v for k, v in geom_206.items() if k not in {"centers_mid", "dirs_mid"}},
    }

    # --- n = 240 (deg 1,566) ---
    print("[1247] Verifying n=240 (deg 1,566)...", flush=True)
    p240_j = json.loads((base / "n240" / "polynomial240.json").read_text())
    ang240_j = json.loads((base / "n240" / "angular240.json").read_text())
    p240_asc = list(reversed([int(c) for c in p240_j["coefficients_descending"]]))
    ang240_asc = [int(c) for c in ang240_j["coefficients_ascending"]]
    lo240, hi240 = [int(v) for v in p240_j["interval_numerators"]]
    den240 = int(p240_j["interval_denominator"])
    auth_primes_240 = [int(pr) for pr, _ in ang240_j["factor_degrees"]]
    auth_recs_240_side = [factor_degrees_mod_p(p240_asc, pr) for pr in auth_primes_240]
    auth_recs_240_ang = [factor_degrees_mod_p(ang240_asc, pr) for pr in auth_primes_240]
    auth_match_240 = all(
        rs["ok"]
        and ra["ok"]
        and rs["factor_degrees"] == sorted(ds)
        and ra["factor_degrees"] == sorted(ds)
        for rs, ra, (_, ds) in zip(
            auth_recs_240_side, auth_recs_240_ang, ang240_j["factor_degrees"], strict=True
        )
    )
    fresh_240 = find_fresh_sd_witnesses(p240_asc, set(auth_primes_240), 2003)
    # Cross-check angular240 matches fresh side primes too!
    fresh_ang_match_240 = all(
        factor_degrees_mod_p(ang240_asc, r["prime"])["factor_degrees"] == r["factor_degrees"]
        for r in fresh_240["records"]
    )
    iso_240 = certify_root_isolation_arb(p240_asc, lo240, hi240, den240)
    roots_240 = count_real_roots_bernstein_rigorous(p240_asc, lo240, hi240, den240)
    bridge_240 = verify_n240_side_bridge(ang240_asc, p240_asc)
    geom_240 = verify_packing_json(base / "n240" / "packing240.json")
    pose_240 = compare_pose_to_house_yaml(
        240,
        float(geom_240["side_mid"]),
        geom_240["centers_mid"],
        geom_240["dirs_mid"],
        centered=True,
        witness_yaml_path=repo_root / "packing" / "witnesses" / "known-best" / "n-240.yaml",
    )
    out["cases"]["240"] = {
        "claimed": iv_all["240"],
        "stats_side": poly_content_and_stats(p240_asc),
        "stats_angular": poly_content_and_stats(ang240_asc),
        "author_primes_match_both_side_and_angular": auth_match_240,
        "author_sd_cert": certify_galois_sd(1566, auth_recs_240_side),
        "fresh_sd_cert": fresh_240["cert"],
        "fresh_records": fresh_240["records"],
        "fresh_angular_matches_side": fresh_ang_match_240,
        "root_isolation": iso_240,
        "global_real_roots": roots_240,
        "exact_z_s_side_bridge": bridge_240,
        "gap_below_T350_house": _exact_gap_str(house_240, lo240, hi240, den240),
        "geometry": {k: v for k, v in geom_240.items() if k not in {"centers_mid", "dirs_mid"}},
        "pose_vs_house_T350": pose_240,
    }

    out["elapsed_s"] = round(time.perf_counter() - t0, 3)
    return out


def run_issue_1248(unpacked: pathlib.Path, repo_root: pathlib.Path) -> dict[str, Any]:
    t0 = time.perf_counter()
    base_a = unpacked / "Squaremath-Polynomials-71-273-304" / "Squaremath-Polynomials-71-273-304"
    base_b = unpacked / "Squaremath-Polynomials-308" / "Squaremath-Polynomials-308"
    iv_a = json.loads((base_a / "intervals.json").read_text())
    iv_b = json.loads((base_b / "intervals.json").read_text())
    out: dict[str, Any] = {"issue": 1248, "cases": {}}

    house_273 = Fraction(679124774537204479195882034159, 40000000000000000000000000000)
    house_308 = Fraction(17995554047368946461081105844977, 10**30)
    bound_1243_308 = Fraction("17.993415893337")

    # --- n = 273 (deg 8,544) ---
    print("[1248] Verifying n=273 (deg 8,544)...", flush=True)
    p273_asc = decode_bin_poly_ascending(base_a / "n273" / "polynomial273.bin")
    a273_asc = decode_bin_poly_ascending(base_a / "n273" / "angular273.bin")
    grp273 = json.loads((base_a / "n273" / "group.json").read_text())
    auth_p_273 = [int(pr) for pr, _ in grp273]
    auth_recs_273_side = [factor_degrees_mod_p(p273_asc, pr) for pr in auth_p_273]
    auth_recs_273_ang = [factor_degrees_mod_p(a273_asc, pr) for pr in auth_p_273]
    auth_match_273 = all(
        rs["ok"]
        and ra["ok"]
        and rs["factor_degrees"] == sorted(ds)
        and ra["factor_degrees"] == sorted(ds)
        for rs, ra, (_, ds) in zip(auth_recs_273_side, auth_recs_273_ang, grp273, strict=True)
    )
    fresh_273 = find_fresh_sd_witnesses(p273_asc, set(auth_p_273), 100003, max_primes_to_try=6)
    print(f"[1248] n=273 Galois done ({fresh_273['cert']['certified_sd']}); checking angular + isolation + geom...", flush=True)
    fresh_ang_match_273 = all(
        factor_degrees_mod_p(a273_asc, r["prime"])["factor_degrees"] == r["factor_degrees"]
        for r in fresh_273["records"][:2]
    )
    lo273, hi273, den273 = _parse_decimal_cell(
        iv_a["273"]["lower_endpoint"], int(iv_a["273"]["decimal_places"])
    )
    iso_273 = certify_root_isolation_arb(p273_asc, lo273, hi273, den273)
    geom_273 = verify_packing_json(base_a / "n273" / "packing273.json")
    pose_273 = compare_pose_to_house_yaml(
        273,
        float(geom_273["side_mid"]),
        geom_273["centers_mid"],
        geom_273["dirs_mid"],
        centered=True,
        witness_yaml_path=repo_root / "packing" / "witnesses" / "known-best" / "n-273.yaml",
    )
    out["cases"]["273"] = {
        "claimed": {k: v for k, v in iv_a["273"].items() if k != "lower_endpoint"}
        | {"lower_endpoint_prefix": iv_a["273"]["lower_endpoint"][:50]},
        "stats_side": poly_content_and_stats(p273_asc),
        "stats_angular": poly_content_and_stats(a273_asc),
        "author_primes_match_both_side_and_angular": auth_match_273,
        "author_sd_cert": certify_galois_sd(8544, auth_recs_273_side),
        "fresh_sd_cert": fresh_273["cert"],
        "fresh_records": fresh_273["records"],
        "fresh_angular_matches_side": fresh_ang_match_273,
        "root_isolation": iso_273,
        "gap_below_T353_house": _exact_gap_str(
            house_273,
            int(iv_a["273"]["lower_endpoint"][:42].replace(".", "")),
            int(iv_a["273"]["lower_endpoint"][:42].replace(".", "")) + 1,
            10**39,
        ),
        "geometry": {k: v for k, v in geom_273.items() if k not in {"centers_mid", "dirs_mid"}},
        "pose_vs_house_T353": pose_273,
    }

    # --- n = 308 (deg 11,576, earlier layout T-354 / #1135) ---
    print("[1248] Verifying n=308 (deg 11,576, T-354 / #1135)...", flush=True)
    p308_asc = decode_bin_poly_ascending(base_b / "n308-earlier" / "polynomial308.bin")
    a308_asc = decode_bin_poly_ascending(base_b / "n308-earlier" / "angular308.bin")
    grp308 = json.loads((base_b / "n308-earlier" / "group.json").read_text())
    auth_p_308 = [int(pr) for pr, _ in grp308]
    auth_recs_308_side = [factor_degrees_mod_p(p308_asc, pr) for pr in auth_p_308]
    auth_recs_308_ang = [factor_degrees_mod_p(a308_asc, pr) for pr in auth_p_308]
    auth_match_308 = all(
        rs["ok"]
        and ra["ok"]
        and rs["factor_degrees"] == sorted(ds)
        and ra["factor_degrees"] == sorted(ds)
        for rs, ra, (_, ds) in zip(auth_recs_308_side, auth_recs_308_ang, grp308, strict=True)
    )
    fresh_308 = find_fresh_sd_witnesses(p308_asc, set(auth_p_308), 100003, max_primes_to_try=6)
    print(f"[1248] n=308 Galois done ({fresh_308['cert']['certified_sd']}); checking angular + isolation + geom...", flush=True)
    fresh_ang_match_308 = all(
        factor_degrees_mod_p(a308_asc, r["prime"])["factor_degrees"] == r["factor_degrees"]
        for r in fresh_308["records"][:2]
    )
    lo308, hi308, den308 = _parse_decimal_cell(
        iv_b["308"]["lower_endpoint"], int(iv_b["308"]["decimal_places"])
    )
    iso_308 = certify_root_isolation_arb(p308_asc, lo308, hi308, den308)
    geom_308 = verify_packing_json(base_b / "n308-earlier" / "packing308.json")
    pose_308 = compare_pose_to_house_yaml(
        308,
        float(geom_308["side_mid"]),
        geom_308["centers_mid"],
        geom_308["dirs_mid"],
        centered=True,
        witness_yaml_path=repo_root / "packing" / "witnesses" / "known-best" / "n-308.yaml",
    )
    lo308_p40 = Fraction(iv_b["308"]["lower_endpoint"][:42])
    out["cases"]["308"] = {
        "claimed": {k: v for k, v in iv_b["308"].items() if k != "lower_endpoint"}
        | {"lower_endpoint_prefix": iv_b["308"]["lower_endpoint"][:50]},
        "stats_side": poly_content_and_stats(p308_asc),
        "stats_angular": poly_content_and_stats(a308_asc),
        "author_primes_match_both_side_and_angular": auth_match_308,
        "author_sd_cert": certify_galois_sd(11576, auth_recs_308_side),
        "fresh_sd_cert": fresh_308["cert"],
        "fresh_records": fresh_308["records"],
        "fresh_angular_matches_side": fresh_ang_match_308,
        "root_isolation": iso_308,
        "gap_below_T354_house": _exact_gap_str(
            house_308,
            int(iv_b["308"]["lower_endpoint"][:42].replace(".", "")),
            int(iv_b["308"]["lower_endpoint"][:42].replace(".", "")) + 1,
            10**39,
        ),
        "cross_issue_vs_1243": {
            "bound_1243": str(bound_1243_308),
            "exceeds_1243_by": float(lo308_p40 - bound_1243_308),
            "note": "Matches T-354 (#1135) arrangement, NOT #1243's newer smaller packing",
        },
        "geometry": {k: v for k, v in geom_308.items() if k not in {"centers_mid", "dirs_mid"}},
        "pose_vs_house_T354": pose_308,
    }

    # --- n = 71 (deg 13,708, centered at T - 6) ---
    print("[1248] Verifying n=71 (deg 13,708, shifted T-6)...", flush=True)
    p71_asc = decode_bin_poly_ascending(base_a / "n71" / "centered71.bin")
    grp71 = json.loads((base_a / "n71" / "group.json").read_text())
    auth_p_71 = [int(pr) for pr, _ in grp71]
    auth_recs_71 = [factor_degrees_mod_p(p71_asc, pr) for pr in auth_p_71]
    auth_match_71 = all(
        r["ok"] and r["factor_degrees"] == sorted(ds)
        for r, (_, ds) in zip(auth_recs_71, grp71, strict=True)
    )
    fresh_71 = find_fresh_sd_witnesses(p71_asc, set(auth_p_71), 100003, max_primes_to_try=6)
    print(f"[1248] n=71 Galois done ({fresh_71['cert']['certified_sd']}); checking isolation + geom...", flush=True)
    lo71, hi71, den71 = _parse_decimal_cell(
        iv_a["71"]["lower_endpoint"], int(iv_a["71"]["decimal_places"])
    )
    iso_71 = certify_root_isolation_arb(p71_asc, lo71, hi71, den71, shift=6)
    geom_71 = verify_n71_system(base_a / "n71" / "system.json")
    pose_71 = compare_pose_to_house_yaml(
        71,
        float(geom_71["side_mid"]),
        geom_71["centers_mid"],
        geom_71["dirs_mid"],
        centered=False,
        witness_yaml_path=repo_root / "packing" / "witnesses" / "known-best" / "n-071.yaml",
    )
    out["cases"]["71"] = {
        "claimed": {k: v for k, v in iv_a["71"].items() if k != "lower_endpoint"}
        | {"lower_endpoint_prefix": iv_a["71"]["lower_endpoint"][:50]},
        "stats_centered_T_minus_6": poly_content_and_stats(p71_asc),
        "leading_coeff_exact_check": (
            p71_asc[-1] == (2**748) * (3**5) * (5**26) * (7**4) * 11 * 17 * (31**4) * (41**4)
        ),
        "author_primes_match": auth_match_71,
        "author_sd_cert": certify_galois_sd(13708, auth_recs_71),
        "fresh_sd_cert": fresh_71["cert"],
        "fresh_records": fresh_71["records"],
        "root_isolation": iso_71,
        "geometry": {k: v for k, v in geom_71.items() if k not in {"centers_mid", "dirs_mid"}},
        "pose_vs_house_n071": pose_71,
    }

    # --- n = 304 (deg 26,910, compact formula + mod-469762049 side poly) ---
    print("[1248] Verifying n=304 (deg 26,910)...", flush=True)
    mod_304 = verify_n304_mod_and_eval(base_a / "n304")
    geom_304 = verify_packing_json(base_a / "n304" / "algebraic" / "n304.json")
    pose_304 = compare_pose_to_house_yaml(
        304,
        float(geom_304["side_mid"]),
        geom_304["centers_mid"],
        geom_304["dirs_mid"],
        centered=False,
        witness_yaml_path=repo_root / "packing" / "witnesses" / "known-best" / "n-304.yaml",
    )
    out["cases"]["304"] = {
        "claimed": {k: v for k, v in iv_a["304"].items() if k != "lower_endpoint"}
        | {"lower_endpoint_prefix": iv_a["304"]["lower_endpoint"][:50]},
        "mod_469762049_and_bridge": mod_304,
        "geometry": {k: v for k, v in geom_304.items() if k not in {"centers_mid", "dirs_mid"}},
        "pose_vs_house_T273": pose_304,
    }

    out["elapsed_s"] = round(time.perf_counter() - t0, 3)
    return out


def run_single_case(case_id: str, unpacked: pathlib.Path, repo_root: pathlib.Path) -> dict[str, Any]:
    """Run one case ('292','206','240','273','308','71','304') independently."""
    t0 = time.perf_counter()
    b1247 = unpacked / "Squaremath-Polynomials-206-240-292" / "Squaremath-Polynomials-206-240-292"
    b1248a = unpacked / "Squaremath-Polynomials-71-273-304" / "Squaremath-Polynomials-71-273-304"
    b1248b = unpacked / "Squaremath-Polynomials-308" / "Squaremath-Polynomials-308"

    if case_id == "292":
        iv_all = json.loads((b1247 / "intervals.json").read_text())
        p292_j = json.loads((b1247 / "n206-292" / "polynomial292.json").read_text())
        p292_asc = list(reversed([int(c) for c in p292_j["coefficients_descending"]]))
        lo, hi = [int(v) for v in p292_j["interval_numerators"]]
        den = int(p292_j["interval_denominator"])
        auth_p = [int(pr) for pr, _ in p292_j["factor_degrees"]]
        auth_recs = [factor_degrees_mod_p(p292_asc, pr) for pr in auth_p]
        auth_match = all(
            r["ok"] and r["factor_degrees"] == sorted(ds)
            for r, (_, ds) in zip(auth_recs, p292_j["factor_degrees"], strict=True)
        )
        fresh = find_fresh_sd_witnesses(p292_asc, set(auth_p), 2003)
        iso = certify_root_isolation_arb(p292_asc, lo, hi, den)
        roots = count_real_roots_flint_exact(p292_asc, lo, hi, den)
        geom = verify_packing_json(b1247 / "n206-292" / "packing292.json")
        return {
            "n": 292,
            "issue": 1247,
            "claimed": iv_all["292"],
            "stats": poly_content_and_stats(p292_asc),
            "author_primes_match": auth_match,
            "author_sd_cert": certify_galois_sd(59, auth_recs),
            "fresh_sd_cert": fresh["cert"],
            "fresh_records": fresh["records"],
            "root_isolation": iso,
            "global_real_roots": roots,
            "gap_below_1243_bound": _exact_gap_str(Fraction("17.589053943332"), lo, hi, den),
            "geometry": {k: v for k, v in geom.items() if k not in {"centers_mid", "dirs_mid"}},
            "elapsed_s": round(time.perf_counter() - t0, 3),
        }

    if case_id == "206":
        iv_all = json.loads((b1247 / "intervals.json").read_text())
        p206_j = json.loads((b1247 / "n206-292" / "polynomial206.json").read_text())
        p206_asc = list(reversed([int(c) for c in p206_j["coefficients_descending"]]))
        lo, hi = [int(v) for v in p206_j["interval_numerators"]]
        den = int(p206_j["interval_denominator"])
        auth_p = [int(pr) for pr, _ in p206_j["factor_degrees"]]
        auth_recs = [factor_degrees_mod_p(p206_asc, pr) for pr in auth_p]
        auth_match = all(
            r["ok"] and r["factor_degrees"] == sorted(ds)
            for r, (_, ds) in zip(auth_recs, p206_j["factor_degrees"], strict=True)
        )
        fresh = find_fresh_sd_witnesses(p206_asc, set(auth_p), 2003)
        iso = certify_root_isolation_arb(p206_asc, lo, hi, den)
        roots = count_real_roots_flint_exact(p206_asc, lo, hi, den)
        geom = verify_packing_json(b1247 / "n206-292" / "packing206.json")
        return {
            "n": 206,
            "issue": 1247,
            "claimed": iv_all["206"],
            "stats": poly_content_and_stats(p206_asc),
            "author_primes_match": auth_match,
            "author_sd_cert": certify_galois_sd(508, auth_recs),
            "fresh_sd_cert": fresh["cert"],
            "fresh_records": fresh["records"],
            "root_isolation": iso,
            "global_real_roots": roots,
            "gap_below_1243_bound": _exact_gap_str(Fraction("14.860133426996"), lo, hi, den),
            "geometry": {k: v for k, v in geom.items() if k not in {"centers_mid", "dirs_mid"}},
            "elapsed_s": round(time.perf_counter() - t0, 3),
        }

    if case_id == "240":
        iv_all = json.loads((b1247 / "intervals.json").read_text())
        house_240 = Fraction(3991148396884170024037178446587, 250000000000000000000000000000)
        p240_j = json.loads((b1247 / "n240" / "polynomial240.json").read_text())
        ang240_j = json.loads((b1247 / "n240" / "angular240.json").read_text())
        p240_asc = list(reversed([int(c) for c in p240_j["coefficients_descending"]]))
        ang240_asc = [int(c) for c in ang240_j["coefficients_ascending"]]
        lo, hi = [int(v) for v in p240_j["interval_numerators"]]
        den = int(p240_j["interval_denominator"])
        auth_p = [int(pr) for pr, _ in ang240_j["factor_degrees"]]
        auth_s = [factor_degrees_mod_p(p240_asc, pr) for pr in auth_p]
        auth_a = [factor_degrees_mod_p(ang240_asc, pr) for pr in auth_p]
        auth_match = all(
            rs["ok"] and ra["ok"] and rs["factor_degrees"] == sorted(ds) and ra["factor_degrees"] == sorted(ds)
            for rs, ra, (_, ds) in zip(auth_s, auth_a, ang240_j["factor_degrees"], strict=True)
        )
        fresh = find_fresh_sd_witnesses(p240_asc, set(auth_p), 2003)
        fresh_ang = all(
            factor_degrees_mod_p(ang240_asc, r["prime"])["factor_degrees"] == r["factor_degrees"]
            for r in fresh["records"]
        )
        iso = certify_root_isolation_arb(p240_asc, lo, hi, den)
        roots = count_real_roots_bernstein_rigorous(p240_asc, lo, hi, den)
        bridge = verify_n240_side_bridge(ang240_asc, p240_asc)
        geom = verify_packing_json(b1247 / "n240" / "packing240.json")
        pose = compare_pose_to_house_yaml(
            240,
            float(geom["side_mid"]),
            geom["centers_mid"],
            geom["dirs_mid"],
            centered=True,
            witness_yaml_path=repo_root / "packing" / "witnesses" / "known-best" / "n-240.yaml",
        )
        return {
            "n": 240,
            "issue": 1247,
            "claimed": iv_all["240"],
            "stats_side": poly_content_and_stats(p240_asc),
            "stats_angular": poly_content_and_stats(ang240_asc),
            "author_primes_match_both_side_and_angular": auth_match,
            "author_sd_cert": certify_galois_sd(1566, auth_s),
            "fresh_sd_cert": fresh["cert"],
            "fresh_records": fresh["records"],
            "fresh_angular_matches_side": fresh_ang,
            "root_isolation": iso,
            "global_real_roots": roots,
            "exact_z_s_side_bridge": bridge,
            "gap_below_T350_house": _exact_gap_str(house_240, lo, hi, den),
            "geometry": {k: v for k, v in geom.items() if k not in {"centers_mid", "dirs_mid"}},
            "pose_vs_house_T350": pose,
            "elapsed_s": round(time.perf_counter() - t0, 3),
        }

    if case_id == "273":
        iv_a = json.loads((b1248a / "intervals.json").read_text())
        house_273 = Fraction(679124774537204479195882034159, 40000000000000000000000000000)
        p_asc = decode_bin_poly_ascending(b1248a / "n273" / "polynomial273.bin")
        a_asc = decode_bin_poly_ascending(b1248a / "n273" / "angular273.bin")
        grp = json.loads((b1248a / "n273" / "group.json").read_text())
        auth_p = [int(pr) for pr, _ in grp]
        auth_s = [factor_degrees_mod_p(p_asc, pr) for pr in auth_p]
        auth_a = [factor_degrees_mod_p(a_asc, pr) for pr in auth_p]
        auth_match = all(
            rs["ok"] and ra["ok"] and rs["factor_degrees"] == sorted(ds) and ra["factor_degrees"] == sorted(ds)
            for rs, ra, (_, ds) in zip(auth_s, auth_a, grp, strict=True)
        )
        fresh = find_fresh_sd_witnesses(p_asc, set(auth_p), 100003, max_primes_to_try=6)
        fresh_ang = all(
            factor_degrees_mod_p(a_asc, r["prime"])["factor_degrees"] == r["factor_degrees"]
            for r in fresh["records"][:2]
        )
        lo, hi, den = _parse_decimal_cell(iv_a["273"]["lower_endpoint"], int(iv_a["273"]["decimal_places"]))
        iso = certify_root_isolation_arb(p_asc, lo, hi, den)
        geom = verify_packing_json(b1248a / "n273" / "packing273.json")
        pose = compare_pose_to_house_yaml(
            273,
            float(geom["side_mid"]),
            geom["centers_mid"],
            geom["dirs_mid"],
            centered=True,
            witness_yaml_path=repo_root / "packing" / "witnesses" / "known-best" / "n-273.yaml",
        )
        return {
            "n": 273,
            "issue": 1248,
            "claimed": {k: v for k, v in iv_a["273"].items() if k != "lower_endpoint"}
            | {"lower_endpoint_prefix": iv_a["273"]["lower_endpoint"][:50]},
            "stats_side": poly_content_and_stats(p_asc),
            "stats_angular": poly_content_and_stats(a_asc),
            "author_primes_match_both_side_and_angular": auth_match,
            "author_sd_cert": certify_galois_sd(8544, auth_s),
            "fresh_sd_cert": fresh["cert"],
            "fresh_records": fresh["records"],
            "fresh_angular_matches_side": fresh_ang,
            "root_isolation": iso,
            "gap_below_T353_house": _exact_gap_str(
                house_273,
                int(iv_a["273"]["lower_endpoint"][:42].replace(".", "")),
                int(iv_a["273"]["lower_endpoint"][:42].replace(".", "")) + 1,
                10**39,
            ),
            "geometry": {k: v for k, v in geom.items() if k not in {"centers_mid", "dirs_mid"}},
            "pose_vs_house_T353": pose,
            "elapsed_s": round(time.perf_counter() - t0, 3),
        }

    if case_id == "308":
        iv_b = json.loads((b1248b / "intervals.json").read_text())
        house_308 = Fraction(17995554047368946461081105844977, 10**30)
        bound_1243 = Fraction("17.993415893337")
        p_asc = decode_bin_poly_ascending(b1248b / "n308-earlier" / "polynomial308.bin")
        a_asc = decode_bin_poly_ascending(b1248b / "n308-earlier" / "angular308.bin")
        grp = json.loads((b1248b / "n308-earlier" / "group.json").read_text())
        auth_p = [int(pr) for pr, _ in grp]
        auth_s = [factor_degrees_mod_p(p_asc, pr) for pr in auth_p]
        auth_a = [factor_degrees_mod_p(a_asc, pr) for pr in auth_p]
        auth_match = all(
            rs["ok"] and ra["ok"] and rs["factor_degrees"] == sorted(ds) and ra["factor_degrees"] == sorted(ds)
            for rs, ra, (_, ds) in zip(auth_s, auth_a, grp, strict=True)
        )
        fresh = find_fresh_sd_witnesses(p_asc, set(auth_p), 100003, max_primes_to_try=6)
        fresh_ang = all(
            factor_degrees_mod_p(a_asc, r["prime"])["factor_degrees"] == r["factor_degrees"]
            for r in fresh["records"][:2]
        )
        lo, hi, den = _parse_decimal_cell(iv_b["308"]["lower_endpoint"], int(iv_b["308"]["decimal_places"]))
        iso = certify_root_isolation_arb(p_asc, lo, hi, den)
        geom = verify_packing_json(b1248b / "n308-earlier" / "packing308.json")
        pose = compare_pose_to_house_yaml(
            308,
            float(geom["side_mid"]),
            geom["centers_mid"],
            geom["dirs_mid"],
            centered=True,
            witness_yaml_path=repo_root / "packing" / "witnesses" / "known-best" / "n-308.yaml",
        )
        lo_p40 = Fraction(iv_b["308"]["lower_endpoint"][:42])
        return {
            "n": 308,
            "issue": 1248,
            "claimed": {k: v for k, v in iv_b["308"].items() if k != "lower_endpoint"}
            | {"lower_endpoint_prefix": iv_b["308"]["lower_endpoint"][:50]},
            "stats_side": poly_content_and_stats(p_asc),
            "stats_angular": poly_content_and_stats(a_asc),
            "author_primes_match_both_side_and_angular": auth_match,
            "author_sd_cert": certify_galois_sd(11576, auth_s),
            "fresh_sd_cert": fresh["cert"],
            "fresh_records": fresh["records"],
            "fresh_angular_matches_side": fresh_ang,
            "root_isolation": iso,
            "gap_below_T354_house": _exact_gap_str(
                house_308,
                int(iv_b["308"]["lower_endpoint"][:42].replace(".", "")),
                int(iv_b["308"]["lower_endpoint"][:42].replace(".", "")) + 1,
                10**39,
            ),
            "cross_issue_vs_1243": {
                "bound_1243": str(bound_1243),
                "exceeds_1243_by": float(lo_p40 - bound_1243),
                "note": "Matches T-354 (#1135) arrangement, NOT #1243's newer smaller packing",
            },
            "geometry": {k: v for k, v in geom.items() if k not in {"centers_mid", "dirs_mid"}},
            "pose_vs_house_T354": pose,
            "elapsed_s": round(time.perf_counter() - t0, 3),
        }

    if case_id == "71":
        iv_a = json.loads((b1248a / "intervals.json").read_text())
        p_asc = decode_bin_poly_ascending(b1248a / "n71" / "centered71.bin")
        grp = json.loads((b1248a / "n71" / "group.json").read_text())
        auth_p = [int(pr) for pr, _ in grp]
        auth_recs = [factor_degrees_mod_p(p_asc, pr) for pr in auth_p]
        auth_match = all(
            r["ok"] and r["factor_degrees"] == sorted(ds)
            for r, (_, ds) in zip(auth_recs, grp, strict=True)
        )
        fresh = find_fresh_sd_witnesses(p_asc, set(auth_p), 100003, max_primes_to_try=6)
        lo, hi, den = _parse_decimal_cell(iv_a["71"]["lower_endpoint"], int(iv_a["71"]["decimal_places"]))
        iso = certify_root_isolation_arb(p_asc, lo, hi, den, shift=6)
        geom = verify_n71_system(b1248a / "n71" / "system.json")
        pose = compare_pose_to_house_yaml(
            71,
            float(geom["side_mid"]),
            geom["centers_mid"],
            geom["dirs_mid"],
            centered=False,
            witness_yaml_path=repo_root / "packing" / "witnesses" / "known-best" / "n-071.yaml",
        )
        return {
            "n": 71,
            "issue": 1248,
            "claimed": {k: v for k, v in iv_a["71"].items() if k != "lower_endpoint"}
            | {"lower_endpoint_prefix": iv_a["71"]["lower_endpoint"][:50]},
            "stats_centered_T_minus_6": poly_content_and_stats(p_asc),
            "leading_coeff_exact_check": (
                p_asc[-1] == (2**748) * (3**5) * (5**26) * (7**4) * 11 * 17 * (31**4) * (41**4)
            ),
            "author_primes_match": auth_match,
            "author_sd_cert": certify_galois_sd(13708, auth_recs),
            "fresh_sd_cert": fresh["cert"],
            "fresh_records": fresh["records"],
            "root_isolation": iso,
            "geometry": {k: v for k, v in geom.items() if k not in {"centers_mid", "dirs_mid"}},
            "pose_vs_house_n071": pose,
            "elapsed_s": round(time.perf_counter() - t0, 3),
        }

    if case_id == "304":
        iv_a = json.loads((b1248a / "intervals.json").read_text())
        mod_304 = verify_n304_mod_and_eval(b1248a / "n304")
        geom = verify_packing_json(b1248a / "n304" / "algebraic" / "n304.json")
        pose = compare_pose_to_house_yaml(
            304,
            float(geom["side_mid"]),
            geom["centers_mid"],
            geom["dirs_mid"],
            centered=False,
            witness_yaml_path=repo_root / "packing" / "witnesses" / "known-best" / "n-304.yaml",
        )
        return {
            "n": 304,
            "issue": 1248,
            "claimed": {k: v for k, v in iv_a["304"].items() if k != "lower_endpoint"}
            | {"lower_endpoint_prefix": iv_a["304"]["lower_endpoint"][:50]},
            "mod_469762049_and_bridge": mod_304,
            "geometry": {k: v for k, v in geom.items() if k not in {"centers_mid", "dirs_mid"}},
            "pose_vs_house_T273": pose,
            "elapsed_s": round(time.perf_counter() - t0, 3),
        }

    raise ValueError(f"Unknown case_id: {case_id}")


def main() -> None:
    unpacked = pathlib.Path("/Volumes/spud-ext3/tmp/review-1247-1248/unpacked")
    repo_root = pathlib.Path(__file__).resolve().parents[5]
    out_dir = pathlib.Path(__file__).resolve().parents[1] / "out"
    out_dir.mkdir(parents=True, exist_ok=True)

    which = sys.argv[1:] if len(sys.argv) > 1 else ["1247", "1248", "controls"]
    for item in which:
        if item == "1247":
            r1247 = run_issue_1247(unpacked, repo_root)
            (out_dir / "receipt-1247.json").write_text(json.dumps(r1247, indent=2) + "\n")
            print(f"[1247] Done in {r1247['elapsed_s']}s", flush=True)
        elif item == "1248":
            r1248 = run_issue_1248(unpacked, repo_root)
            (out_dir / "receipt-1248.json").write_text(json.dumps(r1248, indent=2) + "\n")
            print(f"[1248] Done in {r1248['elapsed_s']}s", flush=True)
        elif item == "controls":
            rctl = run_all_controls(unpacked)
            (out_dir / "receipt-controls.json").write_text(json.dumps(rctl, indent=2) + "\n")
            print(
                f"[controls] {rctl['passed_count']}/{rctl['total_count']} passed in {rctl['elapsed_s']}s",
                flush=True,
            )
        else:
            rc = run_single_case(item, unpacked, repo_root)
            (out_dir / f"receipt-n{item}.json").write_text(json.dumps(rc, indent=2) + "\n")
            print(f"[n={item}] Done in {rc['elapsed_s']}s", flush=True)


if __name__ == "__main__":
    main()
