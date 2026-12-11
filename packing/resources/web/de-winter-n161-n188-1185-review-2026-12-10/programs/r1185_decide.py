"""Lane r1185: decide that every unit square inside a board captures at least 1.

The measure is a field file's rows expanded under the symmetries of its board,
optionally cut by the slit transform, scaled and padded (r1185_common). The measure must
be symmetric under the eight symmetries of the board (checked exactly); then every unit
square inside the board is the image of one with half-angle tangent t in
[0, sqrt 2 - 1] and centre in [side/2, side - rho(t)]^2, and these are the poses
decided here.

The centres [side/2, side - 1/2]^2 are cut into cells. In a cell, a job is a bin of the
tree of r1185_common and a box of centres; the branch and bound r1185_bnb.c proves the
core capture on boxes of the job (a Brunn-Minkowski bound from the four corners of a box) and returns the bounding box of what it gave up, which
goes to the bin's four children, to a fixed last level. The decided boxes are the
leaves; r1185_cover.gaps then checks, in exact rationals and from the leaves alone, that
they cover every pose of the cell.

Cell verdicts:
  DECIDED      the leaves cover the cell
  REFUTED      an exact unit-square capture below the threshold at a rational pose
               inside the board
  NOT_DECIDED  something was left at the last level and no exact witness was found

    python3 -I r1185_decide.py FIELD.json --sigma 17/4 --width 1/4000 --total-below 1/1000000000 \
        --workers 4 --workdir DIR --out OUT.json
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import multiprocessing
import os
import resource
import struct
import subprocess
import sys
import time
from fractions import Fraction as F
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import r1185_common as rc  # noqa: E402
import r1185_cover  # noqa: E402

BNB_SOURCE = HERE / "r1185_bnb.c"
CFLAGS = ["-O2", "-std=c11", "-ffp-contract=off", "-fno-fast-math"]
FBox = tuple[float, float, float, float]  # x0, x1, y0, y1 in binary64, read as exact rationals


def build_bnb(workdir: Path) -> Path:
    exe = workdir / "r1185_bnb"
    subprocess.run(["gcc", *CFLAGS, "-o", str(exe), str(BNB_SOURCE), "-lm"], check=True)
    return exe


def write_measure(mu: rc.Mu, path: Path) -> None:
    """Each coordinate as a pair of doubles around it, the density and mass rounded down."""
    with path.open("wb") as out:
        out.write(struct.pack("<i", len(mu.rects)))
        for x0, y0, x1, y1, dens in mu.rects:
            mass = dens * (x1 - x0) * (y1 - y0)
            fields = [
                rc.f_dn(x0), rc.f_up(x0), rc.f_dn(x1), rc.f_up(x1),
                rc.f_dn(y0), rc.f_up(y0), rc.f_dn(y1), rc.f_up(y1),
                rc.f_dn(dens), rc.f_dn(mass),
            ]  # fmt: skip
            out.write(struct.pack("<10d", *fields))


def build_mu(field: rc.Field, sigma: F | None, width: F, total: F | None, factor: F, padding: F) -> tuple[rc.Mu, F]:
    """The measure of a run and the factor applied to every mass of the field."""
    declared = sum((row[4] for row in field.rows), F(0))
    kappa = factor * (F(1) if total is None else total / declared)
    mu = rc.expand(field, kappa)
    if sigma is not None:
        mu = rc.slit(mu, sigma, width)
    if padding:
        mu = rc.pad(mu, padding)
    return mu, kappa


def grid(side: F, per_unit: int) -> tuple[F, F, int]:
    """The low end of the centres, the pitch and the number of cells per axis."""
    lo, hi = side / 2, side - F(1, 2)
    count = max(1, math.ceil((hi - lo) * per_unit))
    return lo, (hi - lo) / count, count


def cell_box(side: F, per_unit: int, i: int, j: int) -> r1185_cover.Box:
    lo, pitch, _ = grid(side, per_unit)
    return (lo + i * pitch, lo + (i + 1) * pitch, lo + j * pitch, lo + (j + 1) * pitch)


def _outward(box: r1185_cover.Box) -> FBox:
    x0, x1, y0, y1 = rc.f_dn(box[0]), rc.f_up(box[1]), rc.f_dn(box[2]), rc.f_up(box[3])
    if x1 <= x0:
        x1 = math.nextafter(x0, math.inf)
    if y1 <= y0:
        y1 = math.nextafter(y0, math.inf)
    return x0, x1, y0, y1


def _job_box(parent: FBox, b: rc.Bin, side: F) -> FBox | None:
    """The part of a float box inside the bin's domain, rounded outward; None when empty."""
    lo, hi = side / 2, side - rc.rho(b.a)
    x0, x1, y0, y1 = (F(v) for v in parent)
    a0, a1, b0, b1 = max(x0, lo), min(x1, hi), max(y0, lo), min(y1, hi)
    if a0 > a1 or b0 > b1:
        return None
    return _outward((a0, a1, b0, b1))


