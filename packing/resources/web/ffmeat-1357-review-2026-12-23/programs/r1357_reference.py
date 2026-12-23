#!/usr/bin/env python3
"""Controls K9 (second part) and K10 of the stage 4 review of issue 1357: what the
exposition says of the reference packing, decided on the exact packing this lane built
from the repository's own witness.

On Ellsworth's packing in Q(t), placed concentrically in the board of side B = 5.82445:

- each square's nearest mark in the maximum norm of its own axes is unique, lies at
  distance below 0.4995, and the 28 nearest marks are distinct;
- the four marks nobody takes are {7, 12, 19, 24} or a mirror image of that set, and
  each of them is strictly inside some square;
- the contact rows of the local argument (PROOF.md, section 5), counted from their
  definition: two rows for each wall contact of an upright square, and for each
  touching pair with exactly one tight unit normal among the eight signed edge normals
  and every other gap at most -1/10, one row for each corner of either square that lies
  in both closed squares. The exposition says 40 and 76.

Usage: python3 -I r1357_reference.py WITNESS_FILE --json OUT
Standard library only. Written after reading the source's prose and before opening any
of its programs.
"""

from __future__ import annotations

import argparse
from fractions import Fraction
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))

from r1357_algebra import field  # noqa: E402
from r1357_census import REFERENCE_UNASSIGNED  # noqa: E402
from r1357_field import Elem  # noqa: E402
from r1357_marks import BOARD, marks, reflections  # noqa: E402
from r1357_packing import Square, build, claimed_side, load_witness, reach, verify  # noqa: E402


def greater(a: Elem, b: Elem) -> Elem:
    return a if (a - b).sign() >= 0 else b


def labels(squares: list[Square], side: Elem) -> dict[str, object]:
    pts = marks()
    half = side * Fraction(1, 2)
    nearest: list[int] = []
    unique = True
    largest: Elem | None = None
    dist: list[list[Elem]] = []
    for cx, cy, ux, uy in squares:
        row = []
        for mx, my in pts:
            dx, dy = (cx - half) - mx, (cy - half) - my
            row.append(greater(abs(ux * dx + uy * dy), abs(-uy * dx + ux * dy)))
        dist.append(row)
        best = min(range(32), key=lambda m: (row[m].enclose(30)[0], m))
        for m in range(32):
            if m != best and (row[m] - row[best]).sign() <= 0:
                unique = False
        nearest.append(best)
        largest = row[best] if largest is None else greater(largest, row[best])
    assert largest is not None
    unassigned = sorted(set(range(32)) - set(nearest))
    orbit = {tuple(sorted(p[i] for i in REFERENCE_UNASSIGNED)) for p in reflections()}
    inside = [any((dist[i][m] - Fraction(1, 2)).sign() < 0 for i in range(len(squares))) for m in unassigned]
    return {
        "nearest_mark_by_square": nearest,
        "nearest_unique": unique,
        "labels_distinct": len(set(nearest)) == len(squares),
        "largest_nearest_distance": largest.decimal(12),
        "all_below_0.4995": (largest - Fraction(4995, 10000)).sign() < 0,
        "unassigned": unassigned,
        "unassigned_in_reference_orbit": tuple(unassigned) in orbit,
        "unassigned_each_strictly_inside_a_square": inside,
    }


def corners(sq: Square) -> list[tuple[Elem, Elem]]:
    cx, cy, ux, uy = sq
    h = Fraction(1, 2)
    return [(cx + (ux * a - uy * b) * h, cy + (uy * a + ux * b) * h) for a, b in ((1, 1), (1, -1), (-1, 1), (-1, -1))]


def contains(sq: Square, p: tuple[Elem, Elem]) -> bool:
    cx, cy, ux, uy = sq
    dx, dy = p[0] - cx, p[1] - cy
    h = Fraction(1, 2)
    return (abs(ux * dx + uy * dy) - h).sign() <= 0 and (abs(-uy * dx + ux * dy) - h).sign() <= 0


