"""Partial replay driver for the review of issue 1293: builds modules with the pinned Lean, logs each.

This lane's own program. It runs `lake build MODULE` for the modules of the import closure of
ConjectureLab.SquarePacking18, each under `env -i` and `unshare -n`, with a per-module wall
cap, a pool of workers and a stop file. It never runs a script of the source; the only code of
the source that executes is its Lean modules, elaborated by Lean (the five metaprogram modules
were read in full first).
"""
from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import threading
import time
from pathlib import Path

S = Path("/SCRATCH")
TREE = S / "ext-bystrov-tree/packing18"
TOOL = S / "lean-home/.elan/toolchains/leanprover--lean4---v4.36.0/bin"
OUT = S / "r1293/build"
ENV = {"PATH": f"{TOOL}:/usr/bin:/bin", "HOME": str(S / "lean-home"), "LEAN_NUM_THREADS": "1",
       "LANG": "C.UTF-8"}
CAP = 30 * 60
V = "ConjectureLab.Pack18.Verified."
lock = threading.Lock()


def lake(args: list[str], cap: float, cpus: str | None = None) -> tuple[int, float, str]:
    cmd = ["unshare", "-n", "--", str(TOOL / "lake"), *args]
    if cpus:
        cmd = ["taskset", "-c", cpus, *cmd]
    t0 = time.time()
    p = subprocess.Popen(cmd, cwd=TREE, env=ENV, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                         text=True, start_new_session=True)
    try:
        out, _ = p.communicate(timeout=cap)
        rc = p.returncode
    except subprocess.TimeoutExpired:
        os.killpg(p.pid, 9)
        out, _ = p.communicate()
        rc = -9
    return rc, time.time() - t0, out


def log(rec: dict) -> None:
    with lock, open(OUT / "replay-log.jsonl", "a") as fh:
        fh.write(json.dumps(rec) + "\n")


def main() -> int:
    workers = int(sys.argv[1])
    deadline = time.time() + float(sys.argv[2]) * 60
    closure = json.loads((S / "r1293/closure-full.json").read_text())["per_module"]
    core = sorted(m for m in closure if not m.startswith(V)
                  and m not in ("ConjectureLab.SquarePacking18", "ConjectureLab.Pack18.AllClasses"))
    done = {json.loads(line)["module"] for line in (OUT / "replay-log.jsonl").read_text().splitlines()
            if json.loads(line)["rc"] == 0} if (OUT / "replay-log.jsonl").exists() else set()
    if "CORE" not in done:
        rc, secs, out = lake(["build", *core], 90 * 60, "0-2")
        (OUT / "core-build.log").write_text(out)
        log({"module": "CORE", "modules": len(core), "rc": rc, "seconds": round(secs, 1),
             "tail": out[-400:]})
        if rc != 0:
            return 1
    size = {}
    for m in closure:
        if m.startswith(V):
            src = (TREE / (m.replace(".", "/") + ".lean")).read_text()
            names = re.findall(r'"([^"]+\.p18)"', src)
            size[m] = sum((TREE / n).stat().st_size for n in names)
    todo = sorted((m for m in size if m not in done), key=lambda m: (size[m], m))
    todo += ["ConjectureLab.Pack18.AllClasses", "ConjectureLab.SquarePacking18"]
    state = {m: "todo" for m in todo}
    for m in done:
        state[m] = "ok"

    def deps_ok(m: str) -> bool | None:
        ds = [d for d in closure[m]["imports"] if d.startswith(V) or d == "ConjectureLab.Pack18.AllClasses"]
        if any(state.get(d, "ok") in ("failed", "blocked") for d in ds):
            return None
        return all(state.get(d, "ok") == "ok" for d in ds)

    def worker(k: int) -> None:
        while time.time() < deadline and not (OUT / "STOP").exists():
            with lock:
                pick = None
                for m in todo:
                    if state[m] != "todo":
                        continue
                    ok = deps_ok(m)
                    if ok is None:
                        state[m] = "blocked"
                    elif ok:
                        pick = m
                        state[m] = "running"
                        break
                busy = any(s == "running" for s in state.values())
            if pick is None:
                if not busy:
                    return
                time.sleep(5)
                continue
            rc, secs, out = lake(["build", pick], min(CAP, max(60.0, deadline - time.time())))
            with lock:
                state[pick] = "ok" if rc == 0 else "failed"
            log({"module": pick, "trace_bytes": size.get(pick, 0), "rc": rc, "seconds": round(secs, 1),
                 "tail": out[-300:] if rc else out[-120:]})

    ts = [threading.Thread(target=worker, args=(k,)) for k in range(workers)]
    for t in ts:
        t.start()
    for t in ts:
        t.join()
    log({"module": "END", "rc": 0, "seconds": 0, "state": {s: sum(1 for v in state.values() if v == s)
                                                           for s in set(state.values())}})
    return 0


if __name__ == "__main__":
    sys.exit(main())
