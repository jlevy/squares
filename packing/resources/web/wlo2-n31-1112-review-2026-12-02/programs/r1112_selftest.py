"""Lane r1112: self-test of the clean-room programs on synthetic measures (control T0).

Nothing here reads the certificate under review. The checks:

  closed forms   the exact evaluator against areas known in closed form (a core inside
                 one rectangle, cut by a half-plane, cut by a quadrant, at tangents 0,
                 1/2 and 1/3), and a uniform measure whose capture is 21/20 everywhere
  estimate       the C estimate against the exact evaluator at random poses of a random
                 measure with thin dense rectangles: never above it, within 1e-9 of it
  box bounds     the C bound of random boxes (2, 8 and 16 pieces) against the exact
                 capture at centres sampled in each box: never above any of them
  deciders       the uniform measure decided at every direction and its 0.999 copy
                 refused exactly at every direction, axis included; the random measure
                 decided below its least sampled capture and refused just above it
  minimize       the minimize mode's bracket on the uniform and the random measure

    python3 r1112_selftest.py --out ../out/selftest.json
"""

from __future__ import annotations

import argparse
import json
import random
import sys
import tempfile
from dataclasses import replace
from fractions import Fraction as F
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import r1112_common as rc  # noqa: E402
from r1112_decide import Decider, job_prefix  # noqa: E402


def uniform_cert() -> rc.Cert:
    side, core = F(3), F(99, 100)
    mass = F(21, 20) * side * side / (core * core)
    return rc.Cert(
        n=10, side=side, core=core, step=F(1, 200), last=83, total_mass=mass,
        rows=((F(0), F(0), side, side, mass),), points=0, raw_sha256="", json_sha256="",
    )  # fmt: skip


def random_cert(seed: int) -> rc.Cert:
    rng = random.Random(seed)
    side = F(3)
    rows = [(F(0), F(0), side, side, F(8))]
    for _ in range(70):
        thin = rng.random() < 0.5
        w = F(rng.randint(1, 2000), 10**6) if thin else F(rng.randint(5, 150), 100)
        hgt = F(rng.randint(5, 150), 100) if thin else F(rng.randint(1, 60), 100)
        if rng.random() < 0.5:
            w, hgt = hgt, w
        x0 = F(rng.randint(0, 10**6), 10**6) * (side - w)
        y0 = F(rng.randint(0, 10**6), 10**6) * (side - hgt)
        rows.append((x0, y0, x0 + w, y0 + hgt, F(rng.randint(1, 30), 1000)))
    total = sum((r[4] for r in rows), F(0))
    return rc.Cert(
        n=10, side=side, core=F(99, 100), step=F(1, 200), last=83, total_mass=total,
        rows=tuple(rows), points=0, raw_sha256="", json_sha256="",
    )  # fmt: skip


def closed_forms() -> list[dict[str, object]]:
    out = []
    core = F(99, 100)
    cx, cy = F(7, 3), F(5, 2)
    for t in (F(0), F(1, 2), F(1, 3)):
        cases = {
            "inside one rectangle": ((F(0), F(0), F(10), F(10), F(3)), 3 * core * core),
            "half-plane through the centre": ((cx, F(-10), F(20), F(20), F(2)), core * core),
            "quadrant at the centre": ((cx, cy, F(20), F(20), F(4)), core * core),
            "disjoint": ((F(9), F(9), F(10), F(10), F(1)), F(0)),
        }
        for name, (rect, want) in cases.items():
            got = rc.capture([rect], core, t, cx, cy)
            out.append({"check": f"closed form, t = {t}: {name}", "ok": got == want})
    cert = uniform_cert()
    rects = rc.expand(cert)
    ok = len(rects) == 1 and all(
        rc.capture(rects, cert.core, rc.tangent(cert, r), F(3, 2) + F(k, 7), F(2)) == F(21, 20)
        for r in (0, 1, 40, 83)
        for k in (0, 1, 2)
    )
    out.append({"check": "uniform measure captures 21/20 exactly; eight images merge to one", "ok": ok})
    prem = rc.premises(cert)
    out.append({"check": "uniform certificate's premises hold", "ok": prem["ok"] is True})
    bad = rc.premises(replace(cert, core=F(999, 1000)))
    out.append({"check": "B = 999/1000 on step 1/200 fails N0 (b)", "ok": bad["ok"] is False and bad["N0b"] is False})
    short = rc.premises(replace(cert, last=82))
    out.append({"check": "last = 82 fails N0 (c)", "ok": short["ok"] is False and short["N0c"] is False})
    return out