def run_cell(task: dict[str, object]) -> dict[str, object]:
    """Decide one cell: rounds of jobs, one level of the tree per round."""
    side = F(str(task["side"]))
    per_unit = int(str(task["per_unit"]))
    i, j = int(str(task["i"])), int(str(task["j"]))
    last = int(str(task["levels"]))
    threshold = F(str(task["threshold"]))
    workdir = Path(str(task["workdir"]))
    cell = cell_box(side, per_unit, i, j)
    outer = _outward(cell)
    wide = (
        math.nextafter(outer[0], -math.inf), math.nextafter(outer[1], math.inf),
        math.nextafter(outer[2], -math.inf), math.nextafter(outer[3], math.inf),
    )  # fmt: skip
    cell_line = "cell 0 " + " ".join(v.hex() for v in wide)
    pending: list[tuple[rc.Bin, FBox]] = []
    for index in range(rc.LEVEL0):
        b = rc.tree_bin(0, index)
        if not rc.below_fold(b.a):
            continue
        box = _job_box(outer, b, side)
        if box is not None:
            pending.append((b, box))
    leaves: list[tuple[int, int, float, float, float, float]] = []
    left: list[dict[str, object]] = []
    stats: dict[str, object] = {"jobs": [0] * (last + 1), "partial": [0] * (last + 1), "boxes": 0, "cpu": 0.0}
    least_bound = math.inf
    lows: list[tuple[float, int, int, float, float]] = []
    level = 0
    while pending:
        lines = [cell_line]
        for key, (b, box) in enumerate(pending):
            prem = rc.bin_premise(b)
            if prem["ok"] is not True:
                return {"i": i, "j": j, "verdict": "PREMISE_FAIL", "premise": prem}
            c, s = rc.cos_sin(b.node)
            half = b.core / 2
            slack = float((1 - b.core) / 8) if level < last else 0.0
            maxboxes = int(str(task["maxboxes"])) * (8 if level == last else 1)
            fields = [float(c), float(s), rc.f_dn(half), rc.f_up(half), *box, rc.f_up(threshold)]
            lines.append(
                f"decide {key} " + " ".join(v.hex() for v in fields)
                + f" {maxboxes} {float(str(task['minside'])).hex()} "
                + f"{float(str(task['failsize'])).hex()} {slack.hex()}"
            )  # fmt: skip
        got = subprocess.run(
            [str(task["exe"]), str(task["measure"])], input="\n".join(lines) + "\n", capture_output=True, text=True, check=True
        )
        recs = [json.loads(line) for line in got.stdout.splitlines()]
        if len(recs) != len(pending) + 1 or recs[0]["status"] != "CELL":
            raise RuntimeError("the branch and bound lost a job")
        nxt: list[tuple[rc.Bin, FBox]] = []
        for (b, box), rec in zip(pending, recs[1:], strict=True):
            jobs = stats["jobs"]
            assert isinstance(jobs, list)
            jobs[level] += 1
            stats["boxes"] = int(str(stats["boxes"])) + int(rec["boxes"])
            stats["cpu"] = float(str(stats["cpu"])) + float(rec["cpu"])
            if rec["least_bound"] != "inf":
                least_bound = min(least_bound, float.fromhex(rec["least_bound"]))
            if rec["acc_est"] != "inf":
                lows.append((float.fromhex(rec["acc_est"]), b.level, b.index, float.fromhex(rec["acc_x"]), float.fromhex(rec["acc_y"])))
            if rec["status"] == "DECIDED":
                leaves.append((b.level, b.index, *box))
                continue
            if rec["status"] != "PARTIAL":
                raise RuntimeError(f"unexpected status {rec['status']}")
            partial = stats["partial"]
            assert isinstance(partial, list)
            partial[level] += 1
            fx0, fx1, fy0, fy1 = (float.fromhex(rec[k]) for k in ("fx0", "fx1", "fy0", "fy1"))
            x0, x1, y0, y1 = box
            if not (x0 <= fx0 <= fx1 <= x1 and y0 <= fy0 <= fy1 <= y1):
                raise RuntimeError("a failure box outside its job")
            # the four closed rectangles of the job's box outside the open failure box
            if fx0 > x0:
                leaves.append((b.level, b.index, x0, fx0, y0, y1))
            if fx1 < x1:
                leaves.append((b.level, b.index, fx1, x1, y0, y1))
            if fy0 > y0:
                leaves.append((b.level, b.index, fx0, fx1, y0, fy0))
            if fy1 < y1:
                leaves.append((b.level, b.index, fx0, fx1, fy1, y1))
            if level == last:
                left.append(
                    {
                        "level": b.level, "index": b.index, "box": [fx0, fx1, fy0, fy1],
                        "least_est": float.fromhex(rec["least_est"]) if rec["least_est"] != "inf" else None,
                        "at": [float.fromhex(rec["est_x"]), float.fromhex(rec["est_y"])] if rec["least_est"] != "inf" else None,
                        "why": {k: rec[k] for k in ("nfail_est", "nfail_small", "nfail_budget")},
                    }
                )  # fmt: skip
                continue
            for k in range(4):
                child = rc.tree_bin(level + 1, 4 * b.index + k)
                if not rc.below_fold(child.a):
                    continue
                cbox = _job_box((fx0, fx1, fy0, fy1), child, side)
                if cbox is not None:
                    nxt.append((child, cbox))
        pending = nxt
        level += 1
    by_bin: dict[tuple[int, int], list[r1185_cover.Box]] = {}
    for lv, idx, x0, x1, y0, y1 in leaves:
        by_bin.setdefault((lv, idx), []).append((F(x0), F(x1), F(y0), F(y1)))
    found = r1185_cover.gaps(cell, by_bin, side, last)
    digest = hashlib.sha256(json.dumps([[lv, idx, x0.hex(), x1.hex(), y0.hex(), y1.hex()] for lv, idx, x0, x1, y0, y1 in leaves]).encode()).hexdigest()
    leaf_path = workdir / f"leaves-{i}-{j}.json"
    leaf_path.write_text(json.dumps([[lv, idx, x0.hex(), x1.hex(), y0.hex(), y1.hex()] for lv, idx, x0, x1, y0, y1 in leaves]))
    lows.sort()
    out: dict[str, object] = {
        "i": i, "j": j,
        "cell": [rc.tok(v) for v in cell],
        "leaves": len(leaves),
        "leaves_by_level": [sum(1 for lf in leaves if lf[0] == lv) for lv in range(last + 1)],
        "leaves_sha256": digest,
        "gaps": len(found),
        "gap_sample": [[lv, idx, [[rc.tok(v) for v in bx] for bx in region[:2]]] for lv, idx, region in found[:3]],
        "left_at_last_level": left[:20],
        "left_count": len(left),
        "least_accepted_bound": least_bound if least_bound < math.inf else None,
        "lowest_estimates": lows[:3],  # least corner estimates over proved boxes
        **stats,
    }  # fmt: skip
    out["verdict"] = "DECIDED" if not found and not left else "NOT_DECIDED"
    return out


