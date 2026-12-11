"""Controls K1, K2, K3 of the response review (issue 1114): the first certificates of the
order, offered wrongly to both checkers. A driver written by lane r1114b after the
checker freeze; the verdicts are those of the source's e1check and of the frozen
r1114_check.py.

Usage (run under `env -i PATH=/usr/bin:/bin unshare -n`):
  python -I r1114b_controls.py --src SRC --run RUN --order ORDER.json --checker r1114_check.py
      --mutate r1114_mutate.py --python PATH --work DIR --out OUT.json

  K1  certificate p (p = 0, 1) offered with the unowned set of case p + 1
  K2  r1114_mutate.py on certificates 0 and 1: every forced mutation must be refused by
      both checkers; on a probe the two must agree
  K3  certificate 0 offered with the board of side 279/50

The certificates are regenerated with the source's engine exactly as r1114b_replay.py
does, and are used only if their digests equal the case table's. Each is first offered
correctly (both checkers must accept), so that a refusal below is a refusal of the
defect.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import subprocess
import sys
from fractions import Fraction as Fr
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import r1114b_replay as rp  # noqa: E402  (this lane's driver: the levels and the digest rule)

LIMIT = 1800


def cpu() -> float:
    t = os.times()
    return t.children_user + t.children_system


def e1(binary: str, cfgt: str, cert: str, u: str) -> tuple[str, str]:
    p = subprocess.run([binary, cfgt, cert, u], capture_output=True, text=True, check=False, timeout=LIMIT)
    last = [ln for ln in p.stdout.splitlines() if ln.startswith(("ACCEPT", "REJECT"))]
    if not last:
        return "NO_VERDICT", (p.stderr or p.stdout)[-200:]
    w = last[-1].split()
    return w[0], " ".join(w[2:])[:200]


def own(py: str, checker: str, cert: str, boards: str, board: str, u: str, jpath: str) -> tuple[str, str]:
    if os.path.exists(jpath):
        os.remove(jpath)
    subprocess.run([py, "-I", checker, cert, "--boards", boards, "--board", board, "--unowned", u, "--json", jpath],
                   capture_output=True, text=True, check=False, timeout=LIMIT)
    try:
        r = json.loads(Path(jpath).read_text())
    except (OSError, ValueError):
        return "NO_RESULT", ""
    return r["verdict"], str(r.get("why") or "")[:200]


def main() -> int:
    ap = argparse.ArgumentParser()
    for a in ("--src", "--run", "--order", "--checker", "--mutate", "--python", "--work", "--out"):
        ap.add_argument(a, required=True)
    args = ap.parse_args()
    src, run, work = Path(args.src), Path(args.run), Path(args.work)
    work.mkdir(parents=True, exist_ok=True)
    sys.path.insert(0, str(run / "gen"))
    import sqlib  # noqa: E402  (the source's generator-side helpers)

    order = json.loads(Path(args.order).read_text())["rows"]
    levels = rp.record_levels(src)
    cfg = json.loads((src / "exclusion" / rp.CFG).read_text())
    L, rho = Fr(cfg["L"]), Fr(cfg["rho"])
    marks = [(Fr(x), Fr(y)) for x, y in cfg["marks"]]
    boards = str(src / "data/boards.json")
    cfgt = str(src / "independent_check/cfg" / rp.TXT)
    cfgt_other = str(src / "independent_check/cfg/n26rows_279_50.txt")
    e1bin = str(run / "bin" / "e1check")
    jpath = str(work / "own.json")
    c0 = cpu()
    rows, certs = [], []
    for p in (0, 1):
        item = order[p]
        U = [int(t) for t in item["unowned"].split(",")]
        level, _ = levels[item["sha256"]]
        lv = cfg["levels"][level]
        g = lv["grid"]
        grid = sqlib.angle_grid(g[1]) if g[0] == "uniform" else sqlib.angle_grid_adaptive(g[1], g[2], g[3])
        A = [i for i in range(len(marks)) if i not in U]
        proof, cert = str(work / "proof.txt"), str(work / f"c{p}.cert")
        r = sqlib.run_engine(L, rho, marks, A, A, K=len(grid) - 1, grid=grid, maxnodes=lv.get("maxnodes", 1),
                             mindepth=lv.get("mindepth", 5e-4), wtheta=lv.get("wtheta", 0.6),
                             pairmode=lv.get("pairmode", 1), cert=proof, workdir=str(work),
                             timeout=min(rp.ENGINE_LIMIT, lv.get("timeout", 3600)))
        assert r["result"] == "EXCLUDED"
        sqlib.write_bundle(cert, L, rho, marks, A, A, grid, proof)
        os.remove(proof)
        assert rp.sha_lf(cert) == item["sha256"], "regenerated certificate has another digest"
        certs.append(cert)
        rows.append({"control": "K0 baseline", "what": f"certificate {p} with its own unowned set {item['unowned']}",
                     "expected": "ACCEPT", "e1check": e1(e1bin, cfgt, cert, item["unowned"])[0],
                     "r1114_check": own(args.python, args.checker, cert, boards, rp.BOARD, item["unowned"], jpath)[0]})
    for p in (0, 1):
        u = order[p + 1]["unowned"]
        ve, we = e1(e1bin, cfgt, certs[p], u)
        vo, wo = own(args.python, args.checker, certs[p], boards, rp.BOARD, u, jpath)
        rows.append({"control": "K1", "what": f"certificate {p} ({order[p]['unowned']}) with the unowned set {u}",
                     "expected": "REJECT", "e1check": ve, "e1check_why": we, "r1114_check": vo, "r1114_check_why": wo})
    ve, we = e1(e1bin, cfgt_other, certs[0], order[0]["unowned"])
    vo, wo = own(args.python, args.checker, certs[0], boards, "279_50", order[0]["unowned"], jpath)
    rows.append({"control": "K3", "what": "certificate 0 with the board of side 279/50", "expected": "REJECT",
                 "e1check": ve, "e1check_why": we, "r1114_check": vo, "r1114_check_why": wo})
    for p in (0, 1):
        u = order[p]["unowned"]
        mdir = work / f"mut{p}"
        subprocess.run([args.python, "-I", args.mutate, certs[p], str(mdir), "--unowned", u], check=True,
                       capture_output=True)
        man = json.loads((mdir / "manifest.json").read_text())
        for mu in man["mutations"]:
            f = str(mdir / f"{mu['id']}.cert")
            ve, we = e1(e1bin, cfgt, f, u)
            vo, wo = own(args.python, args.checker, f, boards, rp.BOARD, u, jpath)
            rows.append({"control": "K2", "what": f"certificate {p}: {mu['id']}", "kind": mu["kind"],
                         "expected": "REJECT" if mu["kind"] == "forced" else "the two agree",
                         "mutant_sha256": hashlib.sha256(Path(f).read_bytes()).hexdigest(),
                         "e1check": ve, "e1check_why": we, "r1114_check": vo, "r1114_check_why": wo})
            os.remove(f)
    bad = []
    for r in rows:
        if r["expected"] in ("ACCEPT", "REJECT"):
            if r["e1check"] != r["expected"] or r["r1114_check"] != r["expected"]:
                bad.append(r["what"])
        elif r["e1check"] != r["r1114_check"]:
            bad.append(r["what"])
    res = {"verdict": "CONTROLS_AS_EXPECTED" if not bad else "CONTROL_NOT_AS_EXPECTED", "not_as_expected": bad,
           "rows": rows, "forced": sum(r.get("kind") == "forced" for r in rows),
           "probes": sum(r.get("kind") == "probe" for r in rows), "cpu_children_s": round(cpu() - c0, 1)}
    Path(args.out).write_text(json.dumps(res, indent=1) + "\n")
    sys.stdout.write("%s rows=%d forced=%d probes=%d cpu=%.0fs\n" % (res["verdict"], len(rows), res["forced"],
                                                                     res["probes"], res["cpu_children_s"]))
    for c in certs:
        os.remove(c)
    return 0 if not bad else 1


if __name__ == "__main__":
    sys.exit(main())
