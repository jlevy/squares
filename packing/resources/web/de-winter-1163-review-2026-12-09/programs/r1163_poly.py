"""Clean-room checks M1 and M2 of the frozen plan for issue 1163 (lane r1163).

M1: the stated real number is a simple root of the integer polynomial, isolated in a
bracket of width 2e-1000 (exact sign change) and unique in a window of radius 1e-30
(Taylor bound on the derivative).  M2: primitivity, irreducibility over Q and the full
symmetric Galois group, from the reviewer's own factor degrees modulo the reviewer's own
primes (ascending from 10007) under the frozen stop rule.

Usage:
  r1163_poly.py --coeffs FILE.json[.gz] --stated DECIMAL --label NAME --out OUT.json
                [--register NUM/DEN] [--issue DECIMAL] [--jobs 4] [--max-primes 60]
                [--also-primes 19,41] [--no-group]
"""

from __future__ import annotations

import argparse
import gzip
import json
import multiprocessing as mp
import sys
import time
from fractions import Fraction
from pathlib import Path

import gmpy2
import mpmath
from gmpy2 import mpz

sys.path.insert(0, str(Path(__file__).resolve().parent))
import r1163_modp as modp  # noqa: E402

TIGHT_DIGITS = 1000
WIDE = Fraction(1, 10**30)


def load_coeffs(path: str) -> list[int]:
    op = gzip.open if path.endswith(".gz") else open
    with op(path, "rt") as f:
        data = json.load(f)
    if isinstance(data, dict):
        data = data["coefficients_ascending"]
    return [int(c) for c in data]


def content(c: list[int]) -> int:
    g = mpz(0)
    for v in c:
        g = gmpy2.gcd(g, v)
    return int(g)


def sign_at(c: list[int], x: Fraction) -> int:
    """Exact sign of P(x) at a rational x."""
    num, den = mpz(x.numerator), mpz(x.denominator)
    h = mpz(c[-1])
    dp = mpz(1)
    for k in range(len(c) - 2, -1, -1):
        dp *= den
        h = h * num + c[k] * dp
    return int(gmpy2.sign(h))


def newton(c: list[int], start: str, digits: int) -> Fraction:
    # working precision covers the cancellation between terms c_k x^k
    mpmath.mp.dps = digits + max(len(str(abs(v))) for v in c) + int(len(c) * 1.5) + 200
    cs = [mpmath.mpf(int(v)) for v in c]
    x = mpmath.mpf(start)
    for _ in range(40):
        p = mpmath.mpf(0)
        dpv = mpmath.mpf(0)
        for v in reversed(cs):
            dpv = dpv * x + p
            p = p * x + v
        step = p / dpv
        x -= step
        if abs(step) < mpmath.mpf(10) ** (-(digits + 30)):
            break
    return Fraction(int(mpmath.floor(x * mpmath.mpf(10) ** digits)), 10**digits)


def derivative_lower_bound(c: list[int], m: Fraction, rho: Fraction, order: int) -> dict:
    """Lower bound for |P'(x)| on |x - m| <= rho, by Taylor at m to the given order.

    a_j = P^(j)(m)/j! are enclosed by interval synthetic division.  The tail uses the
    majorant Pabs(y) = sum |c_k| y^k: P^(j)(m)/j! <= Pabs(|m|+1), so
    sum_{j>J} j |a_j| rho^(j-1) <= 2 (J+2) rho^J Pabs(|m|+1) for rho <= 1/4.
    """
    iv = mpmath.iv
    d = len(c) - 1
    digits = max(len(str(abs(v))) for v in c) + int(d * 1.5) + 400
    iv.prec = int(digits * 3.33)
    x = iv.mpf(m.numerator) / iv.mpf(m.denominator)
    work = [iv.mpf(int(v)) for v in c]  # ascending
    a = []
    for _ in range(order + 1):
        # synthetic division by (y - x): remainder is the next Taylor coefficient
        acc = iv.mpf(0)
        q = [iv.mpf(0)] * (len(work) - 1) if len(work) > 1 else []
        for k in range(len(work) - 1, -1, -1):
            acc = acc * x + work[k]
            if k > 0:
                q[k - 1] = acc
        a.append(acc)
        work = q
        if not work:
            break
    r = iv.mpf(rho.numerator) / iv.mpf(rho.denominator)
    body = iv.mpf(0)
    for j in range(2, len(a)):
        body += j * abs(a[j]) * r ** (j - 1)
    y = abs(x) + 1
    pabs = iv.mpf(0)
    for v in reversed(c):
        pabs = pabs * y + abs(int(v))
    tail = 2 * (order + 2) * r**order * pabs
    total = body + tail
    low = abs(a[1]).a - total.b
    centre, var = mpmath.mpf(abs(a[1]).a), mpmath.mpf(total.b)
    return {
        "taylor_order": order,
        "abs_derivative_at_centre_log10": float(mpmath.log10(centre)) if centre > 0 else None,
        "variation_bound_log10": float(mpmath.log10(var)) if var > 0 else None,
        "derivative_nonzero_on_window": bool(low > 0),
        "value_at_centre_encloses_zero": bool(a[0].a <= 0 <= a[0].b),
    }


