"""Lane r1185: the controls of controls-plan.json on a subject field, with bounded depth.

Written AFTER the checker freeze: r1185_controls.py is the frozen text, this is the one run.

    python3 -I r1185_controls_bounded.py FIELD.json --sigma 17/4 --width 1/4000 --total-below 1/1000000000 \
        --main MAIN.json --fit FIT.json --workdir DIR --out OUT.json

MAIN.json is the output of r1185_decide.py on the whole board; its lowest exact unit
square fixes the sharp controls. FIT.json is the package's fit certificate, read as data
for the list of fitted boundary patches (K3d). Every control builds a valid measure and
runs the same decider; a control passes only when its outcome is the expected one, and a
probe only reports.

Changed from the frozen r1185_controls.py (digest 5333bdea...27dd in
frozen/checker-frozen-digests.txt): the controls whose measure fails over a whole cell at
every tangent (K3a, K3c, K4) run the decider with one level of refinement below level 0,
and the K3d probes with three, where the frozen text ran all six. A measure that fails
everywhere sends every bin to its four children at every level, 296 * 4^6 jobs a cell at
the last one; the first run of K3a was stopped after 14 minutes in that descent. What
refuses in these controls is an exact unit square below 1 inside the board, which does not
depend on the depth. BROAD and PROBE below are the two depths.
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from dataclasses import replace
from fractions import Fraction as F
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import r1185_common as rc  # noqa: E402
import r1185_cover  # noqa: E402
import r1185_decide as rd  # noqa: E402


BROAD = 1  # levels below level 0 for a control that fails over a whole cell
PROBE = 3  # levels for the K3d probes


def status_of(records: list[dict[str, object]]) -> str:
    verdicts = {str(r["verdict"]) for r in records}
    return "REFUTED" if "REFUTED" in verdicts else "DECIDED" if verdicts == {"DECIDED"} else "NOT_DECIDED"


def brief(records: list[dict[str, object]]) -> list[dict[str, object]]:
    out = []
    for r in records:
        row: dict[str, object] = {"cell": [r["i"], r["j"]], "verdict": r["verdict"], "leaves_by_level": r.get("leaves_by_level"), "least_accepted_bound": r.get("least_accepted_bound"), "cpu": r.get("cpu")}
        if "witness" in r:
            row["witness"] = r["witness"]
        if r["verdict"] == "NOT_DECIDED":
            row["left_count"] = r.get("left_count")
            row["squares_tried"] = r.get("squares_tried", [])[:2]  # type: ignore[index]
        out.append(row)
    return out


def cell_of(side: F, per_unit: int, x: F, y: F) -> tuple[int, int]:
    """The cell of the quadrant holding the image of (x, y) under the symmetries, centre folded into the quadrant."""
    lo, pitch, count = rd.grid(side, per_unit)
    fx, fy = max(x, side - x), max(y, side - y)
    return min(count - 1, max(0, math.floor((fx - lo) / pitch))), min(count - 1, max(0, math.floor((fy - lo) / pitch)))


class Run:
    def __init__(self, args: argparse.Namespace) -> None:
        self.args = args
        self.field = rc.load_field(args.field)
        self.sigma = F(args.sigma)
        self.width = F(args.width)
        self.total = self.field.n - F(args.total_below)
        self.workdir = Path(args.workdir)
        self.levels = args.levels
        self.count = 0
        self.cpu = 0.0

    def mu(self, *, field: rc.Field | None = None, width: F | None = None, factor: F = F(1), padding: F = F(0), kappa_from: rc.Field | None = None, slit: bool = True) -> rc.Mu:
        fld = self.field if field is None else field
        base = self.field if kappa_from is None else kappa_from
        declared = sum((row[4] for row in base.rows), F(0))
        kappa = factor * self.total / declared
        mu = rc.expand(fld, kappa)
        if slit:
            mu = rc.slit(mu, self.sigma, self.width if width is None else width)
        if padding:
            mu = rc.pad(mu, padding)
        return mu

    def decide(self, mu: rc.Mu, cells: list[tuple[int, int]], levels: int | None = None) -> tuple[str, list[dict[str, object]], rd.Decider]:
        self.count += 1
        decider = rd.Decider(mu, self.workdir / f"run-{self.count}", levels=self.levels if levels is None else levels)
        cells = sorted({(min(i, decider.count - 1), min(j, decider.count - 1)) for i, j in cells})
        records = decider.decide(cells, workers=self.args.workers)
        self.cpu += sum(float(str(r.get("cpu", 0))) for r in records)
        return status_of(records), records, decider


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("field")
    ap.add_argument("--sigma", required=True)
    ap.add_argument("--width", required=True)
    ap.add_argument("--total-below", required=True)
    ap.add_argument("--main", required=True)
    ap.add_argument("--fit", required=True)
    ap.add_argument("--levels", type=int, default=6)
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--only", default="")
    ap.add_argument("--workdir", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    run = Run(args)
    field, n = run.field, run.field.n
    main_doc = json.loads(Path(args.main).read_text())
    per_unit = int(main_doc["per_unit"])
    only = set(args.only.split(",")) if args.only else set()
    out: dict[str, object] = {"program": "r1185_controls_bounded.py", "field_sha256": field.raw_sha256, "n": n, "controls": {}}
    controls = out["controls"]
    assert isinstance(controls, dict)

    def want(name: str) -> bool:
        return not only or name in only

    mu0 = run.mu()
    side2 = mu0.side
    low = main_doc["lowest_exact_unit_squares"][0]
    low_t, low_x, low_y = F(low["tangent"]), F(low["centre"][0]), F(low["centre"][1])
    low_value = rc.capture(mu0.rects, F(1), low_t, low_x, low_y)
    low_cell = cell_of(side2, per_unit, low_x, low_y)
    count2 = rd.grid(side2, per_unit)[2]
    lo2, pitch2, _ = rd.grid(side2, per_unit)
    seam = field.side - run.sigma + run.width  # the low edge of the far strip, in the quadrant
    seam_i = min(count2 - 1, max(0, math.floor((seam - lo2) / pitch2)))
    seam_cells = sorted({(i, low_cell[1]) for i in range(max(0, seam_i - 3), min(count2, seam_i + 4))} | {(seam_i, seam_i), low_cell})
    wall_cells = [(count2 - 1, count2 - 1), (count2 - 1, low_cell[1]), (count2 - 1, 0), (count2 - 1, seam_i)]
    out["least_exact_unit_square"] = {"tangent": rc.tok(low_t), "centre": [rc.tok(low_x), rc.tok(low_y)], "exact": rc.tok(low_value), "capture": float(low_value), "cell": list(low_cell)}

    if want("K1"):
        rungs = []
        for name in ("101/100", "11/10", "3/2", "2", "4"):
            status, records, _ = run.decide(run.mu(width=run.width * F(name)), seam_cells)
            rungs.append({"strip_width_factor": name, "side": rc.tok(field.side + 2 * run.width * F(name)), "status": status, "cells": brief(records)})
        pads = []
        for name in ("1/100", "1/10", "1"):
            status, records, _ = run.decide(run.mu(padding=run.width * F(name)), wall_cells)
            pads.append({"padding_over_width": name, "side": rc.tok(side2 + 2 * run.width * F(name)), "status": status, "cells": brief(records)})
        first = next((r["strip_width_factor"] for r in rungs if r["status"] == "REFUTED"), None)
        controls["K1"] = {"kind": "probe", "strips": rungs, "padding": pads, "first_refuted_strip_factor": first, "first_refuted_padding": next((r["padding_over_width"] for r in pads if r["status"] == "REFUTED"), None)}
        print("K1", first, [r["status"] for r in rungs], [r["status"] for r in pads], flush=True)

    if want("K2a"):
        leaves = json.loads((Path(args.main).parent / str(main_doc["workdir_name"]) / f"leaves-{low_cell[0]}-{low_cell[1]}.json").read_text())
        cell = rd.cell_box(side2, per_unit, *low_cell)
        last = int(main_doc["levels"])

        def gaps_without(skip: set[int]) -> int:
            by: dict[tuple[int, int], list[r1185_cover.Box]] = {}
            for k, (lv, idx, *box) in enumerate(leaves):
                if k not in skip:
                    by.setdefault((lv, idx), []).append(tuple(F(float.fromhex(v)) for v in box))  # type: ignore[arg-type]
            return len(r1185_cover.gaps(cell, by, side2, last))

        deepest = max(range(len(leaves)), key=lambda k: leaves[k][0])
        firsts = min(range(len(leaves)), key=lambda k: (leaves[k][0] != 0, leaves[k][1]))
        lasts = max(range(len(leaves)), key=lambda k: (leaves[k][0] == 0, leaves[k][1]))
        rows = {"none_removed": gaps_without(set()), "first_tangent_leaf": gaps_without({firsts}), "last_level0_leaf": gaps_without({lasts}), "deepest_leaf": gaps_without({deepest}), "middle_leaf": gaps_without({len(leaves) // 2}), "all_leaves": gaps_without(set(range(len(leaves))))}
        ok = rows["none_removed"] == 0 and all(v > 0 for k, v in rows.items() if k != "none_removed")
        controls["K2a"] = {"kind": "must-refuse", "cell": list(low_cell), "leaves": len(leaves), "gaps": rows, "pass": ok}
        print("K2a", ok, rows, flush=True)

    if want("K3a"):
        cells = [low_cell, (0, 0), (count2 - 1, count2 - 1), (seam_i, seam_i)]
        status, records, _ = run.decide(run.mu(factor=F(99, 100)), cells, levels=BROAD)
        controls["K3a"] = {"kind": "must-refuse", "status": status, "cells": brief(records), "pass": all(r["verdict"] == "REFUTED" for r in records)}
        print("K3a", status, [r["verdict"] for r in records], flush=True)

    if want("K3b"):
        f = (1 - F(1, 10**7)) / low_value
        mu = run.mu(factor=f)
        value = rc.capture(mu.rects, F(1), low_t, low_x, low_y)
        status, records, _ = run.decide(mu, [low_cell])
        controls["K3b"] = {"kind": "must-refuse, sharp", "factor": float(f), "one_minus_factor": float(1 - f), "square_after": float(value), "square_after_is_1_minus_1e-7": value == 1 - F(1, 10**7), "status": status, "cells": brief(records), "pass": status == "REFUTED"}
        print("K3b", status, float(1 - f), flush=True)

    if want("K3c"):
        base = rc.expand(field)  # one merged rectangle per image; find the row giving the low square the most
        best, best_gain = -1, F(0)
        for k, row in enumerate(field.rows):
            one = rc.expand(replace(field, rows=(row,)), run.total / sum((r[4] for r in field.rows), F(0)))
            gain = rc.capture(rc.slit(one, run.sigma, run.width).rects, F(1), low_t, low_x, low_y)
            if gain > best_gain:
                best, best_gain = k, gain
        del base
        rows = list(field.rows)
        x0, y0, x1, y1, mass = rows[best]
        rows[best] = (x0, y0, x1, y1, mass / 2)
        mutated = replace(field, rows=tuple(rows))
        mu = run.mu(field=mutated, kappa_from=field)
        prem = rc.mu_premises(mu, n, run.total, rc.slit_strips(field.side, run.sigma, run.width))
        value = rc.capture(mu.rects, F(1), low_t, low_x, low_y)
        status, records, _ = run.decide(mu, [low_cell], levels=BROAD)
        controls["K3c"] = {"kind": "must-refuse", "row": best, "row_gave": float(best_gain), "premise_total_is_wanted": prem["total_is_wanted"], "square_after": float(value), "status": status, "cells": brief(records), "pass": prem["total_is_wanted"] is False and status == "REFUTED"}
        print("K3c", status, best, float(best_gain), flush=True)

    if want("K3d"):
        patch_side = F(7, 2500)
        markers = [k for k, r in enumerate(field.rows) if r[2] - r[0] == patch_side and r[3] - r[1] == patch_side]
        fit = json.loads(Path(args.fit).read_text())
        # The fit lists its patches in the coordinates of the inner board (side shell.core); the
        # lifted field holds them moved by g = (T1 - core)/2. The first run of this control
        # compared without the move, matched no row and tried no fitted patch (kept as run in
        # controls-161.json and controls-188.json); this line was added after that.
        g = (field.side - F(fit["shell"]["core"])) / 2
        adds = {tuple(F(v) + g for v in a["rectangle"]) for a in fit["additions"]}
        patches = [k for k, r in enumerate(field.rows) if (r[0], r[1], r[2], r[3]) in adds]
        res: dict[str, object] = {"kind": "probe; premise must-refuse", "marker_rows": len(markers), "fitted_patch_rows": len(patches), "additions_in_fit": len(adds)}
        for label, pool in (("marker", markers), ("fitted_patch", patches)):
            tries = []
            for k in (pool[:1] + pool[len(pool) // 2 : len(pool) // 2 + 1] + pool[-1:]) if pool else []:
                x0, y0, x1, y1, mass = field.rows[k]
                mutated = replace(field, rows=tuple(r for q, r in enumerate(field.rows) if q != k))
                mu = run.mu(field=mutated, kappa_from=field)
                prem = rc.mu_premises(mu, n, run.total, rc.slit_strips(field.side, run.sigma, run.width))
                # the images of the row's centre under the slit map, folded into the quadrant
                one = rc.slit(rc.expand(replace(field, rows=(field.rows[k],))), run.sigma, run.width)
                cells = set()
                for r in one.rects:
                    cx, cy = (r[0] + r[2]) / 2, (r[1] + r[3]) / 2
                    if cx >= side2 / 2 and cy >= side2 / 2:
                        ci, cj = cell_of(side2, per_unit, cx, cy)
                        for di in (-2, -1, 0, 1, 2):
                            for dj in (-2, -1, 0, 1, 2):
                                if 0 <= ci + di < count2 and 0 <= cj + dj < count2:
                                    cells.add((ci + di, cj + dj))
                status, records, _ = run.decide(mu, sorted(cells), levels=PROBE)
                tries.append({"row": k, "rectangle": [rc.tok(v) for v in (x0, y0, x1, y1)], "mass": float(mass), "premise_total_is_wanted": prem["total_is_wanted"], "status": status, "cells_run": len(cells), "cells": [c for c in brief(records) if c["verdict"] != "DECIDED"]})
                print("K3d", label, k, status, flush=True)
            res[label] = tries
        res["pass"] = all(t["premise_total_is_wanted"] is False for label in ("marker", "fitted_patch") for t in res[label])  # type: ignore[union-attr]
        controls["K3d"] = res

    if want("K4"):
        target = math.isqrt(n - 1) + 1  # ceil(sqrt n) for a non-square n
        wide = (F(target) - field.side) / 2
        mu = run.mu(width=wide)
        values = [[rc.capture(mu.rects, F(1), F(0), F(i) + F(1, 2), F(j) + F(1, 2)) for j in range(target)] for i in range(target)]
        flat = [v for row in values for v in row]
        below = [(i, j) for i in range(target) for j in range(target) if values[i][j] < 1]
        worst = min(below, key=lambda ij: values[ij[0]][ij[1]]) if below else None
        res4: dict[str, object] = {"kind": "must-refuse", "side": target, "strip_width": rc.tok(wide), "grid_cells": target * target, "sum_is_total": sum(flat, F(0)) == run.total, "cells_below_1": len(below), "least_cell": float(min(flat)), "needed_below": target * target - n + 1}
        if worst is not None:
            wx, wy = F(worst[0]) + F(1, 2), F(worst[1]) + F(1, 2)
            status, records, _ = run.decide(mu, [cell_of(mu.side, per_unit, wx, wy)], levels=BROAD)
            res4.update({"decider_cell_of": [rc.tok(wx), rc.tok(wy)], "status": status, "cells": brief(records)})
            res4["pass"] = mu.side == target and res4["sum_is_total"] is True and len(below) >= target * target - n + 1 and status == "REFUTED"
        else:
            res4["pass"] = False
        controls["K4"] = res4
        print("K4", res4.get("status"), len(below), flush=True)

    if want("K5"):
        mu = rc.expand(field)  # the lifted field itself: no strips, no scaling
        prem = rc.mu_premises(mu, n, field.declared_total, [])
        c1 = rd.grid(mu.side, per_unit)[2]
        lo1, pitch1, _ = rd.grid(mu.side, per_unit)
        s1 = min(c1 - 1, max(0, math.floor((field.side - run.sigma - lo1) / pitch1)))
        cells = [(0, 0), (c1 - 1, c1 - 1), (c1 - 1, 0), (c1 - 1, s1), (s1, s1), (c1 // 2, c1 // 2), (c1 - 1, c1 // 2), (c1 - 2, c1 - 2)]
        status, records, decider = run.decide(mu, cells)
        controls["K5"] = {"kind": "probe", "premises_ok": prem["ok"], "total": prem["total_mass"], "status": status, "cells": brief(records), "lowest_exact_unit_squares": decider.lowest_squares(records, 6)[:6]}
        print("K5", status, [r["verdict"] for r in records], flush=True)

    if want("K6"):
        b = rc.tree_bin(0, 100)
        z = (b.node - b.a) / (1 + b.a * b.node)
        bad = rc.tree_bin(0, 100, core=1 - z)
        controls["K6"] = {"kind": "must-refuse", "premise_ok_core_1_minus_2z": rc.bin_premise(b)["ok"], "premise_ok_core_1_minus_z": rc.bin_premise(bad)["ok"], "pass": rc.bin_premise(b)["ok"] is True and rc.bin_premise(bad)["ok"] is False}

    out["cpu_seconds_branch_and_bound"] = round(run.cpu, 1)
    rc.dump(out, args.out)
    passes = {k: v.get("pass") for k, v in controls.items() if isinstance(v, dict) and "pass" in v}
    print(json.dumps(passes))
    return 0 if all(passes.values()) else 1


if __name__ == "__main__":
    raise SystemExit(main())
