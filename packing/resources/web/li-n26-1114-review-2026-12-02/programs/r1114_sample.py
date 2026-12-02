"""C5 and C10: the sample replay of production certificates (issue 1114).

Written by review lane r1114 AFTER the checker freeze and after reading the source's
drivers (scripts/reproduce_board.py, scripts/reproduce_exact_value.py,
independent_check/e1_run.py, exclusion/sqlib.py, exclusion_L0/c5/c5lib.py). It is
plumbing: it decides nothing. The generator side is the source's own code, called as the
source's drivers call it (sqlib.run_engine and sqlib.write_bundle from a `gen` folder that
holds copies of sqlib.py, c5lib.py and the engine binaries built here from the source at
the tag). The deciding programs are this lane's frozen r1114_check.py, run as a
subprocess with `python -I`, and, beside it, the source's e1check built here.

Usage:
  python -I r1114_sample.py --src SRC --bin BIN --work WORK --board KEY --order ORDER.json
      --worker 1|2 --minutes M --out RESULTS.jsonl --checker PATH/r1114_check.py

Per case, in the order fixed in the plan (r1114_order.py):
  1. regenerate the certificate with the engine, level and grid of the record whose digest
     the case table carries (20-minute limit);
  2. compare the SHA-256 of the file (LF line endings) with the table's digest;
  3. run r1114_check.py with data/boards.json and the unowned set (20-minute limit);
  4. run the source's e1check with its own board file and the unowned set;
  5. append one JSON line and delete the certificate.
No new case starts after M minutes of wall time.

Board keys: 28107_5000, 28_5, 279_50, 1113_200. For 28107/5000 the level of each case is
read from recheck/exact_value_tasks.csv; for the lower boards from the first pipeline's
records in records/first_checker_<board>.zip (the record whose last try has the digest of
the case table), with the configuration file of the run that the record belongs to.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import os
import subprocess
import sys
import time
import zipfile
from fractions import Fraction as Fr
from pathlib import Path

LOWER = {
    "28_5": ("s560", "n26rows_28_5.txt", {"s560": "cfg_n26rows_28_5.json", "s560deep": "cfg_n26rows_28_5_deep.json",
                                           "s560last": "cfg_n26rows_28_5_last.json"}),
    "279_50": ("s558", "n26rows_279_50.txt", {"s558": "cfg_n26rows_279_50.json"}),
    "1113_200": ("s565", "n26rows_1113_200.txt", {"s565": "cfg_n26rows_1113_200.json"}),
}
LIMIT = 1200


def sha_lf(path: str) -> str:
    with open(path, "rb") as fh:
        return hashlib.sha256(fh.read().replace(b"\r\n", b"\n")).hexdigest()


def board_file_equals(src: Path, key: str, txt: str) -> bool:
    """The source's e1check board file states the same L, RHO and marks as data/boards.json."""
    b = json.loads((src / "data/boards.json").read_text())[key]
    lines = (src / "independent_check/cfg" / txt).read_text().split("\n")
    d = {}
    marks = []
    k = 0
    while k < len(lines):
        t = lines[k].split()
        k += 1
        if not t:
            continue
        if t[0] == "MARKS":
            for _ in range(int(t[1])):
                x, y = lines[k].split()
                marks.append((Fr(x), Fr(y)))
                k += 1
        else:
            d[t[0]] = t[1]
    return (Fr(d["L"]) == Fr(b["side"]) and Fr(d["RHO"]) == Fr(b["rho"]) and int(d["N"]) == b["n"]
            and marks == [(Fr(x), Fr(y)) for x, y in b["marks"]])


