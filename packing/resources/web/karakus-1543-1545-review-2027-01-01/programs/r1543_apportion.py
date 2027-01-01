"""The kernel replay by import closure.

Reads the one-line-per-module record r1543_replay.py wrote (later lines for a module, from a
re-run alone, replace earlier ones) and the closure files r1543_closure.py wrote, and gives
for each closure how many of its modules replayed and the seconds they took, summed over
modules. The sums are of wall seconds of single-threaded checks, so they are CPU seconds to
within start-up cost. A name may be given several closure files joined by `+`, and is then
their union, which is how the closures of one issue are counted together.

Usage: python3 -I r1543_apportion.py NAME=CLOSURE.json[+CLOSURE.json ...] ... -- REPLAY.jsonl
Several replay records may follow `--`. It prints one JSON object.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path


def main() -> int:
    cut = sys.argv.index("--")
    last: dict[str, dict[str, object]] = {}
    for path in sys.argv[cut + 1 :]:
        for line in Path(path).read_text("utf-8").splitlines():
            row = json.loads(line)
            if "module" in row:
                last[row["module"]] = row

    def entry(mods: list[str]) -> dict[str, object]:
        rows = [last[m] for m in mods if m in last]
        return {
            "modules": len(mods),
            "replayed": len([r for r in rows if r["ok"]]),
            "failed": sorted(str(r["module"]) for r in rows if not r["ok"]),
            "not_run": sorted(m for m in mods if m not in last),
            "seconds": round(sum(float(str(r["seconds"])) for r in rows), 1),
        }

    out: dict[str, object] = {"all_recorded": entry(sorted(last))}
    for arg in sys.argv[1:cut]:
        name, paths = arg.split("=", 1)
        mods: set[str] = set()
        for path in paths.split("+"):
            mods.update(json.loads(Path(path).read_text("utf-8"))["module_list"])
        out[name] = entry(sorted(mods))
    json.dump(out, sys.stdout, indent=1, ensure_ascii=False)
    sys.stdout.write("\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
