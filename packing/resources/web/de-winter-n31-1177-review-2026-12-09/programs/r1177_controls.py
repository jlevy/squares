"""Lane r1177: the controls of controls-plan.json that this lane's own programs run.

    python3 r1177_controls.py CERT.json.gz --eta 481/4000000 --total 30999999999/1000000000 \
        --main MAIN.json --focus 0,1674,2962,5923 --workdir DIR --out OUT.json

MAIN.json is a finished r1177_decide.py receipt for the subject; its least exact core
pose fixes the place the sharp controls K3b and K3c aim at. K2b (the source's interval
list) and K5 (the unscaled field, a plain r1177_decide.py run) are run separately.
"""

from __future__ import annotations

import argparse
import json
import resource
import sys
import time
from dataclasses import replace
from fractions import Fraction as F
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import r1177_common as rc  # noqa: E402
import r1177_cover  # noqa: E402
import r1177_decide as rd  # noqa: E402

REFUSALS = ("REFUSED_CORE", "REFUTED_SQUARE")
KEEP = ("key", "bin", "verdict", "boxes", "cpu", "least_accepted_bound", "witness", "witness_capture", "witness_exact", "square_witness", "squares_tried", "why", "least_pose_capture")
FOLD_TARGET = F(41422, 100000)


def brief(records: list[dict[str, object]]) -> list[dict[str, object]]:
    return [{k: r[k] for k in KEEP if k in r} for r in records]


def grid_cells(rects: list[rc.Rect], side: F) -> dict[str, object]:
    """K4: the 36 cells of the 6 x 6 grid in the board of side 6 around K, exact captures."""
    eta6 = (6 - side) / 2
    values = [rc.capture(rects, F(1), F(0), -eta6 + i + F(1, 2), -eta6 + j + F(1, 2)) for i in range(6) for j in range(6)]
    total = sum(values, F(0))
    return {
        "eta": rc.tok(eta6),
        "captures": [float(v) for v in values],
        "below_one": sum(1 for v in values if v < 1),
        "least_exact": rc.tok(min(values)),
        "sum": float(total),
        "sum_exact": rc.tok(total),
    }


