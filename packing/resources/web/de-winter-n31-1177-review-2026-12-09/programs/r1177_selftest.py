"""Lane r1177: self-tests of the clean-room programs, on synthetic measures and T-232.

Run before the checker freeze, and never on the subject of the review.

    python3 r1177_selftest.py T232_CANDIDATE.json.gz WORKDIR OUT.json
"""

from __future__ import annotations

import random
import sys
from fractions import Fraction as F
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import r1177_axis  # noqa: E402
import r1177_common as rc  # noqa: E402
import r1177_cover  # noqa: E402
import r1177_decide as rd  # noqa: E402

FOLD_TARGET = F(41422, 100000)  # above sqrt 2 - 1


def check(results: list[dict[str, object]], name: str, ok: bool, **facts: object) -> None:
    results.append({"test": name, "ok": bool(ok), **facts})
    print(("ok   " if ok else "FAIL ") + name, facts if not ok else "")


def random_measure(rng: random.Random, count: int, side: F) -> list[rc.Rect]:
    rects: list[rc.Rect] = []
    for _ in range(count):
        x0 = F(rng.randrange(0, 5000), 1000)
        y0 = F(rng.randrange(0, 5000), 1000)
        w = F(rng.randrange(1, 900), 1000) if rng.random() < 0.7 else F(rng.randrange(1, 40), 100000)
        h = F(rng.randrange(1, 900), 1000) if rng.random() < 0.7 else F(rng.randrange(1, 40), 100000)
        x1, y1 = min(x0 + w, side), min(y0 + h, side)
        if x1 > x0 and y1 > y0:
            rects.append((x0, y0, x1, y1, F(rng.randrange(1, 4000), 1000 * count) / ((x1 - x0) * (y1 - y0)) / 30))
    return rects


def test_cover(results: list[dict[str, object]]) -> None:
    g = r1177_cover.gaps
    one = F(1)
    check(results, "cover: touching intervals leave no gap", g([(F(0), F(1, 2)), (F(1, 2), one)], F(0), one) == [])
    check(results, "cover: a gap is reported", g([(F(0), F(1, 3)), (F(1, 2), one)], F(0), one) == [(F(1, 3), F(1, 2))])
    check(results, "cover: a short start is reported", g([(F(1, 10), one)], F(0), one) == [(F(0), F(1, 10))])
    check(results, "cover: a short end is reported", g([(F(0), F(9, 10))], F(0), one) == [(F(9, 10), one)])
    check(results, "cover: no interval at all", g([], F(0), one) == [(F(0), one)])
    check(results, "cover: unsorted and nested input", g([(F(1, 2), one), (F(0), F(3, 4)), (F(1, 4), F(1, 3))], F(0), one) == [])
    eps = F(1, 10**30)
    check(results, "cover: a gap of 1e-30", g([(F(0), F(1, 2)), (F(1, 2) + eps, one)], F(0), one) == [(F(1, 2), F(1, 2) + eps)])


def test_bins(results: list[dict[str, object]]) -> None:
    step, last, core = F(1, 14300), 5924, F(99993, 100000)
    bins = rc.net_bins(step, last, core)
    live = [b for b in bins if rc.bin_premise(b)["meets_fold"] is True]
    check(results, "bins: only the last bin of T-366's declared net lies above the fold", [b.key for b in bins if b not in live] == [last])
    check(results, "bins: every other bin of that net meets the premise", all(rc.bin_premise(b)["ok"] is True for b in live))
    cover = r1177_cover.gaps([(b.a, b.b) for b in live], F(0), FOLD_TARGET)
    check(results, "bins: the net covers [0, 41422/100000]", cover == [])
    check(results, "bins: 41422/100000 is above the fold", not rc.below_fold(FOLD_TARGET) and rc.below_fold(F(41421, 100000)))
    bad = rc.net_bins(step, last, F(99994, 100000))
    check(results, "bins: core 99994/100000 fails the premise at every bin below 5000", not any(rc.bin_premise(b)["ok"] is True for b in bad[:5000]))
    without = [(b.a, b.b) for b in live if b.key != 3000]
    check(results, "bins: one bin removed leaves a gap", r1177_cover.gaps(without, F(0), FOLD_TARGET) == [(bins[3000].a, bins[3000].b)])
    sub = rc.split_bin(bins[7], 4, F(99998, 100000))
    check(results, "bins: a split covers its parent and meets the premise", r1177_cover.gaps([(b.a, b.b) for b in sub], bins[7].a, bins[7].b) == [] and all(rc.bin_premise(b)["ok"] is True for b in sub))
    check(results, "bins: rho(0) = 1/2 and rho rises to the fold", rc.rho(F(0)) == F(1, 2) and rc.rho(F(2, 10)) < rc.rho(F(4, 10)) < rc.RHO_CAP)
    check(results, "bins: RHO_CAP^2 > 1/2", rc.RHO_CAP * rc.RHO_CAP > F(1, 2))


