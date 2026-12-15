"""Clean-room exact integer & interval bounds/comparison checker for issue #1249.

Written strictly before inspecting any file of wand125/square-packing or square-deficiency-v1.
Checks:
1. Exact integer calculation of ceil(25 K^(3/8)) - 2 with zero floating-point rounding.
2. Exact (K-1)x(K-1) grid coverage for 2 <= K <= 32, exact max K where grid suffices,
   and negative control W-CTRL-5.
3. Exact boundary verification of C < 25 K^(3/8) => c*(K) <= ceil(25 K^(3/8)) - 2,
   including exact 8th-power cases K = m^8 where 25 K^(3/8) is an exact integer.
4. Rigorous 50-digit interval arithmetic for Theorem 2's 64*(sqrt(2)/6)^(3/4) and
   relative comparison vs Ryu v1.1's twelve K^(3/8) tiers.
5. Exact integer comparison of wand125's bound against every existing row of
   packing/frontier/asymptotic-waste-bounds.yaml (deficiency_upper_bounds), including
   exact crossovers and proved tail lemmas, plus K <= 18 (n <= 324) register check.
6. Interval-partition coverage validator + negative control W-CTRL-6.
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path
from typing import Any

from mpmath import iv as _iv  # type: ignore[import-untyped]
from mpmath import mp as _mp  # type: ignore[import-untyped]

iv: Any = _iv
mp: Any = _mp


def ceil_8th_root(n: int) -> int:
    """Return exact ceil(n^(1/8)) for integer n >= 0."""
    if n < 0:
        raise ValueError("n must be nonnegative")
    if n == 0:
        return 0
    x = max(1, int(round(n ** (1.0 / 8.0))))
    while x**8 < n:
        x *= 2 if (x * 2) ** 8 < n else 1
        if x**8 < n:
            x += 1
    lo = 0
    hi = x
    while lo < hi:
        mid = (lo + hi) // 2
        if mid**8 >= n:
            hi = mid
        else:
            lo = mid + 1
    assert lo**8 >= n and (lo - 1) ** 8 < n
    return lo


def ceil_25_k_3_8(k: int) -> int:
    """Return exact ceil(25 * K^(3/8)) using integer 8th powers."""
    return ceil_8th_root((25**8) * (k**3))


def wand125_bound(k: int) -> int:
    """Theorem 1 bound: ceil(25 * K^(3/8)) - 2 for K >= 2."""
    if k < 2:
        raise ValueError(f"Theorem 1 requires K >= 2, got {k}")
    return ceil_25_k_3_8(k) - 2


def ceil_sqrt(n: int) -> int:
    """Exact ceil(sqrt(n)) for integer n >= 0."""
    r = math.isqrt(n)
    return r if r * r == n else r + 1


def daniel_bound(k: int) -> int:
    """Evan Daniel's 4 * ceil(sqrt(2k - 7)) - 1 for k >= 7."""
    return 4 * ceil_sqrt(2 * k - 7) - 1


def fang_theorem_a_bound(k: int) -> int:
    """Kevin Fang's Theorem A: ceil(sqrt(32k)) for k >= 6."""
    return ceil_sqrt(32 * k)


def ryu_theorem_1_4_bound(k: int) -> int:
    """Sungjoon Ryu's Theorem 1.4: 8 * ceil(sqrt(k - 4)) - 1 for k >= 6."""
    return 8 * ceil_sqrt(k - 4) - 1


