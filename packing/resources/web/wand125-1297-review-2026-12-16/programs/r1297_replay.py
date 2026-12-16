"""Kernel replay of compiled modules with the toolchain's `leanchecker`, lane r1297.

Written after the findings freeze. `r1297_build.py` compiles modules and keeps their
`.olean` files; this program hands each one to `leanchecker`, the checker that ships
with the pinned Lean toolchain, which reads the module's declarations back from the
object file and sends each through the kernel again on top of the module's imports. It
is the check the reviewed source's record calls "replayed with LeanChecker", run here
with the stock binary and not with the source's driver.

For every module named as built in a `r1297_build.py` receipt, in that order and one at
a time, it runs `leanchecker MODULE` under `/usr/bin/env -i` with `PATH` (the toolchain's
`bin`, then `/usr/bin:/bin`), `HOME` (a scratch directory) and `LEAN_PATH` (the directory
of compiled objects, then each dependency's library directory), and records exit code,
wall time, the object's SHA-256 and the tail of the output. A module named with `--skip`
is recorded as skipped. One control runs first: a module name that does not exist must
make the checker fail.

Usage:

    python3 r1297_replay.py --built BUILD_RECEIPT.json --out OLEAN_DIR \
        --prefix TOOLCHAIN_PREFIX --packages DEPS/.lake/packages --home SCRATCH \
        --receipt RECEIPT.json [--skip MODULE ...] [--timeout SECONDS]
"""

from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
import sys
import time
from pathlib import Path
from typing import Any


def lean_path(packages: Path, out: Path) -> str:
    libs = sorted(str(p / ".lake/build/lib/lean") for p in packages.iterdir() if p.is_dir())
    return ":".join([str(out), *libs])


def run_checker(
    prefix: Path, env: dict[str, str], module: str, timeout: float
) -> dict[str, Any]:
    command = ["/usr/bin/env", "-i", *[f"{k}={v}" for k, v in env.items()]]
    command += [str(prefix / "bin/leanchecker"), module]
    started = time.monotonic()
    try:
        done = subprocess.run(
            command, capture_output=True, text=True, timeout=timeout, check=False
        )
        code: int | str = done.returncode
        output = done.stdout + done.stderr
    except subprocess.TimeoutExpired:
        code, output = "timeout", ""
    return {
        "exit": code,
        "wall_s": round(time.monotonic() - started, 1),
        "output_tail": output[-600:],
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--built", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--prefix", type=Path, required=True)
    parser.add_argument("--packages", type=Path, required=True)
    parser.add_argument("--home", type=Path, required=True)
    parser.add_argument("--receipt", type=Path, required=True)
    parser.add_argument("--skip", nargs="*", default=[])
    parser.add_argument("--timeout", type=float, default=900.0)
    args = parser.parse_args()

    built: list[str] = json.loads(args.built.read_text(encoding="utf-8"))["built"]
    env = {
        "PATH": f"{args.prefix / 'bin'}:/usr/bin:/bin",
        "HOME": str(args.home),
        "LEAN_PATH": lean_path(args.packages, args.out),
    }
    version = subprocess.run(
        [str(args.prefix / "bin/lean"), "--version"],
        capture_output=True,
        text=True,
        check=False,
    ).stdout.strip()
    receipt: dict[str, Any] = {
        "kind": "r1297-leanchecker-replay/v1",
        "lean_version": version,
        "environment_keys": sorted(env),
        "command": "leanchecker MODULE, one module per process",
        "control_missing_module": run_checker(
            args.prefix, env, "R1297NoSuchModule", args.timeout
        ),
        "modules": {},
    }
    for module in built:
        if module in args.skip:
            result: dict[str, Any] = {"exit": None, "skipped": "named with --skip"}
        else:
            result = run_checker(args.prefix, env, module, args.timeout)
            olean = args.out / f"{module}.olean"
            result["olean_sha256"] = hashlib.sha256(olean.read_bytes()).hexdigest()
        receipt["modules"][module] = result
        sys.stdout.write(f"{module}\t{result['exit']}\t{result.get('wall_s', '')}\n")
        sys.stdout.flush()
        args.receipt.write_text(json.dumps(receipt, indent=1) + "\n", encoding="utf-8")
    checked = [m for m, r in receipt["modules"].items() if r["exit"] == 0]
    failed = [m for m, r in receipt["modules"].items() if r["exit"] not in (0, None)]
    receipt["passed"] = checked
    receipt["failed"] = failed
    receipt["skipped"] = [m for m, r in receipt["modules"].items() if r["exit"] is None]
    receipt["wall_s_sum"] = round(
        sum(r.get("wall_s", 0.0) for r in receipt["modules"].values()), 1
    )
    args.receipt.write_text(json.dumps(receipt, indent=1) + "\n", encoding="utf-8")
    return 0 if not failed and receipt["control_missing_module"]["exit"] != 0 else 1


if __name__ == "__main__":
    sys.exit(main())
