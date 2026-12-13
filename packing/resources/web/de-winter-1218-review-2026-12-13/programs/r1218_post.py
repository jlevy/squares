"""Lane r1218: measurements made after the source's programs and notes were read.

usage: r1218_post.py TANGENT_CERT COMPARISON_JSON KAGGLE_JSON DONORS_JSON T285_OWN_JSON
                     KAGGLE_984_EVIDENCE_MD MINPOLY_BRACKET_JSON ALG_LO ALG_HI OUT_JSON

Not part of the frozen checker. It answers the questions that reading the source
raised, from this lane's own reading of the data:

1. how many pairs have centres at most sqrt(2) apart (the "close pairs" of the two
   verifiers the source includes), and how many pairs of margin below 1e-9 lie
   outside them;
2. how the near contacts were opened: each pair margin below 1e-50 against
   1e-74 h, where h = (1 + |u_i . u_j| + |u_i . v_j|)/2 is the pair's projection
   half-width sum (the source's PROOF.md), as rationals;
3. whether ``inputs/comparison.json`` states T-285 as ``main`` holds it: its side,
   its first-contact factor and contracted side against T-285's own receipt of
   ``devtools.contraction_margin``;
4. ``inputs/kaggle199.json``: its decimal against its fraction, its first 20 places
   against the record's copy of the Kaggle table (the #984 evidence, row 199), and
   its difference to the side;
5. the donor bank at 199 (``inputs/donors.json``): kinds, credits and sides, which it
   gives as binary64 numbers and without poses;
6. the interval the source's ``check.py`` prints for the side of its algebraic
   packing, against the side and against this lane's bracket of the degree-88 root.
"""

from __future__ import annotations

import json
import os
import sys
from fractions import Fraction as Fr

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import r1198_exact as ex  # noqa: E402
import r1214_forms as fm  # noqa: E402

E9 = Fr(1, 10**9)
E50 = Fr(1, 10**50)
E74 = Fr(1, 10**74)
E80 = Fr(1, 10**80)


def half_width_sum(a: ex.Square, b: ex.Square) -> Fr:
    (ux, uy), (vx, vy) = a.axes
    (px, py), _ = b.axes
    return (1 + abs(ux * px + uy * py) + abs(vx * px + vy * py)) / 2


def kaggle_row_199(path: str) -> str:
    with open(path, encoding="utf-8") as fh:
        rows = [line for line in fh if line.startswith("| 199 |")]
    if len(rows) != 1:
        raise SystemExit(f"{path}: {len(rows)} rows for 199")
    return rows[0].split("|")[3].strip()


def main(argv: list[str]) -> int:
    (cert_path, comparison_path, kaggle_path, donors_path, own_path, evidence_path, bracket_path, alg_lo, alg_hi, out_path) = argv[1:11]
    p = fm.read_tangent_cert(cert_path).packing
    sq = p.squares
    n = len(sq)

    close = 0
    near = 0
    near_not_close = 0
    opened = []
    for i in range(n):
        for j in range(i + 1, n):
            dx = sq[i].centre[0] - sq[j].centre[0]
            dy = sq[i].centre[1] - sq[j].centre[1]
            is_close = dx * dx + dy * dy <= 2
            close += is_close
            if is_close or (abs(dx) < 2 and abs(dy) < 2):
                m = ex.sat_pair(sq[i], sq[j])["margin"]
                if m < E9:
                    near += 1
                    near_not_close += not is_close
                if m < E50:
                    opened.append((i + 1, j + 1, m, half_width_sum(sq[i], sq[j])))
    dev = [m - E74 * h for _, _, m, h in opened]
    worst = max(range(len(opened)), key=lambda k: abs(dev[k]))
    parallel = sum(1 for _, _, _, h in opened if h == 1)

    with open(comparison_path, encoding="ascii") as fh:
        comparison = json.load(fh)["199"]
    with open(own_path, encoding="ascii") as fh:
        own = json.load(fh)
    with open(kaggle_path, encoding="ascii") as fh:
        kaggle = json.load(fh)
    with open(donors_path, encoding="utf-8") as fh:
        donors = json.load(fh)
    with open(bracket_path, encoding="ascii") as fh:
        bracket = json.load(fh)

    k_frac = ex.scalar(kaggle["fraction"])
    k_dec = Fr(kaggle["decimal"])
    k984 = kaggle_row_199(evidence_path)
    at199 = [v for v in donors.values() if v.get("n") == 199]
    r = ex.scalar(own["side"])

    lo, hi = Fr(alg_lo), Fr(alg_hi)
    root_lo, root_hi = (ex.scalar(x) for x in bracket["root_bracket"])

    out = {
        "lane": "r1218",
        "close_pairs": {
            "pairs_with_centres_at_most_sqrt2_apart": close,
            "pairs_of_margin_below_1e-9": near,
            "of_those_with_centres_more_than_sqrt2_apart": near_not_close,
        },
        "near_contacts_opened": {
            "pairs_of_margin_below_1e-50": len(opened),
            "of_those_between_parallel_squares_h_1": parallel,
            "margin_minus_1e-74_h_within_1e-80": sum(1 for d in dev if abs(d) < E80),
            "largest_abs_margin_minus_1e-74_h": ex.sci(abs(dev[worst]), 6),
            "at_pair": [opened[worst][0], opened[worst][1]],
            "least_h": ex.sci(min(h for _, _, _, h in opened), 9),
            "largest_h": ex.sci(max(h for _, _, _, h in opened), 9),
        },
        "comparison_json_of_the_source": {
            "side_equals_t285_own_receipt_side": ex.scalar(comparison["side"]) == r,
            "factor_equals_lambda_star_of_the_receipt": ex.scalar(comparison["factor"]) == ex.scalar(own["lambda_star"]),
            "contracted_equals_contracted_side_of_the_receipt": ex.scalar(comparison["contracted"]) == ex.scalar(own["contracted_side"]),
            "sha256": comparison["sha256"],
            "git_blob": comparison["git_blob"],
        },
        "kaggle199_json_of_the_source": {
            "decimal_equals_fraction": k_dec == k_frac,
            "places": len(kaggle["decimal"].split(".")[1]),
            "row_199_of_the_984_evidence": k984,
            "first_places_equal_the_984_row": kaggle["decimal"].startswith(k984),
            "issue_figure_is_its_15_place_truncation": ex.dec_floor(k_frac, 15) == "14.613209875634229",
            "minus_side": ex.sci(k_frac - p.side, 15),
            "minus_side_rounded_15": fm.sci_round(k_frac - p.side, 15),
        },
        "donor_bank_at_199": {
            "entries": len(at199),
            "kinds_credits_sides": [[v["kind"], v["credit"] if isinstance(v["credit"], str) else "SquareMath atlas credit", v["side"]] for v in at199],
            "least_side": min(v["side"] for v in at199),
            "any_poses": any(k in v for v in at199 for k in ("squares", "poses", "centres", "centers")),
        },
        "algebraic_side_interval_of_the_source_check": {
            "lower": alg_lo,
            "upper": alg_hi,
            "width": ex.sci(hi - lo, 6),
            "subject_side_minus_upper": ex.sci(p.side - hi, 12),
            "upper_below_subject_side": hi < p.side,
            "degree_88_root_bracket_inside_it": lo <= root_lo and root_hi <= hi,
        },
    }
    with open(out_path, "w", encoding="utf-8") as fh:
        json.dump(out, fh, indent=1, ensure_ascii=False)
        fh.write("\n")
    print(json.dumps(out, indent=1, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
