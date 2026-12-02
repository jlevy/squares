"""C3: sets, orbits and the published case tables of issue 1114.

Written by review lane r1114 before any program of the source was opened; standard
library only; exact arithmetic.

Usage:
  python -I r1114_cases.py --data DIR --out OUT.json [--control delete|repeat]

DIR is the source's data/ folder (boards.json and the case tables). For each board:
  * which of the eight symmetries of [0, L]^2 map the mark set to itself (exact);
  * the 4-subsets of the marks and their orbits under those symmetries, by enumeration
    and by Burnside's count;
  * the case table: every row is one 4-subset; rows are pairwise in different orbits;
    every orbit has a row; every row says ACCEPT and independent_check_accepted = yes.
For the board 28107/5000 the excluded rows of cases_28107_5000.csv and the rows of the
status table whose group is `trees` must be disjoint as orbits and together one per orbit.

--control delete removes one row before the check; --control repeat replaces a row by
the half-turn image of another. Either must be reported as a failure (exit status 1).
"""

from __future__ import annotations

import argparse
import csv
import json
import sys
from fractions import Fraction as F
from itertools import combinations
from pathlib import Path

BOARDS = {"1113_200": "cases_1113_200.csv", "279_50": "cases_279_50.csv",
          "28_5": "cases_28_5.csv", "28107_5000": "cases_28107_5000.csv"}
NAMES = ["identity", "x -> L-x", "y -> L-y", "half turn", "swap", "swap, x -> L-x",
         "swap, y -> L-y", "swap, half turn"]


def sym(k: int, p: tuple[F, F], L: F) -> tuple[F, F]:
    x, y = p
    if k & 4:
        x, y = y, x
    if k & 1:
        x = L - x
    if k & 2:
        y = L - y
    return (x, y)


def board_facts(b: dict) -> dict:
    L = F(b["side"])
    marks = [(F(x), F(y)) for x, y in b["marks"]]
    index = {m: i for i, m in enumerate(marks)}
    assert len(index) == len(marks)
    perms = {}
    for k in range(8):
        img = [sym(k, m, L) for m in marks]
        if all(q in index for q in img):
            perms[k] = [index[q] for q in img]
    n = len(marks)
    sets = list(combinations(range(n), 4))
    rep: dict[tuple, tuple] = {}
    for s in sets:
        best = s
        for perm in perms.values():
            t = tuple(sorted(perm[i] for i in s))
            best = min(best, t)
        rep[s] = best
    orbits = set(rep.values())
    fixed = 0
    for perm in perms.values():
        fixed += sum(1 for s in sets if tuple(sorted(perm[i] for i in s)) == s)
    order_ok = marks == sorted(marks, key=lambda m: (m[1], m[0]))
    inside = all(0 < x < L and 0 < y < L for x, y in marks)
    return {"L": L, "marks": marks, "perms": perms, "sets": len(sets), "rep": rep,
            "orbits": orbits, "burnside": F(fixed, len(perms)), "order_ok": order_ok,
            "inside": inside}


