"""Lane r1112: bracket each direction's least capture.

For a rotated direction the branch and bound runs in minimize mode: its threshold starts
at U - TAU, where U is the exact capture at the least pose an earlier decision receipt
found, and follows the least estimate down, so on completion every centre of the domain
captures at least the final threshold (the lower end). The upper end is the exact
capture at the least pose the search saw. Direction 0's minimum is exact (r1112_axis).

    python3 r1112_margins.py CERT.json.gz DECIDE.json [DECIDE.json ...] --tau 1/100000 \
        --directions a-b --out OUT.json
"""

from __future__ import annotations

import argparse
import json
import resource
import sys
import tempfile
import time
from fractions import Fraction as F
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import r1112_common as rc  # noqa: E402
from r1112_decide import Decider, parse_directions  # noqa: E402


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("cert")
    ap.add_argument("receipts", nargs="+")
    ap.add_argument("--tau", default="1/100000")
    ap.add_argument("--directions", default="all")
    ap.add_argument("--kmax", type=int, default=16)
    ap.add_argument("--maxboxes", type=int, default=20_000_000)
    ap.add_argument("--workers", type=int, default=1)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    started = time.time()
    cert = rc.load(args.cert)
    assert cert.last is not None
    tau = F(args.tau)
    wanted = set(parse_directions(args.directions, cert.last))
    upper: dict[int, F] = {}
    exact0: dict[str, object] | None = None
    for path in args.receipts:
        doc = json.loads(Path(path).read_text())
        if doc["certificate"]["sha256"] != cert.raw_sha256:
            raise SystemExit(f"{path} is a receipt of another certificate")
        for rec in doc["records"]:
            r = int(rec["r"])
            if r not in wanted or "least_pose_exact" not in rec:
                continue
            value = F(rec["least_pose_exact"])
            if r not in upper or value < upper[r]:
                upper[r] = value
            if r == 0 and rec.get("exact_minimum_proved"):
                exact0 = rec
    with tempfile.TemporaryDirectory() as tmp:
        decider = Decider(cert, Path(tmp))
        got = decider.minimize(
            {r: upper[r] - tau for r in upper if r >= 1}, tau,
            kmax=args.kmax, maxboxes=args.maxboxes, workers=args.workers,
        )  # fmt: skip
    rows: list[dict[str, object]] = []
    if exact0 is not None:
        value = F(str(exact0["least_pose_exact"]))
        rows.append(
            {"r": 0, "complete": True, "lower": float(value), "upper": float(value),
             "upper_exact": exact0["least_pose_exact"], "pose": exact0["least_pose"], "exact": True}
        )  # fmt: skip
    for row in got:
        r = int(str(row["r"]))
        if "upper" not in row or F(str(row["upper_exact"])) > upper[r]:
            row["upper"], row["upper_exact"] = float(upper[r]), f"{upper[r].numerator}/{upper[r].denominator}"
            row["pose"] = None
        rows.append(row)
    done = [row for row in rows if row["complete"]]
    usage = resource.getrusage(resource.RUSAGE_CHILDREN), resource.getrusage(resource.RUSAGE_SELF)
    doc = {
        "program": "r1112_margins.py",
        "certificate": {"path": args.cert, "sha256": cert.raw_sha256},
        "tau": args.tau,
        "directions": len(rows),
        "complete": len(done),
        "incomplete": [row["r"] for row in rows if not row["complete"]],
        "boxes": sum(int(str(row.get("boxes", 0))) for row in rows),
        "cpu_seconds_total": round(sum(u.ru_utime + u.ru_stime for u in usage), 1),
        "wall_seconds": round(time.time() - started, 1),
    }
    if done:
        lo = min(done, key=lambda row: float(str(row["lower"])))
        up = min(rows, key=lambda row: float(str(row["upper"])))
        hi = max(rows, key=lambda row: float(str(row["upper"])))
        wide = max(done, key=lambda row: float(str(row["upper"])) - float(str(row["lower"])))
        doc["least_lower_end"] = [lo["lower"], lo["r"]]
        doc["least_upper_end"] = [up["upper"], up["r"], up["pose"]]
        doc["greatest_upper_end"] = [hi["upper"], hi["r"]]
        doc["widest_bracket"] = [float(str(wide["upper"])) - float(str(wide["lower"])), wide["r"]]
    doc["rows"] = rows
    Path(args.out).write_text(json.dumps(doc, indent=1) + "\n")
    print(json.dumps({k: v for k, v in doc.items() if k != "rows"})[:900])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