def test_exact(results: list[dict[str, object]]) -> None:
    rects: list[rc.Rect] = [(F(1), F(1), F(4), F(4), F(7, 3))]
    core = F(9, 10)
    ok = all(rc.capture(rects, core, t, F(5, 2), F(5, 2)) == F(7, 3) * core * core for t in (F(0), F(1, 7), F(2, 5)))
    check(results, "exact: a core inside a uniform rectangle captures density times area", ok)
    half = rc.capture(rects, F(1), F(0), F(1), F(2))
    check(results, "exact: an axis square half outside captures half", half == F(7, 6))
    # a square at 45 degrees is not rational; at tangent 1/2 (cos 3/5, sin 4/5) the corner cut is known
    tri = rc.capture([(F(0), F(0), F(10), F(10), F(1))], F(1), F(1, 2), F(0), F(5))
    check(results, "exact: a rotated square centred on a wall captures half its area", tri == F(1, 2))
    check(results, "exact: inside_board is closed", rc.inside_board(F(1), F(0), F(1, 2), F(1, 2), F(0), F(6)) and not rc.inside_board(F(1), F(1, 2), F(1, 2), F(1, 2), F(0), F(6)))


def test_bnb(results: list[dict[str, object]], workdir: Path) -> None:
    rng = random.Random(1177)
    side, eta = F(6), F(1, 5000)
    rects = random_measure(rng, 300, side)
    dec = rd.Decider(rects, side, eta, workdir)
    bins = [rc.Bin(1, F(1, 100), F(3, 100), F(2, 100), F(95, 100)), rc.Bin(2, F(39, 100), F(41, 100), F(40, 100), F(95, 100))]
    worst_e, worst_b, worst_est, count = 0.0, 0.0, 0.0, 0
    for b in bins:
        xlo, xhi, ylo, yhi = rc.strip(b, side, eta)
        for _ in range(12):
            wx = float(xhi - xlo) * rng.choice([1.0, 0.3, 0.05])
            wy = rng.choice([0.2, 0.02, 0.002, 0.0002])
            xa = float(xlo) + rng.random() * (float(xhi - xlo) - wx)
            ya = float(ylo) + rng.random() * (float(yhi - ylo) - wy)
            ebound, bound = dec.box_bound(b, (xa, xa + wx, ya, ya + wy), 8)
            for _ in range(6):
                px, py = xa + rng.random() * wx, ya + rng.random() * wy
                value = float(dec.exact(b.core, b.node, F(px), F(py)))
                est = dec.estimate(b, px, py)
                worst_e = max(worst_e, ebound - value)
                worst_b = max(worst_b, bound - value)
                worst_est = max(worst_est, abs(est - value) if est > value else 0.0)
                if est > value + 1e-12 or value - est > 1e-9:
                    worst_est = max(worst_est, 1.0)
                count += 1
    check(results, "bnb: no box bound exceeds an exact capture inside the box", worst_e <= 0 and worst_b <= 0, poses=count, worst=[worst_e, worst_b])
    check(results, "bnb: the estimate is a lower bound within 1e-9 of the exact capture", worst_est <= 0, worst=worst_est)


def test_rounding(results: list[dict[str, object]], workdir: Path) -> None:
    side, eta, core = F(6), F(1, 1000), F(99993, 100000)
    b = rc.Bin(1200, F(1199, 14300) + F(1, 28600), F(1200, 14300) + F(1, 28600), F(1200, 14300), core)
    outcomes: dict[str, object] = {}
    for name, dens in (
        ("above", (1 + F(1, 10**4)) / (core * core)),
        ("exactly_one", 1 / (core * core)),
        ("core_below", (1 - F(1, 10**6)) / (core * core)),
        ("square_below", F(99, 100)),
    ):
        dec = rd.Decider([(F(0), F(0), F(8), F(8), dens)], side, eta, workdir)
        rec = dec.decide([b], maxboxes=200000)[0]
        outcomes[name] = rec["verdict"]
    expected = {"above": "DECIDED", "exactly_one": "UNDECIDED", "core_below": "REFUSED_CORE", "square_below": "REFUTED_SQUARE"}
    check(results, "rounding: uniform densities around the threshold get the four verdicts", outcomes == expected, outcomes=outcomes)
    bad = rc.Bin(1200, b.a, b.b, b.node, F(99994, 100000))
    dec = rd.Decider([(F(0), F(0), F(8), F(8), F(2))], side, eta, workdir)
    check(results, "rounding: a bin with a false premise is not searched", dec.decide([bad])[0]["verdict"] == "PREMISE_FAIL")


