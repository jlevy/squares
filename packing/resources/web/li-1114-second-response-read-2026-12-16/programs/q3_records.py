"""Q3: count the source's record of 13 regenerated h1 trees against its digest list and tables.

Usage: python -I q3_records.py <git-dir> <head-sha> <data-dir>
"""
import collections
import csv
import gzip
import io
import re
import subprocess
import sys

GIT_DIR, HEAD, DATA = sys.argv[1], sys.argv[2], sys.argv[3]
csv.field_size_limit(10**9)


def blob(path: str) -> str:
    p = subprocess.run(["git", "--git-dir", GIT_DIR, "show", f"{HEAD}:{path}"], capture_output=True, check=True)
    return p.stdout.decode("utf-8")


listed = {}
for ln in blob("records/h1_tree_certificates_SHA256SUMS.txt").splitlines():
    d, f = ln.split()
    listed[f.lstrip("*")] = d
res = list(csv.DictReader(io.StringIO(blob("records/h1_regeneration_2026-12-11/results.tsv")), delimiter="\t"))
main = [r for r in res if "CONTROL" not in r["script"]]
ctrl = [r for r in res if "CONTROL" in r["script"]]
print("result rows:", len(res), "main:", len(main), "controls:", len(ctrl))
print("distinct files:", len({r["stored_file"] for r in main}))
print("stored digest in the list:", sum(listed.get(r["stored_file"]) == r["stored_sha256_listed"] for r in main))
print("regenerated digest = listed:", sum(r["regen_sha256_lf"] == listed.get(r["stored_file"]) for r in main))
print("bytes identical flag:", collections.Counter(r["bytes_identical"] for r in main))
print("e1check2 ACCEPT:", sum(r["e1check2_verdict"].startswith("ACCEPT") for r in main),
      "checker_f1 ACCEPT:", sum(r["checker_f1_verdict"].startswith("ACCEPT") for r in main),
      "verdict:", collections.Counter(r["verdict"] for r in main))
print("cases:", sorted({r["case"] for r in main}), len({r["case"] for r in main}))
print("bytes:", sum(int(r["regen_bytes"]) for r in main), "containment leaves:", sum(int(r["cont"]) for r in main))
print("total cpu h:", round(sum(float(r["total_cpu_s"]) for r in main) / 3600, 2), "wall h:", round(sum(float(r["total_wall_s"]) for r in main) / 3600, 2))
print("started:", min(r["started"] for r in main), "to", max(r["started"] for r in main))
for r in ctrl:
    print("control:", r["stored_file"], r["digest_equal"], r["bytes_identical"], r["nodes"], r["first_diff_line"][:120])
opts = list(csv.DictReader(io.StringIO(blob("open_case/h1_options.csv"))))
print("options rows:", len(opts), "files = listed:", {r["file"] for r in opts} == set(listed), "digests = listed:", all(listed[r["file"]] == r["sha256"] for r in opts))
print("  by driver/engine:", collections.Counter((r["driver"], r["engine"]) for r in opts))
print("  regenerated yes:", sum(r["regenerated_2026_12_11"] == "yes" for r in opts), "= result files:", {r["file"] for r in opts if r["regenerated_2026_12_11"] == "yes"} == {r["stored_file"] for r in main})
print("  cases:", collections.Counter(r["case"] for r in opts))
src = collections.Counter(re.sub(r"h1/\S+|of \d{4}-\d\d-\d\d \d\d:\d\d:\d\d", "", r["options_source"]).strip() for r in opts)
print("  options sources:", dict(src))
# which of the 13 does a Lean fact read?
fr = list(csv.reader(io.StringIO(blob("lean_facts/records/trees_L5/fact_records.tsv")), delimiter="\t"))[1:]
read = set()
for r in fr:
    read |= {d for _, d in re.findall(r"=([^;:=]+\.cert):([0-9a-f]{64})", r[3])}
print("of the 13, digest read by a Lean fact:", sum(r["stored_sha256_listed"] in read for r in main))
print("of the 177, digest read by a Lean fact:", sum(d in read for d in listed.values()))
tt = list(csv.DictReader(io.StringIO(blob("recheck/trees_e1check2.csv"))))
side_h1 = {r["cert_sha256"] for r in tt if r["source"] == "h1"}
print("h1 digests in the tree table:", len(side_h1), "listed digests among them:", sum(d in side_h1 for d in listed.values()))
