"""Predeclared controls K1 to K9 of the frozen plan on a side polynomial (lane r1163).

Each control mutates the input and records whether the checker refuses.  K1 and K2 change
one coefficient by 1; K1b is the same test with a relative change of 1e-60 of the constant
term (added after the freeze, see the review).  K5, K6, K7 and K9 feed decoys to the
factor-degree test.

Usage: r1163_controls.py --coeffs FILE --stated DECIMAL --register NUM/DEN --out OUT.json [--light]
"""

from __future__ import annotations

import argparse
import json
import multiprocessing as mp
import random
import sys
from fractions import Fraction
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import r1163_modp as modp  # noqa: E402
import r1163_poly as rp  # noqa: E402


def polymul(a: list[int], b: list[int]) -> list[int]:
    out = [0] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        if x:
            for j, y in enumerate(b):
                out[i + j] += x * y
    return out


def degrees(c: list[int], primes: list[int], jobs: int) -> list[dict]:
    with mp.Pool(jobs) as pool:
        return pool.map(rp._job, [(c, p) for p in primes])


def main() -> None:
    ap = argparse.ArgumentParser()
    for name in ("coeffs", "stated", "register", "out"):
        ap.add_argument("--" + name, required=True)
    ap.add_argument("--jobs", type=int, default=3)
    ap.add_argument("--light", action="store_true", help="only K1, K1b, K3, K5, K8")
    a = ap.parse_args()
    c = rp.load_coeffs(a.coeffs)
    d = len(c) - 1
    rec: dict = {"degree": d, "controls": {}}
    out = rec["controls"]
    base, m = rp.root_check(c, a.stated, None, a.register)
    assert base["unique_simple_root_in_wide_window"]

    def root_control(mut: list[int]) -> dict:
        r, mm = rp.root_check(mut, a.stated, None, None)
        moved = abs(mm - m)
        ok = r["unique_simple_root_in_wide_window"] and r["stated_chars_matching"] == r["stated_chars"]
        # Amendment 1 (after the freeze): float(moved) overflowed when Newton left the window on
        # a gross mutation; the size is now reported as a power of ten. No decision uses it.
        size = "0" if moved == 0 else f"1e{len(str(moved.numerator)) - len(str(moved.denominator))}"
        return {"refused": not ok, "accepted_a_root_matching_the_stated_digits": ok, "root_moved_by_about": size}

    k1 = list(c)
    k1[0] += 1
    out["K1 constant coefficient + 1"] = root_control(k1)
    k1b = list(c)
    k1b[0] += abs(c[0]) // 10**60
    out["K1b constant coefficient * (1 + 1e-60) (added after the freeze)"] = root_control(k1b)
    if not a.light:
        k2 = list(c)
        k2[d // 2] += 1
        out["K2 middle coefficient + 1"] = root_control(k2)
    r = Fraction(1, 10**rp.TIGHT_DIGITS)
    shift = Fraction(1, 10**40)
    signs = [rp.sign_at(c, m + shift - r), rp.sign_at(c, m + shift + r)]
    out["K3 bracket moved up by 1e-40"] = {"signs": signs, "refused": signs[0] * signs[1] != -1}
    sreg = rp.sign_at(c, Fraction(a.register))
    out["K4 register side as a zero-width bracket"] = {"sign_of_P": sreg, "refused": sreg != 0}
    primes = [10007, 10009, 10037]
    k5 = polymul(c, [1, 1])
    res = degrees(k5, primes, a.jobs)
    summ = modp.galois_summary(d + 1, res)
    out["K5 (x + 1) * P"] = {
        "primes": primes,
        "every_pattern_has_a_degree_1_factor": all(1 in x["degrees"] for x in res),
        "surviving_proper_subset_sums": summ["surviving_proper_subset_sums"][:5],
        "refused": not summ["irreducible"],
    }
    out["K8 2 * P"] = {"content": rp.content([2 * v for v in c]), "refused": rp.content([2 * v for v in c]) != 1}
    if not a.light:
        rnd = random.Random(1163)
        p1 = [rnd.randrange(-(2**63), 2**63) for _ in range(1000)] + [1]
        p2 = [rnd.randrange(-(2**63), 2**63) for _ in range(d - 1000)] + [1]
        primes6 = [10007, 10009, 10037, 10039, 10061, 10067, 10069, 10079]
        res = degrees(polymul(p1, p2), primes6, a.jobs)
        summ = modp.galois_summary(d, res)
        out["K6 product of random polynomials of degrees 1000 and d - 1000"] = {
            "primes": primes6,
            "1000_survives": 1000 in summ["surviving_proper_subset_sums"] or not summ["irreducible"],
            "surviving_proper_subset_sums": summ["surviving_proper_subset_sums"][:8],
            "refused": not summ["irreducible"],
        }
        q = [rnd.randrange(-(2**63), 2**63) for _ in range(300)] + [1]
        q2 = [0] * 601
        for i, v in enumerate(q):
            q2[2 * i] = v
        gen = rp.primes_from(10007)
        ps = [next(gen) for _ in range(60)]
        res = degrees(q2, ps, a.jobs)
        summ = modp.galois_summary(600, res)
        out["K7 Q(x^2), degree 600"] = {
            "primes_tried": sum(1 for x in res if x["status"] == "ok"),
            "prime_cycle_found": summ["prime_cycle_at_prime"],
            "irreducible_by_patterns": summ["irreducible"],
            "refused": not summ["symmetric_group"],
        }
        k9 = polymul(c, [9, -6, 1])
        res = degrees(k9, primes, a.jobs)
        out["K9 (x - 3)^2 * P"] = {"statuses": [x["status"] for x in res], "refused": all(x["status"] != "ok" for x in res)}
    rec["all_refused"] = all(v["refused"] for v in out.values())
    rec["not_refused"] = [k for k, v in out.items() if not v["refused"]]
    Path(a.out).write_text(json.dumps(rec, indent=1) + "\n")
    print(json.dumps(rec, indent=1))


if __name__ == "__main__":
    main()
