"""Elaborate named modules of the source one at a time with `lean`, outside Lake.

Written after the findings freeze.  Used for the module whose proof this lane split
(`split_corner_atoms.py`) and for the modules above it, which Lake would otherwise
rebuild from the source's unsplit file.  Each module is elaborated from the extracted
source tree (or from the file given as MODULE=FILE), with no network and an empty
environment, and its .olean is written where Lake keeps the others.  A watchdog stops a
module whose anonymous memory passes LIMIT_KB or whose wall time passes CAP_S.  One JSON
line per module goes to the log.  A module that already has an .olean is skipped.

The toolchain is reached through the symbolic link SCRATCH/r1306/tc so that the memory
sampler of build.sh, which counts Lake's lean processes, does not count this one; the
two limits are set so that their sum stays under 7 GiB.

Usage: python3 -I direct.py BUILD_DIR LOG.jsonl LIMIT_KB CAP_S MODULE[=FILE]...
"""

import hashlib
import json
import os
import resource
import subprocess
import sys
import threading
import time
from pathlib import Path

build_dir, log_path, limit_kb, cap_s, *wanted = sys.argv[1:]
BUILD = Path(build_dir)
LIB = BUILD / ".lake" / "build" / "lib" / "lean"
SCRATCH = os.environ["S"]
TOOLCHAIN = Path(SCRATCH) / "r1306" / "tc"
ENV = {"HOME": f"{SCRATCH}/r1306/home", "PATH": f"{TOOLCHAIN}/bin:/usr/bin:/bin", "LEAN_NUM_THREADS": "1"}


def rel(module: str) -> Path:
    return Path(*module.split("."))


def lean_path() -> str:
    return subprocess.run(
        ["env", "-i", *[f"{k}={v}" for k, v in ENV.items()], "lake", "env", "printenv", "LEAN_PATH"],
        cwd=BUILD, capture_output=True, text=True, check=True,
    ).stdout.strip()


def anon_kb() -> tuple[int, list[int]]:
    total, pids = 0, []
    out = subprocess.run(["pgrep", "-f", f"{TOOLCHAIN}/bin/lean "], capture_output=True, text=True).stdout.split()
    for pid in out:
        try:
            with open(f"/proc/{pid}/status", encoding="utf-8") as handle:
                for line in handle:
                    if line.startswith("RssAnon:"):
                        total += int(line.split()[1])
                        pids.append(int(pid))
        except OSError:
            pass
    return total, pids


def compile_one(module: str, source: Path, path: str) -> dict[str, object]:
    target = (LIB / rel(module)).with_suffix(".olean")
    out_file = Path(SCRATCH) / "r1306" / "direct" / (module + ".out")
    out_file.parent.mkdir(parents=True, exist_ok=True)
    command = [
        "unshare", "-n", "env", "-i", *[f"{k}={v}" for k, v in ENV.items()], f"LEAN_PATH={path}",
        "taskset", "-c", "3", f"{TOOLCHAIN}/bin/lean", "-o", str(target), str(source),
    ]
    before = resource.getrusage(resource.RUSAGE_CHILDREN)
    start = time.time()
    with open(out_file, "w", encoding="utf-8") as sink:
        proc = subprocess.Popen(command, cwd=BUILD, stdout=sink, stderr=subprocess.STDOUT)
    state = {"peak": 0, "stopped": ""}

    def watch() -> None:
        while proc.poll() is None:
            now, pids = anon_kb()
            state["peak"] = max(int(state["peak"]), now)
            if now > int(limit_kb):
                state["stopped"] = "memory limit"
            elif time.time() - start > float(cap_s):
                state["stopped"] = "time cap"
            if state["stopped"]:
                for pid in pids:
                    try:
                        os.kill(pid, 15)
                    except OSError:
                        pass
                return
            time.sleep(1)

    thread = threading.Thread(target=watch)
    thread.start()
    rc = proc.wait()
    thread.join()
    after = resource.getrusage(resource.RUSAGE_CHILDREN)
    data = source.read_bytes()
    record: dict[str, object] = {
        "module": module,
        "source": str(source).replace(SCRATCH, "/SCRATCH"),
        "source_sha256": hashlib.sha256(data).hexdigest(),
        "source_bytes": len(data),
        "rc": rc,
        "stopped": state["stopped"],
        "wall_s": round(time.time() - start, 1),
        "cpu_s": round((after.ru_utime - before.ru_utime) + (after.ru_stime - before.ru_stime), 1),
        "peak_anon_kb": state["peak"],
        "utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
    }
    text = out_file.read_text(encoding="utf-8", errors="replace")
    record["axiom_reports"] = text.count("depends on axioms")
    record["standard_or_fewer_reports"] = sum(
        1 for line in text.splitlines()
        if "depends on axioms: [" in line
        and set(line.split("[", 1)[1].rstrip("]").split(", ")) <= {"propext", "Classical.choice", "Quot.sound"}
    )
    record["errors"] = text.count("error:")
    if rc == 0 and target.exists():
        record["olean_bytes"] = target.stat().st_size
        record["olean_sha256"] = hashlib.sha256(target.read_bytes()).hexdigest()
    elif target.exists():
        target.unlink()
    return record


def main() -> None:
    path = lean_path()
    for item in wanted:
        module, _, override = item.partition("=")
        source = Path(override) if override else (BUILD / rel(module)).with_suffix(".lean")
        if (LIB / rel(module)).with_suffix(".olean").exists():
            print("already built:", module)
            continue
        record = compile_one(module, source, path)
        with open(log_path, "a", encoding="utf-8") as handle:
            handle.write(json.dumps(record) + "\n")
        print(json.dumps({k: record[k] for k in ("module", "rc", "stopped", "wall_s", "cpu_s", "peak_anon_kb", "errors")}), flush=True)
        if record["rc"] != 0:
            print("stopping at", module, flush=True)
            sys.exit(1)


if __name__ == "__main__":
    main()