class Decider:
    """One symmetric measure on [0, side]^2, a compiled branch and bound, and the cell grid."""

    def __init__(self, mu: rc.Mu, workdir: Path, *, per_unit: int = 4, levels: int = 6,
                 maxboxes: int = 400_000, minside: float = 2.0**-18, failsize: float = 2.0**-5,
                 threshold: F = F(1)) -> None:  # fmt: skip
        self.mu = mu
        self.workdir = workdir
        workdir.mkdir(parents=True, exist_ok=True)
        self.exe = build_bnb(workdir)
        self.measure = workdir / f"measure-{os.getpid()}-{id(self)}.bin"
        write_measure(mu, self.measure)
        self.params: dict[str, object] = {
            "side": rc.tok(mu.side), "per_unit": per_unit, "levels": levels, "maxboxes": maxboxes,
            "minside": minside, "failsize": failsize, "threshold": rc.tok(threshold),
            "exe": str(self.exe), "measure": str(self.measure), "workdir": str(workdir),
        }  # fmt: skip
        self.threshold = threshold
        self.per_unit = per_unit
        self.count = grid(mu.side, per_unit)[2]

    def cells(self) -> list[tuple[int, int]]:
        return [(i, j) for i in range(self.count) for j in range(self.count)]

    def exact(self, core: F, t: F, x: F, y: F) -> F:
        return rc.capture(self.mu.rects, core, t, x, y)

    def square_witness(self, b: rc.Bin, x: float, y: float) -> dict[str, object]:
        """Exact unit-square captures of the bin near a float centre, clamped into the board."""
        side = self.mu.side
        tried: list[dict[str, object]] = []
        for t in (b.node, b.a, b.b):
            if not rc.below_fold(t):
                continue
            half = rc.rho(t)
            cx, cy = min(max(F(x), half), side - half), min(max(F(y), half), side - half)
            if not rc.inside_board(F(1), t, cx, cy, F(0), side):
                continue
            value = self.exact(F(1), t, cx, cy)
            row: dict[str, object] = {"tangent": rc.tok(t), "centre": [rc.tok(cx), rc.tok(cy)], "exact": rc.tok(value), "capture": float(value)}
            tried.append(row)
            if value < self.threshold:
                return {"below": row}
        return {"none_below": tried}

    def decide(self, cells: list[tuple[int, int]], workers: int = 1, journal: Path | None = None) -> list[dict[str, object]]:
        done: dict[tuple[int, int], dict[str, object]] = {}
        if journal is not None and journal.exists():
            for line in journal.read_text().splitlines():
                rec = json.loads(line)
                done[(rec["i"], rec["j"])] = rec
        tasks = [{**self.params, "i": i, "j": j} for i, j in cells if (i, j) not in done]
        sink = journal.open("a") if journal is not None else None
        if tasks:
            if workers > 1:
                with multiprocessing.Pool(workers) as pool:
                    for rec in pool.imap_unordered(run_cell, tasks):
                        done[(int(str(rec["i"])), int(str(rec["j"])))] = rec
                        if sink is not None:
                            sink.write(json.dumps(rec) + "\n")
                            sink.flush()
            else:
                for task in tasks:
                    rec = run_cell(task)
                    done[(int(str(rec["i"])), int(str(rec["j"])))] = rec
                    if sink is not None:
                        sink.write(json.dumps(rec) + "\n")
                        sink.flush()
        if sink is not None:
            sink.close()
        records = [done[c] for c in cells]
        for rec in records:
            if rec["verdict"] != "NOT_DECIDED" or "witness" in rec:
                continue
            for item in rec["left_at_last_level"]:  # type: ignore[union-attr]
                if item["at"] is None:
                    continue
                b = rc.tree_bin(int(item["level"]), int(item["index"]))
                got = self.square_witness(b, float(item["at"][0]), float(item["at"][1]))
                if "below" in got:
                    rec["verdict"] = "REFUTED"
                    rec["witness"] = got["below"]
                    break
                rec.setdefault("squares_tried", []).append(got["none_below"])  # type: ignore[union-attr]
        return records

    def lowest_squares(self, records: list[dict[str, object]], count: int) -> list[dict[str, object]]:
        """Exact unit-square captures where proved boxes had the lowest core estimates (sharpness, no verdict)."""
        lows = sorted(tuple(low) for rec in records for low in rec.get("lowest_estimates", []))  # type: ignore[union-attr]
        out: list[dict[str, object]] = []
        for est, level, index, x, y in lows[:count]:
            b = rc.tree_bin(int(level), int(index))
            got = self.square_witness(b, float(x), float(y))
            rows = [got["below"]] if "below" in got else got["none_below"]
            assert isinstance(rows, list)
            for row in rows:
                out.append({"core_estimate": est, "level": level, "index": index, **row})
        out.sort(key=lambda r: float(str(r["capture"])))
        return out


