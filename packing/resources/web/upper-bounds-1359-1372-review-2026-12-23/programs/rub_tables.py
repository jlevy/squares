#!/usr/bin/env python3
"""One row per count from the receipts: out/summary.json and the review's tables.

Written by lane-rub after the frozen programs had run. It reads receipts only and
decides nothing: every figure it prints is a field of a receipt, or the exact decimal
expansion of one.

    python3 -I rub_tables.py SUBJECTS OUT_DIR > tables.md
"""

from __future__ import annotations

import json
import sys
from fractions import Fraction
from pathlib import Path
from typing import Any

F = Fraction


def exact_decimal(value: F, limit: int = 60) -> tuple[str, bool]:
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


def sci(value: F | float | None) -> str:
    if value is None:
        return "—"
    number = float(value)
    if number == 0:
        return "0"
    mantissa, exponent = f"{number:.3e}".split("e")
    return f"${mantissa} \\times 10^{{{int(exponent)}}}$"


def load(out: Path, name: str, n: int) -> dict[str, Any] | None:
    path = out / f"{name}-n{n:04d}.json"
    return json.loads(path.read_text(encoding="utf-8")) if path.is_file() else None


def table(title: str, header: list[str], align: str, body: list[list[str]]) -> None:
    rule = {"l": "---", "r": "---:"}
    lines = [f"## {title}", "", "| " + " | ".join(header) + " |"]
    lines.append("| " + " | ".join(rule[c] for c in align) + " |")
    lines += ["| " + " | ".join(cells) + " |" for cells in body]
    sys.stdout.write("\n".join(lines) + "\n\n")


def code(text: str | None, *, ends: bool | None = True) -> str:
    return "—" if text is None else f"`{text}`" + ("" if ends else "…")


def flag(value: object, true: str = "pass", false: str = "FAIL") -> str:
    return "—" if value is None else (true if value else false)


