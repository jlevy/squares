"""Lane r1177: the whole decision repeated at larger sides (a probe, written after the freeze).

controls-plan.json's K1 runs the ladder on a few bins with the default core. This
repeats the complete decision (every bin of the net, then the refinement of the refused
ones) at eta times each factor, so that a rung's outcome is a statement about the whole
wall region at that side: DECIDED, REFUTED (an exact unit square inside the larger board
capturing less than 1 on the raised field, which shows this measure cannot prove that
side by any checker), or NOT_DECIDED. It runs the frozen r1177_decide.py and the
post-freeze r1177_refine.py as subprocesses and computes nothing itself.

    python3 r1177_ladder.py CERT.json.gz --eta 481/4000000 --total 30999999999/1000000000 \
        --factors 101/100,102/100,105/100,11/10 --workers 3 --workdir DIR --out OUT.json
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from fractions import Fraction as F
from pathlib import Path

HERE = Path(__file__).resolve().parent


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("cert")
    ap.add_argument("--eta", required=True)
    ap.add_argument("--total", required=True)
    ap.add_argument("--factors", required=True)
    ap.add_argument("--workers", type=int, default=1)
    ap.add_argument("--workdir", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    work = Path(args.workdir)
    work.mkdir(parents=True, exist_ok=True)
    rungs: list[dict[str, object]] = []
    for name in args.factors.split(","):
        eta = F(args.eta) * F(name)
        tag = name.replace("/", "_")
        common = [args.cert, "--eta", str(eta), "--total", args.total, "--workers", str(args.workers), "--workdir", str(work / tag)]
        first = work / f"decide-{tag}.json"
        subprocess.run([sys.executable, "-I", str(HERE / "r1177_decide.py"), *common, "--bins", "all", "--out", str(first)], check=False, stdout=subprocess.DEVNULL)
        doc = json.loads(first.read_text())
        row: dict[str, object] = {"factor": name, "eta": str(eta), "side": doc["new_side"], "side_float": float(F(doc["new_side"])), "default_verdicts": doc["summary"]["verdicts"], "cpu_seconds": doc["cpu_seconds_total"]}
        refuted = [r for r in doc["records"] if r["verdict"] == "REFUTED_SQUARE"]
        refused = [str(r["key"]) for r in doc["records"] if r["verdict"] == "REFUSED_CORE"]
        other = [r["key"] for r in doc["records"] if r["verdict"] not in ("DECIDED", "VACUOUS", "REFUSED_CORE", "REFUTED_SQUARE")]
        if not refuted and refused:
            second = work / f"refine-{tag}.json"
            subprocess.run([sys.executable, "-I", str(HERE / "r1177_refine.py"), *common, "--parents", ",".join(refused), "--levels", "5", "--out", str(second)], check=False, stdout=subprocess.DEVNULL)
            fine = json.loads(second.read_text())
            row["refined_leaf_verdicts"] = fine["leaf_verdicts"]
            row["cpu_seconds"] = float(doc["cpu_seconds_total"]) + float(fine["cpu_seconds_total"])
            refuted = [r for r in fine["leaves"] if r["verdict"] == "REFUTED_SQUARE"]
            other += [r["key"] for r in fine["leaves"] if r["verdict"] not in ("DECIDED", "REFUTED_SQUARE")]
        if refuted:
            low = min(refuted, key=lambda r: float(r["square_witness"]["capture"]))
            row["status"] = "REFUTED"
            row["refuted_bins"] = len(refuted)
            row["least_square_witness"] = {"bin": low["bin"], **low["square_witness"]}
        else:
            row["status"] = "DECIDED" if not other else "NOT_DECIDED"
            row["undecided"] = len(other)
        rungs.append(row)
        sys.stdout.write(json.dumps({k: v for k, v in row.items() if k != "least_square_witness"}) + "\n")
        sys.stdout.flush()
    Path(args.out).write_text(json.dumps({"program": "r1177_ladder.py", "eta": args.eta, "total": args.total, "rungs": rungs}, indent=1) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