def read_rows(path: Path) -> list[dict]:
    with open(path, newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--control", choices=["delete", "repeat"])
    args = ap.parse_args()
    boards = json.loads((args.data / "boards.json").read_text())
    report: dict = {}
    failures: list[str] = []
    for key, table in BOARDS.items():
        b = boards[key]
        f = board_facts(b)
        rep = f["rep"]
        half = f["perms"].get(3)
        rows = read_rows(args.data / table)
        sets_in_table = [tuple(sorted(int(r[c]) for c in ("u1", "u2", "u3", "u4"))) for r in rows]
        if args.control == "delete" and key == "28_5":
            del sets_in_table[4321]
            del rows[4321]
        if args.control == "repeat" and key == "28_5" and half is not None:
            sets_in_table[4321] = tuple(sorted(half[i] for i in sets_in_table[77]))
        seen: dict[tuple, int] = {}
        repeated = 0
        for s in sets_in_table:
            if rep[s] in seen:
                repeated += 1
            seen[rep[s]] = seen.get(rep[s], 0) + 1
        not_accept = sum(1 for r in rows if r["first_checker_verdict"] != "ACCEPT"
                         or r["independent_check_accepted"] != "yes")
        split_rows = sum(1 for r in rows if r["splits"].strip() not in ("", "0"))
        split_unknown = sum(1 for r in rows if r["splits"].strip() == "")
        digests = [r["certificate_sha256"] for r in rows]
        bad_digest = sum(1 for d in digests if len(d) != 64 or any(c not in "0123456789abcdef" for c in d))
        entry = {
            "side": str(f["L"]), "marks": len(f["marks"]),
            "marks_inside_board": f["inside"], "marks_in_increasing_y_x_order": f["order_ok"],
            "mark_preserving_symmetries": [NAMES[k] for k in sorted(f["perms"])],
            "sets": f["sets"], "orbits": len(f["orbits"]), "burnside": str(f["burnside"]),
            "table_rows": len(rows), "table_orbits": len(seen), "table_repeated_orbits": repeated,
            "table_rows_not_accepted": not_accept, "table_rows_with_split": split_rows,
            "table_rows_with_split_unknown": split_unknown,
            "table_bad_digests": bad_digest, "table_distinct_digests": len(set(digests)),
        }
        covered = set(seen)
        if key == "28107_5000":
            status = read_rows(args.data / "cases_28107_5000_status.csv")
            groups: dict[str, int] = {}
            tree_orbits = set()
            excl_status = set()
            for r in status:
                s = tuple(int(t) for t in r["cls"].split())
                groups[r["group"]] = groups.get(r["group"], 0) + 1
                if r["group"] == "trees":
                    tree_orbits.add(rep[s])
                elif r["group"] == "excluded":
                    excl_status.add(rep[s])
            entry["status_groups"] = groups
            entry["status_tree_orbits"] = len(tree_orbits)
            entry["status_excluded_equals_table"] = excl_status == set(seen)
            entry["tree_orbits_also_excluded"] = len(tree_orbits & set(seen))
            entry["tree_cases"] = sorted(list(s) for s in tree_orbits)
            covered = covered | tree_orbits
            if tree_orbits & set(seen):
                failures.append(f"{key}: a side case also has an exclusion row")
            if excl_status != set(seen):
                failures.append(f"{key}: status table and case table disagree on the excluded cases")
        missing = f["orbits"] - covered
        entry["orbits_missing"] = len(missing)
        entry["first_missing"] = sorted(list(s) for s in missing)[:5]
        if missing:
            failures.append(f"{key}: {len(missing)} orbits have no row")
        if repeated:
            failures.append(f"{key}: {repeated} rows repeat an orbit")
        if not_accept:
            failures.append(f"{key}: {not_accept} rows are not accepted")
        if bad_digest:
            failures.append(f"{key}: {bad_digest} malformed digests")
        if sorted(f["perms"]) != [0, 3]:
            failures.append(f"{key}: unexpected symmetry group")
        if len(f["orbits"]) != 13755 or f["sets"] != 27405:
            failures.append(f"{key}: unexpected counts")
        if f["burnside"] != len(f["orbits"]):
            failures.append(f"{key}: Burnside disagrees with the enumeration")
        if not f["inside"]:
            failures.append(f"{key}: a mark is not inside the board")
        report[key] = entry
    report["failures"] = failures
    report["control"] = args.control
    report["verdict"] = "TABLES_COMPLETE" if not failures else "FAILURES_REPORTED"
    args.out.write_text(json.dumps(report, indent=1, sort_keys=True) + "\n")
    sys.stdout.write(report["verdict"] + " " + json.dumps(failures) + "\n")
    return 0 if not failures else 1


if __name__ == "__main__":
    sys.exit(main())
