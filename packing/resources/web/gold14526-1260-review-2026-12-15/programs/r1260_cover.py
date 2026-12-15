#!/usr/bin/env python3
"""Python driver for the clean-room C++17 __int128 whole-board verifier (r1260_cover.cpp).

Written strictly blind BEFORE downloading or inspecting squares28-proof.zip or any producer code.
Converts exact Fraction rectangles into provably conservative (pointwise <=) integer inputs:
  - board [board_lo, board_hi]^2 is translated to [0, L]^2, L_int = ceil(L * Sx) (strictly larger board!)
  - every rectangle [a, b] x [c, d] is rounded INWARD to [ceil(a*Sx), floor(b*Sx)] x [ceil(c*Sx), floor(d*Sx)]
  - if rounding shrank the rectangle, mass is reduced proportionally by area_in / area_orig and floored!
  - unit_mass = 10^15 (<= 2^50), every rectangle mass = floor(mass_in * unit_mass) (strictly <= true mass!).
"""

from __future__ import annotations

import argparse
from fractions import Fraction
import json
import os
from pathlib import Path
import resource
import subprocess
import time

from r1260_premises import Rect, complete_d4_and_check, parse_rect_rows

DEFAULT_SX = 1_000_000_000        # 10^9
DEFAULT_SM = 1_000_000_000_000_000  # 10^15


