"""Lane r1177: split the bins the default core cannot decide, and decide the pieces.

Written AFTER the checker freeze (it is not in frozen/checker-frozen-digests.txt), when
the first run on the subject showed that the core 99993/100000 of T-366's net is refused
on 457 bins although the unit squares there capture more than 1. It only orchestrates
the frozen modules: every piece is an r1177_common.Bin whose premise the frozen
r1177_decide.Decider checks, and the pieces of a parent are shown to cover it by the
frozen r1177_cover.gaps.

A parent bin [a, b] is cut into `parts` equal pieces, each with its midpoint as node and
core 1 - (its width); a piece that is refused as a core is cut into `factor` pieces in
turn, up to `levels` rounds. For width w and node the midpoint, z <= w/2 and the core
1 - w meets the premise, since (1 - 2z)(1 + 2z - z^2) < 1 + z^2.

    python3 r1177_refine.py CERT.json.gz --eta 481/4000000 --total 30999999999/1000000000 \
        --parents 0-71,178-345,800-1016 --parts 16 --factor 4 --levels 4 \
        --workers 3 --workdir DIR --out OUT.json
"""

from __future__ import annotations

import argparse
import json
import resource
import sys
import time
from fractions import Fraction as F
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import r1177_common as rc  # noqa: E402
import r1177_cover  # noqa: E402
import r1177_decide as rd  # noqa: E402

KEEP = ("verdict", "boxes", "cpu", "maxdepth", "least_accepted_bound", "least_estimate", "least_estimate_at", "witness_capture", "witness", "square_witness", "squares_tried", "why", "least_pose", "least_pose_capture", "least_pose_exact")


