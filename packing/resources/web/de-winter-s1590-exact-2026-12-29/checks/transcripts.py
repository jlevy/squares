"""Read the source's run transcript and launcher as data and check them against its prose.

Written for the triage of jlevy/squares#1500 (bead think-9c2z), after the programs of the
same name in the packets de-winter-s891-s1671-exact-2026-12-29 and
de-winter-s775-s832-exact-2026-12-29. It runs, compiles and imports no program of the
source and decides nothing about the bound.

For ``search-replay.log``, the one transcript of the folder, it checks that the deficit
line is ``K^2`` less the exact total ``README.md`` states with ``c = 10``, that the run
covers every start column once with no open box and cumulative counts, that it ends in
its smallest-bound and PROVED lines, that its totals are those of the README, and what
the shell timing after them says. A row ``start column c done: bounds B, accepted boxes
A, special S, open O, T s`` is cumulative over the columns of one invocation; ``T`` is
``time(NULL)`` less the time at the start of the column loop in ``verify.c``'s ``main``,
whole wall-clock seconds. The three lines ``real``, ``user`` and ``sys`` after the run
are a shell's ``time`` report: ``real`` is wall-clock time, and ``user`` plus ``sys`` is
the processor time summed over threads.

For ``replay.py`` it reads, with ``ast`` and never by importing it, the SHA-256 digests
it requires of ``side40.txt`` and ``verify.c`` and the total it requires, and compares
them with the retained files and the README.

Usage, from ``packing/``::

    .venv/bin/python -I PACKET/checks/transcripts.py FOLDER
"""

import ast
import hashlib
import re
import sys
from fractions import Fraction
from itertools import pairwise
from pathlib import Path

SIDE, COUNT, C = 40, 1590, 10
#: The total ``README.md`` states.
MASS = Fraction(54_631_577_338_267, 34_359_738_368)
#: The starting boxes ``README.md`` states.
STARTING = 6_220_800
#: What ``README.md`` states of the first run: bound evaluations ("checked ... boxes"),
#: accepted leaves, and the least accepted bound in ticks of 1/(576 * 2^44); and its
#: "about 47 CPU minutes".
STATED = (476_948_018, 241_358_891, 24_376)
STATED_CPU_MINUTES = 47
ROW = re.compile(
    r"start column\s+(\d+) done: bounds (\d+), accepted boxes (\d+), special (\d+), "
    r"open (\d+), (\d+) s"
)
DEFICIT = re.compile(r"K\^2 - total mass = (\d+) / (\d+) = [0-9.]+\.\.\., so c = (\d+)")
MINIMUM = re.compile(r"smallest accepted bound: ([1-9]\d*) ticks of 1/\(576\*2\^44\)")
TIMING = re.compile(r"(real|user|sys)\t(\d+)m(\d+)\.(\d{3})s")


def seconds(minutes: str, whole: str, millis: str) -> Fraction:
    """A shell timing field as an exact number of seconds."""
    return 60 * int(minutes) + int(whole) + Fraction(int(millis), 1000)


