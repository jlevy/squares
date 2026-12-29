"""Read the source's run transcripts as data and check that they say what its prose says.

Written for the triage of jlevy/squares#1498 (bead think-mpqw), after the program of the
same name in the packet de-winter-s891-s1671-exact-2026-12-29. It runs no program of the
source and decides nothing about the bound. For each transcript of ``logs/`` it checks
that the file starts with the attribution line, that its deficit line is ``K^2`` less
the exact total ``README.md`` states with ``c = 9``, that a full run covers every start
column once with no open box and ends in its PROVED line, and that its totals agree with
the tables of ``README.md`` and ``Replay.md`` (and, for the eight-thread runs, page 5 of
``SquareMath-775-832.pdf``). It also compares every column row with the reference counts
of ``reference.py``, which it reads with ``ast.literal_eval`` and never imports or runs.

A row ``start column c done: bounds B, accepted boxes A, special S, open O, T s`` is
cumulative over the columns of one invocation. ``T`` is ``time(NULL)`` less the time at
the start of the column loop in ``verify.c``'s ``main``: whole wall-clock seconds, not
processor time. The CPU seconds in the prose are not in any log.

Usage, from ``packing/``::

    .venv/bin/python -I PACKET/checks/transcripts.py FOLDER
"""

import ast
import re
import sys
from fractions import Fraction
from itertools import pairwise
from pathlib import Path

ATTRIBUTION = "# GPT-6.3 Astra"
ROW = re.compile(
    r"start column\s+(\d+) done: bounds (\d+), accepted boxes (\d+), special (\d+), "
    r"open (\d+), (\d+) s"
)
DEFICIT = re.compile(r"K\^2 - total mass = (\d+) / (\d+) = [0-9.]+\.\.\., so c = (\d+)")
MINIMUM = re.compile(r"smallest accepted bound: ([1-9]\d*) ticks of 1/\(576\*2\^44\)")

#: The totals ``README.md`` states for each side, and the counts.
MASS = {
    28: Fraction(479_297_586_320_905, 618_475_290_624),
    29: Fraction(128_631_264_080_093, 154_618_822_656),
}
COUNT = {28: 775, 29: 832}
#: The starting boxes the issue, ``README.md`` and page 3 of the PDF state.
STARTING = {28: 3_048_192, 29: 3_499_200}
#: Each full run: its side, the reference table of ``reference.py`` its rows must equal,
#: and what the prose states of it: bound evaluations, accepted boxes, outside the
#: quarter, smallest accepted bound in ticks, threads, CPU seconds and wall seconds.
#: ``side`` and ``scalar`` are the four rows of ``README.md``'s table (and of
#: ``Replay.md``'s for the scalar runs), the rest ``Replay.md``'s; ``plain`` and
#: ``guided`` are also page 5 of the PDF, which gives no threads column.
FULL: dict[str, tuple[int, str, tuple[int, int, int, int, int, str, str]]] = {
    "side28.log": (
        28,
        "REFERENCE",
        (156_030_296, 79_386_245, 305_998, 22_089, 4, "694.91", "205.97"),
    ),
    "scalar28.log": (
        28,
        "SCALAR",
        (171_663_404, 87_199_980, 311_636, 5_470, 4, "951.94", "263.32"),
    ),
    "plain28.log": (
        28,
        "REFERENCE",
        (156_030_296, 79_386_245, 305_998, 22_089, 8, "713.58", "95.12"),
    ),
    "guided28.log": (
        28,
        "FAST",
        (79_386_245, 79_386_245, 305_998, 22_089, 8, "380.34", "48.56"),
    ),
    "scalarfast28.log": (
        28,
        "FAST_SCALAR",
        (95_878_961, 87_629_899, 311_406, 78_063, 8, "621.59", "88.61"),
    ),
    "side29.log": (
        29,
        "REFERENCE",
        (161_979_626, 82_461_065, 556_696, 10_426, 4, "817.40", "264.16"),
    ),
    "scalar29.log": (
        29,
        "SCALAR",
        (179_453_175, 91_195_714, 560_947, 17_422, 3, "1104.53", "406.15"),
    ),
    "plain29.log": (
        29,
        "REFERENCE",
        (161_979_626, 82_461_065, 556_696, 10_426, 8, "723.74", "102.60"),
    ),
    "guided29.log": (
        29,
        "FAST",
        (82_461_065, 82_461_065, 556_696, 10_426, 8, "406.89", "59.31"),
    ),
    "scalarfast29.log": (
        29,
        "FAST_SCALAR",
        (100_916_278, 91_686_500, 561_039, 17_422, 8, "577.49", "80.07"),
    ),
}
#: The unmodified upstream checker's runs: one start column each (``Replay.md``).
PARTIAL = {"upstream28.log": (28, 13), "upstream29.log": (29, 14)}


def references(path: Path) -> dict[str, dict[int, dict[str, object]]]:
    """The dictionaries ``reference.py`` assigns, read as literals."""
    tree = ast.parse(path.read_text(encoding="utf-8"))
    out: dict[str, dict[int, dict[str, object]]] = {}
    for node in tree.body:
        if isinstance(node, ast.Assign) and isinstance(node.targets[0], ast.Name):
            value = ast.literal_eval(node.value)
            if isinstance(value, dict):
                out[node.targets[0].id] = value
    return out


