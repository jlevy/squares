#!/usr/bin/env python3
"""The data tables of the source's Lean project, read as text and compared with what the
lane derived on its own.

Written after the source was read. It executes nothing of the source; it parses integer
literals out of four Lean files and compares them with the lane's marks
(`r1357_marks.py`), its census of the classes (`r1357_census.py`) and its exact squares
of Ellsworth's packing (`r1357_packing.py`).

Checks:
- `markData` is the lane's 32 marks in units of 1/4,000,000;
- `maskBlocks` holds 9,094 distinct 32-bit masks of 28 set bits, and their sets of unset
  bits are exactly one representative of each of the lane's 9,094 classes;
- the five route lists of `Routes.lean` are disjoint subsets of those masks of sizes 78,
  11, 14, 6 and 4, the sizes the shipped ledger gives its five finer routes;
- `refMask` omits labels 7, 12, 19 and 24, and for each other label `refData` is within
  4 units of the exact centre of the square of the lane's packing that owns that label,
  after the board symmetry that carries the witness to the source's orientation;
- `upright` is true exactly on the labels owned by the 16 parallel squares;
- `ContactData.lean` holds 40 wall rows and 76 pair rows on 44 pairs, and
  `DualData.lean` 168 lists of multipliers.

Usage: r1357_leandata.py SRC/lean WITNESS_FILE [--json OUT]
"""

from __future__ import annotations

import argparse
from fractions import Fraction
import json
from pathlib import Path
import re
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))

from r1357_algebra import field
from r1357_census import orbits
from r1357_marks import marks, reflections
from r1357_packing import build, claimed_side, load_witness

SCALE = 4000000


def pairs(text: str, name: str) -> list[tuple[int, int]]:
    body = text.split(f"def {name}", 1)[1].split("]", 1)[0]
    return [(int(a), int(b)) for a, b in re.findall(r"\((-?\d+), ?(-?\d+)\)", body)]


