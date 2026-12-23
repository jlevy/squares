"""Elaborate named Lean modules one at a time with `lean`, outside Lake (lane-r1375).

Written after the checker freeze, after the pattern of the 1306 review's `direct.py`.
Nothing is built in the shared Mathlib tree: its compiled files are read through
LEAN_PATH, and this lane's .olean files go to OUT_LIB.  Each module runs with no network
(`unshare -n`), an empty environment and one thread.  A watchdog stops a module whose
anonymous memory passes LIMIT_KB; the run stops before a module when the CPU time spent
so far in this run passes CAP_CPU_S.  One JSON line per module goes to LOG.  A module that
already has an .olean is skipped.  A module given as MODULE=FILE is this lane's own file
and is elaborated from its own directory.  The options are the `leanOptions` of the source's
lakefiles; R1375_EXTRA adds a lakefile's `weakLeanArgs`.

Usage: python3 -I r1375_lean.py TOOLCHAIN PACKAGES SRC_ROOT OUT_LIB LOG.jsonl LIMIT_KB CAP_CPU_S MODULE[=FILE]...
"""

from __future__ import annotations

import glob
import hashlib
import json
import os
import resource
import subprocess
import sys
import threading
import time
from pathlib import Path

toolchain, packages, src_root, out_lib, log_path, limit_kb, cap_cpu, *wanted = sys.argv[1:]
OPTIONS = ["-Dpp.unicode.fun=true", "-DrelaxedAutoImplicit=false", "-Dweak.linter.mathlibStandardSet=true", "-DmaxSynthPendingDepth=3"]
OPTIONS += os.environ.get("R1375_EXTRA", "").split()  # a lakefile's weakLeanArgs, e.g. -DmaxHeartbeats=0
LIBS = sorted(glob.glob(os.path.join(packages, "*", ".lake", "build", "lib", "lean")))
HOME = os.path.join(os.path.dirname(os.path.abspath(out_lib)), "home")
os.makedirs(HOME, exist_ok=True)
ENV = {"HOME": HOME, "PATH": f"{toolchain}/bin:/usr/bin:/bin", "LEAN_NUM_THREADS": "1", "LEAN_PATH": ":".join([out_lib, *LIBS])}


def anon_kb(pid: int) -> int:
    """Anonymous resident memory of the lean process under a wrapper pid."""
    total = 0
    try:
        children = subprocess.run(["pgrep", "-f", f"{toolchain}/bin/lean -o {out_lib}"], capture_output=True, text=True).stdout.split()
        for child in children:
            with open(f"/proc/{child}/status", encoding="utf-8") as handle:
                for line in handle:
                    if line.startswith("RssAnon:"):
                        total += int(line.split()[1])
    except OSError:
        pass
    return total


def compile_one(module: str, source: Path) -> dict[str, object]:
    """Run lean on one module."""
    target = Path(out_lib) / (module.replace(".", "/") + ".olean")
    target.parent.mkdir(parents=True, exist_ok=True)
    out_file = Path(out_lib).parent / "out" / (module + ".out")
    out_file.parent.mkdir(parents=True, exist_ok=True)
    command = ["unshare", "-n", "env", "-i", *[f"{k}={v}" for k, v in ENV.items()], f"{toolchain}/bin/lean", "-o", str(target), *OPTIONS, str(source)]
    before = resource.getrusage(resource.RUSAGE_CHILDREN)
    start = time.time()
    with open(out_file, "w", encoding="utf-8") as sink:
        inside = Path(src_root).resolve() in source.resolve().parents
        proc = subprocess.Popen(command, cwd=src_root if inside else source.parent, stdout=sink, stderr=subprocess.STDOUT)
    state = {"peak": 0, "stopped": ""}

    def watch() -> None:
        while proc.poll() is None:
            now = anon_kb(proc.pid)
            state["peak"] = max(int(state["peak"]), now)
            if now > int(limit_kb):
                state["stopped"] = f"memory limit: {now} kB"
                subprocess.run(["pkill", "-f", f"{toolchain}/bin/lean -o {out_lib}"], check=False)
            time.sleep(2)

    thread = threading.Thread(target=watch, daemon=True)
    thread.start()
    rc = proc.wait()
    after = resource.getrusage(resource.RUSAGE_CHILDREN)
    text = out_file.read_text(encoding="utf-8", errors="replace")
    return {
        "module": module,
        "source_sha256": hashlib.sha256(source.read_bytes()).hexdigest(),
        "rc": rc,
        "wall_s": round(time.time() - start, 1),
        "cpu_s": round(after.ru_utime + after.ru_stime - before.ru_utime - before.ru_stime, 1),
        "peak_anon_kb": state["peak"],
        "stopped": state["stopped"],
        "errors": text.count("error:"),
        "sorry_warnings": text.count("declaration uses 'sorry'"),
        "olean": target.is_file(),
        "extra_options": os.environ.get("R1375_EXTRA", ""),
        "utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
    }


def main() -> int:
    """Run the modules in the order given."""
    spent = 0.0
    for item in wanted:
        module, _, given = item.partition("=")
        source = Path(given) if given else Path(src_root) / (module.replace(".", "/") + ".lean")
        target = Path(out_lib) / (module.replace(".", "/") + ".olean")
        if target.is_file():
            continue
        if spent > float(cap_cpu):
            sys.stdout.write(f"CPU cap reached before {module}: {spent:.0f} s\n")
            return 3
        row = compile_one(module, source)
        spent += float(row["cpu_s"])  # type: ignore[arg-type]
        with open(log_path, "a", encoding="utf-8") as handle:
            handle.write(json.dumps(row) + "\n")
        sys.stdout.write(f"{module} rc={row['rc']} cpu={row['cpu_s']} wall={row['wall_s']} peak={row['peak_anon_kb']}\n")
        sys.stdout.flush()
        if row["rc"] != 0:
            return 1
    sys.stdout.write(f"done, cpu {spent:.0f} s\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
