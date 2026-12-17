"""Exact arithmetic on the statements of issue 1314 and on this lane's proof of Claim C.

Review lane r1314, written from the issue text alone; no file of the attachment was
obtained. Standard library only. Every comparison is decided in ``Fraction`` or integer
arithmetic; a square root is compared by squaring both sides after their signs are
known. Nothing here decides Claim A's capture property or Claim B's estimate.

Usage: ``python3 r1314_text.py WITNESS.yaml OUT.json``, where the witness is
``packing/witnesses/known-best/n-028.yaml``.
"""

from __future__ import annotations

import json
import re
import sys
from fractions import Fraction as F
from pathlib import Path


def sqrt_gt(a: F, n: int, b: F) -> bool:
    """Decide ``a * sqrt(n) > b`` exactly, for ``a > 0``."""
    if a <= 0:
        msg = "coefficient must be positive"
        raise ValueError(msg)
    if b <= 0:
        return True
    return a * a * n > b * b


def kappa_squared(t: F) -> F:
    """``(cos e + sin e)^2`` for ``tan e = t``, a rational."""
    return (1 + t) ** 2 / (1 + t * t)


def consequence_holds(t: F, side: F) -> bool:
    """Whether ``k (side - 1) + 1 < 5 + 2/sqrt 5`` with ``k = cos e + sin e``, ``tan e = t``.

    Equivalent to ``4 + 2/sqrt 5 > k (side - 1)``. Both sides are positive, so square:
    ``84/5 + 16/sqrt 5 > q`` with ``q = k^2 (side - 1)^2``, that is
    ``(16/5) sqrt 5 > q - 84/5``.
    """
    q = kappa_squared(t) * (side - 1) ** 2
    return sqrt_gt(F(16, 5), 5, q - F(84, 5))


def homothety_only_holds(t: F, side: F) -> bool:
    """The weaker route: ``k * side < 5 + 2/sqrt 5``, squared the same way.

    ``(5 + 2/sqrt 5)^2 = 129/5 + 4 sqrt 5``.
    """
    q = kappa_squared(t) * side * side
    return sqrt_gt(F(4), 5, q - F(129, 5))


def claim_a() -> dict[str, object]:
    new_side = F(57467, 10000)
    old_side = F(35913, 6250)
    lo, hi = F(-85, 100000), F(574585, 100000)
    base = F(5745, 1000)
    old_pad, new_pad = F(54, 100000), F(85, 100000)
    mass_1260 = F(34999969507101, 1250000000000)
    stated_mass = F(279999756056808, 10**13)
    primary = {"intervals": 101, "nodes": 381773435, "leaves": 190886768}
    secondary = {"intervals": 78, "nodes": 399258324, "leaves": 199627002}
    # Receipts of the 1260 replay on main, for the same relation.
    old_primary = {"intervals": 83, "nodes": 124635773, "leaves": 62317928}
    old_secondary = {"intervals": 60, "nodes": 130163530, "leaves": 65080408}

    def binary_gap(row: dict[str, int]) -> F:
        """Leaves of full binary trees over the roots, minus the stated mass leaves."""
        return F(row["nodes"] + row["intervals"], 2) - row["leaves"]

    return {
        "side_is_board_width": hi - lo == new_side,
        "increase_over_T422": str(new_side - old_side),
        "increase_is_0.00062": new_side - old_side == F(62, 100000),
        "base_board_plus_two_pads_old": base + 2 * old_pad == old_side,
        "base_board_plus_two_pads_new": base + 2 * new_pad == new_side,
        "pad_increase_per_side": str(new_pad - old_pad),
        "rows_unchanged": 3074 - 2938,
        "stated_mass_equals_1260_total_to_13_places": abs(stated_mass - mass_1260)
        < F(1, 10**13),
        "mass_1260_exact": str(mass_1260),
        "gap_below_28": str(28 - mass_1260),
        "gap_below_28_float": float(28 - mass_1260),
        "binary_tree_leaf_gap": {
            "primary_1314": str(binary_gap(primary)),
            "secondary_1314": str(binary_gap(secondary)),
            "primary_1260_replay": str(binary_gap(old_primary)),
            "secondary_1260_replay": str(binary_gap(old_secondary)),
        },
        "nodes_per_cpu_second": {
            "primary_1314": round(primary["nodes"] / 341),
            "secondary_1314": round(secondary["nodes"] / 543),
            "primary_1260_replay": round(old_primary["nodes"] / 198.43),
            "secondary_1260_replay": round(old_secondary["nodes"] / 198.27),
        },
    }


