"""Run the source's checker and the frozen clean-room checker on certificate files that exist
(issue 1114, response review): the stored trees of agent h1, regenerated trees, and the
other certificates of finding F4. A driver; it decides nothing.

Written by review lane r1114b after the checker freeze.

Usage (run under `env -i PATH=/usr/bin:/bin unshare -n`):
  python -I r1114b_check_files.py --tasks TASKS.json --boards boards.json --board KEY --cfgt BOARD.txt
      --e1 PATH/e1check[2] [--ext --chk-dir DIR --own-chk-dir DIR] --out OUT.jsonl
      [--e1-cpu-limit-s S] [--own --checker r1114_check.py --own-python NAME=PATH --own-cpu-limit-s S]
      [--no-e1] [--own-limit-s S]

TASKS.json is a list of {"name", "cert", "unowned", "expected_sha256", ...}, taken in its
order. Per task: the SHA-256 of the file's bytes; the source's checker (with --ext:
`e1check2 ... --leaf CHK`, else `e1check`), limit 30 minutes; with --own the clean-room
checker (with --ext: `--ext --leaves OWN.chk`), limit 30 minutes of CPU time unless --own-limit-s says otherwise; one JSON line with the
CPU seconds of each child. A task whose name is already in OUT is skipped. The source's
checker stops being started once its CPU seconds pass --e1-cpu-limit-s, the clean-room
checker once its pass --own-cpu-limit-s.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path

LIMIT = 1800


def child_cpu() -> float:
    t = os.times()
    return t.children_user + t.children_system


def sha_file(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for blk in iter(lambda: fh.read(1 << 22), b""):
            h.update(blk)
    return h.hexdigest()


def main() -> int:
    ap = argparse.ArgumentParser()
    for a in ("--tasks", "--boards", "--board", "--cfgt", "--e1", "--out"):
        ap.add_argument(a, required=True)
    ap.add_argument("--ext", action="store_true")
    ap.add_argument("--chk-dir")
    ap.add_argument("--own-chk-dir")
    ap.add_argument("--own", action="store_true")
    ap.add_argument("--no-e1", action="store_true")
    ap.add_argument("--checker")
    ap.add_argument("--own-python")
    ap.add_argument("--e1-cpu-limit-s", type=float, default=1e18)
    ap.add_argument("--own-cpu-limit-s", type=float, default=1e18)
    ap.add_argument("--own-limit-s", type=int, default=LIMIT, help="limit of one clean-room run")
    args = ap.parse_args()
    tasks = json.loads(Path(args.tasks).read_text())
    done = set()
    if os.path.exists(args.out):
        with open(args.out, encoding="utf-8") as fh:
            for ln in fh:
                try:
                    done.add(json.loads(ln)["name"])
                except (ValueError, KeyError):
                    pass
    own_name, own_path = (args.own_python.split("=", 1) if args.own_python else (None, None))
    e1_cpu = own_cpu = 0.0
    for d in (args.chk_dir, args.own_chk_dir):
        if d:
            os.makedirs(d, exist_ok=True)
    with open(args.out, "a", encoding="utf-8") as out:
        for t in tasks:
            if t["name"] in done:
                continue
            run_e1 = not args.no_e1 and e1_cpu <= args.e1_cpu_limit_s
            run_own = args.own and own_cpu <= args.own_cpu_limit_s
            if not (run_e1 or run_own):
                break
            cert, us = t["cert"], t["unowned"]
            U = {int(x) for x in us.split(",")}
            rec = {"name": t["name"], "unowned": us, "expected_sha256": t.get("expected_sha256"),
                   "bytes": os.path.getsize(cert), "sha256": sha_file(cert)}
            rec["digest_equal"] = rec["sha256"] == t.get("expected_sha256")
            base = os.path.basename(cert).rsplit(".", 1)[0]
            if run_e1:
                c0 = child_cpu()
                cmd = [args.e1, args.cfgt, cert, us]
                if args.ext:
                    cmd += ["--leaf", os.path.join(args.chk_dir, base + ".chk")]
                try:
                    p = subprocess.run(cmd, capture_output=True, text=True, check=False, timeout=LIMIT)
                    last = [ln for ln in p.stdout.splitlines() if ln.startswith(("ACCEPT", "REJECT"))]
                    if last:
                        w = last[-1].split()
                        rec["e1_verdict"] = w[0]
                        rec["e1_line"] = " ".join(w[2:])[:500]
                        if w[0] == "ACCEPT":
                            used = [int(x) for x in [x for x in w if x.startswith("used=")][0][5:].split(",") if x]
                            rec["e1_used_disjoint"] = not (set(used) & U)
                    else:
                        rec["e1_verdict"] = "NO_VERDICT"
                        rec["e1_stderr"] = p.stderr[-200:]
                except subprocess.TimeoutExpired:
                    rec["e1_verdict"] = "UNDECIDED_TIME_LIMIT"
                rec["cpu_e1_s"] = round(child_cpu() - c0, 2)
                e1_cpu += rec["cpu_e1_s"]
            if run_own:
                c1 = child_cpu()
                jpath = args.out + ".own.json"
                if os.path.exists(jpath):
                    os.remove(jpath)
                cmd = [own_path, "-I", args.checker, cert, "--boards", args.boards, "--board", args.board,
                       "--unowned", us, "--json", jpath]
                if args.ext:
                    cmd += ["--ext", "--leaves", os.path.join(args.own_chk_dir, base + ".chk")]
                rec["own_interpreter"] = own_name
                try:
                    # the limit is CPU time (prlimit sends SIGXCPU); the wall limit is only a backstop
                    pr = subprocess.run(["prlimit", f"--cpu={args.own_limit_s}", *cmd], capture_output=True, text=True,
                                        timeout=3 * args.own_limit_s, check=False)
                    if pr.returncode in (-24, 128 + 24, -9, 128 + 9):
                        raise subprocess.TimeoutExpired(cmd, args.own_limit_s)
                    own = json.loads(Path(jpath).read_text())
                    rec["own_verdict"] = own["verdict"]
                    rec["own_why"] = own.get("why")
                    rec["own_used_disjoint"] = (not (set(own.get("used", [])) & U)
                                                if own["verdict"] == "ACCEPT" else None)
                    rec["own_info"] = {k: v for k, v in own.items() if k not in ("used", "why", "verdict")
                                       and not isinstance(v, (list, dict))}
                except subprocess.TimeoutExpired:
                    rec["own_verdict"] = "UNDECIDED_TIME_LIMIT"
                except (OSError, ValueError, KeyError) as e:
                    rec["own_verdict"] = f"NO_RESULT {type(e).__name__}"
                rec["cpu_own_s"] = round(child_cpu() - c1, 2)
                if rec.get("own_verdict") == "UNDECIDED_TIME_LIMIT" and rec["cpu_own_s"] < 0.95 * args.own_limit_s:
                    # amendment 4: a kill well below the CPU limit is not the time limit (the host's memory limit, or the lane)
                    rec["own_verdict"] = "KILLED_BELOW_TIME_LIMIT"
                own_cpu += rec["cpu_own_s"]
            out.write(json.dumps(rec) + "\n")
            out.flush()
    sys.stdout.write(f"e1 cpu {e1_cpu:.0f} s, own cpu {own_cpu:.0f} s\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
