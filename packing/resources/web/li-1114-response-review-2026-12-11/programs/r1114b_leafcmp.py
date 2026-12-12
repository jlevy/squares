"""Compare leaf-domain files written by different checkers for the same tree (response
review, issue 1114). Written by lane r1114b after the checker freeze; it decides nothing.

Usage:
  python -I r1114b_leafcmp.py --leaf-module DIR/r1114_leaf.py --out OUT.json
      NAME=FILE_A,FILE_B[,FILE_C...] ...

For each NAME the files are compared with the first: byte-equal, and equal as the list of
(leaf index, domains) that r1114_leaf.read_chk yields. A file that does not exist is
reported as missing. Prints LEAF_FILES_EQUAL only if every comparison is equal as parsed.
"""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import os
import sys
from pathlib import Path


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--leaf-module", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("pairs", nargs="+")
    args = ap.parse_args()
    spec = importlib.util.spec_from_file_location("r1114_leaf", args.leaf_module)
    assert spec is not None and spec.loader is not None
    leaf = importlib.util.module_from_spec(spec)
    sys.modules["r1114_leaf"] = leaf
    spec.loader.exec_module(leaf)
    rows = []
    ok = True
    for pair in args.pairs:
        name, files = pair.split("=", 1)
        paths = files.split(",")
        row: dict = {"name": name, "files": []}
        first_bytes = None
        first_parsed = None
        for i, p in enumerate(paths):
            ent: dict = {"file": os.path.basename(os.path.dirname(p)) + "/" + os.path.basename(p)}
            if not os.path.isfile(p):
                ent["missing"] = True
                ok = False
                row["files"].append(ent)
                continue
            data = Path(p).read_bytes()
            parsed = list(leaf.read_chk(p))
            ent["bytes"] = len(data)
            ent["sha256"] = hashlib.sha256(data).hexdigest()
            ent["leaves"] = len(parsed)
            if i == 0:
                first_bytes, first_parsed = data, parsed
            else:
                ent["byte_equal_to_first"] = data == first_bytes
                ent["parsed_equal_to_first"] = parsed == first_parsed
                ok = ok and ent["parsed_equal_to_first"]
            row["files"].append(ent)
        rows.append(row)
    verdict = "LEAF_FILES_EQUAL" if ok else "LEAF_FILES_DIFFER"
    Path(args.out).write_text(json.dumps({"verdict": verdict, "rows": rows}, indent=1) + "\n", encoding="utf-8")
    print(verdict, json.dumps([(r["name"], [(f.get("leaves"), f.get("byte_equal_to_first"), f.get("parsed_equal_to_first"), f.get("missing")) for f in r["files"]]) for r in rows]))
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
