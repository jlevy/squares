#!/usr/bin/env python3
"""One row per count from the receipts: out/summary.json and the review's tables.

Written by lane-r1390 after the frozen programs had run. It reads receipts, the
partition's manifest and, where a directory is given, the source's five logs of this
repository's verifier, which are data. It decides nothing about a packing: every figure
is a field of a receipt, the exact decimal expansion of one, or a comparison of the
issue's own table with a receipt.

    python3 -I r1390_tables.py SUBJECTS OUT_DIR MANIFEST [SOURCE_LOG_DIR] > tables.md
"""

from __future__ import annotations

import json
import sys
from fractions import Fraction
from pathlib import Path
from typing import Any

F = Fraction

# The issue's table as read: the "Verified bound" and "Below it by" columns.
ISSUE_TABLE = {
    603: ("24.98147708916273", "0.0004695462"),
    654: ("25.98749193331828", "0.0013695924"),
    707: ("26.99512514543234", "0.0034800360"),
    762: ("28", "0.0044051158"),
    819: ("29", "0.0001727814"),
}
# The later public sides the issue gives for jazivxt's snapshot; not checked here.
ISSUE_LATER_PUBLIC = {
    603: "24.980970606389",
    654: "25.986122340628",
    707: "26.991598959019",
    762: "27.995584727704",
    819: "28.999819039506",
}
ISSUE_PAIRS_TOTAL = 1269517
COMPARISON = {762: "issue1369", 707: "issue1278"}


def exact_decimal(value: F, limit: int = 80) -> tuple[str, bool]:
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