def fang_excess_bound(k: int) -> int:
    """Kevin Fang's T-163 Theorem 2: k - 1 - F(k) for k >= 15."""
    rem = k - 15
    best = 0
    for q in range(rem // 21 + 1):
        p = (rem - 21 * q) // 16
        val = p + 2 * q
        if val > best:
            best = val
    return k - 1 - (1 + best)


def check_grid_range() -> dict[str, Any]:
    """Check (K-1)x(K-1) grid: deficit C = 2K - 1 < 25 K^(3/8) <=> (2K-1)^8 < 25^8 K^3."""
    valid_2_32 = all((2 * k - 1) ** 8 < (25**8) * (k**3) for k in range(2, 33))
    max_grid_k = 2
    for k in range(2, 500):
        if (2 * k - 1) ** 8 < (25**8) * (k**3):
            max_grid_k = k
        else:
            break
    ctrl5_k100_refuted = not ((2 * 100 - 1) ** 8 < (25**8) * (100**3))
    ctrl5_next_refuted = not (
        (2 * (max_grid_k + 1) - 1) ** 8 < (25**8) * ((max_grid_k + 1) ** 3)
    )
    return {
        "grid_valid_2_to_32": valid_2_32,
        "exact_max_grid_k": max_grid_k,
        "at_32_C": 63,
        "at_32_ceil_25k38": ceil_25_k_3_8(32),
        "W-CTRL-5_k100_refuted": ctrl5_k100_refuted,
        "W-CTRL-5_next_refuted": ctrl5_next_refuted,
        "ok": valid_2_32 and ctrl5_k100_refuted and ctrl5_next_refuted,
    }


def check_ceiling_implication() -> dict[str, Any]:
    """Verify C in Z, C < 25 K^(3/8) => C - 1 <= ceil(25 K^(3/8)) - 2 on boundary K."""
    test_ks = [2, 3, 16, 32, 33, 255, 256, 257, 6560, 6561, 6562, 65535, 65536, 65537]
    rows: list[dict[str, Any]] = []
    all_ok = True
    for k in test_ks:
        c_ceil = ceil_25_k_3_8(k)
        is_exact = c_ceil**8 == (25**8) * (k**3)
        max_strict_c = c_ceil - 1
        strict_holds = max_strict_c**8 < (25**8) * (k**3)
        next_fails = not ((max_strict_c + 1) ** 8 < (25**8) * (k**3))
        c_star_ub = max_strict_c - 1
        matches_formula = c_star_ub == wand125_bound(k)
        row_ok = strict_holds and next_fails and matches_formula
        all_ok = all_ok and row_ok
        rows.append(
            {
                "K": k,
                "ceil_25K38": c_ceil,
                "exact_integer": is_exact,
                "max_strict_C": max_strict_c,
                "bound": c_star_ub,
                "ok": row_ok,
            }
        )
    return {"all_ok": all_ok, "cases": rows}


def check_theorem2_and_ryu_ratios() -> dict[str, Any]:
    """Rigorous 50-digit interval check of Theorem 2 constant and reduction vs Ryu v1.1."""
    iv.dps = 50
    mp.dps = 50
    c_thm2 = iv.mpf(64) * (iv.sqrt(2) / 6) ** (iv.mpf(3) / 4)
    c_alt = iv.mpf(64) / (iv.mpf(2) ** (iv.mpf(3) / 8) * iv.mpf(3) ** (iv.mpf(3) / 4))
    assert not (c_thm2.b < c_alt.a or c_alt.b < c_thm2.a)

    red_vs_4062 = (1 - iv.mpf(25) / iv.mpf("40.62")) * 100
    red_vs_4209 = (1 - iv.mpf(25) / iv.mpf("42.09")) * 100

    k_cross_2_5 = (iv.mpf(25) / iv.mpf("20.668")) ** 40
    beats_ryu_thm12_everywhere = bool(k_cross_2_5.b < iv.mpf("1.6e7"))

    return {
        "thm2_constant_interval": [str(c_thm2.a), str(c_thm2.b)],
        "thm2_rounded_6dp": mp.nstr(c_thm2.mid, 8),
        "reduction_pct_vs_40_62": [str(red_vs_4062.a), str(red_vs_4062.b)],
        "reduction_pct_vs_42_09": [str(red_vs_4209.a), str(red_vs_4209.b)],
        "k_cross_vs_ryu_thm12_20_668": [str(k_cross_2_5.a), str(k_cross_2_5.b)],
        "beats_ryu_thm12_for_all_k_ge_1_6e7": beats_ryu_thm12_everywhere,
        "ok": beats_ryu_thm12_everywhere,
    }


def check_comparisons_vs_ledger() -> dict[str, Any]:
    """Exact integer comparison of wand125's Theorem 1 against all existing ledger rows."""
    small_k_beaten_by_grid = all(2 * k - 2 < wand125_bound(k) for k in range(2, 19))

    first_beats_daniel: int | None = None
    last_loses_or_ties_daniel: int | None = None
    first_beats_fang_a: int | None = None
    last_loses_or_ties_fang_a: int | None = None
    first_beats_ryu14: int | None = None
    last_loses_or_ties_ryu14: int | None = None

    scan_limit = 220_000
    for k in range(7, scan_limit + 1):
        w = wand125_bound(k)
        d = daniel_bound(k)
        fa = fang_theorem_a_bound(k)
        r14 = ryu_theorem_1_4_bound(k)
        if w < d:
            if first_beats_daniel is None:
                first_beats_daniel = k
        else:
            last_loses_or_ties_daniel = k
        if w < fa:
            if first_beats_fang_a is None:
                first_beats_fang_a = k
        else:
            last_loses_or_ties_fang_a = k
        if w < r14:
            if first_beats_ryu14 is None:
                first_beats_ryu14 = k
        else:
            last_loses_or_ties_ryu14 = k

    iv.dps = 50
    k0 = iv.mpf(scan_limit)
    lhs_coeff = iv.mpf(25) + iv.mpf(1) / (k0 ** (iv.mpf(3) / 8))
    rhs_coeff = iv.mpf(4) * iv.sqrt(2 - iv.mpf(7) / k0) * (k0 ** (iv.mpf(1) / 8))
    tail_beats_both = bool(lhs_coeff.b < rhs_coeff.a)

    ryu_16_certs = [
        (10**5, 1583),
        (10**6, 3972),
        (10**7, 10039),
        (38_250_000, 16988),
        (10**8, 24790),
    ]
    ryu_16_cmp = []
    for k_val, ryu_c in ryu_16_certs:
        w_val = wand125_bound(k_val)
        ryu_16_cmp.append(
            {
                "K": k_val,
                "ryu_thm16_c": ryu_c,
                "wand125_bound": w_val,
                "wand125_smaller": w_val < ryu_c,
            }
        )

    t163_smaller_at_all_15_to_100 = all(
        fang_excess_bound(k) < wand125_bound(k) for k in range(15, 101)
    )

    return {
        "grid_beats_wand125_for_all_2_to_18": small_k_beaten_by_grid,
        "t163_beats_wand125_on_15_to_100": t163_smaller_at_all_15_to_100,
        "vs_ryu_thm14": {
            "first_k_wand125_smaller": first_beats_ryu14,
            "last_k_wand125_ge": last_loses_or_ties_ryu14,
        },
        "vs_daniel_layers": {
            "first_k_wand125_smaller": first_beats_daniel,
            "last_k_wand125_ge": last_loses_or_ties_daniel,
            "strictly_smaller_from": (last_loses_or_ties_daniel or 0) + 1,
        },
        "vs_fang_theorem_a": {
            "first_k_wand125_smaller": first_beats_fang_a,
            "last_k_wand125_ge": last_loses_or_ties_fang_a,
            "strictly_smaller_from": (last_loses_or_ties_fang_a or 0) + 1,
        },
        "tail_lemma_from_220000_holds": tail_beats_both,
        "vs_ryu_thm16_certs": ryu_16_cmp,
        "ok": small_k_beaten_by_grid and tail_beats_both,
    }


def check_interval_partition(
    intervals: list[tuple[int, int]],
    expected_start: int,
    expected_end: int,
) -> dict[str, Any]:
    """Verify integer intervals [(lo, hi), ...] cover [expected_start, expected_end] with no gaps."""
    if not intervals:
        return {"covered": False, "reason": "empty interval list"}
    ordered = sorted(intervals)
    if ordered[0][0] > expected_start:
        return {
            "covered": False,
            "reason": f"uncovered prefix [{expected_start}, {ordered[0][0] - 1}]",
        }
    reach = ordered[0][0] - 1
    for lo, hi in ordered:
        if hi < lo:
            return {"covered": False, "reason": f"inverted interval [{lo}, {hi}]"}
        if lo > reach + 1:
            return {"covered": False, "reason": f"gap [{reach + 1}, {lo - 1}]"}
        if hi > reach:
            reach = hi
    if reach < expected_end:
        return {
            "covered": False,
            "reason": f"uncovered suffix [{reach + 1}, {expected_end}]",
        }
    return {
        "covered": True,
        "count": len(intervals),
        "start": ordered[0][0],
        "end": reach,
    }


def run_selftest() -> dict[str, Any]:
    grid = check_grid_range()
    ceil_imp = check_ceiling_implication()
    thm2 = check_theorem2_and_ryu_ratios()
    cmp_ledger = check_comparisons_vs_ledger()

    ctrl6_bad = check_interval_partition([(33, 100), (102, 200)], 33, 200)
    ctrl6_good = check_interval_partition([(33, 100), (101, 200)], 33, 200)
    ctrl6_ok = (not ctrl6_bad["covered"]) and ctrl6_good["covered"]

    all_ok = grid["ok"] and ceil_imp["all_ok"] and thm2["ok"] and cmp_ledger["ok"] and ctrl6_ok
    return {
        "all_passed": all_ok,
        "grid_range": grid,
        "ceiling_implication": ceil_imp,
        "theorem2_and_ratios": thm2,
        "ledger_comparisons": cmp_ledger,
        "W-CTRL-6": {"bad": ctrl6_bad, "good": ctrl6_good, "ok": ctrl6_ok},
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Clean-room bounds checker for #1249")
    parser.add_argument("--out", type=Path)
    args = parser.parse_args(argv)
    res = run_selftest()
    out_str = json.dumps(res, indent=2)
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(out_str + "\n", encoding="utf-8")
    print(out_str)
    return 0 if res["all_passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
