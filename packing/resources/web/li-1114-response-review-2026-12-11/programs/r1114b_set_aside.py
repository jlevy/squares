"""Amendment 3 of the response review (issue 1114): set aside the result lines that the
shared work folder spoiled. Written by lane r1114b after the fault; it decides nothing.

Usage:
  python -I r1114b_set_aside.py --results R.jsonl [...] --positions 5877,6270,... --window START,END
      --kept KEPT.jsonl --aside ASIDE.jsonl

Every line of the result files, in the order of the sorted file names, goes to KEPT,
except the case lines at the listed positions of the order, which go to ASIDE. The
program refuses (exit 1, nothing written) unless every line it sets aside has a
certificate digest that differs from the table's and was refused by e1check, lies in a
run that had started before END, and unless no line it keeps has a differing digest or
a verdict other than ACCEPT. So it cannot set aside a refusal of a certificate of record.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--results", nargs="+", required=True)
    for a in ("--positions", "--window", "--kept", "--aside"):
        ap.add_argument(a, required=True)
    args = ap.parse_args()
    positions = {int(x) for x in args.positions.split(",")}
    start, end = args.window.split(",")
    kept, aside, problems = [], [], []
    for f in sorted(args.results):
        run_start = None
        for ln in Path(f).read_text(encoding="utf-8").splitlines():
            if not ln.strip():
                continue
            r = json.loads(ln)
            if "start" in r:
                run_start = r["start"]
            if "pos" in r and r["pos"] in positions:
                if r.get("digest_equal") is not False or r.get("e1check_verdict") != "REJECT":
                    problems.append(f"position {r['pos']} is not a refused certificate of another digest")
                if run_start is None or not run_start < end:
                    problems.append(f"position {r['pos']} is in a run that started after the window")
                aside.append(json.dumps(dict(r, result_file=Path(f).name, run_started=run_start)))
            else:
                if "pos" in r and (r.get("digest_equal") is not True or r.get("e1check_verdict") != "ACCEPT"):
                    problems.append(f"kept position {r['pos']}: digest_equal={r.get('digest_equal')}, "
                                    f"e1check={r.get('e1check_verdict')}")
                kept.append(ln)
    if len(aside) != len(positions):
        problems.append(f"{len(aside)} lines found for {len(positions)} positions")
    if problems:
        sys.stdout.write("REFUSED " + json.dumps(problems) + "\n")
        return 1
    Path(args.kept).write_text("\n".join(kept) + "\n", encoding="utf-8")
    Path(args.aside).write_text(
        json.dumps({"note": "lines set aside under plan-amendment-3.md", "window": [start, end]}) + "\n"
        + "\n".join(aside) + "\n", encoding="utf-8")
    sys.stdout.write(f"SET_ASIDE {len(aside)} lines; kept {len(kept)} lines\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
