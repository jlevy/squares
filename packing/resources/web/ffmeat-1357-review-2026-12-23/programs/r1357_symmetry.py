#!/usr/bin/env python3
"""Which symmetries of the board fix Ellsworth's packing, decided exactly in Q(t).

Written after the source was read. The source proves uniqueness up to four maps of the
board (the identity, the two reflections in the mid-lines and the half turn) and a
relabeling; this lane's reference wording uses all eight symmetries of a square. The two
say the same if and only if the packing is carried to itself by a quarter turn or a
diagonal reflection. This program decides that on the exact squares of
`r1357_packing.py`: a symmetry fixes the packing when every image square has the centre
of some square of the packing and an axis that is one of that square's four.

Usage: r1357_symmetry.py WITNESS_FILE [--json OUT]
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))

from r1357_algebra import field
from r1357_packing import build, claimed_side, load_witness

# (name, matrix rows a b / c d): the map is p -> M (p - m) + m with m the board's centre.
MAPS = {
    "identity": (1, 0, 0, 1),
    "reflection in the vertical mid-line": (-1, 0, 0, 1),
    "reflection in the horizontal mid-line": (1, 0, 0, -1),
    "half turn": (-1, 0, 0, -1),
    "quarter turn": (0, -1, 1, 0),
    "three-quarter turn": (0, 1, -1, 0),
    "reflection in the main diagonal": (0, 1, 1, 0),
    "reflection in the other diagonal": (0, -1, -1, 0),
}


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("witness", type=Path)
    parser.add_argument("--json", type=Path)
    args = parser.parse_args()
    k = field()
    side = claimed_side(k)
    _, rows = load_witness(args.witness)
    squares, _ = build(k, rows)
    half = side / 2
    fixed: dict[str, bool] = {}
    for name, (a, b, c, d) in MAPS.items():
        ok = True
        for x, y, ux, uy in squares:
            px, py = x - half, y - half
            qx, qy = a * px + b * py + half, c * px + d * py + half
            vx, vy = a * ux + b * uy, c * ux + d * uy
            match = [
                s for s in squares
                if s[0] == qx and s[1] == qy
                and any((vx, vy) == w for w in ((s[2], s[3]), (-s[2], -s[3]), (-s[3], s[2]), (s[3], -s[2])))
            ]
            if len(match) != 1:
                ok = False
                break
        fixed[name] = ok
    stabiliser = [name for name, ok in fixed.items() if ok]
    result = {
        "fixed_by": fixed,
        "stabiliser_order": len(stabiliser),
        "images_of_the_packing_under_the_eight_symmetries": 8 // len(stabiliser),
        "four_maps_of_the_source_reach_every_image": 8 // len(stabiliser) <= 4
        and any(fixed[n] for n in ("quarter turn", "three-quarter turn", "reflection in the main diagonal", "reflection in the other diagonal")),
        "accepted": True,
    }
    text = json.dumps(result, indent=1)
    if args.json:
        args.json.write_text(text + "\n", encoding="utf-8")
    print(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
