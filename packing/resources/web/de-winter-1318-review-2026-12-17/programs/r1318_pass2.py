#!/usr/bin/env python3
"""Second pass of the review of issue 1318: the counts 549, 847 and 907.

Written by lane-r1318b after the READMEs and data files of the three new subfolders were
read and before any program in them was opened. It changes nothing in the first pass's
frozen programs. It imports r1318_run.py and r1318_bookkeeping.py as they were frozen,
sets the module constants that name the first three counts to the three new ones, and
calls their functions.

  routes   r1318_run.main with CLAIMED12 set to the comment's three sides: Route 1,
           Route 2 on both encodings, the standing witnesses and the controls K1 to K4.
  books    the bookkeeping of r1318_bookkeeping.py at the new counts (custody,
           encodings, number system, tilt counts, neighbours), and three things that
           program does not hold:
             figures     the comment's and the READMEs' numbers against the exact side,
                         the exact standing side and their exact difference. The frozen
                         `figures` reads audit/best.csv, which the new subfolders do not
                         have; their survey is audit/screen.csv.
             custody     which files differ from out/custody.json of the first pass,
                         and whether any lies in the 544, 581 or 902 subfolder.
             neighbours  the new sides against the three sides the first pass decided,
                         which are not in the partition, and against each other.

It decides nothing about validity: the two routes do, in programs this one calls and
does not change.

    python3 -I r1318_pass2.py routes --src SRC/kaggle_level_dec17 --standing-dir DIR \
        --schema packing/witnesses/witness.schema.yaml --work DIR --out OUT/pass2
    python3 -I r1318_pass2.py books SRC_ROOT STANDING_DIR FIRST_OUT OUT/pass2
"""

from __future__ import annotations

import csv
import json
import sys
from fractions import Fraction
from itertools import pairwise
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))  # this packet's own programs only
import r1318_bookkeeping as bk
import r1318_exact as clean
import r1318_run as run

F = Fraction

COUNTS = (549, 847, 907)
FIRST_COUNTS = (544, 581, 902)
# The author's comment of 2026-12-17T21:36:06Z, as read.
COMMENT = {
    549: {
        "side12": "23.889507234608",
        "current": "23.88956416880045",
        "below": "0.00005693",
        "beyond": "0.00005452",
    },
    847: {
        "side12": "29.591769348431",
        "current": "29.59604311806820",
        "below": "0.00427377",
        "beyond": "0.00427377",
    },
    907: {
        "side12": "30.598801627958",
        "current": "30.60247990718280",
        "below": "0.00367828",
        "beyond": "0.00367828",
    },
}
COMMENT_KAGGLE_WITHIN = F(3, 10**13)
# Each subfolder's README.md, as read.
README = {
    549: {
        "side": "23.889507234607017534209",
        "saved": "0.000056934193427465791",
        "beyond": "0.000054523086304361791",
        "public": "23.889561757693321896",
    },
    847: {
        "side": "29.5917693484302277517312",
        "saved": "0.0042737696379638482688",
        "beyond": "0.0042737682015487142688",
        "public": "29.596043116631776466",
    },
    907: {
        "side": "30.598801627957971300352",
        "saved": "0.003678279224818999648",
        "beyond": "0.003678278573249581648",
        "public": "30.602479906531220882",
    },
}
# "Tilted more than 15 degrees from the nearest axis" is |2cs| > 1/2 at all three counts.
TILT_THRESHOLD = F(1, 2)
README_TILTS = {549: (218, 219), 847: (104, 117), 907: (125, 126)}


def places_of(text: str) -> int:
    return len(text.partition(".")[2])


