"""Marks, mirror classes, the hash sample and a pose oracle for the review of issue 1368.

Clean-room: written by review lane r30 from the paper text (paper.tex, sections 2.1-2.3)
and the README of the source before any program of the source was opened.  Standard
library only, exact rational arithmetic.

Modes:
  classes OUT.json        enumerate the mirror orbits of vacancy triples (control K2),
                          the source's class indices as its paper defines them, the
                          family with one vacancy on each six-mark row, and the hash
                          sample S1 of the frozen plan
  pose POSES.json OUT     for a list of tiles (x, y, t as rational strings, t the
                          half-angle tangent) check strictness and report the owned
                          marks, the mask and the class in each of the four views

It decides nothing about the claim; it fixes the bookkeeping the claim is counted in.
"""

from __future__ import annotations

import hashlib
import json
import sys
from fractions import Fraction as Fr
from itertools import combinations
from pathlib import Path

BOARD = Fr(6)
HALF = Fr(1, 2)


def marks_by_row() -> list[tuple[Fr, Fr]]:
    """The 33 marks, row by row from the bottom, left to right (this lane's index)."""
    out: list[tuple[Fr, Fr]] = []
    for j in range(6):
        y = Fr(7, 8) + Fr(17, 20) * j
        xs = [Fr(i) for i in range(1, 6)] if j % 2 == 0 else [Fr(2 * i + 1, 2) for i in range(6)]
        out.extend((x, y) for x in xs)
    return out


MARKS = marks_by_row()
# The source's index: by increasing x, then increasing y (paper, section 2.2).
SRC_ORDER = sorted(range(33), key=lambda i: (MARKS[i][0], MARKS[i][1]))
SRC_INDEX = {mine: k for k, mine in enumerate(SRC_ORDER)}


def mirror_map(marks: list[tuple[Fr, Fr]]) -> dict[int, int] | None:
    """The permutation induced by x -> 6 - x, or None if it is not a symmetry."""
    where = {m: i for i, m in enumerate(marks)}
    out: dict[int, int] = {}
    for i, (x, y) in enumerate(marks):
        j = where.get((BOARD - x, y))
        if j is None:
            return None
        out[i] = j
    return out


def orbit_count(marks: list[tuple[Fr, Fr]]) -> dict[str, int]:
    mm = mirror_map(marks)
    triples = list(combinations(range(len(marks)), 3))
    if mm is None:
        return {"triples": len(triples), "orbits": len(triples), "fixed_triples": 0, "mirror": 0}
    seen: set[tuple[int, ...]] = set()
    fixed = 0
    for tr in triples:
        img = tuple(sorted(mm[i] for i in tr))
        if img == tr:
            fixed += 1
        seen.add(min(tr, img))
    fixed_marks = sum(1 for i in mm if mm[i] == i)
    pairs = (len(marks) - fixed_marks) // 2
    burnside = (len(triples) + fixed) // 2
    formula = fixed_marks * (fixed_marks - 1) * (fixed_marks - 2) // 6 + fixed_marks * pairs
    if burnside != len(seen) or formula != fixed:
        raise SystemExit("orbit enumeration disagrees with Burnside")
    return {
        "triples": len(triples),
        "orbits": len(seen),
        "fixed_triples": fixed,
        "mirror": 1,
        "fixed_marks": fixed_marks,
        "swapped_pairs": pairs,
    }


def key_of(triple: tuple[int, ...]) -> str:
    mm = mirror_map(MARKS)
    assert mm is not None
    img = tuple(sorted(mm[i] for i in triple))
    a, b, c = min(tuple(sorted(triple)), img)
    return f"{a}-{b}-{c}"


def src_mask(triple: tuple[int, ...]) -> int:
    """Occupied mask in the source's bit order, smaller of the two reflections."""
    mm = mirror_map(MARKS)
    assert mm is not None
    full = (1 << 33) - 1

    def mask(tr: tuple[int, ...]) -> int:
        vac = 0
        for i in tr:
            vac |= 1 << SRC_INDEX[i]
        return full ^ vac

    return min(mask(triple), mask(tuple(mm[i] for i in triple)))


def class_table() -> list[dict[str, object]]:
    reps: dict[str, tuple[int, ...]] = {}
    for tr in combinations(range(33), 3):
        reps.setdefault(key_of(tr), tr)
    rows = []
    for key, tr in reps.items():
        a, b, c = (int(s) for s in key.split("-"))
        digest = hashlib.sha256(("lane-r30:1368:" + key).encode()).hexdigest()
        rows.append(
            {
                "key": key,
                "mask": src_mask(tr),
                "hash": digest,
                "s1": int(digest, 16) % 25 == 0,
                "six_rows": sorted(row_of(i) for i in (a, b, c)) == [1, 3, 5],
            }
        )
    rows.sort(key=lambda r: int(str(r["mask"])))
    for idx, row in enumerate(rows):
        row["index"] = idx
    return rows


def row_of(i: int) -> int:
    y = MARKS[i][1]
    return int((y - Fr(7, 8)) / Fr(17, 20))


