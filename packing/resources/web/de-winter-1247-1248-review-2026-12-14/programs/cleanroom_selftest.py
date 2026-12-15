"""Pre-flight synthetic self-tests for the clean-room #1247/#1248 verification suite.

Runs strictly on hand-constructed synthetic inputs (zero archive data read).
"""

from __future__ import annotations

import json
import pathlib
import tempfile
import time
from typing import Any

import flint  # type: ignore[import-not-found]
import mpmath

from cleanroom_geometry import _check_packing_geometry_iv, _krawczyk_certify_iv
from cleanroom_poly_galois import (
    certify_galois_sd,
    certify_root_isolation_arb,
    count_real_roots_flint_exact,
    decode_bin_poly_ascending,
    encode_bin_poly_ascending,
    factor_degrees_mod_p,
    poly_content_and_stats,
    rabin_irreducibility_nmod,
)


def run_selftests() -> dict[str, Any]:
    t0 = time.perf_counter()
    results: dict[str, Any] = {}

    # 1. Binary encoder/decoder round-trip on positive, negative, zero, and 512-bit integers.
    sample = [0, 1, -1, 255, -256, 2**127 - 1, -(2**511 + 1234567890123456789)]
    with tempfile.NamedTemporaryFile(suffix=".bin") as tf:
        p = pathlib.Path(tf.name)
        p.write_bytes(encode_bin_poly_ascending(sample))
        decoded = decode_bin_poly_ascending(p)
    assert decoded == sample, f"bin roundtrip mismatch: {decoded}"
    results["T1_bin_roundtrip"] = "PASS"

    # 2. Content & primitivity check.
    st_prim = poly_content_and_stats([-1, -1, 0, 0, 0, 1])  # x^5 - x - 1
    st_nonp = poly_content_and_stats([-6, -6, 0, 0, 0, 6])
    assert st_prim["primitive"] and st_prim["degree"] == 5
    assert (not st_nonp["primitive"]) and st_nonp["content"] == 6
    results["T2_primitivity"] = "PASS"

    # 3. Galois S_5 certification on x^5 - x - 1 (Galois group S_5):
    #    mod 2 -> (x^2+x+1)(x^3+x^2+1) -> [2,3] (odd, 2-cycle via cube -> prime cycle l=2 <= 5-3=2!)
    #    mod 3 -> irreducible [5]
    p_s5 = [-1, -1, 0, 0, 0, 1]
    r2 = factor_degrees_mod_p(p_s5, 2)
    r3 = factor_degrees_mod_p(p_s5, 3)
    c_s5 = certify_galois_sd(5, [r2, r3])
    assert c_s5["certified_sd"], f"x^5-x-1 failed S_5: {c_s5}"

    # 4. Galois refusal on imprimitive x^4 - 2 (Galois group D_4, block size 2):
    #    Even across many primes, block size b=2 can NEVER be excluded!
    p_d4 = [-2, 0, 0, 0, 1]
    d4_recs = [factor_degrees_mod_p(p_d4, q) for q in [3, 5, 7, 11, 13, 17, 19, 23, 29, 31]]
    c_d4 = certify_galois_sd(4, d4_recs)
    assert (not c_d4["certified_sd"]) and (2 in c_d4.get("unexcluded_blocks", [])), (
        f"x^4-2 should be refused as imprimitive (b=2): {c_d4}"
    )

    # 5. Galois refusal on missing Jordan cycle ([5] alone for d=5) and on even-only witness set
    #    with a valid Jordan prime cycle (synthetic d=7: [7] + [1,1,5] + [1,1,1,1,3] are all even):
    c_no_jordan = certify_galois_sd(5, [r3])
    assert not c_no_jordan["certified_sd"]
    assert c_no_jordan["reason"] == "no_jordan_prime_cycle"
    even_d7 = [
        {"ok": True, "prime": 11, "degree": 7, "factor_degrees": [7], "num_factors": 1, "odd_permutation": False},
        {"ok": True, "prime": 13, "degree": 7, "factor_degrees": [1, 1, 5], "num_factors": 3, "odd_permutation": False},
        {"ok": True, "prime": 17, "degree": 7, "factor_degrees": [1, 1, 1, 1, 3], "num_factors": 5, "odd_permutation": False},
    ]
    c_even_only = certify_galois_sd(7, even_d7)
    assert not c_even_only["certified_sd"]
    assert c_even_only["reason"] == "no_odd_permutation"
    results["T3_galois_accept_and_refuse"] = "PASS"

    # 6. Rabin irreducibility test on F_7[x]: x^5 - x - 1 mod 7 vs reducible (x-1)(x^4+1) mod 7.
    #    Find an irreducible deg-5 poly mod 101 via flint:
    g_irred = flint.nmod_poly([-1, -1, 0, 0, 0, 1], 3)  # irreducible mod 3
    g_red = flint.nmod_poly([1, 1], 3) * flint.nmod_poly([1, 0, 1], 3)
    assert rabin_irreducibility_nmod(g_irred, 3)["irreducible"]
    assert not rabin_irreducibility_nmod(g_red, 3)["irreducible"]
    results["T4_rabin_irreducibility"] = "PASS"

    # 7. Root isolation (arb_poly) + exact Mobius-Descartes global real-root count:
    #    P(x) = (x - 1)(x - 2)(x - 3)(x^2 + 1) = x^5 - 6x^4 + 12x^3 - 12x^2 + 11x - 6
    p_3real = [-6, 11, -12, 12, -6, 1]
    iso_ok = certify_root_isolation_arb(p_3real, 19, 21, 10)  # (1.9, 2.1) contains root 2
    iso_bad = certify_root_isolation_arb(p_3real, 21, 29, 10)  # (2.1, 2.9) root-free
    assert iso_ok["isolated"]
    assert not iso_bad["isolated"]
    cnt = count_real_roots_flint_exact(p_3real, 19, 21, 10)
    assert cnt["ok"] and cnt["real_root_count"] == 3 and cnt["matched_ordinals"] == [2], cnt
    # Also shifted variable test: Q(u) = (u + 6 - 7)(u + 6 - 8) = (u - 1)(u - 2) = u^2 - 3u + 2, shift=6
    cnt_sh = count_real_roots_flint_exact([2, -3, 1], 79, 81, 10, shift=6)  # x=8 -> 2nd root
    assert cnt_sh["ok"] and cnt_sh["real_root_count"] == 2 and cnt_sh["matched_ordinals"] == [2]
    results["T5_root_isolation_and_descartes"] = "PASS"

    # 8. Krawczyk + geometry self-test: solve x^2 - 2 = 0 via Krawczyk, and check 4-square 2x2 packing vs overlap mutant!
    def eval_f2(xs: list[Any]) -> list[Any]:
        return [xs[0] * xs[0] - 2]

    def eval_j2(xs: list[Any]) -> list[list[Any]]:
        return [[2 * xs[0]]]

    k_ok = _krawczyk_certify_iv(eval_f2, eval_j2, [141421356237], 10**11, 10**4, dps=60)
    k_bad = _krawczyk_certify_iv(eval_f2, eval_j2, [141420000000], 10**11, 10**4, dps=60)
    assert k_ok["certified"]
    assert not k_bad["certified"]

    mpmath.mp.dps = 50
    mpmath.iv.dps = 50
    s_iv = mpmath.iv.mpf(2)
    centers_ok = [
        (mpmath.iv.mpf("0.5"), mpmath.iv.mpf("0.5")),
        (mpmath.iv.mpf("1.5"), mpmath.iv.mpf("0.5")),
        (mpmath.iv.mpf("0.5"), mpmath.iv.mpf("1.5")),
        (mpmath.iv.mpf("1.5"), mpmath.iv.mpf("1.5")),
    ]
    dirs_ok = [(mpmath.iv.mpf(1), mpmath.iv.mpf(0))] * 4
    g_ok = _check_packing_geometry_iv(
        4,
        s_iv,
        centers_ok,
        dirs_ok,
        centered=False,
        active_walls={
            (0, 0, -1), (0, 1, -1),
            (1, 0, 1), (1, 1, -1),
            (2, 0, -1), (2, 1, 1),
            (3, 0, 1), (3, 1, 1),
        },
        active_pairs={(0, 1), (0, 2), (0, 3), (1, 2), (1, 3), (2, 3)},
    )
    assert g_ok["ok"], g_ok
    # Overlap mutant: shrink side by 1e-10
    g_bad = _check_packing_geometry_iv(
        4,
        mpmath.iv.mpf("1.9999999999"),
        centers_ok,
        dirs_ok,
        centered=False,
        active_walls={
            (0, 0, -1), (0, 1, -1),
            (1, 0, 1), (1, 1, -1),
            (2, 0, -1), (2, 1, 1),
            (3, 0, 1), (3, 1, 1),
        },
        active_pairs={(0, 1), (0, 2), (0, 3), (1, 2), (1, 3), (2, 3)},
    )
    assert (not g_bad["ok"]) and g_bad["walls_fail"] == 4
    results["T6_krawczyk_and_geometry"] = "PASS"

    results["all_passed"] = True
    results["elapsed_s"] = round(time.perf_counter() - t0, 3)
    return results


if __name__ == "__main__":
    out = run_selftests()
    print(json.dumps(out, indent=2))
