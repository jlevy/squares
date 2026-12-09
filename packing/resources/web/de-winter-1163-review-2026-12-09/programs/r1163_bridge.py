"""Clean-room check M3 of the frozen plan for issue 1163 (lane r1163).

Exact identity in Z[x]:  F(x) divides  H(x) = Den(x)^d * P(Num(x)/Den(x)),
where P is the side polynomial (degree d), F the angle polynomial and Num/Den the stated
rational map from the half-angle tangent to the side.  All arithmetic is on integers:
polynomials are evaluated at x = 2^B (Kronecker substitution), which is injective on
polynomials whose coefficients are below 2^(B-1) in absolute value; that bound is proved
for H from the coefficient norms and checked for the quotient after the division.

Then the isolated angle root is mapped through Num/Den in interval arithmetic and must
land in the window where the side root is unique.

Usage:
  r1163_bridge.py --side FILE --angle FILE --num "c0,c1,.." --den "c0,c1,.."
                  --stated-angle DECIMAL --stated-side DECIMAL --label NAME --out OUT.json
                  [--mutate angle0|num_top|none]
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

import mpmath
from gmpy2 import mpz

sys.path.insert(0, str(Path(__file__).resolve().parent))
import r1163_poly as rp  # noqa: E402


def evaluate_at_base(c: list[int], bits: int) -> mpz:
    v = mpz(0)
    for k in range(len(c) - 1, -1, -1):
        v = (v << bits) + c[k]
    return v


def compose(c: list[int], n: mpz, dd: mpz) -> mpz:
    """sum_k c_k n^k dd^(d-k) by binary splitting."""

    def rec(lo: int, hi: int, top: bool) -> tuple[mpz, mpz | None, mpz | None]:
        if hi - lo == 1:
            return mpz(c[lo]), n, dd
        mid = (lo + hi) // 2
        hl, nl, dl = rec(lo, mid, False)
        hr, nr, dr = rec(mid, hi, False)
        h = hl * dr + nl * hr
        if top:
            return h, None, None
        return h, nl * nr, dl * dr

    return rec(0, len(c), True)[0]


def balanced_digits(q: mpz, bits: int) -> tuple[int, int]:
    """(number of balanced base-2^bits digits, max bit length of a digit)."""
    assert bits % 8 == 0
    nb = bits // 8
    raw = int(abs(q)).to_bytes((int(abs(q)).bit_length() + 7) // 8 + nb, "little")
    half, full = 1 << (bits - 1), 1 << bits
    carry = 0
    count = 0
    maxbits = 0
    last_nonzero = -1
    for i in range(0, len(raw), nb):
        v = int.from_bytes(raw[i : i + nb], "little") + carry
        if v >= half:
            v -= full
            carry = 1
        else:
            carry = 0
        if v:
            last_nonzero = count
            maxbits = max(maxbits, abs(v).bit_length())
        count += 1
    assert carry == 0
    return last_nonzero + 1, maxbits


def main() -> None:
    ap = argparse.ArgumentParser()
    for name in ("side", "angle", "num", "den", "stated-angle", "stated-side", "label", "out"):
        ap.add_argument("--" + name, required=True)
    ap.add_argument("--mutate", default="none")
    ap.add_argument("--skip-root", action="store_true")
    a = ap.parse_args()
    t0 = time.time()
    p = rp.load_coeffs(a.side)
    f = rp.load_coeffs(a.angle)
    num = [int(s) for s in a.num.split(",")]
    den = [int(s) for s in a.den.split(",")]
    if a.mutate == "angle0":
        f[0] += 1
    elif a.mutate == "num_top":
        num[-1] += 1
    d = len(p) - 1
    e = max(len(num), len(den)) - 1
    norm = max(sum(abs(v) for v in num), sum(abs(v) for v in den))
    hbits = max(abs(v).bit_length() for v in p) + d * norm.bit_length() + (d + 1).bit_length() + 1
    fbits = max(abs(v).bit_length() for v in f)
    bits = (hbits + 4096 + 7) // 8 * 8
    n, dd, fv = (evaluate_at_base(c, bits) for c in (num, den, f))
    h = compose(p, n, dd)
    t1 = time.time()
    q, r = divmod(h, fv)
    qlen, qbits = balanced_digits(q, bits)
    product_bits = qbits + fbits + min(len(f), qlen).bit_length()
    rec: dict = {
        "label": a.label,
        "mutation": a.mutate,
        "side_degree": d,
        "angle_degree": len(f) - 1,
        "map_degree": e,
        "num": num,
        "den": den,
        "slot_bits": bits,
        "H_coefficient_bit_bound": hbits,
        "H_degree_bound": d * e,
        "integer_remainder_is_zero": r == 0,
        "quotient_length": qlen,
        "quotient_degree_expected": d * e - (len(f) - 1),
        "quotient_max_coefficient_bits": qbits,
        "product_coefficient_bit_bound": product_bits,
        "injective": hbits < bits - 1 and product_bits < bits - 1,
        "compose_seconds": round(t1 - t0, 1),
        "divide_seconds": round(time.time() - t1, 1),
    }
    rec["F_divides_H_in_Zx"] = bool(r == 0 and rec["injective"] and qlen - 1 <= d * e - (len(f) - 1))
    if not a.skip_root and a.mutate == "none":
        ra, ma = rp.root_check(f, a.stated_angle, None, None)
        rs, ms = rp.root_check(p, a.stated_side, None, None)
        iv = mpmath.iv
        iv.prec = 20000
        tight = iv.mpf(1) / iv.mpf(10**rp.TIGHT_DIGITS)
        x = iv.mpf(ma.numerator) / iv.mpf(ma.denominator) + iv.mpf([-1, 1]) * tight

        def ev(c: list[int]):
            acc = iv.mpf(0)
            for v in reversed(c):
                acc = acc * x + v
            return acc

        dv = ev(den)
        w = ev(num) / dv
        lo = iv.mpf((ms - rp.WIDE).numerator) / iv.mpf((ms - rp.WIDE).denominator)
        hi = iv.mpf((ms + rp.WIDE).numerator) / iv.mpf((ms + rp.WIDE).denominator)
        rec["angle_root"] = ra
        rec["side_root_unique_in_window"] = rs["unique_simple_root_in_wide_window"]
        rec["denominator_excludes_zero"] = bool(dv > 0 or dv < 0)
        rec["mapped_root_inside_side_window"] = bool(w > lo and w < hi)
        rec["mapped_root_minus_side_root_abs_lt_1e-900"] = bool(
            abs(w - iv.mpf(ms.numerator) / iv.mpf(ms.denominator)) < iv.mpf(10) ** -900
        )
        mpmath.mp.prec = 20000
        rec["mapped_root_first_60_decimals"] = mpmath.nstr(mpmath.mpf(w.mid), 62)
    rec["seconds"] = round(time.time() - t0, 1)
    Path(a.out).write_text(json.dumps(rec, indent=1) + "\n")
    print(json.dumps({k: v for k, v in rec.items() if k != "angle_root"}, indent=1))


if __name__ == "__main__":
    main()
