"""Lane r1112: run the standing verifier (sqverify-fast) over a net in bounded ranges.

It only calls the binary this repository's crate builds; it reads none of its source.
Each range is one invocation, `--candidate CERT --n N --directions a-b --threads K
--confirm`, whose standard output (one JSON receipt per direction and a summary line) is
appended to OUT.jsonl. A range already in OUT.jsonl is skipped, so the run resumes. The
run stops before starting a range once `--max-seconds` of wall time have passed; every
range is sized to stay under one hour.

    python3 r1112_sv.py BINARY CERT.json.gz --n 31 --directions 0-5924 --chunk 150 \
        --threads 2 --max-seconds 3300 --out OUT.jsonl
"""

from __future__ import annotations

import argparse
import hashlib
import json
import resource
import subprocess
import sys
import time
from pathlib import Path


def done_ranges(out: Path) -> set[int]:
    seen: set[int] = set()
    if out.exists():
        for line in out.read_text().splitlines():
            if line.strip():
                doc = json.loads(line)
                if "r" in doc:
                    seen.add(int(doc["r"]))
    return seen


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("binary")
    ap.add_argument("cert")
    ap.add_argument("--n", type=int, required=True)
    ap.add_argument("--directions", required=True, help="a-b, or a comma list of indices")
    ap.add_argument("--chunk", type=int, default=150)
    ap.add_argument("--threads", type=int, default=2)
    ap.add_argument("--max-seconds", type=float, default=3300.0)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    if "-" in args.directions:
        a, b = (int(v) for v in args.directions.split("-"))
        wanted = list(range(a, b + 1))
    else:
        wanted = [int(v) for v in args.directions.split(",")]
    out = Path(args.out)
    log = out.with_suffix(".runs.json")
    runs = json.loads(log.read_text()) if log.exists() else []
    seen = done_ranges(out)
    todo = [r for r in wanted if r not in seen]
    started = time.time()
    binary_sha = hashlib.sha256(Path(args.binary).read_bytes()).hexdigest()
    cert_sha = hashlib.sha256(Path(args.cert).read_bytes()).hexdigest()
    while todo:
        if time.time() - started > args.max_seconds:
            print(f"stopped by the time limit with {len(todo)} directions left")
            break
        part, todo = todo[: args.chunk], todo[args.chunk :]
        contiguous = part == list(range(part[0], part[-1] + 1))
        spec = f"{part[0]}-{part[-1]}" if contiguous and len(part) > 1 else ",".join(map(str, part))
        argv = [
            args.binary, "--candidate", args.cert, "--n", str(args.n),
            "--directions", spec, "--threads", str(args.threads), "--confirm",
        ]  # fmt: skip
        before = resource.getrusage(resource.RUSAGE_CHILDREN)
        t0 = time.time()
        proc = subprocess.run(argv, capture_output=True, text=True, check=False)
        after = resource.getrusage(resource.RUSAGE_CHILDREN)
        with out.open("a") as sink:
            sink.write(proc.stdout)
        runs.append(
            {
                "directions": spec,
                "exit": proc.returncode,
                "wall_seconds": round(time.time() - t0, 1),
                "cpu_seconds": round(
                    after.ru_utime + after.ru_stime - before.ru_utime - before.ru_stime, 1
                ),
                "stderr_tail": proc.stderr[-400:],
                "binary_sha256": binary_sha,
                "certificate_sha256": cert_sha,
                "argv": argv[1:],
            }
        )
        log.write_text(json.dumps(runs, indent=1) + "\n")
        print(spec, "exit", proc.returncode, runs[-1]["cpu_seconds"], "CPU-s", flush=True)
        if proc.returncode == 2:
            print("admission refusal:", proc.stderr.strip()[-300:])
            break
    return 0


if __name__ == "__main__":
    sys.exit(main())
