"""Q2: count the recorded build of 12 to 14 December against the source's own tables.

Reads record files extracted with `git show`; runs nothing of the source.
Usage: python -I q2_build.py <git-dir> <head-sha> <data-dir>
"""
import collections
import csv
import gzip
import hashlib
import io
import json
import re
import subprocess
import sys

GIT_DIR, HEAD, DATA = sys.argv[1], sys.argv[2], sys.argv[3]
csv.field_size_limit(10**9)


def blob(path: str) -> bytes:
    p = subprocess.run(["git", "--git-dir", GIT_DIR, "show", f"{HEAD}:{path}"], capture_output=True, check=True)
    return p.stdout


def table(path: str, delim: str) -> list[list[str]]:
    return list(csv.reader(io.StringIO(blob(path).decode("utf-8")), delimiter=delim))


def gz(path: str) -> bytes:
    with gzip.open(f"{DATA}/{path}") as fh:
        return fh.read()


# ---- cluster attempts
raw = gz("cluster/attempts.tsv.gz").decode("utf-8")
rows = list(csv.DictReader(io.StringIO(raw), delimiter="\t", quoting=csv.QUOTE_NONE))
print("attempt lines:", len(rows))
by_kind = collections.Counter(r["kind"] for r in rows)
print("by kind:", dict(sorted(by_kind.items())))
print("status by kind:", dict(sorted(collections.Counter((r["kind"], r["status"]) for r in rows).items())))
per_task = collections.defaultdict(list)
for r in rows:
    per_task[r["task"]].append(r)
multi = {t: [(a["attempt"], a["status"], a["start_utc"], a["end_utc"]) for a in v] for t, v in per_task.items() if len(v) > 1}
print("tasks:", len(per_task), "with more than one attempt:", multi)
print("hosts:", collections.Counter(r["host"] for r in rows))
print("first start:", min(r["start_utc"] for r in rows), "last end:", max(r["end_utc"] for r in rows))
print("cpu hours all attempts:", round(sum(float(r["cpu_s"] or 0) for r in rows) / 3600, 2))
for r in rows:
    if r["kind"] in ("idxall", "lake", "h1", "tstage") or r["status"] != "OK":
        print("  ", {k: r[k] for k in ("task", "kind", "attempt", "status", "start_utc", "end_utc", "lean_exit", "lean_output_bytes", "lean_command")})
last = {t: v[-1] for t, v in per_task.items()}
for t, v in per_task.items():
    assert [int(a["attempt"]) for a in v] == sorted(int(a["attempt"]) for a in v), t

# ---- exclusion facts against the fact table and the certificate table
fm = table("lean_facts/records/exclusion_L3/facts_master.tsv", "\t")
fm_last: dict[str, list[str]] = {}
for r in fm:
    fm_last[r[0]] = r
lc = table("data/lean_certificates_28107_5000.csv", ",")
lc_h, lc_b = lc[0], lc[1:]
i_cert, i_ole = lc_h.index("lean_certificate_sha256"), lc_h.index("lean_olean_sha256")
lc_by = {"C_" + "_".join(r[:4]): r for r in lc_b}
status = table("data/cases_28107_5000_status.csv", ",")
print("status header:", status[0])
exc = {t[4:]: r for t, r in last.items() if r["kind"] == "exc"}
print("exclusion tasks:", len(exc), "fact table cases:", len(fm_last), "certificate table rows:", len(lc_by))
print("  same case set as fact table:", set(exc) == set(fm_last), "as certificate table:", set(exc) == set(lc_by))
print("  lean exit 0 and no output:", sum(r["lean_exit"] == "0" and r["lean_output_bytes"] in ("0", "") for r in exc.values()))
print("  certificate digest = fact table col 2:", sum(r["certificate_sha256"] == fm_last[c][1] for c, r in exc.items()))
print("  certificate digest = certificate table:", sum(r["certificate_sha256"] == lc_by[c][i_cert] for c, r in exc.items()))
print("  olean digest = fact table col 3:", sum(r["olean_sha256"] == fm_last[c][2] for c, r in exc.items()))
print("  olean digest = certificate table:", sum(r["olean_sha256"] == lc_by[c][i_ole] for c, r in exc.items()))
print("  record's own flags olean/cert:", collections.Counter((r["olean_equal_to_record"], r["certificate_equal_to_record"]) for r in exc.values()))

# ---- tree facts
tf = table("lean_facts/records/trees_L5/tree_facts.tsv", "\t")[1:]
tf_by = {r[1]: r[2] for r in tf}
tmod = {r["task"].split(":", 1)[1]: r for r in last.values() if r["kind"] in ("tmod", "tcls")}
names = collections.Counter(r["kind"] for r in tmod.values())
print("tree modules in run:", dict(names), "in tree_facts.tsv:", len(tf_by),
      collections.Counter(m.split(".")[0] for m in tf_by))


def modname(task: str, kind: str) -> str:
    return ("TreeClass." if kind == "tcls" else "TreeFacts.") + task


