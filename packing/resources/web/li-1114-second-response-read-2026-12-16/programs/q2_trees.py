"""Q2, trees: which certificates do the 445 tree-fact modules read, and where did the run get them?

Usage: python -I q2_trees.py <git-dir> <head-sha> <data-dir>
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


fr = list(csv.reader(io.StringIO(blob("lean_facts/records/trees_L5/fact_records.tsv")), delimiter="\t"))[1:]
need: dict[str, set[str]] = collections.defaultdict(set)  # file name -> digests
PAIR = re.compile(r"=([^;:=]+\.cert):([0-9a-f]{64})")
for r in fr:
    for f, d in PAIR.findall(r[3]):
        need[f].add(d)
print("fact modules:", len(fr), collections.Counter(r[2] for r in fr))
print("certificate names the tree facts read:", len(need), "with one digest each:", sum(len(v) == 1 for v in need.values()),
      "distinct digests:", len({d for v in need.values() for d in v}))
with gzip.open(f"{DATA}/cluster/attempts.tsv.gz", "rt", encoding="utf-8") as fh:
    rows = list(csv.DictReader(fh, delimiter="\t", quoting=csv.QUOTE_NONE))
treg = {r["task"].split(":", 1)[1]: r["certificate_sha256"] for r in rows if r["kind"] == "treg" and r["status"] == "OK"}
sums = {}
for line in blob("records/h1_tree_certificates_SHA256SUMS.txt").splitlines():
    d, f = line.split()
    sums[f.split("/")[-1].lstrip("*")] = d
print("treg files:", len(treg), "h1 stored files:", len(sums), "distinct h1 digests:", len(set(sums.values())))
src = collections.Counter()
bad = []
h1_digests = set(sums.values())
for f, ds in need.items():
    d = next(iter(ds))
    if f in treg:
        src["regenerated in the run" if treg[f] == d else "regenerated, digest differs"] += 1
    elif f in sums:
        src["h1 stored file" if sums[f] == d else "h1 stored, digest differs"] += 1
    elif d in h1_digests:
        src["h1 name not stored, digest of a stored file"] += 1
    else:
        src["unaccounted"] += 1
        bad.append(f)
print("sources of the certificates the facts read:", dict(src), bad[:5])
print("treg files not read by a fact:", len(set(treg) - set(need)), "h1 stored files not read by a fact:", len(set(sums) - set(need)))
tt = list(csv.DictReader(io.StringIO(blob("recheck/trees_e1check2.csv"))))
by = collections.Counter()
for r in tt:
    name = r["chk"].replace(".chk", ".cert")
    by[(r["source"], "read by a fact" if name in need else "not read by a fact", "digest equal" if name in need and r["cert_sha256"] in need[name] else "-")] += 1
print("tree table rows:", dict(sorted(by.items())))
cls = collections.Counter()
for r in tt:
    name = r["chk"].replace(".chk", ".cert")
    if name not in need:
        cls[(r["source"], r["cls"], r["run"])] += 1
print("rows not read by a fact, by source, case and run:")
for k, v in sorted(cls.items()):
    print("  ", k, v)
tasks = list(csv.DictReader(io.StringIO(blob("recheck/exact_value_tree_tasks.csv"))))
print("exact_value_tree_tasks rows:", len(tasks), "columns:", list(tasks[0].keys()))
alld = {d for v in need.values() for d in v}
byd = collections.Counter()
for r in tt:
    byd[(r["source"], r["cls"] if r["cert_sha256"] not in alld else "*", "digest read by a fact" if r["cert_sha256"] in alld else "digest read by no fact")] += 1
print("by digest:")
for k, v in sorted(byd.items()):
    print("  ", k, v)
h1_unread = {f for f, d in sums.items() if d not in alld}
print("h1 stored files whose digest no fact reads:", len(h1_unread))
side = {r["cls"] for r in tt}
print("cases in the tree table:", len(side))
print("tree-table rows of the six cases where a row is read by no fact (source, read/unread):")
six = ["(10,12,13,19)", "(10,13,14,16)", "(10,13,16,19)", "(13,14,15,16)", "(7,14,15,16)", "(7,15,16,19)"]
for c in six:
    k = collections.Counter((r["source"], r["cert_sha256"] in alld) for r in tt if r["cls"] == c)
    print("  ", c, dict(sorted(k.items())))
st = list(csv.DictReader(io.StringIO(blob("data/cases_28107_5000_status.csv"))))
print("status table groups:", collections.Counter(r["group"] for r in st))
sidecls = {r["cls"] for r in st if r["group"] != "excluded"} if any(r["group"] != "excluded" for r in st) else set()
print("example status rows:", [dict(r) for r in st if r["cls"].replace(" ", "") in ("(10,12,13,19)", "(7,14,16,21)")][:2])
