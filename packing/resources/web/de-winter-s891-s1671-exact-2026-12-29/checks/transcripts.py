"""Read the source's run transcripts as data and check that they say what its prose says.

Written for the triage of jlevy/squares#1496 (bead think-tqpp). It runs no program of
the source and decides nothing about the bound: it checks that each transcript of
``logs/`` covers every start column once with no open box, that its deficit line is
``K^2`` less the exact total ``README.md`` states, that a full run ends in its PROVED
line, and that the totals agree with ``Proof.pdf`` page 5 and ``README.md``.

A row ``start column c done: bounds B, accepted boxes A, special S, open O, T s`` is
cumulative over the columns of one invocation, so an invocation's totals are its last
row's, and runs over disjoint columns add.

Usage, from ``packing/``::

    .venv/bin/python -I PACKET/checks/transcripts.py LOGS_DIRECTORY
"""

import re
import sys
from fractions import Fraction
from itertools import pairwise
from pathlib import Path

ROW = re.compile(
    r"start column\s+(\d+) done: bounds (\d+), accepted boxes (\d+), special (\d+), "
    r"open (\d+), (\d+) s"
)
DEFICIT = re.compile(r"K\^2 - total mass = (\d+) / (\d+) = [0-9.]+\.\.\., so c = (\d+)")
MINIMUM = re.compile(r"smallest accepted bound: ([1-9]\d*) ticks of 1/\(576\*2\^44\)")

#: The totals ``README.md`` states for each side.
MASS = {
    30: Fraction(61_227_824_286_507, 68_719_476_736),
    41: Fraction(344_487_905_059_219, 206_158_430_208),
}
COUNT = {30: 891, 41: 1671}
#: ``Proof.pdf`` page 5: bound evaluations, terminal boxes accepted, outside the quarter,
#: smallest accepted bound in ticks, for the AVX-512 runs ``side30.log`` and ``side41.log``.
PAGE5 = {
    30: (142_601_987, 72_882_884, 335_419, 4_863),
    41: (440_820_572, 223_447_320, 784_364, 1_635),
}
#: ``README.md``: combined bound evaluations of the unmodified upstream checker's runs.
UPSTREAM = {30: 2_990_378_862, 41: 9_123_315_302}
#: The files: full runs of verify.c, and the upstream checker's runs in parts.
FULL = {"side30.log": 30, "side41.log": 41, "scalar30.log": 30, "scalar41.log": 41}
PARTS = {
    30: ["upstream30a.log", "upstream30b.log", "upstream30c.log"],
    41: ["upstream41a.log", "upstream41b.log", "upstream41c.log"],
}


def invocations(text: str) -> list[list[str]]:
    """Split a transcript into invocations, each starting at its deficit line."""
    runs: list[list[str]] = []
    for line in text.splitlines():
        if DEFICIT.fullmatch(line):
            runs.append([])
        if not runs:
            raise ValueError("a line comes before the first deficit line")
        runs[-1].append(line)
    return runs


def check_run(run: list[str], side: int) -> tuple[list[int], tuple[int, int, int], str]:
    """Check one invocation: its deficit, its rows and its last line."""
    head = DEFICIT.fullmatch(run[0])
    if head is None:
        raise ValueError("no deficit line")
    numerator, denominator, c = (int(g) for g in head.groups())
    if (
        Fraction(numerator, denominator) != side * side - MASS[side]
        or c != side * side - COUNT[side]
    ):
        raise ValueError(f"deficit line {run[0]!r} disagrees with the stated mass")
    rows = [tuple(int(g) for g in m.groups()) for line in run if (m := ROW.fullmatch(line))]
    if any(row[4] for row in rows):
        raise ValueError("an open box")
    for earlier, later in pairwise(rows):
        if any(b < a for a, b in zip(earlier[1:4], later[1:4], strict=True)):
            raise ValueError("a cumulative count decreases")
    columns = [row[0] for row in rows]
    last = rows[-1]
    return columns, (last[1], last[2], last[3]), run[-1]


def check_full(path: Path, side: int) -> list[str]:
    """A full run: one invocation over every column, ending in its PROVED line."""
    (run,) = invocations(path.read_text(encoding="utf-8"))
    columns, totals, final = check_run(run, side)
    expected = list(range((side + 1) // 2))
    minimum = MINIMUM.fullmatch(run[-2])
    proved = f"PROVED: s({side}^2-{side * side - COUNT[side]}) = s({COUNT[side]}) = {side}"
    ok = (
        columns == expected
        and final == proved
        and minimum is not None
        and len(run) == len(expected) + 3
    )
    out = [
        (
            f"{path.name}: columns 0..{expected[-1]} once each: {columns == expected}; open 0;"
            f" bounds {totals[0]:,}, accepted {totals[1]:,}, outside {totals[2]:,};"
            f" minimum {minimum.group(1) if minimum else '?'} ticks; '{final}'"
        )
    ]
    if path.name.startswith("side"):
        stated = (*totals, int(minimum.group(1)) if minimum else -1)
        agrees = stated == PAGE5[side]
        ok = ok and agrees
        out.append(f"  Proof.pdf page 5 totals: {'agree' if agrees else 'DIFFER'}")
    out.append(f"  {'PASS' if ok else 'FAIL'}")
    return out


def check_parts(directory: Path, side: int) -> list[str]:
    """The upstream checker's runs: together every column once, totals as stated."""
    seen: list[int] = []
    bounds = 0
    finals: list[str] = []
    for name in PARTS[side]:
        for run in invocations((directory / name).read_text(encoding="utf-8")):
            columns, totals, final = check_run(run, side)
            seen.extend(columns)
            bounds += totals[0]
            finals.append(f"{name} {columns[0]}..{columns[-1]}: {final[:40]}")
    expected = list(range((side + 1) // 2))
    ok = sorted(seen) == expected and len(seen) == len(expected) and bounds == UPSTREAM[side]
    once = sorted(seen) == expected
    return [
        (
            f"upstream side {side}: {len(finals)} invocations; columns once each: {once};"
            f" open 0; combined bounds {bounds:,} (stated {UPSTREAM[side]:,})"
        ),
        *(f"  {f}" for f in finals),
        f"  {'PASS' if ok else 'FAIL'}",
    ]


def main(argv: list[str]) -> int:
    """Check every transcript in the directory ``argv[0]`` and print the receipt."""
    if len(argv) != 1:
        sys.stderr.write(__doc__ or "")
        return 2
    directory = Path(argv[0])
    out: list[str] = []
    for side in (30, 41):
        boxes = ((side + 1) // 2 * 24) ** 2 * 27
        out.append(f"side {side}: starting boxes ((K + 1)//2 * 24)^2 * 27 = {boxes:,}")
    for name, side in FULL.items():
        out.extend(check_full(directory / name, side))
    for side in (30, 41):
        out.extend(check_parts(directory, side))
    sys.stdout.write("\n".join(out) + "\n")
    return 0 if not any(line.strip() == "FAIL" for line in out) else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