def figures(root: Path, n: int, side: F, old: F) -> dict[str, Any]:
    comment, readme = COMMENT[n], README[n]
    margin = old - side
    audit = root / bk.FOLDER / f"n{n}" / "audit"
    with (audit / "screen.csv").open(encoding="utf-8", newline="") as handle:
        screen = list(csv.DictReader(handle))
    with (audit / "supplement.csv").open(encoding="utf-8", newline="") as handle:
        supplement = list(csv.DictReader(handle))
    best = min(screen + supplement, key=lambda row: F(row["adjusted"]))
    public = F(best["adjusted"])
    board = json.loads((audit / "leaderboard.json").read_text(encoding="utf-8"))
    kaggle = F(board["L_full"])
    side_places = places_of(readme["side"])
    return {
        "side": str(side),
        "side_terminating_decimal": clean.decimal_text(side, side_places),
        "side_terminates_at_that_many_places": side * 10**side_places
        == int(side * 10**side_places),
        "side_ceil12": clean.decimal_text(clean.ceil_at(side, 12), 12),
        "comment_side12": comment["side12"],
        "comment_side12_is_exact_ceil12": clean.ceil_at(side, 12) == F(comment["side12"]),
        "comment_side12_minus_side": clean.decimal_text(F(comment["side12"]) - side, 30),
        "readme_side": readme["side"],
        "readme_side_is_exact": F(readme["side"]) == side,
        "standing_side": str(old),
        "standing_side_decimal": clean.decimal_text(old, 20),
        "standing_rounded_14": bk.rounded(old, 14),
        "standing_ceil_14": clean.decimal_text(clean.ceil_at(old, 14), 14),
        "comment_current": comment["current"],
        "comment_current_is_standing_rounded_14": bk.rounded(old, 14) == comment["current"],
        "comment_current_is_standing_ceil_14": clean.ceil_at(old, 14) == F(comment["current"]),
        "margin_exact": str(margin),
        "margin_decimal_30": clean.decimal_text(margin, 30),
        "margin_positive": margin > 0,
        "margin_rounded_8": bk.rounded(margin, 8),
        "comment_below": comment["below"],
        "comment_below_is_margin_rounded_8": bk.rounded(margin, 8) == comment["below"],
        "readme_saved": readme["saved"],
        "readme_saved_is_exact_margin": F(readme["saved"]) == margin,
        "comment_side12_below_standing": F(comment["side12"]) < old,
        "standing_minus_comment_side12": clean.decimal_text(old - F(comment["side12"]), 30),
        "survey_rows_screen": len(screen),
        "survey_rows_supplement": len(supplement),
        "survey_least_adjusted": best["adjusted"],
        "survey_least_adjusted_member": best["member"],
        "readme_public_estimate": readme["public"],
        "readme_public_estimate_is_survey_least": F(readme["public"]) == public,
        "public_estimate_minus_side": clean.decimal_text(public - side, 24),
        "public_estimate_minus_side_rounded_8": bk.rounded(public - side, 8),
        "comment_beyond": comment["beyond"],
        "comment_beyond_is_that_rounded_8": bk.rounded(public - side, 8) == comment["beyond"],
        "readme_beyond": readme["beyond"],
        "readme_beyond_is_exact": F(readme["beyond"]) == public - side,
        "folder_kaggle_score": board["L_full"],
        "folder_kaggle_team": board["team"],
        "folder_kaggle_date": board["date"],
        "folder_kaggle_version": board["version"],
        "kaggle_score_minus_side": clean.decimal_text(kaggle - side, 30),
        "side_below_kaggle_score": side < kaggle,
        "abs_difference_below_3e-13": abs(kaggle - side) < COMMENT_KAGGLE_WITHIN,
        "kaggle_score_ceil12": clean.decimal_text(clean.ceil_at(kaggle, 12), 12),
        "folder_leaderboard_L": board["L"],
    }


def custody_delta(now: dict[str, Any], first: dict[str, Any]) -> dict[str, Any]:
    """The files of the new commit against out/custody.json of the first pass."""
    new_files, old_files = now["files"], first["files"]
    changed = sorted(
        name
        for name in new_files
        if name in old_files and new_files[name]["sha256"] != old_files[name]["sha256"]
    )
    added = sorted(name for name in new_files if name not in old_files)
    removed = sorted(name for name in old_files if name not in new_files)
    first_prefixes = tuple(f"{bk.FOLDER}/n{n}/" for n in FIRST_COUNTS)
    new_prefixes = tuple(f"{bk.FOLDER}/n{n}/" for n in COUNTS)
    return {
        "first_pass_file_count": len(old_files),
        "file_count": len(new_files),
        "identical": sum(
            name in old_files and new_files[name]["sha256"] == old_files[name]["sha256"]
            for name in new_files
        ),
        "changed": changed,
        "removed": removed,
        "added_count": len(added),
        "added_outside_the_three_new_subfolders": [
            name for name in added if not name.startswith(new_prefixes)
        ],
        "added_per_new_subfolder": {
            str(n): sum(name.startswith(f"{bk.FOLDER}/n{n}/") for name in added) for n in COUNTS
        },
        "first_pass_subfolder_files": sum(
            name.startswith(first_prefixes) for name in old_files
        ),
        "first_pass_subfolder_files_changed_added_or_removed": [
            name for name in (*changed, *added, *removed) if name.startswith(first_prefixes)
        ],
    }