def body(path: Path) -> list[str]:
    """The lines of a transcript after its attribution line."""
    lines = path.read_text(encoding="utf-8").splitlines()
    if not lines or lines[0] != ATTRIBUTION:
        raise ValueError(f"{path.name} does not start with the attribution line")
    return lines[1:]


def check_head(line: str, side: int) -> None:
    """The deficit line: K^2 less the stated mass, and c = 9."""
    head = DEFICIT.fullmatch(line)
    if head is None:
        raise ValueError(f"no deficit line: {line!r}")
    numerator, denominator, c = (int(g) for g in head.groups())
    if Fraction(numerator, denominator) != side * side - MASS[side] or c != 9:
        raise ValueError(f"deficit line {line!r} disagrees with the stated mass")


def rows(lines: list[str]) -> list[tuple[int, ...]]:
    """The column rows, checked for open boxes and cumulative counts."""
    found = [tuple(int(g) for g in m.groups()) for line in lines if (m := ROW.fullmatch(line))]
    if any(row[4] for row in found):
        raise ValueError("an open box")
    for earlier, later in pairwise(found):
        if (
            any(b < a for a, b in zip(earlier[1:4], later[1:4], strict=True))
            or later[5] < earlier[5]
        ):
            raise ValueError("a cumulative count or time decreases")
    return found


def check_full(path: Path, side: int, table: list[list[int]], stated: tuple) -> list[str]:
    """A full run: every column once, the stated totals, its PROVED line."""
    lines = body(path)
    check_head(lines[0], side)
    found = rows(lines)
    columns = [row[0] for row in found]
    expected = list(range((side + 1) // 2))
    minimum = MINIMUM.fullmatch(lines[-2])
    proved = f"PROVED: s({side}^2-9) = s({COUNT[side]}) = {side}"
    last = found[-1]
    totals = (last[1], last[2], last[3], int(minimum.group(1)) if minimum else -1)
    wall = last[5]
    matches = [list(row[1:4]) for row in found] == table
    wall_ok = abs(wall - float(stated[6])) <= 1
    ok = (
        columns == expected
        and lines[-1] == proved
        and minimum is not None
        and len(lines) == len(expected) + 3
        and totals == stated[:4]
        and matches
        and wall_ok
    )
    return [
        (
            f"{path.name}: columns 0..{expected[-1]} once each: {columns == expected}; open 0;"
            f" bounds {totals[0]:,}, accepted {totals[1]:,}, outside {totals[2]:,};"
            f" minimum {totals[3]:,} ticks; '{lines[-1]}'"
        ),
        (
            f"  totals as the prose states: {totals == stated[:4]};"
            f" every column row as reference.py: {matches}"
        ),
        (
            f"  last row at {wall} s wall-clock; the prose states {stated[6]} wall-s"
            f" (within 1 s: {wall_ok}) and {stated[5]} CPU-s on {stated[4]} threads,"
            " which no log holds"
        ),
        f"  {'PASS' if ok else 'FAIL'}",
    ]


def check_partial(path: Path, side: int, column: int) -> list[str]:
    """An upstream run of one column: no open box, and its PARTIAL RUN line."""
    lines = body(path)
    check_head(lines[0], side)
    found = rows(lines)
    minimum = MINIMUM.fullmatch(lines[-2])
    final = f"PARTIAL RUN: columns {column} to {column} accepted, no claim"
    ok = [row[0] for row in found] == [column] and minimum is not None and lines[-1] == final
    last = found[-1]
    return [
        (
            f"{path.name}: column {column} only; open 0; bounds {last[1]:,},"
            f" accepted {last[2]:,}, outside {last[3]:,};"
            f" minimum {minimum.group(1) if minimum else '?'} ticks; {last[5]} s; '{lines[-1]}'"
        ),
        f"  {'PASS' if ok else 'FAIL'}",
    ]


def main(argv: list[str]) -> int:
    """Check every transcript in the folder ``argv[0]`` and print the receipt."""
    if len(argv) != 1:
        sys.stderr.write(__doc__ or "")
        return 2
    folder = Path(argv[0])
    tables = references(folder / "reference.py")
    out: list[str] = []
    for side in (28, 29):
        boxes = ((side + 1) // 2 * 24) ** 2 * 27
        out.append(
            f"side {side}: starting boxes ((K + 1)//2 * 24)^2 * 27 = {boxes:,}"
            f" (stated {STARTING[side]:,}: {boxes == STARTING[side]})"
        )
        if boxes != STARTING[side]:
            out.append("  FAIL")
    for name, (side, reference, stated) in FULL.items():
        table = tables[reference][side]["counts"]
        out.extend(check_full(folder / "logs" / name, side, table, stated))  # type: ignore[arg-type]
    for name, (side, column) in PARTIAL.items():
        out.extend(check_partial(folder / "logs" / name, side, column))
    sys.stdout.write("\n".join(out) + "\n")
    return 0 if not any(line.strip() == "FAIL" for line in out) else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
