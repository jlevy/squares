#!/usr/bin/env python3
"""Second pass: compare what the author's verify.py printed with this lane's receipts.

Written by lane-r1318b after both routes had decided and after verify.py had been read
and run. The verify.py of the three new subfolders prints other lines than the one the
first pass compared, so the frozen r1318_author_compare.py does not apply. This program
runs nothing of the source: it reads the three captured outputs and the second-pass
receipts, and compares every printed number with the exact value this lane holds. It
also compares the two receipts each subfolder ships from this repository's own tools,
receipts/project/contraction-nNNNN.json and identity-nNNNN.json, with the ones made here.

    python3 -I r1318_pass2_author_compare.py AUTHOR_OUT_DIR RECEIPTS_DIR SRC_ROOT OUT_FILE

AUTHOR_OUT_DIR holds verify-nNNN.txt (standard output of each run) and
pair-calls-nNNN.txt (the output of r1318_count_pairs.py); RECEIPTS_DIR holds this
packet's out/pass2/ files; SRC_ROOT holds `kaggle_level_dec17/` as extracted.
"""

from __future__ import annotations

import hashlib
import json
import sys
from fractions import Fraction
from pathlib import Path
from typing import Any

F = Fraction
COUNTS = (549, 847, 907)
FOLDER = "kaggle_level_dec17"


def floor_text(value: F, places: int) -> str:
    scaled = value.numerator * 10**places // value.denominator
    whole, fraction = divmod(scaled, 10**places)
    return f"{whole}.{fraction:0{places}d}"


def compare(n: int, author: Path, receipts: Path) -> dict[str, Any]:
    raw = (author / f"verify-n{n}.txt").read_bytes()
    lines = raw.decode("utf-8").splitlines()
    calls = int((author / f"pair-calls-n{n}.txt").read_text(encoding="ascii"))

    def last(prefix: str) -> str:
        (line,) = (line for line in lines if line.startswith(prefix))
        return line.split()[-1]

    route2 = json.loads((receipts / f"route2-cleanroom-n{n:04d}.json").read_text())["pin"]
    standing = json.loads((receipts / f"standing-comparison-n{n:04d}.json").read_text())
    contraction = json.loads((receipts / f"contraction-n{n:04d}.json").read_text())
    figures = json.loads((receipts / "figures.json").read_text())[str(n)]
    tilts = json.loads((receipts / "tilts.json").read_text())[str(n)]
    custody = json.loads((receipts / "custody.json").read_text())["files"]
    side, old = F(route2["side"]), F(standing["side"])
    floor = F(contraction["contracted_side"])
    pairs = n * (n - 1) // 2
    before = tilts["standing"]["abs_2cs_above_threshold"]
    after = tilts["new"]["abs_2cs_above_threshold"]
    shipped = custody[f"{FOLDER}/n{n}/receipts/check.txt"]["sha256"]
    first_contact = f"first-contact pair ({contraction['binding_pair'][0]}, "
    first_contact += f"{contraction['binding_pair'][1]})"
    checks = {
        "pass_line_names_all_pairs": lines[0].endswith(f"{pairs:,} pairs"),
        "side_equal": F(last("Side")) == side,
        "ceil12_equal": last("12-place upper bound") == route2["side_ceil12"],
        "reference_line_names_all_pairs": f"{pairs:,} pairs" in lines[3],
        "first_contact_pair_equal": lines[3].endswith(first_contact),
        "listed_equal": last("Listed, rounded down") == floor_text(old, 22),
        "contracted_equal": last("Contracted, rounded down") == floor_text(floor, 22),
        "gain_beyond_contraction_equal": last("Gain beyond contraction")
        == floor_text(floor - side, 22),
        "tilt_counts_equal": f"{before} before, {after} after" in last_line(lines, "Tilted"),
        "kaggle_difference_equal": F(last("Kaggle score minus new side"))
        == F(figures["folder_kaggle_score"]) - side,
        "pair_predicate_calls_are_two_full_passes": calls == 2 * pairs,
        "output_is_the_shipped_receipt": hashlib.sha256(raw).hexdigest() == shipped,
    }
    return {
        "output_bytes": len(raw),
        "output_sha256": hashlib.sha256(raw).hexdigest(),
        "shipped_receipts_check_txt_sha256": shipped,
        "output_lines": lines,
        "pair_predicate_calls": calls,
        "pairs_per_packing": pairs,
        "this_lane_contracted_side_22_places": floor_text(floor, 22),
        "this_lane_gain_beyond_contraction_22_places": floor_text(floor - side, 22),
        "this_lane_gain_beyond_contraction_exact": str(floor - side),
        "checks": checks,
        "all_equal": all(checks.values()),
    }


def last_line(lines: list[str], prefix: str) -> str:
    (line,) = (line for line in lines if line.startswith(prefix))
    return line


def project_receipts(n: int, src: Path, receipts: Path) -> dict[str, Any]:
    """The subfolder's receipts of this repository's two tools against this lane's."""
    shipped = src / FOLDER / f"n{n}" / "receipts" / "project"
    theirs = json.loads((shipped / f"contraction-n{n:04d}.json").read_text())
    ours = json.loads((receipts / f"contraction-n{n:04d}.json").read_text())
    top = ("format", "n", "side", "lambda_star", "binding_pair", "contracted_side", "margin")
    inner = ("side", "gain", "gain_over_margin", "within_margin")
    contraction = {
        **{key: theirs[key] == ours[key] for key in top},
        **{f"against_{key}": theirs["against"][key] == ours["against"][key] for key in inner},
        "same_standing_file": theirs["certificate"]["sha256"] == ours["certificate"]["sha256"],
        "same_new_file": theirs["against"]["certificate"]["sha256"]
        == ours["against"]["certificate"]["sha256"],
    }
    theirs = json.loads((shipped / f"identity-n{n:04d}.json").read_text())
    ours = json.loads((receipts / f"identity-n{n:04d}.json").read_text())
    (their_pair,), (our_pair,) = theirs["pairs"], ours["pairs"]
    blocks = ("side_difference_exact", "nearest_centre", "assignment", "bands", "centred")
    identity = {
        **{key: their_pair[key] == our_pair[key] for key in blocks},
        "tilts_new": theirs["tilts"][their_pair["view"]] == ours["tilts"][our_pair["view"]],
        "tilts_standing": theirs["tilts"][their_pair["against"]]
        == ours["tilts"][our_pair["against"]],
    }
    return {
        "contraction": contraction,
        "identity": identity,
        "all_equal": all(contraction.values()) and all(identity.values()),
    }


def main() -> int:
    author, receipts, src, out = (Path(arg) for arg in sys.argv[1:5])
    report: dict[str, Any] = {
        "program": "r1318_pass2_author_compare.py",
        "python": sys.version.split()[0],
    }
    for n in COUNTS:
        report[str(n)] = compare(n, author, receipts)
        report[str(n)]["project_receipts"] = project_receipts(n, src, receipts)
    out.write_text(json.dumps(report, indent=1) + "\n", encoding="utf-8")
    ok = all(report[str(n)]["all_equal"] for n in COUNTS)
    shipped = all(report[str(n)]["project_receipts"]["all_equal"] for n in COUNTS)
    sys.stdout.write(
        f"author output equals receipts: {ok}; shipped receipts equal: {shipped}\n"
    )
    return 0 if ok and shipped else 1


if __name__ == "__main__":
    raise SystemExit(main())
