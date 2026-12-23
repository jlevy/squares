"""Run `mark_prover` of issue 1373 on the source's own choice of representatives.

A comparison run of replay lane lane-p1373, not part of the replay. The replay gives the
program this review's representative of each class; the source's published node counts
come from the representative its `verify_all.py` picks, the first member of each orbit in
lexicographic order of the source's mark indices. This program rebuilds that list from
this review's classes and symmetries (it imports nothing of the source), checks that it
has one entry per class, and runs the residue `offset` modulo `stride` of it with one
thread under the same limits as `replay_chunk.py`. If the totals then equal the published
ones, the differences seen in the replay come from the choice of representative alone.

    python3 -I replay_source_order.py PROGRAMS MARKS.json CERT.json ENGINE STRIDE OFFSET NODES OUT
"""

from __future__ import annotations

import hashlib
import json
import resource
import subprocess
import sys
import time
from pathlib import Path

CPU_LIMIT = 1800


def limit_cpu() -> None:
    resource.setrlimit(resource.RLIMIT_CPU, (CPU_LIMIT, CPU_LIMIT + 5))


def main() -> int:
    programs, marks_path, cert_path, engine = sys.argv[1:5]
    stride, offset, nodes = (int(v) for v in sys.argv[5:8])
    out = Path(sys.argv[8])
    sys.path.insert(0, programs)
    from rlb_run import classes_of, load_marks, symmetries  # noqa: PLC0415

    marks, side, data = load_marks(marks_path)
    cert = json.loads(Path(cert_path).read_text(encoding="utf-8"))
    source_marks = [(int(x), int(y)) for x, y in cert["marks"]]
    if sorted(source_marks) != sorted(marks) or int(cert["L_millionths"]) != side:
        raise SystemExit("the certificate's marks are not this review's marks")
    to_source = [source_marks.index(m) for m in marks]
    u = int(cert["u_miss"])
    perms = symmetries(marks)
    reps = classes_of(marks, u)["reps"]
    firsts = sorted(
        min(tuple(sorted(to_source[p[i]] for i in rep)) for p in perms.values()) for rep in reps
    )
    if len(set(firsts)) != len(reps):
        raise SystemExit("two classes share a first member")
    chunk = firsts[offset::stride]
    lines = [f"{len(marks)} {side} 48 1024 {nodes} 1", " ".join(map(str, cert["angles_K48_Q1024"]))]
    lines += [f"{x} {y}" for x, y in source_marks]
    lines += [f"{len(chunk)} {u}"]
    lines += [" ".join(map(str, r)) for r in chunk]
    text = "\n".join(lines) + "\n"
    t0 = time.time()
    proc = subprocess.Popen(
        [engine],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.DEVNULL,
        env={},
        preexec_fn=limit_cpu,
    )
    stdout, _ = proc.communicate(text.encode())
    usage = resource.getrusage(resource.RUSAGE_CHILDREN)
    body = {
        "n": int(data["n"]),
        "representatives": "first member of each orbit in the source's index order",
        "list_sha256": hashlib.sha256(json.dumps(firsts).encode()).hexdigest(),
        "stride": stride,
        "offset": offset,
        "node_limit": nodes,
        "threads": 1,
        "classes": len(chunk),
        "unused_marks": u,
        "stdin_sha256": hashlib.sha256(text.encode()).hexdigest(),
        "exit": proc.returncode,
        "stdout": stdout.decode().splitlines(),
        "cpu_user_seconds": round(usage.ru_utime, 2),
        "cpu_system_seconds": round(usage.ru_stime, 2),
        "wall_seconds": round(time.time() - t0, 1),
    }
    out.write_text(json.dumps(body, indent=1) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
