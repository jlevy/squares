"""Lane r1218: measurements on the decided packing, against T-285 and the project's receipts.

usage: r1218_measure.py TANGENT_CERT REGISTER_WITNESS_YAML SQPACK_VERIFY_JSON OUT_JSON

Not part of the frozen checker: written after the checker and the controls had
run on the subject and before any program, README, note or replay log of the
source was read. It decides nothing about the bound. Exact where it says so; the
angles are binary64.

1. The shape of the certificate: the least pair margin and the least wall slack as
   rationals and against 1e-74; how many margins and slacks equal them or lie
   within a factor 2; the pairs between 1e-30 and 1e-3; the near walls by wall.
2. The orientation classes of the subject and of T-285: the squares grouped by
   their exact edge direction modulo a quarter turn, with the size and binary64
   angle of each class. T-285 is read from the house witness on ``main``
   (``packing/witnesses/known-best/n-199.yaml``), whose lists run over several
   lines, by a strict line reader written here.
3. Whether the least pair margin and the least wall slack equal, as rationals, the
   ``minimum_best_pair_gap`` and ``minimum_containment_clearance`` that the
   project's ``packing-witness verify`` printed for the subject's witness file.
"""

from __future__ import annotations

import json
import math
import os
import re
import sys
from collections import Counter
from fractions import Fraction as Fr

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import r1198_exact as ex  # noqa: E402
import r1214_forms as fm  # noqa: E402

E9 = Fr(1, 10**9)
E74 = Fr(1, 10**74)
_ITEM = re.compile(r"    - '?([^' ]+)'?")


