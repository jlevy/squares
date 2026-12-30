"""One row per claimed count of issue 1434: what the bound rests on and what was checked here.

Written on 30 December 2026. It joins four receipts of this packet and decides nothing
itself:

- `out/cleanroom-rows.csv`: per row, the certificate, its family, the source count and the
  borders of a transfer, and what the clean-room arithmetic of 24 December found;
- the log of the folder's own replay (`verify.py --replay best --fast`), one `PASS` line
  per shared certificate;
- the directory of clean-room decisions (`decide-*.json`, from `r1434_decide_boards.py`);
- `out/record-442-1000.csv`: the claim against the record on main.

Evidence classes, in the order of strength this review uses:

  A  computationally verified here: a finite density whose mass and premises are exact,
     whose covering statement the clean room decided on the board the row uses, and, for
     a transfer, the layer inequality recomputed. Nothing of the folder's programs enters.
  B  verified here given the periodic note: the finite board of a periodic field decided
     by the clean room, the extended mass recomputed exactly, no displacement; the step
     from the finite board to the long board is the hand argument of `large/PERIODIC.md`.
  C  replayed from the author's program: the certificate has a `PASS` line in the full
     replay. Every row of class A or B is also replayed.
  D  stated, not checked: no `PASS` line.

Each row also says which register entry gives the largest bound of main at the count, at
which rung, and whether any entry at a verified rung passes the claim. The last column,
`supersession`, is one of

  passed by a verified entry      an entry above V0, closed under G-006 and G-007, passes it;
  passed only by entries at V0    every entry that passes it is registered as reported.

The transfer inequality is recomputed for every row: a source exclusion of m squares at
side L + t gives one of n squares at side L when m <= n + (j + t)^2 - j^2, j = isqrt(n);
with t = 0 this is deletion, m <= n.

Usage: python -I r1434_evidence.py CLEANROOM_ROWS.csv REPLAY.log DECIDE_DIR RECORD.csv
           OUT.csv OUT.json
"""

from __future__ import annotations

import csv
import json
import math
import re
import sys
from collections import Counter
from fractions import Fraction
from pathlib import Path

PASS_LINE = re.compile(r"^PASS (\S+) rows (\d+) CPU ([0-9.]+) s$")
FINAL_LINE = re.compile(r"^PASS (\d+) shared certificates CPU ([0-9.]+) s wall ([0-9.]+) s$")
# What the folder's driver queues behind a `core` row (verify.py, read on 30 December).
CORE_PREREQUISITES = ("refit", "fractional", "exact12-31")


