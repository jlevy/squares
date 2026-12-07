"""Try the other B/C separating axis at the 4.82287 target."""
from argparse import ArgumentParser
from fractions import Fraction as F
from math import atan, degrees
from pathlib import Path
import json

import numpy as np

from n18_bc_transverse_audit import new_axis_gap, verify_subset
from n18_end_joint import T
from n18_fourteen_witness import validate
from n18_free_angle_fit import exact_bounds, init_bounds
from n18_shell_fit import trial_data
from n18_wall_polish import max_clearance
from n18_wide_squeeze import unpack
from search_smaller_n18 import I, J


def subset_witness(source, model, trials):
    active = model["active_tilts"]
    by_mark = model.get("flat_centers")
    if by_mark is None:
        return None
    rng = np.random.default_rng(87618)
    omitted = [i for i, name in enumerate("ABCD", 14) if name not in active]
    rows = {row["name"]: row for row in model["remaining_outer_witness"]}
    initial = unpack(source)
    for i, tile in enumerate(source["squares"][:14]):
        initial[i, :2] = by_mark[",".join(map(str, tile["mark"]))]
    for name, row in rows.items():
        i = 14+"ABCD".index(name)
        initial[i, :2] = row["center"]
        initial[i, 2] = 2*atan(sum(map(F, row["band"]))/2)
    ranges = init_bounds(source)
    ranges[14*3+2::3, 1] = -1e-7
    pair = int(np.flatnonzero((I == 15) & (J == 16))[0])
    for i in range(trials):
        start = initial.copy()
        if i >= 2:
            start[:, :2] += rng.normal(0., .01 + .02*(i%3), (18, 2))
            start[14:, 2] += rng.normal(0., .03, 4)
        owner, axis = ("B",1) if i%2 == 0 else ("C",3)
        coords, _ = max_clearance(start, ranges, omit=omitted, side=float(T), fixed_axes={pair:axis})
        data = trial_data(source, coords)
        data["squares"] = [row for j, row in enumerate(data["squares"]) if j not in omitted]
        if verify_subset(data, active, owner):
            return dict(active=active, axis_owner=owner, packing=data)
    return None


def fit(source, trials):
    rng = np.random.default_rng(33641)
    pair = int(np.flatnonzero((I == 15) & (J == 16))[0])
    ranges = init_bounds(source)
    ranges[14*3+2::3, 1] = -1e-7
    best = {}
    for owner, axis in (("B", 1), ("C", 3)):
        for i in range(trials):
            start = unpack(source)
            start[15:17, :2] = [[1.96, 1.80], [1.87, 3.02]]
            if i:
                start[:, :2] += rng.normal(0., .025 + .025*(i % 4), (18, 2))
                start[14:, 2] += rng.normal(0., .06 + .065*(i % 4), 4)
            if i % 4 == 3:
                start[14:, 2] = rng.uniform(-.78, -.01, 4)
            coords, gaps = max_clearance(start, ranges, side=float(T), fixed_axes={pair: axis})
            trial = trial_data(source, coords)
            score = float(min(gaps))
            gap = new_axis_gap(trial, owner)
            if owner not in best or score > best[owner]["score"]:
                best[owner] = dict(score=score, new_axis_gap=float(gap), trial=trial,
                                   angles_deg=[degrees(a) for a in coords[14:, 2]])
            if gap >= 0 and exact_bounds(trial) and validate(trial):
                return dict(per_axis=trials, best=best, owner=owner, witness=trial)
        print(owner, best[owner]["score"], best[owner]["new_axis_gap"], flush=True)
    return dict(per_axis=trials, best=best, witness=None)


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("reference", type=Path)
    p.add_argument("output", type=Path)
    p.add_argument("--trials", type=int, default=24)
    p.add_argument("--diagnostic-model", type=Path)
    a = p.parse_args()
    source = json.loads(a.reference.read_text(encoding="utf-8"))
    if any("name" not in tile for tile in source["squares"]):
        for i, tile in enumerate(source["squares"]):
            tile["name"] = f"F{i+1}" if i < 14 else "ABCD"[i-14]
    if a.diagnostic_model:
        model = json.loads(a.diagnostic_model.read_text(encoding="utf-8"))
        result = subset_witness(source, model, a.trials)
        if result is None:
            raise SystemExit("No verified partial packing found.")
        print("Verified partial packing:", result["active"], result["axis_owner"])
    else:
        result = fit(source, a.trials)
    a.output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
