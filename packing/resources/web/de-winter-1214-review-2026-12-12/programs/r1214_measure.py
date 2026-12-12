"""Lane r1214: measurements on the decided packing, against T-370 and the project's receipts.

usage: r1214_measure.py TANGENT_CERT T370_CERT SQPACK_VERIFY_JSON CONTRACTION_JSON OUT_JSON

Not part of the frozen checker: written after the checker and the controls had
run on the subject and before any program of the source was read. It decides
nothing about the bound. Exact where it says so; the displacements and angles
are binary64.

1. The shape of the certificate: how many pair margins and wall slacks equal the
   least one exactly, and the pairs between 1e-30 and 1e-3.
2. Whether the least pair margin of method A and the least wall slack equal, as
   rationals, the ``minimum_best_pair_gap`` and ``minimum_containment_clearance``
   that the project's ``packing-witness verify`` printed.
3. The side of T-370 contracted to first contact, as ``devtools.contraction_margin``
   printed it, rounded up at 24 places (a row of the issue's table).
4. The subject against T-370 square by square in file order: how far each centre
   moved and each square turned, the squares that moved most, and the near
   contacts (margin below 1e-9) the two packings share, and those only one has.
"""

from __future__ import annotations

import json
import math
import os
import sys
from fractions import Fraction as Fr

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import r1198_exact as ex  # noqa: E402
import r1214_forms as fm  # noqa: E402

E9 = Fr(1, 10**9)


def near_and_margins(p: ex.Packing) -> tuple[dict[tuple[int, int], Fr], Fr]:
    """Pairs of margin below 1e-3 with their exact margin, and the least margin."""
    sq = p.squares
    out: dict[tuple[int, int], Fr] = {}
    least: Fr | None = None
    for i in range(len(sq)):
        for j in range(i + 1, len(sq)):
            a, b = sq[i], sq[j]
            if abs(a.centre[0] - b.centre[0]) >= 2 or abs(a.centre[1] - b.centre[1]) >= 2:
                continue  # margin above 1/2: the squares' discs of radius sqrt(2)/2 are a unit apart on an axis
            m = ex.sat_pair(a, b)["margin"]
            if least is None or m < least:
                least = m
            if m < Fr(1, 1000):
                out[(i + 1, j + 1)] = m
    assert least is not None
    return out, least


def angle_mod_90(s: ex.Square) -> float:
    c = s.corners
    a = math.degrees(math.atan2(float(c[0][1] - c[1][1]), float(c[0][0] - c[1][0]))) % 90.0
    return 0.0 if 90.0 - a < 1e-12 else a


def angle_gap(a: float, b: float) -> float:
    d = abs(a - b) % 90.0
    return min(d, 90.0 - d)


