"""Synthetic self-tests K0a-K0f of the clean-room programs (review of issue 1286).

Run before any download. Every test uses fields made here.
"""

from __future__ import annotations

import json
import random
import sys
from fractions import Fraction
from pathlib import Path
from typing import Any

from r1286_axis import AxisField, decide_band, half_extent, inner_half_width
from r1286_field import Field, Rect, centred_rects, premises
from r1286_probe import capture, cos_sin, square
from r1286_shrink import containment_trials, proved_side_bounds

F = Fraction


def brute_vertices(rects: list[Rect], a: Fraction, lo: Fraction, d: Fraction) -> Fraction:
    """Independent path: Fraction sums at every arrangement vertex, no tables."""
    fld = AxisField(rects)
    cxs = fld.candidates(fld.x_edges, a, lo, d)
    cys = fld.candidates(fld.y_edges, a, lo, d)
    best: Fraction | None = None
    for cx in cxs:
        for cy in cys:
            val = fld.exact_capture(cx, cy, a)
            best = val if best is None or val < best else best
    assert best is not None
    return best


def k0a() -> dict[str, Any]:
    frame, mass = F(3), F(18)
    rects = centred_rects(Field(2, frame, ((F(0), F(0), frame, frame, mass),), None, 0))
    fld = AxisField(rects)
    rho = mass / frame**2
    a = F(1, 2)
    inside = fld.decide(a, frame / 2 - a, quadrant=True)
    ok1 = F(inside["exact_min_at_evaluated"]) == rho
    d = F(31, 20) - a  # board of side 3.1: the square overhangs by 1/20
    wide = fld.decide(a, d, quadrant=True)
    ok2 = F(wide["exact_min_at_evaluated"]) == rho * (1 - F(1, 20)) ** 2
    return {"ok": ok1 and ok2, "inside": inside["exact_min_at_evaluated"], "wide": wide["exact_min_at_evaluated"]}


def random_rects(rng: random.Random, count: int, frame: int) -> list[Rect]:
    out: list[Rect] = []
    for _ in range(count):
        x0 = F(rng.randrange(0, frame * 40 - 1), 40)
        y0 = F(rng.randrange(0, frame * 40 - 1), 40)
        x1 = x0 + F(rng.randrange(1, frame * 40 - int(x0 * 40) + 1), 40)
        y1 = y0 + F(rng.randrange(1, frame * 40 - int(y0 * 40) + 1), 40)
        out.append((x0, y0, x1, y1, F(rng.randrange(1, 500), 97)))
    return out


def k0b() -> dict[str, Any]:
    rng = random.Random(12861)
    cases = 0
    worst_random_gap: Fraction | None = None
    worst_float_error = 0.0
    for trial in range(12):
        rows = (*random_rects(rng, 9, 3), (F(0), F(0), F(3), F(3), F(7, 3)))
        field = Field(5, F(3), rows, None, 0)
        symmetric = trial % 2 == 0
        if symmetric:
            rects = centred_rects(field)
        else:
            rects = [(x0 - F(3, 2), y0 - F(3, 2), x1 - F(3, 2), y1 - F(3, 2), m) for x0, y0, x1, y1, m in rows]
        fld = AxisField(rects)
        a = F(rng.randrange(20, 60), 113)
        d = F(rng.randrange(60, 130), 101)
        res = fld.decide(a, d, quadrant=symmetric)
        lo = F(0) if symmetric else -d
        brute = brute_vertices(rects, a, lo, d)
        cxs = fld.candidates(fld.x_edges, a, lo, d)
        cys = fld.candidates(fld.y_edges, a, lo, d)
        grid = fld.float_grid(cxs, cys, a)
        for i, cx in enumerate(cxs):
            for j, cy in enumerate(cys):
                err = abs(float(grid[i, j]) - float(fld.exact_capture(cx, cy, a)))
                worst_float_error = max(worst_float_error, err)
        if F(res["exact_min_at_evaluated"]) != brute or res["min_group_truncated"]:
            return {"ok": False, "trial": trial, "table": res["exact_min_at_evaluated"], "brute": str(brute)}
        if not symmetric:
            full = fld.decide(a, d, quadrant=False)
            assert F(full["exact_min_at_evaluated"]) == brute
        else:
            full = fld.decide(a, d, quadrant=False)
            if F(full["exact_min_at_evaluated"]) != brute:
                return {"ok": False, "trial": trial, "why": "quadrant differs from full domain"}
        for _ in range(300):
            cx = d * F(rng.randrange(-1000, 1001), 1000)
            cy = d * F(rng.randrange(-1000, 1001), 1000)
            gap = fld.exact_capture(cx, cy, a) - brute
            if gap < 0:
                return {"ok": False, "trial": trial, "why": "a random centre is below the vertex minimum"}
            worst_random_gap = gap if worst_random_gap is None or gap < worst_random_gap else worst_random_gap
        cases += 1
    return {
        "ok": worst_float_error < 1e-12,
        "fields": cases,
        "least_random_minus_vertex_min": float(worst_random_gap or 0),
        "worst_binary64_error_over_all_vertices": worst_float_error,
    }


