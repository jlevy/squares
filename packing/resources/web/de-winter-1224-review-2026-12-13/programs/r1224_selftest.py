"""Lane r1224: self-tests K0a to K0h of controls-plan.json, on synthetic fields only.

Usage: python3 -I r1224_selftest.py WORKDIR OUT.json
Prints SELFTEST passed/total and writes every test's outcome to OUT.json.
"""

from __future__ import annotations

import gzip
import json
import math
import random
import subprocess
import sys
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import r1224_exact as rx  # noqa: E402
import r1224_field as rf  # noqa: E402
import r1224_rebuild as rb  # noqa: E402
import r1224_sample as rs  # noqa: E402

RESULTS: list[dict[str, object]] = []


def record(name: str, ok: bool, **detail: object) -> None:
    RESULTS.append({"test": name, "pass": bool(ok), **detail})


def field_doc(n: int, side: str, rows: list[tuple[str, str, str, str, str]], total: str | None = None) -> dict[str, object]:
    tot = total if total is not None else str(sum((Fraction(r[4]) for r in rows), Fraction(0)))
    return {"n": n, "L": side, "points": [], "total_mass": tot,
            "rectangles": [{"rectangle": [a, b, c, d], "mass": m} for a, b, c, d, m in rows]}


def parse(doc: dict[str, object]) -> rf.Field:
    return rf.parse_field(json.dumps(doc).encode())


def rand_q(rng: random.Random, lo: Fraction, hi: Fraction, den: int = 10**6) -> Fraction:
    return lo + (hi - lo) * Fraction(rng.randrange(0, den + 1), den)


def random_pose(rng: random.Random, side: Fraction, tmax: Fraction = Fraction(41, 100)) -> tuple[Fraction, Fraction, Fraction]:
    t = rand_q(rng, Fraction(0), tmax)
    h = rx.half_extent(t, Fraction(1))
    return rand_q(rng, h, side - h), rand_q(rng, h, side - h), t


def banded_field(rng: random.Random, side: Fraction, count: int) -> dict[str, object]:
    rows = []
    for _ in range(count):
        x0 = rand_q(rng, Fraction(0), side - 1)
        y0 = rand_q(rng, Fraction(0), side - 1)
        if rng.random() < 0.5:
            x1, y1 = x0 + rand_q(rng, Fraction(1, 100), Fraction(1)), y0 + rand_q(rng, Fraction(1, 10**4), Fraction(1, 50))
        else:
            x1, y1 = x0 + rand_q(rng, Fraction(1, 10**4), Fraction(1, 50)), y0 + rand_q(rng, Fraction(1, 100), Fraction(1))
        rows.append((str(x0), str(y0), str(min(x1, side)), str(min(y1, side)), str(rand_q(rng, Fraction(1, 1000), Fraction(1, 20)))))
    return field_doc(50, str(side), rows)


