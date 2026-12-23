"""Replay a pre-registered sample of classes with the AUTHOR's unmodified solvers (issue 1368).

Written by review lane r30 after the checker freeze and after reading the source's
`proof/verify.py` and `proof/rotated.py`.  It replaces the source's driver for one reason: the
source's driver writes its results only when every selected class has finished, and this
machine is shared, so a stopped run would lose everything.  This driver builds the same
sources with the same compiler flags, runs each class with the command line the source's
driver would use, and appends each result to a JSON Lines receipt as soon as it arrives.

This is "reproduced with the producer's code".  The decision in every class is taken by the
author's program; this file only launches it and compares counters.

What it does per unit (an ordinary or extra class, or one batch of conditional classes):

  command   <solver> index child root limit mode penalty threshold gap [more indices...]
            solver = checker56/checker64 (driver.cc) for schedule.csv rows,
                     direct (direct.cc) or ranked (ranked-direct.cc, mode bit 8388608) for
                     extra.csv rows, sight-rank (sight-rank.cc) for views-rank batches
  limits    empty environment apart from PATH, no network use, cwd = the source's proof
            folder (it reads `order` and `data/initial-64` there), RLIMIT_CPU per process
  checks    status PASS; the tree-balance identities of verify.checked; echoed arguments;
            mask equal to this lane's own class table; every counter of the source's COMPARE
            list equal to the source's reference row

Usage: python3 -I r1368_replay.py PROOF_DIR BUILD_DIR SAMPLE_ORDER.json CLASSES.json OUT.jsonl
           CPU_BUDGET_SECONDS [JOBS] [CPU_CAP_SECONDS]
"""

from __future__ import annotations

import csv
import json
import os
import resource
import subprocess
import sys
import threading
import time
from pathlib import Path

ARGS = "index child root limit mode penalty threshold gap".split()
KEYS = ("status index mask mirror child root mode penalty nodes central sides other "
        "empty sweep depth stalled failed cpu initial_cpu sources threshold lines splits "
        "empty_side empty_central empty_binary rss_kib gap fine fine_closed").split()
COLUMNS = [*KEYS, "bins", "limit", "terminals"]
COMPARE = [k for k in COLUMNS if k not in ("rss_kib", "cpu", "initial_cpu")]
RANK_BIT = 8388608
ENV = {"PATH": "/usr/bin:/bin"}


def rows(path: Path) -> dict[int, dict[str, str]]:
    with path.open(newline="") as f:
        return {int(r["index"]): r for r in csv.DictReader(f)}


def build(proof: Path, out: Path) -> dict[str, Path]:
    out.mkdir(parents=True, exist_ok=True)
    targets = {"checker56": ("driver.cc", 56), "checker64": ("driver.cc", 64), "direct": ("direct.cc", 64),
               "ranked": ("ranked-direct.cc", 64), "sight-rank": ("sight-rank.cc", 64)}
    exes = {}
    for name, (source, bins) in targets.items():
        exe = out / name
        if not exe.exists():
            subprocess.run(["g++", "-std=c++17", "-O3", f"-DBINS={bins}", "-march=native", source, "-o", str(exe)],
                           cwd=proof, env=ENV, check=True)
        exes[name] = exe
    return exes


def check_line(z: list[str], task: dict[str, str], ref: dict[str, str], my_mask: int) -> list[str]:
    """Return the list of failed checks (empty when the result is accepted)."""
    bad = []
    if len(z) != len(KEYS) or z[0] != "PASS":
        return ["not a PASS line"]
    d = dict(zip(KEYS, z, strict=True))
    for k in ("index", "child", "root", "mode", "penalty", "threshold", "gap"):
        if int(d[k]) != int(task[k]):
            bad.append("argument " + k)
    if int(d["mask"], 16) != my_mask:
        bad.append("mask differs from the lane's class table")
    d["bins"], d["limit"] = task["bins"], task["limit"]
    n = lambda *ks: sum(int(d[k]) for k in ks)  # noqa: E731
    leaves = n("central", "other")
    d["terminals"] = str(leaves)
    if d["stalled"] != "0" or d["failed"] != "0":
        bad.append("open leaves")
    if int(d["nodes"]) > int(d["limit"]):
        bad.append("work budget")
    if leaves != 1 + n("splits", "sides", "empty_side"):
        bad.append("tree balance")
    if int(d["other"]) != n("empty", "sweep", "empty_side", "empty_central", "empty_binary"):
        bad.append("terminal reasons")
    bad.extend(f"differs from reference at {k}" for k in COMPARE if d[k] != ref[k])
    return bad