def pieces(a: F, b: F, parts: int) -> list[tuple[F, F]]:
    width = (b - a) / parts
    return [(a + i * width, a + (i + 1) * width) for i in range(parts)]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("cert")
    ap.add_argument("--eta", required=True)
    ap.add_argument("--total", default="none")
    ap.add_argument("--parents", required=True)
    ap.add_argument("--parts", type=int, default=16)
    ap.add_argument("--factor", type=int, default=4)
    ap.add_argument("--levels", type=int, default=4)
    ap.add_argument("--workers", type=int, default=1)
    ap.add_argument("--maxcpu", type=float, default=300.0)
    ap.add_argument("--poses", type=int, default=0)
    ap.add_argument("--workdir", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    started = time.time()
    cert = rc.load(args.cert)
    assert cert.step is not None and cert.last is not None
    factor = F(1) if args.total == "none" else F(args.total) / cert.total_mass
    field = rc.scaled_masses(cert, factor)
    eta = F(args.eta)
    net = rc.net_bins(cert.step, cert.last, cert.core)
    parents = [net[k] for k in rd.parse_keys(args.parents, cert.last)]
    decider = rd.Decider(rc.expand(field), cert.side, eta, Path(args.workdir))

    # every piece: key -> (parent, level, bin); a piece that was cut further is dropped from the leaves
    counter = 0
    info: dict[int, tuple[int, int, rc.Bin]] = {}
    todo: list[int] = []
    for p in parents:
        for lo, hi in pieces(p.a, p.b, args.parts):
            info[counter] = (p.key, 1, rc.Bin(counter, lo, hi, (lo + hi) / 2, 1 - (hi - lo)))
            todo.append(counter)
            counter += 1
    leaves: dict[int, dict[str, object]] = {}
    rounds: list[dict[str, object]] = []
    for level in range(1, args.levels + 1):
        if not todo:
            break
        recs = decider.decide([info[k][2] for k in todo], workers=args.workers, maxcpu=args.maxcpu, poses=args.poses)
        nxt: list[int] = []
        tally: dict[str, int] = {}
        for k, rec in zip(todo, recs, strict=True):
            verdict = str(rec["verdict"])
            tally[verdict] = tally.get(verdict, 0) + 1
            parent, _, b = info[k]
            if verdict == "REFUSED_CORE" and level < args.levels:
                for lo, hi in pieces(b.a, b.b, args.factor):
                    info[counter] = (parent, level + 1, rc.Bin(counter, lo, hi, (lo + hi) / 2, 1 - (hi - lo)))
                    nxt.append(counter)
                    counter += 1
            else:
                row: dict[str, object] = {"key": k, "parent": parent, "level": level, "bin": [rc.tok(b.a), rc.tok(b.b), rc.tok(b.node), rc.tok(b.core)]}
                row.update({name: rec[name] for name in KEEP if name in rec})
                leaves[k] = row
        rounds.append({"level": level, "bins": len(todo), "verdicts": tally, "wall_seconds": round(time.time() - started, 1)})
        print(json.dumps(rounds[-1]), flush=True)
        todo = nxt

    # the leaves of each parent cover it, exactly
    by_parent: dict[int, list[dict[str, object]]] = {}
    for row in leaves.values():
        by_parent.setdefault(int(str(row["parent"])), []).append(row)
    parent_rows: list[dict[str, object]] = []
    for p in parents:
        rows = by_parent.get(p.key, [])
        spans = [(info[int(str(r["key"]))][2].a, info[int(str(r["key"]))][2].b) for r in rows]
        found = r1177_cover.gaps(spans, p.a, p.b)
        verdicts = sorted({str(r["verdict"]) for r in rows})
        parent_rows.append(
            {
                "parent": p.key,
                "span": [rc.tok(p.a), rc.tok(p.b)],
                "leaves": len(rows),
                "deepest_level": max((int(str(r["level"])) for r in rows), default=0),
                "leaf_verdicts": verdicts,
                "cover_gaps": len(found),
                "decided": verdicts == ["DECIDED"] and not found,
            }
        )
    tally_all: dict[str, int] = {}
    for row in leaves.values():
        tally_all[str(row["verdict"])] = tally_all.get(str(row["verdict"]), 0) + 1
    decided = [r for r in leaves.values() if r["verdict"] == "DECIDED"]
    usage = resource.getrusage(resource.RUSAGE_CHILDREN), resource.getrusage(resource.RUSAGE_SELF)
    doc: dict[str, object] = {
        "program": "r1177_refine.py",
        "certificate": {"path": args.cert, "sha256": cert.raw_sha256},
        "old_side": rc.tok(cert.side),
        "eta": rc.tok(eta),
        "new_side": rc.tok(cert.side + 2 * eta),
        "mass_factor_applied": rc.tok(factor),
        "total_mass": rc.tok(field.total_mass),
        "parents_requested": args.parents,
        "parts": args.parts,
        "factor": args.factor,
        "levels": args.levels,
        "rounds": rounds,
        "leaf_verdicts": tally_all,
        "parents": len(parents),
        "parents_decided": sum(1 for r in parent_rows if r["decided"]),
        "parents_not_decided": [r["parent"] for r in parent_rows if not r["decided"]],
        "boxes": sum(int(str(r.get("boxes", 0))) for r in leaves.values()),
        "least_accepted_bound": min((float(str(r["least_accepted_bound"])) for r in decided), default=None),
        "least_estimate": min((float(str(r["least_estimate"])) for r in decided if "least_estimate" in r), default=None),
        "cpu_seconds_total": round(sum(u.ru_utime + u.ru_stime for u in usage), 1),
        "wall_seconds": round(time.time() - started, 1),
        "parent_rows": parent_rows,
        "leaves": [leaves[k] for k in sorted(leaves)],
    }
    refuted = [r for r in leaves.values() if r["verdict"] == "REFUTED_SQUARE"]
    doc["status"] = "REFUTED" if refuted else "DECIDED" if all(r["decided"] for r in parent_rows) else "NOT_DECIDED"
    rc.dump(doc, args.out)
    print(doc["status"], json.dumps({k: doc[k] for k in ("leaf_verdicts", "parents", "parents_decided", "boxes", "least_accepted_bound", "least_estimate", "cpu_seconds_total")}))
    return 0 if doc["status"] == "DECIDED" else 1


if __name__ == "__main__":
    raise SystemExit(main())