def numbers(text: str, name: str) -> list[int]:
    body = text.split(f"def {name} ", 1)[1].split("[", 1)[1].split("]", 1)[0]
    return [int(x) for x in re.findall(r"\d+", body)]


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("lean", type=Path)
    parser.add_argument("witness", type=Path)
    parser.add_argument("--json", type=Path)
    args = parser.parse_args()
    data = (args.lean / "Sq28/DiscreteData.lean").read_text(encoding="utf-8")
    cases = (args.lean / "Sq28/DiscreteCases.lean").read_text(encoding="utf-8")
    routes = (args.lean / "Sq28/Routes.lean").read_text(encoding="utf-8")
    contact = (args.lean / "Sq28/ContactData.lean").read_text(encoding="utf-8")
    dual = (args.lean / "Sq28/DualData.lean").read_text(encoding="utf-8")
    checks: dict[str, bool] = {}

    mark_data = pairs(data, "markData")
    checks["markData is the lane's 32 marks at scale 4,000,000"] = mark_data == [
        (int(x * SCALE), int(y * SCALE)) for x, y in marks()
    ] and all((x * SCALE).denominator == 1 and (y * SCALE).denominator == 1 for x, y in marks())

    blocks = re.findall(r"def maskBlock\d\d : Array ℕ := #\[([^\]]*)\]", cases)
    masks = [int(x) for b in blocks for x in re.findall(r"\d+", b)]
    total, canonical, _ = orbits()
    perms = reflections()
    canon_of = lambda s: min(tuple(sorted(p[i] for i in s)) for p in perms)  # noqa: E731
    unset = [tuple(i for i in range(32) if not m >> i & 1) for m in masks]
    checks["72 blocks, 9,094 distinct masks below 2^32, each with 28 bits set"] = (
        len(blocks) == 72 and len(masks) == 9094 and len(set(masks)) == 9094
        and all(0 <= m < 2**32 and len(u) == 4 for m, u in zip(masks, unset))
    )
    checks["the masks' unset labels are one representative of each of the lane's 9,094 classes"] = (
        total == 35960 and len(canonical) == 9094 and sorted(canon_of(u) for u in unset) == canonical
    )
    lex_least = sum(1 for u in unset if canon_of(u) == u)

    sizes = {}
    seen: set[int] = set()
    disjoint = True
    for name in ("focusSet", "mediumSet", "fineSet", "mixedSet", "extraSet"):
        values = numbers(routes, name)
        sizes[name] = len(values)
        disjoint = disjoint and not seen & set(values) and len(set(values)) == len(values) and set(values) <= set(masks)
        seen |= set(values)
    checks["route lists: 78, 11, 14, 6 and 4 masks, disjoint, all among the 9,094"] = disjoint and sizes == {
        "focusSet": 78, "mediumSet": 11, "fineSet": 14, "mixedSet": 6, "extraSet": 4,
    }
    reference_mask = sum(1 << i for i in range(32) if i not in (7, 12, 19, 24))
    checks["refMask omits 7, 12, 19 and 24 in the Lean text"] = (
        "def refMask (i : Label) : Bool := !(i.val == 7 || i.val == 12 || i.val == 19 || i.val == 24)" in data
    )
    checks["the reference mask is among the 9,094 and on the coarse route"] = reference_mask in masks and reference_mask not in seen

    ref_data = pairs(data, "refData")
    upright_text = "decide (i.val ≤ 5 ∨ i.val = 10 ∨ i.val = 15 ∨ i.val = 16 ∨ i.val = 21 ∨ 26 ≤ i.val)" in data
    upright = {i for i in range(32) if i <= 5 or i in (10, 15, 16, 21) or i >= 26}
    k = field()
    side = claimed_side(k)
    _, rows = load_witness(args.witness)
    squares, _ = build(k, rows)
    half = side / 2
    pts = marks()
    best: dict[str, object] | None = None
    for name, (a, b, c, d) in {
        "identity": (1, 0, 0, 1), "reflection in the vertical mid-line": (-1, 0, 0, 1),
        "reflection in the horizontal mid-line": (1, 0, 0, -1), "half turn": (-1, 0, 0, -1),
    }.items():
        owner: dict[int, tuple[Fraction, Fraction, bool]] = {}
        worst = Fraction(0)
        ok = True
        for x, y, ux, uy in squares:
            px, py = x - half, y - half
            qx, qy = a * px + b * py, c * px + d * py
            vx, vy = a * ux + b * uy, c * ux + d * uy
            lo_x, hi_x = qx.enclose(40)
            lo_y, hi_y = qy.enclose(40)
            fx, fy = (lo_x + hi_x) / 2, (lo_y + hi_y) / 2
            wx, wy = [(e.enclose(40)[0] + e.enclose(40)[1]) / 2 for e in (vx, vy)]
            score = [max(abs(wx * (fx - mx) + wy * (fy - my)), abs(-wy * (fx - mx) + wx * (fy - my))) for mx, my in pts]
            label = min(range(32), key=lambda m: score[m])
            if label in owner:
                ok = False
            parallel = vx * vy == 0
            owner[label] = (fx, fy, parallel)
        if not ok or set(owner) != set(range(32)) - {7, 12, 19, 24}:
            continue
        for label, (fx, fy, _) in owner.items():
            rx, ry = ref_data[label]
            worst = max(worst, abs(fx * SCALE - rx), abs(fy * SCALE - ry))
        flags = {label for label, (_, _, parallel) in owner.items() if parallel}
        candidate = {
            "symmetry_from_the_witness": name,
            "largest_difference_in_units_of_1_over_4000000": f"{float(worst):.4f}",
            "within_4_units": worst < 4,
            "upright_labels_equal": flags == upright - {7, 12, 19, 24} and upright_text,
            "upright_count": len(flags),
        }
        if best is None or worst < Fraction(str(best["largest_difference_in_units_of_1_over_4000000"])):
            best = candidate
    checks["refData is within 4 units of the lane's exact centres under a board symmetry"] = bool(best and best["within_4_units"])
    checks["upright is true exactly on the labels of the 16 parallel squares"] = bool(best and best["upright_labels_equal"])
    checks["the four unused entries of refData are (0, 0)"] = all(ref_data[i] == (0, 0) for i in (7, 12, 19, 24)) and len(ref_data) == 32

    rows_c = re.findall(r"⟨(\d+),(none|some \d+),\.(\w+),(\d+),(\d+)⟩", contact)
    wall = [r for r in rows_c if r[1] == "none"]
    pair = [r for r in rows_c if r[1] != "none"]
    distinct = {frozenset((int(r[0]), int(r[1].split()[1]))) for r in pair}
    checks["ContactData: 116 rows, 40 on walls (20 tile and wall pairs), 76 on 44 pairs of tiles"] = (
        len(rows_c) == 116 and len(wall) == 40 and len({(r[0], r[2]) for r in wall}) == 20 and len(pair) == 76 and len(distinct) == 44
    )
    hints = re.findall(r"private def hint(\d+)_(\d)_(\d) : List Hint :=", dual)
    checks["DualData: 168 lists of multipliers, one for each tile, coordinate and sign"] = (
        len(hints) == 168 and len(set(hints)) == 168
        and {int(a) for a, _, _ in hints} == set(range(28)) and {b for _, b, _ in hints} == {"0", "1", "2"} and {c for _, _, c in hints} == {"0", "1"}
    )
    receipt = {
        "program": "r1357_leandata.py",
        "masks": len(masks),
        "masks_that_are_the_lexicographically_least_of_their_class": lex_least,
        "route_sizes": sizes,
        "coarse_route": len(masks) - len(seen),
        "reference": best,
        "checks": checks,
        "verdict": "ACCEPTED" if all(checks.values()) else "REFUSED",
    }
    text = json.dumps(receipt, indent=1, ensure_ascii=False)
    if args.json:
        args.json.write_text(text + "\n", encoding="utf-8")
    print(text)
    return 0 if receipt["verdict"] == "ACCEPTED" else 1


if __name__ == "__main__":
    raise SystemExit(main())
