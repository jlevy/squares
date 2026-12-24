#!/usr/bin/env python3
"""The review's verdict table and its two lineage tables, printed from the receipts.

Written by lane-r1418 after the findings were frozen. It formats and decides nothing:
the verdict table is `summary.json`'s rows with one column that says whether every
check of the row passed, and the lineage tables put the frozen figure of each
`parent-*.json` beside the per-symmetry addition of the matching `tilted-*.json`.

    python3 -I r1418_review_tables.py OUT_DIR MANIFEST > review-tables.md
"""

from __future__ import annotations

import json
import sys
from fractions import Fraction
from pathlib import Path
from typing import Any

# (new count, other label, other count, author the issue names or a note)
PINNED = [
    (582, "issue1418", 736, "the new 736 of this issue"),
    (342, "issue1395", 342, "the author's 342 of #1395"),
    (461, "issue1395", 461, "the author's 461 of #1395"),
    (640, "issue1395", 542, "the author's 542 of #1395"),
    (918, "issue1395", 542, "the author's 542 of #1395"),
    (342, "standing", 380, "the record copy of avazaku's 380"),
    (759, "standing", 759, "the record copy of avazaku's 759"),
    (759, "standing", 815, "the record copy of prvsiyan's 815"),
    (794, "standing", 973, "the record copy of avazaku's 973"),
]
NAMED = [
    (342, 381, "jazivxt"),
    (370, 370, "JoeGun (jonathan1506), goodpjw2008"),
    (405, 683, "Donart"),
    (409, 332, "alessandro daldossi"),
    (461, 419, "jazivxt"),
    (553, 506, "samanyu1808"),
    (582, 736, "seddiktrk, jazivxt, JoeGun"),
    (582, 582, "jazivxt, JoeGun"),
    (635, 913, "seddiktrk, samanyu1808"),
    (640, 746, "Kaliden Aiarys"),
    (640, 640, "nilanjansaha123, JoeGun"),
    (643, 643, "jazivxt, JoeGun"),
    (643, 545, "jazivxt, goodpjw2008"),
    (736, 736, "seddiktrk, jazivxt, JoeGun"),
    (759, 705, "jazivxt, JoeGun"),
    (794, 794, "alessandro daldossi, Kaliden Aiarys"),
    (794, 738, "not named: the count of #1362's side"),
    (918, 918, "JoeGun"),
    (919, 746, "Kaliden Aiarys, lightningv08"),
    (919, 919, "jazivxt, prvsiyan"),
    (970, 683, "Donart"),
    (970, 792, "jazivxt, JoeGun, alessandro daldossi"),
    (975, 913, "seddiktrk, samanyu1808"),
    (975, 975, "prvsiyan, goodpjw2008, jazivxt"),
]


def load(path: Path) -> dict[str, Any] | None:
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else None


def table(title: str, header: list[str], align: str, body: list[list[str]]) -> None:
    rule = {"l": "---", "r": "---:"}
    lines = [f"## {title}", "", "| " + " | ".join(header) + " |"]
    lines.append("| " + " | ".join(rule[c] for c in align) + " |")
    lines += ["| " + " | ".join(cells) + " |" for cells in body]
    sys.stdout.write("\n".join(lines) + "\n\n")


def cut(value: str, places: int) -> str:
    whole, _, digits = value.partition(".")
    return f"`{value}`" if len(digits) <= places else f"`{whole}.{digits[:places]}`…"


def pair(out: Path, new: int, kind: str, other: int) -> tuple[str, str, str, str, str, str]:
    """found-of, frozen tilted, addition, grid, k, which is smaller."""
    stem = f"n{new:04d}-{kind}-n{other:04d}"
    frozen = load(out / f"parent-{stem}.json")
    if frozen is None:
        return ("not measured", "—", "—", "—", "—", "—")
    capped = frozen["best_capped"]
    addition = load(out / f"tilted-{stem}.json")
    grid_kind = "grid" if kind == "standing" else f"grid-{kind}"
    grid = load(out / f"parent-n{new:04d}-{grid_kind}-n{other:04d}.json")
    small_is_new = frozen["small"].startswith("issue1418") and not (
        kind == "issue1418" and frozen["m"] != new
    )
    found = f"{capped['within']['0.1']} of {frozen['m']}"
    tilted = f"{capped['tilted_within_0.1_and_5_degrees']} of {frozen['tilted_of_small']}"
    added = "—"
    if addition is not None:
        most = addition["most_tilted_found"]["tilted_within_0.1_and_5_degrees"]
        added = f"{most} of {addition['tilted_of_small']}"
    grid_text = "—" if grid is None else str(grid["best_capped"]["within"]["0.1"])
    which = "the new packing" if small_is_new else "the other packing"
    if frozen["m"] == frozen["n"]:
        which = "same count"
    return (found, tilted, added, grid_text, str(frozen["k"]), which)


