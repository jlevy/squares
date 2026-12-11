"""The order of the cases of one board (issue 1114, response review), seed fixed in the plan.

Written by review lane r1114b before any program of the source was opened by this lane;
standard library only.

Usage:
  python -I r1114b_order.py --table data/cases_<board>.csv --side 1113/200 --out ORDER.json

The rows of the case table are ordered by the SHA-256 of the ASCII string
  r1114b|<side>|u1,u2,u3,u4
ascending. Every run that takes part of the board takes a prefix of this order, so what is
done when a run stops is a uniform random sample without replacement.

With --digests FILE (one recorded certificate digest per line, anything after the first
blank ignored) it orders those digests by the SHA-256 of `r1114b|<digest>` instead; that
is the order of the tree files and of the 92 certificates of finding F4.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import sys


def case_key(side: str, unowned: str) -> str:
    return hashlib.sha256(f"r1114b|{side}|{unowned}".encode("ascii")).hexdigest()


def digest_key(digest: str) -> str:
    return hashlib.sha256(f"r1114b|{digest}".encode("ascii")).hexdigest()


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--table")
    ap.add_argument("--side")
    ap.add_argument("--digests")
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    if args.digests:
        with open(args.digests, encoding="ascii") as fh:
            ds = [ln.split()[0] for ln in fh if ln.strip()]
        rows = sorted(({"key": digest_key(d), "sha256": d} for d in ds), key=lambda r: r["key"])
        out = {"kind": "digests", "rows": rows}
    else:
        if not (args.table and args.side):
            sys.stderr.write("--table and --side, or --digests\n")
            return 2
        with open(args.table, newline="", encoding="utf-8") as fh:
            table = list(csv.DictReader(fh))
        rows = []
        for r in table:
            u = ",".join(r[c] for c in ("u1", "u2", "u3", "u4"))
            rows.append(
                {"key": case_key(args.side, u), "unowned": u, "sha256": r["certificate_sha256"]}
            )
        rows.sort(key=lambda r: r["key"])
        out = {"kind": "cases", "side": args.side, "rows": rows}
    with open(args.out, "w", encoding="utf-8") as fh:
        json.dump(out, fh, indent=0)
        fh.write("\n")
    sys.stdout.write(f"{len(rows)} rows ordered\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
