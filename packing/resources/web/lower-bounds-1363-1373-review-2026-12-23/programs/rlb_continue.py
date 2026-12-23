"""Continue a declared sample that a wall-clock cap stopped.

Written after the checker freeze, when the shared host gave each engine process a few
percent of a core and the 25-minute cap of the plan stopped the n = 42 sample early. It
changes no decision rule: it reads a receipt of the frozen `rlb_run.py exclude`, takes the
classes that receipt lists as STOPPED, and gives exactly those to the frozen `run_engine`
with the same node cap, under a fresh wall cap. The sample is the one declared in plan.md.

    python3 -I rlb_continue.py MARKS.json PREVIOUS.json ENGINE WORK OUT [JOBS] [WALL]
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from rlb_run import load_marks, run_engine  # noqa: E402


def main() -> int:
    marks, side, _ = load_marks(sys.argv[1])
    previous = json.loads(Path(sys.argv[2]).read_text(encoding="utf-8"))
    engine, work, out = sys.argv[3], Path(sys.argv[4]), Path(sys.argv[5])
    jobs = int(sys.argv[6]) if len(sys.argv) > 6 else 8
    wall = float(sys.argv[7]) if len(sys.argv) > 7 else 1500.0
    if previous["side_millionths"] != side:
        raise SystemExit("the previous receipt is for another board")
    run = previous["run"]
    stopped = [tuple(r[: r.index("STOPPED")]) for r in run["ledger"] if "STOPPED" in r]
    result = run_engine(
        engine, marks, side, stopped, jobs, run["node_cap"], run["class_seconds_cap"], wall, work
    )
    body = {
        "continues": Path(sys.argv[2]).name,
        "side_millionths": side,
        "stride": previous["stride"],
        "offset": previous["offset"],
        "run": result,
    }
    out.write_text(json.dumps(body, indent=1) + "\n", encoding="utf-8")
    brief = {k: v for k, v in result.items() if k != "ledger"}
    sys.stdout.write(json.dumps(brief) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
