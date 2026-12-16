#!/usr/bin/env python3
"""Synthetic self-tests S1 to S8 of ``r1277_exact.py``, run before the source was cloned.

Every input is made here. Nothing of issue 1277's files is read.
"""

from __future__ import annotations

import argparse
import json
import random
import sys
from fractions import Fraction
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))

import r1277_exact as exact  # noqa: E402

EPS = Fraction(1, 10**30)
TILTS = [(Fraction(3, 5), Fraction(4, 5)), (Fraction(5, 13), Fraction(12, 13)), (Fraction(20, 29), Fraction(21, 29))]


def lit(value: Fraction) -> str:
    return str(value.numerator) if value.denominator == 1 else f"{value.numerator}/{value.denominator}"


def document(side: Fraction, poses: list[tuple[Fraction, Fraction, Fraction, Fraction]], n: int | None = None) -> str:
    """A center-basis Witness/v2 text of the given poses ``(cx, cy, a, b)``."""
    lines = [
        "softschema:",
        "  contract: packing.squares:Witness/v2",
        "witness:",
        f"  n: {len(poses) if n is None else n}",
        f"  side: {lit(side)}",
        "  square_size: '1'",
        "  representation: center-basis",
        "  scalar: {kind: rational}",
        "  coordinates: {origin: lower-left, axes: x-right-y-up, angle_unit: not-applicable}",
        "  squares:",
    ]
    for index, (cx, cy, a, b) in enumerate(poses, start=1):
        lines += [f"  - id: {index}", f"    center: ['{lit(cx)}', '{lit(cy)}']", f"    basis: ['{lit(a)}', '{lit(b)}']"]
    return "\n".join(lines) + "\n"


def grid() -> list[tuple[Fraction, Fraction, Fraction, Fraction]]:
    half, one, zero = Fraction(1, 2), Fraction(1), Fraction(0)
    return [(half + i, half + j, one, zero) for i in range(2) for j in range(2)]


def corner_square(cx: Fraction, cy: Fraction, a: Fraction, b: Fraction) -> exact.Square:
    ux, uy, vx, vy = a / 2, b / 2, -b / 2, a / 2
    return (
        (cx - ux - vx, cy - uy - vy),
        (cx + ux - vx, cy + uy - vy),
        (cx + ux + vx, cy + uy + vy),
        (cx - ux + vx, cy - uy + vy),
    )


