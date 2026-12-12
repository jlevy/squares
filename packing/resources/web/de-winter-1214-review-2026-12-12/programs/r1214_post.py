"""Lane r1214: measurements made after the source's programs and notes were read.

usage: r1214_post.py TANGENT_CERT PREVIOUS_CERT T370_CERT COMPARISON_JSON CONTRACTION_JSON OUT_JSON ALG_LO ALG_HI

Not part of the frozen checker. It answers the questions that reading the source
raised, from this lane's own reading of the data:

1. how many pairs have centres at most sqrt(2) apart (the "close pairs" of the
   two verifiers the source includes), and how many near contacts are not among
   them;
2. whether the first-contact factor and contracted side of T-370 that the source
   stores in ``inputs/comparison.json`` equal, as rationals, the ``lambda_star``
   and ``contracted_side`` that ``devtools.contraction_margin`` printed;
3. the "earlier private certificate" ``inputs/previous.cert``: decided by the
   frozen checker's two methods, its exact side against the issue's row, and how
   it sits against T-370 and against the subject, square by square in file order
   (binary64);
4. the exact differences between the side and the endpoints of the interval the
   source's ``check.py`` prints for the side of its algebraic packing;
5. the clearance the certificate adds: the near wall contacts by wall, and the
   least pair margin against 1e-74;
6. the squares the issue names in its account of the search, against T-370.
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


def file_order_moves(p: ex.Packing, q: ex.Packing) -> dict:
    n = len(p.squares)
    ds = []
    same_index = 0
    for k in range(n):
        a = p.squares[k]
        d2 = [float(a.centre[0] - b.centre[0]) ** 2 + float(a.centre[1] - b.centre[1]) ** 2 for b in q.squares]
        same_index += min(range(n), key=d2.__getitem__) == k
        ds.append(math.sqrt(d2[k]))
    order = sorted(range(n), key=lambda k: -ds[k])
    return {
        "squares_whose_nearest_centre_has_the_same_index": same_index,
        "moved_beyond": {t: sum(1 for d in ds if d > float(t)) for t in ("1e-12", "1e-9", "1e-6", "1e-3", "1e-2", "1e-1")},
        "largest_moves_square_distance": [[k + 1, round(ds[k], 9)] for k in order[:6]],
    }


def main(argv: list[str]) -> int:
    cert_path, prev_path, t370_path, comparison_path, contraction_path, out_path, alg_lo, alg_hi = argv[1:9]
    p = fm.read_tangent_cert(cert_path).packing
    prev = fm.read_tangent_cert(prev_path).packing
    t370 = fm.read_tangent_cert(t370_path).packing
    sq = p.squares
    n = len(sq)

    close = 0
    near_not_close = 0
    near = 0
    for i in range(n):
        for j in range(i + 1, n):
            dx = sq[i].centre[0] - sq[j].centre[0]
            dy = sq[i].centre[1] - sq[j].centre[1]
            is_close = dx * dx + dy * dy <= 2
            close += is_close
            if is_close or abs(dx) < 2 and abs(dy) < 2:
                m = ex.sat_pair(sq[i], sq[j])["margin"]
                if m < E9:
                    near += 1
                    near_not_close += not is_close

    e74 = Fr(1, 10**74)
    by_wall = dict.fromkeys(ex.WALLS, 0)
    exact_by_wall = dict.fromkeys(ex.WALLS, 0)
    for s in sq:
        for name, v in zip(ex.WALLS, ex.wall_slacks(s, p.side), strict=True):
            by_wall[name] += v < E9
            exact_by_wall[name] += v == e74
    least = min(ex.sat_pair(sq[i], sq[j])["margin"] for i in range(n) for j in range(i + 1, n) if abs(sq[i].centre[0] - sq[j].centre[0]) < 2 and abs(sq[i].centre[1] - sq[j].centre[1]) < 2)

    # the squares the issue names, which it numbers from zero; here from 1
    named = []
    for z in (186, 199, 201, 141, 142, 176, 173):
        a, b = sq[z], t370.squares[z]
        ang = [math.degrees(math.atan2(float(s.corners[0][1] - s.corners[1][1]), float(s.corners[0][0] - s.corners[1][0]))) % 90.0 for s in (a, b)]
        turn = min(abs(ang[0] - ang[1]) % 90.0, 90.0 - abs(ang[0] - ang[1]) % 90.0)
        move = math.hypot(float(a.centre[0] - b.centre[0]), float(a.centre[1] - b.centre[1]))
        named.append({"issue_number_from_zero": z, "square": z + 1, "moved_from_t370": round(move, 9), "turned_from_t370_degrees": round(turn, 6)})
    pair_143_174 = {
        "margin_in_subject": ex.sci(ex.sat_pair(sq[142], sq[173])["margin"], 6),
        "margin_in_t370": ex.sci(ex.sat_pair(t370.squares[142], t370.squares[173])["margin"], 6),
    }

    with open(comparison_path, encoding="ascii") as fh:
        comparison = json.load(fh)["210"]
    with open(contraction_path, encoding="ascii") as fh:
        contraction = json.load(fh)

    r = ex.decide(prev, 210)
    prev_public = {
        k: r[k]
        for k in ("verdict", "failures", "n_declared", "n_squares", "not_unit_count", "method_a", "method_b", "least_positive_margin", "positive_margin_below", "side_minus_extent")
    }
    prev_public["walls"] = {k: r["walls"][k] for k in ("negative", "zero", "positive", "least_positive")}

    lo, hi = Fr(alg_lo), Fr(alg_hi)
    out = {
        "lane": "r1214",
        "close_pairs": {
            "pairs_with_centres_at_most_sqrt2_apart": close,
            "pairs_of_margin_below_1e-9": near,
            "of_those_with_centres_more_than_sqrt2_apart": near_not_close,
        },
        "clearance": {
            "wall_slacks_below_1e-9_by_wall": by_wall,
            "wall_slacks_equal_to_1e-74_by_wall": exact_by_wall,
            "least_pair_margin_minus_1e-74": ex.sci(least - e74, 6),
            "least_pair_margin_at_least_1e-74": least >= e74,
        },
        "squares_the_issue_names_binary64": named,
        "pair_142_173_of_the_issue_here_143_174": pair_143_174,
        "source_first_contact_of_t370": {
            "side_equals_t370_side": Fr(comparison["side"]) == t370.side,
            "factor_equals_lambda_star_of_the_maintained_tool": Fr(comparison["factor"]) == Fr(contraction["lambda_star"]),
            "contracted_equals_contracted_side_of_the_maintained_tool": Fr(comparison["contracted"]) == Fr(contraction["contracted_side"]),
            "contracted_minus_subject_side": ex.sci(Fr(comparison["contracted"]) - p.side, 15),
        },
        "previous_cert": {
            "file": os.path.basename(prev_path),
            "decision": prev_public,
            "side": ex.frac_str(prev.side),
            "side_floor_60": ex.dec_floor(prev.side, 60),
            "side_ceiling_24": ex.dec_ceil(prev.side, 24),
            "t370_side_minus_side": ex.sci(t370.side - prev.side, 13),
            "side_minus_subject_side": ex.sci(prev.side - p.side, 15),
            "side_minus_subject_side_rounded": fm.sci_round(prev.side - p.side, 15),
            "against_t370_in_file_order": file_order_moves(prev, t370),
            "subject_against_it_in_file_order": file_order_moves(p, prev),
        },
        "algebraic_side_interval_of_the_source": {
            "lower": alg_lo,
            "upper": alg_hi,
            "subject_side_minus_upper": ex.sci(p.side - hi, 6),
            "subject_side_minus_lower": ex.sci(p.side - lo, 6),
            "upper_below_subject_side": hi < p.side,
        },
    }
    with open(out_path, "w", encoding="ascii") as fh:
        json.dump(out, fh, indent=1)
        fh.write("\n")
    print(json.dumps(out, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