def read_register_witness(path: str) -> ex.Packing:
    """The house witness at 199: a centre-basis Witness/v2 whose lists run over lines."""
    with open(path, encoding="ascii") as fh:
        text = fh.read()
    head, body = text.split("\n  squares:\n", 1)
    sides = [line.split(": ", 1)[1].strip("'") for line in head.split("\n") if line.startswith("  side: ")]
    reps = [line for line in head.split("\n") if line.startswith("  representation: ")]
    if len(sides) != 1 or reps != ["  representation: center-basis"]:
        raise ex.ReaderError("the house witness header is not one centre-basis side")
    lines = body.rstrip("\n").split("\n")
    end = next((k for k, line in enumerate(lines) if not line.startswith("    ") and not line.startswith("  - id: ")), len(lines))
    lines = lines[:end]  # the squares block ends at the next key of the witness (the house file's claim)
    if len(lines) % 7:
        raise ex.ReaderError("the squares block is not seven lines a square")
    squares = []
    for k in range(len(lines) // 7):
        block = lines[7 * k : 7 * k + 7]
        if block[0] != f"  - id: {k + 1}" or block[1] != "    center:" or block[4] != "    basis:":
            raise ex.ReaderError(f"square {k + 1}: unexpected layout")
        vals = []
        for line in (block[2], block[3], block[5], block[6]):
            m = _ITEM.fullmatch(line)
            if not m:
                raise ex.ReaderError(f"square {k + 1}: unexpected list item {line[:40]!r}")
            vals.append(ex.scalar(m.group(1)))
        squares.append(fm.square_from_basis(*vals))
    return ex.Packing(len(squares), ex.scalar(sides[0]), squares, "register-witness")


def direction_class(s: ex.Square) -> tuple[Fr, Fr]:
    """The exact edge direction of a square, turned by quarter turns into x > 0, y >= 0."""
    (x0, y0), (x1, y1) = s.corners[0], s.corners[1]
    ux, uy = x0 - x1, y0 - y1
    for _ in range(4):
        if ux > 0 and uy >= 0:
            return ux, uy
        ux, uy = -uy, ux
    raise AssertionError("no quarter turn of a nonzero direction lies in the first quadrant")


def classes(p: ex.Packing) -> dict:
    count = Counter(direction_class(s) for s in p.squares)
    axis = count.pop((Fr(1), Fr(0)), 0)
    rows = sorted(((n, math.degrees(math.atan2(float(uy), float(ux)))) for (ux, uy), n in count.items()), key=lambda r: (-r[0], r[1]))
    return {
        "axis_parallel": axis,
        "turned": sum(count.values()),
        "turned_directions": len(count),
        "class_sizes": [n for n, _ in rows],
        "classes_size_and_angle_degrees_binary64": [[n, round(a, 6)] for n, a in rows],
        "turned_within_1_degree_of_upright": sum(n for n, a in rows if a < 1 or a > 89),
    }


def margins(p: ex.Packing) -> tuple[dict[tuple[int, int], Fr], Fr, tuple[int, int]]:
    """Pairs of margin below 1e-3 with their exact margin, and the least margin."""
    sq = p.squares
    out: dict[tuple[int, int], Fr] = {}
    least: tuple[Fr, tuple[int, int]] | None = None
    for i in range(len(sq)):
        for j in range(i + 1, len(sq)):
            a, b = sq[i], sq[j]
            if abs(a.centre[0] - b.centre[0]) >= 2 or abs(a.centre[1] - b.centre[1]) >= 2:
                continue  # margin above 1/2: each square lies in the disc of radius sqrt(2)/2 about its centre
            m = ex.sat_pair(a, b)["margin"]
            if least is None or m < least[0]:
                least = (m, (i + 1, j + 1))
            if m < Fr(1, 1000):
                out[(i + 1, j + 1)] = m
    assert least is not None
    return out, least[0], least[1]


def main(argv: list[str]) -> int:
    cert_path, house_path, sqpack_path, out_path = argv[1:5]
    p = fm.read_tangent_cert(cert_path).packing
    q = read_register_witness(house_path)
    near, least, least_pair = margins(p)
    vals = list(near.values())
    slacks = [(v, i + 1, w) for i, s in enumerate(p.squares) for w, v in zip(ex.WALLS, ex.wall_slacks(s, p.side), strict=True)]
    least_wall = min(v for v, *_ in slacks)
    extent = max(max(s.bbox[1], s.bbox[3]) for s in p.squares)
    lowest = min(min(s.bbox[0], s.bbox[2]) for s in p.squares)
    with open(sqpack_path, encoding="ascii") as fh:
        sqpack = json.load(fh)
    out = {
        "lane": "r1218",
        "subject": os.path.basename(cert_path),
        "n": len(p.squares),
        "margins": {
            "least_margin": ex.frac_str(least),
            "least_margin_pair": list(least_pair),
            "least_margin_minus_1e-74": ex.sci(least - E74, 12),
            "pairs_equal_to_the_least_exactly": sum(1 for m in vals if m == least),
            "pairs_within_a_factor_2_of_the_least": sum(1 for m in vals if m < 2 * least),
            "pairs_from_1e-74_less_1e-80_to_1e-74_plus_1e-80": sum(1 for m in vals if abs(m - E74) < Fr(1, 10**80)),
            "pairs_below_1e-50": sum(1 for m in vals if m < Fr(1, 10**50)),
            "pairs_from_1e-50_to_1e-9": sorted([i, j, ex.sci(m, 6)] for (i, j), m in near.items() if Fr(1, 10**50) <= m < E9),
            "pairs_from_1e-9_to_1e-3": sorted([i, j, ex.sci(m, 6)] for (i, j), m in near.items() if E9 <= m),
            "largest_margin_below_1e-50": ex.sci(max((m for m in vals if m < Fr(1, 10**50)), default=Fr(0)), 6),
        },
        "walls": {
            "least_slack": ex.frac_str(least_wall),
            "slacks_equal_to_the_least_exactly": sum(1 for v, *_ in slacks if v == least_wall),
            "slacks_below_1e-9_by_wall": dict(Counter(w for v, _, w in slacks if v < E9)),
            "slacks_below_1e-9": sum(1 for v, *_ in slacks if v < E9),
            "slacks_zero": sum(1 for v, *_ in slacks if v == 0),
            "side_minus_largest_corner_coordinate": ex.frac_str(p.side - extent),
            "least_corner_coordinate": ex.frac_str(lowest),
        },
        "orientation_classes": {"subject": classes(p), "t285_house_witness": classes(q)},
        "t285_house_witness_side": ex.frac_str(q.side),
        "project_verifier": {
            "verification_passed": sqpack.get("verification_passed"),
            "pairs_tested": sqpack.get("pairs_tested"),
            "side_equals": ex.scalar(sqpack["side"]) == p.side,
            "minimum_best_pair_gap_equals_least_margin": ex.scalar(sqpack["minimum_best_pair_gap"]) == least,
            "minimum_containment_clearance_equals_least_wall_slack": ex.scalar(sqpack["minimum_containment_clearance"]) == least_wall,
        },
    }
    with open(out_path, "w", encoding="ascii") as fh:
        json.dump(out, fh, indent=1)
        fh.write("\n")
    short = {k: v for k, v in out.items() if k != "margins"}
    print(json.dumps(short)[:4000])
    print("margins", {k: (v if not isinstance(v, list) else len(v)) for k, v in out["margins"].items()})
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
