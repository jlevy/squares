"""Counts of the result files of the response review (issue 1114), for the review's tables.
A reader written by lane r1114b after the checker freeze; it decides nothing (the board is
decided by r1114b_tally.py).

Usage: python -I r1114b_summary.py --out SUMMARY.json [--b1 FILE...] [--b2 FILE...]
           [--files NAME=FILE...]

--b1 and --b2 take result files of r1114b_replay.py; --files takes result files of
r1114b_check_files.py under a name of the caller's choice. For every group: lines,
verdict counts, digests equal, CPU seconds by step, sizes, and for the clean-room checker
whether its counts by reason equal those in the source checker's line.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter
from pathlib import Path


def lines(files: list[str]) -> list[dict]:
    out = []
    for f in files:
        for ln in Path(f).read_text(encoding="utf-8").splitlines():
            try:
                out.append(json.loads(ln))
            except ValueError:
                pass
    return out


def e1_counts(line: str) -> dict:
    d = {k: int(v) for k, v in re.findall(r"\b(cuts|r0|r1|r2|r4|noop|splits|leaves|hleaves|K)=(\d+)", line or "")}
    return d


def same_counts(e: dict, o: dict) -> bool:
    return bool(e) and bool(o) and (e.get("r0"), e.get("r1"), e.get("r2"), e.get("r4"), e.get("noop"),
                                    e.get("splits")) == (o.get("cut0"), o.get("cut1"), o.get("cut2"),
                                                          o.get("cut4"), o.get("cut_empty"), o.get("splits"))


def replay_group(files: list[str]) -> dict:
    rows = [r for r in lines(files) if "pos" in r]
    heads = [r for r in lines(files) if "start" in r]
    ends = [r for r in lines(files) if "end" in r]
    own = [r for r in rows if "own_verdict" in r]
    g = {
        "files": [Path(f).name for f in files], "cases": len(rows), "distinct_unowned": len({r["unowned"] for r in rows}),
        "positions_min_max": [min(r["pos"] for r in rows), max(r["pos"] for r in rows)] if rows else None,
        "engine_result": Counter(str(r.get("engine_result"))[:40] for r in rows),
        "regenerated": sum("sha256" in r for r in rows),
        "digest_equal": sum(bool(r.get("digest_equal")) for r in rows),
        "e1check_verdict": Counter(r.get("e1check_verdict", "NOT_RUN") for r in rows),
        "e1check_used_disjoint": sum(bool(r.get("e1check_used_disjoint")) for r in rows),
        "e1check_names_unowned": sum(bool(r.get("e1check_names_unowned")) for r in rows),
        "levels": Counter(str(r.get("level")) for r in rows),
        "bytes_total": sum(r.get("bytes", 0) for r in rows),
        "bytes_max": max((r.get("bytes", 0) for r in rows), default=0),
        "cuts_total": sum(e1_counts(r.get("e1check_line", "")).get("cuts", 0) for r in rows),
        "with_split": sum(e1_counts(r.get("e1check_line", "")).get("splits", 0) > 0 for r in rows),
        "cpu_engine_s": round(sum(r.get("cpu_engine_s", 0) for r in rows), 1),
        "cpu_e1check_s": round(sum(r.get("cpu_e1check_s", 0) for r in rows), 1),
        "cpu_own_s": round(sum(r.get("cpu_own_s", 0) for r in rows), 1),
        "cpu_driver_s": round(sum(r.get("cpu_driver_s", 0) for r in rows), 1),
        "cpu_engine_max_s": max((r.get("cpu_engine_s", 0) for r in rows), default=0),
        "cpu_e1check_max_s": max((r.get("cpu_e1check_s", 0) for r in rows), default=0),
        "board_file_equals_boards_json_and_marks_distinct": all(
            h.get("e1check_board_file_equals_boards_json_and_marks_distinct") for h in heads) if heads else None,
        "runs_started": len(heads), "runs_ended": len(ends),
        "first_start": min((h["start"] for h in heads), default=None),
        "last_end": max((e["end"] for e in ends), default=None),
        "clean_room": {
            "cases": len(own), "interpreters": Counter(r.get("own_interpreter") for r in own),
            "verdict": Counter(r["own_verdict"] for r in own),
            "used_disjoint": sum(bool(r.get("own_used_disjoint")) for r in own),
            "verdict_equals_e1check": sum(r["own_verdict"] == r.get("e1check_verdict") for r in own),
            "counts_equal_e1check": sum(same_counts(e1_counts(r.get("e1check_line", "")), r.get("own_counts") or {})
                                        for r in own),
            "positions_min_max": [min(r["pos"] for r in own), max(r["pos"] for r in own)] if own else None,
            "cpu_own_max_s": max((r.get("cpu_own_s", 0) for r in own), default=0),
        },
    }
    return g


def file_group(files: list[str]) -> dict:
    rows = [r for r in lines(files) if "name" in r]
    own = [r for r in rows if "own_verdict" in r]
    e1 = [r for r in rows if "e1_verdict" in r]
    return {
        "files": [Path(f).name for f in files], "tasks": len(rows),
        "digest_equal": sum(bool(r.get("digest_equal")) for r in rows),
        "bytes_total": sum(r.get("bytes", 0) for r in rows),
        "source_checker": {"run": len(e1), "verdict": Counter(r["e1_verdict"] for r in e1),
                           "used_disjoint": sum(bool(r.get("e1_used_disjoint")) for r in e1),
                           "cpu_s": round(sum(r.get("cpu_e1_s", 0) for r in e1), 1),
                           "hleaves": sum(e1_counts(r.get("e1_line", "")).get("hleaves", 0) for r in e1),
                           "cuts": sum(e1_counts(r.get("e1_line", "")).get("cuts", 0) for r in e1)},
        "clean_room": {"run": len(own), "verdict": Counter(r["own_verdict"] for r in own),
                       "interpreters": Counter(r.get("own_interpreter") for r in own),
                       "cpu_s": round(sum(r.get("cpu_own_s", 0) for r in own), 1)},
        "rows": [{k: r.get(k) for k in ("name", "unowned", "bytes", "digest_equal", "e1_verdict", "cpu_e1_s",
                                        "own_verdict", "own_why", "own_interpreter", "cpu_own_s")}
                 | {"e1_counts": e1_counts(r.get("e1_line", "")), "own_info": r.get("own_info")} for r in rows],
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--b1", nargs="*", default=[])
    ap.add_argument("--b2", nargs="*", default=[])
    ap.add_argument("--files", nargs="*", default=[])
    args = ap.parse_args()
    res: dict = {}
    if args.b1:
        res["b1"] = replay_group(sorted(args.b1))
    if args.b2:
        res["b2"] = replay_group(sorted(args.b2))
    groups: dict[str, list[str]] = {}
    for item in args.files:
        name, f = item.split("=", 1)
        groups.setdefault(name, []).append(f)
    for name, fs in groups.items():
        res[name] = file_group(sorted(fs))
    Path(args.out).write_text(json.dumps(res, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    for k, v in res.items():
        short = {a: b for a, b in v.items() if a != "rows"}
        sys.stdout.write(k + " " + json.dumps(short, sort_keys=True)[:1500] + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
