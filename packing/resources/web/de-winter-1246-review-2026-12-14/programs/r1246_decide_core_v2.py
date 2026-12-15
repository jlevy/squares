"""Clean-room v2 Python driver for r1246_decide_core_v2.c.

Written while STILL 100% blind to all .py/.cpp files in SquarePacking-LowerBounds.zip.
Uses local (box, angle) refinement: when a box is unresolved at per-call spatial depth,
only the tiny unresolved sub-boxes are bisected in angle [a, b] -> [a, m], [m, b].
"""

from __future__ import annotations

import ctypes
import math
import os
import subprocess
import time
from concurrent.futures import ProcessPoolExecutor
from fractions import Fraction
from pathlib import Path
from typing import Any

from r1246_decide_core import (
    MASS_SCALE,
    SCALE,
    CRect,
    _ceil_frac,
    _floor_frac,
    build_inner_lattice_octagon,
    encode_rects,
)
from r1246_exact import FieldSpec, check_field_premises, half_extent


def compile_core_v2(build_dir: Path | None = None) -> Path:
    src = Path(__file__).resolve().parent / "r1246_decide_core_v2.c"
    if build_dir is None:
        tmp_base = Path(os.environ.get("TMPDIR", "/Volumes/spud-ext3/tmp"))
        build_dir = tmp_base / "r1246-core-build"
    build_dir.mkdir(parents=True, exist_ok=True)
    lib_path = build_dir / "libr1246_decide_core_v2.so"
    if not lib_path.exists() or lib_path.stat().st_mtime < src.stat().st_mtime:
        cc = os.environ.get("CC", "cc")
        cmd = [
            cc,
            "-O2",
            "-std=c11",
            "-Wall",
            "-Wextra",
            "-Werror",
            "-shared",
            "-fPIC",
            str(src),
            "-o",
            str(lib_path),
            "-lm",
        ]
        subprocess.run(cmd, check=True)
    return lib_path


def load_core_v2(lib_path: Path) -> ctypes.CDLL:
    lib = ctypes.CDLL(str(lib_path))
    lib.decide_box_v2.argtypes = [
        ctypes.c_int,
        ctypes.POINTER(CRect),
        ctypes.POINTER(ctypes.c_int64),
        ctypes.POINTER(ctypes.c_int64),
        ctypes.c_int64,
        ctypes.c_int64,
        ctypes.c_int64,
        ctypes.c_int64,
        ctypes.c_int64,
        ctypes.c_int,
        ctypes.c_int64,
        ctypes.c_int,
        ctypes.POINTER(ctypes.c_int64),
        ctypes.POINTER(ctypes.c_int),
        ctypes.POINTER(ctypes.c_uint64),
        ctypes.POINTER(ctypes.c_uint64),
        ctypes.POINTER(ctypes.c_uint64),
    ]
    lib.decide_box_v2.restype = ctypes.c_int
    return lib


def _worker_v2(args: tuple[Any, ...]) -> dict[str, Any]:
    (
        lib_path_str,
        encoded_rects,
        max_rect_w,
        side_num,
        side_den,
        intervals_raw,
        root_depth,
        child_depth,
        max_ang_splits,
    ) = args
    lib = load_core_v2(Path(lib_path_str))
    side = Fraction(side_num, side_den)
    n_rects = len(encoded_rects)
    c_rects = (CRect * n_rects)(*[CRect(*row) for row in encoded_rects])

    unres_cap = 65536
    unres_buf = (ctypes.c_int64 * (4 * unres_cap))()
    out_n_unres = ctypes.c_int(0)
    out_nodes = ctypes.c_uint64(0)
    out_leaves = ctypes.c_uint64(0)
    out_least = ctypes.c_uint64(0)

    # Queue entries: (a, b, bx0, by0, bx1, by1, ang_depth)
    queue: list[tuple[Fraction, Fraction, int, int, int, int, int]] = []
    for an, ad, bn, bd in intervals_raw:
        a = Fraction(an, ad)
        b = Fraction(bn, bd)
        lo = _floor_frac((side / 2) * SCALE)
        hi = _ceil_frac((side - half_extent(a)) * SCALE)
        if hi >= lo:
            queue.append((a, b, lo, lo, hi, hi, 0))

    total_nodes = 0
    total_leaves = 0
    least_accepted = (1 << 64) - 1
    ang_splits = 0
    oct_cache: dict[tuple[Fraction, Fraction], tuple[Any, Any, int]] = {}

    while queue:
        a, b, bx0, by0, bx1, by1, adepth = queue.pop()
        key = (a, b)
        if key not in oct_cache:
            vx, vy, _t0, eps = build_inner_lattice_octagon(a, b)
            min_w = max(4, int(eps * SCALE * 16))
            oct_cache[key] = ((ctypes.c_int64 * 8)(*vx), (ctypes.c_int64 * 8)(*vy), min_w)
        c_vx, c_vy, min_w = oct_cache[key]

        dlim = root_depth if adepth == 0 else child_depth
        rc = lib.decide_box_v2(
            n_rects,
            c_rects,
            c_vx,
            c_vy,
            bx0,
            by0,
            bx1,
            by1,
            max_rect_w,
            dlim,
            min_w,
            unres_cap,
            unres_buf,
            ctypes.byref(out_n_unres),
            ctypes.byref(out_nodes),
            ctypes.byref(out_leaves),
            ctypes.byref(out_least),
        )
        total_nodes += out_nodes.value
        total_leaves += out_leaves.value
        least_accepted = min(least_accepted, out_least.value)

        if rc == 0:
            continue
        if rc == 1 and adepth < max_ang_splits:
            mid = (a + b) / 2
            hi_a = _ceil_frac((side - half_extent(a)) * SCALE)
            hi_m = _ceil_frac((side - half_extent(mid)) * SCALE)
            ang_splits += out_n_unres.value
            for i in range(out_n_unres.value):
                o = i * 4
                ux0, uy0, ux1, uy1 = (
                    int(unres_buf[o]),
                    int(unres_buf[o + 1]),
                    int(unres_buf[o + 2]),
                    int(unres_buf[o + 3]),
                )
                # Child [mid, b]: clip to [lo, hi_m]^2 (only valid centers for t >= mid)
                mx1 = min(ux1, hi_m)
                my1 = min(uy1, hi_m)
                if ux0 <= mx1 and uy0 <= my1:
                    queue.append((mid, b, ux0, uy0, mx1, my1, adepth + 1))
                # Lower half-interval [a, mid]
                ax1 = min(ux1, hi_a)
                ay1 = min(uy1, hi_a)
                if ux0 <= ax1 and uy0 <= ay1:
                    queue.append((a, mid, ux0, uy0, ax1, ay1, adepth + 1))
            continue

        return {
            "ok": False,
            "rc": rc,
            "ang_depth": adepth,
            "failed_interval": [str(a), str(b)],
            "n_unres": out_n_unres.value,
            "nodes": total_nodes,
            "leaves": total_leaves,
            "ang_splits": ang_splits,
        }

    return {
        "ok": True,
        "nodes": total_nodes,
        "leaves": total_leaves,
        "least_accepted": least_accepted,
        "ang_splits": ang_splits,
    }


