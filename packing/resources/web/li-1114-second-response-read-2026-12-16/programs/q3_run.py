"""Q3: regenerate one h1 tree with the source's driver and engine, engine only, and compare the digest.

The driver (open_case/h1_tree.py) is run with --nocheck --keep, so it starts the engine and nothing else.
The certificate is the exact header followed by the engine's tree; this script writes the header itself
from the problem file and hashes header + tree, so the comparison does not use the driver's own digest.
Usage: python -I q3_run.py <extracted-source> <work-dir> <picks.jsonl> <index>
"""
import hashlib
import json
import os
import resource
import runpy
import shlex
import sys
import time

X, WORK, PICKS, IDX = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4])
pick = [json.loads(ln) for ln in open(PICKS, encoding="utf-8")][IDX]
tag = pick["file"][: -len(".cert")]
work = os.path.join(WORK, tag)
os.makedirs(work, exist_ok=True)
listed = {}
for ln in open(os.path.join(X, "records/h1_tree_certificates_SHA256SUMS.txt"), encoding="utf-8"):
    d, f = ln.split()
    listed[f.lstrip("*")] = d
assert listed[pick["file"]] == pick["sha256"], "options table and digest list disagree"

args = shlex.split(pick["arguments"])
assert args[1] == "OUT.jsonl"
args[1] = os.path.join(work, "out.jsonl")
argv = [os.path.join(X, "open_case/h1_tree.py"), *args, "--work", work, "--nocheck", "--keep"]
sys.path.insert(0, os.path.join(X, "endgame"))
os.chdir(os.path.join(X, "open_case"))
t0 = time.time()
sys.argv = argv
try:
    runpy.run_path(argv[0], run_name="__main__")
except SystemExit:
    pass
wall = time.time() - t0
ru = resource.getrusage(resource.RUSAGE_CHILDREN)
recs = [json.loads(ln) for ln in open(args[1], encoding="utf-8") if ln.strip()]
last = recs[-1]

spec = json.load(open(args[0], encoding="utf-8"))
restr = []
if "--rbins" in args:
    rb = args[args.index("--rbins") + 1]
    restr = [[int(v) for v in q.split()] for q in rb.split(";") if q.strip()]
head = ["L %s" % spec["L_exact"], "RHO %s" % spec["rho_exact"], "MARKS %d" % len(spec["marks_exact"])]
head += ["%s %s" % (x, y) for x, y in spec["marks_exact"]]
head.append("GRID %d" % len(spec["grid"]))
head += ["%d %d" % (p, q) for p, q in spec["grid"]]
T = spec["tiles"]
head.append("TILES %d %s" % (len(T), " ".join(map(str, T))))
head.append("ASSIGNED %d %s" % (len(T), " ".join(map(str, T))))
head += ["RBINS %d %d %d" % tuple(r) for r in restr]
head.append("PROOF")
h = hashlib.sha256(("\n".join(head) + "\n").encode())
size = len("\n".join(head)) + 1
tree = os.path.join(work, tag + ".tree")
have_tree = os.path.exists(tree)
if have_tree:
    with open(tree, "rb") as fh:
        for blk in iter(lambda: fh.read(1 << 20), b""):
            assert b"\r" not in blk
            h.update(blk)
            size += len(blk)
    os.remove(tree)
out = dict(file=pick["file"], case=pick["case"], listed_sha256=pick["sha256"], engine_result=last.get("engine_result"),
           nodes=last.get("nodes"), nodes_in_table=int(pick["nodes"]), exc=last.get("exc"), cont=last.get("cont"),
           tree_written=have_tree, regenerated_sha256=h.hexdigest() if have_tree else None, regenerated_bytes=size if have_tree else None,
           digest_equal=bool(have_tree and h.hexdigest() == pick["sha256"]), wall_s=round(wall, 1),
           child_cpu_s=round(ru.ru_utime + ru.ru_stime, 1), argv=argv[1:])
print(json.dumps(out), flush=True)
