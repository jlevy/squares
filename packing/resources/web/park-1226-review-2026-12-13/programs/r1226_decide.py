"""Clean-room driver for r1226_decide.c across all angle intervals with multiprocessing.

Checks all exact premises first, compiles r1226_decide.c into a temp directory,
and verifies every interval in parallel (or a specified subset/mass-factor for controls).
"""

from __future__ import annotations

import argparse
import concurrent.futures
import json
import os
import subprocess
import tempfile
import time
from fractions import Fraction
from pathlib import Path
from typing import Any, Sequence

from r1226_premises import (
    COORD_SCALE,
    DENS_SCALE,
    MASS_SCALE,
    AngleInterval,
    Rect,
    ceil_frac,
    floor_frac,
    load_and_check,
)

C_SRC = Path(__file__).resolve().parent / "r1226_decide.c"


def compile_decider(work_dir: Path) -> Path:
    bin_path = work_dir / "r1226_decide"
    cmd = ["cc", "-O3", "-std=c11", "-Wall", "-Wextra", str(C_SRC), "-o", str(bin_path), "-lm"]
    proc = subprocess.run(cmd, capture_output=True, text=True, check=False)
    if proc.returncode != 0:
        raise RuntimeError(f"Compile failed ({proc.returncode}): {proc.stderr}")
    return bin_path


def serialize_rects(rects: Sequence[Rect], mass_factor: Fraction = Fraction(1)) -> str:
    lines: list[str] = []
    for r in rects:
        m = r.mass * mass_factor
        d = r.density * mass_factor
        ox0 = floor_frac(r.x0 * COORD_SCALE)
        oy0 = floor_frac(r.y0 * COORD_SCALE)
        ox1 = ceil_frac(r.x1 * COORD_SCALE)
        oy1 = ceil_frac(r.y1 * COORD_SCALE)
        ix0 = ceil_frac(r.x0 * COORD_SCALE)
        iy0 = ceil_frac(r.y0 * COORD_SCALE)
        ix1 = floor_frac(r.x1 * COORD_SCALE)
        iy1 = floor_frac(r.y1 * COORD_SCALE)
        full_mass = floor_frac(m * MASS_SCALE)
        dens_int = floor_frac(d * DENS_SCALE)
        if ix1 > ix0 and iy1 > iy0 and dens_int > 0:
            prod = 2 * (ix1 - ix0) * (iy1 - iy0) * dens_int
            if prod.bit_length() > 125:
                raise OverflowError(f"area*density product {prod.bit_length()} bits > 125")
        lines.append(f"{ox0} {oy0} {ox1} {oy1} {ix0} {iy0} {ix1} {iy1} {full_mass} {dens_int}")
    return "\n".join(lines) + "\n"


def _run_chunk(
    bin_path: str,
    rect_header: str,
    intervals: Sequence[AngleInterval],
) -> list[dict[str, Any]]:
    payload_lines = [rect_header]
    for iv in intervals:
        payload_lines.append(
            f"INTERVAL {iv.index} {iv.c_num} {iv.s_num} {iv.d_den} {iv.eps_num} {iv.bx0} {iv.bx1}\n"
        )
    payload_lines.append("END\n")
    payload = "".join(payload_lines)
    t0 = time.perf_counter()
    proc = subprocess.run(
        [bin_path],
        input=payload,
        capture_output=True,
        text=True,
        check=False,
    )
    dt = time.perf_counter() - t0
    if proc.returncode != 0:
        raise RuntimeError(f"Decider exited {proc.returncode}: {proc.stderr}")
    results: list[dict[str, Any]] = []
    for line in proc.stdout.splitlines():
        parts = line.split()
        if len(parts) == 5 and parts[0] == "RES":
            results.append(
                {
                    "index": int(parts[1]),
                    "status": parts[2],
                    "nodes": int(parts[3]),
                    "leaves": int(parts[4]),
                    "chunk_wall_s": dt,
                }
            )
    if len(results) != len(intervals):
        raise RuntimeError(f"Expected {len(intervals)} results, got {len(results)}")
    return results


