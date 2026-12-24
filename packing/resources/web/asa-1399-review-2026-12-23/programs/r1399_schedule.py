"""Scheduler of the replay (lane-r1399): cheapest first, one evaluation per process.

Reads QUEUE (one Lake target per line, in the order to run them) and starts
`r1399_replay.py` for one target at a time on a free core.  The number of streams follows
the lane's load rule.  The one-minute load average less this scheduler's own running
streams is the load of everybody else: at 2 or more there is one stream, below 2 two
streams (the coordinator's rule from 23:31 UTC on 23 December: two streams once the load
drops under 3; before that the rule here allowed a third stream below 0.7, which never
came into play).  A target that already has a line with exit code 0 in LOG is
skipped.  A target is started only if the CPU seconds recorded in LOG, plus 1.05 times
the author's seconds of the targets in flight and of the target itself (from
`author-seconds.json` beside this file), stay within CAP; a target that does not fit is
passed over for a cheaper one.  Nothing is started once the file STOP exists.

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
    price: dict[str, float] = json.loads((HERE / "author-seconds.json").read_text(encoding="utf-8"))
    running: dict[str, subprocess.Popen[bytes]] = {}
    flying: dict[str, str] = {}
    while todo or running:
        for core in [c for c, child in running.items() if child.poll() is not None]:
            del running[core]
            del flying[core]
        others = os.getloadavg()[0] - len(running)
        allowed = 2 if others < 2 else 1
        committed = recorded(log)[1] + 1.05 * sum(price[t] for t in flying.values())
        fits = [t for t in todo if committed + 1.05 * price[t] <= cap]
        halted = stop.exists() or not fits
        if halted and not running:
            break
        if not halted and len(running) < allowed:
            core = next(c for c in CORES if c not in running)
            target = fits[0]
            todo.remove(target)
            flying[core] = target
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
