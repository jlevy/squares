"""Synthetic self-tests K0a-K0f and the scaling sanity check R3 of review lane r1287.

Clean-room, standard library only, written before any file of the reviewed attachment
was fetched. Reads nothing of the submission. Run from this directory:

    python3 r1287_selftest.py ../out/selftest.json

K0a-K0d exercise ``r1287_hitting.check_hitting``; K0e ``r1287_orbits``; K0f and R3 a
small exact kernel defined here (unit squares with Pythagorean directions): the
separating-axis test, the own-frame maximum-norm distance to a mark, and the scaling
lemma on random packings.
"""

from __future__ import annotations

import json
import math
import random
import sys
from fractions import Fraction as F

from r1287_hitting import check_hitting, direction, half_extent, pose_unhit
from r1287_orbits import SUBGROUPS, burnside, orbit_classes, permutation, structures, synthetic

Point = tuple[F, F]
Tile = tuple[Point, Point]  # centre, unit direction (cos, sin)


def own_norm(tile: Tile, m: Point) -> F:
    (cx, cy), (c, s) = tile
    dx, dy = m[0] - cx, m[1] - cy
    return max(abs(c * dx + s * dy), abs(-s * dx + c * dy))


def gap(a: Tile, b: Tile) -> F:
    """Greatest signed shadow distance over the four edge normals; >= 0 iff interiors disjoint."""
    dx, dy = b[0][0] - a[0][0], b[0][1] - a[0][1]
    best = None
    for own, other in ((a[1], b[1]), (b[1], a[1])):
        for n in (own, (-own[1], own[0])):
            width = (abs(n[0] * other[0] + n[1] * other[1]) + abs(-n[0] * other[1] + n[1] * other[0])) / 2
            g = abs(n[0] * dx + n[1] * dy) - F(1, 2) - width
            if best is None or g > best:
                best = g
    assert best is not None
    return best


def in_board(tile: Tile, side: F) -> bool:
    h = half_extent(tile[1])
    return h <= tile[0][0] <= side - h and h <= tile[0][1] <= side - h


def scale_about_centre(p: Point, old: F, new: F) -> Point:
    lam = new / old
    return (new / 2 + lam * (p[0] - old / 2), new / 2 + lam * (p[1] - old / 2))


def brute_force_unhit(marks: list[Point], side: F, w: F, samples: int, seed: int) -> int:
    rng = random.Random(seed)
    fm = [(float(x), float(y)) for x, y in marks]
    fs, fw = float(side), float(w)
    unhit = 0
    for _ in range(samples):
        th = rng.uniform(0.0, math.pi / 2)
        c, s = math.cos(th), math.sin(th)
        h = (c + s) / 2
        if h >= fs - h:
            continue
        x = rng.uniform(h, fs - h)
        y = rng.uniform(h, fs - h)
        if all(max(abs(c * (mx - x) + s * (my - y)), abs(-s * (mx - x) + c * (my - y))) > fw / 2 + 1e-12 for mx, my in fm):
            unhit += 1
    return unhit


def k0_hitting() -> dict[str, object]:
    out: dict[str, object] = {}
    grid = [(F(45, 100) * (i + F(1, 2)), F(45, 100) * (j + F(1, 2))) for i in range(4) for j in range(4)]
    a = check_hitting(grid, F(2), F(95, 100))
    out["K0a"] = {"verdict": a["verdict"], "leaves": a["leaves"], "pass": a["verdict"] == "accepted"}
    centre = min(grid, key=lambda m: abs(m[0] - 1) + abs(m[1] - 1))
    fewer = [m for m in grid if m != centre]
    b = check_hitting(fewer, F(2), F(95, 100))
    sampled = brute_force_unhit(fewer, F(2), F(95, 100), 100_000, 1287)
    agree = (b["verdict"] == "accepted" and sampled == 0) or (b["verdict"] == "refused")
    out["K0b"] = {"verdict": b["verdict"], "sampled_unhit_of_100000": sampled, "pass": agree}
    four = [(F(1, 2), F(1, 2)), (F(3, 2), F(1, 2)), (F(1, 2), F(3, 2)), (F(3, 2), F(3, 2))]
    c = check_hitting(four, F(2), F(99, 100))
    ok = c["verdict"] == "refused"
    if ok:
        pose = c["unhit_pose"]
        assert isinstance(pose, dict)
        ok = pose_unhit(four, F(2), F(99, 100), (F(pose["cx"]), F(pose["cy"])), (F(pose["cos"]), F(pose["sin"])))
    out["K0c"] = {"verdict": c["verdict"], "unhit_pose": c.get("unhit_pose"), "pass": ok}
    one = [(F(101, 200), F(101, 200))]
    d1 = check_hitting(one, F(101, 100), F(97, 100))
    d2 = check_hitting(one, F(101, 100), F(999, 1000))
    out["K0d"] = {"w_0.97": d1["verdict"], "w_0.999": d2["verdict"], "pass": d1["verdict"] == "accepted"}
    return out


