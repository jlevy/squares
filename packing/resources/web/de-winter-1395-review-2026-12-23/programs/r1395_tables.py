#!/usr/bin/env python3
"""One row per count from the receipts: out/summary.json and the review's tables.

Written by lane-r1395 after the frozen programs had started, from r1390_tables.py of the
cubres-1390-review-2026-12-23 packet. It reads receipts, the partition's manifest and
the source's fourteen logs of this repository's verifier, which are data. It decides
nothing about a packing: every figure is a field of a receipt, the exact decimal
expansion of one, or a comparison of the issue's own table with a receipt.

    python3 -I r1395_tables.py SUBJECTS OUT_DIR MANIFEST SOURCE_LOG_DIR > tables.md
"""

from __future__ import annotations

import json
import sys
from fractions import Fraction
from pathlib import Path
from typing import Any

F = Fraction

# The issue's table as read: "SquareMath value", "Below SquareMath by", "Below the best
# public coordinates by" and "Above the best Kaggle score by".
ISSUE_TABLE = {
    342: ("18.96430086506434", "0.00026316", "0.00026188", "0.00179702"),
    371: ("19.77630338354189", "0.00242099", "0.00036387", "0.00684980"),
    411: ("20.77630338359189", "0.00213253", "0.00213253", "0.00057586"),
    417: ("20.89714304482199", "0.00320545", "0.00316106", "0.00382990"),
    461: ("21.93200195958677", "0.00347000", "0.00203064", "0.00141117"),
    462: ("21.94797234414137", "0.00218022", "0.00209456", "0.00136103"),
    542: ("23.77839975753503", "0.00318377", "0.00107204", "0.00224631"),
    605: ("25", "0.00034001", "0.00017753", "0.00053405"),
    644: ("25.84607118718484", "0.00605812", "0.00011064", "0.00004146"),
    761: ("27.99034517220304", "0.00132440", "0.00042022", "0.00060995"),
    868: ("29.89118559885845", "0.00036314", "0.00036232", "0.00006638"),
    903: ("30.53316928205097", "0.00146682", "0.00143549", "0.00217560"),
    989: ("31.88117708504399", "0.00619426", "0.00084500", "0.00273996"),
    999: ("31.99504316271262", "0.00235424", "0.00109516", "0.00100596"),
}
ISSUE_PAIRS_TOTAL = 3106603
# Sides of public packings that the record on main holds, other than the standing one.
RECORDED = {
    461: ("issue 1369", "10965281304064030010181341/500000000000000000000000"),
    605: ("issue 1362", "12499918759864702892300823/500000000000000000000000"),
    999: (
        "issue 1278, third pass",
        (
            "3199378408652412977075243831405760762192442824464593119252576617081408068147"
            "/100000000000000000000000000000000000000000000000000000000000000000000000000"
        ),
    ),
}
# The claim-only Kaggle score the manifest carries at 605 (Cats and boxes, 2026-10-29).
MANIFEST_KAGGLE = {605: "24.99912593654495"}
COMPARISON = {461: "issue1369", 999: "issue1278"}
T189 = {
    342: "13505979727081420240143041327/712163911851000000000000000",
    461: (
        "4815728038236625594119195870229537391060756184031012912605279819357"
        "/219163872303991689276056426799981765896492324486478500000000000000"
    ),
    542: "5532991125316051254254297371/232201273560500000000000000",
}


def exact_decimal(value: F, limit: int = 120) -> tuple[str, bool]:
    """The decimal expansion, and whether it terminates within `limit` places."""
    sign = "-" if value < 0 else ""
    value = abs(value)
    whole, rest = divmod(value.numerator, value.denominator)
    digits: list[str] = []
    while rest and len(digits) < limit:
        rest *= 10
        digit, rest = divmod(rest, value.denominator)
        digits.append(str(digit))
    text = f"{sign}{whole}" + ("." + "".join(digits) if digits else "")
    return text, rest == 0


