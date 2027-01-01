"""Kernel replay of every module, with the source's own check, not stopping at a failure.

The source's `verification/replay.py` starts one fresh `lean --stdin` per module and feeds it
a short program that calls `LeanChecker.replayFromImports` on that module. It stops
scheduling at the first failure. In this container the root module `SquarePacking`, which
only imports the others, cannot be loaded by a plain file (`vm.max_map_count`, see
r1543_split_imports.py), and it sorts ahead of every `SquarePacking.*` module, so the source's
script stops there. This driver feeds Lean the same program, taken at run time from the
source's file, over the same module list, and keeps going.

Usage (inside `lake env`, offline): python3 -I r1543_replay.py PROJ JOBS OUT.jsonl [MODULE ...]
One JSON line per module, then a summary line. Exit 0 only if every module replayed.
With module names given, only those are replayed: a module killed for memory beside two
others is run again alone.
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

TREES = (
    ("", "SquarePacking", True),
    ("vendor/lin", "CenteredMaximal", False),
    ("vendor/evand", "Sqpack", False),
    ("vendor/evand/above-int", "AboveInt", True),
)


def modules(root: Path) -> list[str]:
    names: list[str] = []
    for sub, library, has_root in TREES:
        base = root / sub
        if has_root:
            assert (base / f"{library}.lean").is_file()
            names.append(library)
        names.extend(
            ".".join(path.relative_to(base).with_suffix("").parts)
            for path in (base / library).rglob("*.lean")
        )
    assert len(names) == len(set(names))
    return sorted(names)


def check(name: str, program: str) -> dict[str, object]:
    start = time.monotonic()
    run = subprocess.run(
        ["lean", "--stdin"],
        input=program,
        encoding="utf-8",
        errors="replace",
        env={**os.environ, "SQPACK_REPLAY_MODULE": name},
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        check=False,
    )
    ok = run.returncode == 0 and f"Replayed {name}" in run.stdout.splitlines()
    out: dict[str, object] = {
        "module": name,
        "ok": ok,
        "seconds": round(time.monotonic() - start, 2),
    }
    if not ok:
        out["exit"] = run.returncode
        out["output"] = run.stdout[-600:]
    return out


def main() -> int:
    proj, jobs, dest = Path(sys.argv[1]), int(sys.argv[2]), Path(sys.argv[3])
    source = (proj / "verification/replay.py").read_text(encoding="utf-8")
    found = re.search(r'^CHECK = """\\\n(.*?)"""$', source, re.DOTALL | re.MULTILINE)
    assert found is not None
    program = found.group(1)
    assert "replayFromImports mod.toName" in program
    names = modules(proj)
    if len(sys.argv) > 4:
        assert set(sys.argv[4:]) <= set(names)
        names = sys.argv[4:]
    start = time.monotonic()
    failed: list[str] = []
    with dest.open("w", encoding="utf-8") as sink, ThreadPoolExecutor(max_workers=jobs) as pool:
        for res in pool.map(lambda n: check(n, program), names):
            sink.write(json.dumps(res, ensure_ascii=False) + "\n")
            sink.flush()
            if not res["ok"]:
                failed.append(str(res["module"]))
        summary = {
            "summary": True,
            "modules": len(names),
            "replayed": len(names) - len(failed),
            "failed": failed,
            "jobs": jobs,
            "wall_seconds": round(time.monotonic() - start, 1),
            "check_program_sha256": hashlib.sha256(program.encode()).hexdigest(),
        }
        sink.write(json.dumps(summary, ensure_ascii=False) + "\n")
    sys.stdout.write(json.dumps(summary, ensure_ascii=False) + "\n")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
