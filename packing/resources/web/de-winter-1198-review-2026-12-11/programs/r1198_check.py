"""Lane r1198: decide one count of issue 1198 from both of its data forms.

usage: r1198_check.py EXACT_JSON WITNESS_YAML EXPECTED_N ISSUE_DECIMAL OUT_JSON

Each form is decided on its own by methods A and B of ``r1198_exact``; then the
two forms are compared as sets of exact squares, and the exact side is compared
with the decimal the issue states. Standard library only; run with ``-I``.

Written before any program of the source was read.
"""

from __future__ import annotations

import hashlib
import json
import math
import os
import sys
import time
from fractions import Fraction as Fr

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import r1198_exact as ex  # noqa: E402


def digest(path: str) -> dict:
    with open(path, "rb") as fh:
        data = fh.read()
    return {"file": os.path.basename(path), "bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}


def terminating(x: Fr) -> int | None:
    """Number of decimal places at which ``x`` terminates, or None."""
    d = x.denominator
    twos = fives = 0
    while d % 2 == 0:
        d //= 2
        twos += 1
    while d % 5 == 0:
        d //= 5
        fives += 1
    return max(twos, fives) if d == 1 else None


def side_facts(side: Fr, issue_decimal: str) -> dict:
    d = Fr(issue_decimal)
    places = len(issue_decimal.split(".")[1])
    return {
        "side": ex.frac_str(side),
        "numerator_digits": len(str(side.numerator)),
        "denominator_digits": len(str(side.denominator)),
        "terminates_at_places": terminating(side),
        "side_floor_60": ex.dec_floor(side, 60),
        "issue_decimal": issue_decimal,
        "issue_decimal_places": places,
        "ceiling_at_issue_places": ex.dec_ceil(side, places),
        "issue_decimal_is_the_ceiling": ex.dec_ceil(side, places) == issue_decimal,
        "issue_decimal_minus_side": ex.sci(d - side),
        "side_at_most_issue_decimal": side <= d,
        "issue_decimal_less_one_unit_below_side": d - Fr(1, 10**places) < side,
    }


def shape_facts(p: ex.Packing) -> dict:
    axis = sum(1 for s in p.squares if s.is_axis_parallel())
    angles = []
    dens = 0
    for s in p.squares:
        for x, y in s.corners:
            dens = max(dens, len(str(x.denominator)), len(str(y.denominator)))
        if not s.is_axis_parallel():
            c = s.corners
            a = math.degrees(math.atan2(float(c[0][1] - c[1][1]), float(c[0][0] - c[1][0]))) % 90.0
            angles.append(round(a, 9))
    distinct = sorted(set(angles))
    return {
        "axis_parallel": axis,
        "turned": len(p.squares) - axis,
        "turned_angle_mod_90_min_degrees_approx": min(angles) if angles else None,
        "turned_angle_mod_90_max_degrees_approx": max(angles) if angles else None,
        "turned_angles_distinct_at_1e-9_degrees_approx": len(distinct),
        "largest_corner_denominator_digits": dens,
    }


def main(argv: list[str]) -> int:
    json_path, yaml_path, n_text, issue_decimal, out_path = argv[1:6]
    n = int(n_text)
    t0 = time.process_time()
    out: dict = {"lane": "r1198", "expected_n": n, "files": [digest(json_path), digest(yaml_path)], "forms": {}}
    packs = {}
    for name, reader, path in (
        ("exact-json", ex.read_exact_json, json_path),
        ("witness-yaml", ex.read_witness_yaml, yaml_path),
    ):
        t1 = time.process_time()
        p = reader(path)
        packs[name] = p
        res = ex.decide(p, n)
        entry = ex.public(res)
        entry["side_facts"] = side_facts(p.side, issue_decimal)
        entry["shape_facts"] = shape_facts(p)
        entry["cpu_seconds"] = round(time.process_time() - t1, 1)
        out["forms"][name] = entry
        print(
            f"{name}: {res['verdict']} n={res['n_squares']} pairs={res['pairs_total']} "
            f"A={res['method_a']} B={res['method_b']} walls={res['walls']['negative']}/"
            f"{res['walls']['zero']}/{res['walls']['positive']} least={res['least_positive_margin']}",
            flush=True,
        )
    out["forms_compared"] = ex.compare_forms(packs["exact-json"], packs["witness-yaml"])
    verdicts = [out["forms"][k]["verdict"] for k in out["forms"]]
    out["verdict"] = "VALID" if all(v == "VALID" for v in verdicts) else "REFUSED"
    out["cpu_seconds"] = round(time.process_time() - t0, 1)
    with open(out_path, "w", encoding="ascii") as fh:
        json.dump(out, fh, indent=1)
        fh.write("\n")
    print(
        f"CHECK n={n} verdict={out['verdict']} same_packing={out['forms_compared']['same_packing_exactly']} "
        f"ceiling_ok={out['forms']['exact-json']['side_facts']['issue_decimal_is_the_ceiling']} "
        f"cpu={out['cpu_seconds']}s"
    )
    return 0 if out["verdict"] == "VALID" else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
