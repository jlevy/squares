"""Controls K5, K6, K7 through the source's e1check (issue 1114): plumbing, written by
review lane r1114 after the checker freeze. Runs `e1check BOARDFILE CERT U` on the
source's published test certificates (verdicts expected by its TABLE.md) and on the
mutations written by r1114_mutate.py, and records the verdicts beside this lane's.

Usage:
  python -I r1114_controls_e1.py E1CHECK SRC_ROOT OUT.json [MUTDIR OWN_RESULTS.json BOARDTXT]...
"""
import gzip
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path


def run(e1, cfg, cert, u):
    p = Path(cert)
    tmp = None
    if p.name.endswith(".gz"):
        tmp = tempfile.NamedTemporaryFile(suffix=".cert", delete=False)
        tmp.write(gzip.decompress(p.read_bytes()))
        tmp.close()
        cert = tmp.name
    r = subprocess.run([e1, cfg, cert, u], capture_output=True, text=True, check=False)
    if tmp:
        Path(tmp.name).unlink()
    last = [ln for ln in r.stdout.splitlines() if ln.startswith(("ACCEPT", "REJECT"))]
    if not last:
        return "NO_VERDICT", r.stderr[:200]
    w = last[-1].split()
    return w[0], " ".join(w[3:])[:160]


def main():
    e1, root, out = sys.argv[1], Path(sys.argv[2]), sys.argv[3]
    res = {"table": [], "mutants": []}
    cfg = str(root / "independent_check/cfg/n26rows_1113_200.txt")
    wrong = 0
    for ln in (root / "tests/certificates/TABLE.md").read_text(encoding="utf-8").splitlines():
        m = re.match(r"^\| `([^`]+)` \| (\d+) \| `([0-9a-f]{64})` \| ([0-9,]+) \| (ACCEPT|REJECT) \|", ln)
        if not m:
            continue
        rel, _, _, u, want = m.groups()
        v, why = run(e1, cfg, str(root / rel), u)
        wrong += v != want
        res["table"].append({"file": rel, "expected": want, "e1check": v, "why": why if v != "ACCEPT" else ""})
    res["table_wrong"] = wrong
    forced_accepted = 0
    disagreements = 0
    rest = sys.argv[4:]
    for k in range(0, len(rest), 3):
        mutdir, own, boardtxt = Path(rest[k]), rest[k + 1], rest[k + 2]
        man = json.loads((mutdir / "manifest.json").read_text())
        u = ",".join(map(str, man["unowned"]))
        ownres = {r["id"]: r for r in json.loads(Path(own).read_text())["rows"]} if Path(own).exists() else {}
        for mu in man["mutations"]:
            v, why = run(e1, boardtxt, str(mutdir / f"{mu['id']}.cert"), u)
            o = ownres.get(mu["id"], {}).get("r1114_check")
            forced_accepted += mu["kind"] == "forced" and v == "ACCEPT"
            disagreements += o is not None and o != v
            res["mutants"].append({"dir": mutdir.name, "id": mu["id"], "kind": mu["kind"], "what": mu["what"],
                                   "e1check": v, "r1114_check": o, "why": why if v != "ACCEPT" else ""})
    res["forced_accepted_by_e1check"] = forced_accepted
    res["disagreements"] = disagreements
    res["verdict"] = "E1CHECK_AS_EXPECTED" if wrong == 0 and forced_accepted == 0 and disagreements == 0 else "ATTENTION"
    Path(out).write_text(json.dumps(res, indent=1) + "\n")
    sys.stdout.write(f"{res['verdict']} table_wrong={wrong} forced_accepted={forced_accepted} disagreements={disagreements}\n")


main()
