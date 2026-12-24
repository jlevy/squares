"""Differential test for the review of issue 1405: the checker's bounds against exact values.

Written after exact/verify_exact.c was read. It loads the source's own test harness
(exact/test_exact.c, which includes verify_exact.c unchanged and exposes its `bound` and
its search) as a shared library, asks it for the lower bound of mu(Q) - 1 on a box, and
compares that with the exact value of mu(Q) - 1 at points of the box, computed by this
lane's clean-room evaluator (r1405_spot.py), which shares nothing with the source. A
bound above an exact value at a point of its box is a violation: the checker would be
unsound there.

Part 1 takes random boxes of every size, many of them placed on walls, integer lines,
cell boundaries, u = 0 and the largest u. Part 2 takes boxes the checker's own search
accepts; a start box in which that search leaves a box open is counted and left out.
The source has a test of the same shape (exact/test_exact.py) with its own exact
evaluator; this one replaces that evaluator and the choice of boxes.

Usage: r1405_diff.py LIBRARY CERT SEED BOXES OUT.json
"""

from __future__ import annotations

import ctypes
import json
import random
import sys
import time
from fractions import Fraction
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from r1405_spot import Measure, square

F_BITS = 48
M_BITS = 50
ONE = 1 << F_BITS
FAIL_BELOW = -(1 << 60)
TICKS = 144 * 2**44


def exact_ticks(m: Measure, x: int, y: int, u: int) -> Fraction:
    """mu(Q) - 1 in ticks; x and y in 2^-48 of a cell, u in 2^-50."""
    poly, _ = square(Fraction(x, 12 * ONE), Fraction(y, 12 * ONE), Fraction(u, 1 << M_BITS))
    return (m.measure(poly) - 1) * TICKS


def points(rng: random.Random, box: list[int]) -> list[tuple[int, int, int]]:
    """The centre, two corners and two inner points of the box; u is kept above 0."""
    out: list[tuple[int, int, int]] = []
    for r in range(5):
        if r == 0:
            parts = [Fraction(1, 2)] * 3
        elif r < 3:
            parts = [Fraction(rng.choice((0, 1))) for _ in range(3)]
        else:
            parts = [Fraction(rng.randrange(1025), 1024) for _ in range(3)]
        p = [int(box[2 * e] + parts[e] * (box[2 * e + 1] - box[2 * e])) for e in range(3)]
        out.append((p[0], p[1], max(p[2], 1)))
    return out


def random_box(rng: random.Random, starts: int, umax: int) -> list[int]:
    size = 2.0 ** rng.uniform(-30, 0)
    widths = [max(2, int(size * 2.0 ** rng.uniform(-8, 0) * ONE)) for _ in range(2)]
    wu = max(2, int(size * 2.0 ** rng.uniform(-8, 0) * (1 << M_BITS) / 24))
    low: list[int] = []
    for e in range(2):
        r = rng.random()
        if r < 0.25:  # on an integer line or a wall, or a hair from it
            v = rng.randrange(starts + 1) * 12 * ONE + rng.choice((-1, 0, 1)) * rng.randrange(
                1 + int(size * ONE)
            )
        elif r < 0.45:  # on a cell boundary, or a hair from it
            v = rng.randrange(12 * starts) * ONE + rng.choice((-1, 0, 1)) * rng.randrange(
                1 + widths[e]
            )
        else:
            v = rng.randrange(12 * starts * ONE)
        low.append(min(max(v, 0), 12 * starts * ONE - widths[e]))
    r = rng.random()
    if r < 0.2:
        u0 = 0
    elif r < 0.35:
        u0 = max(0, umax - wu - rng.randrange(1 + 4 * wu))
    elif r < 0.65:
        u0 = int(2.0 ** rng.uniform(-24, -2) * (1 << M_BITS))
    else:
        u0 = rng.randrange(umax - 4)
    u1 = min(umax, u0 + wu)
    return [low[0], low[0] + widths[0], low[1], low[1] + widths[1], min(u0, u1 - 1), u1]


def main(argv: list[str]) -> int:
    library, cert, seed, boxes, out_path = argv[1], argv[2], int(argv[3]), int(argv[4]), argv[5]
    lib = ctypes.CDLL(library)
    i64 = ctypes.c_int64
    lib.t_info.restype = i64
    lib.t_load.argtypes = [ctypes.c_char_p]
    removed = int(lib.t_load(cert.encode()))
    starts = int(lib.t_info(2))
    umax = int(lib.t_info(3))
    m = Measure(Path(cert))
    rng = random.Random(seed)
    report: dict[str, object] = {
        "seed": seed,
        "side": m.side,
        "c": removed,
        "start_columns": starts,
    }
    violations: list[dict[str, object]] = []

    def check(box: list[int], bound: int) -> Fraction | None:
        if bound <= FAIL_BELOW:
            return None
        least = min(exact_ticks(m, *p) for p in points(rng, box))
        if bound > least and len(violations) < 20:
            violations.append({"box": box, "bound": bound, "least_exact": float(least)})
        return least - bound

    started = time.process_time()
    gaps: list[Fraction] = []
    finite = positive = bad = 0
    kinds = [0, 0]
    for _ in range(boxes):
        box = random_box(rng, starts, umax)
        out = (i64 * 3)()
        lib.t_bound((i64 * 6)(*box), out)
        bound = max(int(out[0]), int(out[1]), int(out[2]))
        gap = check(box, bound)
        if gap is None:
            continue
        finite += 1
        positive += bound > 0
        kinds[int(out[2]) > int(out[1])] += 1
        bad += gap < 0
        gaps.append(gap)
    report["random_boxes"] = {
        "boxes": boxes,
        "with_a_bound": finite,
        "bound_positive": positive,
        "small_tilt_bound_is_the_larger": kinds[0],
        "first_order_bound_is_the_larger": kinds[1],
        "violations": bad,
        "least_exact_minus_bound_ticks": float(min(gaps)),
        "cpu_seconds": round(time.process_time() - started, 1),
    }

    started = time.process_time()
    gaps = []
    bad = taken = left_open = 0
    store = (i64 * 7000)()
    while taken < boxes:
        i, j, r = rng.randrange(starts), rng.randrange(starts), rng.randrange(144 * 27)
        rate = rng.choice((3, 30, 300))
        count = int(
            lib.t_accepted(i, j, r, ctypes.c_uint64(rng.randrange(1 << 40)), rate, 12, store)
        )
        if count < 0:  # the search left a box open: not a start box of accepted boxes
            left_open += 1
            continue
        for e in range(count):
            row = [int(v) for v in store[7 * e : 7 * e + 7]]
            gap = check(row[:6], row[6])
            if gap is not None:
                taken += 1
                bad += gap < 0
                gaps.append(gap)
    report["accepted_boxes"] = {
        "boxes": taken,
        "start_boxes_left_out_because_the_search_left_a_box_open": left_open,
        "violations": bad,
        "least_exact_minus_bound_ticks": float(min(gaps)),
        "cpu_seconds": round(time.process_time() - started, 1),
    }
    report["first_violations"] = violations
    Path(out_path).write_text(json.dumps(report, indent=1) + "\n", encoding="utf-8")
    sys.stdout.write(
        json.dumps({k: v for k, v in report.items() if k != "first_violations"}) + "\n"
    )
    return 1 if violations else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
