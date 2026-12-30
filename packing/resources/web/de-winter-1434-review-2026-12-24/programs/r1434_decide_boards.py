"""The covering statement of several grids, decided one angle interval at a time and resumable.

Written on 30 December 2026, after the container of the first sitting was lost and after
the folder's programs had been listed but before `micro/fullgrid.py`, `micro/blocks.py` or
any C++ file of the folder was opened. It replaces `r1434_decide.py` as the program that
was run: the statement, the first-party core and its parameters are the same (the modules
of `packing/resources/web/de-winter-1246-review-2026-12-14/programs/`, imported unchanged,
128 base intervals of t = tan(theta / 2) on [0, 83/200], root depth 14, child depth 6, at
most 10 angular bisections). What differs is the bookkeeping: each interval is one task of
a process pool, its result is appended to a line-per-interval file as soon as it returns,
and a rerun skips the intervals that file already holds, so a stopped run loses only the
tasks in flight.

The statement decided for one board: every closed unit square inside the board [0, B]^2
captures at least 1 from the density of the grid file, which keeps its own frame [0, L]^2,
is zero outside it and sits concentric in the board when B > L. The mass premise (total
mass below the header count, exact) is checked before any interval is started.

Usage: python -I r1434_decide_boards.py R1246_PROGRAMS BUILD_DIR OUT_DIR WORKERS
           BOARD [BOARD ...]
       BOARD is GRID_FILE or GRID_FILE@BOARD_SIDE (a decimal or a fraction).
       With the environment variable R1434_MUTATE set to `dens:NUM/DEN`, every density is
       scaled by that factor before the premises are checked (negative controls only); the
       output name then carries the mutation. With R1434_STOP_ON_FAIL=1 a board is left at
       its first undecided interval, which is all a negative control needs. With
       R1434_BINS set to a comma-separated list, only those of the 128 angle intervals are
       run, in that order; a board so restricted is reported INCOMPLETE unless one fails.
"""

from __future__ import annotations

import dataclasses
import hashlib
import importlib
import json
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from fractions import Fraction
from pathlib import Path
from typing import Any

BINS = 128
T_END = Fraction(83, 200)
ROOT_DEPTH, CHILD_DEPTH, MAX_ANG_SPLITS = 14, 6, 10

_STATE: dict[str, Any] = {}


def _init(
    programs: str, lib_path: str, encoded: list[Any], max_rect_w: int, side: Fraction
) -> None:
    sys.path.insert(0, programs)
    _STATE["core"] = importlib.import_module("r1246_decide_core_v2")
    _STATE["args"] = (lib_path, encoded, max_rect_w, side.numerator, side.denominator)


def _task(b: int) -> dict[str, Any]:
    core = _STATE["core"]
    lib_path, encoded, max_rect_w, side_num, side_den = _STATE["args"]
    lo, hi = T_END * b / BINS, T_END * (b + 1) / BINS
    start = time.process_time()
    res = core._worker_v2(  # noqa: SLF001
        (
            lib_path,
            encoded,
            max_rect_w,
            side_num,
            side_den,
            [(lo.numerator, lo.denominator, hi.numerator, hi.denominator)],
            ROOT_DEPTH,
            CHILD_DEPTH,
            MAX_ANG_SPLITS,
        )
    )
    out = {"bin": b, "cpu_s": round(time.process_time() - start, 2)}
    out.update(
        {k: (v if isinstance(v, (int, bool, str, list)) else str(v)) for k, v in res.items()}
    )
    return out


