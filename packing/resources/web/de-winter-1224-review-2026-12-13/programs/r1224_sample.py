"""Lane r1224: premises, exact captures at given poses, and a local search for small captures.

Subcommands:
  premises FIELD [--n N] [--side T] --out OUT
      Decides the premises of the field exactly (r1224_field.premises and the merged
      eight-fold expansion's premises).
  exact FIELD --poses POSES.json --out OUT [--workers W]
      The exact capture of each listed square (x, y, t, side as rational strings).
  search FIELD --out OUT [--starts POSES.json] [--grid NX,NT] [--keep K] [--exact M]
         [--random R] [--seed S] [--workers W] [--workdir DIR]
      Proposes poses with a small unit-square capture by a float grid and local compass
      search (r1224_fcap.c), evaluates the M lowest and R random poses exactly, and reports
      the least exact capture found. Decides nothing unless an exact value is below 1 for a
      square inside the board, which refutes the field.

Written by lane r1224; imports only the standard library and this lane's modules.
"""

from __future__ import annotations

import argparse
import json
import math
import multiprocessing
import random
import subprocess
import sys
import time
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import r1224_exact as rx  # noqa: E402
import r1224_field as rf  # noqa: E402

_STATE: dict[str, object] = {}


def _init(path: str) -> None:
    field = rf.read_field(path)
    _STATE["field"] = field
    _STATE["index"] = rx.Index(rf.expand(field))


def _eval(pose: dict[str, str]) -> dict[str, object]:
    field = _STATE["field"]
    index = _STATE["index"]
    assert isinstance(field, rf.Field) and isinstance(index, rx.Index)
    x, y, t, side = (Fraction(pose[k]) for k in ("x", "y", "t", "side"))
    t0 = time.process_time()
    value = rx.capture(index, x, y, t, side)
    out = dict(pose)
    out.update(
        {
            "inside_board": rx.inside_board(x, y, t, side, field.side),
            "capture": str(value),
            "capture_float": float(value),
            "capture_minus_1": float(value - 1),
            "cpu": round(time.process_time() - t0, 3),
        }
    )
    return out


def run_exact(path: str, poses: list[dict[str, str]], workers: int) -> list[dict[str, object]]:
    if workers <= 1:
        _init(path)
        return [_eval(p) for p in poses]
    ctx = multiprocessing.get_context("fork")
    with ctx.Pool(workers, initializer=_init, initargs=(path,)) as pool:
        return pool.map(_eval, poses, chunksize=1)


def exact_pose(field: rf.Field, x: float, y: float, theta: float, label: str, side: Fraction = Fraction(1)) -> dict[str, str]:
    """A rational pose near a float one, with the square moved into the board exactly."""
    theta = math.fmod(theta, math.pi / 2)
    if theta < 0:
        theta += math.pi / 2
    t = Fraction(repr(math.tan(theta / 2)))
    h = rx.half_extent(t, side)
    cx = min(max(Fraction(repr(x)), h), field.side - h)
    cy = min(max(Fraction(repr(y)), h), field.side - h)
    return {"label": label, "x": str(cx), "y": str(cy), "t": str(t), "side": str(side)}


def compile_fcap(workdir: Path) -> Path:
    exe = workdir / "r1224_fcap"
    subprocess.run(
        ["gcc", "-O2", "-std=c11", "-ffp-contract=off", "-fno-fast-math", "-o", str(exe), str(HERE / "r1224_fcap.c"), "-lm"],
        check=True,
    )
    return exe


def cmd_premises(a: argparse.Namespace) -> int:
    t0 = time.process_time()
    field = rf.read_field(a.field)
    prem = rf.premises(field, a.n, Fraction(a.side) if a.side else None)
    measure = rf.expand(field)
    mprem = rf.measure_premises(field, measure)
    doc = {
        "program": "r1224_sample.py premises",
        "field": {"name": Path(a.field).name, "sha256": field.sha256, "raw_sha256": field.raw_sha256},
        "premises": prem,
        "measure": mprem,
        "ok": bool(prem["ok"] and mprem["ok"]),
        "cpu": round(time.process_time() - t0, 2),
    }
    Path(a.out).write_text(json.dumps(doc, indent=1) + "\n", encoding="utf-8")
    print(f"PREMISES {Path(a.field).name} n={field.n} side={field.side} ok={doc['ok']} rows={prem['rows']} "
          f"rects={mprem['distinct_rectangles']} n-total={prem['n_minus_total']} cpu={doc['cpu']}")
    return 0 if doc["ok"] else 1


def cmd_exact(a: argparse.Namespace) -> int:
    poses = json.loads(Path(a.poses).read_text(encoding="utf-8"))
    t0 = time.time()
    res = run_exact(a.field, poses, a.workers)
    inside = [r for r in res if r["inside_board"]]
    least = min(inside, key=lambda r: Fraction(r["capture"])) if inside else None
    doc = {
        "program": "r1224_sample.py exact",
        "field": Path(a.field).name,
        "poses": len(res),
        "inside_board": len(inside),
        "below_1_inside_board": sum(1 for r in inside if Fraction(r["capture"]) < 1),
        "least_inside_board": least,
        "wall_seconds": round(time.time() - t0, 1),
        "results": res,
    }
    Path(a.out).write_text(json.dumps(doc, indent=1) + "\n", encoding="utf-8")
    lf = least["capture_float"] if least else None
    print(f"EXACT {Path(a.field).name} poses={len(res)} inside={len(inside)} below1={doc['below_1_inside_board']} least={lf!r}")
    return 0


