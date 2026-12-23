#!/usr/bin/env python3
"""Lineage across counts: how much of one packing is found in a packing of another count.

Written by lane-r1395 before any program of the source of issue 1395 was opened, to the
definition frozen in plan.md, section 4. A measurement for the owner's credit question;
it decides nothing, and everything in it is binary64. `devtools.measure_identity`
compares two packings of one count; the issue's "Starts from" column names packings of
other counts, changed by adding or removing wall-to-wall chains of squares.

With A the packing of fewer squares (m squares, side a), B the one of more (n squares,
side b) and k = max(1, round(b - a)): under each of the eight symmetries of B's box,
every square of A may be translated by a shift (sx, sy), each of sx and sy one of
j (b - a) / k for j = 0..k, chosen per square. The cost of pairing a square of A with a
square of B is the least centre distance over those shifts. A rectangular optimal
assignment of least total squared cost (`scipy.optimize.linear_sum_assignment`) pairs
every square of A with a distinct square of B.

Per symmetry the receipt gives how many of the m pairs lie within each of BOUNDS, the
median and largest distance, how many pairs within 0.1 agree in orientation modulo a
quarter turn within 1 and 5 degrees, and the same for A's tilted squares alone (those
more than one degree from the axes). `best` is the symmetry with the most pairs within
0.1, ties to the least total squared cost. Two additions to the frozen definition, both
reported beside it and neither replacing it: `capped`, the same assignment with each cost
capped at 0.5, so that squares with no counterpart do not pull near pairs apart; and
`shared_shift`, the best single shift for all squares at once (the frozen plan's last
count).

    python3 -I r1395_parent.py --out FILE [--grid M:SIDE] LABEL=PATH LABEL=PATH

Each PATH is a `Witness/v2` file in the `center-basis` representation with rational
strings, block YAML or JSON. `--grid M:SIDE` replaces the first packing with the first M
cells, row-major, of the integer grid in a box of side SIDE (the calibration baseline).
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import sys
from fractions import Fraction
from pathlib import Path
from typing import Any

import numpy as np
import yaml
from scipy.optimize import linear_sum_assignment

BOUNDS = (0.01, 0.05, 0.1, 0.25, 0.5)
CAP = 0.5
SYMMETRIES = (
    ("identity", False, False, False),
    ("flip-x", False, True, False),
    ("flip-y", False, False, True),
    ("rotate-180", False, True, True),
    ("transpose", True, False, False),
    ("transpose-flip-x", True, True, False),
    ("transpose-flip-y", True, False, True),
    ("anti-transpose", True, True, True),
)


def load(path: Path) -> dict[str, Any]:
    data = path.read_bytes()
    document = yaml.load(data.decode("utf-8"), Loader=yaml.CSafeLoader)
    witness = document["witness"]
    if witness["representation"] != "center-basis":
        raise SystemExit(f"{path.name}: representation is {witness['representation']!r}")
    centres = np.array(
        [[float(Fraction(str(v))) for v in sq["center"]] for sq in witness["squares"]]
    )
    angles = np.array(
        [
            math.degrees(
                math.atan2(
                    float(Fraction(str(sq["basis"][1]))), float(Fraction(str(sq["basis"][0])))
                )
            )
            % 90.0
            for sq in witness["squares"]
        ]
    )
    return {
        "file": path.name,
        "sha256": hashlib.sha256(data).hexdigest(),
        "id": witness.get("id"),
        "n": len(witness["squares"]),
        "side": float(Fraction(str(witness["side"]))),
        "centres": centres,
        "angles": angles,
    }


def grid(count: int, side: float) -> dict[str, Any]:
    width = math.ceil(math.sqrt(count))
    centres = np.array([[i % width + 0.5, i // width + 0.5] for i in range(count)])
    return {
        "file": None,
        "sha256": None,
        "id": f"integer grid, first {count} cells of {width} x {width}, row-major",
        "n": count,
        "side": side,
        "centres": centres,
        "angles": np.zeros(count),
    }


def turn(a: np.ndarray, b: np.ndarray) -> np.ndarray:
    """Orientation difference modulo a quarter turn, in [0, 45] degrees."""
    d = np.abs(a - b) % 90.0
    return np.minimum(d, 90.0 - d)


def image(large: dict[str, Any], symmetry: tuple[bool, bool, bool]) -> tuple[Any, Any]:
    transpose, flip_x, flip_y = symmetry
    side = large["side"]
    xy = large["centres"][:, ::-1].copy() if transpose else large["centres"].copy()
    if flip_x:
        xy[:, 0] = side - xy[:, 0]
    if flip_y:
        xy[:, 1] = side - xy[:, 1]
    reflections = int(transpose) + int(flip_x) + int(flip_y)
    angles = (-large["angles"]) % 90.0 if reflections % 2 else large["angles"]
    return xy, angles


def distances(
    small_xy: np.ndarray, large_xy: np.ndarray, shifts: list[tuple[float, float]]
) -> Any:
    best = None
    for sx, sy in shifts:
        moved = small_xy + np.array([sx, sy])
        d = np.sqrt(((moved[:, None, :] - large_xy[None, :, :]) ** 2).sum(axis=2))
        best = d if best is None else np.minimum(best, d)
    return best


def tally(d: np.ndarray, dturn: np.ndarray, tilted: np.ndarray) -> dict[str, Any]:
    near = d <= 0.1
    return {
        "within": {str(b): int((d <= b).sum()) for b in BOUNDS},
        "median": float(np.median(d)),
        "largest": float(d.max()),
        "total_squared": float((d**2).sum()),
        "within_0.1_and_1_degree": int((near & (dturn <= 1.0)).sum()),
        "within_0.1_and_5_degrees": int((near & (dturn <= 5.0)).sum()),
        "tilted_of_small": int(tilted.sum()),
        "tilted_within_0.1": int((near & tilted).sum()),
        "tilted_within_0.1_and_1_degree": int((near & tilted & (dturn <= 1.0)).sum()),
        "tilted_within_0.1_and_5_degrees": int((near & tilted & (dturn <= 5.0)).sum()),
    }


def assign(
    cost: np.ndarray, dist: np.ndarray, a_angles: Any, b_angles: Any, tilted: Any
) -> Any:
    rows, cols = linear_sum_assignment(cost)
    return tally(dist[rows, cols], turn(a_angles[rows], b_angles[cols]), tilted[rows])


def key(row: dict[str, Any]) -> tuple[int, float]:
    return (-row["within"]["0.1"], row["total_squared"])


def measure(first: dict[str, Any], second: dict[str, Any]) -> dict[str, Any]:
    small, large = (first, second) if first["n"] <= second["n"] else (second, first)
    gap = large["side"] - small["side"]
    k = max(1, round(gap))
    steps = [j * gap / k for j in range(k + 1)]
    shifts = [(sx, sy) for sx in steps for sy in steps]
    tilt = np.minimum(small["angles"], 90.0 - small["angles"])
    tilted = tilt > 1.0
    large_tilt = np.minimum(large["angles"], 90.0 - large["angles"])
    per: dict[str, Any] = {}
    for name, transpose, flip_x, flip_y in SYMMETRIES:
        xy, angles = image(large, (transpose, flip_x, flip_y))
        dist = distances(small["centres"], xy, shifts)
        row = assign(dist**2, dist, small["angles"], angles, tilted)
        row["capped"] = assign(
            np.minimum(dist, CAP) ** 2, dist, small["angles"], angles, tilted
        )
        shared = None
        for shift in shifts:
            one = distances(small["centres"], xy, [shift])
            got = assign(np.minimum(one, CAP) ** 2, one, small["angles"], angles, tilted)
            got["shift"] = list(shift)
            if shared is None or key(got) < key(shared):
                shared = got
        row["shared_shift"] = shared
        per[name] = row
    best = min(per, key=lambda name: key(per[name]))
    best_capped = min(per, key=lambda name: key(per[name]["capped"]))
    return {
        "small": small["label"],
        "large": large["label"],
        "m": small["n"],
        "n": large["n"],
        "side_small": small["side"],
        "side_large": large["side"],
        "side_difference": gap,
        "k": k,
        "shifts_per_axis": steps,
        "tilted_of_small": int(tilted.sum()),
        "tilted_of_large": int((large_tilt > 1.0).sum()),
        "best_symmetry": best,
        "best": per[best],
        "best_symmetry_capped": best_capped,
        "best_capped": per[best_capped]["capped"],
        "per_symmetry_within_0.1": {name: per[name]["within"]["0.1"] for name in per},
        "per_symmetry_within_0.1_capped": {
            name: per[name]["capped"]["within"]["0.1"] for name in per
        },
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--grid")
    parser.add_argument("specs", nargs=2)
    args = parser.parse_args()
    packings = []
    for spec in args.specs:
        label, _, path = spec.partition("=")
        packing = load(Path(path))
        packing["label"] = label
        packings.append(packing)
    if args.grid:
        count, _, side = args.grid.partition(":")
        replaced = packings[0]
        packings[0] = grid(int(count), float(side))
        packings[0]["label"] = f"grid-{count}"
        del replaced
    result = measure(packings[0], packings[1])
    payload = {
        "program": "r1395_parent.py",
        "python": sys.version.split()[0],
        "bounds": list(BOUNDS),
        "cap": CAP,
        "inputs": [
            {key_: p[key_] for key_ in ("label", "file", "sha256", "id", "n", "side")}
            for p in packings
        ],
        **result,
    }
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(payload, indent=1) + "\n", encoding="utf-8")
    best = payload["best_capped"]
    sys.stdout.write(
        f"{payload['small']} in {payload['large']}: m={payload['m']} n={payload['n']} "
        f"k={payload['k']} capped best {payload['best_symmetry_capped']} "
        f"within0.1={best['within']['0.1']} tilted {best['tilted_within_0.1_and_5_degrees']}"
        f"/{best['tilted_of_small']}\n"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