def decide_certificate(
    rects: Sequence[Rect],
    intervals: Sequence[AngleInterval],
    *,
    workers: int = 4,
    mass_factor: Fraction = Fraction(1),
    max_nodes_per_interval: int = 0,
    indices: Sequence[int] | None = None,
) -> dict[str, Any]:
    target_ivs = (
        [intervals[i] for i in indices] if indices is not None else list(intervals)
    )
    rect_body = serialize_rects(rects, mass_factor=mass_factor)
    rect_header = f"RECTS {len(rects)} {max_nodes_per_interval}\n{rect_body}"

    t_wall_start = time.perf_counter()
    with tempfile.TemporaryDirectory(prefix="r1226_dec_") as td:
        bin_path = str(compile_decider(Path(td)))
        # Round-robin partition so heavy intervals spread evenly across workers.
        n_workers = max(1, min(workers, len(target_ivs)))
        chunks: list[list[AngleInterval]] = [[] for _ in range(n_workers)]
        for pos, iv in enumerate(target_ivs):
            chunks[pos % n_workers].append(iv)

        all_res: list[dict[str, Any]] = []
        if n_workers == 1:
            all_res.extend(_run_chunk(bin_path, rect_header, chunks[0]))
        else:
            with concurrent.futures.ThreadPoolExecutor(max_workers=n_workers) as pool:
                futs = [
                    pool.submit(_run_chunk, bin_path, rect_header, ch)
                    for ch in chunks
                    if ch
                ]
                for fut in concurrent.futures.as_completed(futs):
                    all_res.extend(fut.result())

    wall_s = time.perf_counter() - t_wall_start
    all_res.sort(key=lambda r: r["index"])
    passed = sum(1 for r in all_res if r["status"] == "PASS")
    failed = [r for r in all_res if r["status"] != "PASS"]
    total_nodes = sum(r["nodes"] for r in all_res)
    total_leaves = sum(r["leaves"] for r in all_res)
    max_node_iv = max(all_res, key=lambda r: r["nodes"]) if all_res else None
    chunk_cpu_approx = sum(
        {r["chunk_wall_s"] for r in all_res}
    )  # sum of per-worker wall times

    return {
        "status": "PASS" if len(failed) == 0 else "FAIL",
        "intervals_checked": len(all_res),
        "intervals_passed": passed,
        "intervals_failed": len(failed),
        "failed_sample": failed[:10],
        "total_nodes": total_nodes,
        "total_leaves": total_leaves,
        "max_nodes_interval": max_node_iv,
        "mass_factor": str(mass_factor),
        "workers": n_workers,
        "wall_seconds": round(wall_s, 3),
        "worker_wall_sum_seconds": round(chunk_cpu_approx, 3),
    }


def main() -> None:
    ap = argparse.ArgumentParser(description="Clean-room branch-and-bound decider for #1226.")
    ap.add_argument("measure_json", type=Path)
    ap.add_argument("angles_json", type=Path)
    ap.add_argument("--workers", type=int, default=min(6, os.cpu_count() or 4))
    ap.add_argument("--mass-factor", type=str, default="1")
    ap.add_argument("--max-nodes", type=int, default=0)
    ap.add_argument("--indices", type=str, default="", help="comma-separated interval indices")
    ap.add_argument("--out", type=Path, default=None)
    args = ap.parse_args()

    _, _, quad_rects, intervals, prem = load_and_check(args.measure_json, args.angles_json)
    idx_list = [int(x) for x in args.indices.split(",") if x.strip()] if args.indices else None
    res = decide_certificate(
        quad_rects,
        intervals,
        workers=args.workers,
        mass_factor=Fraction(args.mass_factor),
        max_nodes_per_interval=args.max_nodes,
        indices=idx_list,
    )
    out_obj = {"premises": prem, "decision": res}
    text = json.dumps(out_obj, indent=2) + "\n"
    if args.out is not None:
        args.out.write_text(text, encoding="utf-8")
    print(text, end="")


if __name__ == "__main__":
    main()