def main() -> None:
    proof, out_dir = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve()
    order = json.loads(Path(sys.argv[3]).read_text())
    classes = json.loads(Path(sys.argv[4]).read_text())
    receipt = Path(sys.argv[5])
    budget = float(sys.argv[6])
    jobs = int(sys.argv[7]) if len(sys.argv) > 7 else 3
    cap = int(sys.argv[8]) if len(sys.argv) > 8 else 1800
    my_mask = {c["index"]: int(c["mask"]) for c in classes["all"]}

    ordinary, extra, cond = rows(proof / "schedule.csv"), rows(proof / "extra.csv"), rows(proof / "views-rank.csv")
    ref = {**rows(proof / "reference.csv"), **rows(proof / "extra-reference.csv"),
           **rows(proof / "views-rank-reference.csv")}
    exes = build(proof, out_dir)

    done = set()
    if receipt.exists():
        for line in receipt.read_text().splitlines():
            done.update(json.loads(line)["classes"])
    s1 = [i for i in order["s1_order"] if i not in cond]
    s2 = order["s2_batch_order"]
    units: list[list[int]] = []
    for k in range(max(len(s1), len(s2))):  # S2 and S1 alternately, each in ascending hash order
        if k < len(s2):
            units.append(s2[k])
        if k < len(s1):
            units.append([s1[k]])
    units = [u for u in units if not set(u) & done]

    lock = threading.Lock()
    spent = [0.0]
    it = iter(units)

    def command(u: list[int]) -> tuple[list[str], dict[str, str]]:
        i = u[0]
        if i in cond:
            t, exe = cond[i], exes["sight-rank"]
            if not int(t["mode"]) & RANK_BIT:
                raise SystemExit("conditional batch without the width cut: not expected")
        elif i in extra:
            t = extra[i]
            exe = exes["ranked" if int(t["mode"]) & RANK_BIT else "direct"]
        else:
            t = ordinary[i]
            exe = exes[f"checker{int(t['bins'])}"]
        return [str(exe)] + [str(int(t[k])) for k in ARGS] + [str(j) for j in u[1:]], t

    def worker() -> None:
        while True:
            with lock:
                if spent[0] >= budget:
                    return
                u = next(it, None)
            if u is None:
                return
            cmd, _ = command(u)
            t0 = time.time()
            p = subprocess.Popen(cmd, cwd=proof, env=ENV, stdout=subprocess.PIPE, text=True,  # noqa: S603
                                 preexec_fn=lambda: resource.setrlimit(resource.RLIMIT_CPU, (cap, cap + 5)))
            text = p.stdout.read() if p.stdout else ""
            _, status, ru = os.wait4(p.pid, 0)
            cpu = ru.ru_utime + ru.ru_stime
            lines = text.splitlines()
            verdicts = {}
            table = {**ordinary, **extra, **cond}
            if status == 0 and len(lines) == len(u):
                for i, line in zip(u, lines, strict=True):
                    bad = check_line(line.split(), table[i], ref[i], my_mask[i])
                    verdicts[i] = "match" if not bad else "; ".join(bad)
            else:
                verdicts = dict.fromkeys(u, f"undecided: exit status {status}, {len(lines)} lines")
            rec = {"classes": u, "kind": "conditional" if u[0] in cond else "extra" if u[0] in extra else "ordinary",
                   "solver": Path(cmd[0]).name, "args": cmd[1:], "exit": status, "cpu_s": round(cpu, 2),
                   "wall_s": round(time.time() - t0, 1), "verdict": verdicts, "stdout": lines,
                   "author_cpu_s": round(sum(float(ref[i]["cpu"]) for i in u), 2)}
            with lock:
                spent[0] += cpu
                with receipt.open("a") as f:
                    f.write(json.dumps(rec) + "\n")
                print(rec["kind"], u, "cpu", rec["cpu_s"], "verdict", sorted(set(verdicts.values())), flush=True)

    threads = [threading.Thread(target=worker) for _ in range(jobs)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    print("spent CPU seconds", round(spent[0], 1), "units left", sum(1 for _ in it))


if __name__ == "__main__":
    main()
