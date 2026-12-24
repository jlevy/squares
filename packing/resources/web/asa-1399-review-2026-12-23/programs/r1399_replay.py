"""Replay of evaluations one at a time (lane-r1399).

Each TARGET is one Lake module whose only work is one evaluation by `native_decide`
(a search module of the source, or one of the lane's `R1399T` modules that restate one of
the source's other tests).  The module is built with `lake build TARGET` on one core, with
no network and an empty environment.  A build that succeeds means the evaluation returned
`true`: `native_decide` is an error when the compiled program returns `false`, which the
two planted modules `R1399T.FalseMass24` and `R1399T.FalseK24` confirm.

One line of JSON per target is appended to LOG: exit code, whether Lake printed the
module as built, CPU seconds of the child processes, wall seconds and the peak resident
memory of the largest child.  The module is pinned to one core, so the limit of 3600
seconds of wall time is also a limit of 60 minutes of CPU time; at the limit the whole
process group is stopped and the exit code is recorded as -9.

Usage: python3 -I r1399_replay.py BUILD_DIR TOOLCHAIN_BIN HOME CORE LOG.jsonl TARGET...
"""

from __future__ import annotations

import json
import os
import resource
import signal
import subprocess
import sys
import time

LIMIT_SECONDS = 3600


def run(build: str, tool_bin: str, home: str, core: str, target: str) -> dict[str, object]:
    command = [
        "unshare", "-n", "taskset", "-c", core, "env", "-i",
        f"PATH={tool_bin}:/usr/bin:/bin", f"HOME={home}", "LEAN_NUM_THREADS=1",
        "lake", "build", target,
    ]  # fmt: skip
    before = resource.getrusage(resource.RUSAGE_CHILDREN)
    started = time.time()
    with subprocess.Popen(
        command, cwd=build, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
        start_new_session=True,
    ) as child:  # fmt: skip
        try:
            text, _ = child.communicate(timeout=LIMIT_SECONDS)
            code = child.returncode
        except subprocess.TimeoutExpired:
            os.killpg(child.pid, signal.SIGKILL)
            text, _ = child.communicate()
            code = -9
    wall = time.time() - started
    after = resource.getrusage(resource.RUSAGE_CHILDREN)
    lines = [line for line in text.split("\n") if line.strip()]
    return {
        "target": target,
        "exit": code,
        "built": any(f"Built {target} " in line for line in lines),
        "replayed_from_cache": any(f"Replayed {target}" in line for line in lines),
        "returned_true": code == 0,
        "cpu_seconds": round(
            after.ru_utime - before.ru_utime + after.ru_stime - before.ru_stime, 1
        ),
        "wall_seconds": round(wall, 1),
        "peak_rss_mb_of_largest_child_so_far": after.ru_maxrss // 1024,
        "core": core,
        "finished_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "tail": lines[-6:],
    }


def main(argv: list[str]) -> int:
    build, tool_bin, home, core, log = argv[1:6]
    for target in argv[6:]:
        row = run(build, tool_bin, home, core, target)
        with open(log, "a", encoding="utf-8") as handle:
            handle.write(json.dumps(row, ensure_ascii=False) + "\n")
        sys.stdout.write(f"{target} exit {row['exit']} cpu {row['cpu_seconds']}\n")
        sys.stdout.flush()
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
