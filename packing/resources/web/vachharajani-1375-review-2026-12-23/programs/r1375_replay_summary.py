"""Summary of this lane's Lean runs from the driver's logs and outputs (lane-r1375).

Reads the JSONL log that `r1375_lean.py` wrote for one project and the directory of
compiler outputs beside it.  Reports the modules that built, the runs that were stopped,
CPU time, the largest anonymous memory of a module that built, and every axiom report
that Lean printed, grouped by the list of axioms.

Usage: python3 -I r1375_replay_summary.py NAME LOG.jsonl OUT_DIR
"""

from __future__ import annotations

import json
import os
import re
import sys

name, log_path, out_dir = sys.argv[1:4]
rows = [json.loads(line) for line in open(log_path, encoding="utf-8")]
built = [row for row in rows if row["rc"] == 0 and row["olean"]]
reports: dict[str, list[str]] = {}
for file in sorted(os.listdir(out_dir)):
    text = open(os.path.join(out_dir, file), encoding="utf-8", errors="replace").read()
    flat = re.sub(r"\s+", " ", text)
    for constant, axioms in re.findall(r"'([^']+)' depends on axioms: \[([^\]]*)\]", flat):
        reports.setdefault(axioms, []).append(constant)
    for constant in re.findall(r"'([^']+)' does not depend on any axioms", flat):
        reports.setdefault("", []).append(constant)
out = {
    "project": name,
    "runs": len(rows),
    "modules_built": len({row["module"] for row in built}),
    "own_files_built": sorted(row["module"] for row in built if row["module"].startswith("R1375")),
    "cpu_seconds_all_runs": round(sum(row["cpu_s"] for row in rows), 1),
    "largest_anonymous_kb_of_a_built_module": max((row["peak_anon_kb"] for row in built), default=0),
    "runs_not_built": [
        {key: row.get(key) for key in ["module", "rc", "cpu_s", "peak_anon_kb", "stopped", "errors", "extra_options", "source_sha256"]}
        for row in rows
        if not (row["rc"] == 0 and row["olean"])
    ],
    "axiom_reports": {axioms: {"count": len(found), "constants": sorted(found) if len(found) <= 12 else sorted(found)[:6] + ["..."]} for axioms, found in sorted(reports.items())},
    "errors_in_built_modules": sum(row["errors"] for row in built),
    "sorry_warnings": sum(row["sorry_warnings"] for row in rows),
}
sys.stdout.write(json.dumps(out, indent=1) + "\n")
