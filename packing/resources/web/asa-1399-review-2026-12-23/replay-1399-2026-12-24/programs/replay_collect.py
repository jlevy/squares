"""Collect the receipts of the complete replay (lane-r1399).

Reads the replay log, the author's seconds, the log of the last build and the two axiom
reports, and writes OUT/summary.json.  It reports, and exits 1 on any of:

  - a search of the 40 whose last line in the replay log is not exit 0;
  - a theorem of the last build whose axioms are not the three standard ones and exactly
    54 distinct axioms made by `native_decide`;
  - an axiom report of the source's `Axioms.lean` that differs from the source's own
    `axioms.txt` (trailing blanks aside).

Usage: python3 -I replay_collect.py replay.jsonl author-seconds.json FINAL_DIR \
           AUTHOR_AXIOMS_TXT OUT/summary.json
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

STANDARD = {"propext", "Classical.choice", "Quot.sound"}
WITH_EVALUATIONS = [
    "SqCover.main", "SqCover.main_range", "R1399.claim", "R1399.claimRange",
    "R1399.claimCore", "R1399.first",
]  # fmt: skip


def axioms_by_theorem(text: str) -> dict[str, list[str]]:
    parts = re.split(r"'([^']+)' depends on axioms: \[", text)
    return {
        name: re.findall(r"[^\s,\]]+", body.split("]")[0])
        for name, body in zip(parts[1::2], parts[2::2], strict=True)
    }


def main(argv: list[str]) -> int:
    log, seconds, final_dir, author_axioms, out = (Path(a) for a in argv[1:6])
    rows = [json.loads(line) for line in log.read_text(encoding="utf-8").splitlines()]
    author: dict[str, int] = json.loads(seconds.read_text(encoding="utf-8"))
    last = {str(r["target"]): r for r in rows}
    problems: list[str] = []

    searches = []
    for target, price in author.items():
        r = last.get(target)
        if r is None or r["exit"] != 0:
            problems.append(f"{target}: {'not run' if r is None else 'exit ' + str(r['exit'])}")
            continue
        searches.append({
            "target": target, "author_seconds": price, "cpu_seconds": r["cpu_seconds"],
            "wall_seconds": r["wall_seconds"], "finished_utc": r["finished_utc"],
            "attempts": sum(1 for x in rows if x["target"] == target),
        })  # fmt: skip
    groups = {}
    for k in ("K24", "K25", "K27"):
        mine = [s for s in searches if f".{k}." in s["target"]]
        here = sum(s["cpu_seconds"] for s in mine)
        theirs = sum(s["author_seconds"] for s in mine)
        groups[k] = {
            "searches": len(mine), "cpu_seconds": round(here, 1), "author_seconds": theirs,
            "ratio": round(here / theirs, 3) if theirs else None,
        }  # fmt: skip
    other = [r for r in rows if not str(r["target"]).startswith("SqCover.")]

    final = [
        json.loads(line)
        for line in (final_dir / "final.jsonl").read_text(encoding="utf-8").splitlines()
    ]
    problems += [f"{s['step']}: exit {s['exit']}" for s in final if s["exit"] != 0]
    found = axioms_by_theorem((final_dir / "build-final.log").read_text(encoding="utf-8"))
    theorems = {}
    for name in WITH_EVALUATIONS:
        names = found.get(name, [])
        native = {a for a in names if "._native.native_decide.ax_" in a}
        others = sorted(set(names) - native - STANDARD)
        theorems[name] = {
            "standard": sorted(set(names) & STANDARD), "evaluations": len(native),
            "other": others,
        }  # fmt: skip
        if len(native) != 54 or others or set(names) & STANDARD != STANDARD:
            problems.append(f"{name}: unexpected axioms")
    here_lines = [
        line.rstrip()
        for line in (final_dir / "axioms.log").read_text(encoding="utf-8").splitlines()
    ]
    author_lines = [
        line.rstrip() for line in author_axioms.read_text(encoding="utf-8").splitlines()
    ]
    same = here_lines == author_lines
    if not same:
        problems.append("the report of Axioms.lean differs from the source's axioms.txt")

    spent = sum(float(r["cpu_seconds"]) for r in rows)
    summary = {
        "searches_true": len(searches),
        "searches_of": len(author),
        "by_certificate": groups,
        "cpu_seconds_of_the_searches": round(sum(s["cpu_seconds"] for s in searches), 1),
        "author_seconds_of_the_searches": sum(author.values()),
        "largest_search_cpu_seconds": max(s["cpu_seconds"] for s in searches),
        "lines_in_the_replay_log": len(rows),
        "cpu_seconds_of_every_line_in_the_replay_log": round(spent, 1),
        "lines_that_are_not_searches": len(other),
        "lines_with_a_nonzero_exit": [
            {"target": r["target"], "exit": r["exit"], "cpu_seconds": r["cpu_seconds"]}
            for r in rows if r["exit"] != 0
        ],
        "final_steps": final,
        "axioms_of_the_theorems": theorems,
        "axioms_report_lines": len(here_lines),
        "axioms_report_equals_the_source's_axioms_txt": same,
        "problems": problems,
        "searches": searches,
    }  # fmt: skip
    out.write_text(json.dumps(summary, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    brief = {k: v for k, v in summary.items() if k != "searches"}
    sys.stdout.write(json.dumps(brief, indent=1, ensure_ascii=False) + "\n")
    return 1 if problems else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