def rows(squares: list[Square], side: Elem) -> dict[str, object]:
    decision = verify(squares, side)
    k = side.field
    wall_rows = 0
    for i, name in decision["wall_contacts"]:  # type: ignore[union-attr]
        sq = squares[i - 1]
        for px, py in corners(sq):
            slack = {"left": px, "right": side - px, "bottom": py, "top": side - py}[name]
            if slack.is_zero():
                wall_rows += 1
    pair_rows = 0
    retained = 0
    dropped: list[list[object]] = []
    for i, j, _, _ in decision["pair_contacts"]:  # type: ignore[union-attr]
        a, b = squares[i - 1], squares[j - 1]
        dx, dy = b[0] - a[0], b[1] - a[1]
        tight: list[tuple[Elem, Elem]] = []
        loose_ok = True
        for owner in (a, b):
            for nx, ny in ((owner[2], owner[3]), (-owner[3], owner[2]), (-owner[2], -owner[3]), (owner[3], -owner[2])):
                gap = nx * dx + ny * dy - reach((nx, ny), a) - reach((nx, ny), b)
                if gap.is_zero():
                    if not any(nx == tx and ny == ty for tx, ty in tight):
                        tight.append((nx, ny))
                elif (gap + Fraction(1, 10)).sign() > 0:
                    loose_ok = False
        if len(tight) != 1 or not loose_ok:
            dropped.append([i, j, len(tight), loose_ok])
            continue
        retained += 1
        common: list[tuple[Elem, Elem]] = []
        for p in corners(a) + corners(b):
            if contains(a, p) and contains(b, p) and not any(p[0] == q[0] and p[1] == q[1] for q in common):
                common.append(p)
        pair_rows += len(common)
    del k
    return {
        "wall_contacts": len(decision["wall_contacts"]),  # type: ignore[arg-type]
        "touching_pairs": len(decision["pair_contacts"]),  # type: ignore[arg-type]
        "wall_rows": wall_rows,
        "pairs_retained": retained,
        "pairs_dropped": dropped,
        "pair_rows": pair_rows,
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("witness_file", type=Path)
    parser.add_argument("--json", type=Path, required=True)
    args = parser.parse_args()
    k = field()
    side = claimed_side(k)
    _, witness_rows = load_witness(args.witness_file)
    squares, _ = build(k, witness_rows)
    lab = labels(squares, side)
    row = rows(squares, side)
    low, high = side.enclose(30)
    checks = {
        "the claimed side is below B = 5.82445": high < BOARD,
        "B less the side is below 54/10^7": BOARD - low < Fraction(54, 10**7),
        "nearest marks unique and distinct, all below 0.4995": bool(lab["nearest_unique"] and lab["labels_distinct"] and lab["all_below_0.4995"]),
        "the unassigned marks are {7, 12, 19, 24} up to the reflections": bool(lab["unassigned_in_reference_orbit"]),
        "each unassigned mark is strictly inside some square": all(lab["unassigned_each_strictly_inside_a_square"]),  # type: ignore[arg-type]
        "20 wall contacts and 52 touching pairs": row["wall_contacts"] == 20 and row["touching_pairs"] == 52,
        "40 wall rows": row["wall_rows"] == 40,
        "76 pair rows": row["pair_rows"] == 76,
        "(3 sqrt 2 + 1)/250 < 1/10, with sqrt 2 < 1.4143": (3 * Fraction(14143, 10000) + 1) / 250 < Fraction(1, 10) and Fraction(14143, 10000) ** 2 > 2,
    }
    receipt = {
        "program": "r1357_reference.py",
        "labels": lab,
        "rows": row,
        "checks": checks,
        "verdict": "ACCEPTED" if all(checks.values()) else "REFUSED",
    }
    args.json.write_text(json.dumps(receipt, indent=1) + "\n", encoding="utf-8")
    for name, ok in checks.items():
        print(f"{'ok  ' if ok else 'FAIL'} {name}")
    print(json.dumps({"unassigned": lab["unassigned"], "largest": lab["largest_nearest_distance"], "rows": {x: y for x, y in row.items() if x != "pairs_dropped"}, "dropped": row["pairs_dropped"]}))
    print(receipt["verdict"])
    return 0 if receipt["verdict"] == "ACCEPTED" else 1


if __name__ == "__main__":
    raise SystemExit(main())
