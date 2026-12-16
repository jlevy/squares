"""Q1: at which commits of the source do the receipt's seven source digests hold?

Reads the bare clone with `git show` only; runs nothing of the source.
Usage: python -I q1_sources.py <git-dir> <head-sha>
"""
import csv
import hashlib
import io
import json
import subprocess
import sys

GIT_DIR, HEAD = sys.argv[1], sys.argv[2]


def git(*args: str) -> subprocess.CompletedProcess[bytes]:
    return subprocess.run(["git", "--git-dir", GIT_DIR, *args], capture_output=True, check=False)


def blob(commit: str, path: str) -> bytes | None:
    p = git("show", f"{commit}:{path}")
    return p.stdout if p.returncode == 0 else None


def sha(data: bytes | None) -> str:
    return "absent" if data is None else hashlib.sha256(data).hexdigest()


receipt = json.loads(blob(HEAD, "lean/verification/build-receipt.json") or b"{}")
src = [(f, d) for f, d in receipt["source_sha256"].items() if f != "note"]
print("receipt names commit:", any(k in receipt for k in ("commit", "source_commit", "git_commit")))
print("files:", len(src))
commits = git("rev-list", "--reverse", "--first-parent", HEAD).stdout.decode().split()
allc = git("rev-list", "--reverse", HEAD).stdout.decode().split()
print("commits first-parent:", len(commits), "all:", len(allc))
first_all = None
rows = []
for c in allc:
    marks = "".join("1" if sha(blob(c, f)) == d else "0" for f, d in src)
    rows.append((c, marks))
    if marks == "1" * len(src) and first_all is None:
        first_all = c
for c, marks in rows:
    print(c[:8], marks)
idx = [c for c, _ in rows].index(first_all) if first_all else -1
print("first commit where all hold:", first_all)
print("all later commits hold:", all(m == "1" * len(src) for _, m in rows[idx:]))
print("no earlier commit holds:", all(m != "1" * len(src) for _, m in rows[:idx]))

# check 2: lean/ between first_all and 249c2d99 and HEAD
for a, b in ((first_all, "249c2d997b7611b0a71c18b5749911c8e713a864"), (first_all, HEAD)):
    ns = git("diff", "--name-status", a, b, "--", "lean/").stdout.decode().strip().splitlines()
    print(f"lean/ {a[:8]}..{b[:8]}:", ns)

# check 3: frozen_sources of the tree facts
tsv = (blob(HEAD, "lean_facts/records/trees_L5/fact_records.tsv") or b"").decode("utf-8")
rd = list(csv.reader(io.StringIO(tsv), delimiter="\t"))
header, body = rd[0], rd[1:]
col = next(i for i, h in enumerate(header) if h.startswith("frozen_sources"))
strings = {r[col] for r in body}
rec: dict[str, set[str]] = {}
for s in strings:
    for kv in s.split(","):
        f, d = kv.rsplit(":", 1)
        rec.setdefault(f, set()).add(d)
print("tree-fact modules:", len(body), "distinct strings:", len(strings), "files:", len(rec),
      "files with one digest:", sum(len(v) == 1 for v in rec.values()))
ex = {"SqClass.lean": "f348b6ea31991d49", "SqCli.lean": "10c9d18d24b9c2aa",
      "SqCheck/Core.lean": "f20cd9a6d8057453", "SqCheck/Ref.lean": "bebf409bca1a47a9",
      "SqCheck/Fast.lean": "ba6127ad629b2e6a", "SqCheck/Boards.lean": "d2397b9f9acb8d93"}
for name, table in (("tree", {f: next(iter(v)) for f, v in rec.items()}), ("excl", ex)):
    bad = 0
    for f, d in sorted(table.items()):
        res = [sha(blob(c, "lean/" + f))[:16] == d for c in (first_all, "249c2d997b7611b0a71c18b5749911c8e713a864", HEAD)]
        prev = sha(blob(first_all + "~1", "lean/" + f))[:16] == d
        if not all(res):
            bad += 1
        print(name, f, d, res, "parent:", prev)
    print(name, "files:", len(table), "mismatches:", bad)

# since which commit do the 19 checker sources (17 of the tree facts, SqClass and SqCli) hold?
chk = {f: next(iter(v)) for f, v in rec.items()} | ex
marks = []
for c in allc:
    ok = sum(sha(blob(c, "lean/" + f))[:16] == d for f, d in chk.items())
    marks.append((c, ok))
print("checker sources:", len(chk))
for c, ok in marks:
    print(c[:8], ok)
first_chk = next(c for c, ok in marks if ok == len(chk))
print("first commit where all checker sources hold:", first_chk,
      "and at every later commit:", all(ok == len(chk) for c, ok in marks[[m[0] for m in marks].index(first_chk):]))