def lower_tasks(src: Path, key: str) -> dict:
    """digest -> (configuration file, level object) from the first pipeline's records."""
    name, _txt, cfgs = LOWER[key]
    out = {}
    with zipfile.ZipFile(src / "records" / f"first_checker_{name}.zip") as z:
        for n in z.namelist():
            if not n.endswith(".jsonl"):
                continue
            run = n.split("/")[0] if "/" in n else name      # two archives have no folder level
            if run not in cfgs:
                continue
            for ln in io.TextIOWrapper(z.open(n), encoding="utf-8"):
                try:
                    r = json.loads(ln)
                except ValueError:
                    continue
                if not r.get("closed"):
                    continue
                t = r["tries"][-1]
                if t.get("sha256"):
                    out[t["sha256"]] = (cfgs[run], r["level"], tuple(r["U"]))
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    for a in ("--src", "--bin", "--work", "--board", "--order", "--out", "--checker"):
        ap.add_argument(a, required=True)
    ap.add_argument("--worker", type=int, required=True)
    ap.add_argument("--minutes", type=float, required=True)
    ap.add_argument("--max-cases", type=int, default=10 ** 9)
    ap.add_argument("--keep-dir", help="keep a copy of every regenerated certificate here")
    ap.add_argument("--no-own", action="store_true", help="skip r1114_check.py (regeneration, digest and e1check only)")
    ap.add_argument("--own-limit", type=int, default=LIMIT,
                    help="seconds allowed to r1114_check.py per certificate (plan: 1200; amendment 1: 3600 for stratum S)")
    args = ap.parse_args()
    src, bind, work = Path(args.src), Path(args.bin), Path(args.work)
    key = args.board
    gen = work / "gen"
    sys.path.insert(0, str(gen))
    import c5lib  # noqa: E402  (the source's generator-side helpers, copied into WORK/gen)
    import sqlib  # noqa: E402

    order = json.loads(Path(args.order).read_text())
    todo = list(order["N"]) if args.worker == 1 else list(order["S"]) + list(reversed(order["N"]))
    if key == "28107_5000":
        txt = "n26master_56214_10000.txt"
        tasks = {}
        with open(src / "recheck/exact_value_tasks.csv", newline="", encoding="utf-8") as fh:
            for r in csv.DictReader(fh):
                tasks[",".join(r[c] for c in ("u1", "u2", "u3", "u4"))] = r
        cfg = json.loads((src / "exclusion/cfg_n26master_56214_10000.json").read_text())
        cfg4 = json.loads((src / "exclusion_L0/c4/cfg_c4_L0.json").read_text())
        man = {}
        with open(src / "exclusion_L0/c5/recheck_manifest.csv", newline="", encoding="utf-8") as fh:
            for r in csv.DictReader(fh):
                man[int(r["class_id"])] = r
        ltasks = None
    else:
        txt = LOWER[key][1]
        ltasks = lower_tasks(src, key)
        cfg = None
    board_ok = board_file_equals(src, key, txt)
    cfgt = str(src / "independent_check/cfg" / txt)
    boards = str(src / "data/boards.json")
    deadline = time.time() + 60 * args.minutes
    done = 0
    with open(args.out, "a", encoding="utf-8") as out:
        out.write(json.dumps({"start": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "board": key,
                              "worker": args.worker, "minutes": args.minutes, "own_limit_s": args.own_limit,
                              "e1check_board_file_equals_boards_json": board_ok}) + "\n")
        out.flush()
        for item in todo:
            if time.time() >= deadline or done >= args.max_cases:
                break
            done += 1
            U = [int(t) for t in item["unowned"].split(",")]
            rec = {"unowned": item["unowned"], "stratum": item["stratum"], "expected_sha256": item["sha256"]}
            wd = work / f"w{args.worker}"
            wd.mkdir(parents=True, exist_ok=True)
            cert = str(wd / ("class_%s.cert" % "_".join(map(str, U))))
            proof = str(wd / "proof.txt")
            for p in (cert, proof):
                if os.path.exists(p):
                    os.remove(p)
            t0 = time.time()
            try:
                if key == "28107_5000":
                    task = tasks[item["unowned"]]
                    assert task["expected_sha256"] == item["sha256"]
                    c = cfg
                    L, rho = Fr(c["L"]), Fr(c["rho"])
                    marks = [(Fr(x), Fr(y)) for x, y in c["marks"]]
                    A = [i for i in range(len(marks)) if i not in U]
                    rec["stream"] = task["stream"]
                    rec["engine_name"] = task["engine"]
                    lev = json.loads(task["level"])
                    if task["stream"] == "c5manifest":
                        row = man[lev["manifest_class_id"]]
                        g = (src / "exclusion_L0/c5" / row["grid_file"]).read_text().split("\n")
                        n = int(g[0])
                        grid = [tuple(int(x) for x in ln.split()) for ln in g[1:1 + n]]
                        rec["grid"] = row["grid_file"]
                        inp = str(wd / "in.txt")
                        lines = ["L %.17g" % float(L), "RHO %.17g" % float(rho), "MARKS %d" % len(marks)]
                        lines += ["%.17g %.17g" % (float(x), float(y)) for x, y in marks]
                        lines += ["K %d" % (n - 1)] + ["%d %d" % pq for pq in grid]
                        lines += ["TILES %d %s" % (len(A), " ".join(map(str, A))),
                                  "ASSIGNED %d %s" % (len(A), " ".join(map(str, A)))]
                        lines += ["MAXNODES %s" % row["maxnodes"], "MINDEPTH %s" % row["mindepth"],
                                  "WTHETA %s" % row["wtheta"], "MAXSWEEPS %s" % row["maxsweeps"], "DUMP 0",
                                  "PAIRMODE %s" % row["pairmode"]]
                        if int(row["probe"] or 0) > 0:
                            lines += ["PROBE %s" % row["probe"], "MAXDEPTH %s" % row["maxdepth"],
                                      "PROBESWEEPS %s" % row["probesweeps"]]
                        lines += ["CERT %s" % proof]
                        Path(inp).write_text("\n".join(lines) + "\n")
                        try:
                            o = subprocess.run([str(bind / row["engine"]), inp], capture_output=True, text=True,
                                               timeout=LIMIT, check=False).stdout
                            rl = [ln for ln in o.splitlines() if ln.startswith("RESULT")]
                            result = rl[0].split()[1] if rl else "NO_RESULT_LINE"
                        except subprocess.TimeoutExpired:
                            result = "TIMEOUT"
                    else:
                        lv = lev["lev"] if "lev" in lev else (cfg4 if task["stream"] == "c4" else c)["levels"][int(lev["index"])]
                        grid = c5lib.make_grid(lv["grid"])
                        rec["grid"] = json.dumps(lv["grid"])[:60]
                        kw = {}
                        if any(k in lv for k in ("engine", "probe", "maxdepth", "probesweeps")):
                            kw = {"engine": lv.get("engine"), "probe": lv.get("probe", 0),
                                  "maxdepth": lv.get("maxdepth", 80), "probesweeps": lv.get("probesweeps", 40)}
                        if "maxsweeps" in lv:
                            kw["maxsweeps"] = lv["maxsweeps"]
                        r = sqlib.run_engine(L, rho, marks, A, A, K=len(grid) - 1, grid=grid,
                                             maxnodes=lv.get("maxnodes", 1), mindepth=lv.get("mindepth", 5e-4),
                                             wtheta=lv.get("wtheta", 0.6), pairmode=lv.get("pairmode", 1), cert=proof,
                                             workdir=str(wd), timeout=min(LIMIT, lv.get("timeout", 3600)), **kw)
                        result = r["result"]
                else:
                    cfgname, level, U_rec = ltasks[item["sha256"]]
                    assert list(U_rec) == U
                    c = json.loads((src / "exclusion" / cfgname).read_text())
                    L, rho = Fr(c["L"]), Fr(c["rho"])
                    marks = [(Fr(x), Fr(y)) for x, y in c["marks"]]
                    A = [i for i in range(len(marks)) if i not in U]
                    lv = c["levels"][level]
                    rec["stream"] = cfgname
                    rec["level"] = level
                    grid = c5lib.make_grid(lv["grid"])
                    rec["grid"] = json.dumps(lv["grid"])[:60]
                    kw = {}
                    if any(k in lv for k in ("engine", "probe", "maxdepth", "probesweeps")):
                        kw = {"engine": lv.get("engine"), "probe": lv.get("probe", 0),
                              "maxdepth": lv.get("maxdepth", 80), "probesweeps": lv.get("probesweeps", 40)}
                    if "maxsweeps" in lv:
                        kw["maxsweeps"] = lv["maxsweeps"]
                    r = sqlib.run_engine(L, rho, marks, A, A, K=len(grid) - 1, grid=grid,
                                         maxnodes=lv.get("maxnodes", 1), mindepth=lv.get("mindepth", 5e-4),
                                         wtheta=lv.get("wtheta", 0.6), pairmode=lv.get("pairmode", 1), cert=proof,
                                         workdir=str(wd), timeout=min(LIMIT, lv.get("timeout", 3600)), **kw)
                    result = r["result"]
                rec["engine_result"] = result
                rec["engine_s"] = round(time.time() - t0, 1)
                if result == "EXCLUDED" and os.path.exists(proof):
                    sqlib.write_bundle(cert, L, rho, marks, A, A, grid, proof)
            except Exception as e:  # noqa: BLE001  (recorded, the case counts as undecided)
                rec["engine_result"] = f"DRIVER_ERROR {type(e).__name__}: {e}"
            if os.path.exists(cert):
                rec["bytes"] = os.path.getsize(cert)
                d = sha_lf(cert)
                rec["sha256"] = d
                rec["digest_equal"] = d == item["sha256"]
                if args.keep_dir:
                    os.makedirs(args.keep_dir, exist_ok=True)
                    import shutil
                    shutil.copy(cert, args.keep_dir)
                t1 = time.time()
                jpath = str(wd / "own.json")
                if os.path.exists(jpath):
                    os.remove(jpath)
                try:
                    if args.no_own:
                        raise subprocess.TimeoutExpired("skipped", 0)
                    subprocess.run([sys.executable, "-I", args.checker, cert, "--boards", boards, "--board", key,
                                    "--unowned", item["unowned"], "--json", jpath],
                                   capture_output=True, text=True, timeout=args.own_limit, check=False)
                    own = json.loads(Path(jpath).read_text())
                    rec["own_verdict"] = own["verdict"]
                    rec["own_why"] = own.get("why")
                    rec["own_used_disjoint"] = not (set(own.get("used", [])) & set(U)) if own["verdict"] == "ACCEPT" else None
                    rec["own_counts"] = {k: own.get(k) for k in ("cut0", "cut1", "cut2", "cut4", "cut_empty", "splits", "leaves", "steps", "bins")}
                    rec["own_tiles_increasing"] = own.get("tiles_increasing")
                except subprocess.TimeoutExpired:
                    rec["own_verdict"] = "NOT_RUN" if args.no_own else "UNDECIDED_TIME_LIMIT"
                rec["own_s"] = round(time.time() - t1, 1)
                t2 = time.time()
                p = subprocess.run([str(bind / "e1check"), cfgt, cert, item["unowned"]], capture_output=True,
                                   text=True, check=False)
                last = [ln for ln in p.stdout.splitlines() if ln.startswith(("ACCEPT", "REJECT"))]
                if last:
                    w = last[-1].split()
                    rec["e1check_verdict"] = w[0]
                    rec["e1check_line"] = " ".join(w[2:])[:300]
                    if w[0] == "ACCEPT":
                        used = [int(x) for x in [x for x in w if x.startswith("used=")][0][5:].split(",") if x]
                        rec["e1check_used_disjoint"] = not (set(used) & set(U))
                else:
                    rec["e1check_verdict"] = "NO_VERDICT"
                rec["e1check_s"] = round(time.time() - t2, 1)
                os.remove(cert)
            else:
                rec["own_verdict"] = "NOT_REGENERATED"
            if os.path.exists(proof):
                os.remove(proof)
            out.write(json.dumps(rec) + "\n")
            out.flush()
        out.write(json.dumps({"end": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "cases": done}) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
