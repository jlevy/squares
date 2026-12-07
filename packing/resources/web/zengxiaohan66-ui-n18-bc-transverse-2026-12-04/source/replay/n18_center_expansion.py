"""Check the sixteen ways to leave the 0.16 center boxes within radius 0.20."""
from argparse import ArgumentParser
from concurrent.futures import ProcessPoolExecutor, as_completed
from fractions import Fraction as F
from itertools import product
from pathlib import Path
import json

from n18_ab_angles import FULL, clip
from n18_end_joint import ANCHORS, TICKS, bands, chain_links, check, core_boxes, forced_rectangles
from n18_fourteen_positions import TARGET


INNER = F(".16")
OUTER = F(".20")
DIRECTIONS = ((0, -1, "left"), (0, 1, "right"), (1, -1, "down"), (1, 1, "up"))
BRANCHES = {f"{tile}-{d}": (tile, axis, sign, INNER)
            for tile, (axis, sign, d) in product(ANCHORS, DIRECTIONS)}


def position_box():
    return {tile: tuple((p - OUTER, p + OUTER) for p in point)
            for tile, point in ANCHORS.items()}


def geometry_controls():
    windows = position_box()
    assert all(TICKS[0] <= lo <= hi <= bound for frame in windows.values()
               for (lo, hi), bound in zip(frame, TICKS[2:]))
    assert len(chain_links(windows, *FULL)) == 3
    assert set(BRANCHES.values()) == set(product(ANCHORS, range(2), (-1, 1), (INNER,)))


def footprint_survivors(step):
    marks = sorted(set(product(range(4), repeat=2)) - set(TARGET))
    fixed = tuple(forced_rectangles({"squares": [{"name": str(p), "mark": p} for p in marks]}).items())
    windows = position_box()
    counts = {}
    for name, (tile, axis, sign, inner) in BRANCHES.items():
        frame = list(windows[tile])
        lo, hi = frame[axis]
        limit = ANCHORS[tile][axis] + sign * inner
        frame[axis] = (lo, limit) if sign < 0 else (limit, hi)
        counts[name] = sum(bool(core_boxes(tuple(frame), fixed, band)) for band in bands(*FULL, step))
    return counts


def missing(logs):
    proved = {name: set() for name in BRANCHES}
    for path in logs:
        for line in path.read_text(encoding="utf-8").splitlines():
            row = json.loads(line)
            name = row["name"].rsplit("-", 1)[0]
            shell = row["shell"]
            assert (*shell[:3], F(shell[3])) == BRANCHES[name]
            assert F(row["radius"]) == F(row["rest_radius"]) == OUTER
            assert tuple(map(F, row["angle_half_tan"])) == FULL
            assert not row["focus"] and not {"position_limits", "spatial_escape"} & row.keys()
            assert row["line_budgets"] and row["extra_flat_cuts"] and row["fixed_core_boxes"]
            assert row["chain"] and row["directed"]
            box = tuple(tuple(map(F, row["angle_limits"][tile])) for tile in ANCHORS)
            assert all(FULL[0] <= lo < hi <= FULL[1] for lo, hi in box)
            assert row["status"] in {"INFEASIBLE", "UNKNOWN", "FEASIBLE", "OPTIMAL"}
            if row["status"] == "INFEASIBLE":
                proved[name].add(box)
    remaining = {}
    for name, boxes in proved.items():
        open_boxes = [tuple(FULL for _ in ANCHORS)]
        for solved in sorted(boxes):
            open_boxes = [part for entry in open_boxes for part in clip(entry, solved)]
        remaining[name] = open_boxes
    return remaining


def split(box, tiles):
    pieces = [box]
    for tile in tiles:
        k = "ABCD".index(tile)
        refined = []
        for part in pieces:
            a, b = part[k]
            m = (a + b) / 2
            refined.extend(part[:k] + (half,) + part[k + 1:] for half in [(a, m), (m, b)])
        pieces = refined
    return pieces


def main():
    if not __debug__:
        raise SystemExit("Run without -O.")
    p = ArgumentParser(description=__doc__)
    p.add_argument("--logs", nargs="*", type=Path, default=[])
    p.add_argument("--output", type=Path)
    p.add_argument("--by-footprint", action="store_true")
    p.add_argument("--only", nargs="+", choices=tuple(BRANCHES))
    p.add_argument("--split", choices=tuple(ANCHORS), action="append", default=[])
    p.add_argument("--seconds", type=int, default=60)
    p.add_argument("--workers", type=int, default=8)
    p.add_argument("--search-workers", type=int, default=2)
    p.add_argument("--step", type=F, default=F(".005"))
    args = p.parse_args()
    if args.step <= 0:
        p.error("Use a positive angle step.")
    geometry_controls()
    if args.by_footprint:
        for name, count in footprint_survivors(args.step).items():
            print(name, count, "angle bands with a surviving center")
        return 0
    remaining = missing(args.logs)
    if args.output is None:
        for name, boxes in remaining.items():
            print(name, len(boxes), "remaining")
            for box in boxes:
                print({tile: list(map(str, span)) for tile, span in zip(ANCHORS, box)})
        return int(any(remaining.values()))
    if args.output.resolve() in {path.resolve() for path in args.logs}:
        p.error("Use a new output log.")
    with ProcessPoolExecutor(args.workers) as pool, args.output.open("w", encoding="utf-8") as out:
        tasks = []
        for name in args.only or BRANCHES:
            pieces = [part for box in remaining[name] for part in split(box, args.split)]
            for i, box in enumerate(pieces, 1):
                job = f"{name}-{i}", OUTER, *FULL, args.step, 65536, args.seconds, ()
                tasks.append(pool.submit(check, job, shell=BRANCHES[name], search_workers=args.search_workers,
                                         use_chain=True, use_directed=True, angle_limits=dict(zip(ANCHORS, box)),
                                         use_line_budgets=True, extra_flat_cuts=True, use_fixed_core=True))
        for task in as_completed(tasks):
            row = task.result()
            print(json.dumps(row), file=out, flush=True)
            print(row["name"], row["status"], flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