def main(argv: list[str]) -> int:
    cert_path, t370_path, sqpack_path, contraction_path, out_path = argv[1:6]
    new = fm.read_tangent_cert(cert_path)
    old = fm.read_tangent_cert(t370_path)
    p, q = new.packing, old.packing
    n = len(p.squares)

    near_p, least_p = near_and_margins(p)
    near_q, least_q = near_and_margins(q)
    slacks = [v for s in p.squares for v in ex.wall_slacks(s, p.side)]
    least_wall = min(slacks)

    def bands(near: dict[tuple[int, int], Fr], least: Fr) -> dict:
        vals = list(near.values())
        return {
            "least_margin": ex.frac_str(least),
            "least_margin_sci": ex.sci(least, 12),
            "pairs_equal_to_the_least_margin_exactly": sum(1 for m in vals if m == least),
            "pairs_within_a_factor_2_of_the_least": sum(1 for m in vals if m < 2 * least),
            "pairs_below_1e-50": sum(1 for m in vals if m < Fr(1, 10**50)),
            "pairs_from_1e-50_to_1e-9": sorted([i, j, ex.sci(m, 6)] for (i, j), m in near.items() if Fr(1, 10**50) <= m < E9),
            "pairs_from_1e-9_to_1e-3": sorted([i, j, ex.sci(m, 6)] for (i, j), m in near.items() if E9 <= m),
            "largest_margin_below_1e-50": ex.sci(max((m for m in vals if m < Fr(1, 10**50)), default=Fr(0)), 6),
        }

    with open(sqpack_path, encoding="ascii") as fh:
        sqpack = json.load(fh)
    with open(contraction_path, encoding="ascii") as fh:
        contraction = json.load(fh)
    contracted = Fr(contraction["contracted_side"])

    # square by square, in file order
    moves = []
    for k in range(n):
        a, b = p.squares[k], q.squares[k]
        d = math.hypot(float(a.centre[0] - b.centre[0]), float(a.centre[1] - b.centre[1]))
        moves.append((d, k + 1, angle_gap(angle_mod_90(a), angle_mod_90(b)), a.is_axis_parallel(), b.is_axis_parallel()))
    nearest_is_index = 0
    for k in range(n):
        a = p.squares[k]
        best = min(range(n), key=lambda m: (float(a.centre[0] - q.squares[m].centre[0]) ** 2 + float(a.centre[1] - q.squares[m].centre[1]) ** 2))
        nearest_is_index += best == k
    top = sorted(moves, reverse=True)[:16]
    np9 = {k for k, m in near_p.items() if m < E9}
    nq9 = {k for k, m in near_q.items() if m < E9}
    gained, lost = sorted(np9 - nq9), sorted(nq9 - np9)
    involved_gained = sorted({i for pr in gained for i in pr})
    involved_lost = sorted({i for pr in lost for i in pr})

    out = {
        "lane": "r1214",
        "subject": os.path.basename(cert_path),
        "against": os.path.basename(t370_path),
        "n": n,
        "subject_margins": bands(near_p, least_p),
        "t370_margins": bands(near_q, least_q),
        "subject_walls": {
            "least_slack": ex.frac_str(least_wall),
            "slacks_equal_to_the_least_exactly": sum(1 for v in slacks if v == least_wall),
            "slacks_below_1e-9": sum(1 for v in slacks if v < E9),
            "slacks_zero": sum(1 for v in slacks if v == 0),
            "side_minus_largest_corner_coordinate": ex.frac_str(p.side - max(max(s.bbox[1], s.bbox[3]) for s in p.squares)),
            "least_corner_coordinate": ex.frac_str(min(min(s.bbox[0], s.bbox[2]) for s in p.squares)),
        },
        "project_verifier": {
            "minimum_best_pair_gap_equals_least_margin": Fr(sqpack["minimum_best_pair_gap"]) == least_p,
            "minimum_containment_clearance_equals_least_wall_slack": Fr(sqpack["minimum_containment_clearance"]) == least_wall,
            "pairs_tested": sqpack["pairs_tested"],
            "verification_passed": sqpack["verification_passed"],
            "side_equals": Fr(sqpack["side"]) == p.side,
        },
        "t370_contracted_to_first_contact": {
            "label": contraction["certificate"]["label"],
            "one_minus_lambda_star": contraction["one_minus_lambda_star"],
            "margin": contraction["margin_float"],
            "contracted_side_ceiling_24": ex.dec_ceil(contracted, 24),
            "side_ceiling_24": ex.dec_ceil(q.side, 24),
            "contracted_side_minus_subject_side": ex.sci(contracted - p.side, 13),
            "contracted_side_minus_subject_side_rounded": fm.sci_round(contracted - p.side, 13),
            "side_minus_subject_side": ex.sci(q.side - p.side, 13),
            "gain_over_margin": contraction["against"]["gain_over_margin"],
            "within_margin": contraction["against"]["within_margin"],
        },
        "square_by_square_binary64": {
            "squares_whose_nearest_centre_in_t370_has_the_same_index": nearest_is_index,
            "moved_beyond": {t: sum(1 for d, *_ in moves if d > float(t)) for t in ("1e-12", "1e-9", "1e-6", "1e-3", "1e-2", "1e-1")},
            "turned_beyond_degrees": {t: sum(1 for _, _, g, *_ in moves if g > float(t)) for t in ("1e-9", "1e-6", "1e-3", "1e-1", "1")},
            "axis_parallel_in_subject_and_turned_in_t370": [k for _, k, _, ap, aq in moves if ap and not aq],
            "turned_in_subject_and_axis_parallel_in_t370": [k for _, k, _, ap, aq in moves if aq and not ap],
            "largest_moves_square_distance_turn_degrees": [[k, round(d, 9), round(g, 6)] for d, k, g, *_ in top],
        },
        "near_contacts_below_1e-9": {
            "subject": len(np9),
            "t370": len(nq9),
            "shared": len(np9 & nq9),
            "only_in_subject": [list(pr) for pr in gained],
            "only_in_t370": [list(pr) for pr in lost],
            "squares_in_a_contact_only_the_subject_has": involved_gained,
            "squares_in_a_contact_only_t370_has": involved_lost,
        },
    }
    with open(out_path, "w", encoding="ascii") as fh:
        json.dump(out, fh, indent=1)
        fh.write("\n")
    short = {k: v for k, v in out.items() if k not in ("subject_margins", "t370_margins")}
    print(json.dumps(short)[:6000])
    for name in ("subject_margins", "t370_margins"):
        b = out[name]
        print(name, {k: (v if not isinstance(v, list) else len(v)) for k, v in b.items() if k != "least_margin"})
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