def pending_neighbours(first_out: Path, sides: dict[int, F]) -> dict[str, Any]:
    """Monotonicity among the six sides of this review, none of which is in the partition."""
    held = dict(sides)
    for n in FIRST_COUNTS:
        receipt = json.loads((first_out / f"route2-cleanroom-n{n:04d}.json").read_text())
        held[n] = F(receipt["pin"]["side"])
    ordered = sorted(held)
    return {
        "sides": {str(n): clean.decimal_text(held[n], 22) for n in ordered},
        "increasing_with_n": all(held[a] < held[b] for a, b in pairwise(ordered)),
        "pairs_out_of_order": [
            [a, b] for a in ordered for b in ordered if a < b and held[a] > held[b]
        ],
    }


def books(root: Path, standing: Path, first_out: Path, out: Path) -> int:
    bk.COUNTS = COUNTS
    out.mkdir(parents=True, exist_ok=True)
    meta = {"program": "r1318_pass2.py books", "python": sys.version.split()[0]}
    report: dict[str, Any] = {
        name: {} for name in ("encodings", "number-system", "figures", "tilts", "neighbours")
    }
    sides: dict[int, F] = {}
    for n in COUNTS:
        pin, witness = bk.load_new(root, n)
        old = bk.load_standing(standing, n)
        key = str(n)
        sides[n] = pin.side
        report["encodings"][key] = bk.encodings(pin, witness)
        report["number-system"][key] = bk.number_system(root, n, pin, witness)
        report["figures"][key] = figures(root, n, pin.side, old.side)
        new_tilts = bk.tilt_counts(pin, TILT_THRESHOLD)
        old_tilts = bk.tilt_counts(old, TILT_THRESHOLD)
        counted = (old_tilts["abs_2cs_above_threshold"], new_tilts["abs_2cs_above_threshold"])
        report["tilts"][key] = {
            "threshold_on_abs_2cs": str(TILT_THRESHOLD),
            "new": new_tilts,
            "standing": old_tilts,
            "readme_standing_and_new": list(README_TILTS[n]),
            "readme_counts_confirmed": counted == README_TILTS[n],
            "counts_differ": counted[0] != counted[1],
        }
        report["neighbours"][key] = bk.neighbours(standing, n, pin.side)
    report["neighbours"]["pending_sides_of_this_review"] = pending_neighbours(first_out, sides)
    now = bk.custody(root, standing)
    first = json.loads((first_out / "custody.json").read_text(encoding="utf-8"))
    report["custody"] = {**now, "against_first_pass": custody_delta(now, first)}
    for name, payload in report.items():
        (out / f"{name}.json").write_text(
            json.dumps({**meta, **payload}, indent=1) + "\n", encoding="utf-8"
        )
    same = all(report["encodings"][str(n)]["same_packing"] for n in COUNTS)
    untouched = not report["custody"]["against_first_pass"][
        "first_pass_subfolder_files_changed_added_or_removed"
    ]
    sys.stdout.write(f"encodings_same {same} first_three_untouched {untouched}\n")
    return 0 if same else 1


def main() -> int:
    step, *rest = sys.argv[1:]
    if step == "routes":
        run.CLAIMED12 = {n: COMMENT[n]["side12"] for n in COUNTS}
        sys.argv = ["r1318_run.py", *rest, "--counts", *(str(n) for n in COUNTS)]
        return run.main()
    if step == "books":
        root, standing, first_out, out = (Path(arg) for arg in rest[:4])
        return books(root, standing, first_out, out)
    sys.stderr.write("usage: r1318_pass2.py routes ... | books SRC STANDING FIRST_OUT OUT\n")
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
