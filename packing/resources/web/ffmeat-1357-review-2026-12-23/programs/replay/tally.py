#!/usr/bin/env python3
"""Summarize the replay logs: one JSON receipt and a Markdown table of the 27 evaluations.

Usage: tally.py LOG_DIR PRODUCER_LOG SRC/lean OUT.json
The producer's seconds are the differences of the `Checking` lines of the source's
`results/lean-full.txt`. The number of masks an evaluation decides is read from the
text of `DiscreteCases.lean` and `Routes.lean`: a band decides the masks of its blocks
that are on no finer route, and a finer route decides its own list. Standard library
only.
"""

from __future__ import annotations

import json
from pathlib import Path
import re
import sys


def main() -> int:
    logs, producer_log, lean, out = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3]), Path(sys.argv[4])
    cases = (lean / "Sq28/DiscreteCases.lean").read_text(encoding="utf-8")
    routes = (lean / "Sq28/Routes.lean").read_text(encoding="utf-8")
    block = {n: [int(x) for x in re.findall(r"\d+", b)] for n, b in re.findall(r"def maskBlock(\d\d) : Array ℕ := #\[([^\]]*)\]", cases)}
    fine = {n: [int(x) for x in re.findall(r"\d+", b)] for n, b in re.findall(r"def (\w+)Set : List ℕ := \[([^\]]*)\]", routes)}
    finer = {m for v in fine.values() for m in v}
    masks = {"Sq28.ReplayBridge": 1}
    for n, b in re.findall(r"def band(\d\d) : List \(Array ℕ\) := \[([^\]]*)\]", routes):
        masks[f"Sq28.ReplayBand{n}"] = sum(1 for k in re.findall(r"maskBlock(\d\d)", b) for m in block[k] if m not in finer)
    for n, v in fine.items():
        masks[f"Sq28.Replay{n.title()}"] = len(v)
    reference = sum(1 << i for i in range(32) if i not in (7, 12, 19, 24))
    holder = [f"Sq28.ReplayBand{n}" for n, b in re.findall(r"def band(\d\d) : List \(Array ℕ\) := \[([^\]]*)\]", routes)
              for k in re.findall(r"maskBlock(\d\d)", b) if reference in block[k] and reference not in finer]
    marks = re.findall(r"^Checking (\S+) ([\d.]+)$", producer_log.read_text(encoding="utf-8"), re.M)
    end = float(re.search(r"elapsed ([\d.]+) seconds", producer_log.read_text(encoding="utf-8")).group(1))
    producer = {m: round(float(marks[i + 1][1] if i + 1 < len(marks) else end) - float(t)) for i, (m, t) in enumerate(marks)}
    rows = []
    for path in sorted(logs.glob("*.jsonl")):
        for line in path.read_text(encoding="utf-8").splitlines():
            row = json.loads(line)
            row.pop("output", None)
            row["log"] = path.name
            rows.append(row)
    rows.sort(key=lambda r: r["utc"])
    kernel = [r for r in rows if r["rc"] == 0 and not r["native"]]
    native = [m for m in producer if m.startswith("Sq28.Replay")]
    table = []
    for m in native:
        runs = [r for r in rows if r["module"] == m]
        done = [r for r in runs if r["rc"] == 0]
        entry = {
            "module": m,
            "producer_seconds": producer[m],
            "masks": masks[m],
            "replayed": bool(done),
            "cpu_seconds": done[0]["cpu_s"] if done else None,
            "wall_seconds": done[0]["wall_s"] if done else None,
            "peak_resident_mb": done[0].get("peak_rss_mb") if done else None,
            "olean_sha256": done[0]["olean_sha256"] if done else None,
            "stopped_runs": [
                {"cpu_seconds": r["cpu_s"], "wall_seconds": r["wall_s"], "stopped": r["stopped"] or "by hand", "rc": r["rc"], "utc": r["utc"]}
                for r in runs if r["rc"] != 0
            ],
        }
        table.append(entry)
    summary = {
        "kernel_only": {
            "module_builds": len(kernel),
            "source_modules": sorted(r["module"] for r in kernel if r["module"].startswith("Sq28.")),
            "split_pieces": sum(1 for r in kernel if r["module"].startswith("R1357Blocks.")),
            "cpu_seconds": round(sum(r["cpu_s"] for r in kernel), 1),
            "wall_seconds": round(sum(r["wall_s"] for r in kernel), 1),
            "peak_resident_mb": max(r.get("peak_rss_mb", 0) for r in kernel),
            "peak_anonymous_mb": max(r.get("peak_anon_mb", 0) for r in kernel),
            "failed_runs": [
                {k: r.get(k) for k in ("module", "rc", "stopped", "cpu_s", "peak_rss_mb", "peak_anon_mb", "lean_memory_mb", "log")}
                for r in rows if r["rc"] != 0 and not r["native"]
            ],
        },
        "evaluations": table,
        "evaluations_replayed": sum(1 for e in table if e["replayed"]),
        "evaluations_total": len(table),
        "producer_seconds_replayed": sum(e["producer_seconds"] for e in table if e["replayed"]),
        "producer_seconds_total": sum(e["producer_seconds"] for e in table),
        "masks_decided_by_replayed_first_pass_evaluations": sum(e["masks"] for e in table if e["replayed"] and e["module"] != "Sq28.ReplayBridge"),
        "evaluation_that_decides_the_reference_mask": holder,
        "masks_total": sum(e["masks"] for e in table if e["module"] != "Sq28.ReplayBridge"),
        "cpu_seconds_of_replayed_evaluations": round(sum(e["cpu_seconds"] for e in table if e["replayed"]), 1),
        "cpu_seconds_of_stopped_runs": round(sum(s["cpu_seconds"] for e in table for s in e["stopped_runs"]), 1),
        "cpu_seconds_logged": round(sum(r["cpu_s"] for r in rows), 1),
        "rows": rows,
    }
    out.write_text(json.dumps(summary, indent=1) + "\n", encoding="utf-8")
    labels = {"cpu cap": "CPU cap", "wall cap": "wall limit", "memory": "memory stop", "by hand": "by hand"}
    print("| Evaluation | Masks | Producer, s | Result here | CPU here, s | Ratio | Runs stopped here |")
    print("| --- | --- | --- | --- | --- | --- | --- |")
    for e in table:
        stopped = "; ".join(f"{s['cpu_seconds']:,.0f} CPU-s, {labels[s['stopped']]}" for s in e["stopped_runs"]) or "none"
        if e["replayed"]:
            here, cpu, ratio = "`true`", f"{e['cpu_seconds']:,.0f}", f"{e['cpu_seconds'] / e['producer_seconds']:.2f}"
        else:
            capped = any(s["stopped"] == "cpu cap" for s in e["stopped_runs"])
            here = "stopped at the CPU cap" if capped else "not completed" if e["stopped_runs"] else "not run"
            cpu, ratio = "n/a", "n/a"
        count = "refinement" if e["module"] == "Sq28.ReplayBridge" else f"{e['masks']:,}"
        print(f"| `{e['module'].removeprefix('Sq28.Replay')}` | {count} | {e['producer_seconds']:,} | {here} | {cpu} | {ratio} | {stopped} |")
    print({k: v for k, v in summary.items() if k not in ("rows", "evaluations", "kernel_only")})
    print({k: v for k, v in summary["kernel_only"].items() if k != "source_modules"}, len(summary["kernel_only"]["source_modules"]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
