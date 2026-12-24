#!/usr/bin/env python3
"""The lineage measurement of r1395_parent.py, reported for every symmetry.

Written by lane-r1418 AFTER the first lineage receipts were read, so it is not part of
the frozen set and its figures are labelled as an addition wherever they are used.
`r1395_parent.py` reports the one symmetry with the most pairs within 0.1, which the
upright squares decide: a packing that shares a tilted region with another under a
different symmetry of the box then shows no tilted square found. This program calls
that program's own functions (`load`, `image`, `distances`, `assign`), imported
unchanged from the 1395 packet, with the same shifts and the same capped assignment,
and writes the tally for each of the eight symmetries, naming the one with the most
tilted squares of the smaller packing found within 0.1 and 5 degrees. Binary64; it
decides nothing.

    python3 -I r1418_parent_tilted.py DIR_OF_r1395_parent OUT.json LABEL=PATH LABEL=PATH
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

import numpy as np


def main() -> int:
    parent_dir, out_path, *specs = sys.argv[1:5]
    sys.path.insert(0, str(Path(parent_dir).resolve()))
    import r1395_parent as parent  # noqa: PLC0415

    packings = []
    for spec in specs:
        label, _, path = spec.partition("=")
        packing = parent.load(Path(path))
        packing["label"] = label
        packings.append(packing)
    first, second = packings
    small, large = (first, second) if first["n"] <= second["n"] else (second, first)
    gap = large["side"] - small["side"]
    k = max(1, round(gap))
    steps = [j * gap / k for j in range(k + 1)]
    shifts = [(sx, sy) for sx in steps for sy in steps]
    tilted = np.minimum(small["angles"], 90.0 - small["angles"]) > 1.0
    per: dict[str, Any] = {}
    for name, transpose, flip_x, flip_y in parent.SYMMETRIES:
        xy, angles = parent.image(large, (transpose, flip_x, flip_y))
        dist = parent.distances(small["centres"], xy, shifts)
        row = parent.assign(
            np.minimum(dist, parent.CAP) ** 2, dist, small["angles"], angles, tilted
        )
        per[name] = {
            "within_0.01": row["within"]["0.01"],
            "within_0.1": row["within"]["0.1"],
            "tilted_within_0.1": row["tilted_within_0.1"],
            "tilted_within_0.1_and_1_degree": row["tilted_within_0.1_and_1_degree"],
            "tilted_within_0.1_and_5_degrees": row["tilted_within_0.1_and_5_degrees"],
        }
    best = max(
        per, key=lambda s: (per[s]["tilted_within_0.1_and_5_degrees"], per[s]["within_0.1"])
    )
    payload = {
        "program": "r1418_parent_tilted.py",
        "python": sys.version.split()[0],
        "inputs": [
            {key: p[key] for key in ("label", "file", "sha256", "id", "n", "side")}
            for p in packings
        ],
        "small": small["label"],
        "large": large["label"],
        "m": small["n"],
        "n": large["n"],
        "side_difference": gap,
        "k": k,
        "tilted_of_small": int(tilted.sum()),
        "symmetry_with_most_tilted_found": best,
        "most_tilted_found": per[best],
        "per_symmetry": per,
    }
    Path(out_path).write_text(json.dumps(payload, indent=1) + "\n", encoding="utf-8")
    sys.stdout.write(
        f"{small['label']} in {large['label']}: most tilted under {best}: "
        f"{per[best]['tilted_within_0.1_and_5_degrees']}/{int(tilted.sum())}, "
        f"within0.1={per[best]['within_0.1']}\n"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
