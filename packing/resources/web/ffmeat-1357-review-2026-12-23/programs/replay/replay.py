#!/usr/bin/env python3
"""The review lane's own driver for a partial replay of the Lean project of issue 1357.

It elaborates named modules of the pinned source, and what they import, one module at a
time, each in a fresh `lean` process with an empty environment, no network (`unshare
-n`), one thread and the flags the source's `lean/check.py` uses (`-j1
-DwarningAsError=true`, `-M3800` unless `--lean-memory-mb` says otherwise, and `-M2200
--load-dynlib` for the 27 evaluation modules). A sampler reads the process once a second
and stops Lean when its resident memory passes `--limit-gib` or its CPU time passes
`--cpu-cap` seconds; `--cap` is a wall limit, which the lane used for its first runs
until its coordinator said the limit of 30 minutes for one computation is CPU time. It
runs no program of the source. Compiled output goes to a directory outside the source
tree. One JSON line per module is appended to the log.

Usage:
  replay.py --toolchain T --libs LEAN_PATH --src SRC/lean --out OUT --log LOG.jsonl
            --home HOME [--emit-c] [--dynlib LIB.so] [--cap WALL_SECONDS]
            [--cpu-cap CPU_SECONDS] [--limit-gib G] [--lean-memory-mb M] MODULE...
Standard library only.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import resource
import subprocess
import time

CORE = ["Sq28." + s for s in ("Integer", "Fixed", "Clip", "Cap", "Propagate", "Search")]


def source_of(src: Path, module: str) -> Path:
    return src / (module.replace(".", "/") + ".lean")


def order(src: Path, targets: list[str], built: set[str]) -> list[str]:
    out: list[str] = []
    seen = set(built)

    def visit(module: str) -> None:
        if module in seen:
            return
        seen.add(module)
        text = source_of(src, module).read_text(encoding="utf-8")
        for dep in re.findall(r"^import ((?:Sq28|R1357\w*)\.\S+)\s*$", text, re.M):
            visit(dep)
        out.append(module)

    for target in targets:
        visit(target)
    return out


def memory_kb(pid: int) -> tuple[int, int]:
    """Resident and anonymous resident memory of one process, in kB."""
    rss = anon = 0
    try:
        for line in Path(f"/proc/{pid}/status").read_text().splitlines():
            if line.startswith("VmRSS:"):
                rss = int(line.split()[1])
            elif line.startswith("RssAnon:"):
                anon = int(line.split()[1])
    except OSError:
        pass
    return rss, anon


def cpu_seconds(pid: int) -> float:
    """User and system CPU time of one process so far."""
    try:
        fields = Path(f"/proc/{pid}/stat").read_text().rsplit(")", 1)[1].split()
        return (int(fields[11]) + int(fields[12])) / os.sysconf("SC_CLK_TCK")
    except (OSError, IndexError, ValueError):
        return 0.0


def children(pid: int) -> list[int]:
    out = [pid]
    try:
        for task in Path(f"/proc/{pid}/task").iterdir():
            for child in (task / "children").read_text().split():
                out += children(int(child))
    except OSError:
        pass
    return out


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--toolchain", type=Path, required=True)
    parser.add_argument("--libs", required=True)
    parser.add_argument("--src", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--log", type=Path, required=True)
    parser.add_argument("--home", type=Path, required=True)
    parser.add_argument("--emit-c", action="store_true")
    parser.add_argument("--dynlib", type=Path)
    parser.add_argument("--cap", type=int, default=0, help="wall seconds; 0 for none")
    parser.add_argument("--cpu-cap", type=int, default=0, help="CPU seconds; 0 for none")
    parser.add_argument("--limit-gib", type=float, default=6.0)
    parser.add_argument("--lean-memory-mb", type=int, default=3800, help="Lean's own -M for a module without an evaluation")
    parser.add_argument("modules", nargs="+")
    args = parser.parse_args()

    built = {
        ".".join(p.relative_to(args.out).with_suffix("").parts) for p in args.out.rglob("*.olean")
    }
    env = {
        "HOME": str(args.home),
        "PATH": f"{args.toolchain}/bin:/usr/bin:/bin",
        "LEAN_NUM_THREADS": "1",
        "LEAN_PATH": f"{args.out}:{args.libs}",
    }
    status = 0
    for module in order(args.src, args.modules, built):
        source = source_of(args.src, module)
        native = "+native" in source.read_text(encoding="utf-8")
        olean = args.out / source.relative_to(args.src).with_suffix(".olean")
        olean.parent.mkdir(parents=True, exist_ok=True)
        cmd = ["unshare", "-n", "lean", "-j1", "-M2200" if native else f"-M{args.lean_memory_mb}", "-DwarningAsError=true"]
        if args.emit_c and module in CORE:
            cmd += ["-c", str(args.out / (module + ".c"))]
        if native:
            if args.dynlib is None:
                raise SystemExit(f"{module} needs --dynlib")
            cmd.append(f"--load-dynlib={args.dynlib}")
        cmd += ["-R", ".", "-o", str(olean), str(source.relative_to(args.src))]
        before = resource.getrusage(resource.RUSAGE_CHILDREN)
        start = time.monotonic()
        proc = subprocess.Popen(cmd, cwd=args.src, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        peak, peak_anon, stopped = 0, 0, ""
        while proc.poll() is None:
            samples = [memory_kb(p) for p in children(proc.pid)]
            now = sum(rss for rss, _ in samples)
            peak = max(peak, now)
            peak_anon = max(peak_anon, sum(anon for _, anon in samples))
            if now > args.limit_gib * 1024 * 1024:
                stopped = "memory"
            elif args.cap and time.monotonic() - start > args.cap:
                stopped = "wall cap"
            elif args.cpu_cap and sum(cpu_seconds(p) for p in children(proc.pid)) > args.cpu_cap:
                stopped = "cpu cap"
            if stopped:
                for p in reversed(children(proc.pid)):
                    try:
                        os.kill(p, 9)
                    except OSError:
                        pass
                break
            time.sleep(1)
        output = proc.communicate()[0]
        after = resource.getrusage(resource.RUSAGE_CHILDREN)
        row = {
            "module": module,
            "source_sha256": hashlib.sha256(source.read_bytes()).hexdigest(),
            "native": native,
            "lean_memory_mb": 2200 if native else args.lean_memory_mb,
            "rc": proc.returncode,
            "stopped": stopped,
            "caps": {"wall_s": args.cap, "cpu_s": args.cpu_cap, "memory_gib": args.limit_gib},
            "wall_s": round(time.monotonic() - start, 1),
            "cpu_s": round(after.ru_utime + after.ru_stime - before.ru_utime - before.ru_stime, 1),
            "peak_rss_mb": peak // 1024,
            "peak_anon_mb": peak_anon // 1024,
            "olean_sha256": hashlib.sha256(olean.read_bytes()).hexdigest() if proc.returncode == 0 and olean.exists() else None,
            "output": output[-6000:],
            "utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        }
        with args.log.open("a", encoding="utf-8") as f:
            f.write(json.dumps(row) + "\n")
        print(module, row["rc"], row["stopped"], row["wall_s"], row["cpu_s"], row["peak_rss_mb"], flush=True)
        if proc.returncode != 0:
            if olean.exists():
                olean.unlink()
            status = 1
            break
    return status


if __name__ == "__main__":
    raise SystemExit(main())