def shown(value: F, places: int = 30) -> str:
    """The expansion cut (not rounded) at `places`, with an ellipsis when cut."""
    text, _ = exact_decimal(value, 400)
    whole, _, digits = text.partition(".")
    if len(digits) <= places:
        return f"`{text}`"
    return f"`{whole}.{digits[:places]}`…"


def ceil_at(value: F, places: int) -> F:
    scale = 10**places
    return F(-((-value.numerator * scale) // value.denominator), scale)


def nearest_at(value: F, places: int) -> F:
    scale = 10**places
    return F(
        (2 * value.numerator * scale + value.denominator) // (2 * value.denominator), scale
    )


def rounding(value: F, stated: str, places: int) -> str:
    """Which rounding of `value` at `places` the stated figure is."""
    target = F(stated)
    floor = F((value.numerator * 10**places) // value.denominator, 10**places)
    names = []
    if nearest_at(value, places) == target:
        names.append("nearest")
    if ceil_at(value, places) == target:
        names.append("ceiling")
    if floor == target:
        names.append("floor")
    return "/".join(names) if names else f"none (off by {float(target - value):.3e})"


def sci(value: F | float | str | None) -> str:
    if value is None:
        return "—"
    number = float(F(value)) if isinstance(value, str) else float(value)
    if number == 0:
        return "0"
    mantissa, exponent = f"{number:.3e}".split("e")
    return f"${mantissa} \\times 10^{{{int(exponent)}}}$"


def load(out: Path, name: str) -> dict[str, Any]:
    return json.loads((out / f"{name}.json").read_text(encoding="utf-8"))


def identity_row(pair: dict[str, Any]) -> dict[str, Any]:
    """The fields the review of issues 1359 to 1372 tabulated, from the same receipt keys."""
    nearest, assignment, centred = pair["nearest_centre"], pair["assignment"], pair["centred"]
    return {
        "against": pair["against"],
        "pairs_square_for_square_under_a_symmetry": nearest["one_to_one"],
        "symmetry": assignment["symmetry"],
        "moved_beyond_0.1": assignment["moved_beyond"]["1e-1"],
        "moved_beyond_0.01": assignment["moved_beyond"]["1e-2"],
        "moved_beyond_0.001": assignment["moved_beyond"]["1e-3"],
        "largest_move": assignment["largest_move"],
        "rms_move_centred": centred["rms_move"],
        "turned_beyond_1_degree": centred["turned_beyond_1_degree"],
    }


def contraction_row(receipt: dict[str, Any]) -> dict[str, Any]:
    against = receipt["against"]
    return {
        "base": receipt["certificate"]["label"],
        "base_sha256": receipt["certificate"]["sha256"],
        "base_side": receipt["side"],
        "base_margin": receipt["margin"],
        "base_margin_float": receipt["margin_float"],
        "base_one_minus_lambda_star": receipt["one_minus_lambda_star"],
        "base_contracted_side_decimal_30": exact_decimal(F(receipt["contracted_side"]), 30)[0],
        "gain": against["gain"],
        "gain_decimal": exact_decimal(F(against["gain"]))[0],
        "gain_over_margin": against["gain_over_margin"],
        "within_margin": against["within_margin"],
    }


def read_log(path: Path) -> tuple[str, dict[str, Any]]:
    text = path.read_text(encoding="utf-8")
    return text.splitlines()[0], json.loads(text[text.index("{") :])


def issue_columns(n: int, side: F, old: F, note: str | None) -> dict[str, Any]:
    value, below, public, kaggle = ISSUE_TABLE[n]
    row: dict[str, Any] = {
        "issue_squaremath_value": value,
        "issue_squaremath_value_is": rounding(old, value, 14),
        "issue_below_squaremath_by": below,
        "issue_below_squaremath_by_is": rounding(old - side, below, 8),
        "issue_below_public_by": public,
        "issue_implied_public_side": str(ceil_at(side, 12) + F(public)),
        "issue_implied_public_side_less_standing": (
            f"{float(ceil_at(side, 12) + F(public) - old):.3e}"
        ),
        "issue_above_kaggle_by": kaggle,
        "issue_implied_kaggle_score": str(ceil_at(side, 12) - F(kaggle)),
    }
    if public == below:
        row["public_checked_against"] = "the standing side"
        row["issue_below_public_by_is"] = rounding(old - side, public, 8)
    elif n in RECORDED:
        label, recorded = RECORDED[n]
        row["public_checked_against"] = label
        row["recorded_public_side"] = recorded
        row["gain_over_recorded_public_side"] = exact_decimal(F(recorded) - side)[0]
        row["issue_below_public_by_is"] = rounding(F(recorded) - side, public, 8)
    else:
        row["public_checked_against"] = None
        row["issue_below_public_by_is"] = "not checkable: main records no such side"
    if n in MANIFEST_KAGGLE:
        row["manifest_claim_only_note"] = note
        row["issue_above_kaggle_by_is"] = rounding(side - F(MANIFEST_KAGGLE[n]), kaggle, 8)
    else:
        row["issue_above_kaggle_by_is"] = "not checkable: the manifest carries no score"
    return row


def row_for(
    subject: dict[str, Any], out: Path, manifest: dict[int, Any], logs: Path
) -> dict[str, Any]:
    n = subject["n"]
    tag = f"n{n:04d}"
    r1 = load(out, f"route1-sqpack-{tag}")
    r2 = load(out, f"route2-cleanroom-{tag}")
    standing = load(out, f"standing-comparison-{tag}")
    controls_path = out / f"controls-{tag}.json"
    controls = load(out, f"controls-{tag}") if controls_path.exists() else None
    own = load(out, f"contraction-own-{tag}")
    identity = load(out, f"identity-{tag}")
    neighbours = load(out, "neighbours")[str(n)]
    entry = manifest[n]
    side, old = F(r1["side"]), F(standing["side"])
    gain = old - side
    pin, witness = r2["pin"], r2["witness_center_basis_via_pyyaml"]
    header, log = read_log(logs / f"n{n}.log")
    row: dict[str, Any] = {
        "issue": subject["issue"],
        "n": n,
        "side": r1["side"],
        "side_decimal": exact_decimal(side)[0],
        "side_decimal_terminates": exact_decimal(side)[1],
        "side_decimal_places": len(exact_decimal(side)[0].partition(".")[2]),
        "claimed12": subject["claimed12"],
        "claimed_is_exact_ceil12": r1["claimed_is_exact_ceil12"],
        "route1_pass": r1["valid"],
        "route2_pin_pass": pin["valid"],
        "route2_witness_pass": witness["valid"],
        "routes_agree_exactly": r1["routes_agree_exactly"],
        "encodings_same_corners_in_file_order": r1["encodings_same_corners_in_file_order"],
        "loader_as_submitted": r1["loader_as_submitted"],
        "witness_id": r1["witness_id"],
        "claim_as_submitted": r1["claim_as_submitted"],
        "source_as_submitted": r1["source_as_submitted"],
        "pairs": r1["pairs_tested"],
        "touching_pairs": r1["touching_pairs"],
        "container_contacts": r1["container_contacts"],
        "least_wall_clearance": r1["minimum_containment_clearance"],
        "least_pair_gap": r1["minimum_best_pair_gap"],
        "least_pair_gap_float": f"{float(F(r1['minimum_best_pair_gap'])):.6e}",
        "route2_method_ab_disagreements": pin["method_ab_disagreements"],
        "pin_denominator": pin["notes"]["common_denominator"],
        "controls_run": controls is not None,
        "controls_as_expected": None if controls is None else controls["as_expected"],
        "controls_total": None if controls is None else controls["controls_total"],
        "witness_path": subject["witness"],
        "witness_bytes": r1["bytes"],
        "witness_sha256": r1["sha256"],
        "pin_path": subject["pin"],
        "pin_bytes": pin["bytes"],
        "pin_sha256": pin["sha256"],
        "own_margin": own["margin"],
        "own_margin_float": own["margin_float"],
        "own_one_minus_lambda_star": own["one_minus_lambda_star"],
        "own_contracted_side_decimal_30": exact_decimal(F(own["contracted_side"]), 30)[0],
        "standing_witness_id": standing["standing_witness_id"],
        "standing_sha256": standing["sha256"],
        "standing_receipt_match": standing["receipt_match"],
        "standing_route1_valid": standing["route1_valid"],
        "standing_route2_valid": standing["route2_valid"],
        "standing_routes_agree_exactly": standing["routes_agree_exactly"],
        "standing_touching_pairs": standing["touching_pairs"],
        "standing_side": standing["side"],
        "standing_decimal": exact_decimal(old)[0],
        "standing_terminates": exact_decimal(old)[1],
        "standing_holder": entry.get("author"),
        "standing_source": entry.get("source_name"),
        "standing_source_date": entry.get("source_date"),
        "standing_claim_only_note": entry.get("claim_only_note"),
        "t189_side_less_standing": (
            exact_decimal(F(T189[n]) - old, 12)[0] if n in T189 else None
        ),
        "gain_exact": str(gain),
        "gain_decimal": exact_decimal(gain)[0],
        "gain_terminates": exact_decimal(gain)[1],
        "new_strictly_below_standing": standing["new_strictly_below_standing"],
        **issue_columns(n, side, old, entry.get("claim_only_note")),
        "option_d_against_standing": contraction_row(load(out, f"contraction-{tag}")),
        "identity": [identity_row(pair) for pair in identity["pairs"]],
        "tilts": identity["tilts"]["issue1395"],
        "standing_tilts": identity["tilts"]["standing"],
        "standing_at_n_minus_1_above_new": neighbours["standing_at_n_minus_1_above_new"],
        "standing_at_n_plus_1_below_new": neighbours["standing_at_n_plus_1_below_new"],
        "source_log_header": header,
        "source_log_agrees_with_route1": bool(
            log["verification_passed"]
            and F(log["side"]) == side
            and log["pairs_tested"] == r1["pairs_tested"]
            and F(log["minimum_best_pair_gap"]) == F(r1["minimum_best_pair_gap"])
            and F(log["minimum_containment_clearance"])
            == F(r1["minimum_containment_clearance"])
            and log["id"] == r1["witness_id"]
        ),
    }
    if n in COMPARISON:
        label = COMPARISON[n]
        row["option_d_against_earlier"] = contraction_row(
            load(out, f"contraction-{label}-{tag}")
        )
    return row


def lineage(out: Path) -> list[dict[str, Any]]:
    rows = []
    for path in sorted(out.glob("parent-*.json")):
        d = json.loads(path.read_text(encoding="utf-8"))
        capped, plain = d["best_capped"], d["best"]
        rows.append(
            {
                "receipt": path.name,
                "small": d["small"],
                "large": d["large"],
                "m": d["m"],
                "n": d["n"],
                "side_difference": d["side_difference"],
                "k": d["k"],
                "tilted_of_small": d["tilted_of_small"],
                "tilted_of_large": d["tilted_of_large"],
                "symmetry": d["best_symmetry_capped"],
                "within_0.05": capped["within"]["0.05"],
                "within_0.1": capped["within"]["0.1"],
                "within_0.25": capped["within"]["0.25"],
                "within_0.1_and_1_degree": capped["within_0.1_and_1_degree"],
                "tilted_within_0.1_and_1_degree": capped["tilted_within_0.1_and_1_degree"],
                "tilted_within_0.1_and_5_degrees": capped["tilted_within_0.1_and_5_degrees"],
                "median": capped["median"],
                "plain_within_0.1": plain["within"]["0.1"],
                "plain_tilted_within_0.1_and_5_degrees": plain[
                    "tilted_within_0.1_and_5_degrees"
                ],
                "shared_shift_within_0.1": plain["shared_shift"]["within"]["0.1"],
                "shared_shift_tilted_within_0.1_and_5_degrees": plain["shared_shift"][
                    "tilted_within_0.1_and_5_degrees"
                ],
            }
        )
    return rows


def table(title: str, header: list[str], align: str, body: list[list[str]]) -> None:
    rule = {"l": "---", "r": "---:"}
    lines = [f"## {title}", "", "| " + " | ".join(header) + " |"]
    lines.append("| " + " | ".join(rule[c] for c in align) + " |")
    lines += ["| " + " | ".join(cells) + " |" for cells in body]
    sys.stdout.write("\n".join(lines) + "\n\n")


def flag(value: object, true: str = "pass", false: str = "FAIL") -> str:
    return "—" if value is None else (true if value else false)


def emit(rows: list[dict[str, Any]], parents: list[dict[str, Any]]) -> None:
    body = []
    for r in rows:
        route2 = r["route2_pin_pass"] and r["route2_witness_pass"] and r["routes_agree_exactly"]
        option_d = r["option_d_against_standing"]
        body.append(
            [
                str(r["n"]),
                shown(F(r["side"]), 24),
                flag(r["claimed_is_exact_ceil12"], "yes", "NO"),
                flag(r["route1_pass"]),
                flag(route2),
                f"`{r['standing_decimal']}`",
                shown(F(r["gain_exact"]), 24),
                f"`{str(option_d['within_margin']).lower()}`",
            ]
        )
    header = ["$n$", "Exact certified side $S_n$", "Issue's side is its 12-place ceiling"]
    header += ["Route 1", "Route 2", "Standing verified side on `main`", "Exact gain"]
    header += ["Option D: `within_margin`"]
    table("summary", header, "rlllllll", body)

    body = [
        [
            str(r["n"]),
            f"`{r['witness_path'].rpartition('/')[2]}`",
            f"{r['witness_bytes']:,}",
            f"`{r['witness_sha256']}`",
            f"`{r['pin_path'].rpartition('/')[2]}`",
            f"{r['pin_bytes']:,}",
            f"`{r['pin_sha256']}`",
        ]
        for r in rows
    ]
    header = ["$n$", "`Witness/v2` file", "Bytes", "SHA-256"]
    header += ["Integer certificate", "Bytes", "SHA-256"]
    table("custody", header, "rlrllrl", body)

    body = [
        [
            str(r["n"]),
            f"$10^{{{len(str(r['pin_denominator'])) - 1}}}$",
            f"{r['pairs']:,}",
            str(r["touching_pairs"]),
            str(r["container_contacts"]),
            sci(r["least_wall_clearance"]),
            sci(r["least_pair_gap"]),
            sci(r["own_one_minus_lambda_star"]),
            sci(r["own_margin_float"]),
            str(r["route2_method_ab_disagreements"]),
            f"{r['controls_as_expected']} of {r['controls_total']}"
            if r["controls_run"]
            else "not run",
        ]
        for r in rows
    ]
    header = ["$n$", "$D$", "Pairs tested", "Touching pairs", "Corner coordinates on a wall"]
    header += ["Least wall clearance", "Least pair gap", "Own contraction $1 - \\lambda^*$"]
    header += ["Own contraction margin", "Method A/B disagreements", "Controls as expected"]
    table("routes and padding", header, "rrrrrrrrrrl", body)

    body = []
    for r in rows:
        option_d, same = r["option_d_against_standing"], r["identity"][0]
        ratio = option_d["gain_over_margin"]
        body.append(
            [
                str(r["n"]),
                str(r["standing_holder"]),
                f"{r['standing_source']}, {r['standing_source_date'] or 'no date'}",
                sci(option_d["base_margin_float"]),
                sci(F(option_d["gain"])),
                sci(F(ratio)) if ratio else "—",
                f"`{str(option_d['within_margin']).lower()}`",
                flag(same["pairs_square_for_square_under_a_symmetry"], "yes", "no"),
                str(same["moved_beyond_0.1"]),
                str(same["moved_beyond_0.01"]),
                str(same["largest_move"]),
            ]
        )
    header = ["$n$", "Holder in the manifest", "Source in the manifest"]
    header += ["Standing contraction margin", "Gain", "Gain over margin", "`within_margin`"]
    header += ["Pairs with the standing packing under a symmetry", "Moved beyond 0.1"]
    header += ["Moved beyond 0.01", "Largest move"]
    table("standing, option D and identity", header, "rllrrrllrrr", body)

    body = []
    for r in rows:
        if "option_d_against_earlier" not in r:
            continue
        option_d, same = r["option_d_against_earlier"], r["identity"][1]
        body.append(
            [
                str(r["n"]),
                option_d["base"],
                shown(F(option_d["base_side"]), 24),
                shown(F(option_d["gain"]), 24),
                sci(option_d["base_margin_float"]),
                sci(F(option_d["gain_over_margin"])),
                f"`{str(option_d['within_margin']).lower()}`",
                flag(same["pairs_square_for_square_under_a_symmetry"], "yes", "no"),
                str(same["moved_beyond_0.1"]),
                str(same["moved_beyond_0.01"]),
                str(same["largest_move"]),
            ]
        )
    header = ["$n$", "Earlier certificate", "Its exact side", "Exact gain over it"]
    header += ["Its contraction margin", "Gain over margin", "`within_margin`"]
    header += ["Pairs with it under a symmetry", "Moved beyond 0.1", "Moved beyond 0.01"]
    header += ["Largest move"]
    table("earlier pending certificates", header, "rlllrrllrrr", body)

    body = [
        [
            str(r["n"]),
            f"`{r['issue_squaremath_value']}`: {r['issue_squaremath_value_is']}",
            f"`{r['issue_below_squaremath_by']}`: {r['issue_below_squaremath_by_is']}",
            f"`{r['issue_below_public_by']}`: {r['issue_below_public_by_is']}",
            str(r["public_checked_against"] or "—"),
            r["issue_implied_public_side_less_standing"],
            f"`{r['issue_above_kaggle_by']}`: {r['issue_above_kaggle_by_is']}",
        ]
        for r in rows
    ]
    header = ["$n$", "SquareMath value (14 places of the standing side)"]
    header += ["Below SquareMath by (8 places of the exact gain)"]
    header += ["Below the best public coordinates by", "Checked against"]
    header += ["Implied public side less the standing side", "Above the best Kaggle score by"]
    table("the issue's columns", header, "rlllllr", body)

    body = [
        [
            r["small"],
            r["large"],
            str(r["m"]),
            str(r["n"]),
            f"{r['side_difference']:.4f}",
            str(r["k"]),
            r["symmetry"],
            str(r["within_0.1"]),
            str(r["within_0.1_and_1_degree"]),
            f"{r['tilted_within_0.1_and_5_degrees']} of {r['tilted_of_small']}",
            f"{r['median']:.4f}",
            str(r["shared_shift_within_0.1"]),
        ]
        for r in parents
    ]
    header = ["Fewer squares", "More squares", "$m$", "$n$", "$b - a$", "$k$", "Symmetry"]
    header += ["Pairs within 0.1", "and within 1 degree", "Tilted, within 0.1 and 5 degrees"]
    header += ["Median distance", "Within 0.1 with one shared shift"]
    table("lineage across counts", header, "llrrrrlrrrrr", body)


def main() -> int:
    subjects_path, out, manifest_path, logs = (Path(arg) for arg in sys.argv[1:5])
    spec = json.loads(subjects_path.read_text(encoding="utf-8"))
    entries = json.loads(manifest_path.read_text(encoding="utf-8"))["entries"]
    manifest = {entry["n"]: entry for entry in entries}
    rows = [row_for(subject, out, manifest, logs) for subject in spec["subjects"]]
    parents = lineage(out)
    pairs = sum(row["pairs"] for row in rows)
    summary = {
        "program": "r1395_tables.py",
        "sources": spec["sources"],
        "pairs_total": pairs,
        "issue_pairs_total": ISSUE_PAIRS_TOTAL,
        "issue_pairs_total_matches": pairs == ISSUE_PAIRS_TOTAL,
        "controls_counts": [row["n"] for row in rows if row["controls_run"]],
        "controls_as_expected": sum(row["controls_as_expected"] or 0 for row in rows),
        "controls_total": sum(row["controls_total"] or 0 for row in rows),
        "rows": rows,
        "lineage": parents,
    }
    (out / "summary.json").write_text(json.dumps(summary, indent=1) + "\n", encoding="utf-8")
    emit(rows, parents)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