def check_log(name: str, text: str) -> list[str]:
    """The run: its deficit line, its rows, its closing lines and its timing."""
    lines = text.splitlines()
    out: list[str] = []
    head = DEFICIT.fullmatch(lines[0]) if lines else None
    if head is None:
        return [f"{name}: no deficit line", "  FAIL"]
    numerator, denominator, c = (int(g) for g in head.groups())
    deficit_ok = Fraction(numerator, denominator) == SIDE * SIDE - MASS and c == C
    found = [tuple(int(g) for g in m.groups()) for line in lines if (m := ROW.fullmatch(line))]
    columns = [row[0] for row in found]
    expected = list(range((SIDE + 1) // 2))
    open_boxes = sum(row[4] for row in found)
    cumulative = all(
        all(b >= a for a, b in zip(earlier[1:4], later[1:4], strict=True))
        and later[5] >= earlier[5]
        for earlier, later in pairwise(found)
    )
    if not found:
        return [f"{name}: no column row", "  FAIL"]
    run = lines[: 1 + len(found) + 2]
    contiguous = all(ROW.fullmatch(line) for line in run[1:-2])
    minimum = MINIMUM.fullmatch(run[-2])
    proved = f"PROVED: s({SIDE}^2-{C}) = s({COUNT}) = {SIDE}"
    last = found[-1]
    totals = (last[1], last[2], int(minimum.group(1)) if minimum else -1)
    trailer = lines[len(run) :]
    timing = {
        m.group(1): seconds(*m.groups()[1:])
        for line in trailer
        if (m := TIMING.fullmatch(line))
    }
    trailer_ok = (
        trailer[:1] == [""] and len(trailer) == 4 and set(timing) == {"real", "user", "sys"}
    )
    wall, user, system = timing.get("real", -1), timing.get("user", -1), timing.get("sys", -1)
    wall_ok = abs(wall - last[5]) <= 1
    cpu_ok = int(user // 60) == STATED_CPU_MINUTES
    ok = (
        deficit_ok
        and contiguous
        and columns == expected
        and open_boxes == 0
        and cumulative
        and run[-1] == proved
        and minimum is not None
        and totals == STATED
        and trailer_ok
        and wall_ok
        and cpu_ok
    )
    out.extend(
        [
            (
                f"{name}: deficit line {numerator}/{denominator} = K^2 - stated mass,"
                f" c = {c}: {deficit_ok}"
            ),
            (
                f"  columns 0..{expected[-1]} once each, in consecutive rows:"
                f" {columns == expected and contiguous}; open {open_boxes};"
                f" cumulative counts and times: {cumulative}"
            ),
            (
                f"  bounds {totals[0]:,}, accepted {totals[1]:,}, special {last[3]:,};"
                f" minimum {totals[2]:,} ticks; '{run[-1]}'"
            ),
            f"  totals as README.md states: {totals == STATED}",
            (
                f"  {len(run)} lines of run, then a blank line and the shell's timing:"
                f" {trailer_ok}; real {float(wall):.3f} s, user {float(user):.3f} s,"
                f" sys {float(system):.3f} s"
            ),
            (
                f"  last row at {last[5]} s wall-clock, within 1 s of real: {wall_ok};"
                f" user + sys = {float(user + system):.3f} CPU-s"
                f" = {float((user + system) / 60):.2f} CPU-min, user {int(user // 60)} min"
                f" {float(user % 60):.3f} s, the README's 'about {STATED_CPU_MINUTES} CPU"
                f" minutes': {cpu_ok}; user / real = {float(user / wall):.2f}"
            ),
            (
                "  the README's 21-minute repeat on one core and the issue's 20 to 50"
                " minutes of processor time are prose; no log holds them"
            ),
            f"  {'PASS' if ok else 'FAIL'}",
        ]
    )
    return out


def log_controls(text: str) -> list[str]:
    """Altered copies of the transcript, each of which ``check_log`` must fail."""
    lines = text.splitlines(keepends=True)
    row = next(i for i, line in enumerate(lines) if ROW.match(line))
    cases = {
        "a column row removed": "".join(lines[:row] + lines[row + 1 :]),
        "an open box": text.replace(", open 0, ", ", open 1, ", 1),
        "c = 9 in the deficit line": text.replace("so c = 10", "so c = 9", 1),
        "the PROVED line removed": text.replace("PROVED: s(40^2-10) = s(1590) = 40\n", ""),
        "another total of bound evaluations": text.replace(
            "bounds 476948018", "bounds 476948019"
        ),
        "a failed start between two rows": "".join(
            [*lines[: row + 1], "failed 0 0 0 0 0 0 0 0 0 0 0 0 0\n", *lines[row + 1 :]]
        ),
    }
    out = []
    for label, altered in cases.items():
        caught = check_log("control", altered)[-1].strip() == "FAIL"
        out.append(f"  control, {label}: {'refused' if caught else 'NOT REFUSED'}")
    return out


def launcher_constants(path: Path) -> dict[str, object]:
    """The module-level constants ``replay.py`` assigns, read as literals, and the total
    its ``mass`` function requires, read from its ``Fraction(a, b)`` call."""
    tree = ast.parse(path.read_text(encoding="utf-8"))
    out: dict[str, object] = {}
    for node in tree.body:
        if isinstance(node, ast.Assign) and isinstance(node.targets[0], ast.Name):
            try:
                out[node.targets[0].id] = ast.literal_eval(node.value)
            except ValueError:
                continue
    totals = [
        Fraction(ast.literal_eval(n.args[0]), ast.literal_eval(n.args[1]))
        for n in ast.walk(tree)
        if isinstance(n, ast.Call)
        and isinstance(n.func, ast.Name)
        and n.func.id == "Fraction"
        and len(n.args) == 2
        and all(isinstance(a, ast.Constant) for a in n.args)
    ]
    out["required totals"] = totals
    return out


def check_launcher(folder: Path) -> list[str]:
    """The launcher's pins against the retained files and the README's total."""
    constants = launcher_constants(folder / "replay.py")
    table = hashlib.sha256((folder / "side40.txt").read_bytes()).hexdigest()
    source = hashlib.sha256((folder / "verify.c").read_bytes()).hexdigest()
    table_ok = constants.get("TABLE") == table
    source_ok = constants.get("SOURCE") == source
    total_ok = constants.get("required totals") == [MASS]
    return [
        f"replay.py: TABLE = sha256 of side40.txt ({table[:16]}...): {table_ok}",
        f"  SOURCE = sha256 of verify.c ({source[:16]}...): {source_ok}",
        f"  the one total it requires equals the README's: {total_ok}",
        f"  {'PASS' if table_ok and source_ok and total_ok else 'FAIL'}",
    ]


def main(argv: list[str]) -> int:
    """Check the transcript and launcher in the folder ``argv[0]`` and print the receipt."""
    if len(argv) != 1:
        sys.stderr.write(__doc__ or "")
        return 2
    folder = Path(argv[0])
    boxes = ((SIDE + 1) // 2 * 24) ** 2 * 27
    out = [
        (
            f"side {SIDE}: starting boxes ((K + 1)//2 * 24)^2 * 27 = {boxes:,}"
            f" (stated {STARTING:,}: {boxes == STARTING})"
        )
    ]
    if boxes != STARTING:
        out.append("  FAIL")
    log = (folder / "search-replay.log").read_text(encoding="utf-8")
    out.extend(check_log("search-replay.log", log))
    controls = log_controls(log)
    out.extend(controls)
    if any(line.endswith("NOT REFUSED") for line in controls):
        out.append("  FAIL")
    out.extend(check_launcher(folder))
    sys.stdout.write("\n".join(out) + "\n")
    return 0 if not any(line.strip() == "FAIL" for line in out) else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
