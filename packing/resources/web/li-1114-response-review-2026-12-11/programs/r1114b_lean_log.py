"""Counts from the retained Lean build log (finding F3; issue 1114, response review).

Written by review lane r1114b after the checker freeze. It reads the source's retained
log lean/verification/final_s26.log.gz and its tables; it runs no Lean and checks no
proof. It answers: what the log's `#print axioms s26` lists, and whether those names
account for every excluded case and every side case of the status table.

Usage: python -I r1114b_lean_log.py --src SRC --out OUT.json
"""

from __future__ import annotations

import argparse
import csv
import gzip
import hashlib
import json
import os
import re
import sys


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    src = args.src
    v = os.path.join(src, "lean/verification")
    with open(os.path.join(v, "final_s26.log.gz"), "rb") as fh:
        gz = fh.read()
    raw = gzip.decompress(gz)
    lines = raw.decode("utf-8").split("\n")
    if lines and lines[-1] == "":
        lines.pop()
    with open(os.path.join(v, "build-receipt.json"), encoding="utf-8") as fh:
        receipt = json.load(fh)
    start = next(i for i, ln in enumerate(lines) if ln.startswith("'s26' depends on axioms: ["))
    end = next(i for i in range(start, len(lines)) if lines[i].rstrip().endswith("]"))
    text = " ".join(lines[start:end + 1])
    names = [t.strip() for t in text[text.index("[") + 1:text.rindex("]")].split(",")]
    std = [n for n in names if n in ("propext", "Classical.choice", "Quot.sound")]
    ex = [n for n in names if n.startswith("Classes_master.")]
    tc = [n for n in names if n.startswith("TreeClass.")]
    tf = [n for n in names if n.startswith("TreeFacts.")]
    other = [n for n in names if n not in std and n not in ex and n not in tc and n not in tf]

    def case(n: str) -> str:
        m = re.match(r"[A-Za-z_]+\.C_(\d+)_(\d+)_(\d+)_(\d+)", n)
        return ",".join(m.groups()) if m else "?"

    with open(os.path.join(src, "data/cases_28107_5000_status.csv"), newline="", encoding="utf-8") as fh:
        status = list(csv.DictReader(fh))
    excluded = {",".join(r["cls"].split()) for r in status if r["group"] == "excluded"}
    side = {",".join(r["cls"].split()) for r in status if r["group"] == "trees"}
    ex_cases = [case(n) for n in ex]
    tc_cases = [case(n) for n in tc]
    tf_cases = {case(n) for n in tf}
    with gzip.open(os.path.join(v, "l0axioms.out.gz"), "rt", encoding="utf-8") as fh:
        l0 = fh.read()
    l0names = [t.strip() for t in l0[l0.index("[") + 1:l0.rindex("]")].split(",")]
    l0ex = {case(n.replace("SqCheck.", "")) for n in l0names if "Classes_master." in n}
    rs = receipt.get("source_sha256", {})
    src_ok = {}
    for rel, d in rs.items():
        p = os.path.join(src, rel)
        if rel != "note" and os.path.exists(p):
            with open(p, "rb") as fh:
                src_ok[rel] = hashlib.sha256(fh.read()).hexdigest() == d
    with open(os.path.join(src, "lean/lean-toolchain"), encoding="utf-8") as fh:
        toolchain = fh.read().strip()
    with open(os.path.join(src, "lean/lake-manifest.json"), encoding="utf-8") as fh:
        man = json.load(fh)
    mathlib = [p.get("rev") for p in man.get("packages", []) if p.get("name") == "mathlib"]
    recs = receipt.get("compiled_fact_digests", {}).get("records_sha256", {})
    recs_ok = {}
    for rel, d in recs.items():
        with open(os.path.join(src, rel), "rb") as fh:
            recs_ok[rel] = hashlib.sha256(fh.read()).hexdigest() == d
    out = {
        "log_sha256_gzip": hashlib.sha256(gz).hexdigest(),
        "log_sha256_raw": hashlib.sha256(raw).hexdigest(),
        "log_sha256_raw_equals_receipt": hashlib.sha256(raw).hexdigest() == receipt["final_log"]["sha256_raw"],
        "log_lines": len(lines), "log_bytes_raw": len(raw),
        "first_two_lines": lines[:2], "last_two_lines": lines[-2:],
        "axioms_listed": len(names), "axioms_distinct": len(set(names)),
        "standard": std, "exclusion_fact_axioms": len(ex), "tree_case_axioms": len(tc),
        "tree_group_axioms": len(tf), "native_decide_axioms": len(ex) + len(tc) + len(tf),
        "other_axioms": other, "sorryAx": sum("sorry" in n for n in names),
        "all_non_standard_names_end_in_native_decide": all(
            ".native_decide.ax_" in n for n in names if n not in std),
        "exclusion_axiom_cases_distinct": len(set(ex_cases)),
        "exclusion_axiom_cases_equal_excluded_cases_of_status_table": set(ex_cases) == excluded,
        "tree_case_axiom_cases_equal_side_cases_of_status_table": set(tc_cases) == side,
        "tree_group_axiom_cases_subset_of_side_cases": tf_cases <= side,
        "side_cases_with_a_tree_group_axiom": len(tf_cases),
        "side_cases_without_a_tree_group_axiom": sorted(side - tf_cases),
        "index_axioms_exclusion_cases_equal_excluded_cases": l0ex == excluded,
        "index_axioms_listed": len(l0names),
        "receipt_status": receipt.get("status"), "receipt_build_kind": receipt.get("build_kind"),
        "receipt_source_digests_equal_head": src_ok,
        "receipt_record_table_digests_equal_head": recs_ok,
        "lean_toolchain_file": toolchain, "mathlib_rev_in_manifest": mathlib,
        "receipt_mathlib_rev": receipt["toolchain"]["mathlib"]["rev"],
        "receipt_names_commit_of_source": any("commit" in k for k in receipt),
        "receipt_keys": sorted(receipt),
    }
    with open(args.out, "w", encoding="utf-8") as fh:
        json.dump(out, fh, indent=1)
        fh.write("\n")
    sys.stdout.write(json.dumps(out, indent=1) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
