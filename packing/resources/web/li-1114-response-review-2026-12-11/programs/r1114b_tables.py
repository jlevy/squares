"""Counts from the source's tables for findings F1, F4, F5, F6 and F7 (issue 1114, response review).

Written by review lane r1114b after the checker freeze, after reading the headers of the
tables it reads. It reads tables and digests; it checks no certificate. Standard library
only.

Usage:
  python -I r1114b_tables.py --src SRC --h1-list SHA256SUMS.txt [--h1-dir DIR] --out OUT.json

SRC is the source at 249c2d99 extracted with `git archive`. --h1-list is the digest list
of the release (compared here with the copy in SRC/records). --h1-dir, if given, is the
folder of the unpacked tree files, whose sizes are read (their digests are checked with
`sha256sum -c`, not here).
"""

from __future__ import annotations

import argparse
import collections
import csv
import hashlib
import json
import os
import sys
import zipfile
from fractions import Fraction as Fr


def rows(path: str, delimiter: str = ",") -> list[dict]:
    with open(path, newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh, delimiter=delimiter))


def cls_key(text: str) -> str:
    """'(5,8,11,17)' or '5 8 11 17' -> '5,8,11,17'."""
    return ",".join(text.replace("(", "").replace(")", "").replace(",", " ").split())


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", required=True)
    ap.add_argument("--h1-list", required=True)
    ap.add_argument("--h1-dir")
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    src = args.src
    out: dict = {}

    # ---- side cases and trees (F1, F6)
    status = rows(os.path.join(src, "data/cases_28107_5000_status.csv"))
    side = {cls_key(r["cls"]) for r in status if r["group"] == "trees"}
    excluded = {cls_key(r["cls"]) for r in status if r["group"] == "excluded"}
    trees = rows(os.path.join(src, "recheck/trees_e1check2.csv"))
    by_src = collections.defaultdict(lambda: {"trees": 0, "H_leaves": 0, "files": set(), "cases": set()})
    side_by_src = collections.defaultdict(lambda: {"trees": 0, "H_leaves": 0, "files": set(), "cases": set()})
    case_sources = collections.defaultdict(set)
    not_accept = 0
    for r in trees:
        k = cls_key(r["cls"])
        if r["e1check2"] != "ACCEPT":
            not_accept += 1
        for d in (by_src[r["source"]],) + ((side_by_src[r["source"]],) if k in side else ()):
            d["trees"] += 1
            d["H_leaves"] += int(r["H_leaves"])
            d["files"].add(r["cert_sha256"])
            d["cases"].add(k)
        if k in side:
            case_sources[k].add(r["source"])

    def flat(d: dict) -> dict:
        return {s: {"trees": v["trees"], "H_leaves": v["H_leaves"], "distinct_certificates": len(v["files"]),
                    "cases": len(v["cases"])} for s, v in sorted(d.items())}

    h1_side_digests = side_by_src["h1"]["files"]
    h1_other = by_src["h1"]["files"] - h1_side_digests
    h1_other_cases = sorted(by_src["h1"]["cases"] - side_by_src["h1"]["cases"])
    with open(args.h1_list, encoding="ascii") as fh:
        listed = [ln.split() for ln in fh if ln.strip()]
    listed_d = {d: n.lstrip("*") for d, n in listed}
    with open(os.path.join(src, "records/h1_tree_certificates_SHA256SUMS.txt"), "rb") as fh:
        repo_list = fh.read()
    with open(args.h1_list, "rb") as fh:
        rel_list = fh.read()
    tasks = rows(os.path.join(src, "recheck/exact_value_tree_tasks.csv"))
    task_h1 = {r["cert_sha256"]: r["stored_file"] for r in tasks if r["source"] == "h1"}
    name_mismatch = [d for d in listed_d if d in task_h1 and task_h1[d] and
                     os.path.basename(task_h1[d]) != listed_d[d]]
    sizes = None
    if args.h1_dir:
        sizes = sum(os.path.getsize(os.path.join(args.h1_dir, n)) for n in listed_d.values())
    out["F1"] = {
        "side_cases": len(side), "excluded_cases": len(excluded),
        "trees_table_rows": len(trees), "trees_not_ACCEPT_in_table": not_accept,
        "all_trees_by_source": flat(by_src), "side_case_trees_by_source": flat(side_by_src),
        "side_cases_resting_on_h1_alone": sorted(k for k, s in case_sources.items() if s == {"h1"}),
        "side_cases_with_h1_and_others": sorted(k for k, s in case_sources.items() if "h1" in s and len(s) > 1),
        "side_cases_without_any_tree": sorted(side - set(case_sources)),
        "h1_digests_of_side_cases": len(h1_side_digests),
        "release_list_lines": len(listed), "release_list_distinct_digests": len(listed_d),
        "release_list_equals_h1_digests_of_side_cases": set(listed_d) == h1_side_digests,
        "release_list_equals_repository_copy": repo_list == rel_list,
        "release_list_sha256": hashlib.sha256(rel_list).hexdigest(),
        "h1_digests_outside_side_cases": len(h1_other), "their_cases": h1_other_cases,
        "their_cases_are_excluded_cases": all(k in excluded for k in h1_other_cases),
        "stored_file_names_differ_from_list": len(name_mismatch),
        "task_table_h1_digests_equal_list": {d for d in task_h1 if d in h1_side_digests} == set(listed_d),
        "unpacked_bytes": sizes,
    }
    out["F6_counts"] = {
        "side_case_trees": sum(v["trees"] for v in side_by_src.values()),
        "side_case_H_leaves": sum(v["H_leaves"] for v in side_by_src.values()),
        "all_H_leaves": sum(v["H_leaves"] for v in by_src.values()),
        "H_leaves_outside_side_cases": sum(v["H_leaves"] for v in by_src.values())
        - sum(v["H_leaves"] for v in side_by_src.values()),
    }

    # ---- F6: the archive of f1's leaf domains against its digest table
    dig = {r["file"]: r for r in rows(os.path.join(src, "records/f1_leaf_domains_digests.csv"))}
    f1_chk = {r["chk"] for r in trees if r["source"] == "f1"}
    with zipfile.ZipFile(os.path.join(src, "records/f1_leaf_domains.zip")) as z:
        names = [n for n in z.namelist() if n.endswith(".chk")]
        bad = [n for n in names if os.path.basename(n) not in dig
               or hashlib.sha256(z.read(n)).hexdigest() != dig[os.path.basename(n)]["sha256_released_copy"]]
        base = {os.path.basename(n) for n in names}
    cert_of = {r["chk"]: r["cert_sha256"] for r in trees if r["source"] == "f1"}
    out["F6_archive"] = {
        "chk_files_in_archive": len(names), "rows_in_digest_table": len(dig),
        "files_whose_digest_differs_from_table": len(bad),
        "archive_names_equal_f1_trees_of_table": base == f1_chk,
        "f1_trees_in_table": len(f1_chk),
        "digest_table_certificate_equals_trees_table": sum(
            1 for f, r in dig.items() if cert_of.get(f) == r["certificate_sha256"]),
        "copies_not_identical_to_original": sorted(f for f, r in dig.items() if r["identical"] != "yes"),
        "archive_sha256": hashlib.sha256(open(os.path.join(src, "records/f1_leaf_domains.zip"), "rb").read()).hexdigest(),
    }

    # ---- F4: the certificate of every Lean fact
    cases = rows(os.path.join(src, "data/cases_28107_5000.csv"))
    case_d = {",".join(r[c] for c in ("u1", "u2", "u3", "u4")): r for r in cases}
    lean = rows(os.path.join(src, "data/lean_certificates_28107_5000.csv"))
    facts: dict[str, list[str]] = {}
    with open(os.path.join(src, "lean_facts/records/exclusion_L3/facts_master.tsv"), encoding="utf-8") as fh:
        nlines = 0
        for ln in fh:
            w = ln.rstrip("\n").split("\t")
            if len(w) >= 3 and w[0].startswith("C_"):
                nlines += 1
                facts[w[0][2:].replace("_", ",")] = w          # the last line of a case wins
    same = differ = 0
    table_digest_ok = fact_cert_ok = fact_olean_ok = flag_ok = 0
    src_of_differ = collections.Counter()
    differ_with_both_records = 0
    differ_list = []
    for r in lean:
        k = ",".join(r[c] for c in ("u1", "u2", "u3", "u4"))
        eq = r["case_table_certificate_sha256"] == r["lean_certificate_sha256"]
        same += eq
        differ += not eq
        flag_ok += (r["same_certificate"] == "yes") == eq
        table_digest_ok += k in case_d and case_d[k]["certificate_sha256"] == r["case_table_certificate_sha256"]
        f = facts.get(k)
        fact_cert_ok += f is not None and f[1] == r["lean_certificate_sha256"]
        fact_olean_ok += f is not None and f[2] == r["lean_olean_sha256"]
        if not eq:
            src_of_differ[r["lean_certificate_source"]] += 1
            differ_with_both_records += bool(r["e1check_on_lean_certificate"].strip()
                                             and r["e1check_on_case_table_certificate"].strip())
            differ_list.append({"unowned": k, "lean_certificate_sha256": r["lean_certificate_sha256"],
                                "case_table_certificate_sha256": r["case_table_certificate_sha256"],
                                "lean_certificate_source": r["lean_certificate_source"],
                                "e1check_on_lean_certificate": r["e1check_on_lean_certificate"],
                                "e1check_on_case_table_certificate": r["e1check_on_case_table_certificate"]})
    # the two e1check records that each of the differing rows names, looked up in the record archive
    zf = zipfile.ZipFile(os.path.join(src, "records/independent_checker_L0.zip"))
    cache: dict[str, list[dict]] = {}

    def record(ref: str, unowned: str) -> dict | None:
        """'ACCEPT, records/independent_checker_L0.zip:e1/out/x.jsonl idx=1808' -> its line for this case."""
        name, key = ref.split(".zip:", 1)[1].split()
        field, val = key.split("=")
        if name not in cache:
            with zf.open(name) as fh:
                cache[name] = [json.loads(ln) for ln in fh.read().decode("utf-8").splitlines() if ln.startswith("{")]
        hits = [x for x in cache[name] if x.get(field) == int(val) and ",".join(map(str, x.get("U", []))) == unowned]
        return hits[-1] if hits else None

    rec_found = rec_accept = rec_sha_ok = rec_with_digest = rec_digest_equal = 0
    for d in differ_list:
        for ref_key, dig_key in (("e1check_on_lean_certificate", "lean_certificate_sha256"),
                                 ("e1check_on_case_table_certificate", "case_table_certificate_sha256")):
            x = record(d[ref_key], d["unowned"])
            if x is None:
                continue
            rec_found += 1
            rec_accept += x.get("verdict") == "ACCEPT" and d[ref_key].startswith("ACCEPT")
            rec_sha_ok += x.get("sha_ok") is True
            if "sha256" in x:
                rec_with_digest += 1
                rec_digest_equal += x["sha256"] == d[dig_key]
    lean_keys = {",".join(r[c] for c in ("u1", "u2", "u3", "u4")) for r in lean}
    out["F4_named_records"] = {
        "records_named": 2 * len(differ_list), "found_for_the_case": rec_found, "verdict_ACCEPT": rec_accept,
        "sha_ok_true": rec_sha_ok, "records_that_carry_a_digest": rec_with_digest,
        "of_those_digest_equals_the_table": rec_digest_equal,
    }
    out["F4"] = {
        "rows": len(lean), "distinct_cases": len(lean_keys),
        "rows_equal_excluded_cases_of_status_table": lean_keys == excluded,
        "same_certificate": same, "different_certificate": differ,
        "flag_column_agrees": flag_ok,
        "case_table_digest_agrees_with_cases_csv": table_digest_ok,
        "facts_master_lines": nlines, "facts_master_cases": len(facts),
        "lean_certificate_equals_facts_master_last_line": fact_cert_ok,
        "olean_digest_equals_facts_master_last_line": fact_olean_ok,
        "sources_of_the_differing": dict(src_of_differ),
        "differing_rows_naming_two_e1check_records": differ_with_both_records,
        "differing": differ_list,
    }

    # ---- F5: splits in the case table
    pos = [int(r["splits"]) for r in cases if r["splits"].strip() not in ("", "0")]
    out["F5"] = {
        "case_table_rows": len(cases), "rows_with_positive_splits": len(pos), "sum_of_splits": sum(pos),
        "rows_with_empty_splits": sum(1 for r in cases if r["splits"].strip() == ""),
        "status_table_rows_with_positive_exclusion_splits": sum(
            1 for r in status if r["exclusion_splits"].strip() not in ("", "0")),
    }

    # ---- F7: the four board files against data/boards.json
    with open(os.path.join(src, "data/boards.json"), encoding="utf-8") as fh:
        boards = json.load(fh)
    files = {"1113_200": "n26rows_1113_200.txt", "279_50": "n26rows_279_50.txt", "28_5": "n26rows_28_5.txt",
             "28107_5000": "n26master_56214_10000.txt"}
    f7 = {}
    for key, fn in files.items():
        with open(os.path.join(src, "independent_check/cfg", fn), encoding="utf-8") as fh:
            lines = fh.read().split("\n")
        d, marks, i = {}, [], 0
        while i < len(lines):
            t = lines[i].split()
            i += 1
            if not t:
                continue
            if t[0] == "MARKS":
                for _ in range(int(t[1])):
                    x, y = lines[i].split()
                    marks.append((Fr(x), Fr(y)))
                    i += 1
            else:
                d[t[0]] = t[1]
        b = boards[key]
        f7[key] = {"marks": len(marks), "pairwise_distinct": len(set(marks)) == len(marks),
                   "equal_to_boards_json": (Fr(d["L"]) == Fr(b["side"]) and Fr(d["RHO"]) == Fr(b["rho"])
                                            and int(d["N"]) == b["n"]
                                            and marks == [(Fr(x), Fr(y)) for x, y in b["marks"]])}
    out["F7"] = f7

    with open(args.out, "w", encoding="utf-8") as fh:
        json.dump(out, fh, indent=1)
        fh.write("\n")
    brief = {k: v for k, v in out.items()}
    brief["F4"] = {k: v for k, v in out["F4"].items() if k != "differing"}
    sys.stdout.write(json.dumps(brief, indent=1) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
