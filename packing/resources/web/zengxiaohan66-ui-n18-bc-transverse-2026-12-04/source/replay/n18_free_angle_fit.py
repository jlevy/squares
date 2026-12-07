"""Try physical signed-angle layouts and check any witness with exact fractions."""
from argparse import ArgumentParser
from fractions import Fraction as F
from itertools import combinations, product
from math import atan, degrees, pi
from pathlib import Path
import json

import numpy as np

from n18_center_expansion import position_box
from n18_end_joint import T, TICKS, center_limits
from n18_fourteen_witness import validate
from n18_free_angles import LARGE, SMALL
from n18_shell_fit import trial_data
from n18_wall_polish import max_clearance
from n18_wide_squeeze import unpack


def init_bounds(source):
    marks = [tuple(tile["mark"]) for tile in source["squares"] if "mark" in tile]
    values = []
    for mark in marks:
        for axis in range(2):
            a, b = map(float, center_limits(mark, marks, axis))
            values.append((a + 1e-10, b - 1e-10))
        values.append((0, 0))
    for name, frame in position_box().items():
        values.extend(tuple(map(float, span)) for span in frame)
        values.append((-pi / 4, pi / 4))
    assert len(values) == 54
    assert [s["name"] for s in source["squares"][14:]] == list(position_box())
    return np.array(values)


def exact_bounds(data):
    tilted = data["squares"][14:]
    return all(F(tile["tan_half"]) != 0 for tile in tilted) and all(
        lo <= F(tile[axis]) <= hi and TICKS[0] < F(tile[axis]) < bound
        for tile, frame in zip(tilted, position_box().values())
        for axis, (lo, hi), bound in zip(("x", "y"), frame, TICKS[2:]))


def angle_cases(reverse_count):
    if reverse_count is not None:
        mid = 2 * atan(SMALL), 2 * atan(LARGE)
        for indices in combinations(range(4), reverse_count):
            name = "".join("ABCD"[i] for i in indices)
            yield name, {i: (-pi / 4, -1e-6) if i in indices else mid for i in range(4)}
        return
    groups = {"negative": (-pi / 4, -0.01), "flatward": (0.01, 2 * atan(SMALL)),
              "steeper": (2 * atan(LARGE), pi / 4)}
    for i, label in product(range(4), groups):
        yield f"{'ABCD'[i]}-{label}", {i: groups[label]}


def try_layouts(sources, restarts, reverse_count=None, save_candidates=False, local=False):
    rng = np.random.default_rng(774892)
    best = {}
    witness = None
    for name, angles in angle_cases(reverse_count):
        for j in range(restarts):
            source = sources[j % len(sources)]
            start = unpack(source)
            limits = init_bounds(source)
            for i, interval in angles.items():
                limits[3 * (14 + i) + 2] = interval
            if j:
                scale = (.008, .02, .05)[j % 3] if local else .055
                start[:, :2] += rng.normal(0., scale, size=(18, 2))
                start[14:, 2] += rng.normal(0., 3 * scale if local else .15, size=4)
            if j >= 2 and not local:
                start[14:, 2] = rng.uniform(-pi / 4, pi / 4, size=4)
            coords, gaps = max_clearance(start, limits, side=float(T))
            data = trial_data(source, coords)
            score = float(min(gaps))
            if name not in best or score > best[name]["score"]:
                best[name] = dict(score=score, angles=[degrees(a) for a in coords[14:, 2]])
                if save_candidates:
                    best[name]["trial"] = data
            if exact_bounds(data) and validate(data):
                witness = data
                return best, witness
        print(name, best[name]["score"], flush=True)
    return best, witness


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("--seed", nargs="+", type=Path, required=True)
    p.add_argument("--output", type=Path, required=True)
    p.add_argument("--restarts", type=int, default=3)
    p.add_argument("--reverse-count", type=int, choices=(2, 3, 4))
    p.add_argument("--save-candidates", action="store_true")
    p.add_argument("--local", action="store_true")
    args = p.parse_args()
    sources = [json.loads(path.read_text(encoding="utf-8")) for path in args.seed]
    best, witness = try_layouts(sources, args.restarts, args.reverse_count, args.save_candidates, args.local)
    result = dict(restarts=args.restarts, cases=best, witness=witness)
    if args.reverse_count:
        result["reverse_count"] = args.reverse_count
    if args.local:
        result["local"] = True
    args.output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