def ceil_at(value: F, places: int) -> F:
    scale = 10**places
    return F(-((-value.numerator * scale) // value.denominator), scale)


def nearest_at(value: F, places: int) -> F:
    scale = 10**places
    return F(
        (2 * value.numerator * scale + value.denominator) // (2 * value.denominator), scale
    )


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


def row_for(
    subject: dict[str, Any], out: Path, manifest: dict[int, Any], logs: Path | None
) -> dict[str, Any]:
    n = subject["n"]
    tag = f"n{n:04d}"
    r1 = load(out, f"route1-sqpack-{tag}")
    r2 = load(out, f"route2-cleanroom-{tag}")
    standing = load(out, f"standing-comparison-{tag}")
    controls = load(out, f"controls-{tag}")
    own = load(out, f"contraction-own-{tag}")
    identity = load(out, f"identity-{tag}")
    neighbours = load(out, "neighbours")[str(n)]
    entry = manifest[n]
    side, old = F(r1["side"]), F(standing["side"])
    gain = old - side
    stated_bound, stated_gain = ISSUE_TABLE[n]
    pin, witness = r2["pin"], r2["witness_center_basis_via_pyyaml"]
    row: dict[str, Any] = {
        "issue": subject["issue"],
        "n": n,
        "side": r1["side"],
        "side_decimal": exact_decimal(side)[0],
        "side_decimal_terminates": exact_decimal(side)[1],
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
        "pairs": r1["pairs_tested"],
        "touching_pairs": r1["touching_pairs"],
        "container_contacts": r1["container_contacts"],
        "least_wall_clearance": r1["minimum_containment_clearance"],
        "least_pair_gap": r1["minimum_best_pair_gap"],
        "least_pair_gap_float": f"{float(F(r1['minimum_best_pair_gap'])):.6e}",
        "route2_method_ab_disagreements": pin["method_ab_disagreements"],
        "pin_denominator": pin["notes"]["common_denominator"],
        "controls_as_expected": controls["as_expected"],
        "controls_total": controls["controls_total"],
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
        "gain_exact": str(gain),
        "gain_decimal": exact_decimal(gain)[0],
        "gain_terminates": exact_decimal(gain)[1],
        "new_strictly_below_standing": standing["new_strictly_below_standing"],
        "issue_verified_bound": stated_bound,
        "issue_verified_bound_is_ceil14_of_standing": ceil_at(old, 14) == F(stated_bound),
        "issue_below_by": stated_gain,
        "issue_below_by_is_nearest10_of_gain": nearest_at(gain, 10) == F(stated_gain),
        "issue_later_public_side_not_checked": ISSUE_LATER_PUBLIC[n],
        "certified_less_later_public_side": exact_decimal(side - F(ISSUE_LATER_PUBLIC[n]))[0],
        "option_d_against_standing": contraction_row(load(out, f"contraction-{tag}")),
        "identity": [identity_row(pair) for pair in identity["pairs"]],
        "tilts": identity["tilts"]["issue1390"],
        "standing_at_n_minus_1_above_new": neighbours["standing_at_n_minus_1_above_new"],
        "standing_at_n_plus_1_below_new": neighbours["standing_at_n_plus_1_below_new"],
    }
    if n in COMPARISON:
        label = COMPARISON[n]
        row["option_d_against_earlier"] = contraction_row(
            load(out, f"contraction-{label}-{tag}")
        )
    if logs is not None:
        log = json.loads((logs / f"squares-{tag}.json").read_text(encoding="utf-8"))
        row["source_log_agrees_with_route1"] = bool(
            log["verification_passed"]
            and F(log["side"]) == side
            and log["pairs_tested"] == r1["pairs_tested"]
            and F(log["minimum_best_pair_gap"]) == F(r1["minimum_best_pair_gap"])
            and F(log["minimum_containment_clearance"])
            == F(r1["minimum_containment_clearance"])
            and log["id"] == r1["witness_id"]
        )
    return row


def table(title: str, header: list[str], align: str, body: list[list[str]]) -> None:
    rule = {"l": "---", "r": "---:"}
    lines = [f"## {title}", "", "| " + " | ".join(header) + " |"]
    lines.append("| " + " | ".join(rule[c] for c in align) + " |")
    lines += ["| " + " | ".join(cells) + " |" for cells in body]
    sys.stdout.write("\n".join(lines) + "\n\n")


def flag(value: object, true: str = "pass", false: str = "FAIL") -> str:
    return "—" if value is None else (true if value else false)


def emit(rows: list[dict[str, Any]]) -> None:
    body = []
    for r in rows:
        route2 = r["route2_pin_pass"] and r["route2_witness_pass"] and r["routes_agree_exactly"]
        option_d = r["option_d_against_standing"]
        body.append(
            [
                str(r["n"]),
                f"`{r['side_decimal']}`",
                flag(r["claimed_is_exact_ceil12"], "yes", "NO"),
                flag(r["route1_pass"]),
                flag(route2),
                f"`{r['standing_decimal']}`",
                f"`{r['gain_decimal']}`",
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
            f"`{r['witness_path']}`",
            f"{r['witness_bytes']:,}",
            f"`{r['witness_sha256']}`",
            f"`{r['pin_path']}`",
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
            f"{r['pairs']:,}",
            str(r["touching_pairs"]),
            str(r["container_contacts"]),
            sci(r["least_wall_clearance"]),
            sci(r["least_pair_gap"]),
            sci(r["own_one_minus_lambda_star"]),
            sci(r["own_margin_float"]),
            str(r["route2_method_ab_disagreements"]),
            f"{r['controls_as_expected']} of {r['controls_total']}",
        ]
        for r in rows
    ]
    header = ["$n$", "Pairs tested", "Touching pairs", "Corner coordinates on a wall"]
    header += ["Least wall clearance", "Least pair gap", "Own contraction $1 - \\lambda^*$"]
    header += ["Own contraction margin", "Method A/B disagreements", "Controls as expected"]
    table("routes and padding", header, "rrrrrrrrrl", body)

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
                f"`{exact_decimal(F(option_d['base_side']))[0]}`",
                f"`{option_d['gain_decimal']}`",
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


def main() -> int:
    subjects_path, out, manifest_path = (Path(arg) for arg in sys.argv[1:4])
    logs = Path(sys.argv[4]) if len(sys.argv) > 4 else None
    spec = json.loads(subjects_path.read_text(encoding="utf-8"))
    entries = json.loads(manifest_path.read_text(encoding="utf-8"))["entries"]
    manifest = {entry["n"]: entry for entry in entries}
    rows = [row_for(subject, out, manifest, logs) for subject in spec["subjects"]]
    pairs = sum(row["pairs"] for row in rows)
    summary = {
        "program": "r1390_tables.py",
        "sources": spec["sources"],
        "pairs_total": pairs,
        "issue_pairs_total": ISSUE_PAIRS_TOTAL,
        "issue_pairs_total_matches": pairs == ISSUE_PAIRS_TOTAL,
        "controls_as_expected": sum(row["controls_as_expected"] for row in rows),
        "controls_total": sum(row["controls_total"] for row in rows),
        "rows": rows,
    }
    (out / "summary.json").write_text(json.dumps(summary, indent=1) + "\n", encoding="utf-8")
    emit(rows)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
