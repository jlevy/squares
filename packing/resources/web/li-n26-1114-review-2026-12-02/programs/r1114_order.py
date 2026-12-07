"""C5: the sampling order of the production certificates (issue 1114), fixed in the plan.

Written by review lane r1114 before any program of the source was opened; standard
library only.

Usage:
  python -I r1114_order.py --table data/cases_<board>.csv --side SIDE --out ORDER.json

Within a board, the rows of its case table are ordered by the SHA-256 of the ASCII string
  r1114|<side>|u1,u2,u3,u4
(side as written in the plan: 28107/5000, 28/5, 279/50, 1113/200). Stratum S is the rows
whose `splits` column is a positive integer; stratum N is every other row (including the
rows whose `splits` column is empty). Worker 1 takes stratum N in this order; worker 2
takes stratum S in this order and, when S is exhausted, continues with N from the end of
the order.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import sys


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--table", required=True)
    ap.add_argument("--side", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    with open(args.table, newline="", encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    keyed = []
    for r in rows:
        u = ",".join(r[c] for c in ("u1", "u2", "u3", "u4"))
        key = hashlib.sha256(f"r1114|{args.side}|{u}".encode("ascii")).hexdigest()
        sp = r["splits"].strip()
        keyed.append({"key": key, "unowned": u, "sha256": r["certificate_sha256"],
                      "splits": sp, "level": r.get("level", ""),
                      "stratum": "S" if sp not in ("", "0") else "N"})
    keyed.sort(key=lambda d: d["key"])
    out = {"side": args.side, "rows": len(keyed),
           "N": [d for d in keyed if d["stratum"] == "N"],
           "S": [d for d in keyed if d["stratum"] == "S"]}
    with open(args.out, "w", encoding="utf-8") as fh:
        json.dump(out, fh, indent=0)
        fh.write("\n")
    sys.stdout.write(f"side {args.side}: {len(out['N'])} rows in stratum N, {len(out['S'])} in stratum S\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