def root_check(c: list[int], stated: str, issue: str | None, register: str | None) -> dict:
    t0 = time.time()
    m = newton(c, stated, TIGHT_DIGITS + 100)
    r = Fraction(1, 10**TIGHT_DIGITS)
    s_lo, s_hi = sign_at(c, m - r), sign_at(c, m + r)
    w_lo, w_hi = sign_at(c, m - WIDE), sign_at(c, m + WIDE)
    der = derivative_lower_bound(c, m, WIDE, 200)
    am = abs(m)
    whole = am.numerator // am.denominator
    text = ("-" if m < 0 else "") + f"{whole}." + str(am.numerator * 10**120 // am.denominator - whole * 10**120).zfill(120)

    def prefix(s: str) -> int:
        s = s.rstrip("…. ")
        k = 0
        while k < min(len(s), len(text)) and s[k] == text[k]:
            k += 1
        return k

    out = {
        "root_first_120_decimals": text,
        "tight_bracket_radius": f"1e-{TIGHT_DIGITS}",
        "tight_signs": [s_lo, s_hi],
        "tight_sign_change": s_lo * s_hi == -1,
        "wide_window_radius": "1e-30",
        "wide_signs": [w_lo, w_hi],
        "wide_sign_change": w_lo * w_hi == -1,
        "derivative": der,
        "unique_simple_root_in_wide_window": bool(
            s_lo * s_hi == -1 and w_lo * w_hi == -1 and der["derivative_nonzero_on_window"]
        ),
        "stated_string": stated,
        "stated_chars_matching": prefix(stated),
        "stated_chars": len(stated.rstrip("…. ")),
        "seconds": round(time.time() - t0, 1),
    }
    if issue:
        out["issue_string"] = issue
        out["issue_chars_matching"] = prefix(issue)
        out["issue_chars"] = len(issue.rstrip("…. "))
    if register:
        reg = Fraction(register)
        gap = reg - m
        out["register_side"] = register
        out["register_minus_root_sign"] = (gap > 0) - (gap < 0)
        out["register_minus_root"] = f"{float(gap):.6e}"
        out["sign_of_P_at_register_side"] = sign_at(c, reg)
        up16 = -((-m.numerator * 10**16) // m.denominator)
        regup16 = -((-reg.numerator * 10**16) // reg.denominator)
        out["root_rounded_up_16dp"] = f"{up16 // 10**16}.{up16 % 10**16:016d}"
        out["register_rounded_up_16dp_equal"] = up16 == regup16
    return out, m


def _job(args: tuple[list[int], int]) -> dict:
    c, p = args
    t0 = time.time()
    r = modp.ddf(c, p)
    r["seconds"] = round(time.time() - t0, 1)
    return r


def primes_from(start: int):
    p = start
    while True:
        if modp.is_prime(p):
            yield p
        p += 1


def group_check(c: list[int], jobs: int, max_primes: int, start: int = 10007) -> dict:
    d = len(c) - 1
    gen = primes_from(start)
    results: list[dict] = []
    with mp.Pool(jobs) as pool:
        while True:
            batch = [next(gen) for _ in range(jobs)]
            results += pool.map(_job, [(c, p) for p in batch])
            summ = modp.galois_summary(d, results)
            ok = sum(1 for r in results if r["status"] == "ok")
            if summ["symmetric_group"] or ok >= max_primes:
                break
    summ["results"] = results
    summ["cpu_seconds"] = round(sum(r["seconds"] for r in results), 1)
    return summ


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--coeffs", required=True)
    ap.add_argument("--stated", required=True)
    ap.add_argument("--issue")
    ap.add_argument("--register")
    ap.add_argument("--label", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--jobs", type=int, default=4)
    ap.add_argument("--max-primes", type=int, default=60)
    ap.add_argument("--also-primes", default="")
    ap.add_argument("--no-group", action="store_true")
    a = ap.parse_args()
    c = load_coeffs(a.coeffs)
    d = len(c) - 1
    rec: dict = {
        "label": a.label,
        "degree": d,
        "content": content(c),
        "leading_sign": (c[-1] > 0) - (c[-1] < 0),
        "max_coefficient_decimal_digits": max(len(str(abs(v))) for v in c),
        "max_coefficient_bits": max(abs(v).bit_length() for v in c),
        "constant_term_nonzero": c[0] != 0,
    }
    rec["primitive"] = rec["content"] == 1
    rec["root"], _ = root_check(c, a.stated, a.issue, a.register)
    if not a.no_group:
        rec["group"] = group_check(c, a.jobs, a.max_primes)
    if a.also_primes:
        ps = [int(s) for s in a.also_primes.split(",")]
        with mp.Pool(a.jobs) as pool:
            rec["also_primes"] = pool.map(_job, [(c, p) for p in ps])
    Path(a.out).write_text(json.dumps(rec, indent=1) + "\n")
    brief = {k: v for k, v in rec.items() if k not in ("group", "also_primes")}
    print(json.dumps(brief, indent=1))
    if "group" in rec:
        g = {k: v for k, v in rec["group"].items() if k != "results"}
        print(json.dumps(g, indent=1))
        for r in rec["group"]["results"]:
            print(r)


if __name__ == "__main__":
    main()