def summarize(records: list[dict[str, object]], levels: int) -> dict[str, object]:
    by: dict[str, int] = {}
    for rec in records:
        by[str(rec["verdict"])] = by.get(str(rec["verdict"]), 0) + 1
    bounds = [float(str(r["least_accepted_bound"])) for r in records if r.get("least_accepted_bound") is not None]
    return {
        "cells": len(records),
        "verdicts": by,
        "not_decided": [[r["i"], r["j"]] for r in records if r["verdict"] != "DECIDED"][:400],
        "leaves": sum(int(str(r.get("leaves", 0))) for r in records),
        "leaves_by_level": [sum(r["leaves_by_level"][lv] for r in records if "leaves_by_level" in r) for lv in range(levels + 1)],  # type: ignore[index]
        "jobs_by_level": [sum(r["jobs"][lv] for r in records if "jobs" in r) for lv in range(levels + 1)],  # type: ignore[index]
        "boxes": sum(int(str(r.get("boxes", 0))) for r in records),
        "cpu_seconds_branch_and_bound": round(sum(float(str(r.get("cpu", 0))) for r in records), 1),
        "least_accepted_bound": min(bounds) if bounds else None,
    }


def parse_cells(spec: str, count: int) -> list[tuple[int, int]]:
    if spec == "all":
        return [(i, j) for i in range(count) for j in range(count)]
    out: list[tuple[int, int]] = []
    for part in spec.split(";"):
        i, j = part.split(",")
        out.append((int(i), int(j)))
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("field")
    ap.add_argument("--sigma", default="none", help="the seam of the slit transform, exact, or none")
    ap.add_argument("--width", default="0", help="the width of each empty strip, exact")
    ap.add_argument("--total-below", default="none", help="scale every mass so the total is n minus this, exact, or none")
    ap.add_argument("--mass-factor", default="1", help="a further factor on every mass (controls)")
    ap.add_argument("--pad", default="0", help="enlarge the board by this on every side (controls)")
    ap.add_argument("--cells", default="all", help='all, or "i,j;i,j;..."')
    ap.add_argument("--per-unit", type=int, default=4)
    ap.add_argument("--levels", type=int, default=6)
    ap.add_argument("--maxboxes", type=int, default=400_000)
    ap.add_argument("--workers", type=int, default=1)
    ap.add_argument("--lowest", type=int, default=12)
    ap.add_argument("--workdir", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    started = time.time()
    field = rc.load_field(args.field)
    sigma = None if args.sigma == "none" else F(args.sigma)
    width = F(args.width)
    total = None if args.total_below == "none" else field.n - F(args.total_below)
    mu, kappa = build_mu(field, sigma, width, total, F(args.mass_factor), F(args.pad))
    want = None if total is None else total * F(args.mass_factor)
    strips = rc.slit_strips(field.side, sigma, width) if sigma is not None else []
    strips = [(a + F(args.pad), b + F(args.pad)) for a, b in strips]
    fprem = rc.field_premises(field)
    mprem = rc.mu_premises(mu, field.n, want, strips)
    doc: dict[str, object] = {
        "program": "r1185_decide.py",
        "field": {"path": args.field, "sha256": field.raw_sha256},
        "n": field.n,
        "field_side": rc.tok(field.side),
        "sigma": args.sigma, "width": args.width, "pad": args.pad,
        "board_side": rc.tok(mu.side),
        "mass_factor_applied": rc.tok(kappa),
        "field_premises": fprem,
        "measure_premises": mprem,
        "tree": rc.tree_premises(),
        "workdir_name": Path(args.workdir).name,
        "levels": args.levels, "per_unit": args.per_unit, "maxboxes": args.maxboxes,
    }  # fmt: skip
    if fprem["ok"] is not True or mprem["ok"] is not True or rc.below_fold(rc.TMAX):
        doc["status"] = "PREMISES_FAIL"
        rc.dump(doc, args.out)
        print("PREMISES_FAIL", json.dumps({**fprem, **mprem})[:600])
        return 2
    workdir = Path(args.workdir)
    decider = Decider(mu, workdir, per_unit=args.per_unit, levels=args.levels, maxboxes=args.maxboxes)
    doc["cells_per_axis"] = decider.count
    cells = parse_cells(args.cells, decider.count)
    records = decider.decide(cells, args.workers, workdir / "journal.jsonl")
    summary = summarize(records, args.levels)
    doc["requested"] = args.cells
    doc["summary"] = summary
    doc["lowest_exact_unit_squares"] = decider.lowest_squares(records, args.lowest)
    usage = resource.getrusage(resource.RUSAGE_CHILDREN), resource.getrusage(resource.RUSAGE_SELF)
    doc["cpu_seconds_this_invocation"] = round(sum(u.ru_utime + u.ru_stime for u in usage), 1)
    doc["wall_seconds_this_invocation"] = round(time.time() - started, 1)
    verdicts = summary["verdicts"]
    assert isinstance(verdicts, dict)
    whole = args.cells == "all"
    if verdicts.get("REFUTED"):
        doc["status"] = "REFUTED"
    elif set(verdicts) == {"DECIDED"}:
        doc["status"] = "DECIDED" if whole else "DECIDED_ON_CELLS"
    else:
        doc["status"] = "NOT_DECIDED"
    doc["records"] = records
    rc.dump(doc, args.out)
    print(doc["status"], json.dumps(summary)[:900])
    return 0 if doc["status"] in ("DECIDED", "DECIDED_ON_CELLS") else 1


if __name__ == "__main__":
    raise SystemExit(main())
