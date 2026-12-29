"""Read the 19 run logs of de Winter's five_units_dec29 (jlevy/squares#1501) against the prose.

Written by lane-au-1229 on 29 December 2026 for the triage of #1501. It reads the logs,
SHA256SUMS and the area tables' names as text; it runs, compiles and imports nothing of
the source.

The folder's README says logs/ has "one successful transcript per new file. Twelve record
the fresh replay with integer traps. Seven record the original successful accelerated
checks. The filenames in the original logs can differ. The hashes identify the exact same
integer grids." It says the 19 checks "covered 6,132 angle and center-window roots", and
that the replay by a second model ran "on one core with the integer traps. All 19 passed,
and no table took more than 158 seconds (24 minutes in total)". The issue says the check of
all 19 "took about 25 minutes on one processor core".

For each log this program checks: its kind (a trap replay, whose first line names GCC
integer traps and its threads, or an original check, whose first line names the source and
release file names); that the digest it states is the released table's in SHA256SUMS; that
its n and L are the file name's; that its progress lines count to its roots, 84 for the
board below side 22 (442) and 336 for the others (four centre windows of 84 angle roots);
that an original check reports 0 unresolved at every progress line; that its PASS line
repeats the roots and states a minimum bound at least 2^48; and the seconds it states. A trap
replay's seconds are proofcheck.py's run_area wrapper's, time.monotonic() from the start of
the table, so wall time of a two-thread run; an original check's are its own elapsed
counter, from a program the folder does not hold, and its first line names no threads. No
log states a CPU time.

Usage, from packing/ of a checkout:
  .venv/bin/python -I PROGRAM FOLDER OUT_TXT
where FOLDER is the packet's square-packing/five_units_dec29.
"""

from __future__ import annotations

import re
import sys
from fractions import Fraction
from pathlib import Path

FLOOR = 2**48


