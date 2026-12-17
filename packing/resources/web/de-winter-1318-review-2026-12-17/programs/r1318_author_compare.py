#!/usr/bin/env python3
"""Compare what the author's verify.py printed with this lane's exact receipts.

Written after both routes had decided and after verify.py had been read and run. It
runs nothing of the source: it reads the three captured outputs and the receipts, and
compares every printed number with the exact value this lane holds.

    python3 -I r1318_author_compare.py AUTHOR_OUT_DIR RECEIPTS_DIR OUT_FILE

AUTHOR_OUT_DIR holds verify-nNNN.txt (standard output of each run) and
pair-calls-nNNN.txt (the output of r1318_count_pairs.py); RECEIPTS_DIR holds this
packet's out/ files.
"""

from __future__ import annotations

import hashlib
import json
import sys
from fractions import Fraction
from pathlib import Path
from typing import Any

F = Fraction
COUNTS = (544, 581, 902)


def floor_text(value: F, places: int) -> str:
    scaled = value.numerator * 10**places // value.denominator
    whole, fraction = divmod(scaled, 10**places)
    return f"{whole}.{fraction:0{places}d}"


def compare(n: int, author: Path, receipts: Path) -> dict[str, Any]:
    raw = (author / f"verify-n{n}.txt").read_bytes()
    lines = raw.decode("utf-8").splitlines()
    calls = int((author / f"pair-calls-n{n}.txt").read_text(encoding="ascii"))

    def after(prefix: str, index: int = 0) -> str:
        return [line for line in lines if line.startswith(prefix)][index].split()[1]

    route2 = json.loads((receipts / f"route2-cleanroom-n{n:04d}.json").read_text())["pin"]
    standing = json.loads((receipts / f"standing-comparison-n{n:04d}.json").read_text())
    contraction = json.loads((receipts / f"contraction-n{n:04d}.json").read_text())
    figures = json.loads((receipts / "figures.json").read_text())[str(n)]
    tilts = json.loads((receipts / "tilts.json").read_text())[str(n)]
    side, old = F(route2["side"]), F(standing["side"])
    floor = F(contraction["contracted_side"])
    pairs = n * (n - 1) // 2
    tilt_pair = (
        tilts["standing"]["abs_2cs_above_threshold"],
        tilts["new"]["abs_2cs_above_threshold"],
    )
    checks = {
        "pass_line_names_all_pairs": f"{pairs:,} pairs per packing" in lines[0],
        "side_equal": F(after("Side")) == side,
        "kaggle_saving_equal": F(after("Saving", 0))
        == F(figures["folder_kaggle_score"]) - side,
        "listed_equal": F(after("Listed")) == old,
        "saving_against_listed_equal": F(after("Saving", 1)) == old - side,
        "saving_after_contraction_equal": after("Saving", 2) == floor_text(floor - side, 24),
        "public_estimate_saving_equal": F(after("Saving", 3))
        == F(figures["folder_public_estimate"]) - side,
        "tilt_counts_equal": any(
            f"{tilt_pair[0]} " in line and f"{tilt_pair[1]} now" in line for line in lines
        ),
        "pair_predicate_calls_are_two_full_passes": calls == 2 * pairs,
    }
    return {
        "output_bytes": len(raw),
        "output_sha256": hashlib.sha256(raw).hexdigest(),
        "output_lines": lines,
        "pair_predicate_calls": calls,
        "pairs_per_packing": pairs,
        "this_lane_saving_after_contraction_24_places": floor_text(floor - side, 24),
        "checks": checks,
        "all_equal": all(checks.values()),
    }


def main() -> int:
    author, receipts, out = (Path(arg) for arg in sys.argv[1:4])
    report: dict[str, Any] = {
        "program": "r1318_author_compare.py",
        "python": sys.version.split()[0],
    }
    for n in COUNTS:
        report[str(n)] = compare(n, author, receipts)
    out.write_text(json.dumps(report, indent=1) + "\n", encoding="utf-8")
    ok = all(report[str(n)]["all_equal"] for n in COUNTS)
    sys.stdout.write(f"author output equals receipts: {ok}\n")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
