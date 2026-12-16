"""Builds the core prerequisites of the trace modules one at a time, smallest grid first.

This lane's own program for the review of issue 1293. Each module is one `lake build` under
`env -i` and `unshare -n` with a 30-minute cap, logged to replay-log.jsonl as PREREQ.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import time
from pathlib import Path

S = Path("/SCRATCH")
TREE = S / "ext-bystrov-tree/packing18"
TOOL = S / "lean-home/.elan/toolchains/leanprover--lean4---v4.36.0/bin"
OUT = S / "r1293/build"
ENV = {"PATH": f"{TOOL}:/usr/bin:/bin", "HOME": str(S / "lean-home"), "LEAN_NUM_THREADS": "1",
       "LANG": "C.UTF-8"}


def main() -> int:
    for name in sys.argv[1:]:
        if (OUT / "STOP2").exists():
            break
        t0 = time.time()
        p = subprocess.Popen(["unshare", "-n", "--", str(TOOL / "lake"), "build", "ConjectureLab.Pack18." + name],
                             cwd=TREE, env=ENV, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
                             start_new_session=True)
        try:
            out, _ = p.communicate(timeout=30 * 60)
            rc = p.returncode
        except subprocess.TimeoutExpired:
            os.killpg(p.pid, 9)
            out, _ = p.communicate()
            rc = -9
        with open(OUT / "replay-log.jsonl", "a") as fh:
            fh.write(json.dumps({"module": "PREREQ:" + name, "rc": rc, "seconds": round(time.time() - t0, 1),
                                 "tail": out[-200:]}) + "\n")
    (OUT / "CORE-ENDED").write_text("prerequisite builds ended\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
