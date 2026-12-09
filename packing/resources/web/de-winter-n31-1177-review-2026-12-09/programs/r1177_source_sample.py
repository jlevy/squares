"""Lane r1177: a falsification sample of the source's per-interval bounds (after the freeze).

Each row [axis, k, j, line] of the source's result list says that its integer kernel
proved, for every centre of the job's box, that an octagon inside every unit square of
the angle interval captures at least `least` / 2^48 >= 1, `least` being the last number
of the line. A unit square of the interval contains that octagon, so its exact capture
at any centre of the box is at least `least` / 2^48. This program evaluates exact
unit-square captures (r1177_common.capture, polygon clipping in rationals) at three
centres of the box for a stratified sample of rows and reports any that falls below the
row's bound or below 1. One such value would show the source's kernel unsound.

    python3 r1177_source_sample.py CERT.json.gz RESULTS.json --eta 481/4000000 \
        --total 30999999999/1000000000 --per-axis 60 --out OUT.json
"""

from __future__ import annotations

import argparse
import json
import random
import sys
from fractions import Fraction as F
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import r1177_common as rc  # noqa: E402

UNIT = 2**48


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("cert")
    ap.add_argument("results")
    ap.add_argument("--eta", required=True)
    ap.add_argument("--total", required=True)
    ap.add_argument("--per-axis", type=int, default=60)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    cert = rc.load(args.cert)
    field = rc.scaled_masses(cert, F(args.total) / cert.total_mass)
    rects = rc.expand(field)
    side, eta = cert.side, F(args.eta)
    rows = json.loads(Path(args.results).read_text())
    rng = random.Random(1177)
    chosen: list[list[object]] = []
    for axis in (0, 1):
        mine = sorted((r for r in rows if r[0] == axis), key=lambda r: F(83 * (2 * r[2] - 1), 400 * r[1]))
        step = max(1, len(mine) // args.per_axis)
        picked = {id(r): r for r in mine[::step]}
        picked.update({id(r): r for r in mine if r[1] >= 279936})  # the deepest levels, all of them
        picked.update({id(r): r for r in mine[:3]})
        chosen.extend(picked.values())
    out_rows: list[dict[str, object]] = []
    worst = None
    failures = 0
    for axis, k, j, line in chosen:
        assert isinstance(axis, int) and isinstance(k, int) and isinstance(j, int)
        least = F(int(str(line).split()[5]), UNIT)
        a = max(F(0), F(83 * (2 * j - 1), 400 * k))
        b = F(83 * (2 * j + 1), 400 * k)
        if not rc.below_fold(a):
            continue
        rho_hi = rc.rho(b) if rc.below_fold(b) else rc.RHO_CAP
        top = side + eta - rc.rho(a)  # the largest centre coordinate of a square at tangent a
        along = side / 2 + (top - side / 2) * F(rng.randrange(0, 10**6), 10**6)
        inner = max(side / 2, side - rho_hi)
        poses = [(top, top), (top, along), (inner, along)]
        values: list[float] = []
        for across, other in poses:
            cx, cy = (across, other) if axis == 0 else (other, across)
            assert rc.inside_board(F(1), a, cx, cy, -eta, side + eta)
            value = rc.capture(rects, F(1), a, cx, cy)
            values.append(float(value))
            if value < least or value < 1:
                failures += 1
            if worst is None or value - least < worst[0]:
                worst = (value - least, axis, k, j, float(value), float(least))
        out_rows.append({"axis": axis, "k": k, "j": j, "source_least_bound": float(least), "exact_unit_square_captures": values})
    doc = {
        "program": "r1177_source_sample.py",
        "rows_in_the_list": len(rows),
        "rows_sampled": len(out_rows),
        "poses": 3 * len(out_rows),
        "captures_below_the_source_bound_or_below_one": failures,
        "least_excess_over_the_source_bound": None if worst is None else {"excess": float(worst[0]), "axis": worst[1], "k": worst[2], "j": worst[3], "exact_capture": worst[4], "source_least_bound": worst[5]},
        "rows": out_rows,
    }
    rc.dump(doc, args.out)
    sys.stdout.write(json.dumps({k: v for k, v in doc.items() if k != "rows"}) + "\n")
    return 0 if failures == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
