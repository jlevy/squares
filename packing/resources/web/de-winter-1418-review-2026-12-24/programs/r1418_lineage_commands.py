#!/usr/bin/env python3
"""Print the argument lists of the lineage runs that `subjects.json` lists.

One line per run of `r1395_parent.py` or `r1418_parent_tilted.py`, tab-separated: the
`--out` path, `--grid M:SIDE` where the run is a grid calibration, and the two labelled
witness files. This is the generator lane-r1418 ran before the lineage measurement; it
was kept beside the lane's shell scripts and joined the packet, tidied and otherwise
unchanged, when the README was written. It measures nothing.

The grid calibration replaces the packing of fewer squares by the square grid of its own
count in a box of its own side. Sides are binary64: the issue's 12-place figure for a new
packing, the manifest's `side_float` for a standing one, and the side of the
`standing-comparison` or `contraction` receipt, rounded to binary64, for the three
certificates of issue 1395.

    python3 -I r1418_lineage_commands.py SUBJECTS MANIFEST COPY_DIR OUT_DIR
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

# The exact sides of the three issue 1395 certificates, to binary64, as the review of
# that issue recorded them (its out/summary.json).
SIDE_1395 = {342: 18.964037704963315, 461: 21.928531958758574, 542: 23.775215989680300}


def main() -> int:
    subjects, manifest, copy, out = sys.argv[1:5]
    spec: dict[str, Any] = json.loads(Path(subjects).read_text(encoding="utf-8"))
    entries = json.loads(Path(manifest).read_text(encoding="utf-8"))["entries"]
    standing_side = {e["n"]: e["side_float"] for e in entries}
    new_side = {s["n"]: float(s["claimed12"]) for s in spec["subjects"]}
    lineage = spec["lineage"]
    commands: list[list[str]] = []

    def standing(n: int) -> str:
        return f"standing-{n}={copy}/standing/n-{n:04d}.yaml"

    def new(n: int) -> str:
        return f"issue1418-{n}={copy}/new/n-{n:04d}.yaml"

    def earlier(n: int) -> str:
        return f"issue1395-{n}={copy}/issue1395/n-{n:04d}.yaml"

    def add(name: str, first: str, second: str, grid: str | None = None) -> None:
        command = ["--out", f"{out}/parent-{name}.json"]
        if grid is not None:
            command += ["--grid", grid]
        commands.append([*command, first, second])

    def grid_pair(name: str, n: int, m: int, m_side: float, other: str) -> None:
        if n <= m:
            add(name, new(n), other, f"{n}:{new_side[n]}")
        else:
            add(name, other, new(n), f"{m}:{m_side}")

    for a, b in lineage["new_against_new"]:
        add(f"n{a:04d}-issue1418-n{b:04d}", new(a), new(b))
        add(f"n{a:04d}-grid-issue1418-n{b:04d}", new(a), new(b), f"{a}:{new_side[a]}")
    for a, b in lineage["new_against_issue1395"]:
        add(f"n{a:04d}-issue1395-n{b:04d}", new(a), earlier(b))
        if a != b:
            grid_pair(f"n{a:04d}-grid-issue1395-n{b:04d}", a, b, SIDE_1395[b], earlier(b))
    add("n0794-standing-n0738", new(794), standing(738))
    grid_pair("n0794-grid-n0738", 794, 738, standing_side[738], standing(738))
    for n_text, starts in lineage["standing_starts"].items():
        n = int(n_text)
        for m in starts:
            add(f"n{n:04d}-standing-n{m:04d}", new(n), standing(m))
            if m != n:
                grid_pair(f"n{n:04d}-grid-n{m:04d}", n, m, standing_side[m], standing(m))
        other = lineage["other_count"][n_text]
        add(f"n{n:04d}-other-n{other:04d}", new(n), standing(other))
    for command in commands:
        sys.stdout.write("\t".join(command) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