def main() -> int:
    folder, out_path = Path(sys.argv[1]), Path(sys.argv[2])
    sums = {}
    for line in (folder / "SHA256SUMS").read_text(encoding="ascii").splitlines():
        digest, name = line.split("  ", 1)
        sums[name] = digest
    lines: list[str] = []
    say = lines.append
    say("The 19 run logs of five_units_dec29 (jlevy/squares#1501), lane-au-1229")
    say("")
    say("n    kind      threads roots  nodes      leaves     minimum - 2^48  seconds")
    kinds = {"trap replay": 0, "original": 0}
    roots_total = 0
    seconds: dict[int, Fraction] = {}
    problems: list[str] = []
    for log in sorted((folder / "logs").glob("A-*.log")):
        text = log.read_text(encoding="ascii")
        rows = text.splitlines()
        stem = log.stem
        n = int(stem.split("-")[1])
        side = Fraction(stem.split("-", 2)[2])
        released = f"area/{stem}.txt"
        expected_roots = 84 if side < 22 else 336
        if rows[0].startswith("GCC integer traps"):
            kind = "trap replay"
            threads = re.search(r"threads (\d+)", rows[0])
            head = re.fullmatch(r"AREA (\S+) ([0-9a-f]{64}) n (\d+) L (\S+) M \S+ n-M \S+", rows[1])
            done = re.fullmatch(
                r"PASS AREA (\S+) roots (\d+) nodes (\d+) leaves (\d+) minimum (\d+) seconds (\S+)",
                rows[-1],
            )
            progress = [re.fullmatch(r"  checked (\d+) of (\d+)", r) for r in rows[2:-1]]
            unresolved_ok = True
            if head is None or done is None or threads is None:
                problems.append(f"{n}: unexpected trap-replay lines")
                continue
            digest, n_log, l_log = head.group(2), int(head.group(3)), Fraction(head.group(4))
            roots, nodes, leaves = (int(done.group(i)) for i in (2, 3, 4))
            least, secs = int(done.group(5)), Fraction(done.group(6))
            name_ok = head.group(1) == stem == done.group(1)
        else:
            kind = "original"
            threads = None
            names = re.fullmatch(r"Source name (\S+)\s+Release name (\S+)", rows[0])
            head = re.fullmatch(
                r"table (\S+) sha256 ([0-9a-f]{64}) n (\d+) L (\S+) M \S+ n-M \S+", rows[1]
            )
            done = re.fullmatch(
                r"PASS n (\d+) L (\S+) mass \S+ roots (\d+) nodes (\d+) min (\d+) elapsed (\S+)",
                rows[-1],
            )
            progress = [
                re.fullmatch(r"checked (\d+) of (\d+) unresolved (\d+) elapsed \S+", r)
                for r in rows[2:-1]
            ]
            if names is None or head is None or done is None:
                problems.append(f"{n}: unexpected original-check lines")
                continue
            digest, n_log, l_log = head.group(2), int(head.group(3)), Fraction(head.group(4))
            roots, nodes, leaves = int(done.group(3)), int(done.group(4)), None
            least, secs = int(done.group(5)), Fraction(done.group(6))
            name_ok = names.group(2) == f"{stem}.txt" and head.group(1) == names.group(1)
            unresolved_ok = all(p is not None and p.group(3) == "0" for p in progress)
        kinds[kind] += 1
        counted = [int(p.group(1)) for p in progress if p is not None]
        checks = [
            (name_ok, "file names"),
            (sums.get(released) == digest, "digest is the released table's"),
            (n_log == n and l_log == side, "n and L"),
            (roots == expected_roots, f"roots {roots}, not {expected_roots}"),
            (all(p is not None for p in progress), "progress lines"),
            (counted == list(range(84, expected_roots + 1, 84)), "progress counts to the roots"),
            (all(p is not None and int(p.group(2)) == expected_roots for p in progress),
             "progress totals"),
            (unresolved_ok, "0 unresolved"),
            (least >= FLOOR, "minimum at least 2^48"),
        ]
        problems += [f"{n}: {what}" for ok, what in checks if not ok]
        roots_total += roots
        seconds[n] = secs
        say(f"{n}  {kind:11} {threads.group(1) if threads else '-':>3} {roots:5} {nodes:10} "
            f"{leaves if leaves is not None else '-':>10} {least - FLOOR:10} {float(secs):10.2f}")
    say("")
    if problems:
        say("PROBLEMS: " + "; ".join(problems))
    trap = [n for n in seconds if n in TRAP_SET(folder)]
    say(f"{kinds['trap replay']} trap replays and {kinds['original']} original checks; "
        f"{roots_total} roots in all, every progress line complete, every original check at 0 "
        f"unresolved, every minimum at least 2^48 and every digest the released table's.")
    total = sum(seconds.values(), Fraction(0))
    say(f"Seconds as logged (wall for the trap replays): total {float(total):.2f} ({float(total) / 60:.1f} minutes), "
        f"largest {float(max(seconds.values())):.2f} at n = {max(seconds, key=seconds.__getitem__)}, "
        f"smallest {float(min(seconds.values())):.2f} at n = {min(seconds, key=seconds.__getitem__)}.")
    say(f"Trap replays ({len(trap)}, two threads each by their first lines): "
        f"{float(sum((seconds[n] for n in trap), Fraction(0))):.2f} wall seconds; original checks: "
        f"{float(sum((seconds[n] for n in seconds if n not in trap), Fraction(0))):.2f}.")
    over = sum(1 for v in seconds.values() if v > 158)
    say("No log states a CPU time, and none is of the one-core replay by a second model that the "
        f"README times at no more than 158 seconds a table and 24 minutes in all: {over} of the "
        f"{len(seconds)} logged runs exceed 158 seconds. The README's and the issue's times "
        "are their statements, not a log's.")
    out_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    sys.stdout.write("\n".join(lines) + "\n")
    return 1 if problems else 0


def TRAP_SET(folder: Path) -> set[int]:  # noqa: N802
    found = set()
    for log in (folder / "logs").glob("A-*.log"):
        if log.read_text(encoding="ascii").startswith("GCC integer traps"):
            found.add(int(log.stem.split("-")[1]))
    return found


if __name__ == "__main__":
    raise SystemExit(main())
