"""Control K5b: the comparison in r1368_replay.py must reject a tampered result line.

Takes real output lines from a replay receipt and feeds them back through `check_line`
unchanged (must be accepted), with one counter changed, with a wrong class mask, with the
status changed, and with the tree-balance broken in the line and in the reference alike
(so that only the balance identity can catch it).

Usage: python3 -I r1368_replay_control.py REPLAY.py PROOF_DIR CLASSES.json RECEIPT.jsonl OUT.json
"""

from __future__ import annotations

import json
import runpy
import sys
from pathlib import Path


def main() -> None:
    mod = runpy.run_path(sys.argv[1])
    proof = Path(sys.argv[2])
    classes = json.loads(Path(sys.argv[3]).read_text())
    mask = {c["index"]: int(c["mask"]) for c in classes["all"]}
    rows, keys, check = mod["rows"], mod["KEYS"], mod["check_line"]
    table = {**rows(proof / "schedule.csv"), **rows(proof / "extra.csv"), **rows(proof / "views-rank.csv")}
    ref = {**rows(proof / "reference.csv"), **rows(proof / "extra-reference.csv"),
           **rows(proof / "views-rank-reference.csv")}
    count = {"lines": 0, "accepted_unchanged": 0, "caught_counter": 0, "caught_mask": 0, "caught_status": 0,
             "caught_balance": 0}
    for text in Path(sys.argv[4]).read_text().splitlines():
        rec = json.loads(text)
        for i, line in zip(rec["classes"], rec["stdout"], strict=True):
            z = line.split()
            count["lines"] += 1
            count["accepted_unchanged"] += not check(z, table[i], ref[i], mask[i])
            m = list(z)
            m[keys.index("nodes")] = str(int(m[keys.index("nodes")]) + 1)
            count["caught_counter"] += bool(check(m, table[i], ref[i], mask[i]))
            count["caught_mask"] += bool(check(z, table[i], ref[i], mask[i] ^ 1))
            count["caught_status"] += bool(check(["INCOMPLETE", *z[1:]], table[i], ref[i], mask[i]))
            m = list(z)
            m[keys.index("sides")] = str(int(m[keys.index("sides")]) + 1)
            fake = dict(ref[i], sides=m[keys.index("sides")])
            count["caught_balance"] += bool(check(m, table[i], fake, mask[i]))
    n = count["lines"]
    count["pass"] = n > 0 and all(count[k] == n for k in count if k != "lines")
    Path(sys.argv[5]).write_text(json.dumps(count, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(count))


if __name__ == "__main__":
    main()
