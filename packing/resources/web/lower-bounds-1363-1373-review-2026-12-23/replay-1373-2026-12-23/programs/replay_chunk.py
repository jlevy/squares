"""Run the source's `mark_prover` of issue 1373 on one residue of the class list.

Written by replay lane lane-p1373 (bead think-t99g) for the complete replay that the
review of 23 December 2026 could not afford. It decides nothing itself: the standard
input is written by `cmd_kim_input` of the packet's unchanged `rlb_author_map.py`, as in
the review's sample runs, and the verdict is whatever the unmodified program prints.

A chunk is the classes whose rank in the review's class list is `offset` modulo
`stride`. The program runs with one thread, an empty environment, and a CPU limit of
1,800 seconds, so no single process passes 30 CPU-minutes; a chunk the limit stops is
recorded with its exit status and decides no class.

    python3 -I replay_chunk.py PROGRAMS MARKS.json CERT.json ENGINE STRIDE OFFSET NODES OUT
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
    programs, marks, cert, engine = sys.argv[1:5]
    stride, offset, nodes = (int(v) for v in sys.argv[5:8])
    out = Path(sys.argv[8])
    sys.path.insert(0, programs)
    from rlb_author_map import cmd_kim_input  # noqa: PLC0415

    text = cmd_kim_input([marks, cert, str(stride), str(offset), str(nodes), "1"])
    lines = text.splitlines()
    data = json.loads(Path(marks).read_text(encoding="utf-8"))
    count, u = (int(v) for v in lines[2 + len(data["marks"])].split())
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
        "stride": stride,
        "offset": offset,
        "node_limit": nodes,
        "threads": 1,
        "classes": count,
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