def estimate_checks(dec: Decider, rng: random.Random) -> dict[str, object]:
    cert = dec.cert
    worst_above, worst_gap = 0.0, 0.0
    count = 0
    for r in (1, 2, 40, 83):
        _, _, lo, hi = job_prefix(cert, r)
        for _ in range(12):
            x = float(lo) + rng.random() * float(hi - lo)
            y = float(lo) + rng.random() * float(hi - lo)
            est = dec.estimate(r, x, y)
            exact = dec.exact(r, F(x), F(y))
            worst_above = max(worst_above, est - float(exact))
            worst_gap = max(worst_gap, float(exact) - est)
            if F(est) > exact:
                worst_above = max(worst_above, 1.0)
            count += 1
    return {
        "check": "C estimate never above the exact capture and within 1e-9 of it",
        "poses": count,
        "largest_shortfall": worst_gap,
        "ok": worst_above <= 0.0 and worst_gap < 1e-9,
    }


def box_checks(dec: Decider, rng: random.Random) -> dict[str, object]:
    cert = dec.cert
    violations = 0
    boxes = 0
    tight = []
    for r in (1, 40, 83):
        _, _, lo, hi = job_prefix(cert, r)
        for size in (0.2, 0.05, 0.01, 0.002, 0.0003, 0.00002):
            for _ in range(4):
                xa = float(lo) + rng.random() * (float(hi - lo) - size)
                ya = float(lo) + rng.random() * (float(hi - lo) - size)
                wy = size * rng.choice([1.0, 0.5, 0.125])
                box = (xa, xa + size, ya, ya + wy)
                bounds = [dec.box_bound(r, box, k) for k in (2, 8, 16)]
                pts = [(box[0], box[2]), (box[1], box[2]), (box[0], box[3]), (box[1], box[3])]
                pts += [
                    (xa + rng.random() * size, ya + rng.random() * wy) for _ in range(8)
                ]
                least = min(dec.exact(r, F(x), F(y)) for x, y in pts)
                boxes += 1
                for ebound, bound in bounds:
                    if F(bound) > least or F(ebound) > least or ebound > bound * (1 + 1e-12):
                        violations += 1
                tight.append((size, float(least) - bounds[2][1], float(least) - bounds[0][0]))
    by_size: dict[str, list[float]] = {}
    for size, gap16, gap_e in tight:
        cur = by_size.setdefault(str(size), [0.0, 0.0])
        cur[0] = max(cur[0], gap16)
        cur[1] = max(cur[1], gap_e)
    return {
        "check": "box bounds (erosion alone, and with 2, 8, 16 pieces) never above a sampled exact capture",
        "boxes": boxes,
        "violations": violations,
        "largest_gap_by_box_size [16 pieces, erosion alone]": by_size,
        "ok": violations == 0,
    }


