"""Sub-bracket verification of derivative nonvanishing, house gaps, and negative controls.

Supplements verify_polys_galois_roots.py by resolving interval-Horner dependency blowup on
high-degree polynomials (deg 258-734 with up to 780-digit coefficients):
  1. Uses scalar Newton (mpmath.mp at dps=2400) to locate a sub-bracket [m - r_sub, m + r_sub]
     inside [center - radius, center + radius], then proves exact opposite signs of P at the
     sub-bracket endpoints in rigorous mpmath.iv.
  2. Proves P'(W) excludes zero on the sub-bracket, confirming root simplicity and refining
     the gap (standing_house_rational - algebraic_root) to >80 certified digits for all four
     cases (n = 83, 84, 86, 157).
  3. Runs all six predeclared polynomial/Galois negative controls with the constant-term
     mutation scaled appropriately to the ~318-digit coefficient height of n = 86.
"""

from __future__ import annotations

import importlib.util
import json
import sys
import time
from fractions import Fraction
from pathlib import Path
from typing import Any

import mpmath

IV: Any = mpmath.iv


def _load_vpr() -> Any:
    path = Path(__file__).resolve().parent / "verify_polys_galois_roots.py"
    spec = importlib.util.spec_from_file_location("verify_polys_galois_roots", path)
    if spec is None or spec.loader is None:
        msg = f"Cannot load {path}"
        raise RuntimeError(msg)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


vpr = _load_vpr()

OUT_PATH = Path(
    "/Volumes/spud-ext3/squares-intake-2026-12-06/staging/review-1128-1129/"
    "packing/resources/web/de-winter-1128-1129-review-2026-12-06/out/"
    "tight_roots_and_controls_receipt.json"
)


def eval_mp(cs: list[int], x: Any) -> Any:
    acc = mpmath.mpf(cs[-1])
    for k in range(len(cs) - 2, -1, -1):
        acc = acc * x + mpmath.mpf(cs[k])
    return acc


def eval_iv(cs: list[int], x: Any) -> Any:
    acc = IV.mpf(cs[-1])
    for k in range(len(cs) - 2, -1, -1):
        acc = acc * x + IV.mpf(cs[k])
    return acc


def tight_bracket_and_gap(
    label: str,
    coeffs: list[int],
    center_str: str,
    radius_str: str,
    house_exact_str: str,
) -> dict[str, Any]:
    t0 = time.perf_counter()
    mpmath.mp.dps = 2400
    IV.dps = 2400
    dp_coeffs = [i * coeffs[i] for i in range(1, len(coeffs))]

    ctr = Fraction(center_str)
    rad = Fraction(radius_str)
    lo_mp = mpmath.mpf((ctr - rad).numerator) / mpmath.mpf((ctr - rad).denominator)
    hi_mp = mpmath.mpf((ctr + rad).numerator) / mpmath.mpf((ctr + rad).denominator)

    # Scalar Newton refinement to ~1800 digits (used only to propose a sharp sub-bracket).
    pt = mpmath.mpf(center_str)
    for _ in range(8):
        pt = pt - eval_mp(coeffs, pt) / eval_mp(dp_coeffs, pt)

    sub_rad = mpmath.mpf("1e-1750")
    sub_lo = pt - sub_rad
    sub_hi = pt + sub_rad
    p_lo = eval_iv(coeffs, IV.mpf(sub_lo))
    p_hi = eval_iv(coeffs, IV.mpf(sub_hi))
    sign_change = bool((p_lo.a > 0 and p_hi.b < 0) or (p_lo.b < 0 and p_hi.a > 0))
    inside_claimed = bool(sub_lo > lo_mp and sub_hi < hi_mp)

    iv_root = IV.mpf([sub_lo, sub_hi])
    iv_dp = eval_iv(dp_coeffs, iv_root)
    dp_nonzero = bool((iv_dp.a > 0) or (iv_dp.b < 0))

    r_house = Fraction(house_exact_str)
    iv_house = IV.mpf(r_house.numerator) / IV.mpf(r_house.denominator)
    iv_gap = iv_house - iv_root

    return {
        "label": label,
        "sub_bracket_inside_claimed_interval": inside_claimed,
        "sub_bracket_endpoint_sign_change": sign_change,
        "derivative_excludes_zero_on_sub_bracket": dp_nonzero,
        "root_100_digits": mpmath.nstr(mpmath.mpf(iv_root.mid), 100),
        "root_interval_width": mpmath.nstr(mpmath.mpf(iv_root.delta), 10),
        "gap_house_minus_root": mpmath.nstr(mpmath.mpf(iv_gap.mid), 30),
        "gap_interval_width": mpmath.nstr(mpmath.mpf(iv_gap.delta), 10),
        "gap_strictly_positive": bool(iv_gap.a > 0),
        "elapsed_seconds": round(time.perf_counter() - t0, 3),
    }


def main() -> None:
    t_start = time.perf_counter()
    cases: dict[str, Any] = {}
    specs = [
        ("n83_side", "zip1128/n83/side-polynomial.json", 83),
        ("n84_side", "zip1128/n84_n86/84/side-polynomial.json", 84),
        ("n86_side", "zip1128/n84_n86/86/side-polynomial.json", 86),
        ("n157_side", "zip1129/side-polynomial.json", 157),
    ]
    p86_coeffs: list[int] = []
    p86_ctr = ""
    p86_rad = ""
    for label, rel, n in specs:
        d = json.loads((vpr.EXTRACT_ROOT / rel).read_text(encoding="utf-8"))
        coeffs = [int(c) for c in d["coefficients_ascending"]]
        if n == 86:
            p86_coeffs, p86_ctr, p86_rad = coeffs, d["center"], d["radius"]
        res = tight_bracket_and_gap(
            label, coeffs, d["center"], d["radius"], vpr.load_house_exact_side(n)
        )
        cases[label] = res
        sys.stdout.write(
            f"{label}: sign_change={res['sub_bracket_endpoint_sign_change']}, "
            f"dp_nonzero={res['derivative_excludes_zero_on_sub_bracket']}, "
            f"gap={res['gap_house_minus_root']} (pos={res['gap_strictly_positive']})\n"
        )
        sys.stdout.flush()

    controls = vpr.run_negative_controls(p86_coeffs, p86_ctr, p86_rad)
    sys.stdout.write(f"Negative controls: {controls}\n")
    receipt = {
        "schema": "clean-room-tight-roots-and-controls-v1",
        "elapsed_seconds": round(time.perf_counter() - t_start, 3),
        "cases": cases,
        "negative_controls": controls,
    }
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    sys.stdout.write(f"Wrote {OUT_PATH}\n")


if __name__ == "__main__":
    main()
