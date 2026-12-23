#!/usr/bin/env python3
"""Control K3 of the stage 4 review of issue 1357: the claim against this repository's
case records.

s(n) is nondecreasing in n. If s(28) equals the claimed side s, then every verified
lower bound at a count n <= 28 is at most s and every verified upper bound at a count
n >= 28 is at least s. This program reads the two verified bounds of every case file,
compares each with an exact enclosure of s, and refuses the claim on any violation. It
also lists what the claim would move by monotonicity: the counts above 28 whose verified
lower bound is below s, and the counts below 28 whose verified upper bound is above s.

Usage: python3 -I r1357_register.py FRONTIER_DIR --json OUT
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

from r1357_algebra import field  # noqa: E402
from r1357_packing import claimed_side  # noqa: E402


def bound(front: str, name: str) -> Fraction | None:
    block = re.search(rf"\n  {name}:\n((?:    .*\n)+)", front)
    if not block:
        return None
    exact = re.search(r"\n?    exact_form: '?(\d+)/(\d+)'?\n", block.group(1))
    if exact:
        return Fraction(int(exact.group(1)), int(exact.group(2)))
    value = re.search(r"    value: '?(\d+(?:\.\d+)?)'?\n", block.group(1))
    return Fraction(value.group(1)) if value else None


def read_cases(frontier: Path) -> dict[int, tuple[Fraction | None, Fraction | None]]:
    out: dict[int, tuple[Fraction | None, Fraction | None]] = {}
    for path in sorted(frontier.glob("n-[0-9][0-9][0-9].md")):
        front = path.read_text(encoding="utf-8").split("\n---", 1)[0]
        out[int(path.stem[2:])] = (bound(front, "verified_lower_bound"), bound(front, "verified_upper_bound"))
    return out


def compare(cases: dict[int, tuple[Fraction | None, Fraction | None]], low: Fraction, high: Fraction, at: int = 28) -> dict[str, object]:
    violations: list[dict[str, object]] = []
    raised: list[dict[str, object]] = []
    lowered: list[dict[str, object]] = []
    for n, (lower, upper) in sorted(cases.items()):
        if n <= at and lower is not None and lower > high:
            violations.append({"n": n, "verified_lower": str(lower), "why": "above the claimed side"})
        if n >= at and upper is not None and upper < low:
            violations.append({"n": n, "verified_upper": str(upper), "why": "below the claimed side"})
        if n > at and lower is not None and lower < low:
            raised.append({"n": n, "verified_lower": f"{float(lower):.12f}", "verified_upper": None if upper is None else f"{float(upper):.12f}"})
        if n < at and upper is not None and upper > high:
            lowered.append({"n": n, "verified_upper": f"{float(upper):.12f}"})
    return {"violations": violations, "lower_bounds_below_the_side_above_28": raised, "upper_bounds_above_the_side_below_28": lowered}


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("frontier", type=Path)
    parser.add_argument("--json", type=Path, required=True)
    args = parser.parse_args()
    cases = read_cases(args.frontier)
    if 28 not in cases or None in cases[28]:
        print("REFUSED: no case file with both verified bounds at n = 28")
        return 2
    low, high = claimed_side(field()).enclose(60)
    result = compare(cases, low, high)
    window = {
        str(n): {"verified_lower": None if cases[n][0] is None else f"{float(cases[n][0]):.14f}",  # type: ignore[arg-type]
                 "verified_upper": None if cases[n][1] is None else f"{float(cases[n][1]):.14f}"}  # type: ignore[arg-type]
        for n in range(25, 33) if n in cases
    }
    receipt = {
        "program": "r1357_register.py",
        "case_files_read": len(cases),
        "claimed_side": f"{float(low):.16f}",
        "window_25_to_32": window,
        **result,
        "verdict": "ACCEPTED" if not result["violations"] else "REFUSED",
    }
    args.json.write_text(json.dumps(receipt, indent=1) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in receipt.items() if k != "program"}, indent=1))
    return 0 if receipt["verdict"] == "ACCEPTED" else 1


if __name__ == "__main__":
    raise SystemExit(main())