def k0c() -> dict[str, Any]:
    rng = random.Random(12862)
    checked = 0
    for _ in range(3000):
        t_b = F(rng.randrange(1, 414213562), 10**9)
        t = t_b * F(rng.randrange(0, 1001), 1000)
        w = F(rng.randrange(1, 100), 100)
        a = inner_half_width(w, t_b)
        c, s = cos_sin(t)
        for x, y in ((a, a), (a, -a), (-a, a), (-a, -a)):
            if abs(x * c + y * s) > w or abs(-x * s + y * c) > w:
                return {"ok": False, "t": str(t), "t_b": str(t_b)}
        checked += 1
    # Sharpness: at t = t_b the inner square's corner is on the boundary.
    t_b = F(1, 7)
    a = inner_half_width(F(1, 2), t_b)
    c, s = cos_sin(t_b)
    sharp = a * c + a * s == F(1, 2)
    return {"ok": sharp, "checked": checked, "sharp_at_t_b": sharp}


def k0d() -> dict[str, Any]:
    side = F(329000101, 50000000)
    low, high = proved_side_bounds(side, 28)
    res = containment_trials(side, 28, 4000, 12863)
    ok = (
        res["violations"] == 0
        and res["fails_beyond_bound_near_45_degrees"]
        and res["axis_pose_passes_beyond_bound"]
        and low < high
    )
    return {"ok": ok} | res


def k0e() -> dict[str, Any]:
    rng = random.Random(12864)
    rows = tuple(random_rects(rng, 9, 3))
    rects = centred_rects(Field(5, F(3), rows, None, 0))
    fld = AxisField(rects)
    for _ in range(40):
        cx, cy = F(rng.randrange(-100, 101), 97), F(rng.randrange(-100, 101), 97)
        w = F(rng.randrange(10, 60), 113)
        if capture(rects, square(cx, cy, F(0), w)) != fld.exact_capture(cx, cy, w):
            return {"ok": False, "why": "t = 0 clip differs from the axis formula"}
    uni = centred_rects(Field(2, F(4), ((F(0), F(0), F(4), F(4), F(8)),), None, 0))
    for _ in range(40):
        t = F(rng.randrange(0, 414), 1000)
        w = F(1, 2)
        if capture(uni, square(F(1, 3), F(-1, 5), t, w)) != F(8, 16) * (2 * w) ** 2:
            return {"ok": False, "why": "uniform field: capture is not area times density"}
    return {"ok": True}


def k0f() -> dict[str, Any]:
    out: dict[str, Any] = {}
    side = F(3)
    for label, mass, want in (("low", F(9) - F(1, 10**6), "UNDECIDED"), ("enough", F(9) * (1 + F(1, 10**4)), "PASS")):
        field = Field(100, F(3), ((F(0), F(0), F(3), F(3), mass),), None, 0)
        fld = AxisField(centred_rects(field))
        res = decide_band(
            fld, side, F(1, 2), F(0), F(1, 2500000),
            min_width=F(1, 2500000) / 2**6, max_nodes=500, deadline=float("inf"), quadrant=True,
        )
        axis = fld.decide(F(1, 2), side / 2 - F(1, 2), quadrant=True)["status"]
        out[label] = {"band": res["status"], "axis": axis, "want": want, "leaves": res.get("leaves")}
    ok = (
        out["low"]["band"] == "UNDECIDED"
        and out["low"]["axis"] == "REFUSED"
        and out["enough"]["band"] == "PASS"
        and out["enough"]["axis"] == "PASS"
    )
    prem = premises(Field(9, F(3), ((F(0), F(0), F(3), F(3), F(9)),), None, 0), F(3))
    ok = ok and "TOTAL_MASS_GE_N" in prem["errors"]
    assert half_extent(F(0)) == F(1, 2)
    return {"ok": ok} | out


def main() -> None:
    tests = {"K0a": k0a, "K0b": k0b, "K0c": k0c, "K0d": k0d, "K0e": k0e, "K0f": k0f}
    results = {name: fn() for name, fn in tests.items()}
    out = {"all_ok": all(res["ok"] for res in results.values()), "results": results}
    Path(sys.argv[1]).write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out, indent=1))
    sys.exit(0 if out["all_ok"] else 1)


if __name__ == "__main__":
    main()
