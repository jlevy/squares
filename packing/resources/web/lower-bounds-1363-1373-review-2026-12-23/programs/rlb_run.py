"""Driver of the clean-room programs of review lane lane-rlb (bead think-ofdu).

Clean-room: written before any program of either source was opened. Standard library
only, except ``witness`` and ``k1``, which read witness files of this repository with
PyYAML. Run with ``python3 -I``.

Subcommands
  classes   symmetry group of a mark file, orbits of left-over sets, counts two ways
  exclude   run ``rlb_exclude`` on the declared sample (rank mod stride == offset)
  witness   K3: marks := tile centres of a real packing; the engine must stay open
  k1        K1: marks and board scaled to just above the standing upper bound
  synthetic K3d / K4a on synthetic inputs

Index order everywhere: marks ascending in (y, x), as ``rlb_marks.py`` writes them.
A class is the least sorted index tuple of its orbit; classes are sorted ascending.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import subprocess
import sys
import time
from fractions import Fraction as F
from itertools import combinations
from pathlib import Path
from typing import Any

LATTICE = 4  # lattice units per millionth: 4,000,000 per tile side
D4 = {
    "e": (1, 0, 0, 1),
    "r90": (0, -1, 1, 0),
    "r180": (-1, 0, 0, -1),
    "r270": (0, 1, -1, 0),
    "mx": (1, 0, 0, -1),
    "my": (-1, 0, 0, 1),
    "md": (0, 1, 1, 0),
    "ma": (0, -1, -1, 0),
}

Mark = tuple[int, int]


def load_marks(path: str) -> tuple[list[Mark], int, dict[str, Any]]:
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    marks = [(int(x), int(y)) for x, y in data["marks"]]
    if marks != sorted(marks, key=lambda p: (p[1], p[0])):
        raise SystemExit("marks are not in (y, x) order")
    return marks, int(data["side_millionths"]), data


def symmetries(marks: list[Mark]) -> dict[str, tuple[int, ...]]:
    index = {m: i for i, m in enumerate(marks)}
    out: dict[str, tuple[int, ...]] = {}
    for name, (a, b, c, d) in D4.items():
        image = [(a * x + b * y, c * x + d * y) for x, y in marks]
        if all(p in index for p in image):
            out[name] = tuple(index[p] for p in image)
    return out


def cycle_lengths(perm: tuple[int, ...]) -> list[int]:
    seen = [False] * len(perm)
    out: list[int] = []
    for i in range(len(perm)):
        if not seen[i]:
            n, j = 0, i
            while not seen[j]:
                seen[j] = True
                j = perm[j]
                n += 1
            out.append(n)
    return out


def fixed_subsets(perm: tuple[int, ...], k: int) -> int:
    poly = [1] + [0] * k
    for length in cycle_lengths(perm):
        for d in range(k, length - 1, -1):
            poly[d] += poly[d - length]
    return poly[k]


def classes_of(marks: list[Mark], k: int) -> dict[str, Any]:
    perms = symmetries(marks)
    sizes: dict[tuple[int, ...], int] = {}
    for sub in combinations(range(len(marks)), k):
        rep = min(tuple(sorted(p[i] for i in sub)) for p in perms.values())
        sizes[rep] = sizes.get(rep, 0) + 1
    reps = sorted(sizes)
    burnside = F(sum(fixed_subsets(p, k) for p in perms.values()), len(perms))
    return {
        "marks": len(marks),
        "k": k,
        "symmetries": sorted(perms),
        "subsets": math.comb(len(marks), k),
        "classes_by_enumeration": len(reps),
        "classes_by_burnside": str(burnside),
        "orbit_sizes_sum": sum(sizes.values()),
        "class_list_sha256": hashlib.sha256(json.dumps(reps).encode()).hexdigest(),
        "reps": reps,
    }


def engine_input(marks: list[Mark], side: int, classes: list[tuple[int, ...]]) -> str:
    lines = [f"{len(marks)} {side * LATTICE // 2}"]
    if side * LATTICE % 2:
        raise SystemExit("half-board is not a lattice point")
    lines += [f"{x * LATTICE} {y * LATTICE}" for x, y in marks]
    lines += [" ".join(map(str, (len(c), *c))) for c in classes]
    return "\n".join(lines) + "\n"


def run_engine(
    engine: str,
    marks: list[Mark],
    side: int,
    classes: list[tuple[int, ...]],
    jobs: int,
    nodes: int,
    class_seconds: float,
    wall_seconds: float,
    work: Path,
) -> dict[str, Any]:
    work.mkdir(parents=True, exist_ok=True)
    chunks = [classes[i::jobs] for i in range(jobs)]
    procs = []
    t0 = time.time()
    cpu0 = os.times()
    for i, chunk in enumerate(chunks):
        if not chunk:
            continue
        inp = work / f"chunk{i}.in"
        outp = work / f"chunk{i}.out"
        inp.write_text(engine_input(marks, side, chunk), encoding="utf-8")
        cmd = [engine, "--nodes", str(nodes), "--class-seconds", str(class_seconds)]
        procs.append(
            (
                subprocess.Popen(cmd, stdin=inp.open("rb"), stdout=outp.open("wb"), env={}),
                outp,
            )
        )
    stopped = False
    for proc, _ in procs:
        left = wall_seconds - (time.time() - t0)
        try:
            proc.wait(timeout=max(left, 0.1))
        except subprocess.TimeoutExpired:
            stopped = True
    if stopped:
        for proc, _ in procs:
            proc.kill()
            proc.wait()
    cpu1 = os.times()
    ledger: dict[tuple[int, ...], tuple[str, int, int, float]] = {}
    for proc, outp in procs:
        if proc.returncode not in (0, -9):
            raise SystemExit(f"engine exit {proc.returncode}")
        for line in outp.read_text(encoding="utf-8").splitlines():
            parts = line.split()
            if "EXCLUDED" in parts or "OPEN" in parts:
                at = parts.index("EXCLUDED") if "EXCLUDED" in parts else parts.index("OPEN")
                key = tuple(int(v) for v in parts[:at])
                ledger[key] = (parts[at], int(parts[at + 1]), int(parts[at + 2]), float(parts[at + 3]))
    rows = [[*c, *ledger[c]] if c in ledger else [*c, "STOPPED", 0, 0, 0.0] for c in classes]
    excluded = [r for r in rows if "EXCLUDED" in r]
    k = len(classes[0]) if classes else 0
    return {
        "classes_run": len(classes),
        "excluded": len(excluded),
        "open": sum(1 for r in rows if "OPEN" in r),
        "stopped_undecided": sum(1 for r in rows if "STOPPED" in r),
        "closed_at_root": sum(1 for r in excluded if r[k + 1] == 1),
        "nodes_total": sum(r[k + 1] for r in rows),
        "nodes_max": max((r[k + 1] for r in rows), default=0),
        "depth_max": max((r[k + 2] for r in rows), default=0),
        "node_cap": nodes,
        "class_seconds_cap": class_seconds,
        "wall_seconds_cap": wall_seconds,
        "wall_seconds": round(time.time() - t0, 1),
        "cpu_seconds": round(cpu1.children_user + cpu1.children_system - cpu0.children_user - cpu0.children_system, 1),
        "jobs": jobs,
        "ledger": rows,
    }


def cmd_classes(args: argparse.Namespace) -> dict[str, Any]:
    marks, _, _ = load_marks(args.marks)
    out = classes_of(marks, args.u)
    if not args.keep_reps:
        out["first_reps"] = out["reps"][:5]
        del out["reps"]
    return out


def cmd_exclude(args: argparse.Namespace) -> dict[str, Any]:
    marks, side, _ = load_marks(args.marks)
    info = classes_of(marks, args.u)
    reps = info.pop("reps")
    sample = [reps[r] for r in range(len(reps)) if r % args.stride == args.offset]
    if args.side_override:
        side = args.side_override
    if args.limit:
        sample = sample[: args.limit]
    run = run_engine(
        args.engine, marks, side, sample, args.jobs, args.nodes, args.class_seconds, args.wall_seconds, Path(args.work)
    )
    return {"side_millionths": side, "classes": info, "stride": args.stride, "offset": args.offset, "run": run}


def witness_tiles(path: str) -> tuple[F, list[tuple[float, float, float, float]]]:
    """Side and, per tile, (cx, cy, c, s) in board-centred float coordinates."""
    import yaml  # noqa: PLC0415

    w = yaml.safe_load(Path(path).read_text(encoding="utf-8"))["witness"]
    side = F(str(w["side"]))
    if F(str(w["square_size"])) != 1:
        raise SystemExit("witness tiles are not unit")
    half = side / 2
    tiles: list[tuple[float, float, float, float]] = []
    for sq in w["squares"]:
        if "corners" in sq:
            pts = [(F(str(x)), F(str(y))) for x, y in sq["corners"]]
            cx = sum((p[0] for p in pts), F(0)) / 4
            cy = sum((p[1] for p in pts), F(0)) / 4
            ex, ey = float(pts[1][0] - pts[0][0]), float(pts[1][1] - pts[0][1])
        else:
            cx, cy = F(str(sq["center"][0])), F(str(sq["center"][1]))
            if "basis" in sq:
                ex, ey = float(F(str(sq["basis"][0]))), float(F(str(sq["basis"][1])))
            else:
                ang = math.radians(float(sq["angle"]))
                ex, ey = math.cos(ang), math.sin(ang)
        norm = math.hypot(ex, ey)
        tiles.append((float(cx - half), float(cy - half), ex / norm, ey / norm))
    return side, tiles


def round_up_millionths(v: F) -> int:
    return -((-v.numerator * 1_000_000) // v.denominator)


def cmd_witness(args: argparse.Namespace) -> dict[str, Any]:
    side, tiles = witness_tiles(args.witness)
    side_m = round_up_millionths(side) + 10
    side_m += side_m % 2
    marks = sorted({(round(cx * 1e6), round(cy * 1e6)) for cx, cy, _, _ in tiles}, key=lambda p: (p[1], p[0]))
    if len(marks) != len(tiles):
        raise SystemExit("rounded centres collide")
    run = run_engine(args.engine, marks, side_m, [()], 1, args.nodes, args.class_seconds, 1500.0, Path(args.work))
    verdict = run["ledger"][0][0]
    return {
        "control": "K3",
        "witness": Path(args.witness).name,
        "tiles": len(tiles),
        "board_side_millionths": side_m,
        "expected": "OPEN",
        "engine": verdict,
        "pass": verdict == "OPEN",
        "run": run,
    }


def cmd_k1(args: argparse.Namespace) -> dict[str, Any]:
    marks, side, _ = load_marks(args.marks)
    wside, tiles = witness_tiles(args.witness)
    target = round_up_millionths(wside) + 1
    target += target % 2
    lam = F(target, side)
    scaled = sorted({(round(x * lam), round(y * lam)) for x, y in marks}, key=lambda p: (p[1], p[0]))
    if len(scaled) != len(marks):
        raise SystemExit("scaled marks collide")
    owners: list[int] = []
    unhit: list[int] = []
    least_margin = 1.0
    for t, (cx, cy, c, s) in enumerate(tiles):
        best, who = 9.0, -1
        for i, (mx, my) in enumerate(scaled):
            dx, dy = mx / 1e6 - cx, my / 1e6 - cy
            d = max(abs(c * dx + s * dy), abs(-s * dx + c * dy))
            if d < best:
                best, who = d, i
        if best < 0.5:
            owners.append(who)
            least_margin = min(least_margin, 0.5 - best)
        else:
            unhit.append(t)
    out: dict[str, Any] = {
        "control": "K1",
        "claim_side_millionths": side,
        "scaled_board_side_millionths": target,
        "witness": Path(args.witness).name,
        "witness_tiles_without_a_scaled_mark_strictly_inside": unhit,
        "least_margin_of_a_hit_float": least_margin if owners else None,
    }
    scaled_file = Path(args.work) / "k1-scaled-marks.json"
    scaled_file.parent.mkdir(parents=True, exist_ok=True)
    scaled_file.write_text(
        json.dumps({"side_millionths": target, "marks": [list(m) for m in scaled]}) + "\n", encoding="utf-8"
    )
    out["scaled_marks_file"] = scaled_file.name
    if not unhit:
        if len(set(owners)) != len(owners):
            raise SystemExit("two witness tiles own one mark: the witness is not a packing")
        left = tuple(sorted(set(range(len(scaled))) - set(owners)))
        run = run_engine(args.engine, scaled, target, [left], 1, args.nodes, args.class_seconds, 1500.0, Path(args.work))
        out["witness_class"] = list(left)
        out["engine_on_witness_class"] = run["ledger"][0][len(left)]
        out["engine_expected"] = "OPEN"
        out["run"] = run
    return out


def cmd_synthetic(args: argparse.Namespace) -> dict[str, Any]:
    grid = sorted({((i - 2) * 1_000_000, (j - 2) * 1_000_000) for i in range(5) for j in range(5)}, key=lambda p: (p[1], p[0]))
    k3d = run_engine(args.engine, grid, 5_000_010, [()], 1, args.nodes, args.class_seconds, 600.0, Path(args.work) / "k3d")
    k4a = run_engine(
        args.engine, [(-50_000, 0), (50_000, 0)], 1_200_000, [()], 1, args.nodes, args.class_seconds, 600.0, Path(args.work) / "k4a"
    )
    return {
        "K3d_5x5_grid_in_side_5.00001": {"expected": "OPEN", "engine": k3d["ledger"][0][0], "pass": k3d["ledger"][0][0] == "OPEN"},
        "K4a_two_marks_0.1_apart_in_side_1.2": {
            "expected": "EXCLUDED",
            "engine": k4a["ledger"][0][0],
            "pass": k4a["ledger"][0][0] == "EXCLUDED",
        },
    }


def main() -> int:
    ap = argparse.ArgumentParser(description=(__doc__ or "").split("\n", maxsplit=1)[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("classes")
    c.add_argument("marks")
    c.add_argument("--u", type=int, required=True)
    c.add_argument("--keep-reps", action="store_true")
    for name in ("exclude", "witness", "k1", "synthetic"):
        p = sub.add_parser(name)
        p.add_argument("--engine", required=True)
        p.add_argument("--nodes", type=int, default=2000)
        p.add_argument("--class-seconds", type=float, default=300.0)
        p.add_argument("--work", required=True)
        if name == "exclude":
            p.add_argument("marks")
            p.add_argument("--u", type=int, required=True)
            p.add_argument("--stride", type=int, required=True)
            p.add_argument("--offset", type=int, required=True)
            p.add_argument("--jobs", type=int, default=4)
            p.add_argument("--wall-seconds", type=float, default=1500.0)
            p.add_argument("--side-override", type=int, default=0)
            p.add_argument("--limit", type=int, default=0)
        if name == "witness":
            p.add_argument("witness")
        if name == "k1":
            p.add_argument("marks")
            p.add_argument("witness")
    ap.add_argument("--out")
    args = ap.parse_args()
    result = {
        "classes": cmd_classes,
        "exclude": cmd_exclude,
        "witness": cmd_witness,
        "k1": cmd_k1,
        "synthetic": cmd_synthetic,
    }[args.cmd](args)
    text = json.dumps(result, indent=1)
    if args.out:
        Path(args.out).write_text(text + "\n", encoding="utf-8")
    brief = {k: v for k, v in result.items() if k != "run"}
    if "run" in result:
        brief["run"] = {k: v for k, v in result["run"].items() if k != "ledger"}
    print(json.dumps(brief, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
