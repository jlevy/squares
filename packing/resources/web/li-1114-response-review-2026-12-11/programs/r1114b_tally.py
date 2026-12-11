"""The tally of a board replay (issue 1114, response review).

Written by review lane r1114b before any program of the source was opened by this lane;
standard library only. It decides one thing: whether a set of result lines holds exactly
one counted case for every orbit of 4-subsets of the marks of a board under the half
turn. It trusts nothing of the source but the marks of data/boards.json, whose mark
property and symmetries the frozen programs r1114_marks.py and r1114_cases.py decide.

Usage:
  python -I r1114b_tally.py --boards data/boards.json --board 1113_200 --side 1113/200
      --table data/cases_1113_200.csv --results R1.jsonl [R2.jsonl ...] --out TALLY.json

Orbits. The half turn p -> (L, L) - p must map the marks to themselves (else the program
stops). A set is a 4-subset of the mark indices; its orbit is {set, image}; there must be
13,755 orbits of the 27,405 sets when there are 30 marks.

Table. Every row of the case table (u1..u4, certificate_sha256) is mapped to its orbit;
every orbit must have exactly one row.

Result lines. A line with a key "unowned" is a case result. It is COUNTED when
  e1check_verdict == "ACCEPT" and e1check_used_disjoint is true and it has a "sha256",
and its unowned set is the table's representative of an orbit. A counted line whose
sha256 is the table's certificate_sha256 is "digest equal"; otherwise "digest differs"
(counted, listed apart). Any line with e1check_verdict == "REJECT" is a reject.

BOARD_COMPLETE is printed only if: every orbit has exactly one counted line, no line is a
reject, and no orbit has two counted lines. Otherwise BOARD_INCOMPLETE with the counts,
the first missing cases in the frozen order, and the length of the longest complete
prefix of that order (the order of r1114b_order.py, recomputed here).

The clean-room checker's verdicts (own_verdict, own_counts, own_interpreter) and the CPU
seconds (cpu_engine_s, cpu_e1check_s, cpu_own_s) are summed and reported; they do not
enter BOARD_COMPLETE.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import itertools
import json
import re
import sys
from fractions import Fraction as Fr


def orbits_of(board: dict) -> tuple[list[int], dict[tuple[int, ...], tuple[int, ...]]]:
    side = Fr(board["side"])
    marks = [(Fr(x), Fr(y)) for x, y in board["marks"]]
    if len(set(marks)) != len(marks):
        raise SystemExit("marks are not pairwise distinct")
    index = {m: i for i, m in enumerate(marks)}
    perm = []
    for x, y in marks:
        img = (side - x, side - y)
        if img not in index:
            raise SystemExit("the half turn does not map the marks to themselves")
        perm.append(index[img])
    rep = {}
    for s in itertools.combinations(range(len(marks)), 4):
        t = tuple(sorted(perm[i] for i in s))
        rep[s] = min(s, t)
    return perm, rep


def e1_counts(line: str) -> dict | None:
    """cuts by reason, splits and leaves from an e1check result line, if it has them."""
    m = {
        k: re.search(rf"\b{k}=(\d+)", line or "")
        for k in ("r0", "r1", "r2", "r4", "splits", "leaves")
    }
    if not all(m.values()):
        return None
    return {k: int(v.group(1)) for k, v in m.items()}  # type: ignore[union-attr]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--boards", required=True)
    ap.add_argument("--board", required=True)
    ap.add_argument("--side", required=True)
    ap.add_argument("--table", required=True)
    ap.add_argument("--results", required=True, nargs="+")
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    with open(args.boards, encoding="utf-8") as fh:
        board = json.load(fh)[args.board]
    if Fr(board["side"]) != Fr(args.side):
        raise SystemExit("--side is not the side of the board")
    _perm, rep = orbits_of(board)
    orbit_ids = sorted(set(rep.values()))
    n_marks = len(board["marks"])

    table = {}
    table_defects = []
    with open(args.table, newline="", encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            s = tuple(int(r[c]) for c in ("u1", "u2", "u3", "u4"))
            if tuple(sorted(set(s))) != s or s not in rep:
                table_defects.append(f"row {s} is not an increasing 4-subset of the marks")
                continue
            o = rep[s]
            if o in table:
                table_defects.append(f"orbit {o} has two rows")
                continue
            table[o] = (s, r["certificate_sha256"].strip().lower())
    for o in orbit_ids:
        if o not in table:
            table_defects.append(f"orbit {o} has no row")

    counted: dict[tuple[int, ...], list[dict]] = {}
    rejects, other, foreign = [], [], []
    cpu = {"cpu_engine_s": 0.0, "cpu_e1check_s": 0.0, "cpu_own_s": 0.0}
    own = {
        "ACCEPT": 0,
        "REJECT": 0,
        "other": 0,
        "counts_compared": 0,
        "counts_equal": 0,
        "by_interpreter": {},
    }
    own_disagree = []
    lines = 0
    for path in args.results:
        with open(path, encoding="utf-8") as fh:
            for ln in fh:
                ln = ln.strip()
                if not ln:
                    continue
                r = json.loads(ln)
                if "unowned" not in r:
                    continue
                lines += 1
                for k in cpu:
                    cpu[k] += float(r.get(k) or 0.0)
                s = tuple(int(t) for t in r["unowned"].split(","))
                o = rep.get(s)
                if o is None or o not in table or table[o][0] != s:
                    foreign.append(r["unowned"])
                    continue
                v = r.get("e1check_verdict")
                if v == "REJECT":
                    rejects.append(r["unowned"])
                elif (
                    v == "ACCEPT" and r.get("e1check_used_disjoint") is True and r.get("sha256")
                ):
                    counted.setdefault(o, []).append(r)
                else:
                    other.append([r["unowned"], str(r.get("engine_result")), str(v)])
                ov = r.get("own_verdict")
                if ov in ("ACCEPT", "REJECT"):
                    own[ov] += 1
                    it = str(r.get("own_interpreter"))
                    own["by_interpreter"][it] = own["by_interpreter"].get(it, 0) + 1
                    ec = e1_counts(r.get("e1check_line", ""))
                    oc = r.get("own_counts") or {}
                    if ec is not None and v in ("ACCEPT", "REJECT"):
                        own["counts_compared"] += 1
                        same = ov == v and all(
                            oc.get(a) == ec[b]
                            for a, b in (
                                ("cut0", "r0"),
                                ("cut1", "r1"),
                                ("cut2", "r2"),
                                ("cut4", "r4"),
                                ("splits", "splits"),
                                ("leaves", "leaves"),
                            )
                        )
                        if same:
                            own["counts_equal"] += 1
                        else:
                            own_disagree.append(r["unowned"])
                elif ov not in (None, "NOT_RUN"):
                    own["other"] += 1

    twice = [",".join(map(str, table[o][0])) for o, rs in counted.items() if len(rs) > 1]
    missing = [o for o in orbit_ids if o in table and o not in counted]
    digest_equal = sum(1 for o, rs in counted.items() if rs[0]["sha256"].lower() == table[o][1])
    digest_differs = [
        ",".join(map(str, table[o][0]))
        for o, rs in counted.items()
        if rs[0]["sha256"].lower() != table[o][1]
    ]

    order = sorted(
        (
            hashlib.sha256(
                f"r1114b|{args.side}|{','.join(map(str, s))}".encode("ascii")
            ).hexdigest(),
            o,
        )
        for o, (s, _d) in table.items()
    )
    prefix = 0
    for _k, o in order:
        if o in counted:
            prefix += 1
        else:
            break
    missing_in_order = [",".join(map(str, table[o][0])) for _k, o in order if o not in counted]

    complete = (
        not table_defects
        and not missing
        and not rejects
        and not twice
        and len(counted) == len(orbit_ids)
    )
    out = {
        "board": args.board,
        "side": args.side,
        "marks": n_marks,
        "sets": len(rep),
        "orbits": len(orbit_ids),
        "table_rows_mapped": len(table),
        "table_defects": table_defects[:20],
        "result_lines": lines,
        "counted_orbits": len(counted),
        "digest_equal": digest_equal,
        "digest_differs": digest_differs[:50],
        "digest_differs_count": len(digest_differs),
        "rejects": rejects[:50],
        "rejects_count": len(rejects),
        "counted_twice": twice[:50],
        "counted_twice_count": len(twice),
        "not_counted_lines": other[:50],
        "not_counted_lines_count": len(other),
        "foreign_lines": foreign[:50],
        "foreign_lines_count": len(foreign),
        "missing_count": len(missing),
        "missing_first_in_order": missing_in_order[:20],
        "longest_complete_prefix_of_order": prefix,
        "clean_room": own,
        "clean_room_disagreements": own_disagree[:50],
        "cpu_seconds": {k: round(v, 1) for k, v in cpu.items()},
        "cpu_hours_total": round(sum(cpu.values()) / 3600, 3),
        "verdict": "BOARD_COMPLETE" if complete else "BOARD_INCOMPLETE",
    }
    with open(args.out, "w", encoding="utf-8") as fh:
        json.dump(out, fh, indent=1)
        fh.write("\n")
    sys.stdout.write(
        f"{out['verdict']} orbits={len(orbit_ids)} counted={len(counted)} digest_equal={digest_equal} "
        f"digest_differs={len(digest_differs)} rejects={len(rejects)} twice={len(twice)} "
        f"missing={len(missing)} prefix={prefix} own_accept={own['ACCEPT']} own_reject={own['REJECT']} "
        f"cpu_h={out['cpu_hours_total']}\n"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