def decider_checks(tmp: Path) -> list[dict[str, object]]:
    out = []
    cert = uniform_cert()
    dec = Decider(cert, tmp)
    recs = dec.decide(list(range(84)), workers=2)
    out.append(
        {
            "check": "uniform measure: all 84 directions DECIDED, axis minimum exactly 21/20",
            "ok": all(r["verdict"] == "DECIDED" for r in recs) and recs[0]["least_pose_exact"] == "21/20",
        }
    )
    low = rc.scaled_masses(cert, F(999, 1050))
    recs = Decider(low, tmp).decide(list(range(84)), workers=2)
    out.append(
        {
            "check": "uniform measure at capture 999/1000: all 84 directions REFUSED_EXACT with witness 999/1000",
            "ok": all(r["verdict"] == "REFUSED_EXACT" and r["witness_exact"] == "999/1000" for r in recs),
        }
    )
    just = rc.scaled_masses(cert, F(10001, 10500))
    recs = Decider(just, tmp).decide([0, 1, 40, 83], workers=2)
    out.append(
        {
            "check": "uniform measure at capture 1 + 1e-4: DECIDED (a bound that loses 1e-4 would fail)",
            "ok": all(r["verdict"] == "DECIDED" for r in recs),
        }
    )
    below = rc.scaled_masses(cert, F(999999, 1050000))
    recs = Decider(below, tmp).decide([0, 1, 40, 83], workers=2)
    out.append(
        {
            "check": "uniform measure at capture 1 - 1e-6: REFUSED_EXACT",
            "ok": all(r["verdict"] == "REFUSED_EXACT" for r in recs),
        }
    )
    rnd = random_cert(1112)
    dec = Decider(rnd, tmp)
    rng = random.Random(7)
    out.append(estimate_checks(dec, rng))
    out.append(box_checks(dec, rng))
    for r in (1, 40, 83):
        scan = dec.scan([r], 400)[0]
        least = F(str(scan["exact"]))
        lowt = least - F(1, 20)
        hight = least + F(1, 10**6)
        d_low = dec.decide([r], threshold=lowt)[0]
        d_high = dec.decide([r], threshold=hight)[0]
        ok_low = d_low["verdict"] == "DECIDED" or (
            d_low["verdict"] == "REFUSED_EXACT" and F(str(d_low["witness_exact"])) < lowt
        )
        ok_high = d_high["verdict"] == "REFUSED_EXACT" and F(str(d_high["witness_exact"])) < hight
        out.append(
            {
                "check": f"random measure, r = {r}: consistent below the least scanned capture, refused just above it",
                "least_scanned": float(least),
                "below": d_low["verdict"],
                "boxes_below": d_low["boxes"],
                "above": d_high["verdict"],
                "ok": ok_low and ok_high,
            }
        )
    tau = F(1, 10**5)
    rows = dec.minimize({r: F(2) for r in (1, 40, 83)}, tau)
    scans = {r: F(str(dec.scan([r], 400)[0]["exact"])) for r in (1, 40, 83)}
    ok_min = all(
        row["complete"]
        and F(row["lower"]) <= F(str(row["upper_exact"])) <= scans[int(str(row["r"]))]
        and F(str(row["upper_exact"])) - F(row["lower"]) <= tau + F(1, 10**9)
        for row in rows
    )
    out.append(
        {
            "check": "random measure: minimize mode brackets the least capture within tau, not above the scan",
            "brackets": [[row["r"], row["lower"], row["upper"]] for row in rows],
            "ok": ok_min,
        }
    )
    wide = F(1, 1000)
    urows = Decider(cert, tmp).minimize({r: F(2) for r in (1, 83)}, wide)
    out.append(
        {
            "check": "uniform measure: minimize mode with tau = 1/1000 gives [21/20 - tau - 1e-9, 21/20]",
            "brackets": [[row["r"], row["lower"], row["upper"], row["boxes"]] for row in urows],
            "ok": all(
                row["complete"]
                and row["upper_exact"] == "21/20"
                and F(21, 20) - wide - F(1, 10**9) <= F(row["lower"]) <= F(21, 20)
                for row in urows
            ),
        }
    )
    axis = dec.decide([0], threshold=F(1, 100))[0]
    grid_ok = axis["verdict"] == "DECIDED" and axis["exact_minimum_proved"] is True
    least0 = F(str(axis["least_pose_exact"]))
    sample = min(
        dec.exact(0, F(3, 2) + F(i, 40), F(3, 2) + F(j, 40)) for i in range(0, 40, 3) for j in range(0, 40, 3)
    )
    out.append(
        {
            "check": "random measure, axis: exact vertex minimum proved and not above a 14 by 14 sample",
            "ok": grid_ok and least0 <= sample,
        }
    )
    refused = dec.decide([0], threshold=least0 + F(1, 10**9))[0]
    out.append({"check": "random measure, axis: refused 1e-9 above its exact minimum", "ok": refused["verdict"] == "REFUSED_EXACT"})
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    checks = closed_forms()
    with tempfile.TemporaryDirectory() as tmp:
        checks += decider_checks(Path(tmp))
    status = "SELFTEST_PASS" if all(c["ok"] for c in checks) else "SELFTEST_FAIL"
    Path(args.out).write_text(json.dumps({"program": "r1112_selftest.py", "status": status, "checks": checks}, indent=1) + "\n")
    print(status)
    for c in checks:
        if not c["ok"]:
            print("FAILED:", c)
    return 0 if status == "SELFTEST_PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