def claim_b() -> dict[str, object]:
    h_max = F(1, 10000)
    radius = F(7, 16)
    t423_boxes = [("0.022", "0.022"), ("0.030", "0.020"), ("0.035", "0.015"),
                  ("0.040", "0.005"), ("0.010", "0.025")]
    return {
        "barrier_height": str(2 * h_max),
        "centre_error_at_h_max": str(17 * h_max),
        "tangent_at_h_max": str(22 * h_max),
        "centre_error_at_h_max_below_radius": 17 * h_max < radius,
        "ratio_radius_to_error": str(radius / (17 * h_max)),
        "half_range_factors_not_larger": (16 <= 17) and (21 <= 22),
        "radius_below_half": radius < F(1, 2),
        "every_T423_centre_radius_within_7_16": all(F(r) <= radius for r, _ in t423_boxes),
        "T423_boxes": t423_boxes,
    }


def claim_c(witness: Path) -> dict[str, object]:
    side = F(582445, 100000)
    largest = max(k for k in range(1, 400) if consequence_holds(F(k, 5000), side))
    largest_homothety = max(k for k in range(1, 400) if homothety_only_holds(F(k, 5000), side))
    text = witness.read_text(encoding="utf-8")
    found = re.search(r"^  side: '([0-9.]+)'", text, re.MULTILINE)
    if found is None:
        msg = "witness side not found"
        raise ValueError(msg)
    l_star = F(found.group(1))
    angles = [F(a) for a in re.findall(r"^    angle: '([-0-9.]+)'", text, re.MULTILINE)]
    tilts = [min(a % 90, 90 - a % 90) for a in angles]
    parallel = sum(1 for t in tilts if t == 0)
    # arctan(73/5000) in degrees is below 0.84; the witness tilts are 0 or about 30.29.
    beyond = sum(1 for t in tilts if t > F(84, 100))
    return {
        "threshold_side": str(side),
        "consequence_at_73": consequence_holds(F(73, 5000), side),
        "consequence_at_74": consequence_holds(F(74, 5000), side),
        "largest_numerator_over_5000": largest,
        "largest_numerator_over_5000_by_plain_homothety": largest_homothety,
        "proof_constants": {
            "2/sqrt5 < 9/10": not sqrt_gt(F(2, 5), 5, F(9, 10)),
            "2 sqrt2 / 3 > 9/10": sqrt_gt(F(2, 3), 2, F(9, 10)),
            "1 - (7/10) sqrt2 > 0": not sqrt_gt(F(7, 10), 2, F(1)),
            "5 + 2/sqrt5 < 6": not sqrt_gt(F(2, 5), 5, F(1)),
            "5 + 2/sqrt5 > 5.8944": sqrt_gt(F(2, 5), 5, F(8944, 10000)),
            "5 + 2/sqrt5 < 5.8945": not sqrt_gt(F(2, 5), 5, F(8945, 10000)),
        },
        "witness": {
            "tiles": len(angles),
            "side_below_threshold": l_star < side,
            "parallel_tiles": parallel,
            "tilted_beyond_0.84_degrees": beyond,
            "distinct_tilts_degrees": sorted({str(round(float(t), 6)) for t in tilts}),
        },
    }


def main() -> None:
    witness, out = Path(sys.argv[1]), Path(sys.argv[2])
    result = {"claim_a": claim_a(), "claim_b": claim_b(), "claim_c": claim_c(witness)}
    out.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