def run() -> list[dict[str, Any]]:
    results: list[dict[str, Any]] = []

    def record(name: str, passed: bool, detail: str) -> None:
        results.append({"test": name, "passed": bool(passed), "detail": detail})

    two = Fraction(2)
    r = exact.decide_text(document(two, grid()))
    record("S1 grid of four in side 2", r["valid"] and r["touching_pairs"] == 6 and r["least_wall_clearance"] == 0, f"valid={r['valid']} touching={r.get('touching_pairs')}")

    moved = grid()
    cx, cy, a, b = moved[3]
    moved[3] = (cx - EPS, cy, a, b)
    r = exact.decide_text(document(two, moved))
    record("S2 one square 1e-30 into its neighbour", not r["valid"] and r["overlapping_pairs"] == 1 and r["method_disagreements"] == 0, f"valid={r['valid']} overlaps={r.get('overlapping_pairs')}")

    r = exact.decide_text(document(two - EPS, grid()))
    record("S3 box 1e-30 short", not r["valid"] and r["overlapping_pairs"] == 0 and r["least_wall_clearance"] == -EPS, f"valid={r['valid']} wall={r.get('least_wall_clearance')}")

    # A 3-4-5 square rests one corner on the top edge of an upright square at the origin.
    a, b = TILTS[0]
    reach = (a + b) / 2
    base = (Fraction(1, 2), Fraction(1, 2), Fraction(1), Fraction(0))
    side = Fraction(3)
    resting = (Fraction(1, 2), 1 + reach, a, b)
    shifted = [(x + 1, y, p, q) for x, y, p, q in (base, resting)]
    r = exact.decide_text(document(side, shifted))
    ok_contact = r["valid"] and r["touching_pairs"] == 1 and r["tilted_squares"] == 1
    sunk = [shifted[0], (shifted[1][0], shifted[1][1] - EPS, a, b)]
    r2 = exact.decide_text(document(side, sunk))
    record("S4 tilted square at contact and 1e-30 past it", ok_contact and not r2["valid"] and r2["method_disagreements"] == 0 and r2["least_pair_gap"] == -EPS, f"contact valid={r['valid']} past valid={r2['valid']} gap={r2.get('least_pair_gap')}")

    bad = grid()
    bad[0] = (bad[0][0], bad[0][1], Fraction(1) + EPS, Fraction(0))
    r = exact.decide_text(document(Fraction(3), bad))
    record("S5 basis of squared norm above 1", not r["valid"] and any("unit vector" in f for f in r["failures"]), f"valid={r['valid']}")

    text = (
        "softschema: {contract: 'packing.squares:Witness/v2'}\n"
        "witness:\n  n: 1\n  side: '2'\n  square_size: '1'\n  representation: corners\n"
        "  scalar: {kind: rational}\n  coordinates: {origin: lower-left}\n  squares:\n"
        "  - id: 1\n    corners: [['0', '0'], ['1', '0'], ['1', '1'], ['0', 'TOP']]\n"
    )
    good = exact.decide_text(text.replace("TOP", "1"))
    skew = exact.decide_text(text.replace("TOP", lit(1 + EPS)))
    record("S6 corners record skewed by 1e-30", good["valid"] and not skew["valid"], f"square valid={good['valid']} skewed valid={skew['valid']}")

    r = exact.decide_text(document(two, grid()[:3], n=4))
    r_more = exact.decide_text(document(Fraction(4), grid(), n=3))
    record("S7 declared count differs", not r["valid"] and not r_more["valid"] and any("cardinality" in f for f in r["failures"]), f"short valid={r['valid']} long valid={r_more['valid']}")

    rng = random.Random(1277)
    counts = {"overlap": 0, "touch": 0, "apart": 0, "disagree": 0}
    frames = [(Fraction(1), Fraction(0)), *TILTS, *[(-b, a) for a, b in TILTS]]
    for trial in range(300):
        a1, b1 = rng.choice(frames)
        a2, b2 = rng.choice(frames)
        first = corner_square(Fraction(0), Fraction(0), a1, b1)
        dx = Fraction(rng.randint(-1600, 1600), 1000)
        dy = Fraction(rng.randint(-1600, 1600), 1000)
        second = corner_square(dx, dy, a2, b2)
        if trial % 3:
            # Slide the second square along the first's best axis to contact, then nudge.
            gap = exact.gap_a(first, second)
            c1, u1, v1 = exact._frame(first)
            c2, u2, v2 = exact._frame(second)
            best_axis, best_gap, sign = u1, None, 1
            for axis, (ou, ov) in ((u1, (u2, v2)), (v1, (u2, v2)), (u2, (u1, v1)), (v2, (u1, v1))):
                d = (c2[0] - c1[0]) * axis[0] + (c2[1] - c1[1]) * axis[1]
                reach = exact.HALF + (abs(ou[0] * axis[0] + ou[1] * axis[1]) + abs(ov[0] * axis[0] + ov[1] * axis[1])) / 2
                g = abs(d) - reach
                if best_gap is None or g > best_gap:
                    best_axis, best_gap, sign = axis, g, (1 if d >= 0 else -1)
            assert best_gap == gap
            nudge = (Fraction(0), EPS, -EPS)[trial % 3 if trial % 2 else 0]
            move = -sign * (gap + nudge)
            second = tuple((x + move * best_axis[0], y + move * best_axis[1]) for x, y in second)  # type: ignore[assignment]
        gap = exact.gap_a(first, second)
        area = exact.twice_area_b(first, second)
        if (gap < 0) != (area > 0):
            counts["disagree"] += 1
        counts["overlap" if gap < 0 else "touch" if gap == 0 else "apart"] += 1
    record("S8 300 random pairs, A against B", counts["disagree"] == 0 and min(counts["overlap"], counts["touch"], counts["apart"]) >= 20, json.dumps(counts))
    return results


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    results = run()
    passed = sum(1 for r in results if r["passed"])
    for r in results:
        print("PASS" if r["passed"] else "FAIL", r["test"], "-", r["detail"])
    print(f"SELFTEST {passed}/{len(results)}")
    if args.out:
        args.out.write_text(json.dumps({"passed": passed, "total": len(results), "tests": results}, indent=2) + "\n", encoding="utf-8")
    return 0 if passed == len(results) else 1


if __name__ == "__main__":
    sys.exit(main())