def decide_board(
    programs: str, build_dir: Path, out_dir: Path, workers: int, board_arg: str
) -> dict[str, Any]:
    core = importlib.import_module("r1246_decide_core_v2")
    core1 = importlib.import_module("r1246_decide_core")
    exact = importlib.import_module("r1246_exact")
    runner = importlib.import_module("r1246_run_cleanroom")

    grid_arg, _, board_text = board_arg.partition("@")
    grid_path = Path(grid_arg)
    raw = grid_path.read_bytes()
    header = [int(x) for x in raw.decode("ascii").splitlines()[0].split()]
    count, side = header[0], Fraction(header[1], header[3])
    spec, meta = runner.load_grid_as_fieldspec(grid_path, count, side)
    board = Fraction(board_text) if board_text else side
    if board < side:
        raise SystemExit("BOARD_SIDE is below the grid side")
    name = grid_path.stem + (f"@{board_text}" if board_text else "")
    mutate = os.environ.get("R1434_MUTATE", "")
    if mutate:
        kind, _, value = mutate.partition(":")
        if kind != "dens":
            raise SystemExit("unknown mutation")
        factor = Fraction(value)
        spec = dataclasses.replace(
            spec,
            rows=tuple(dataclasses.replace(r, mass=r.mass * factor) for r in spec.rows),
            declared_total=None,
        )
        name += f"~dens-{value.replace('/', 'over')}"
    spec = dataclasses.replace(spec, side=board)
    prem = exact.check_field_premises(spec)
    result: dict[str, Any] = {
        "name": name,
        "grid": grid_path.name,
        "sha256": hashlib.sha256(raw).hexdigest(),
        "header_count": count,
        "grid_side": str(side),
        "board_side": str(board),
        "mutation": mutate or None,
        "loader_ok": meta["ok"],
        "premises_ok": prem["ok"],
        "premise_errors": prem["errors"],
        "total_mass": prem["total_mass"],
        "count_minus_mass": prem["n_minus_total"],
        "board_rects": prem["board_rects"],
        "bins": BINS,
        "t_end": str(T_END),
        "depths": [ROOT_DEPTH, CHILD_DEPTH, MAX_ANG_SPLITS],
    }
    summary_path = out_dir / f"decide-{name}.json"
    lines_path = out_dir / f"decide-{name}.jsonl"
    if not (meta["ok"] and prem["ok"]):
        result["status"] = "PREMISES_FAIL"
        summary_path.write_text(json.dumps(result, indent=1) + "\n", encoding="utf-8")
        return result

    done: dict[int, dict[str, Any]] = {}
    if lines_path.exists():
        for line in lines_path.read_text(encoding="utf-8").splitlines():
            rec = json.loads(line)
            done[rec["bin"]] = rec
    todo = [b for b in range(BINS) if b not in done]
    if only := os.environ.get("R1434_BINS"):
        todo = [int(b) for b in only.split(",") if int(b) not in done]
    lib_path = str(core.compile_core_v2(build_dir))
    encoded = core1.encode_rects(prem["rects"])
    encoded.sort(key=lambda row: row[4])
    max_rect_w = max((row[6] - row[4] for row in encoded), default=0)
    t0 = time.perf_counter()
    stop_on_fail = bool(mutate) or os.environ.get("R1434_STOP_ON_FAIL") == "1"
    if todo:
        with (
            lines_path.open("a", encoding="utf-8") as fh,
            ProcessPoolExecutor(
                max_workers=workers,
                initializer=_init,
                initargs=(programs, lib_path, encoded, max_rect_w, board),
            ) as pool,
        ):
            futures = [pool.submit(_task, b) for b in todo]
            for fut in as_completed(futures):
                rec = fut.result()
                done[rec["bin"]] = rec
                fh.write(json.dumps(rec) + "\n")
                fh.flush()
                if stop_on_fail and not rec["ok"]:
                    for other in futures:
                        other.cancel()
                    break
    failed = sorted(b for b, r in done.items() if not r["ok"])
    result.update(
        {
            "intervals_decided": sum(1 for r in done.values() if r["ok"]),
            "intervals_failed": failed,
            "intervals_not_run": [b for b in range(BINS) if b not in done],
            "nodes": sum(int(r.get("nodes", 0)) for r in done.values()),
            "leaves": sum(int(r.get("leaves", 0)) for r in done.values()),
            "ang_splits": sum(int(r.get("ang_splits", 0)) for r in done.values()),
            "cpu_s": round(sum(float(r["cpu_s"]) for r in done.values()), 1),
            "wall_s_this_run": round(time.perf_counter() - t0, 1),
        }
    )
    if failed:
        result["status"] = "NOT_DECIDED"
        result["first_failure"] = done[failed[0]]
    elif len(done) == BINS:
        least = min(int(r["least_accepted"]) for r in done.values())
        result["status"] = "DECIDED"
        result["least_accepted_int"] = least
        result["least_excess"] = least / (1 << 48) - 1.0
    else:
        result["status"] = "INCOMPLETE"
    summary_path.write_text(json.dumps(result, indent=1) + "\n", encoding="utf-8")
    return result


def main(argv: list[str]) -> int:
    programs, build_dir, out_dir, workers = argv[1], Path(argv[2]), Path(argv[3]), int(argv[4])
    sys.path.insert(0, programs)
    out_dir.mkdir(parents=True, exist_ok=True)
    worst = 0
    for board_arg in argv[5:]:
        res = decide_board(programs, build_dir, out_dir, workers, board_arg)
        sys.stdout.write(
            f"{res['name']}: {res['status']} "
            f"{res.get('intervals_decided', 0)}/{BINS} intervals, {res.get('cpu_s', 0)} CPU-s\n"
        )
        sys.stdout.flush()
        if res["status"] != "DECIDED":
            worst = 1
    return worst


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
