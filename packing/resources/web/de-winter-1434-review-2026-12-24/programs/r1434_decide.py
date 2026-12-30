"""The covering statement of one grid, decided by the clean room of the review of issue 1246.

A thin adapter, written before any program of `lower_bounds_dec16` was opened. It imports
the first-party modules of `packing/resources/web/de-winter-1246-review-2026-12-14/programs/`
unchanged (`r1246_exact`, `r1246_decide_core_v2` and the grid loader of
`r1246_run_cleanroom`), which were written blind to the author's programs, and points them
at a three-line grid file of the folder: a `micro` grid, or the finite board of a `period`
field. The statement decided is: every unit square inside the board captures at least 1
from the density. With BOARD_SIDE the density keeps its own frame, is zero outside it and
sits concentric in the larger board (the folder's "extra strip" rows).

Unlike the driver it wraps, this one works through the 128 base angle intervals one at a
time in each of two processes and stops a process when its CPU time passes half of the
cap, so that a board too large for the cap is recorded with the intervals it did decide
instead of with nothing.

Usage: python -I r1434_decide.py R1246_PROGRAMS BUILD_DIR OUT_JSON CAP_CPU_SECONDS
           GRID_FILE [BOARD_SIDE]
"""

from __future__ import annotations

import dataclasses
import hashlib
import importlib
import json
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from fractions import Fraction
from pathlib import Path
from typing import Any

BINS = 128
T_END = Fraction(83, 200)


def work(args: tuple[Any, ...]) -> dict[str, Any]:
    programs, lib_path, encoded, max_rect_w, side_num, side_den, bins, cap = args
    sys.path.insert(0, programs)
    core = importlib.import_module("r1246_decide_core_v2")
    start = time.process_time()
    done: list[int] = []
    nodes = leaves = 0
    least = (1 << 64) - 1
    for b in bins:
        if time.process_time() - start > cap:
            break
        lo, hi = T_END * b / BINS, T_END * (b + 1) / BINS
        res = core._worker_v2(  # noqa: SLF001
            (
                lib_path,
                encoded,
                max_rect_w,
                side_num,
                side_den,
                [(lo.numerator, lo.denominator, hi.numerator, hi.denominator)],
                14,
                6,
                10,
            )
        )
        if not res["ok"]:
            return {
                "failed": b,
                "detail": res,
                "done": done,
                "cpu_s": time.process_time() - start,
            }
        done.append(b)
        nodes += res["nodes"]
        leaves += res["leaves"]
        least = min(least, res["least_accepted"])
    return {
        "failed": None,
        "done": done,
        "nodes": nodes,
        "leaves": leaves,
        "least": least,
        "cpu_s": time.process_time() - start,
    }


def main(argv: list[str]) -> int:
    programs, build_dir, out_path, cap = argv[1], Path(argv[2]), Path(argv[3]), float(argv[4])
    grid_path = Path(argv[5])
    sys.path.insert(0, programs)
    core = importlib.import_module("r1246_decide_core_v2")
    core1 = importlib.import_module("r1246_decide_core")
    exact = importlib.import_module("r1246_exact")
    runner = importlib.import_module("r1246_run_cleanroom")

    raw = grid_path.read_bytes()
    header = [int(x) for x in raw.decode("ascii").splitlines()[0].split()]
    aux, side = header[0], Fraction(header[1], header[3])
    spec, meta = runner.load_grid_as_fieldspec(grid_path, aux, side)
    board = Fraction(argv[6]) if len(argv) > 6 else side
    if board < side:
        raise SystemExit("BOARD_SIDE is below the grid side")
    spec = dataclasses.replace(spec, side=board)
    prem = exact.check_field_premises(spec)
    result: dict[str, Any] = {
        "grid": grid_path.name,
        "sha256": hashlib.sha256(raw).hexdigest(),
        "header_count": aux,
        "grid_side": str(side),
        "board_side": str(board),
        "loader_ok": meta["ok"],
        "premises_ok": prem["ok"],
        "count_minus_mass": str(prem.get("n_minus_total")),
        "cap_cpu_s": cap,
    }
    if not (meta["ok"] and prem["ok"]):
        result["status"] = "PREMISES_FAIL"
        out_path.write_text(json.dumps(result, indent=1, default=str) + "\n", encoding="utf-8")
        return 1
    lib_path = str(core.compile_core_v2(build_dir))
    encoded = core1.encode_rects(prem["rects"])
    encoded.sort(key=lambda row: row[4])
    max_rect_w = max((row[6] - row[4] for row in encoded), default=0)
    jobs = [
        (
            programs,
            lib_path,
            encoded,
            max_rect_w,
            board.numerator,
            board.denominator,
            bins,
            cap / 2,
        )
        for bins in (list(range(0, BINS, 2)), list(range(1, BINS, 2)))
    ]
    t0 = time.perf_counter()
    with ProcessPoolExecutor(max_workers=2) as pool:
        parts = list(pool.map(work, jobs))
    done = sorted(b for p in parts for b in p["done"])
    failed = [p["failed"] for p in parts if p["failed"] is not None]
    result.update(
        {
            "intervals_decided": len(done),
            "intervals_total": BINS,
            "intervals_not_reached": [b for b in range(BINS) if b not in done],
            "failed_intervals": failed,
            "nodes": sum(p.get("nodes", 0) for p in parts),
            "leaves": sum(p.get("leaves", 0) for p in parts),
            "cpu_s": round(sum(p["cpu_s"] for p in parts), 1),
            "wall_s": round(time.perf_counter() - t0, 1),
        }
    )
    if failed:
        result["status"] = "NOT_DECIDED"
        result["failure"] = [p.get("detail") for p in parts if p["failed"] is not None]
    elif len(done) == BINS:
        least = min(p["least"] for p in parts)
        result["status"] = "DECIDED"
        result["least_excess"] = least / (1 << 48) - 1.0
    else:
        result["status"] = "UNDECIDED_AT_CAP"
    out_path.write_text(json.dumps(result, indent=1, default=str) + "\n", encoding="utf-8")
    sys.stdout.write(
        f"{result['grid']} board {float(board):.9f}: {result['status']} "
        f"{len(done)}/{BINS} intervals, {result['cpu_s']} CPU-s\n"
    )
    return 0 if result["status"] == "DECIDED" else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