def row_shares(cert: rc.Cert, core: F, t: F, x: F, y: F) -> list[F]:
    """Per row of the certificate, what its eight images give the square at the pose."""
    out: list[F] = []
    for row in cert.rows:
        one = replace(cert, rows=(row,), total_mass=row[4])
        out.append(rc.capture(rc.expand(one), core, t, x, y))
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("cert")
    ap.add_argument("--eta", required=True)
    ap.add_argument("--total", required=True)
    ap.add_argument("--main", required=True)
    ap.add_argument("--focus", required=True)
    ap.add_argument("--workdir", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--maxcpu", type=float, default=600.0)
    args = ap.parse_args()
    started = time.time()
    work = Path(args.workdir)
    cert = rc.load(args.cert)
    assert cert.step is not None and cert.last is not None
    eta = F(args.eta)
    field = rc.scaled_masses(cert, F(args.total) / cert.total_mass)
    rects = rc.expand(field)
    bins = rc.net_bins(cert.step, cert.last, cert.core)
    live = [b for b in bins if rc.bin_premise(b)["meets_fold"] is True]
    focus = [bins[int(k)] for k in args.focus.split(",")]
    doc: dict[str, object] = {"program": "r1177_controls.py", "certificate_sha256": cert.raw_sha256, "eta": args.eta, "total": args.total, "focus": args.focus}

    # K6: a false premise is refused before any search
    bad = rc.net_bins(cert.step, cert.last, F(99994, 100000))
    got = rd.Decider(rects, cert.side, eta, work).decide([bad[1], bad[2000]])
    doc["K6"] = {"verdicts": [r["verdict"] for r in got], "pass": all(r["verdict"] == "PREMISE_FAIL" for r in got)}

    # K2a: one bin removed from this lane's cover
    k2a: list[dict[str, object]] = []
    for gone in (live[0].key, live[len(live) // 2].key, live[-1].key):
        found = r1177_cover.gaps([(b.a, b.b) for b in live if b.key != gone], F(0), FOLD_TARGET)
        k2a.append({"removed": gone, "gaps": [[rc.tok(a), rc.tok(b)] for a, b in found]})
    whole = r1177_cover.gaps([(b.a, b.b) for b in live], F(0), FOLD_TARGET)
    doc["K2a"] = {"whole_cover_gaps": len(whole), "removed": k2a, "pass": not whole and all(r["gaps"] for r in k2a)}

    # K3a: every mass times 99/100
    mutant = rc.expand(rc.scaled_masses(field, F(99, 100)))
    got = rd.Decider(mutant, cert.side, eta, work).decide(focus, workers=2, maxcpu=args.maxcpu)
    doc["K3a"] = {
        "records": brief(got),
        "pass": all(r["verdict"] in REFUSALS for r in got) and any(r["verdict"] == "REFUTED_SQUARE" for r in got),
    }

    # the place the sharp controls aim at: the least exact core pose of the main run
    main_doc = json.loads(Path(args.main).read_text())
    posed = [r for r in main_doc["records"] if "least_pose_exact" in r]
    low = min(posed, key=lambda r: F(r["least_pose_exact"]))
    b = bins[int(low["key"])]
    half = rc.rho(b.node)
    lo, hi = -eta, cert.side + eta
    px = rd.clamp(F(low["least_pose"][0]), lo + half, hi - half)
    py = rd.clamp(F(low["least_pose"][1]), lo + half, hi - half)
    m = rc.capture(rects, F(1), b.node, px, py)
    doc["sharp_place"] = {
        "key": b.key,
        "tangent": rc.tok(b.node),
        "centre": [rc.tok(px), rc.tok(py)],
        "core_capture_exact": low["least_pose_exact"],
        "unit_square_capture_exact": rc.tok(m),
        "unit_square_capture": float(m),
        "inside_new_board": rc.inside_board(F(1), b.node, px, py, lo, hi),
        "crosses_old_wall": px + half > cert.side,
    }
    tiny = F(1, 10**12)
    point = rc.Bin(b.key, b.node - tiny, b.node + tiny, b.node, 1 - F(1, 10**9))

    # K3b: every mass times (1 - 1e-7)/m, so that square captures exactly 1 - 1e-7
    f = (1 - F(1, 10**7)) / m
    sharp = rc.expand(rc.scaled_masses(field, f))
    got = rd.Decider(sharp, cert.side, eta, work).decide([point], maxcpu=args.maxcpu)
    doc["K3b"] = {"factor": float(f), "factor_exact": rc.tok(f), "records": brief(got), "pass": got[0]["verdict"] in REFUSALS}

    # K3c: the row giving that square the most has its mass halved
    shares = row_shares(field, F(1), b.node, px, py)
    top = max(range(len(shares)), key=lambda i: shares[i])
    rows = list(field.rows)
    r0 = rows[top]
    rows[top] = (r0[0], r0[1], r0[2], r0[3], r0[4] / 2)
    halved = rc.expand(replace(field, rows=tuple(rows)))
    got = rd.Decider(halved, cert.side, eta, work).decide([b, point], maxcpu=args.maxcpu)
    doc["K3c"] = {
        "row": top,
        "row_share_of_the_square": float(shares[top]),
        "square_after": float(m - shares[top] / 2),
        "records": brief(got),
        "pass": any(r["verdict"] in REFUSALS for r in got),
    }

    # K1: larger sides
    ladder = [("101/100", eta * F(101, 100)), ("11/10", eta * F(11, 10)), ("3/2", eta * F(3, 2)), ("2", eta * 2), ("4", eta * 4), ("16", eta * 16), ("side 6", (6 - cert.side) / 2)]
    keys = {x.key: x for x in [*focus, b]}
    rungs: list[dict[str, object]] = []
    for name, eta2 in ladder:
        got = rd.Decider(rects, cert.side, eta2, work).decide(list(keys.values()), workers=2, maxcpu=args.maxcpu)
        rungs.append({"rung": name, "eta": rc.tok(eta2), "side": rc.tok(cert.side + 2 * eta2), "side_float": float(cert.side + 2 * eta2), "records": brief(got)})
    first = next((r["rung"] for r in rungs if any(x["verdict"] == "REFUTED_SQUARE" for x in r["records"])), None)  # type: ignore[union-attr]
    last_ok = any(x["verdict"] == "REFUTED_SQUARE" for x in rungs[-1]["records"])  # type: ignore[union-attr]
    doc["K1"] = {"rungs": rungs, "first_rung_with_an_exact_square_witness": first, "pass": last_ok}

    # K4: a configuration that fits at side 6
    cells = grid_cells(rects, cert.side)
    doc["K4"] = {**cells, "total_mass": rc.tok(field.total_mass), "pass": int(str(cells["below_one"])) >= 6 and last_ok}

    usage = resource.getrusage(resource.RUSAGE_CHILDREN), resource.getrusage(resource.RUSAGE_SELF)
    doc["cpu_seconds_total"] = round(sum(u.ru_utime + u.ru_stime for u in usage), 1)
    doc["wall_seconds"] = round(time.time() - started, 1)
    doc["all_pass"] = all(doc[k]["pass"] for k in ("K1", "K2a", "K3a", "K3b", "K3c", "K4", "K6"))  # type: ignore[index]
    rc.dump(doc, args.out)
    print("CONTROLS_PASS" if doc["all_pass"] else "CONTROLS_NOT_ALL_PASS", {k: doc[k]["pass"] for k in ("K1", "K2a", "K3a", "K3b", "K3c", "K4", "K6")})  # type: ignore[index]
    return 0 if doc["all_pass"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
