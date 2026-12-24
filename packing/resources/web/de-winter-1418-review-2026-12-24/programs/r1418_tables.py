#!/usr/bin/env python3
"""One row per count from the receipts: out/summary.json and the review's tables.

Written by lane-r1418 after the frozen programs had started, from r1395_tables.py of the
de-winter-1395-review-2026-12-23 packet. It reads receipts, the partition's manifest and
the source's seventeen logs of this repository's verifier, which are data. It decides
nothing about a packing: every figure is a field of a receipt, the exact decimal
expansion of one, or a comparison of the issue's own table with a receipt.

    python3 -I r1418_tables.py SUBJECTS OUT_DIR MANIFEST SOURCE_LOG_DIR > tables.md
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
    342: ("18.964300865064335", "0.00205688", "0.00179372", "0.00000330"),
    370: ("19.75320486044569", "0.00036028", "0.00036028", "0.00276887"),
    405: ("20.63394606893213", "0.00263948", "0.00040056", "0.00113869"),
    409: ("20.739455513052675", "0.00139831", "0.00139831", "equal"),
    461: ("21.932001959586767", "0.00488117", "0.00141117", "equal"),
    553: ("23.96147529722699", "0.00352535", "0.00352535", "0.00085366"),
    582: ("24.62901910273676", "0.00232750", "0.00068322", "0.00454164"),
    635: ("25.70110928494377", "0.00130968", "0.00130968", "0.00334204"),
    640: ("25.784097109168574", "0.00330639", "0.00330639", "0.00263840"),
    643: ("25.829462439663573", "0.00319217", "0.00142430", "0.00249109"),
    736: ("27.631618842448606", "0.00492724", "0.00068322", "0.00322969"),
    759: ("27.96996092424815", "0.00415150", "0.00141206", "0.00346666"),
    794: ("28.68110714118598", "0.00970289", "0.00242278", "0.00451468"),
    918: ("30.771766993790227", "0.00062266", "0.00062266", "0.00310156"),
    919: ("30.787417023443535", "0.00510425", "0.00347842", "0.00220411"),
    970: ("31.634827780376487", "0.00090339", "0.00024462", "0.00797756"),
    975: ("31.70486318741104", "0.00313989", "0.00017786", "0.00213258"),
}
ISSUE_PAIRS_TOTAL = 3992205
# Earlier certificates of the same count that this lane measured, by receipt label.
COMPARISON: dict[int, list[str]] = {342: ["issue1395"], 461: ["issue1395", "issue1369"]}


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


def recorded_sides(n: int, spec: dict[str, Any], out: Path) -> list[tuple[str, F, bool]]:
    """Sides of other reports at the count that the record on main holds: label, side, exact."""
    rows: list[tuple[str, F, bool]] = []
    for label in COMPARISON.get(n, []):
        receipt = load(out, f"contraction-{label}-n{n:04d}")
        rows.append((label.replace("issue", "issue "), F(receipt["side"]), True))
    rows += [
        (
            f"{e['label'].replace('issue', 'issue ')}, side on record",
            F(e["recorded_side"]),
            True,
        )
        for e in spec["earlier_certificates"].get(str(n), [])
        if "recorded_side" in e
    ]
    if str(n) in spec["issue1281_stated"]:
        rows.append(("issue 1281, stated figure", F(spec["issue1281_stated"][str(n)]), False))
    return rows


def issue_columns(n: int, side: F, old: F, others: list[tuple[str, F, bool]]) -> dict[str, Any]:
    value, below, public, kaggle = ISSUE_TABLE[n]
    places = len(value.partition(".")[2])
    row: dict[str, Any] = {
        "issue_squaremath_value": value,
        "issue_squaremath_value_places": places,
        "issue_squaremath_value_is": rounding(old, value, places),
        "issue_squaremath_value_less_standing": f"{float(F(value) - old):.3e}",
        "issue_below_squaremath_by": below,
        "issue_below_squaremath_by_is": rounding(old - side, below, 8),
        "issue_below_public_by": public,
        "issue_implied_public_side": str(ceil_at(side, 12) + F(public)),
        "issue_implied_public_side_less_standing": (
            f"{float(ceil_at(side, 12) + F(public) - old):.3e}"
        ),
        "issue_above_kaggle_by": kaggle,
        "issue_implied_kaggle_score": (
            str(ceil_at(side, 12)) if kaggle == "equal" else str(ceil_at(side, 12) - F(kaggle))
        ),
        "issue_above_kaggle_by_is": "stated, not checked: the manifest carries no score",
        "other_reports": [
            {
                "report": label,
                "its_side_decimal_30": exact_decimal(other, 30)[0],
                "its_side_exact": exact,
                "new_side_is_lower": side < other,
                "its_side_less_new_side": exact_decimal(other - side, 30)[0],
                "issue_below_public_by_is": rounding(other - side, public, 8),
            }
            for label, other, exact in others
        ],
    }
    row["public_checked_against"] = None
    row["issue_below_public_by_is"] = "stated, not checked: main records no such side"
    if public == below:
        row["public_checked_against"] = "the standing side"
        row["issue_below_public_by_is"] = rounding(old - side, public, 8)
    for label, other, _ in others:
        match = rounding(other - side, public, 8)
        if not match.startswith("none"):
            row["public_checked_against"] = label
            row["issue_below_public_by_is"] = match
            break
    return row


def row_for(
    subject: dict[str, Any],
    spec: dict[str, Any],
    out: Path,
    manifest: dict[int, Any],
    logs: Path,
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
    extent = load(out, f"extent-{tag}")
    neighbours = load(out, "neighbours")[str(n)]
    entry = manifest[n]
    side, old = F(r1["side"]), F(standing["side"])
    gain = old - side
    pin, witness = r2["pin"], r2["witness_center_basis_via_pyyaml"]
    header, log = read_log(logs / f"n{n}.log")
    t189 = spec["t189_beyond_horizon"].get(str(n))
    row: dict[str, Any] = {
        "issue": subject["issue"],
        "n": n,
        "side": r1["side"],
        "side_decimal": exact_decimal(side)[0],
        "side_decimal_terminates": exact_decimal(side)[1],
        "side_decimal_places": len(exact_decimal(side)[0].partition(".")[2]),
        "claimed12": subject["claimed12"],
        "claimed_is_exact_ceil12": r1["claimed_is_exact_ceil12"],
        "count_route1": r1["n"],
        "count_route2_pin": pin.get("n"),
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
        "enclosing_side_as_placed": extent["enclosing_side_as_placed"],
        "slack_side_less_enclosing": extent["slack_side_less_enclosing"],
        "side_is_least_enclosing_side_as_placed": extent[
            "side_is_least_enclosing_side_as_placed"
        ],
        "enclosing_ceil12_equals_side_ceil12": extent["enclosing_ceil12"]
        == extent["side_ceil12"],
        "upright_squares_t_zero": extent["upright_squares_t_zero"],
        "corner_coordinates_on_low_walls": extent["corner_coordinates_on_wall_low_x"]
        + extent["corner_coordinates_on_wall_low_y"],
        "corner_coordinates_on_high_walls": extent["corner_coordinates_on_wall_high_x"]
        + extent["corner_coordinates_on_wall_high_y"],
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
            None if t189 is None else exact_decimal(F(t189) - old, 12)[0]
        ),
        "gain_exact": str(gain),
        "gain_decimal": exact_decimal(gain)[0],
        "gain_terminates": exact_decimal(gain)[1],
        "new_strictly_below_standing": standing["new_strictly_below_standing"],
        **issue_columns(n, side, old, recorded_sides(n, spec, out)),
        "option_d_against_standing": contraction_row(load(out, f"contraction-{tag}")),
        "option_d_against_earlier": [
            contraction_row(load(out, f"contraction-{label}-{tag}"))
            for label in COMPARISON.get(n, [])
        ],
        "identity": [identity_row(pair) for pair in identity["pairs"]],
        "tilts": identity["tilts"]["issue1418"],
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
                "within_0.01": capped["within"]["0.01"],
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
            f"{r['corner_coordinates_on_low_walls']}; {r['corner_coordinates_on_high_walls']}",
            sci(r["slack_side_less_enclosing"]),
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
    header = ["$n$", "$D$", "Pairs tested", "Touching pairs"]
    header += ["Corner coordinates on the low walls; on the high walls"]
    header += ["Stated side less the enclosing side", "Least pair gap"]
    header += ["Own contraction $1 - \\lambda^*$"]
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
        for option_d, same in zip(
            r["option_d_against_earlier"], r["identity"][1:], strict=True
        ):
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
    table("earlier certificates measured", header, "rlllrrllrrr", body)

    body = [
        [
            str(r["n"]),
            o["report"],
            f"`{o['its_side_decimal_30']}`",
            "new" if o["new_side_is_lower"] else "OTHER",
            f"`{o['its_side_less_new_side']}`",
            o["issue_below_public_by_is"],
        ]
        for r in rows
        for o in r["other_reports"]
    ]
    header = ["$n$", "Other report", "Its side (30 places)", "Lower", "Its side less the new"]
    header += ["The issue's public figure is this difference, rounded"]
    table("other reports at the same count", header, "rlllll", body)

    body = [
        [
            str(r["n"]),
            (
                f"`{r['issue_squaremath_value']}`: {r['issue_squaremath_value_is']}"
                f" at {r['issue_squaremath_value_places']}"
            ),
            f"`{r['issue_below_squaremath_by']}`: {r['issue_below_squaremath_by_is']}",
            f"`{r['issue_below_public_by']}`: {r['issue_below_public_by_is']}",
            str(r["public_checked_against"] or "—"),
            r["issue_implied_public_side_less_standing"],
            f"`{r['issue_above_kaggle_by']}`",
            flag(r["source_log_agrees_with_route1"], "yes", "NO"),
        ]
        for r in rows
    ]
    header = ["$n$", "SquareMath value (places of the standing side)"]
    header += ["Below SquareMath by (8 places of the exact gain)"]
    header += ["Below the best public coordinates by", "Checked against"]
    header += ["Implied public side less the standing side", "Above the best Kaggle score by"]
    header += ["Shipped log agrees with Route 1"]
    table("the issue's columns", header, "rllllllr", body)

    body = [
        [
            r["small"],
            r["large"],
            str(r["m"]),
            str(r["n"]),
            f"{r['side_difference']:.4f}",
            str(r["k"]),
            r["symmetry"],
            str(r["within_0.01"]),
            str(r["within_0.1"]),
            str(r["within_0.1_and_1_degree"]),
            f"{r['tilted_within_0.1_and_5_degrees']} of {r['tilted_of_small']}",
            f"{r['median']:.4f}",
            str(r["shared_shift_within_0.1"]),
        ]
        for r in parents
    ]
    header = ["Fewer squares", "More squares", "$m$", "$n$", "$b - a$", "$k$", "Symmetry"]
    header += ["Pairs within 0.01", "Pairs within 0.1", "and within 1 degree"]
    header += ["Tilted, within 0.1 and 5 degrees"]
    header += ["Median distance", "Within 0.1 with one shared shift"]
    table("lineage across counts", header, "llrrrrlrrrrrr", body)


def main() -> int:
    subjects_path, out, manifest_path, logs = (Path(arg) for arg in sys.argv[1:5])
    spec = json.loads(subjects_path.read_text(encoding="utf-8"))
    entries = json.loads(manifest_path.read_text(encoding="utf-8"))["entries"]
    manifest = {entry["n"]: entry for entry in entries}
    rows = [row_for(subject, spec, out, manifest, logs) for subject in spec["subjects"]]
    parents = lineage(out)
    pairs = sum(row["pairs"] for row in rows)
    summary = {
        "program": "r1418_tables.py",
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
