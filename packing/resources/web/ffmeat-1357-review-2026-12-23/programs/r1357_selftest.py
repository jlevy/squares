#!/usr/bin/env python3
"""Self-tests K0a to K0f of the review lane's own programs, run before they are trusted.

Each test gives a program an input whose answer is known and checks that it refuses what
must be refused. Usage: python3 -I r1357_selftest.py WITNESS_FILE --json OUT
Standard library only. Written before the source was cloned.
"""

from __future__ import annotations

import argparse
from fractions import Fraction
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))

from r1357_algebra import PRIMES, SEXTIC, field  # noqa: E402
from r1357_field import count_roots, poly, prove_irreducible, recognize  # noqa: E402
from r1357_packing import build, claimed_side, load_witness, tilt, verify  # noqa: E402
from r1357_register import compare  # noqa: E402


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("witness_file", type=Path)
    parser.add_argument("--json", type=Path, required=True)
    args = parser.parse_args()
    results: dict[str, dict[str, object]] = {}

    two = poly([-2, 0, 1])
    counts = [count_roots(two, Fraction(1), Fraction(2)), count_roots(two, Fraction(-2), Fraction(2)), count_roots(two, Fraction(2), Fraction(3))]
    results["K0a Sturm counts of x^2 - 2 on (1,2], (-2,2], (2,3]"] = {"got": counts, "pass": counts == [1, 2, 0]}

    product = [1, 1, 1, 1, 1, 0, 1]  # (t^2 + 1)(t^4 + t + 1), constant term first
    verdicts = [prove_irreducible(SEXTIC, PRIMES)["proved"], prove_irreducible(product, PRIMES)["proved"], prove_irreducible([-1, 0, 0, 0, 0, 0, 1], PRIMES)["proved"]]
    results["K0b irreducibility: the sextic certified, two reducible sextics not"] = {"got": verdicts, "pass": verdicts == [True, False, False]}

    k = field()
    t = k.t
    side = claimed_side(k)
    low, _ = side.enclose(80)
    tiny = side - (low - Fraction(1, 10**75))
    field_checks = [
        (side * side.inverse()) == 1,
        (t - Fraction(27, 100)).sign() == 1,
        (t - Fraction(28, 100)).sign() == -1,
        k.elem(SEXTIC).is_zero(),
        tiny.sign() == 1,
        (-tiny).sign() == -1,
        (side - side).sign() == 0,
    ]
    results["K0c field: inverse, bracket signs, zero of the modulus, a sign at 1e-75"] = {"got": field_checks, "pass": all(field_checks)}

    secret = k.elem([Fraction(59, 40), Fraction(-7, 8), Fraction(3, 20), Fraction(11, 4), Fraction(-1, 40), Fraction(1, 8)])
    found = recognize(k, secret.decimal(40), guard=3)
    results["K0d an element with denominators 40 is recovered from 40 places"] = {"pass": found is not None and found == secret}

    _, rows = load_witness(args.witness_file)
    squares, _ = build(k, rows)
    base = verify(squares, side)
    eps = Fraction(1, 10**40)
    shrunk = verify(squares, side - eps)
    grown = verify(squares, side + eps)
    first = base["pair_contacts"][0]  # type: ignore[index]
    i, j = first[0] - 1, first[1] - 1
    a, b = squares[i], squares[j]
    pushed = list(squares)
    pushed[i] = (a[0] + (b[0] - a[0]) * eps, a[1] + (b[1] - a[1]) * eps, a[2], a[3])
    doubled = list(squares)
    doubled[1] = squares[0]
    c, sn = tilt(k)
    corner = next(n for n, sq in enumerate(squares) if sq[2] == 1 and sq[0] == Fraction(1, 2))
    turned = list(squares)
    turned[corner] = (squares[corner][0], squares[corner][1], c, sn)
    mutants = {
        "the witness at the claimed side is valid": base["valid"] is True,
        "side less 1e-40 is refused": shrunk["valid"] is False and len(shrunk["outside"]) > 0,  # type: ignore[arg-type]
        "side plus 1e-40 is valid and loses wall contacts": grown["valid"] is True and len(grown["wall_contacts"]) < len(base["wall_contacts"]),  # type: ignore[arg-type]
        "a square pushed 1e-40 into a neighbour is refused": verify(pushed, side)["overlaps"] == [[i + 1, j + 1]],
        "a duplicated square is refused": [1, 2] in verify(doubled, side)["overlaps"],  # type: ignore[operator]
        "a wall square turned by 2 arctan t is refused": len(verify(turned, side)["outside"]) > 0,  # type: ignore[arg-type]
    }
    results["K0e packing decision: the witness and five mutants"] = {"got": mutants, "pass": all(mutants.values())}

    lo, hi = side.enclose(60)
    good = {27: (Fraction(57, 10), Fraction(571, 100)), 28: (Fraction(574, 100), Fraction(583, 100)), 29: (Fraction(582, 100), Fraction(594, 100))}
    bad_low = dict(good) | {27: (Fraction(583, 100), Fraction(59, 10))}
    bad_up = dict(good) | {29: (Fraction(57, 10), Fraction(582, 100))}
    reg = [len(compare(good, lo, hi)["violations"]), len(compare(bad_low, lo, hi)["violations"]), len(compare(bad_up, lo, hi)["violations"])]  # type: ignore[arg-type]
    results["K0f register: a consistent record accepted, two contradictions refused"] = {"got": reg, "pass": reg == [0, 1, 1]}

    ok = all(bool(r["pass"]) for r in results.values())
    args.json.write_text(json.dumps({"program": "r1357_selftest.py", "results": results, "verdict": "PASS" if ok else "FAIL"}, indent=1) + "\n", encoding="utf-8")
    for name, r in results.items():
        print(f"{'pass' if r['pass'] else 'FAIL'}  {name}")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