def ceil_frac(f: Fraction) -> int:
    return -((-f.numerator) // f.denominator)


def floor_frac(f: Fraction) -> int:
    return f.numerator // f.denominator


def compile_cover(cpp_path: Path, bin_path: Path) -> None:
    if bin_path.exists() and bin_path.stat().st_mtime >= cpp_path.stat().st_mtime:
        return
    cmd = ["c++", "-std=c++17", "-O3", "-Wall", "-Wextra", "-pthread", str(cpp_path), "-o", str(bin_path)]
    subprocess.run(cmd, check=True)


def write_conservative_input(
    rects: list[Rect],
    board_lo: Fraction,
    board_hi: Fraction,
    out_path: Path,
    sx: int = DEFAULT_SX,
    sm: int = DEFAULT_SM,
    mass_factor: Fraction = Fraction(1),
    side_delta: Fraction = Fraction(0),
    drop_index: int | None = None,
) -> dict[str, object]:
    """Emit exact conservative integer input file for r1260_cover."""
    side = (board_hi - board_lo) + side_delta
    if side <= 0:
        raise ValueError("Nonpositive board side")
    l_int = ceil_frac(side * sx)
    exact_board = (side * sx).denominator == 1

    # Shift rectangles into [0, side]^2 (if side_delta != 0, keep centered by adding side_delta/2)
    shift = board_lo - side_delta / 2
    int_rects: list[tuple[int, int, int, int, int]] = []
    exact_coords = 0
    shrunk_coords = 0
    dropped_empty = 0

    for idx, r in enumerate(rects):
        if drop_index is not None and idx == drop_index:
            continue
        ax = (r.x0 - shift) * sx
        bx = (r.x1 - shift) * sx
        cy = (r.y0 - shift) * sx
        dy = (r.y1 - shift) * sx
        x0 = ceil_frac(ax)
        x1 = floor_frac(bx)
        y0 = ceil_frac(cy)
        y1 = floor_frac(dy)
        if x1 <= x0 or y1 <= y0:
            dropped_empty += 1
            continue
        if x0 < 0:
            x0 = 0
        if y0 < 0:
            y0 = 0
        if x1 > l_int:
            x1 = l_int
        if y1 > l_int:
            y1 = l_int
        if x1 <= x0 or y1 <= y0:
            dropped_empty += 1
            continue
        if ax == x0 and bx == x1 and cy == y0 and dy == y1:
            exact_coords += 1
            m_eff = r.mass * mass_factor
        else:
            shrunk_coords += 1
            area_in = Fraction(x1 - x0, sx) * Fraction(y1 - y0, sx)
            m_eff = r.mass * mass_factor * (area_in / r.area)
        m_int = floor_frac(m_eff * sm)
        if m_int <= 0:
            dropped_empty += 1
            continue
        int_rects.append((x0, y0, x1, y1, m_int))

    with out_path.open("w", encoding="utf-8") as f:
        f.write(f"{l_int} {sx} {sm} {len(int_rects)}\n")
        for x0, y0, x1, y1, m_int in int_rects:
            f.write(f"{x0} {y0} {x1} {y1} {m_int}\n")

    return {
        "L_int": l_int,
        "Sx": sx,
        "Sm": sm,
        "exact_board": exact_board,
        "n_int_rects": len(int_rects),
        "exact_coords": exact_coords,
        "shrunk_coords": shrunk_coords,
        "dropped_empty": dropped_empty,
        "int_total_mass_float": sum(r[4] for r in int_rects) / sm,
    }


def run_cover(
    rects: list[Rect],
    board_lo: Fraction,
    board_hi: Fraction,
    work_dir: Path,
    threads: int = 4,
    intervals: int = 96,
    node_cap: int = 0,
    sx: int = DEFAULT_SX,
    sm: int = DEFAULT_SM,
    mass_factor: Fraction = Fraction(1),
    side_delta: Fraction = Fraction(0),
    drop_index: int | None = None,
) -> dict[str, object]:
    prog_dir = Path(__file__).resolve().parent
    cpp_path = prog_dir / "r1260_cover.cpp"
    work_dir.mkdir(parents=True, exist_ok=True)
    bin_path = work_dir / "r1260_cover_bin"
    compile_cover(cpp_path, bin_path)

    inp_path = work_dir / f"cover_input_{os.getpid()}_{time.time_ns()}.txt"
    conv_meta = write_conservative_input(
        rects,
        board_lo,
        board_hi,
        inp_path,
        sx=sx,
        sm=sm,
        mass_factor=mass_factor,
        side_delta=side_delta,
        drop_index=drop_index,
    )

    cmd = [
        str(bin_path),
        str(inp_path),
        "--threads",
        str(threads),
        "--intervals",
        str(intervals),
    ]
    if node_cap > 0:
        cmd.extend(["--node-cap", str(node_cap)])

    ru0 = resource.getrusage(resource.RUSAGE_CHILDREN)
    t0 = time.monotonic()
    proc = subprocess.run(cmd, capture_output=True, text=True)
    wall = time.monotonic() - t0
    ru1 = resource.getrusage(resource.RUSAGE_CHILDREN)
    cpu = (ru1.ru_utime - ru0.ru_utime) + (ru1.ru_stime - ru0.ru_stime)

    try:
        inp_path.unlink()
    except OSError:
        pass

    if proc.returncode not in (0, 1):
        raise RuntimeError(f"r1260_cover error (rc={proc.returncode}): {proc.stderr}")

    res = json.loads(proc.stdout)
    res["wall_s"] = round(wall, 3)
    res["cpu_s"] = round(cpu, 3)
    res["conversion"] = conv_meta
    res["returncode"] = proc.returncode
    return res


def main() -> int:
    ap = argparse.ArgumentParser(description="Run clean-room C++17 __int128 whole-board verifier.")
    ap.add_argument("rect_file", type=Path)
    ap.add_argument("--board-lo", default="-0.00054")
    ap.add_argument("--board-hi", default="5.74554")
    ap.add_argument("--n-squares", type=int, default=28)
    ap.add_argument("--coord-scale", default="1")
    ap.add_argument("--mass-scale", default="1")
    ap.add_argument("--x-offset", default="0")
    ap.add_argument("--dedup-mode", choices=("unique", "orbit_avg"), default="unique")
    ap.add_argument("--threads", type=int, default=4)
    ap.add_argument("--intervals", type=int, default=96)
    ap.add_argument("--node-cap", type=int, default=0)
    ap.add_argument("--mass-factor", default="1")
    ap.add_argument("--side-delta", default="0")
    ap.add_argument("--drop-index", type=int, default=None)
    ap.add_argument("--work-dir", type=Path, required=True)
    ap.add_argument("--out", type=Path)
    args = ap.parse_args()

    board_lo = Fraction(args.board_lo)
    board_hi = Fraction(args.board_hi)
    rows = parse_rect_rows(
        args.rect_file.read_text(encoding="utf-8").splitlines(),
        coord_scale=Fraction(args.coord_scale),
        mass_scale=Fraction(args.mass_scale),
        x_offset=Fraction(args.x_offset),
    )
    ok, errors, completed, meta = complete_d4_and_check(
        rows, board_lo, board_hi, n_squares=args.n_squares, dedup_mode=args.dedup_mode
    )
    if not ok and args.mass_factor == "1" and args.side_delta == "0" and args.drop_index is None:
        out = {"ok": False, "errors": errors, "premises": meta}
        text = json.dumps(out, indent=2)
        if args.out:
            args.out.write_text(text + "\n", encoding="utf-8")
        else:
            print(text)
        return 1

    res = run_cover(
        completed,
        board_lo,
        board_hi,
        work_dir=args.work_dir,
        threads=args.threads,
        intervals=args.intervals,
        node_cap=args.node_cap,
        mass_factor=Fraction(args.mass_factor),
        side_delta=Fraction(args.side_delta),
        drop_index=args.drop_index,
    )
    out = {"premises": meta, "cover": res}
    text = json.dumps(out, indent=2)
    if args.out:
        args.out.write_text(text + "\n", encoding="utf-8")
    else:
        print(text)
    return 0 if res["status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
