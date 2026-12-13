"""Lane r1228: run the r1185 clean-room checker on issue 1228's finite measures.

The r1185 programs (r1185_common.py, r1185_cover.py, r1185_bnb.c, r1185_decide.py) are
copied byte for byte from packing/resources/web/de-winter-n161-n188-1185-review-2026-12-10/
(verifier V-de-winter-1185-review-slit-bnb). This file adds the two things issue 1228's
measures need and nothing else; it was written before any program of the source was read.

  convert   Write a measure `n F total` + rows `x0 y0 x1 y1 m` as an r1185 field JSON
            on the frame [0, F]^2: the same rows, each mass spread by r1185 over the
            eight images of its rectangle under the frame's symmetries.

  crop-run  For a frame larger than the board (F > L): the expanded measure moved by
            -(F - L)/2 and clipped to the board [0, L]^2, then r1185's own Decider on
            that board, exactly as r1185_decide.main runs it. Mass outside the board is
            dropped, which only lowers the total; every tile inside the board sees the
            same density as before.

For F = L the r1185 driver runs unchanged; for F < L it runs with its own
`--pad (L - F)/2`, which centres the frame in the larger board.

    python3 -I r1228_r1185_adapt.py convert MEASURE.txt OUT.json
    python3 -I r1228_r1185_adapt.py crop-run FIELD.json --board L --workers 2 --workdir W --out OUT.json
"""

from __future__ import annotations

import argparse
import json
import resource
import sys
import time
from fractions import Fraction as F
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import r1185_common as rc  # noqa: E402
import r1185_decide as rd  # noqa: E402


def convert(src: Path, dest: Path) -> dict[str, object]:
    lines = [ln for ln in src.read_text(encoding="ascii").split("\n") if ln]
    n, frame, total = lines[0].split(" ")
    rects = []
    for ln in lines[1:]:
        x0, y0, x1, y1, m = ln.split(" ")
        rects.append({"rectangle": [x0, y0, x1, y1], "mass": m})
    doc = {"n": int(n), "L": frame, "total_mass": total, "rectangles": rects, "source": src.name}
    dest.write_text(json.dumps(doc) + "\n")
    return {"n": int(n), "frame": frame, "rows": len(rects)}


def crop(mu: rc.Mu, e: F) -> rc.Mu:
    """The measure on the board [e, side - e]^2, moved to [0, side - 2e]^2 and clipped to it."""
    if not 0 < 2 * e < mu.side:
        raise ValueError("the crop must be positive and smaller than the frame")
    side = mu.side - 2 * e
    out: list[rc.Rect] = []
    for x0, y0, x1, y1, d in mu.rects:
        a0, a1 = max(x0 - e, F(0)), min(x1 - e, side)
        b0, b1 = max(y0 - e, F(0)), min(y1 - e, side)
        if a0 < a1 and b0 < b1:
            out.append((a0, b0, a1, b1, d))
    return rc.Mu(side, tuple(out))


def crop_run(args: argparse.Namespace) -> int:
    started = time.time()
    field = rc.load_field(args.field)
    board = F(args.board)
    e = (field.side - board) / 2
    mu = crop(rc.expand(field), e)
    if mu.side != board:
        raise ValueError("the cropped board is not the requested side")
    fprem = rc.field_premises(field)
    mprem = rc.mu_premises(mu, field.n, None, [])
    doc: dict[str, object] = {
        "program": "r1228_r1185_adapt.py crop-run (r1185 Decider)",
        "field": {"path": Path(args.field).name, "sha256": field.raw_sha256},
        "n": field.n,
        "field_side": rc.tok(field.side),
        "board_side": rc.tok(mu.side),
        "crop_each_side": rc.tok(e),
        "frame_total": rc.tok(sum((r[4] for r in field.rows), F(0))),
        "board_total": rc.tok(rc.total_mass(mu)),
        "field_premises": fprem,
        "measure_premises": mprem,
        "tree": rc.tree_premises(),
        "levels": args.levels, "per_unit": args.per_unit, "maxboxes": args.maxboxes,
    }  # fmt: skip
    if fprem["ok"] is not True or mprem["ok"] is not True:
        doc["status"] = "PREMISES_FAIL"
        rc.dump(doc, args.out)
        print("PREMISES_FAIL", json.dumps({**fprem, **mprem})[:600])
        return 2
    workdir = Path(args.workdir)
    decider = rd.Decider(mu, workdir, per_unit=args.per_unit, levels=args.levels, maxboxes=args.maxboxes)
    doc["cells_per_axis"] = decider.count
    cells = rd.parse_cells(args.cells, decider.count)
    records = decider.decide(cells, args.workers, workdir / "journal.jsonl")
    summary = rd.summarize(records, args.levels)
    doc["requested"] = args.cells
    doc["summary"] = summary
    doc["lowest_exact_unit_squares"] = decider.lowest_squares(records, args.lowest)
    usage = resource.getrusage(resource.RUSAGE_CHILDREN), resource.getrusage(resource.RUSAGE_SELF)
    doc["cpu_seconds_this_invocation"] = round(sum(u.ru_utime + u.ru_stime for u in usage), 1)
    doc["wall_seconds_this_invocation"] = round(time.time() - started, 1)
    verdicts = summary["verdicts"]
    assert isinstance(verdicts, dict)
    if verdicts.get("REFUTED"):
        doc["status"] = "REFUTED"
    elif set(verdicts) == {"DECIDED"}:
        doc["status"] = "DECIDED" if args.cells == "all" else "DECIDED_ON_CELLS"
    else:
        doc["status"] = "NOT_DECIDED"
    doc["records"] = records
    rc.dump(doc, args.out)
    print(doc["status"], json.dumps(summary)[:900])
    return 0 if doc["status"] in ("DECIDED", "DECIDED_ON_CELLS") else 1


def main() -> int:
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("convert")
    c.add_argument("src")
    c.add_argument("dest")
    r = sub.add_parser("crop-run")
    r.add_argument("field")
    r.add_argument("--board", required=True)
    r.add_argument("--cells", default="all")
    r.add_argument("--per-unit", type=int, default=4)
    r.add_argument("--levels", type=int, default=6)
    r.add_argument("--maxboxes", type=int, default=400_000)
    r.add_argument("--workers", type=int, default=1)
    r.add_argument("--lowest", type=int, default=12)
    r.add_argument("--workdir", required=True)
    r.add_argument("--out", required=True)
    args = ap.parse_args()
    if args.cmd == "convert":
        print(json.dumps(convert(Path(args.src), Path(args.dest))))
        return 0
    return crop_run(args)


if __name__ == "__main__":
    raise SystemExit(main())