def run_classes(out: str) -> None:
    base = orbit_count(MARKS)
    mutated = list(MARKS)
    axis = next(i for i, (x, _y) in enumerate(mutated) if x == 3)
    mutated[axis] = (Fr(31, 10), mutated[axis][1])
    rows = class_table()
    s1 = sorted((r for r in rows if r["s1"]), key=lambda r: str(r["hash"]))
    six = [r for r in rows if r["six_rows"]]
    masks_digest = hashlib.sha256(
        "\n".join(str(r["mask"]) for r in rows).encode()
    ).hexdigest()
    record = {
        "marks_units_1_40": [[int(x * 40), int(y * 40)] for x, y in MARKS],
        "source_index_of_row_major_mark": [SRC_INDEX[i] for i in range(33)],
        "orbits": base,
        "control_K2_axis_mark_moved": orbit_count(mutated),
        "classes": len(rows),
        "sha256_of_sorted_masks": masks_digest,
        "one_vacancy_per_six_mark_row": {
            "raw_triples": 6**3,
            "classes": len(six),
            "indices": [r["index"] for r in six],
        },
        "s1_sample": {
            "rule": 'int(sha256(("lane-r30:1368:" + key).encode()).hexdigest(), 16) % 25 == 0',
            "count": len(s1),
            "order_by_hash": [{"index": r["index"], "key": r["key"]} for r in s1],
        },
        "all": [{"index": r["index"], "key": r["key"], "mask": r["mask"]} for r in rows],
    }
    Path(out).write_text(json.dumps(record, indent=1) + "\n", encoding="utf-8")
    print(json.dumps({k: record[k] for k in ("orbits", "control_K2_axis_mark_moved", "classes")}))
    print("six-row family classes", len(six), "S1", len(s1))


# --- pose oracle -----------------------------------------------------------------------


def frame(t: Fr) -> tuple[Fr, Fr]:
    d = 1 + t * t
    return (1 - t * t) / d, 2 * t / d


def depth(c: tuple[Fr, Fr], t: Fr, p: tuple[Fr, Fr]) -> Fr:
    ux, uy = frame(t)
    dx, dy = p[0] - c[0], p[1] - c[1]
    return max(abs(dx * ux + dy * uy), abs(-dx * uy + dy * ux))


def strictly_inside(c: tuple[Fr, Fr], t: Fr) -> bool:
    ux, uy = frame(t)
    r = (abs(ux) + abs(uy)) / 2
    return r < c[0] < BOARD - r and r < c[1] < BOARD - r


def separated(a: tuple[Fr, Fr, Fr], b: tuple[Fr, Fr, Fr]) -> bool:
    """Strict disjointness of two closed unit squares by the separating-axis test."""
    dx, dy = b[0] - a[0], b[1] - a[1]
    fa, fb = frame(a[2]), frame(b[2])
    for ux, uy in (fa, fb):
        for nx, ny in ((ux, uy), (-uy, ux)):
            reach = sum((abs(nx * gx + ny * gy) + abs(-nx * gy + ny * gx)) / 2 for gx, gy in (fa, fb))
            if abs(nx * dx + ny * dy) > reach:
                return True
    return False


def rotate_view(c: tuple[Fr, Fr], k: int) -> tuple[Fr, Fr]:
    """The tile centre as seen after the board is turned back by k quarter turns."""
    x, y = c
    for _ in range(k % 4):
        x, y = y, BOARD - x
    return x, y


def run_pose(poses_path: str, out: str) -> None:
    raw = json.loads(Path(poses_path).read_text(encoding="utf-8"))
    tiles = [(Fr(p[0]), Fr(p[1]), Fr(p[2])) for p in raw]
    inside = all(strictly_inside((x, y), t) for x, y, t in tiles)
    disjoint = all(separated(a, b) for a, b in combinations(tiles, 2))
    table = {str(r["mask"]): r for r in class_table()} if len(tiles) == 30 else {}
    views = []
    for k in range(4):
        owners: list[int] = []
        ties = 0
        for x, y, t in tiles:
            c = rotate_view((x, y), k)
            # a quarter turn leaves the tile's frame unchanged up to relabelling the axes
            depths = [depth(c, t, m) for m in MARKS]
            best = min(depths)
            if best > HALF:
                raise SystemExit("a tile contains no mark: cover statement violated")
            ties += depths.count(best) - 1
            owners.append(depths.index(best))
        distinct = len(set(owners)) == len(owners)
        entry: dict[str, object] = {"view": k, "owners": owners, "distinct": distinct, "ties": ties}
        if table and distinct:
            vac = tuple(sorted(set(range(33)) - set(owners)))
            row = table[str(src_mask(vac))]
            entry["class_index"] = row["index"]
            entry["key"] = row["key"]
        views.append(entry)
    widths = {}
    for axis in (0, 1):
        coords = sorted(tl[axis] for tl in tiles)
        if len(coords) == 30:
            widths["xy"[axis]] = [str(coords[j + 4] - coords[j]) for j in range(0, 30, 5)]
    record = {"tiles": len(tiles), "strictly_inside": inside, "pairwise_disjoint": disjoint,
              "views": views, "rank_widths": widths}
    Path(out).write_text(json.dumps(record, indent=1) + "\n", encoding="utf-8")
    print(json.dumps({"tiles": len(tiles), "inside": inside, "disjoint": disjoint,
                      "classes": [v.get("class_index") for v in views]}))


if __name__ == "__main__":
    if sys.argv[1] == "classes":
        run_classes(sys.argv[2])
    elif sys.argv[1] == "pose":
        run_pose(sys.argv[2], sys.argv[3])
    else:
        raise SystemExit(__doc__)
