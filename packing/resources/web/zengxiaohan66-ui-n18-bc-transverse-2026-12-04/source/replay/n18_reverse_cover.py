"""Cover the angle boxes for simultaneous reversed rotations."""
from argparse import ArgumentParser
from concurrent.futures import ProcessPoolExecutor, as_completed
from fractions import Fraction as F
from itertools import combinations
from pathlib import Path
import json

from n18_ab_angles import clip
from n18_end_joint import ANCHORS, bands, check
from n18_free_angles import LARGE, MAX_U, OUTER, SMALL
from n18_free_angles_audit import controls


def cases(counts):
    return tuple("".join(tiles) for size in counts for tiles in combinations(ANCHORS, size))


def rows(path):
    data = path.read_text(encoding="utf-8")
    if path.suffix == ".jsonl":
        yield from map(json.loads, data.splitlines())
    else:
        yield json.loads(data)


def archive_logs(directory):
    patterns = ("n18_free_?_one_reverse.json", "n18_reverse_*_first.json", "n18_reverse_*_split*.jsonl")
    return sorted({path for pattern in patterns for path in directory.glob(pattern)})


def log_box(row, bc_transverse=False):
    controls(row)
    assert bool(row.get("bc_transverse")) == bc_transverse
    assert "active_tilts" not in row
    assert tuple(map(F, row["angle_half_tan"])) == (0, MAX_U)
    assert not row.get("angle_limits")
    assert set(row["groups"]) == set(ANCHORS)
    case = "".join(tile for tile in ANCHORS if row["groups"][tile] == ["negative"])
    assert row["groups"] == {tile: ["negative" if tile in case else "middle"] for tile in ANCHORS}
    extent = row.get("negative_magnitudes", {tile: ["0", str(MAX_U)] for tile in case})
    assert set(case) == set(extent)
    box = tuple(tuple(map(F, extent[tile])) for tile in case)
    assert all(0 <= a < b <= MAX_U for a, b in box)
    return case, box


def remaining(paths, counts, bc_transverse=False):
    open_boxes = {case: [((F(0), MAX_U),) * len(case)] for case in cases(counts)}
    for path in paths:
        for row in rows(path):
            case, box = log_box(row, bc_transverse)
            if case in open_boxes and row["status"] == "INFEASIBLE":
                open_boxes[case] = [part for entry in open_boxes[case] for part in clip(entry, box)]
    return open_boxes


def bisect(box, index=None):
    if index is None:
        index = max(range(len(box)), key=lambda i: box[i][1] - box[i][0])
    a, b = box[index]
    m = (a + b) / 2
    return [box[:index] + (half,) + box[index + 1:] for half in ((a, m), (m, b))]


def task(case, box, step, seconds, workers, full_chord=False, bc_transverse=False):
    signs = {n: -1 if n in case else 1 for n in ANCHORS}
    limits = dict.fromkeys(ANCHORS, (SMALL, LARGE))
    limits.update(zip(case, box))
    domains = {tile: tuple((band, signs[tile]) for band in bands(a, b, step))
               for tile, (a, b) in limits.items()}
    assert all((1 + a)**2 < 2 for poses in domains.values() for (a, _), _ in poses)
    job = f"reverse-{case}", OUTER, F(0), MAX_U, step, 65536, seconds, ()
    row = check(job, search_workers=workers, use_line_budgets=True, extra_flat_cuts=True,
                use_fixed_core=True, signed_domains=domains, full_chord=full_chord, bc_transverse=bc_transverse)
    row["groups"] = {n: ["negative" if n in case else "middle"] for n in ANCHORS}
    row["negative_magnitudes"] = {n: list(map(str, span)) for n, span in zip(case, box)}
    return row


def main():
    if not __debug__:
        raise SystemExit("Run without -O.")
    p = ArgumentParser(description=__doc__)
    p.add_argument("--logs", nargs="*", type=Path, default=[])
    p.add_argument("--archive", type=Path)
    p.add_argument("--output", type=Path)
    p.add_argument("--counts", nargs="+", type=int, choices=(1, 2, 3, 4), default=[2])
    p.add_argument("--only", nargs="+", choices=cases((1, 2, 3, 4)))
    p.add_argument("--bisect", type=int, default=0)
    p.add_argument("--split", nargs="+", choices=tuple(ANCHORS), default=[])
    p.add_argument("--magnitude", nargs=3, action="append", default=[], metavar=("TILE", "LOW", "HIGH"))
    p.add_argument("--step", type=F, default=F(".02"))
    p.add_argument("--seconds", type=int, default=70)
    p.add_argument("--workers", type=int, default=6)
    p.add_argument("--search-workers", type=int, default=2)
    p.add_argument("--full-chord", action="store_true")
    p.add_argument("--bc-transverse", action="store_true")
    a = p.parse_args()
    if not 0 < a.step <= F(".04") or a.bisect < 0:
        p.error("Use an angle step in (0, 0.04] and a nonnegative number of bisections.")
    if a.bc_transverse and (a.counts != [4] or a.archive):
        p.error("Use --counts 4 and pass the transverse logs explicitly with --logs.")
    logs = a.logs + (archive_logs(a.archive) if a.archive else [])
    gaps = remaining(logs, a.counts, a.bc_transverse)
    if a.only and not set(a.only) <= gaps.keys():
        p.error("Choose cases whose lengths are included in --counts.")
    selected = a.only or gaps
    if any(tile not in case for case in selected for tile in a.split):
        p.error("Only split the angles of reversed tiles in every selected case.")
    restricted = {}
    for tile, lo, hi in a.magnitude:
        x, y = F(lo), F(hi)
        if not all(tile in case for case in selected) or not 0 <= x < y <= MAX_U:
            p.error("Only restrict reversed coordinates to intervals in [0, 0.41422].")
        restricted[tile] = x, y
    if restricted:
        for case in selected:
            window = tuple(restricted.get(tile, (F(0), MAX_U)) for tile in case)
            intersection = [tuple((max(a, c), min(b, d)) for (a, b), (c, d) in zip(box, window))
                            for box in gaps[case]]
            nonempty = [box for box in intersection if all(a <= b for a, b in box)]
            gaps[case] = ([window] if any(any(a == b for a, b in box) for box in nonempty) else nonempty)
    if a.output is None:
        for case, boxes in gaps.items():
            if a.only and case not in a.only:
                continue
            print(case, len(boxes), "remaining")
            for box in boxes:
                print({n: list(map(str, span)) for n, span in zip(case, box)})
        return int(any(gaps[case] for case in a.only or gaps))
    if a.output.resolve() in {path.resolve() for path in logs}:
        p.error("Use a new output log.")
    with ProcessPoolExecutor(max_workers=a.workers) as pool, a.output.open("w", encoding="utf-8") as out:
        jobs = []
        for case in selected:
            boxes = gaps[case]
            for _ in range(a.bisect):
                boxes = [piece for box in boxes for piece in bisect(box)]
            for tile in a.split:
                boxes = [piece for box in boxes for piece in bisect(box, case.index(tile))]
            jobs.extend(pool.submit(task, case, box, a.step, a.seconds, a.search_workers, a.full_chord,
                                    a.bc_transverse)
                        for box in boxes)
        for job in as_completed(jobs):
            row = job.result()
            print(json.dumps(row), file=out, flush=True)
            print(row["name"], row["status"], row["negative_magnitudes"], flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
