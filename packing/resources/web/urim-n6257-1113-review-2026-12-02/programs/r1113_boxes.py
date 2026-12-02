"""Lane r1113: count the pairs whose bounding boxes overlap in their interiors.

Written after the checker's freeze, to check one statement of issue 1113: that its two
checkers each decided 5,912 such pairs. It decides nothing about the packing.

    python -I -B r1113_boxes.py CERT OUT.json

A square's box is its centre plus and minus (|c| + |s|)/2 in each coordinate. Two boxes
whose interiors overlap have centres less than sqrt 2 apart in each coordinate, so the
cells within 2 of each other hold every such pair, as in r1113_geometry.candidate_pairs.
"""

from __future__ import annotations

import json
import os
import sys
from fractions import Fraction

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import r1113_geometry as geo
import r1113_reader as reader

cert = reader.read_path(sys.argv[1])
half = [(abs(sq.c) + abs(sq.s)) * Fraction(1, 2) for sq in cert.squares]
cells: dict[tuple[int, int], list[int]] = {}
for index, sq in enumerate(cert.squares):
    cells.setdefault((geo.floor(sq.x), geo.floor(sq.y)), []).append(index)
count = 0
kinds = {"aligned-aligned": 0, "aligned-tilted": 0, "tilted-tilted": 0}
for (cx, cy), members in cells.items():
    for ox in range(-2, 3):
        for oy in range(-2, 3):
            for i in members:
                for j in cells.get((cx + ox, cy + oy), ()):
                    if j <= i:
                        continue
                    p, q, reach = cert.squares[i], cert.squares[j], half[i] + half[j]
                    if abs(p.x - q.x) < reach and abs(p.y - q.y) < reach:
                        count += 1
                        tilted = (p.t != 0) + (q.t != 0)
                        kinds[("aligned-aligned", "aligned-tilted", "tilted-tilted")[tilted]] += 1
receipt = {"program": "r1113_boxes.py", "certificate_sha256": cert.sha256, "pairs_with_overlapping_box_interiors": count, "by_kind": kinds}
with open(sys.argv[2], "w", encoding="ascii") as stream:
    json.dump(receipt, stream, indent=1)
    stream.write("\n")
print(receipt)