def emit(rows: list[dict[str, Any]]) -> None:
    body = []
    for r in rows:
        route2 = r["route2_pin_pass"] and r["route2_witness_pass"] and r["routes_agree_exactly"]
        known = bool(r["standing_side"])
        within = r.get("within_margin")
        body.append(
            [
                f"#{r['issue']}",
                str(r["n"]),
                code(r["side_decimal"], ends=r["side_decimal_terminates"]),
                flag(r["route1_pass"]),
                flag(route2),
                code(r["standing_decimal"], ends=r["standing_terminates"])
                if known
                else "algebraic",
                code(r["gain_decimal"], ends=r["gain_terminates"]) if known else "enclosed",
                "derived" if within is None else f"`{str(within).lower()}`",
            ]
        )
    header = ["Issue", "$n$", "Exact certified side $S_n$", "Route 1", "Route 2"]
    header += ["Standing side on `main`", "Exact gain", "Option D: `within_margin`"]
    table("summary", header, "rrllllll", body)

    body = [
        [
            f"#{r['issue']}",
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
    header = ["Issue", "$n$", "`Witness/v2` file", "Bytes", "SHA-256"]
    header += ["Integer certificate", "Bytes", "SHA-256"]
    table("custody", header, "rrlrllrl", body)

    body = [
        [
            str(r["n"]),
            f"{r['pairs']:,}",
            str(r["touching_pairs"]),
            str(r["container_contacts"]),
            sci(F(r["least_wall_clearance"])),
            sci(F(r["least_pair_gap"])),
            str(r["route2_method_ab_disagreements"]),
            flag(r["claimed_is_exact_ceil12"], "yes", "NO"),
            f"{r['controls_as_expected']} of {r['controls_total']}",
        ]
        for r in rows
    ]
    header = ["$n$", "Pairs tested", "Touching pairs", "Corner coordinates on a wall"]
    header += ["Least wall clearance", "Least pair gap", "Method A/B disagreements"]
    header += ["Issue's side is the exact 12-place ceiling", "Controls as expected"]
    table("routes", header, "rrrrrrrll", body)

    body = []
    for r in rows:
        ratio, within = r.get("gain_over_margin"), r.get("within_margin")
        body.append(
            [
                str(r["n"]),
                r["standing_holder"] or "—",
                f"{r['standing_source'] or '—'}, {r['standing_source_date'] or 'no date'}",
                sci(r.get("standing_margin_float")),
                sci(F(r["gain_exact"])) if r["gain_exact"] else "—",
                sci(F(ratio)) if ratio else "—",
                "—" if within is None else f"`{str(within).lower()}`",
                flag(r.get("identity_one_to_one"), "yes", "no"),
                str(r.get("identity_moved_beyond_0.1", "—")),
                str(r.get("identity_moved_beyond_0.01", "—")),
                str(r.get("identity_largest_move", "—")),
            ]
        )
    header = ["$n$", "Holder in the manifest", "Source in the manifest"]
    header += ["Standing contraction margin", "Gain", "Gain over margin", "`within_margin`"]
    header += ["Pairs with the standing packing under a symmetry", "Moved beyond 0.1"]
    header += ["Moved beyond 0.01", "Largest move"]
    table("standing", header, "rllrrrllrrr", body)


def main() -> int:
    spec = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    out = Path(sys.argv[2])
    neighbours = json.loads((out / "neighbours.json").read_text(encoding="utf-8"))
    rows: list[dict[str, Any]] = []
    for subject in sorted(spec["subjects"], key=lambda s: (s["issue"], s["n"])):
        n = subject["n"]
        r1, r2 = load(out, "route1-sqpack", n), load(out, "route2-cleanroom", n)
        st, ct = load(out, "standing-comparison", n), load(out, "controls", n)
        cm, ident = load(out, "contraction", n), load(out, "identity", n)
        if not (r1 and r2 and st and ct):
            message = f"receipts missing at {n}"
            raise SystemExit(message)
        side = F(r1["side"])
        side_text, side_ends = exact_decimal(side)
        row: dict[str, Any] = {
            "issue": subject["issue"],
            "account": subject["account"],
            "n": n,
            "witness_path": subject["witness"],
            "witness_bytes": r1["bytes"],
            "witness_sha256": r1["sha256"],
            "pin_path": subject["pin"],
            "pin_bytes": r2["pin"]["bytes"],
            "pin_sha256": r2["pin"]["sha256"],
            "witness_id": r1.get("witness_id"),
            "claim_as_submitted": r1.get("claim_as_submitted"),
            "route1_pass": r1["valid"],
            "route2_pin_pass": r2["pin"]["valid"],
            "route2_witness_pass": r2["witness_center_basis_via_pyyaml"]["valid"],
            "routes_agree_exactly": r1["routes_agree_exactly"],
            "encodings_equal": r1["encodings_same_corners_in_file_order"],
            "side": r1["side"],
            "side_decimal": side_text,
            "side_decimal_terminates": side_ends,
            "claimed12": subject["claimed12"],
            "claimed_is_exact_ceil12": r1["claimed_is_exact_ceil12"],
            "pairs": r1["pairs_tested"],
            "touching_pairs": r1["touching_pairs"],
            "container_contacts": r1["container_contacts"],
            "least_wall_clearance": r1["minimum_containment_clearance"],
            "least_pair_gap": r1["minimum_best_pair_gap"],
            "route2_method_ab_disagreements": r2["pin"]["method_ab_disagreements"],
            "route1_seconds": r1["seconds"],
            "standing_holder": neighbours[str(n)]["manifest_author"],
            "standing_source": neighbours[str(n)]["manifest_source_name"],
            "standing_source_date": neighbours[str(n)]["manifest_source_date"],
            "standing_sha256": st["sha256"],
            "standing_receipt_match": st["receipt_match"],
            "standing_route1": st["route1_valid"],
            "standing_route2": st["route2_valid"],
            "standing_side": st["side"],
            "gain_exact": st["gain_exact"],
            "controls_as_expected": ct["as_expected"],
            "controls_total": ct["controls_total"],
            "k5_route2_least_pair_gap": ct["controls"]["K5_scale_1e-9"][
                "route2_least_pair_gap"
            ],
            "stated_parent": subject["stated_parent"],
        }
        if st["side"]:
            row["standing_decimal"], row["standing_terminates"] = exact_decimal(
                F(st["side"]), 40
            )
            row["gain_decimal"], row["gain_terminates"] = exact_decimal(F(st["gain_exact"]), 50)
        if cm:
            against = cm["against"]
            row |= {
                "standing_margin": cm["margin"],
                "standing_margin_float": cm["margin_float"],
                "gain_over_margin": against["gain_over_margin"],
                "within_margin": against["within_margin"],
            }
        if ident:
            pair = ident["pairs"][0]
            row |= {
                "identity_one_to_one": pair["nearest_centre"]["one_to_one"],
                "identity_moved_beyond_0.1": pair["assignment"]["moved_beyond"]["1e-1"],
                "identity_moved_beyond_0.01": pair["assignment"]["moved_beyond"]["1e-2"],
                "identity_largest_move": pair["assignment"]["largest_move"],
                "identity_turned_beyond_1_degree": pair["centred"]["turned_beyond_1_degree"],
            }
        rows.append(row)
    (out / "summary.json").write_text(json.dumps(rows, indent=1) + "\n", encoding="utf-8")

    emit(rows)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
