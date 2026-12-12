"""The replay of board 1113/200 (issue 1114, response review): the driver. It decides nothing.

Written by review lane r1114b AFTER the checker freeze, after reading the source's
scripts/reproduce_board.py, independent_check/mklist.py, independent_check/e1_run.py and
exclusion/sqlib.py, and from lane r1114's r1114_sample.py of 2 December. The generator
side is the source's own code, called as the source's e1_run.py calls it
(sqlib.run_engine, sqlib.write_bundle, sqlib.angle_grid, sqlib.angle_grid_adaptive, from
a `gen` folder that holds a copy of sqlib.py and the engine built here). The deciding
programs are the source's e1check built here (the replay with the producer's code) and,
on a prefix of the order, lane r1114's frozen r1114_check.py run as a subprocess with
`-I` (the clean-room sample). The tally is r1114b_tally.py.

Usage (run under `env -i PATH=/usr/bin:/bin unshare -n`):
  python -I r1114b_replay.py --src SRC --run RUN --order ORDER.json --part I/N --out OUT.jsonl
      [--max-pos P] [--own-below Q --checker r1114_check.py --own-python NAME=PATH]
      [--stop-file FILE] [--cpu-limit-s S] [--only LIST.json]

Per case at position p of the frozen order with p % N == I and p < P, unless its unowned
set is already in an OUT file of this run (resumable):
  1. regenerate the certificate with the engine at the level of the record whose last try
     has the digest of the case table (records/first_checker_s565.zip), one attempt, limit
     20 minutes; the level must equal the `level` column of the case table;
  2. SHA-256 of the file with LF line endings, compared with the table's digest;
  3. the source's e1check with its board file and the unowned set given here (limit 30
     minutes);
  4. if p < Q: r1114_check.py with data/boards.json and the unowned set (limit 30 minutes);
  5. one JSON line with the CPU seconds of the children of each step; the certificate is
     deleted.
The driver stops before a new case when FILE exists or when the CPU seconds of this
worker's children pass S. With --only, a JSON list of unowned sets, no other case is taken.

The work folder is RUN/w<I>-<pid>, private to the process. Until 18:50Z on 11 December
it was RUN/w<I>, which two processes of this lane shared for fifteen minutes (a worker of
the board with --part 0/3 and a run with --part 0/1): each overwrote the other's proof
tree, and the certificates joined from the wrong tree had other digests than the table's
and were refused by both checkers (plan-amendment-3.md).
"""

from __future__ import annotations

import argparse
import glob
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

ENGINE_LIMIT = 1200
CHECK_LIMIT = 1800
BOARD = "1113_200"
RUNNAME = "s565"
CFG = "cfg_n26rows_1113_200.json"
TXT = "n26rows_1113_200.txt"


def sha_lf(path: str) -> str:
    with open(path, "rb") as fh:
        return hashlib.sha256(fh.read().replace(b"\r\n", b"\n")).hexdigest()


def child_cpu() -> float:
    t = os.times()
    return t.children_user + t.children_system


def self_cpu() -> float:
    t = os.times()
    return t.user + t.system


def record_levels(src: Path) -> dict:
    """digest -> (level, unowned set) from the first pipeline's records of the board."""
    out = {}
    with zipfile.ZipFile(src / "records" / f"first_checker_{RUNNAME}.zip") as z:
        for n in z.namelist():
            if not n.endswith(".jsonl"):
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
                    out[t["sha256"]] = (r["level"], tuple(r["U"]))
    return out


def board_file_equals(src: Path) -> bool:
    b = json.loads((src / "data/boards.json").read_text())[BOARD]
    lines = (src / "independent_check/cfg" / TXT).read_text().split("\n")
    d, marks, k = {}, [], 0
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
            and marks == [(Fr(x), Fr(y)) for x, y in b["marks"]] and len(set(marks)) == len(marks))


