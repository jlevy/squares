"""Clean-room Python driver for r1246_decide_core.c.

Written blind in Commit 2 before downloading or reading SquarePacking-LowerBounds.zip.
Compiles r1246_decide_core.c into a scratch directory under TMPDIR, verifies every
inner lattice octagon vertex in exact Python Fraction arithmetic, and decides the full
reduced pose space [L/2, L - rho(a)]^2 x [0, sqrt(2)-1] with adaptive angular splitting.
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

from r1246_exact import (
    ExpandedRect,
    FieldSpec,
    check_field_premises,
    cos_sin_from_t,
    half_extent,
    octagon_vertices,
    verify_angular_cover,
)

SCALE = 1 << 30
DENS_SCALE = 1 << 32
MASS_SCALE = 1 << 48
MAX_DENS_INT = 1 << 60


class CRect(ctypes.Structure):
    _fields_ = [
        ("rx0_in", ctypes.c_int64),
        ("ry0_in", ctypes.c_int64),
        ("rx1_in", ctypes.c_int64),
        ("ry1_in", ctypes.c_int64),
        ("rx0_out", ctypes.c_int64),
        ("ry0_out", ctypes.c_int64),
        ("rx1_out", ctypes.c_int64),
        ("ry1_out", ctypes.c_int64),
        ("dens_int", ctypes.c_uint64),
        ("mass_int", ctypes.c_uint64),
    ]


def _floor_frac(val: Fraction) -> int:
    return val.numerator // val.denominator


def _ceil_frac(val: Fraction) -> int:
    return -((-val.numerator) // val.denominator)


def compile_core(build_dir: Path | None = None) -> Path:
    """Compile r1246_decide_core.c to a shared library inside build_dir (or TMPDIR)."""
    src = Path(__file__).resolve().parent / "r1246_decide_core.c"
    if build_dir is None:
        tmp_base = Path(os.environ.get("TMPDIR", "/Volumes/spud-ext3/tmp"))
        build_dir = tmp_base / "r1246-core-build"
    build_dir.mkdir(parents=True, exist_ok=True)
    lib_path = build_dir / "libr1246_decide_core.so"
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


def load_core_lib(lib_path: Path) -> ctypes.CDLL:
    lib = ctypes.CDLL(str(lib_path))
    lib.decide_interval.argtypes = [
        ctypes.c_int,
        ctypes.POINTER(CRect),
        ctypes.POINTER(ctypes.c_int64),
        ctypes.POINTER(ctypes.c_int64),
        ctypes.c_int64,
        ctypes.c_int64,
        ctypes.c_int64,
        ctypes.c_int64,
        ctypes.c_uint64,
        ctypes.POINTER(ctypes.c_uint64),
        ctypes.POINTER(ctypes.c_uint64),
        ctypes.POINTER(ctypes.c_uint64),
        ctypes.POINTER(ctypes.c_int64),
        ctypes.POINTER(ctypes.c_uint64),
    ]
    lib.decide_interval.restype = ctypes.c_int
    lib.single_triangle_bound.argtypes = [
        ctypes.c_int,
        ctypes.POINTER(CRect),
        ctypes.POINTER(ctypes.c_int64),
        ctypes.POINTER(ctypes.c_int64),
        ctypes.POINTER(ctypes.c_int64),
        ctypes.POINTER(ctypes.c_int64),
    ]
    lib.single_triangle_bound.restype = ctypes.c_uint64
    return lib


def build_inner_lattice_octagon(
    a: Fraction, b: Fraction
) -> tuple[list[int], list[int], Fraction, Fraction]:
    """Build exact inner integer lattice octagon Q_in <= Q(a, b) and certify in Fraction."""
    t0 = (a + b) / 2
    eps = (b - a) / (1 + a * a)
    c0, s0 = cos_sin_from_t(t0)
    verts = octagon_vertices(Fraction(0), Fraction(0), t0, eps)
    # Shrink radially toward (0,0) by (SCALE - 4) / SCALE then truncate toward 0.
    shrink = Fraction(SCALE - 4, SCALE)
    vx: list[int] = []
    vy: list[int] = []
    for x, y in verts:
        sx = x * shrink * SCALE
        sy = y * shrink * SCALE
        ix = int(sx)  # truncates toward 0
        iy = int(sy)
        # Certify in exact Fraction arithmetic that (ix/SCALE, iy/SCALE) lies inside Q.
        fx = Fraction(ix, SCALE)
        fy = Fraction(iy, SCALE)
        u = c0 * fx + s0 * fy
        v = -s0 * fx + c0 * fy
        if abs(u) + eps * abs(v) > Fraction(1, 2) or abs(v) + eps * abs(u) > Fraction(1, 2):
            raise AssertionError(f"inner octagon vertex outside Q for [{a}, {b}]")
        vx.append(ix)
        vy.append(iy)
    # Verify strict CCW convexity of the 8 integer vertices.
    for k in range(8):
        k1 = (k + 1) % 8
        k2 = (k + 2) % 8
        cross = (vx[k1] - vx[k]) * (vy[k2] - vy[k1]) - (vy[k1] - vy[k]) * (vx[k2] - vx[k1])
        if cross <= 0:
            raise AssertionError(f"inner octagon not strictly convex CCW at vertex {k}")
    return vx, vy, t0, eps


def encode_rects(rects: list[ExpandedRect]) -> list[tuple[int, ...]]:
    """Encode expanded rectangles into exact conservative integer bounds."""
    out: list[tuple[int, ...]] = []
    for r in rects:
        rx0_in = _ceil_frac(r.x0 * SCALE)
        ry0_in = _ceil_frac(r.y0 * SCALE)
        rx1_in = _floor_frac(r.x1 * SCALE)
        ry1_in = _floor_frac(r.y1 * SCALE)
        rx0_out = _floor_frac(r.x0 * SCALE)
        ry0_out = _floor_frac(r.y0 * SCALE)
        rx1_out = _ceil_frac(r.x1 * SCALE)
        ry1_out = _ceil_frac(r.y1 * SCALE)
        dens_int = _floor_frac(r.density * DENS_SCALE)
        mass_int = _floor_frac(r.mass * MASS_SCALE)
        if dens_int >= MAX_DENS_INT:
            raise OverflowError(f"density too large for __int128 safety bound: {dens_int}")
        out.append(
            (
                rx0_in,
                ry0_in,
                rx1_in,
                ry1_in,
                rx0_out,
                ry0_out,
                rx1_out,
                ry1_out,
                dens_int,
                mass_int,
            )
        )
    return out


def _worker_decide_chunk(args: tuple[Any, ...]) -> dict[str, Any]:
    (
        lib_path_str,
        encoded_rects,
        side_num,
        side_den,
        intervals_raw,
        max_nodes_per_iv,
        max_ang_splits,
    ) = args
    lib = load_core_lib(Path(lib_path_str))
    side = Fraction(side_num, side_den)
    n_rects = len(encoded_rects)
    c_rects = (CRect * n_rects)(*[CRect(*row) for row in encoded_rects])

    queue: list[tuple[Fraction, Fraction, int]] = [
        (Fraction(an, ad), Fraction(bn, bd), 0) for (an, ad, bn, bd) in intervals_raw
    ]
    accepted_intervals: list[tuple[int, int, int, int]] = []
    total_nodes = 0
    total_leaves = 0
    least_accepted = (1 << 64) - 1
    splits = 0

    while queue:
        a, b, depth = queue.pop(0)
        vx, vy, _t0, _eps = build_inner_lattice_octagon(a, b)
        c_vx = (ctypes.c_int64 * 8)(*vx)
        c_vy = (ctypes.c_int64 * 8)(*vy)

        # Outward center box [L/2, L - rho(a)]^2
        lo = _floor_frac((side / 2) * SCALE)
        hi = _ceil_frac((side - half_extent(a)) * SCALE)
        if hi < lo:
            accepted_intervals.append((a.numerator, a.denominator, b.numerator, b.denominator))
            continue

        out_nodes = ctypes.c_uint64(0)
        out_leaves = ctypes.c_uint64(0)
        out_least = ctypes.c_uint64(0)
        out_fail_box = (ctypes.c_int64 * 4)()
        out_fail_lb = ctypes.c_uint64(0)

        rc = lib.decide_interval(
            n_rects,
            c_rects,
            c_vx,
            c_vy,
            lo,
            lo,
            hi,
            hi,
            max_nodes_per_iv,
            ctypes.byref(out_nodes),
            ctypes.byref(out_leaves),
            ctypes.byref(out_least),
            out_fail_box,
            ctypes.byref(out_fail_lb),
        )
        total_nodes += out_nodes.value
        total_leaves += out_leaves.value
        if rc == 0:
            least_accepted = min(least_accepted, out_least.value)
            accepted_intervals.append((a.numerator, a.denominator, b.numerator, b.denominator))
        elif depth < max_ang_splits:
            mid = (a + b) / 2
            splits += 1
            queue.insert(0, (mid, b, depth + 1))
            queue.insert(0, (a, mid, depth + 1))
        else:
            return {
                "ok": False,
                "rc": rc,
                "failed_interval": [str(a), str(b)],
                "fail_box": [int(out_fail_box[i]) for i in range(4)],
                "fail_lb_float": out_fail_lb.value / MASS_SCALE,
                "nodes": total_nodes,
                "leaves": total_leaves,
                "splits": splits,
            }

    return {
        "ok": True,
        "accepted": accepted_intervals,
        "nodes": total_nodes,
        "leaves": total_leaves,
        "least_accepted": least_accepted,
        "splits": splits,
    }


def decide_field(
    spec: FieldSpec,
    *,
    initial_bins: int = 256,
    workers: int = 4,
    max_nodes_per_iv: int = 400_000,
    max_ang_splits: int = 8,
    build_dir: Path | None = None,
) -> dict[str, Any]:
    """Run full clean-room whole-board verification of a D4 rectangle-measure FieldSpec."""
    t_start = time.perf_counter()
    prem = check_field_premises(spec)
    if not prem["ok"]:
        return {
            "ok": False,
            "status": "PREMISES_FAIL",
            "premises": {k: v for k, v in prem.items() if k != "rects"},
        }

    lib_path = compile_core(build_dir)
    encoded = encode_rects(prem["rects"])

    # Cover [0, 83/200] which strictly exceeds sqrt(2) - 1 = 0.41421356...
    t_end = Fraction(83, 200)
    assert (1 + t_end) ** 2 > 2
    base_intervals = [
        (t_end * i / initial_bins, t_end * (i + 1) / initial_bins) for i in range(initial_bins)
    ]

    # Split into worker chunks (interleaved for balanced load across angles).
    n_workers = max(1, min(workers, initial_bins))
    chunks: list[list[tuple[int, int, int, int]]] = [[] for _ in range(n_workers)]
    for idx, (a, b) in enumerate(base_intervals):
        chunks[idx % n_workers].append((a.numerator, a.denominator, b.numerator, b.denominator))

    job_args = [
        (
            str(lib_path),
            encoded,
            spec.side.numerator,
            spec.side.denominator,
            ch,
            max_nodes_per_iv,
            max_ang_splits,
        )
        for ch in chunks
    ]

    results: list[dict[str, Any]] = []
    if n_workers == 1:
        results = [_worker_decide_chunk(job_args[0])]
    else:
        with ProcessPoolExecutor(max_workers=n_workers) as pool:
            results = list(pool.map(_worker_decide_chunk, job_args))

    wall = time.perf_counter() - t_start
    total_nodes = sum(r["nodes"] for r in results)
    total_leaves = sum(r["leaves"] for r in results)
    total_splits = sum(r["splits"] for r in results)

    failures = [r for r in results if not r["ok"]]
    if failures:
        return {
            "ok": False,
            "status": "NOT_DECIDED",
            "n": spec.n,
            "side": str(spec.side),
            "nodes": total_nodes,
            "leaves": total_leaves,
            "splits": total_splits,
            "wall_s": round(wall, 3),
            "first_failure": failures[0],
        }

    all_ivs: list[tuple[Fraction, Fraction]] = []
    for r in results:
        for an, ad, bn, bd in r["accepted"]:
            all_ivs.append((Fraction(an, ad), Fraction(bn, bd)))
    all_ivs.sort(key=lambda pair: (pair[0], pair[1]))
    cover = verify_angular_cover(all_ivs)
    least_int = min(r["least_accepted"] for r in results)
    least_float = least_int / MASS_SCALE if least_int < (1 << 63) else math.inf

    return {
        "ok": cover["ok"],
        "status": "DECIDED" if cover["ok"] else "COVER_FAIL",
        "n": spec.n,
        "side": str(spec.side),
        "input_rows": prem["input_rows"],
        "board_rects": prem["board_rects"],
        "n_minus_total": prem["n_minus_total"],
        "intervals": len(all_ivs),
        "splits": total_splits,
        "nodes": total_nodes,
        "leaves": total_leaves,
        "least_accepted_int": least_int,
        "least_accepted_float": least_float,
        "least_excess": least_float - 1.0,
        "cover": cover,
        "wall_s": round(wall, 3),
    }