def cmd_search(a: argparse.Namespace) -> int:
    t0 = time.time()
    c0 = time.process_time()
    field = rf.read_field(a.field)
    measure = rf.expand(field)
    work = Path(a.workdir)
    work.mkdir(parents=True, exist_ok=True)
    rects = work / "rects.txt"
    rf.write_float_file(measure, field.side, rects)
    exe = compile_fcap(work)
    side = float(field.side)
    nx, nt = (int(v) for v in a.grid.split(","))
    lines = [f"grid 1 {side / 2!r} {side!r} {nx} {side / 2!r} {side!r} {nx} 0 {math.pi / 4!r} {nt} {a.keep}\n"]
    starts = []
    if a.starts:
        for p in json.loads(Path(a.starts).read_text(encoding="utf-8")):
            t = float(Fraction(p["t"]))
            starts.append((float(Fraction(p["x"])), float(Fraction(p["y"])), 2 * math.atan(t), p.get("label", "start")))
    proc = subprocess.run([str(exe), str(rects)], input="".join(lines), capture_output=True, text=True, check=True)
    grid = [tuple(float(v) for v in ln.split()[1:]) for ln in proc.stdout.splitlines() if ln.startswith("GRID ")]
    for k, (v, x, y, th) in enumerate(grid):
        starts.append((x, y, th, f"grid{k}"))
    mins_in = "".join(f"min {x!r} {y!r} {th!r} 1 {a.maxevals}\n" for x, y, th, _ in starts)
    proc = subprocess.run([str(exe), str(rects)], input=mins_in, capture_output=True, text=True, check=True)
    mins = []
    for (x0, y0, th0, label), ln in zip(starts, [ln for ln in proc.stdout.splitlines() if ln.startswith("MIN ")], strict=True):
        v, x, y, th, ev = ln.split()[1:]
        mins.append({"label": label, "float_value": float(v), "x": float(x), "y": float(y), "theta": float(th), "evals": int(ev),
                     "start": [x0, y0, th0]})
    mins.sort(key=lambda m: m["float_value"])
    # Distinct minima: drop a minimum within 1e-6 in position and angle of a lower one.
    distinct = []
    for m in mins:
        if all(abs(m["x"] - d["x"]) > 1e-6 or abs(m["y"] - d["y"]) > 1e-6 or abs(m["theta"] - d["theta"]) > 1e-6 for d in distinct):
            distinct.append(m)
    poses = [exact_pose(field, m["x"], m["y"], m["theta"], f"min:{m['label']}") for m in distinct[: a.exact]]
    rng = random.Random(a.seed)
    tmax = math.sqrt(2) - 1
    for k in range(a.random):
        t = Fraction(rng.randrange(0, 10**12), 10**12) * Fraction(repr(tmax))
        h = rx.half_extent(t, Fraction(1))
        lo, hi = field.side / 2, field.side - h
        kind = k % 4
        cx = lo + (hi - lo) * Fraction(rng.randrange(0, 10**9), 10**9)
        cy = lo + (hi - lo) * Fraction(rng.randrange(0, 10**9), 10**9)
        if kind == 1:
            cx = hi
        elif kind == 2:
            cx = cy = hi
        poses.append({"label": f"random{k}:{['free', 'wall', 'corner', 'free'][kind]}", "x": str(cx), "y": str(cy), "t": str(t), "side": "1"})
    res = run_exact(a.field, poses, a.workers)
    inside = [r for r in res if r["inside_board"]]
    least = min(inside, key=lambda r: Fraction(r["capture"]))
    for r in res:
        r.pop("cpu", None)
    doc = {
        "program": "r1224_sample.py search",
        "field": {"name": Path(a.field).name, "sha256": field.sha256},
        "side": str(field.side),
        "grid": {"nx": nx, "nt": nt, "keep": a.keep, "lowest_float": grid[0][0] if grid else None},
        "starts": len(starts),
        "local_minima": len(mins),
        "distinct_minima": len(distinct),
        "lowest_float_minima": distinct[:20],
        "exact_poses": len(res),
        "inside_board": len(inside),
        "below_1_inside_board": sum(1 for r in inside if Fraction(r["capture"]) < 1),
        "least_inside_board": least,
        "exact": res,
        "wall_seconds": round(time.time() - t0, 1),
        "cpu_seconds_driver": round(time.process_time() - c0, 1),
    }
    Path(a.out).write_text(json.dumps(doc, indent=1) + "\n", encoding="utf-8")
    print(f"SEARCH {Path(a.field).name} starts={len(starts)} distinct={len(distinct)} exact={len(res)} "
          f"below1={doc['below_1_inside_board']} least={least['capture_float']!r} at {least['label']} wall={doc['wall_seconds']}")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("premises")
    p.add_argument("field")
    p.add_argument("--n", type=int)
    p.add_argument("--side")
    p.add_argument("--out", required=True)
    p = sub.add_parser("exact")
    p.add_argument("field")
    p.add_argument("--poses", required=True)
    p.add_argument("--out", required=True)
    p.add_argument("--workers", type=int, default=1)
    p = sub.add_parser("search")
    p.add_argument("field")
    p.add_argument("--out", required=True)
    p.add_argument("--starts")
    p.add_argument("--grid", default="60,9")
    p.add_argument("--keep", type=int, default=150)
    p.add_argument("--maxevals", type=int, default=4000)
    p.add_argument("--exact", type=int, default=25)
    p.add_argument("--random", type=int, default=40)
    p.add_argument("--seed", type=int, default=1224)
    p.add_argument("--workers", type=int, default=1)
    p.add_argument("--workdir", required=True)
    a = ap.parse_args()
    return {"premises": cmd_premises, "exact": cmd_exact, "search": cmd_search}[a.cmd](a)


if __name__ == "__main__":
    sys.exit(main())