def main() -> int:
    ap = argparse.ArgumentParser()
    for a in ("--src", "--run", "--order", "--part", "--out"):
        ap.add_argument(a, required=True)
    ap.add_argument("--max-pos", type=int, default=10 ** 9)
    ap.add_argument("--own-below", type=int, default=0)
    ap.add_argument("--checker")
    ap.add_argument("--own-python", help="NAME=PATH of the interpreter that runs the clean-room checker")
    ap.add_argument("--stop-file")
    ap.add_argument("--cpu-limit-s", type=float, default=1e18)
    ap.add_argument("--only")
    args = ap.parse_args()
    src, run = Path(args.src), Path(args.run)
    part, nparts = (int(x) for x in args.part.split("/"))
    gen = run / "gen"
    sys.path.insert(0, str(gen))
    import sqlib  # noqa: E402  (the source's generator-side helpers, copied into RUN/gen)

    def make_grid(spec: list) -> list:
        if spec[0] == "uniform":
            return sqlib.angle_grid(spec[1])
        if spec[0] == "adaptive":
            return sqlib.angle_grid_adaptive(spec[1], spec[2], spec[3])
        raise ValueError(spec)

    order = json.loads(Path(args.order).read_text())["rows"]
    table_level = {}
    import csv
    with open(src / f"data/cases_{BOARD}.csv", newline="", encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            table_level[",".join(r[c] for c in ("u1", "u2", "u3", "u4"))] = (r["level"], r["certificate_sha256"])
    levels = record_levels(src)
    cfg = json.loads((src / "exclusion" / CFG).read_text())
    L, rho = Fr(cfg["L"]), Fr(cfg["rho"])
    marks = [(Fr(x), Fr(y)) for x, y in cfg["marks"]]
    boards = str(src / "data/boards.json")
    b = json.loads(Path(boards).read_text())[BOARD]
    assert Fr(b["side"]) == L and Fr(b["rho"]) == rho and [(Fr(x), Fr(y)) for x, y in b["marks"]] == marks
    cfgt = str(src / "independent_check/cfg" / TXT)
    board_ok = board_file_equals(src)
    own_name, own_path = (args.own_python.split("=", 1) if args.own_python else (None, None))

    done = set()
    stem = args.out.rsplit("part", 1)[0] if "part" in os.path.basename(args.out) else args.out
    for f in set(glob.glob(stem + "*") + [args.out]):
        if os.path.exists(f):
            with open(f, encoding="utf-8") as fh:
                for ln in fh:
                    try:
                        r = json.loads(ln)
                    except ValueError:
                        continue
                    if "unowned" in r:
                        done.add(r["unowned"])
    only = set(json.loads(Path(args.only).read_text())) if args.only else None
    wd = run / f"w{part}-{os.getpid()}"
    wd.mkdir(parents=True, exist_ok=False)
    grids: dict[str, list] = {}
    ncases = 0
    cpu0 = child_cpu()
    with open(args.out, "a", encoding="utf-8") as out:
        out.write(json.dumps({"start": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "board": BOARD,
                              "part": args.part, "max_pos": args.max_pos, "own_below": args.own_below,
                              "own_interpreter": own_name, "work_folder": wd.name,
                              "e1check_board_file_equals_boards_json_and_marks_distinct": board_ok}) + "\n")
        out.flush()
        for pos, item in enumerate(order):
            if pos % nparts != part or pos >= args.max_pos or item["unowned"] in done:
                continue
            if only is not None and item["unowned"] not in only:
                continue
            if args.stop_file and os.path.exists(args.stop_file):
                break
            if child_cpu() - cpu0 > args.cpu_limit_s:
                break
            ncases += 1
            U = [int(t) for t in item["unowned"].split(",")]
            rec = {"pos": pos, "unowned": item["unowned"], "expected_sha256": item["sha256"]}
            cert = str(wd / ("class_%s.cert" % "_".join(map(str, U))))
            proof = str(wd / "proof.txt")
            for p in (cert, proof):
                if os.path.exists(p):
                    os.remove(p)
            c0, s0 = child_cpu(), self_cpu()
            try:
                level, u_rec = levels[item["sha256"]]
                assert list(u_rec) == U, "record of the digest names another unowned set"
                assert str(level) == table_level[item["unowned"]][0], "level differs from the case table"
                assert item["sha256"] == table_level[item["unowned"]][1]
                lv = cfg["levels"][level]
                rec["level"] = level
                gk = json.dumps(lv["grid"])
                if gk not in grids:
                    grids[gk] = make_grid(lv["grid"])
                grid = grids[gk]
                A = [i for i in range(len(marks)) if i not in U]
                r = sqlib.run_engine(L, rho, marks, A, A, K=len(grid) - 1, grid=grid,
                                     maxnodes=lv.get("maxnodes", 1), mindepth=lv.get("mindepth", 5e-4),
                                     wtheta=lv.get("wtheta", 0.6), pairmode=lv.get("pairmode", 1), cert=proof,
                                     workdir=str(wd), timeout=min(ENGINE_LIMIT, lv.get("timeout", 3600)))
                rec["engine_result"] = r["result"]
                if r["result"] == "EXCLUDED" and os.path.exists(proof):
                    sqlib.write_bundle(cert, L, rho, marks, A, A, grid, proof)
            except Exception as e:  # noqa: BLE001  (recorded; the case is not counted)
                rec["engine_result"] = f"DRIVER_ERROR {type(e).__name__}: {e}"
            rec["cpu_engine_s"] = round(child_cpu() - c0, 2)
            if os.path.exists(cert):
                rec["bytes"] = os.path.getsize(cert)
                d = sha_lf(cert)
                rec["sha256"] = d
                rec["digest_equal"] = d == item["sha256"]
                c1 = child_cpu()
                try:
                    p = subprocess.run([str(run / "bin" / "e1check"), cfgt, cert, item["unowned"]],
                                       capture_output=True, text=True, check=False, timeout=CHECK_LIMIT)
                    last = [ln for ln in p.stdout.splitlines() if ln.startswith(("ACCEPT", "REJECT"))]
                    if last:
                        w = last[-1].split()
                        rec["e1check_verdict"] = w[0]
                        rec["e1check_line"] = " ".join(w[2:])[:400]
                        if w[0] == "ACCEPT":
                            used = [int(x) for x in [x for x in w if x.startswith("used=")][0][5:].split(",") if x]
                            rec["e1check_used_disjoint"] = not (set(used) & set(U))
                            rec["e1check_names_unowned"] = ("U=" + item["unowned"]) in w
                    else:
                        rec["e1check_verdict"] = "NO_VERDICT"
                except subprocess.TimeoutExpired:
                    rec["e1check_verdict"] = "UNDECIDED_TIME_LIMIT"
                rec["cpu_e1check_s"] = round(child_cpu() - c1, 2)
                if pos < args.own_below and args.checker and own_path:
                    c2 = child_cpu()
                    jpath = str(wd / "own.json")
                    if os.path.exists(jpath):
                        os.remove(jpath)
                    rec["own_interpreter"] = own_name
                    try:
                        subprocess.run([own_path, "-I", args.checker, cert, "--boards", boards, "--board", BOARD,
                                        "--unowned", item["unowned"], "--json", jpath],
                                       capture_output=True, text=True, timeout=CHECK_LIMIT, check=False)
                        own = json.loads(Path(jpath).read_text())
                        rec["own_verdict"] = own["verdict"]
                        rec["own_why"] = own.get("why")
                        rec["own_used_disjoint"] = (not (set(own.get("used", [])) & set(U))
                                                    if own["verdict"] == "ACCEPT" else None)
                        rec["own_counts"] = {k: own.get(k) for k in ("cut0", "cut1", "cut2", "cut4", "cut_empty",
                                                                      "splits", "leaves", "steps", "bins")}
                        rec["own_json_sha256"] = hashlib.sha256(
                            json.dumps({k: v for k, v in own.items() if k not in ("cpu_s", "seconds", "file", "path")},
                                       sort_keys=True).encode()).hexdigest()
                    except subprocess.TimeoutExpired:
                        rec["own_verdict"] = "UNDECIDED_TIME_LIMIT"
                    except (OSError, ValueError, KeyError) as e:
                        rec["own_verdict"] = f"NO_RESULT {type(e).__name__}"
                    rec["cpu_own_s"] = round(child_cpu() - c2, 2)
                os.remove(cert)
            if os.path.exists(proof):
                os.remove(proof)
            rec["cpu_driver_s"] = round(self_cpu() - s0, 2)
            out.write(json.dumps(rec) + "\n")
            out.flush()
        out.write(json.dumps({"end": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "cases": ncases,
                              "cpu_children_s": round(child_cpu() - cpu0, 1),
                              "cpu_self_s": round(self_cpu(), 1)}) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
