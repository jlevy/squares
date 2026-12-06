"""Summary of the sample replay (issue 1114): counts only, written by review lane r1114
after the checker freeze. Reads the JSON lines of r1114_sample.py.

Usage: python -I r1114_sample_summary.py OUT.json RESULTS.jsonl ...
"""
import json
import re
import sys


def main():
    out = {}
    for path in sys.argv[2:]:
        head = None
        for ln in open(path, encoding="utf-8"):
            r = json.loads(ln)
            if "start" in r:
                head = r
                continue
            if "unowned" not in r:
                continue
            key = f"{head['board']} stratum {r['stratum']}"
            t = out.setdefault(key, {"cases": 0, "regenerated": 0, "digest_equal": 0, "own_accept": 0,
                                     "own_reject": 0, "own_undecided": 0, "e1check_accept": 0, "e1check_reject": 0,
                                     "both_accept": 0, "counts_equal": 0, "counts_compared": 0,
                                     "own_used_disjoint": 0, "with_splits": 0, "bytes": 0, "own_cpu_s": 0.0,
                                     "e1check_s": 0.0, "engine_s": 0.0, "streams": {}, "not_regenerated": [],
                                     "undecided": [], "disagreements": []})
            t["cases"] += 1
            t["streams"][r.get("stream", "?")] = t["streams"].get(r.get("stream", "?"), 0) + 1
            t["engine_s"] += r.get("engine_s", 0) or 0
            if "sha256" not in r:
                t["not_regenerated"].append([r["unowned"], r.get("engine_result")])
                continue
            t["regenerated"] += 1
            t["bytes"] += r["bytes"]
            t["digest_equal"] += bool(r["digest_equal"])
            ov, ev = r.get("own_verdict"), r.get("e1check_verdict")
            t["own_accept"] += ov == "ACCEPT"
            t["own_reject"] += ov == "REJECT"
            if ov not in ("ACCEPT", "REJECT"):
                t["own_undecided"] += 1
                t["undecided"].append([r["unowned"], ov, r["bytes"]])
            t["e1check_accept"] += ev == "ACCEPT"
            t["e1check_reject"] += ev == "REJECT"
            t["own_cpu_s"] += r.get("own_s", 0) or 0
            t["e1check_s"] += r.get("e1check_s", 0) or 0
            if ov == "ACCEPT" and ev == "ACCEPT":
                t["both_accept"] += 1
            if ov in ("ACCEPT", "REJECT") and ev in ("ACCEPT", "REJECT") and ov != ev:
                t["disagreements"].append([r["unowned"], ov, ev])
            if ov == "ACCEPT":
                t["own_used_disjoint"] += bool(r.get("own_used_disjoint"))
                c = r.get("own_counts") or {}
                t["with_splits"] += (c.get("splits") or 0) > 0
                if ev == "ACCEPT":
                    m = dict(re.findall(r"(r0|r1|r2|r4|splits|leaves)=(\d+)", r.get("e1check_line", "")))
                    t["counts_compared"] += 1
                    same = all(int(m.get(a, -1)) == c.get(b) for a, b in
                               (("r0", "cut0"), ("r1", "cut1"), ("r2", "cut2"), ("r4", "cut4"),
                                ("splits", "splits"), ("leaves", "leaves")))
                    t["counts_equal"] += same
    for t in out.values():
        for k in ("own_cpu_s", "e1check_s", "engine_s"):
            t[k] = round(t[k], 1)
    with open(sys.argv[1], "w", encoding="utf-8") as fh:
        json.dump(out, fh, indent=1, sort_keys=True)
        fh.write("\n")
    for k, t in sorted(out.items()):
        sys.stdout.write(f"{k}: cases={t['cases']} regenerated={t['regenerated']} digest_equal={t['digest_equal']} "
                         f"own_accept={t['own_accept']} own_reject={t['own_reject']} own_undecided={t['own_undecided']} "
                         f"e1check_accept={t['e1check_accept']} counts_equal={t['counts_equal']}/{t['counts_compared']} "
                         f"disagreements={len(t['disagreements'])}\n")


main()
