"""Scheduler of the replay (lane-r1399): cheapest first, one evaluation per process.

Reads QUEUE (one Lake target per line, in the order to run them) and starts
`r1399_replay.py` for one target at a time on a free core.  The number of streams follows
the lane's load rule (one core while the load is above 2, up to three below).  The
one-minute load average less this scheduler's own running streams is the load of
everybody else: at 2 or more there is one stream, from 0.7 to 2 two streams (the machine
has four cores, so one stays free), below 0.7 three.  A target that already has a line with exit code 0 in LOG is
skipped.  No target is started once the CPU seconds recorded in LOG exceed CAP, or once
the file STOP exists.

Usage: python3 -I r1399_schedule.py BUILD_DIR TOOLCHAIN_BIN HOME LOG.jsonl QUEUE CAP STOP
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
import time
from pathlib import Path

CORES = ("3", "2", "1")
HERE = Path(__file__).resolve().parent


def recorded(log: Path) -> tuple[set[str], float]:
    done: set[str] = set()
    cpu = 0.0
    if log.exists():
        for line in log.read_text(encoding="utf-8").splitlines():
            row = json.loads(line)
            cpu += float(row["cpu_seconds"])
            if row["exit"] == 0:
                done.add(str(row["target"]))
    return done, cpu


def main(argv: list[str]) -> int:
    build, tool_bin, home = argv[1:4]
    log, queue, cap, stop = Path(argv[4]), Path(argv[5]), float(argv[6]), Path(argv[7])
    todo = [t for t in queue.read_text(encoding="utf-8").split() if t not in recorded(log)[0]]
    running: dict[str, subprocess.Popen[bytes]] = {}
    while todo or running:
        for core in [c for c, child in running.items() if child.poll() is not None]:
            del running[core]
        others = os.getloadavg()[0] - len(running)
        allowed = 3 if others < 0.7 else 2 if others < 2 else 1
        halted = stop.exists() or recorded(log)[1] > cap
        if halted and not running:
            break
        if todo and not halted and len(running) < allowed:
            core = next(c for c in CORES if c not in running)
            target = todo.pop(0)
            command = [
                sys.executable,
                "-I",
                str(HERE / "r1399_replay.py"),
                build,
                tool_bin,
                home,
            ]
            running[core] = subprocess.Popen([*command, core, str(log), target])
            sys.stdout.write(
                f"{time.strftime('%H:%M:%S')} start {target} core {core} others {others:.2f}\n"
            )
            sys.stdout.flush()
            time.sleep(75)  # let the load average see the new stream before the next decision
            continue
        time.sleep(5)
    sys.stdout.write(f"left in the queue: {' '.join(todo) or 'nothing'}\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
