"""Replay driver of review lane r1297: compile a pinned Lean source tree module by module.

Written after the freeze, by this lane, in place of the source's own driver
(`Kit/verify.py`), which is not run. It executes nothing of the source but `lean` on its
`.lean` files, whose command inventory `r1297_lean_scan.py` counted first (no `#eval`,
`run_cmd`, `initialize`, `elab`, `macro` or `syntax` in the 114 modules or the 7 audits).

Given the source's `ORDER.tsv` (module, SHA-256, lines, bytes, direct imports), a
directory of the modules written with `git archive` from the pinned commit, a prepared
dependency project (`lake exe cache get` at the source's pinned manifest) and the pinned
toolchain's prefix, it:

- checks each source file's SHA-256 against `ORDER.tsv` before compiling it;
- compiles every requested module whose project imports are built, up to `--jobs` at a
  time, with `lean -R SRC -o OUT/M.olean -i OUT/M.ilean SRC/M.lean`, in an environment made by
  `env -i` that holds `PATH`, `HOME` (a scratch directory) and `LEAN_PATH` and nothing
  else: no proxy, no credential, no network;
- records per module the exit code, wall seconds, peak resident memory, the SHA-256 of
  the `.olean`, and the digest and last lines of the compiler's output;
- stops starting new modules at `--deadline` (seconds from the start), and gives each
  process `--timeout` seconds; and
- with `--audit FILE...`, elaborates each audit input the same way once the modules it
  imports are built, and keeps its full output, which holds the `#print axioms` answers.

Usage:

    python3 r1297_build.py --order ORDER.tsv --src SRC --audits AUDIT_DIR --out OUT \
        --prefix TOOLCHAIN_PREFIX --packages DEPS/.lake/packages --receipt RECEIPT.json \
        [--jobs 2] [--threads 2] [--timeout 1500] [--deadline 7200] [--only M ...]
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import os
import resource
import subprocess
import sys
import time
from concurrent.futures import FIRST_COMPLETED, Future, ThreadPoolExecutor, wait
from pathlib import Path
from typing import Any


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def lean_path(packages: Path, out: Path) -> str:
    libs = sorted(str(p / ".lake/build/lib/lean") for p in packages.iterdir() if p.is_dir())
    return ":".join([str(out), *libs])


def run_lean(
    lean: Path, argv: list[str], env: dict[str, str], timeout: int, cwd: Path
) -> dict[str, Any]:
    start = time.monotonic()
    try:
        done = subprocess.run(
            ["/usr/bin/env", "-i", *[f"{k}={v}" for k, v in env.items()], str(lean), *argv],
            cwd=cwd,
            capture_output=True,
            text=True,
            timeout=timeout,
            check=False,
        )
        code, output = done.returncode, done.stdout + done.stderr
    except subprocess.TimeoutExpired as expired:
        code = -9
        output = f"timeout after {timeout} s\n{expired.stdout or ''}{expired.stderr or ''}"
    after = resource.getrusage(resource.RUSAGE_CHILDREN)
    return {
        "exit": code,
        "wall_s": round(time.monotonic() - start, 1),
        "peak_rss_children_so_far_mib": round(after.ru_maxrss / 1024),
        "output_sha256": hashlib.sha256(output.encode()).hexdigest(),
        "output": output,
    }


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    parser.add_argument("--order", type=Path, required=True)
    parser.add_argument("--src", type=Path, required=True)
    parser.add_argument("--audits", type=Path)
    parser.add_argument("--audit", nargs="*", default=[])
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--prefix", type=Path, required=True)
    parser.add_argument("--packages", type=Path, required=True)
    parser.add_argument("--receipt", type=Path, required=True)
    parser.add_argument("--jobs", type=int, default=2)
    parser.add_argument("--threads", type=int, default=2)
    parser.add_argument("--timeout", type=int, default=1500)
    parser.add_argument("--deadline", type=int, default=7200)
    parser.add_argument("--only", nargs="*")
    args = parser.parse_args(argv)

    with args.order.open(encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle, delimiter="\t"))
    names = [row["module"] for row in rows]
    digests = {row["module"]: row["source"] for row in rows}
    parents = {
        row["module"]: [m for m in row["imports"].split(",") if m in digests] for row in rows
    }
    wanted: set[str] = set()
    stack = list(args.only or names)
    while stack:
        module = stack.pop()
        if module not in wanted:
            wanted.add(module)
            stack.extend(parents[module])

    args.out.mkdir(parents=True, exist_ok=True)
    home = args.out / "home"
    home.mkdir(exist_ok=True)
    lean = args.prefix / "bin/lean"
    env = {
        "PATH": f"{args.prefix / 'bin'}:/usr/bin:/bin",
        "HOME": str(home),
        "LEAN_PATH": lean_path(args.packages, args.out),
    }
    receipt: dict[str, Any] = (
        json.loads(args.receipt.read_text()) if args.receipt.exists() else {}
    )
    receipt.setdefault("kind", "r1297-lean-replay/v1")
    receipt.setdefault("modules", {})
    receipt.setdefault("audits", {})
    version = subprocess.run(
        ["/usr/bin/env", "-i", f"PATH={env['PATH']}", f"HOME={home}", str(lean), "--version"],
        capture_output=True,
        text=True,
        check=False,
    )
    receipt["lean_version"] = version.stdout.strip()
    receipt["environment_keys"] = sorted(env)
    receipt["threads_per_process"] = args.threads
    receipt["jobs"] = args.jobs
    receipt["host_cpus"] = os.cpu_count()
    built = {m for m, r in receipt["modules"].items() if r.get("exit") == 0}
    failed: set[str] = set()
    start = time.monotonic()

    def save() -> None:
        args.receipt.write_text(json.dumps(receipt, indent=1) + "\n", encoding="utf-8")

    def compile_module(module: str) -> tuple[str, dict[str, Any]]:
        source = args.src / f"{module}.lean"
        actual = sha256(source)
        if actual != digests[module]:
            return module, {"exit": -1, "output": "source digest differs from ORDER.tsv"}
        olean = args.out / f"{module}.olean"
        result = run_lean(
            lean,
            [
                f"-j{args.threads}",
                "-R",
                str(args.src),
                "-o",
                str(olean),
                "-i",
                str(olean.with_suffix(".ilean")),
                str(source),
            ],
            env,
            args.timeout,
            args.out,
        )
        result["source_sha256"] = actual
        result["olean_sha256"] = sha256(olean) if result["exit"] == 0 else None
        result["output_tail"] = result.pop("output")[-600:]
        return module, result

    pending: dict[Future[tuple[str, dict[str, Any]]], str] = {}
    with ThreadPoolExecutor(max_workers=args.jobs) as pool:
        while True:
            running = set(pending.values())
            late = time.monotonic() - start > args.deadline
            for module in names:
                if len(pending) >= args.jobs or late:
                    break
                ready = all(p in built for p in parents[module])
                if module in wanted and module not in built | failed | running and ready:
                    pending[pool.submit(compile_module, module)] = module
                    running.add(module)
            if not pending:
                break
            finished, _ = wait(pending, return_when=FIRST_COMPLETED)
            for future in finished:
                module, result = future.result()
                del pending[future]
                receipt["modules"][module] = result
                (built if result["exit"] == 0 else failed).add(module)
                sys.stdout.write(f"{module}\texit {result['exit']}\t{result.get('wall_s')} s\n")
                sys.stdout.flush()
                save()

    for name in args.audit:
        source = args.audits / name
        text = source.read_text(encoding="utf-8")
        needs = [line.split()[1] for line in text.splitlines() if line.startswith("import ")]
        if not all(m in built for m in needs if m in digests):
            receipt["audits"][name] = {"exit": None, "skipped": "imports not built here"}
            continue
        result = run_lean(
            lean,
            [f"-j{args.threads}", "-R", str(args.audits), str(source)],
            env,
            args.timeout,
            args.out,
        )
        result["source_sha256"] = sha256(source)
        receipt["audits"][name] = result
        sys.stdout.write(f"audit {name}\texit {result['exit']}\t{result['wall_s']} s\n")
        save()

    receipt["built"] = sorted(built, key=names.index)
    receipt["failed"] = sorted(failed)
    receipt["not_reached"] = [m for m in names if m in wanted and m not in built | failed]
    receipt["elapsed_s"] = round(receipt.get("elapsed_s", 0) + time.monotonic() - start, 1)
    usage = resource.getrusage(resource.RUSAGE_CHILDREN)
    receipt["cpu_children_s"] = round(
        receipt.get("cpu_children_s", 0) + usage.ru_utime + usage.ru_stime, 1
    )
    save()
    return 0 if not failed else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
