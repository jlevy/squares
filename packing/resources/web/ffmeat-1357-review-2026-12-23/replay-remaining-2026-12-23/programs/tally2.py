#!/usr/bin/env python3
"""Tally of the second replay of the compiled evaluations of issue 1357.

Usage: tally2.py FIRST_SUMMARY.json LOG_DIR OUT.json
FIRST_SUMMARY is `out/replay/summary.json` of the first replay, which holds, for each of
the 27 evaluations, the producer's seconds, the number of classes it decides and what
the first replay did. LOG_DIR holds the driver's logs of this replay, one JSON line for
each `lean` run, the scheduler's log `queue2.txt` and `load.txt`, one line a minute with
the load averages and the evaluations in flight. It writes one receipt and prints the
table of the addendum. The load of an evaluation is the mean of the one-minute averages
sampled while it was in flight, or, for the evaluations that ran before the sampling
began, the one-minute average in the scheduler's line for its start. Standard library
only.
"""

from __future__ import annotations

import json
from pathlib import Path
import sys

LABELS = {"cpu cap": "CPU cap", "wall cap": "wall limit", "memory": "memory stop", "": "failed"}


def main() -> int:
    first = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    logs, out = Path(sys.argv[2]), Path(sys.argv[3])
    rows = []
    for path in sorted(logs.glob("*.jsonl")):
        for line in path.read_text(encoding="utf-8").splitlines():
            row = json.loads(line)
            row["output_tail"] = row.pop("output", "")[-600:]
            row["log"] = path.name
            rows.append(row)
    rows.sort(key=lambda r: r["utc"])
    samples: dict[str, list[float]] = {}
    for line in (logs / "load.txt").read_text(encoding="utf-8").splitlines():
        words = line.split()
        for name in words[4:]:
            samples.setdefault(name, []).append(float(words[1]))
    at_start: dict[str, float] = {}
    for line in (logs / "queue2.txt").read_text(encoding="utf-8").splitlines():
        words = line.split()
        if len(words) > 3 and words[1] == "start" and "load" in words:
            at_start[words[2].removeprefix("Sq28.Replay")] = float(
                words[words.index("load") + 1]
            )
    table = []
    for e in first["evaluations"]:
        runs = [r for r in rows if r["module"] == e["module"]]
        done = [r for r in runs if r["rc"] == 0]
        bad = [r for r in runs if r["rc"] != 0]
        axioms = ""
        if done:
            text = done[0]["output_tail"]
            axioms = " ".join(text[text.find("depends on axioms") :].split())
        short = e["module"].removeprefix("Sq28.Replay")
        table.append({
            "module": e["module"],
            "load_mean_of_minute_samples": round(sum(samples[short]) / len(samples[short]), 2) if short in samples else None,
            "load_minute_samples": len(samples.get(short, [])),
            "load_at_start": at_start.get(short),
            "masks": e["masks"],
            "producer_seconds": e["producer_seconds"],
            "first_replay": {"true": e["replayed"], "cpu_seconds": e["cpu_seconds"], "olean_sha256": e["olean_sha256"]},
            "this_replay": {
                "runs": len(runs),
                "true": bool(done),
                "cpu_seconds": done[0]["cpu_s"] if done else None,
                "wall_seconds": done[0]["wall_s"] if done else None,
                "peak_resident_mb": done[0]["peak_rss_mb"] if done else None,
                "olean_sha256": done[0]["olean_sha256"] if done else None,
                "axiom_report": axioms,
                "runs_that_did_not_complete": [
                    {"rc": r["rc"], "stopped": r["stopped"], "cpu_seconds": r["cpu_s"], "wall_seconds": r["wall_s"],
                     "peak_resident_mb": r["peak_rss_mb"], "utc": r["utc"], "output_tail": r["output_tail"]}
                    for r in bad
                ],
            },
        })  # fmt: skip
    either = [t for t in table if t["first_replay"]["true"] or t["this_replay"]["true"]]
    both = [t for t in table if t["first_replay"]["true"] and t["this_replay"]["true"]]
    passes = [t for t in either if t["module"] != "Sq28.ReplayBridge"]
    here = [t for t in table if t["this_replay"]["true"]]
    kernel = [r for r in rows if not r["native"]]
    again = [t for t in both if t["module"] != "Sq28.ReplayBridge"]
    summary = {
        "program": "tally2.py",
        "cpu_ratio_to_first_replay": {
            t["module"]: round(
                t["this_replay"]["cpu_seconds"] / t["first_replay"]["cpu_seconds"], 2
            )
            for t in again
        },
        "evaluations_total": len(table),
        "true_in_this_replay": len(here),
        "true_in_either_replay": len(either),
        "true_in_both_replays": len(both),
        "same_olean_digest_in_both": sum(
            1
            for t in both
            if t["first_replay"]["olean_sha256"] == t["this_replay"]["olean_sha256"]
        ),
        "never_true_here": [t["module"] for t in table if t not in either],
        "runs_that_did_not_complete": sum(
            len(t["this_replay"]["runs_that_did_not_complete"]) for t in table
        ),
        "classes_decided_in_either_replay": sum(t["masks"] for t in passes),
        "classes_total": sum(t["masks"] for t in table if t["module"] != "Sq28.ReplayBridge"),
        "cpu_seconds_of_completed_evaluations": round(
            sum(t["this_replay"]["cpu_seconds"] for t in here), 1
        ),
        "producer_seconds_of_completed_evaluations": sum(t["producer_seconds"] for t in here),
        "cpu_seconds_of_runs_that_did_not_complete": round(
            sum(r["cpu_s"] for r in rows if r["native"] and r["rc"] != 0), 1
        ),
        "cpu_seconds_of_other_lean_runs": round(sum(r["cpu_s"] for r in kernel), 1),
        "other_lean_runs": len(kernel),
        "other_lean_runs_failed": [
            {k: r[k] for k in ("module", "rc", "stopped", "cpu_s", "peak_rss_mb")}
            for r in kernel
            if r["rc"] != 0
        ],
        "cpu_seconds_logged": round(sum(r["cpu_s"] for r in rows), 1),
        "peak_resident_mb": max((r["peak_rss_mb"] for r in rows), default=0),
        "evaluations": table,
        "rows": rows,
    }
    out.write_text(json.dumps(summary, indent=1) + "\n", encoding="utf-8")
    print(
        "| Evaluation | Classes | Producer, s | Result in this replay | CPU here, s | Ratio | Load | Runs that did not complete | First replay, CPU s |"
    )
    print("| --- | --- | --- | --- | --- | --- | --- | --- | --- |")
    for t in table:
        r = t["this_replay"]
        name = t["module"].removeprefix("Sq28.Replay")
        count = "refinement" if name == "Bridge" else f"{t['masks']:,}"
        bad = (
            "; ".join(
                f"{b['cpu_seconds']:,.0f} CPU-s, {LABELS[b['stopped']]}"
                for b in r["runs_that_did_not_complete"]
            )
            or "none"
        )
        if r["true"]:
            here_, cpu, ratio = (
                "`true`",
                f"{r['cpu_seconds']:,.0f}",
                f"{r['cpu_seconds'] / t['producer_seconds']:.2f}",
            )
        else:
            here_, cpu, ratio = (
                ("not completed" if r["runs"] else "not run again"),
                "n/a",
                "n/a",
            )
        f = t["first_replay"]
        was = f"`true`, {f['cpu_seconds']:,.0f}" if f["true"] else "not run"
        if not r["runs"]:
            load = "n/a"
        elif t["load_minute_samples"] >= 5:
            load = f"{t['load_mean_of_minute_samples']:.1f}"
        elif t["load_at_start"] is not None:
            load = f"{t['load_at_start']:.1f} at start"
        else:
            load = "n/a"
        print(
            f"| `{name}` | {count} | {t['producer_seconds']:,} | {here_} | {cpu} | {ratio} | {load} | {bad} | {was} |"
        )
    print({k: v for k, v in summary.items() if k not in ("rows", "evaluations")})
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