def main() -> int:
    work = Path(sys.argv[1])
    out = Path(sys.argv[2])
    work.mkdir(parents=True, exist_ok=True)
    rng = random.Random(20261213)

    # K0a: uniform field.
    f = parse(field_doc(4, "3", [("0", "0", "3", "3", "7/2")]))
    idx = rx.Index(rf.expand(f))
    vals = set()
    for _ in range(25):
        x, y, t = random_pose(rng, f.side)
        vals.add(rx.capture(idx, x, y, t, Fraction(1)))
    vals.add(rx.capture(idx, Fraction(1, 2), Fraction(5, 2), Fraction(0), Fraction(1)))
    record("K0a uniform field: every contained unit square captures 7/18", vals == {Fraction(7, 18)}, values=sorted(str(v) for v in vals))

    # K0b: whole, disjoint and partial rectangles.
    f = parse(field_doc(4, "4", [("2", "2", "21/10", "21/10", "1/8")]))  # four distinct images tile [19/10, 21/10]^2
    idx = rx.Index(rf.expand(f))
    whole = rx.capture(idx, Fraction(2), Fraction(2), Fraction(1, 10), Fraction(1))
    miss = rx.capture(idx, Fraction(1, 2), Fraction(1, 2), Fraction(1, 10), Fraction(1))
    record("K0b whole rectangle: full mass; disjoint: zero", whole == Fraction(1, 8) and miss == 0, whole=str(whole), disjoint=str(miss))

    # Float helper for K0b (partial) and K0f.
    exe = rs.compile_fcap(work)

    def float_eval(field: rf.Field, poses: list[tuple[Fraction, Fraction, Fraction]]) -> list[float]:
        rects = work / "selftest-rects.txt"
        rf.write_float_file(rf.expand(field), field.side, rects)
        cmds = "".join(f"eval {float(x)!r} {float(y)!r} {2 * math.atan(float(t))!r} 1\n" for x, y, t in poses)
        proc = subprocess.run([str(exe), str(rects)], input=cmds, capture_output=True, text=True, check=True)
        return [float(ln.split()[1]) for ln in proc.stdout.splitlines()]

    poses = []
    for _ in range(40):
        poses.append((rand_q(rng, Fraction(3, 2), Fraction(5, 2)), rand_q(rng, Fraction(3, 2), Fraction(5, 2)), rand_q(rng, Fraction(0), Fraction(41, 100))))
    ex = [rx.capture(idx, x, y, t, Fraction(1)) for x, y, t in poses]
    fl = float_eval(f, poses)
    dev = max(abs(float(a) - b) for a, b in zip(ex, fl, strict=True))
    record("K0b partial overlaps: exact equals float within 1e-12", dev < 1e-12, max_abs_difference=dev,
           partial=sum(1 for v in ex if 0 < v < Fraction(1, 8)))

    # K0c: a quarter turn of the tangent.
    side = Fraction(6)
    f = parse(banded_field(rng, side, 30))
    meas = rf.expand(f)
    idx = rx.Index(meas)
    ok = True
    for _ in range(12):
        x, y, t = random_pose(rng, side, Fraction(9, 10))
        t2 = (1 + t) / (1 - t)
        same_corners = set(rx.corners(x, y, t, Fraction(1))) == set(rx.corners(x, y, t2, Fraction(1)))
        same_value = rx.capture(idx, x, y, t, Fraction(1)) == rx.capture(idx, x, y, t2, Fraction(1))
        ok = ok and same_corners and same_value
    record("K0c tangent t and (1 + t)/(1 - t): same corners, same capture", ok)

    # K0d: the eight symmetries.
    maps = rf.symmetries(side)
    flips = {1, 2, 4, 7}
    ok = True
    worst = []
    for _ in range(6):
        x, y, t = random_pose(rng, side)
        base = rx.capture(idx, x, y, t, Fraction(1))
        for k, g in enumerate(maps):
            gx, gy = g(x, y)
            v = rx.capture(idx, gx, gy, -t if k in flips else t, Fraction(1))
            if v != base:
                ok = False
                worst.append((k, str(base), str(v)))
    prem = rf.measure_premises(f, meas)
    record("K0d capture invariant under the eight symmetries; expansion symmetric", ok and prem["symmetric_under_eight_maps"], mismatches=worst[:4])

    # K0e: refusals.
    good = field_doc(3, "2", [("0", "0", "1", "1", "1/2"), ("1/2", "1/4", "2", "3/4", "1")])
    cases = {}

    def refused(doc: object, raw: bytes | None = None) -> str:
        try:
            fld = rf.parse_field(raw if raw is not None else json.dumps(doc).encode())
        except rf.FieldError as exc:
            return f"parse: {exc}"
        p = rf.premises(fld)
        return "" if p["ok"] else "premises: " + ",".join(k for k in ("rows_outside_board", "rows_without_positive_area", "rows_without_positive_mass") if p[k]) + ("" if p["sum_equals_declared"] else " sum") + ("" if p["total_below_n"] else " total")

    cases["unmodified"] = refused(good)
    d = json.loads(json.dumps(good)); d["extra"] = 1; cases["unknown key"] = refused(d)
    d = json.loads(json.dumps(good)); del d["points"]; cases["missing key"] = refused(d)
    d = json.loads(json.dumps(good)); d["points"] = [["1", "1", "1/10"]]; cases["points"] = refused(d)
    d = json.loads(json.dumps(good)); d["rectangles"][0]["mass"] = "0"; d["total_mass"] = "1"; cases["zero mass"] = refused(d)
    d = json.loads(json.dumps(good)); d["rectangles"][0]["mass"] = "-1/2"; d["total_mass"] = "1/2"; cases["negative mass"] = refused(d)
    d = json.loads(json.dumps(good)); d["rectangles"][1]["rectangle"][2] = "1/2"; cases["zero width"] = refused(d)
    d = json.loads(json.dumps(good)); d["rectangles"][1]["rectangle"][2] = "2000000000000000000000000000001/1000000000000000000000000000000"; cases["outside board by 1e-30"] = refused(d)
    d = json.loads(json.dumps(good)); d["total_mass"] = "1500000000000000000000000000001/1000000000000000000000000000000"; cases["total off by 1e-30"] = refused(d)
    d = field_doc(2, "2", [("0", "0", "1", "1", "1"), ("1", "1", "2", "2", "1")]); cases["total not below n"] = refused(d)
    d = json.loads(json.dumps(good)); d["rectangles"][0]["mass"] = "0.5"; cases["decimal number"] = refused(d)
    d = json.loads(json.dumps(good)); d["rectangles"][0]["mass"] = "1/0"; cases["zero denominator"] = refused(d)
    d = json.loads(json.dumps(good)); d["rectangles"][0]["mass"] = 0.5; cases["JSON float"] = refused(d)
    cases["duplicate key"] = refused(None, b'{"n": 3, "n": 3, "L": "2", "points": [], "total_mass": "1", "rectangles": []}')
    ok = cases["unmodified"] == "" and all(v for k, v in cases.items() if k != "unmodified")
    record("K0e reader and premises refuse each malformed field", ok, cases=cases)

    # K0f: float against exact on a banded field.
    side = Fraction(7)
    f = parse(banded_field(rng, side, 120))
    idx = rx.Index(rf.expand(f))
    poses = [random_pose(rng, side) for _ in range(300)]
    ex = [rx.capture(idx, x, y, t, Fraction(1)) for x, y, t in poses]
    fl = float_eval(f, poses)
    dev = max(abs(float(a) - b) for a, b in zip(ex, fl, strict=True))
    record("K0f float evaluator within 1e-9 of exact on 300 poses", dev < 1e-9, max_abs_difference=dev, mean_capture=sum(fl) / len(fl))

    # K0g: the bin rule and the core lemma on sampled bins.
    ok = True
    refused_loose = True
    checked = 0
    for level in range(9):
        count = 296 * 4**level
        for index in sorted({0, 1, count // 2, count - 1, rng.randrange(count), rng.randrange(count)}):
            a, b = rx.bin_interval(level, index)
            m, z, core = rx.core_of_bin(a, b)
            ok = ok and rx.bin_rule(z, core)
            refused_loose = refused_loose and not rx.bin_rule(z, 1 - z)
            inner = rx.corners(Fraction(0), Fraction(0), m, core)
            for t in (a, b, m, rand_q(rng, a, b)):
                ok = ok and rx.contains((Fraction(0), Fraction(0)), t, Fraction(1), inner)
            checked += 1
    tmax = 296 * Fraction(7, 5000)
    above_fold = tmax * tmax + 2 * tmax - 1 > 0
    record("K0g bin rule holds, a core of 1 - z is refused, every core lies in every unit square of its bin, 296 bins reach past sqrt(2) - 1",
           ok and refused_loose and above_fold, bins=checked, tmax=str(tmax))

    # K0h: the 161/188 rebuild on a synthetic lifted field.
    side = Fraction(10)
    rows = [("0", "0", "10", "10", "1"), ("39/10", "1", "43/10", "2", "1/2"), ("4", "4", "6", "6", "1/4"), ("1", "1", "2", "2", "1/8")]
    lifted = parse(field_doc(3, "10", rows))
    t3, out_rows, info = rb.rebuild(lifted, Fraction(1, 1000))
    total = sum((r[4] for r in out_rows), Fraction(0))
    want_side = side + 4 * Fraction(3, 10000) + Fraction(1, 1000)
    pieces_inside = all(0 <= r[0] < r[2] <= t3 and 0 <= r[1] < r[3] <= t3 for r in out_rows)
    no_piece_in_gap = all(not (c < r[0] < c + w or c < r[2] < c + w) for r in out_rows
                          for c, w in [(Fraction(79, 20), Fraction(3, 10000))])
    record("K0h rebuild: total n - 1e-9, side T1 + 0.0012 + central gap, pieces inside and outside the gaps",
           total == 3 - Fraction(1, 10**9) and t3 == want_side and pieces_inside and no_piece_in_gap,
           rows=len(out_rows), side=str(t3))

    passed = sum(1 for r in RESULTS if r["pass"])
    out.write_text(json.dumps({"program": "r1224_selftest.py", "passed": passed, "total": len(RESULTS), "results": RESULTS}, indent=1) + "\n",
                   encoding="utf-8")
    print(f"SELFTEST {passed}/{len(RESULTS)}")
    for r in RESULTS:
        if not r["pass"]:
            print("FAILED", r["test"], json.dumps({k: v for k, v in r.items() if k not in ("test", "pass")})[:600])
    return 0 if passed == len(RESULTS) else 1


if __name__ == "__main__":
    sys.exit(main())