run_tree = {modname(t, r["kind"]): r for t, r in tmod.items()}
print("  same module set:", set(run_tree) == set(tf_by), "only in run:", sorted(set(run_tree) - set(tf_by))[:5], "only in table:", sorted(set(tf_by) - set(run_tree))[:5])
diff = [m for m, r in run_tree.items() if m in tf_by and r["olean_sha256"] != tf_by[m]]
print("  olean equal:", sum(r["olean_sha256"] == tf_by.get(m) for m, r in run_tree.items()), "different:", diff)
print("  lean exit 0 and no output:", sum(r["lean_exit"] == "0" and r["lean_output_bytes"] in ("0", "") for r in run_tree.values()))

# ---- regenerated trees of f1 and f2 against the tree table
tt = table("recheck/trees_e1check2.csv", ",")
th, tb = tt[0], tt[1:]
i_src, i_sha, i_chk = th.index("source"), th.index("cert_sha256"), th.index("chk")
print("tree table rows by source:", collections.Counter(r[i_src] for r in tb))
tab_sha = {s: {r[i_sha] for r in tb if r[i_src] == s} for s in ("f1", "f2", "h1")}
print("  distinct digests by source:", {s: len(v) for s, v in tab_sha.items()})
treg = [r for r in last.values() if r["kind"] == "treg"]
reg_sha = {r["certificate_sha256"] for r in treg}
print("treg tasks:", len(treg), "distinct digests:", len(reg_sha), "example task:", treg[0]["task"])
print("  in f1:", len(reg_sha & tab_sha["f1"]), "in f2:", len(reg_sha & tab_sha["f2"]), "in h1:", len(reg_sha & tab_sha["h1"]),
      "in none:", len(reg_sha - tab_sha["f1"] - tab_sha["f2"] - tab_sha["h1"]))
print("  f1 digests not regenerated:", len(tab_sha["f1"] - reg_sha), "f2 digests not regenerated:", len(tab_sha["f2"] - reg_sha))
print("  record's own flag:", collections.Counter(r["certificate_equal_to_record"] for r in treg))

# ---- index pieces
idx = {r["task"]: r for r in last.values() if r["kind"] == "idx"}
print("index pieces:", len(idx), "exit 0 no output:", sum(r["lean_exit"] == "0" and r["lean_output_bytes"] in ("0", "") for r in idx.values()))

# ---- PC inputs against the node's digests
inp = list(csv.DictReader(io.StringIO(gz("pc/inputs.tsv.gz").decode("utf-8")), delimiter="\t"))
print("pc inputs:", len(inp), collections.Counter(r["module"].split(".")[0] for r in inp), collections.Counter(r["how"] for r in inp))
node: dict[str, str] = {}
for c, r in exc.items():
    node["Classes_master." + c] = r["olean_sha256"]
for m, r in run_tree.items():
    node[m] = r["olean_sha256"]
for t, r in idx.items():
    node["L0Index." + t.split(":", 1)[1]] = r["olean_sha256"]
inp_by = {r["module"]: r for r in inp}
print("  same module set as node:", set(inp_by) == set(node), sorted(set(inp_by) ^ set(node))[:6])
print("  digest = node's:", sum(inp_by[m]["sha256"] == node.get(m) for m in inp_by))
print("  not 'equal to the run':", [(r["module"], r["how"]) for r in inp if r["how"] != "equal to the run"])

# ---- final logs
new = gz("pc/final_s26.log.gz")
with gzip.open(f"{DATA}/final_s26_nov.log.gz") as fh:
    old = fh.read()
print("new log sha256:", hashlib.sha256(new).hexdigest(), "bytes:", len(new), "CR bytes:", new.count(b"\r"))
print("old log sha256:", hashlib.sha256(old).hexdigest(), "bytes:", len(old), "CR bytes:", old.count(b"\r"))
nl, ol = new.decode("utf-8").splitlines(), old.decode("utf-8").splitlines()
print("lines new/old:", len(nl), len(ol))
print("new line 1:", nl[0][:120]); print("new line 2:", nl[1][:120]); print("new last:", nl[-1][:160]); print("old last two:", ol[-2][:160], "|", ol[-1][:160])
print("first 14,119 lines equal:", nl == ol[: len(nl)])
text = "\n".join(nl)
ax = re.findall(r"[A-Za-z_][\w.']*", text.split("depends on axioms:", 1)[1].rsplit("]", 1)[0])
print("axioms:", len(ax), "distinct:", len(set(ax)))
fam = collections.Counter(a.split(".")[0] if "native_decide" in a else "standard:" + a for a in ax)
print("families:", {k: v for k, v in fam.items()})
print("sorry in log:", "sorry" in text.lower(), "error:", "error" in text.lower(), "warning:", "warning" in text.lower())
ax_cases = {a.split(".")[1] for a in ax if a.startswith("Classes_master.")}
print("Classes_master axiom cases = exclusion tasks:", ax_cases == set(exc))
ax_mods = {".".join(a.split(".")[:2]) for a in ax if "native_decide" in a}
print("native_decide axiom modules:", len(ax_mods), "all among pc inputs:", ax_mods <= set(inp_by))
st_h, st_b = status[0], status[1:]
print("status rows:", len(st_b), collections.Counter(r[st_h.index("status")] if "status" in st_h else "?" for r in st_b).most_common(6))
tree_cases = {a.split(".")[1] for a in ax if a.startswith("TreeClass.")}
print("TreeClass axiom cases:", len(tree_cases))
print(json.dumps({"attempts": len(rows)}))