def main() -> int:
    out, manifest_path = Path(sys.argv[1]), Path(sys.argv[2])
    summary = json.loads((out / "summary.json").read_text(encoding="utf-8"))
    entries = json.loads(manifest_path.read_text(encoding="utf-8"))["entries"]
    holder = {e["n"]: e["author"] for e in entries}
    other_count = json.loads(
        (out.parent / "programs" / "subjects.json").read_text(encoding="utf-8")
    )["lineage"]["other_count"]

    body = []
    for r in summary["rows"]:
        option_d = r["option_d_against_standing"]
        verified = bool(
            r["route1_pass"]
            and r["route2_pin_pass"]
            and r["route2_witness_pass"]
            and r["routes_agree_exactly"]
            and r["encodings_same_corners_in_file_order"]
            and r["count_route1"] == r["n"] == r["count_route2_pin"]
            and r["claimed_is_exact_ceil12"]
            and r["new_strictly_below_standing"]
            and r["controls_as_expected"] == r["controls_total"] == 5
        )
        body.append(
            [
                str(r["n"]),
                "**verified**" if verified else "**NOT VERIFIED**",
                cut(r["side_decimal"], 24),
                "yes" if r["claimed_is_exact_ceil12"] else "NO",
                "pass" if r["route1_pass"] else "FAIL",
                "pass" if r["route2_pin_pass"] and r["route2_witness_pass"] else "FAIL",
                f"`{r['standing_decimal']}`",
                cut(r["gain_decimal"], 24),
                f"`{str(option_d['within_margin']).lower()}`",
            ]
        )
    header = ["$n$", "Upper bound", "Exact certified side $S_n$"]
    header += ["Issue's side is its 12-place ceiling", "Route 1", "Route 2"]
    header += ["Standing verified side on `main`", "Exact gain", "Option D: `within_margin`"]
    table("verdict", header, "rllllllll", body)

    body = []
    for new, kind, other, what in PINNED:
        found, tilted, added, grid, k, which = pair(out, new, kind, other)
        body.append([str(new), what, which, k, found, tilted, added, grid])
    header = ["New packing", "Compared with", "Packing of fewer squares", "$k$"]
    header += ["Pairs within 0.1", "Tilted, within 0.1 and 5 degrees"]
    header += ["Addition: most tilted found under any symmetry", "Grid: pairs within 0.1"]
    table("lineage, pinned or held", header, "rllrrrrr", body)

    body = []
    for new, other, named in NAMED:
        found, tilted, added, grid, k, which = pair(out, new, "standing", other)
        body.append(
            [str(new), str(other), named, holder[other], which, k, found, tilted, added, grid]
        )
    header = ["New packing", "Count of the standing packing", "Author the issue names"]
    header += ["Holder in the manifest", "Packing of fewer squares", "$k$", "Pairs within 0.1"]
    header += ["Tilted, within 0.1 and 5 degrees"]
    header += ["Addition: most tilted found under any symmetry", "Grid: pairs within 0.1"]
    table("lineage, standing witnesses", header, "rrlllrrrrr", body)

    body = []
    for r in summary["rows"]:
        new, other = r["n"], other_count[str(r["n"])]
        found, tilted, added, _, k, _ = pair(out, new, "other", other)
        body.append([str(new), str(other), holder[other], k, found, tilted, added])
    header = ["New packing", "Other count", "Holder in the manifest", "$k$"]
    header += ["Pairs within 0.1", "Tilted, within 0.1 and 5 degrees"]
    header += ["Addition: most tilted found under any symmetry"]
    table("lineage, second calibration", header, "rrlrrrr", body)

    fractions = json.loads((out / "fractions.json").read_text(encoding="utf-8"))
    body = [
        [
            str(c["larger"]),
            str(c["smaller"]),
            c["smaller_side"].split(",")[0],
            str(c["shift"]),
            f"`{c['larger_side_decimal_24']}`",
            f"`{c['smaller_side_decimal_24']}`",
            f"{float(Fraction(c['larger_less_shift_less_smaller'])):.4e}",
        ]
        for c in fractions["named_coincidences"]
    ]
    header = ["Larger count", "Smaller count", "Smaller side taken from", "Whole shift $j$"]
    header += ["New side at the larger count", "Side at the smaller count"]
    header += ["Larger side less $j$ less smaller side"]
    table("coincidences", header, "rrlrllr", body)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