def test_axis(results: list[dict[str, object]], workdir: Path) -> None:
    rng = random.Random(71)
    side, eta, core = F(6), F(1, 400), F(97, 100)
    rects = random_measure(rng, 400, side)
    b = rc.Bin(0, F(0), F(1, 200), F(0), core)
    box = rc.strip(b, side, eta)
    low = r1177_axis.decide_axis(rects, core, box, F(0))
    least = F(str(low["least_pose_exact"]))
    ok = low["verdict"] == "DECIDED"
    for _ in range(300):
        x = box[0] + (box[1] - box[0]) * F(rng.randrange(0, 10**6), 10**6)
        y = box[2] + (box[3] - box[2]) * F(rng.randrange(0, 10**6), 10**6)
        ok = ok and rc.capture(rects, core, F(0), x, y) >= least
    check(results, "axis: no random centre captures less than the least vertex", ok, least=float(least))
    at = r1177_axis.decide_axis(rects, core, box, least)
    above = r1177_axis.decide_axis(rects, core, box, least + F(1, 10**12))
    check(results, "axis: threshold at the minimum decides, just above it refuses", at["verdict"] == "DECIDED" and above["verdict"] == "REFUSED_CORE", verdicts=[at["verdict"], above["verdict"]])
    dec = rd.Decider(rects, side, eta, workdir)
    rec = dec.decide([b], threshold=least + F(1, 10**12))[0]
    check(results, "axis: the driver routes node 0 and reports a refusal", rec["verdict"] in ("REFUSED_CORE", "REFUTED_SQUARE"), verdict=rec["verdict"])


def test_t232(results: list[dict[str, object]], candidate: str, workdir: Path) -> None:
    cert = rc.load(candidate)
    assert cert.step is not None and cert.last is not None
    prem = rc.measure_premises(cert)
    check(results, "t232: the retained candidate's measure premises hold", prem["ok"] is True, total=prem["total_mass"])
    bins = rc.net_bins(cert.step, cert.last, cert.core)
    check(results, "t232: every bin of its net meets the premise", all(rc.bin_premise(b)["ok"] is True for b in bins))
    dec = rd.Decider(rc.expand(cert), cert.side, F(0), workdir)
    chosen = [bins[k] for k in (0, 1, 700, 1400, cert.last)]
    recs = dec.decide(chosen, workers=2, maxcpu=600.0, poses=3)
    check(results, "t232: at eta = 0 the wall strips lie in T-232's verified domain and are decided", all(r["verdict"] == "DECIDED" for r in recs), records=[{k: r.get(k) for k in ("key", "verdict", "boxes", "cpu", "least_accepted_bound", "least_pose_capture")} for r in recs])
    mutant = rd.Decider(rc.expand(rc.scaled_masses(cert, F(99, 100))), cert.side, F(0), workdir)
    recs = mutant.decide(chosen, workers=2, maxcpu=600.0)
    check(results, "t232: the 99/100 mutant is refused at each of them", all(r["verdict"] in ("REFUSED_CORE", "REFUTED_SQUARE") for r in recs), verdicts=[r["verdict"] for r in recs])


def main() -> int:
    candidate, workdir, out = sys.argv[1], Path(sys.argv[2]), sys.argv[3]
    results: list[dict[str, object]] = []
    test_cover(results)
    test_bins(results)
    test_exact(results)
    test_bnb(results, workdir)
    test_rounding(results, workdir)
    test_axis(results, workdir)
    test_t232(results, candidate, workdir)
    ok = all(r["ok"] for r in results)
    rc.dump({"program": "r1177_selftest.py", "ok": ok, "tests": len(results), "results": results}, out)
    print("SELFTEST_OK" if ok else "SELFTEST_FAIL", len(results))
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
