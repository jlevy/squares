"""The frozen table of main with the general theorem of T-395 added.

Written after the plan freeze, when the comparison column of the source's `best.csv`
showed what the frozen table had missed: `r1434_standing.py` reads the counts a result
names in its scope, and T-395 names only counts up to 304 there, while its claim text
states a theorem for every k: s(k^2 + k - 5) > L + 1/(84 L) with L = k + 1/2 for every
integer k >= 16 (V3/C3 on main). For k = 18 to 31 that is a registered bound at 14
counts from 337 to 987, and monotonicity carries each one up.

This program reads the frozen table, adds those 14 values, and recomputes the best value
at each count, the monotone floor and `best_registered`. It changes nothing else, and
the frozen table is kept beside its output so that the difference can be read.

Usage: r1434_amend.py FROZEN.csv OUT.csv OUT.json
"""

from __future__ import annotations

import csv
import json
import sys
from fractions import Fraction
from pathlib import Path


def t395(k: int) -> Fraction:
    side = Fraction(2 * k + 1, 2)
    return side + 1 / (84 * side)


def main(argv: list[str]) -> int:
    frozen, out_csv, out_json = (Path(a) for a in argv[1:4])
    with frozen.open(encoding="utf-8", newline="") as fh:
        rows = list(csv.DictReader(fh))
    added = {k * k + k - 5: t395(k) for k in range(16, 32) if 325 <= k * k + k - 5 <= 1000}
    floor_val, floor_from, floor_id = Fraction(18), 324, "s(324) = 18"
    changed = []
    for row in rows:
        n = int(row["n"])
        best_val, best_id = Fraction(row["best_at_count"]), row["best_at_count_id"]
        if n in added:
            extra = f"T-395:>{float(added[n]):.12g}"
            row["other_registered_at_count"] = "; ".join(
                x for x in (row["other_registered_at_count"], extra) if x
            )
            if added[n] > best_val:
                best_val, best_id = added[n], "T-395"
        row["best_at_count"], row["best_at_count_id"] = str(best_val), best_id
        row["floor_from_smaller_counts"] = str(floor_val)
        row["floor_from_n"], row["floor_id"] = str(floor_from), floor_id
        if floor_val > best_val:
            reg_val, reg_id, reg_from = floor_val, floor_id, floor_from
        else:
            reg_val, reg_id, reg_from = best_val, best_id, n
        if str(reg_val) != row["best_registered"]:
            changed.append(n)
        row["best_registered"] = str(reg_val)
        row["best_registered_float"] = f"{float(reg_val):.12f}"
        row["best_registered_id"], row["best_registered_from_n"] = reg_id, str(reg_from)
        if best_val > floor_val:
            floor_val, floor_from, floor_id = best_val, n, best_id
    with out_csv.open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    listed = [r for r in rows if r["claimed_in_1434"] == "1"]
    summary = {
        "t395_counts_added": {str(n): str(v) for n, v in sorted(added.items())},
        "counts_whose_best_registered_changed": changed,
        "listed_counts_whose_best_registered_changed": [
            n for n in changed if any(int(r["n"]) == n for r in listed)
        ],
        "listed_counts_by_best_registered_id": {
            i: sum(1 for r in listed if r["best_registered_id"] == i)
            for i in sorted({r["best_registered_id"] for r in listed})
        },
        "listed_counts_where_floor_exceeds_at_count": [
            int(r["n"]) for r in listed if r["best_registered_from_n"] != r["n"]
        ],
    }
    out_json.write_text(json.dumps(summary, indent=1) + "\n", encoding="utf-8")
    sys.stdout.write(json.dumps(summary) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
