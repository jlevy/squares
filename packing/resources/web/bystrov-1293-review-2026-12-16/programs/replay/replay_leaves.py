"""Second driver of the partial replay for the review of issue 1293: the trace modules only.

Started while the first driver's single `lake build` of the core modules was still inside one
slow module, so that trace modules whose own prerequisites were already built did not wait. A
module is taken only when every project module it imports, directly or not, is already built
(an .olean and a .trace exist), so no two lake processes build the same module.

Restarted at 12:56Z with the 45 obstruction modules ahead of the leaves, once the rate seen
(two to four minutes per megabyte of trace on the shared machine) showed that smallest-first
would spend the timebox on leaves that close no class.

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


def built(m: str) -> bool:
    base = TREE / ".lake/build/lib/lean" / m.replace(".", "/")
    return base.with_suffix(".olean").exists() and base.with_suffix(".trace").exists()


def main() -> int:
    workers = int(sys.argv[1])
    deadline = time.time() + float(sys.argv[2]) * 60
    closure = json.loads((S / "r1293/closure-full.json").read_text())["per_module"]
    logged = [json.loads(line) for line in (OUT / "replay-log.jsonl").read_text().splitlines()] \
        if (OUT / "replay-log.jsonl").exists() else []
    done = {r["module"] for r in logged if r["rc"] == 0}
    size = {}
    for m in closure:
        if m.startswith(V):
            src = (TREE / (m.replace(".", "/") + ".lean")).read_text()
            names = re.findall(r'"([^"]+\.p18)"', src)
            size[m] = sum((TREE / n).stat().st_size for n in names)
    # The 45 obstruction modules first, smallest trace first: each closes whole classes.
    todo = sorted((m for m in size if m not in done),
                  key=lambda m: (0 if m.startswith(V + "Mask") else 1, size[m], m))
    state = {m: "todo" for m in todo}
    for m in done:
        state[m] = "ok"

    def core_deps(m: str, seen: set[str]) -> set[str]:
        for d in closure[m]["imports"]:
            if d in closure and d not in seen:
                seen.add(d)
                core_deps(d, seen)
        return seen

    def deps_ok(m: str) -> bool | None:
        ds = core_deps(m, set())
        vs = [d for d in ds if d.startswith(V)]
        if any(state.get(d, "ok") in ("failed", "blocked") for d in vs):
            return None
        return all(state.get(d, "ok") == "ok" for d in vs) and all(
            built(d) for d in ds if not d.startswith(V))

    def worker(k: int) -> None:
        while time.time() < deadline and not (OUT / "STOP3").exists():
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
                if not busy and (OUT / "CORE-ENDED").exists():
                    return
                time.sleep(15)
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
    log({"module": "END2", "rc": 0, "seconds": 0, "state": {s: sum(1 for v in state.values() if v == s)
                                                            for s in set(state.values())}})
    return 0


if __name__ == "__main__":
    sys.exit(main())
