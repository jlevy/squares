"""The replay table of the review, from the replay log (lane-r1399).

Reads `replay.jsonl` and `author-seconds.json` and prints two Markdown tables and the
totals: the 14 tests that are not searches, and the 40 searches by certificate and row
with the author's seconds beside the CPU seconds seen here.  The last line recorded for
a target is the one that counts; earlier lines of the same target are counted as
repeated attempts and their CPU seconds are part of the total spent.

Usage: python3 r1399_table.py replay.jsonl author-seconds.json
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

OTHER = [
    ("K24", "T24.K = 24"), ("Tab24", "tabOK T24 = true"), ("Lin24", "linOK T24 = true"),
    ("Mass24", "massOK T24 568 = true"), ("K25", "T25.K = 25"), ("Tab25", "tabOK T25 = true"),
    ("Lin25", "linOK T25 = true"), ("Mass25", "massOK T25 617 = true"),
    ("Tab27", "tabOK T27 = true"), ("Lin27", "linOK T27 = true"), ("Per27", "perOK T27 = true"),
    ("Mid27", "midOK T27 = true"), ("Tot27", "totOK T27 = true"),
    ("Near27", "∀ j < 12, rowOK T27 j = true"),
]  # fmt: skip
PLANTED = [("FalseMass24", "massOK T24 567 = true"), ("FalseK24", "T24.K = 25")]


def main(argv: list[str]) -> int:
    rows = [json.loads(line) for line in Path(argv[1]).read_text(encoding="utf-8").splitlines()]
    author: dict[str, int] = json.loads(Path(argv[2]).read_text(encoding="utf-8"))
    last = {str(r["target"]): r for r in rows}
    out = sys.stdout.write
    out("| Test | Result here | CPU s |\n| --- | --- | ---: |\n")
    for name, text in OTHER:
        r = last.get(f"R1399T.{name}")
        result = "not run" if r is None else "`true`" if r["exit"] == 0 else "FAILED"
        out(f"| `{text}` | {result} | {'' if r is None else r['cpu_seconds']} |\n")
    for name, text in PLANTED:
        r = last.get(f"R1399T.{name}")
        result = "not run" if r is None else "refused, as it must be" if r["exit"] != 0 else "ACCEPTED"
        out(f"| planted: `{text}` | {result} | {'' if r is None else r['cpu_seconds']} |\n")
    out("\n| Row | $k = 24$: author s | here CPU s | $k = 25$: author s | here CPU s ")
    out("| pattern: author s | here CPU s |\n| ---: | ---: | ---: | ---: | ---: | ---: | ---: |\n")
    done = failed = 0
    here_total = author_done = author_left = 0.0
    left: list[str] = []
    sums = {k: [0.0, 0.0, 0] for k in (24, 25, 27)}
    for j in range(14):
        cells = [str(j)]
        for k in (24, 25, 27):
            target = f"SqCover.K{k}.Row{j}"
            if target not in author:
                cells += ["", ""]
                continue
            r = last.get(target)
            if r is None:
                cells += [str(author[target]), "not run"]
                author_left += author[target]
                left.append(target)
            elif r["exit"] == 0:
                cells += [str(author[target]), f"{r['cpu_seconds']:.0f}, `true`"]
                done += 1
                here_total += r["cpu_seconds"]
                author_done += author[target]
                sums[k][0] += author[target]
                sums[k][1] += r["cpu_seconds"]
                sums[k][2] += 1
            else:
                cells += [str(author[target]), f"exit {r['exit']} after {r['cpu_seconds']:.0f}"]
                failed += 1
                author_left += author[target]
                left.append(target)
        out("| " + " | ".join(cells) + " |\n")
    cells = ["rows run"]
    for k in (24, 25, 27):
        cells += [f"{sums[k][0]:.0f}", f"{sums[k][1]:.0f} in {sums[k][2]}"]
    out("| " + " | ".join(cells) + " |\n\n")
    spent = sum(float(r["cpu_seconds"]) for r in rows)
    summary = {
        "searches_true": done,
        "searches_failed_or_stopped": failed,
        "searches_not_run": len(left) - failed,
        "cpu_seconds_of_true_searches": round(here_total, 1),
        "author_seconds_of_the_same": author_done,
        "ratio": round(here_total / author_done, 3) if author_done else None,
        "author_seconds_of_what_is_left": author_left,
        "left": left,
        "cpu_seconds_of_every_line_in_the_log": round(spent, 1),
        "lines": len(rows),
    }
    out(json.dumps(summary, indent=1) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