def load(path: Path) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def main(argv: list[str]) -> int:
    rows_csv, replay_log, decide_dir, record_csv = (Path(a) for a in argv[1:5])
    out_csv, out_json = Path(argv[5]), Path(argv[6])

    passed: dict[str, tuple[int, float]] = {}
    final: tuple[int, float, float] | None = None
    for line in replay_log.read_text(encoding="utf-8").splitlines():
        if hit := FINAL_LINE.match(line):
            final = (int(hit[1]), float(hit[2]), float(hit[3]))
        elif hit := PASS_LINE.match(line):
            passed[hit[1]] = (int(hit[2]), float(hit[3]))

    decided: dict[tuple[str, Fraction], dict[str, object]] = {}
    for path in sorted(decide_dir.glob("decide-*.json")):
        rec = json.loads(path.read_text(encoding="utf-8"))
        if rec.get("mutation") is None and rec.get("status") == "DECIDED":
            stem = str(rec["grid"]).removesuffix(".txt")
            decided[stem, Fraction(rec["board_side"])] = rec

    record = {int(r["n"]): r for r in load(record_csv)}
    out: list[dict[str, object]] = []
    for r in load(rows_csv):
        n, source, border = int(r["n"]), int(r["source"]), int(r["border"])
        side = Fraction(r["side"])
        j = math.isqrt(n)
        transfer_ok = source <= n + (j + border) ** 2 - j * j
        family, name = r["family"], r["proof"].split("/")[-1]
        replay_key = r["proof"] if "/" in r["proof"] else family
        replay = passed.get(replay_key)
        if family == "core":
            replay = replay if all(p in passed for p in CORE_PREREQUISITES) else None
        board = decided.get((name, side + border))
        cls, basis = "D", "no PASS line in the replay"
        if replay is not None:
            cls, basis = "C", "the folder's replay passed the certificate"
        if board is not None and transfer_ok and replay is not None:
            mass_ok = Fraction(str(board["count_minus_mass"])) > 0
            if family == "micro" and int(str(board["header_count"])) == source and mass_ok:
                cls, basis = "A", "clean-room decision of the whole board at the side used"
        finite = next((v for (stem, _), v in decided.items() if stem == name), None)
        if (
            family == "period"
            and finite is not None
            and transfer_ok
            and replay is not None
            and r["arithmetic"] == "mass below the source count, by the periodic note alone"
        ):
            cls, basis = "B", "clean-room decision of the finite board; PERIODIC.md by reading"
        rec = record[n]
        out.append(
            {
                "n": n,
                "claim": r["side"],
                "family": family,
                "certificate": r["proof"],
                "source_count": source,
                "borders": border,
                "kind": r["kind"],
                "transfer_holds": transfer_ok,
                "clean_room_arithmetic": r["arithmetic"],
                "replay_pass": replay is not None,
                "replay_cpu_s_of_certificate": "" if replay is None else f"{replay[1]:.2f}",
                "clean_room_board_cpu_s": "" if board is None else board["cpu_s"],
                "clean_room_least_excess": "" if board is None else board["least_excess"],
                "evidence_class": cls,
                "basis": basis,
                "author_says": rec["author_says"],
                "record_best": rec["record_best"],
                "record_best_from": rec["record_best_from"],
                "record_best_rungs": rec["record_best_rungs"],
                "record_verdict": rec["record_verdict"],
                "record_minus_claim": rec["record_minus_claim"],
                "verified_best": rec["verified_best"],
                "verified_from": rec["verified_from"],
                "verified_verdict": rec["verified_verdict"],
                "claim_minus_verified": rec["claim_minus_verified"],
                "supersession": "passed only by entries at V0"
                if rec["verified_verdict"] == "stands above"
                else "passed by a verified entry",
            }
        )

    with out_csv.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(out[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(out)

    certs = {str(r["certificate"]) for r in out}
    by_class = Counter(str(r["evidence_class"]) for r in out)
    by_group: Counter[str] = Counter()
    above_verified: Counter[str] = Counter()
    superseded: dict[str, list[int]] = {}
    for r in out:
        key = f"{r['author_says']} / class {r['evidence_class']} / {r['family']}"
        by_group[key] += 1
        if r["verified_verdict"] == "stands above":
            above_verified[str(r["evidence_class"])] += 1
        key = f"{r['supersession']} / largest on main: {r['record_best_rungs']}"
        superseded.setdefault(key, []).append(int(str(r["n"])))
    summary = {
        "rows": len(out),
        "certificates_named_by_the_rows": len(certs),
        "replay_final_line": None
        if final is None
        else {"certificates": final[0], "cpu_s": final[1], "wall_s": final[2]},
        "replay_pass_lines": len(passed),
        "replay_cpu_s_of_the_named_certificates": round(
            sum(passed[c][1] for c in certs if c in passed)
            + sum(passed[p][1] for p in CORE_PREREQUISITES if p in passed),
            2,
        ),
        "core_prerequisites_passed": {p: p in passed for p in CORE_PREREQUISITES},
        "rows_without_a_pass_line": [r["n"] for r in out if not r["replay_pass"]],
        "transfers_failing": [r["n"] for r in out if not r["transfer_holds"]],
        "rows_by_evidence_class": dict(sorted(by_class.items())),
        "rows_by_author_statement_class_and_family": dict(sorted(by_group.items())),
        "rows_above_the_verified_record_by_class": dict(sorted(above_verified.items())),
        "counts_by_supersession": dict(sorted(superseded.items())),
        "class_A_counts": [r["n"] for r in out if r["evidence_class"] == "A"],
        "class_B_counts": [r["n"] for r in out if r["evidence_class"] == "B"],
        "clean_room_boards_decided": sorted(
            f"{stem}@{float(side):.8f}" for stem, side in decided
        ),
        "clean_room_cpu_s": round(sum(float(str(v["cpu_s"])) for v in decided.values()), 1),
    }
    out_json.write_text(json.dumps(summary, indent=1) + "\n", encoding="utf-8")
    sys.stdout.write(json.dumps(summary, indent=1) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
