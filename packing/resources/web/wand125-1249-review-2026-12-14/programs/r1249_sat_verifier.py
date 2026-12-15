"""Clean-room exact rational Separating Axis Theorem (SAT) unit-square packing verifier for #1249.

Written strictly before inspecting any file of wand125/square-packing or square-deficiency-v1.
Checks exact rational packings of N unit squares in [0, S]^2 with S < K:
- Exact unit-norm check: c_i^2 + s_i^2 == 1 for every square.
- Exact containment in [0, S]^2: x_i +/- (|c_i| + |s_i|)/2 in [0, S] and same for y_i.
- Exact pairwise open-interior disjointness via 4-axis SAT using spatial grid hashing
  (cell size 3/2 > sqrt(2), checking all 3x3 neighboring cells so no overlapping pair can be missed).
- Exact deficit bound: 0 < K^2 - N and (K^2 - N)^8 < 25^8 * K^3.
- Includes self-test with positive tilted packing and negative controls W-CTRL-1..W-CTRL-4.
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from collections import defaultdict
from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path
from typing import Any


@dataclass(frozen=True)
class ExactSquare:
    """Closed unit square centered at (x, y) with exact rational unit direction (c, s)."""

    x: Fraction
    y: Fraction
    c: Fraction
    s: Fraction


def verify_exact_packing(
    squares: list[ExactSquare],
    side: Fraction,
    k_int: int,
    *,
    check_deficiency_bound: bool = True,
) -> dict[str, Any]:
    """Verify containment in [0, side]^2 with side < k_int and exact pairwise SAT disjointness."""
    if not (side < Fraction(k_int)):
        return {
            "accepted": False,
            "reason": f"side {side} is not strictly less than K={k_int}",
        }

    half = Fraction(1, 2)
    cell_size = Fraction(3, 2)  # 1.5 > sqrt(2) ~ 1.41421356
    buckets: dict[tuple[int, int], list[int]] = defaultdict(list)

    for idx, sq in enumerate(squares):
        if sq.c * sq.c + sq.s * sq.s != Fraction(1):
            return {
                "accepted": False,
                "reason": f"square {idx} direction ({sq.c}, {sq.s}) is not unit length",
            }
        extent = (abs(sq.c) + abs(sq.s)) * half
        if (
            sq.x - extent < 0
            or sq.x + extent > side
            or sq.y - extent < 0
            or sq.y + extent > side
        ):
            return {
                "accepted": False,
                "reason": f"square {idx} escapes [0, {side}]^2 (center=({sq.x},{sq.y}), extent={extent})",
            }
        gx = math.floor(sq.x / cell_size)
        gy = math.floor(sq.y / cell_size)
        buckets[(gx, gy)].append(idx)

    pairs_checked = 0
    for (gx, gy), idxs in buckets.items():
        for dx_cell in (-1, 0, 1):
            for dy_cell in (-1, 0, 1):
                nb = buckets.get((gx + dx_cell, gy + dy_cell))
                if not nb:
                    continue
                for i in idxs:
                    si = squares[i]
                    for j in nb:
                        if j <= i:
                            continue
                        sj = squares[j]
                        dx = sj.x - si.x
                        dy = sj.y - si.y
                        # Quick necessary filter: if |dx| >= 2 or |dy| >= 2, squares cannot meet
                        # because circumradius is sqrt(2)/2 < 1 so max center distance is sqrt(2) < 2.
                        if abs(dx) >= 2 or abs(dy) >= 2:
                            continue
                        pairs_checked += 1
                        if not _sat_disjoint(si, sj, dx, dy):
                            return {
                                "accepted": False,
                                "reason": f"squares {i} and {j} have overlapping open interiors",
                                "pair": [i, j],
                            }

    n_sq = len(squares)
    deficit = k_int * k_int - n_sq
    if check_deficiency_bound and not (deficit > 0 and deficit**8 < (25**8) * (k_int**3)):
        return {
            "accepted": False,
            "reason": f"deficit C={deficit} fails 0 < C < 25*K^(3/8) for K={k_int}",
            "N": n_sq,
            "C": deficit,
        }

    return {
        "accepted": True,
        "K": k_int,
        "side": str(side),
        "N": n_sq,
        "C": deficit,
        "pairs_checked": pairs_checked,
    }


def _sat_disjoint(a: ExactSquare, b: ExactSquare, dx: Fraction, dy: Fraction) -> bool:
    """Return True iff closed unit squares a and b have disjoint open interiors.

    For two unit squares with orthonormal frames {e1, e2} and {f1, f2}:
    - On axis e1 = (a.c, a.s): a's half-projection is 1/2;
      b's half-projection is (|e1 . f1| + |e1 . f2|)/2 = (|a.c*b.c + a.s*b.s| + |-a.c*b.s + a.s*b.c|)/2.
    - Same formula holds symmetrically on e2, f1, f2; note that |e1.f1|+|e1.f2| is identical
      on all four axes! Call it P = |a.c*b.c + a.s*b.s| + |a.s*b.c - a.c*b.s|.
    Then disjoint open interiors <=> max(|d.e1|, |d.e2|, |d.f1|, |d.f2|) >= (1 + P)/2.
    """
    cos_diff = abs(a.c * b.c + a.s * b.s)
    sin_diff = abs(a.s * b.c - a.c * b.s)
    thresh = (Fraction(1) + cos_diff + sin_diff) * Fraction(1, 2)

    if abs(dx * a.c + dy * a.s) >= thresh:
        return True
    if abs(-dx * a.s + dy * a.c) >= thresh:
        return True
    if abs(dx * b.c + dy * b.s) >= thresh:
        return True
    return abs(-dx * b.s + dy * b.c) >= thresh


def run_selftest() -> dict[str, Any]:
    """Run positive tilted control + negative controls W-CTRL-1..W-CTRL-4."""
    c3 = Fraction(4, 5)
    s3 = Fraction(3, 5)
    # One tilted unit square (4/5, 3/5) has bounding-box extent (4/5 + 3/5)/2 = 7/10.
    # Place two touching tilted squares along direction (4/5, 3/5):
    # center 0 = (7/10, 7/10), center 1 = (7/10 + 4/5, 7/10 + 3/5) = (3/2, 13/10).
    # Max x = 3/2 + 7/10 = 22/10 = 11/5 = 2.2; max y = 13/10 + 7/10 = 2.
    # So both fit exactly in [0, 11/5]^2 with 11/5 < 3!
    sq0 = ExactSquare(Fraction(7, 10), Fraction(7, 10), c3, s3)
    sq1 = ExactSquare(Fraction(3, 2), Fraction(13, 10), c3, s3)
    good = verify_exact_packing([sq0, sq1], Fraction(11, 5), 3, check_deficiency_bound=True)

    # W-CTRL-1: shrink side by 10^-9 -> must REFUTE
    ctrl1 = verify_exact_packing(
        [sq0, sq1], Fraction(11, 5) - Fraction(1, 10**9), 3, check_deficiency_bound=False
    )

    # W-CTRL-2: move sq1 closer to sq0 by 10^-6 along (4/5, 3/5) -> overlapping interiors, REFUTE
    eps = Fraction(1, 10**6)
    sq1_overlap = ExactSquare(sq1.x - eps * c3, sq1.y - eps * s3, c3, s3)
    ctrl2 = verify_exact_packing(
        [sq0, sq1_overlap], Fraction(11, 5), 3, check_deficiency_bound=False
    )

    # W-CTRL-3: duplicated square -> REFUTE
    ctrl3 = verify_exact_packing([sq0, sq0], Fraction(11, 5), 3, check_deficiency_bound=False)

    # W-CTRL-4: side == K (not strictly less than K) -> REFUTE
    ctrl4 = verify_exact_packing([sq0, sq1], Fraction(3, 1), 3, check_deficiency_bound=False)

    all_ok = (
        good["accepted"]
        and (not ctrl1["accepted"])
        and (not ctrl2["accepted"])
        and (not ctrl3["accepted"])
        and (not ctrl4["accepted"])
    )
    return {
        "all_passed": all_ok,
        "positive_tilted_control": good,
        "W-CTRL-1_shrunk_box": ctrl1,
        "W-CTRL-2_overlap": ctrl2,
        "W-CTRL-3_duplicate": ctrl3,
        "W-CTRL-4_side_eq_K": ctrl4,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Clean-room exact SAT verifier for #1249")
    parser.add_argument("--out", type=Path)
    args = parser.parse_args(argv)
    res = run_selftest()
    out_str = json.dumps(res, indent=2)
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(out_str + "\n", encoding="utf-8")
    print(out_str)
    return 0 if res["all_passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
