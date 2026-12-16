"""Run r1309_nine_check in parallel parts and collect one receipt (issue 1309, side nine).

Usage:  python -I r1309_cover.py BINARY CERT_DIR OUT_JSON JOBS [--dump FILE EVERY] [CHECKER ARGS ...]

Every root cell belongs to exactly one part, so the parts together are the whole cover.
The receipt holds each part's counts, their totals, and the identity that a forest of
full binary trees satisfies: twice the leaves equals the nodes plus the roots.  With
`--dump`, each part writes every EVERY-th paid leaf and the samples are joined in FILE.
"""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import time
from pathlib import Path

COUNTS = ("cells", "roots", "nodes", "paid_leaves", "empty", "undecided", "leaves_with_selector_credit")


def main() -> int:
    binary, cert, out, jobs = sys.argv[1], sys.argv[2], Path(sys.argv[3]), int(sys.argv[4])
    extra = sys.argv[5:]
    dump = None
    if extra[:1] == ["--dump"]:
        dump, every, extra = Path(extra[1]), extra[2], extra[3:]
    start = time.monotonic()
    with tempfile.TemporaryDirectory() as tmp:
        procs = []
        for part in range(jobs):
            cmd = [binary, cert, str(part), str(jobs), *extra]
            if dump is not None:
                cmd += ["--dump", f"{tmp}/dump-{part}.txt", every]
            procs.append(subprocess.Popen(cmd, stdout=subprocess.PIPE, text=True))
        parts = []
        for proc in procs:
            text, _ = proc.communicate()
            fields = dict(line.split(" ", 1) for line in text.splitlines() if " " in line)
            row = {k: (int(v) if v.lstrip("-").isdigit() else v) for k, v in fields.items()}
            row["exit_status"] = proc.returncode
            parts.append(row)
        if dump is not None:
            dump.write_text("".join(Path(f"{tmp}/dump-{part}.txt").read_text() for part in range(jobs)))
    totals = {k: sum(p.get(k, 0) for p in parts) for k in COUNTS}
    forest = 2 * (totals["paid_leaves"] + totals["empty"]) == totals["nodes"] + totals["roots"]
    passed = all(p["exit_status"] == 0 and p.get("RESULT") == "PASS" for p in parts) and totals["undecided"] == 0
    receipt = {
        "result": "PASS" if passed and forest and totals["cells"] == 6400 else "NOT PASSED",
        "checker_arguments": extra,
        "threshold": parts[0].get("threshold"),
        "total_cost": parts[0].get("total_cost"),
        "margin_75T_minus_M": parts[0].get("margin_75T_minus_M"),
        "images_digest": parts[0].get("images_digest"),
        "totals": totals,
        "forest_identity_holds": forest,
        "max_depth": max(p.get("max_depth", 0) for p in parts),
        "least_slack": min(p.get("least_slack", 0) for p in parts),
        "wall_seconds": round(time.monotonic() - start),
        "parts": parts,
    }
    out.write_text(json.dumps(receipt, indent=1) + "\n")
    print(receipt["result"], json.dumps(totals))
    return 0 if receipt["result"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
