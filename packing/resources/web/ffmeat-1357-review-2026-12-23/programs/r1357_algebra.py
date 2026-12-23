#!/usr/bin/env python3
"""Control K1 of the stage 4 review of issue 1357: the algebra of the claimed side.

Decides, in exact rational arithmetic and with no floating point:

- the sextic q(t) = t^6 + 8t^5 - 13t^4 - 4t^3 + 3t^2 - 4t + 1 of the issue is irreducible
  over Q and has exactly one root in (27/100, 28/100);
- the closed form s = (7 + 6t - t^2)/(1 + 2t - t^2) at that root is a root of the minimal
  polynomial this repository's case record states for the n = 28 side, that polynomial
  is irreducible, and s is its only root in the record's display interval;
- s equals the closed form 2(t^4 + 3t^3 - 4t^2 - t + 3)/(1 - t^2)^2 that an earlier
  review on main used for the same packing;
- the decimal expansion of s, against the side the standing witness declares, the two
  displayed bounds of the case record, the exact rational form of the verified upper
  bound, and the digits the issue prints.

Usage: python3 -I r1357_algebra.py CASE_FILE WITNESS_FILE --json OUT
Standard library only. Written before the source was cloned.
"""

from __future__ import annotations

import argparse
from fractions import Fraction
import json
from pathlib import Path
import re
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))

from r1357_field import Field, count_real_roots, count_roots, poly, prove_irreducible  # noqa: E402

SEXTIC = [1, -4, 3, -4, -13, 8, 1]
ISSUE_DIGITS = "5.8244446166740592969586"
PRIMES = [p for p in range(2, 200) if all(p % d for d in range(2, p))]


def parse_polynomial(text: str) -> list[int]:
    """Coefficients, constant first, of a polynomial written like s^6-24s^5+...-1615=0."""
    body = text.replace(" ", "").removesuffix("=0")
    coeffs: dict[int, int] = {}
    for sign, num, var, exp in re.findall(r"([+-]?)(\d*)(s?)(?:\^(\d+))?", body):
        if not (num or var):
            continue
        degree = int(exp) if exp else (1 if var else 0)
        value = int(num) if num else 1
        coeffs[degree] = coeffs.get(degree, 0) + (-value if sign == "-" else value)
    return [coeffs.get(i, 0) for i in range(max(coeffs) + 1)]


def field() -> Field:
    proof = prove_irreducible(SEXTIC, PRIMES)
    return Field(SEXTIC, Fraction(27, 100), Fraction(28, 100), bool(proof["proved"]))


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("case_file", type=Path)
    parser.add_argument("witness_file", type=Path)
    parser.add_argument("--json", type=Path, required=True)
    args = parser.parse_args()

    case = args.case_file.read_text(encoding="utf-8")
    front = case.split("\n---", 1)[0]
    minimal = re.search(r"minimal_polynomial:\s*(\S+)", front)
    reported = re.search(r"reported_upper_bound:\n\s+value: '([^']+)'", front)
    verified = re.search(r"verified_upper_bound:\n\s+value: '([^']+)'\n\s+exact_form: (\d+)/(\d+)", front)
    side_text = re.search(r"\n  side: '([^']+)'", args.witness_file.read_text(encoding="utf-8"))
    if not (minimal and reported and verified and side_text):
        print("REFUSED: the case file or the witness does not have the expected fields")
        return 2
    record_poly = parse_polynomial(minimal.group(1))

    k = field()
    t = k.t
    s = (7 + 6 * t - t * t) / (1 + 2 * t - t * t)
    acc = k.const(0)
    for c in reversed(record_poly):
        acc = acc * s + c
    earlier = 2 * (t * t * t * t + 3 * t * t * t - 4 * t * t - t + 3) / ((1 - t * t) * (1 - t * t))
    digits = len(side_text.group(1).split(".")[1])
    expansion = s.decimal(max(digits, 70))
    low, high = s.enclose(80)
    verified_exact = Fraction(int(verified.group(2)), int(verified.group(3)))
    shown_low = Fraction(reported.group(1))
    shown_high = Fraction(verified.group(1))
    step = Fraction(1, 10 ** len(reported.group(1).split(".")[1]))
    record_irreducible = prove_irreducible(record_poly, PRIMES)
    checks = {
        "sextic_irreducible": bool(prove_irreducible(SEXTIC, PRIMES)["proved"]),
        "sextic_one_root_in_bracket": count_roots(poly(SEXTIC), Fraction(27, 100), Fraction(28, 100)) == 1,
        "denominator_nonzero": not (1 + 2 * t - t * t).is_zero(),
        "side_is_root_of_record_polynomial": acc.is_zero(),
        "record_polynomial_irreducible": bool(record_irreducible["proved"]),
        "record_polynomial_one_root_in_display_interval": count_roots(poly(record_poly), shown_low, shown_low + step) == 1,
        "side_in_display_interval": shown_low < low and high < shown_low + step,
        "equals_earlier_closed_form": earlier == s,
        "witness_side_is_truncation": expansion.startswith(side_text.group(1)),
        "issue_digits_are_truncation": expansion.startswith(ISSUE_DIGITS),
        "reported_display_is_truncation": expansion.startswith(reported.group(1)),
        "verified_display_is_ceiling": shown_high - step < low and high <= shown_high,
        "verified_exact_form_not_below": high <= verified_exact,
    }
    receipt = {
        "program": "r1357_algebra.py",
        "sextic": SEXTIC,
        "sextic_real_roots": count_real_roots(poly(SEXTIC)),
        "sextic_irreducibility_evidence": prove_irreducible(SEXTIC, PRIMES)["evidence"],
        "record_polynomial": record_poly,
        "record_polynomial_real_roots": count_real_roots(poly(record_poly)),
        "record_polynomial_irreducibility_evidence": record_irreducible["evidence"],
        "side_in_power_basis": [str(c) for c in s.rep],
        "side_truncated_70": s.decimal(70),
        "t_truncated_70": t.decimal(70),
        "witness_side": side_text.group(1),
        "verified_exact_form_minus_side_upper": f"{float(verified_exact - low):.6e}",
        "checks": checks,
        "verdict": "ACCEPTED" if all(checks.values()) else "REFUSED",
    }
    args.json.write_text(json.dumps(receipt, indent=1) + "\n", encoding="utf-8")
    for name, ok in checks.items():
        print(f"{'ok  ' if ok else 'FAIL'} {name}")
    print(f"s = {receipt['side_truncated_70']}...")
    print(receipt["verdict"])
    return 0 if receipt["verdict"] == "ACCEPTED" else 1


if __name__ == "__main__":
    raise SystemExit(main())
