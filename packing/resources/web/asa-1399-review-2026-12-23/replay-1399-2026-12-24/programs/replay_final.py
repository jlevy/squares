"""The end of the replay (lane-r1399): build the theorem from the evaluations replayed here.

Runs, in the build tree of the review and with no network and an empty environment, one
after the other on one core:

  1. `lake build SqCover.Main`, the source's main theorem, which Lake can only build
     from the 40 search modules and the three `Main` modules as compiled here;
  2. `lake build R1399Final`, the lane's module that turns `SqCover.main` and
     `SqCover.main_range` into the review's blind statement and prints their axioms;
  3. `lake env lean Axioms.lean`, the source's own axiom report, which fails on any
     axiom that is neither one of Lean's three nor the result of a computation.

The whole output of each step is written to OUT/STEP.log, and one JSON line per step
(exit code, CPU seconds of the children, wall seconds) to OUT/final.jsonl.

Usage: python3 -I replay_final.py BUILD_DIR TOOLCHAIN_BIN HOME CORE OUT_DIR
"""

from __future__ import annotations

import json
import resource
import subprocess
import sys
import time
from pathlib import Path

STEPS = [
    ("build-main", ["lake", "build", "SqCover.Main"]),
    ("build-final", ["lake", "build", "R1399Final"]),
    ("axioms", ["lake", "env", "lean", "Axioms.lean"]),
]
LIMIT_SECONDS = 3600


def main(argv: list[str]) -> int:
    build, tool_bin, home, core, out_dir = argv[1:6]
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    prefix = [
        "unshare", "-n", "taskset", "-c", core, "env", "-i",
        f"PATH={tool_bin}:/usr/bin:/bin", f"HOME={home}", "LEAN_NUM_THREADS=1",
    ]  # fmt: skip
    worst = 0
    for name, command in STEPS:
        before = resource.getrusage(resource.RUSAGE_CHILDREN)
        started = time.time()
        done = subprocess.run(
            prefix + command, cwd=build, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True, timeout=LIMIT_SECONDS, check=False,
        )  # fmt: skip
        after = resource.getrusage(resource.RUSAGE_CHILDREN)
        (out / f"{name}.log").write_text(done.stdout, encoding="utf-8")
        row = {
            "step": name,
            "command": " ".join(command),
            "exit": done.returncode,
            "cpu_seconds": round(
                after.ru_utime - before.ru_utime + after.ru_stime - before.ru_stime, 1
            ),
            "wall_seconds": round(time.time() - started, 1),
            "finished_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        }
        with (out / "final.jsonl").open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(row) + "\n")
        sys.stdout.write(json.dumps(row) + "\n")
        worst = max(worst, abs(done.returncode))
    return 1 if worst else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