def decide_field_v2(
    spec: FieldSpec,
    *,
    initial_bins: int = 128,
    workers: int = 6,
    root_depth: int = 14,
    child_depth: int = 6,
    max_ang_splits: int = 10,
    build_dir: Path | None = None,
) -> dict[str, Any]:
    """Full clean-room whole-board verification with local (box, angle) refinement."""
    t0 = time.perf_counter()
    prem = check_field_premises(spec)
    if not prem["ok"]:
        return {
            "ok": False,
            "status": "PREMISES_FAIL",
            "premises": {k: v for k, v in prem.items() if k != "rects"},
        }

    lib_path = compile_core_v2(build_dir)
    encoded = encode_rects(prem["rects"])
    # Sort by rx0_out (index 4) ascending for exact binary-search x-filtering in C.
    encoded.sort(key=lambda row: row[4])
    max_rect_w = max((row[6] - row[4] for row in encoded), default=0)

    t_end = Fraction(83, 200)
    assert (1 + t_end) ** 2 > 2
    base_intervals = [
        (t_end * i / initial_bins, t_end * (i + 1) / initial_bins) for i in range(initial_bins)
    ]

    n_workers = max(1, min(workers, initial_bins))
    chunks: list[list[tuple[int, int, int, int]]] = [[] for _ in range(n_workers)]
    for idx, (a, b) in enumerate(base_intervals):
        chunks[idx % n_workers].append((a.numerator, a.denominator, b.numerator, b.denominator))

    job_args = [
        (
            str(lib_path),
            encoded,
            max_rect_w,
            spec.side.numerator,
            spec.side.denominator,
            ch,
            root_depth,
            child_depth,
            max_ang_splits,
        )
        for ch in chunks
    ]
    if n_workers == 1:
        results = [_worker_v2(job_args[0])]
    else:
        with ProcessPoolExecutor(max_workers=n_workers) as pool:
            results = list(pool.map(_worker_v2, job_args))

    wall = time.perf_counter() - t0
    total_nodes = sum(r["nodes"] for r in results)
    total_leaves = sum(r["leaves"] for r in results)
    total_splits = sum(r["ang_splits"] for r in results)
    failures = [r for r in results if not r["ok"]]
    if failures:
        return {
            "ok": False,
            "status": "NOT_DECIDED",
            "n": spec.n,
            "side": str(spec.side),
            "nodes": total_nodes,
            "leaves": total_leaves,
            "ang_splits": total_splits,
            "wall_s": round(wall, 3),
            "first_failure": failures[0],
        }

    least_int = min(r["least_accepted"] for r in results)
    least_float = least_int / MASS_SCALE if least_int < (1 << 63) else math.inf
    return {
        "ok": True,
        "status": "DECIDED",
        "n": spec.n,
        "side": str(spec.side),
        "input_rows": prem["input_rows"],
        "board_rects": prem["board_rects"],
        "n_minus_total": prem["n_minus_total"],
        "initial_bins": initial_bins,
        "ang_splits": total_splits,
        "nodes": total_nodes,
        "leaves": total_leaves,
        "least_accepted_int": least_int,
        "least_accepted_float": least_float,
        "least_excess": least_float - 1.0,
        "wall_s": round(wall, 3),
    }
