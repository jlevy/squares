"""Lane r1218: the source's side polynomial, read as data, for the maintained tool and an exact bracket.

usage: r1218_poly.py convert SIDE_POLYNOMIAL_JSON OUT_JSON
       r1218_poly.py bracket TOOL_JSON SIDE LO HI DIGITS OUT_JSON

Not part of the frozen checker, and nothing here bears on the bound. Written after
the checker and the controls had run, before any program, README, note or replay
log of the source was read.

``convert`` reads ``side-polynomial.json`` (a JSON list of 89 integers, leading
coefficient first, as the exact sign change just below the certificate's side shows)
and writes ``{"coeffs_ascending": [...]}``, the input of
``devtools.check_exact_side_minpoly``.

``bracket`` bisects, in exact integer arithmetic, an interval ``[LO, HI]`` that the
maintained tool's ``isolate`` has shown to hold exactly one root of the polynomial,
until the root is known to ``DIGITS`` significant digits of ``SIDE - root``. Every step
is an exact sign of ``p`` at a rational; the interval and the side are given as exact
decimals or ``p/q``.
"""

from __future__ import annotations

import json
import sys
from fractions import Fraction as Fr


def sign_at(coeffs_ascending: list[int], x: Fr) -> int:
    """The exact sign of p(x), from p(N/D) D^n with D > 0."""
    n = len(coeffs_ascending) - 1
    num, den = x.numerator, x.denominator
    acc, power = coeffs_ascending[n], 1
    for i in range(n - 1, -1, -1):
        power *= den
        acc = acc * num + coeffs_ascending[i] * power
    return (acc > 0) - (acc < 0)


def sci(x: Fr, sig: int) -> str:
    if x == 0:
        return "0"
    sign = "-" if x < 0 else ""
    a = abs(x)
    e = len(str(a.numerator)) - len(str(a.denominator))
    while a >= Fr(10) ** (e + 1):
        e += 1
    while a < Fr(10) ** e:
        e -= 1
    mant = (a / Fr(10) ** e * 10 ** (sig - 1)).__floor__()
    s = str(mant)
    return f"{sign}{s[0]}.{s[1:]}e{e:+d}"


def convert(src: str, out: str) -> int:
    sys.set_int_max_str_digits(0)
    with open(src, encoding="ascii") as fh:
        coeffs = json.load(fh)
    if not isinstance(coeffs, list) or not all(isinstance(c, int) and not isinstance(c, bool) for c in coeffs):
        raise SystemExit("not a list of integers")
    asc = list(reversed(coeffs))
    with open(out, "w", encoding="ascii") as fh:
        json.dump({"coeffs_ascending": [str(c) for c in asc], "read_from": "side-polynomial.json, leading coefficient first, reversed"}, fh, indent=1)
        fh.write("\n")
    print(f"degree {len(asc) - 1}; leading coefficient {asc[-1]}; constant term has {len(str(abs(asc[0])))} digits")
    return 0


def bracket(tool_json: str, side_text: str, lo_text: str, hi_text: str, digits: int, out: str) -> int:
    sys.set_int_max_str_digits(0)
    with open(tool_json, encoding="ascii") as fh:
        asc = [int(c) for c in json.load(fh)["coeffs_ascending"]]
    side, lo, hi = Fr(side_text), Fr(lo_text), Fr(hi_text)
    s_lo, s_hi, s_side = sign_at(asc, lo), sign_at(asc, hi), sign_at(asc, side)
    if s_lo == 0 or s_hi == 0 or s_lo == s_hi:
        raise SystemExit("no strict sign change on the interval")
    steps = 0
    while True:
        gap_hi, gap_lo = side - lo, side - hi
        if gap_lo > 0 and gap_hi > 0 and sci(gap_lo, digits) == sci(gap_hi, digits):
            break
        if steps > 2000:
            raise SystemExit("did not converge")
        mid = (lo + hi) / 2
        s_mid = sign_at(asc, mid)
        if s_mid == 0:
            lo = hi = mid
            break
        if s_mid == s_lo:
            lo = mid
        else:
            hi = mid
        steps += 1
    rec = {
        "side": f"{side.numerator}/{side.denominator}",
        "sign_of_p_at_side": s_side,
        "sign_of_p_at_lo_and_hi_given": [s_lo, s_hi],
        "root_below_side": hi < side or (hi == side and lo < side),
        "root_bracket": [f"{lo.numerator}/{lo.denominator}", f"{hi.numerator}/{hi.denominator}"],
        "side_minus_root_between": [sci(side - hi, digits + 3), sci(side - lo, digits + 3)],
        "side_minus_root_to_digits": sci(side - hi, digits),
        "bisection_steps": steps,
    }
    with open(out, "w", encoding="ascii") as fh:
        json.dump(rec, fh, indent=1)
        fh.write("\n")
    print(json.dumps(rec))
    return 0


def main(argv: list[str]) -> int:
    if argv[1] == "convert":
        return convert(argv[2], argv[3])
    if argv[1] == "bracket":
        return bracket(argv[2], argv[3], argv[4], argv[5], int(argv[6]), argv[7])
    raise SystemExit(__doc__)


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