def k0_orbits() -> dict[str, object]:
    marks = synthetic(3, 0, 1)
    assert len(marks) == 21
    perms = [permutation(marks, g) for g in SUBGROUPS["D4"]]
    ps = [p for p in perms if p is not None]
    rows = {}
    ok = len(ps) == 8
    for k in (2, 3):
        brute = len(orbit_classes(21, k, ps))
        burn = burnside(ps, k)
        rows[f"k{k}"] = {"enumeration": brute, "burnside": str(burn)}
        ok = ok and burn == brute
    return {"K0e": {**rows, "pass": ok}}


def k0_kernel() -> dict[str, object]:
    e: Point = (F(1), F(0))
    a: Tile = ((F(1, 2), F(1, 2)), e)
    b: Tile = ((F(3, 2), F(1, 2)), e)
    eps = F(1, 10**30)
    b_in: Tile = ((F(3, 2) - eps, F(1, 2)), e)
    rot: Point = (F(4, 5), F(3, 5))
    # A 3-4-5 square resting a vertex on the top edge of ``a``: its lowest corner is
    # (|cos| + |sin|)/2 = 7/10 below its centre.
    c: Tile = ((F(1, 2), F(1) + F(7, 10)), rot)
    c_in: Tile = ((F(1, 2), F(1) + F(7, 10) - eps), rot)
    res = {
        "touching_gap": str(gap(a, b)),
        "overlap_gap_sign": gap(a, b_in) < 0,
        "rotated_contact_gap": str(gap(a, c)),
        "rotated_overlap_gap_sign": gap(a, c_in) < 0,
    }
    ok = gap(a, b) == 0 and gap(a, b_in) < 0 and gap(a, c) == 0 and gap(a, c_in) < 0
    return {"K0f": {**res, "pass": ok}}


def r3_scaling(trials: int = 200, seed: int = 1287) -> dict[str, object]:
    """Random packings of up to six tiles: enlargement keeps validity and the nearest mark."""
    rng = random.Random(seed)
    ts = [F(k, 12) for k in range(13)]
    checked = 0
    failures = 0
    for _ in range(trials):
        side = F(rng.randint(30, 40), 10)
        marks = [(F(rng.randint(1, 399), 400) * side, F(rng.randint(1, 399), 400) * side) for _ in range(9)]
        tiles: list[Tile] = []
        for _ in range(60):
            u = direction(rng.choice(ts))
            t: Tile = ((F(rng.randint(0, 400), 400) * side, F(rng.randint(0, 400), 400) * side), u)
            if in_board(t, side) and all(gap(t, o) >= 0 for o in tiles):
                tiles.append(t)
            if len(tiles) == 6:
                break
        if len(tiles) < 2:
            continue
        new = side * F(rng.randint(1001, 1300), 1000)
        lam = new / side
        marks2 = [scale_about_centre(m, side, new) for m in marks]
        tiles2: list[Tile] = [(scale_about_centre(t[0], side, new), t[1]) for t in tiles]
        ok = all(in_board(t, new) for t in tiles2)
        ok = ok and all(gap(tiles2[i], tiles2[j]) >= 0 for i in range(len(tiles2)) for j in range(i))
        for t, t2 in zip(tiles, tiles2, strict=True):
            d = [own_norm(t, m) for m in marks]
            d2 = [own_norm(t2, m) for m in marks2]
            ok = ok and all(y == lam * x for x, y in zip(d, d2, strict=True))
        checked += 1
        failures += 0 if ok else 1
    return {"R3": {"configurations": checked, "failures": failures, "pass": checked > 100 and failures == 0}}


def main() -> int:
    out: dict[str, object] = {}
    out.update(k0_hitting())
    out.update(k0_orbits())
    out.update(k0_kernel())
    out.update(r3_scaling())
    rows = structures()
    out["structures_of_21_marks"] = rows
    out["structures_consistent_with_187_and_35_under_D4"] = [
        r for r in rows if r["D4_k3"] == 187 and r["D4_k2"] == 35
    ]
    out["all_pass"] = all(v.get("pass", True) for v in out.values() if isinstance(v, dict))
    text = json.dumps(out, indent=1)
    if len(sys.argv) > 1:
        with open(sys.argv[1], "w", encoding="utf-8") as fh:
            fh.write(text + "\n")
    print(text)
    return 0 if out["all_pass"] else 1


if __name__ == "__main__":
    sys.exit(main())
