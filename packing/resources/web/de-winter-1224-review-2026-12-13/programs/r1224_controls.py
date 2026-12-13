"""Lane r1224, written after the checker freeze: the controls' inputs, and control K4.

Subcommands:
  scale FIELD --factor F --out OUT
      Every mass and the declared total multiplied by F (K1's exact refutation, K3).
  pad FIELD --pad P --out OUT
      The field moved by P into the board of side L + 2P, empty within P of its walls (K2).
  cell FIELD --x X --y Y [--per-unit 4] [--pad P]
      The r1185 cell "i,j" holding a centre, as r1185_decide.py's grid() lays the cells
      out: centres from L/2 to L - 1/2, ceil((L/2 - 1/2) per_unit) equal cells an axis.
  k4 FIELD --out OUT
      Three mutated copies of the field, read by this lane's reader: one row moved partly
      outside the board, one mass negated (the declared total moved with it), the
      declared total raised by 10^-30. Exit 0 when all three are refused.
  corner FIELD --out POSES.json
      The axis-parallel unit square in the corner of the board, t = 0 and centre
      (L - 1/2, L - 1/2), as a pose for r1224_sample.py exact (the search's float
      minima stop 10^-12 short of the walls).
  plan FIELD --exact E1.json [E2.json ...] --pad P --out PLAN.json
      For K1 and K2: the least exact unit-square capture inside the board among the given
      outputs of r1224_sample.py exact or search, its cell, the mass factor
      phi = 1 - 2 (c_min - 1) rounded down at 10^-15 (so phi c_min < 1), and the least
      capture among squares against a wall, moved for the board enlarged by P on every
      side (pushed against the new wall where it touched the old one). Writes the poses
      K1 and K2 evaluate next to PLAN.json.

Decides nothing about a bound by itself. Imports only the standard library and this
lane's modules. Disclosed in the packet README as written after the checker freeze.
"""

from __future__ import annotations

import argparse
import copy
import gzip
import json
import math
import sys
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import r1224_field as rf  # noqa: E402


def tok(v: Fraction) -> str:
    return str(v.numerator) if v.denominator == 1 else f"{v.numerator}/{v.denominator}"


def load_doc(path: str) -> dict:
    _, raw = rf.read_bytes(path)
    return json.loads(raw)


def write_doc(doc: dict, path: str) -> None:
    Path(path).write_bytes(gzip.compress(json.dumps(doc).encode(), mtime=0))


def cmd_scale(a: argparse.Namespace) -> int:
    doc = load_doc(a.field)
    f = Fraction(a.factor)
    for row in doc["rectangles"]:
        row["mass"] = tok(Fraction(row["mass"]) * f)
    doc["total_mass"] = tok(Fraction(doc["total_mass"]) * f)
    write_doc(doc, a.out)
    print(f"SCALE {Path(a.field).name} x {a.factor} -> {Path(a.out).name} total {doc['total_mass']}")
    return 0


def cmd_pad(a: argparse.Namespace) -> int:
    doc = load_doc(a.field)
    p = Fraction(a.pad)
    for row in doc["rectangles"]:
        row["rectangle"] = [tok(Fraction(v) + p) for v in row["rectangle"]]
    doc["L"] = tok(Fraction(doc["L"]) + 2 * p)
    write_doc(doc, a.out)
    print(f"PAD {Path(a.field).name} by {a.pad} -> {Path(a.out).name} side {doc['L']}")
    return 0


def cmd_cell(a: argparse.Namespace) -> int:
    field = rf.read_field(a.field)
    side = field.side + 2 * Fraction(a.pad)
    lo, hi = side / 2, side - Fraction(1, 2)
    count = max(1, math.ceil((hi - lo) * a.per_unit))
    pitch = (hi - lo) / count
    x, y = Fraction(a.x), Fraction(a.y)
    i = min(max(math.floor((x - lo) / pitch), 0), count - 1)
    j = min(max(math.floor((y - lo) / pitch), 0), count - 1)
    assert lo + i * pitch <= x <= lo + (i + 1) * pitch and lo + j * pitch <= y <= lo + (j + 1) * pitch
    print(f"{i},{j}")
    return 0


def _verdict(doc: dict) -> dict[str, object]:
    try:
        field = rf.parse_field(json.dumps(doc).encode())
    except rf.FieldError as exc:
        return {"refused": True, "by": "reader", "reason": str(exc)}
    prem = rf.premises(field)
    failed = [k for k in ("rows_outside_board", "rows_without_positive_area", "rows_without_positive_mass") if prem[k]]
    failed += [k for k in ("sum_equals_declared", "total_below_n") if not prem[k]]
    return {"refused": not prem["ok"], "by": "premises", "failed": failed}


def cmd_k4(a: argparse.Namespace) -> int:
    doc = load_doc(a.field)
    side = Fraction(doc["L"])
    out: dict[str, object] = {"program": "r1224_controls.py k4", "field": Path(a.field).name}
    outside = copy.deepcopy(doc)
    outside["rectangles"][0]["rectangle"][2] = tok(side + Fraction(1, 1000))
    neg = copy.deepcopy(doc)
    m = Fraction(neg["rectangles"][0]["mass"])
    neg["rectangles"][0]["mass"] = tok(-m)
    neg["total_mass"] = tok(Fraction(neg["total_mass"]) - 2 * m)
    total = copy.deepcopy(doc)
    total["total_mass"] = tok(Fraction(total["total_mass"]) + Fraction(1, 10**30))
    out["unmutated"] = _verdict(doc)
    out["row_outside_board"] = _verdict(outside)
    out["mass_negated"] = _verdict(neg)
    out["declared_total_plus_1e-30"] = _verdict(total)
    ok = (not out["unmutated"]["refused"]) and all(out[k]["refused"] for k in ("row_outside_board", "mass_negated", "declared_total_plus_1e-30"))
    out["holds"] = ok
    Path(a.out).write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
    print(f"K4 {Path(a.field).name}: holds={ok} " + " ".join(f"{k}={out[k]}" for k in ("row_outside_board", "mass_negated", "declared_total_plus_1e-30")))
    return 0 if ok else 1


def _rows(path: str) -> list[dict]:
    doc = json.loads(Path(path).read_text(encoding="utf-8"))
    return list(doc.get("results", doc.get("exact", [])))


def _cell(side: Fraction, x: Fraction, y: Fraction, per_unit: int = 4) -> tuple[int, int]:
    lo, hi = side / 2, side - Fraction(1, 2)
    count = max(1, math.ceil((hi - lo) * per_unit))
    pitch = (hi - lo) / count
    i = min(max(math.floor((x - lo) / pitch), 0), count - 1)
    j = min(max(math.floor((y - lo) / pitch), 0), count - 1)
    assert lo + i * pitch <= x <= lo + (i + 1) * pitch and lo + j * pitch <= y <= lo + (j + 1) * pitch
    return i, j


def cmd_plan(a: argparse.Namespace) -> int:
    import r1224_exact as rx

    field = rf.read_field(a.field)
    side, pad = field.side, Fraction(a.pad)
    rows = [r for path in a.exact for r in _rows(path) if r.get("inside_board") and Fraction(r["side"]) == 1]
    least = min(rows, key=lambda r: Fraction(r["capture"]))
    c_min = Fraction(least["capture"])
    eps = c_min - 1
    phi = Fraction(math.floor((1 - 2 * eps) * 10**15), 10**15)
    x, y, t = Fraction(least["x"]), Fraction(least["y"]), Fraction(least["t"])
    i, j = _cell(side, x, y)
    walls = []
    for r in rows:
        h = rx.half_extent(Fraction(r["t"]), Fraction(1))
        at_x, at_y = Fraction(r["x"]) == side - h, Fraction(r["y"]) == side - h
        if at_x or at_y:
            walls.append((Fraction(r["capture"]), r, at_x, at_y))
    walls.sort(key=lambda w: w[0])
    wc, wr, at_x, at_y = walls[0]
    wx = Fraction(wr["x"]) + pad + (pad if at_x else 0)
    wy = Fraction(wr["y"]) + pad + (pad if at_y else 0)
    wi, wj = _cell(side + 2 * pad, wx, wy)
    base = Path(a.out).with_suffix("")
    k1_pose = [{"label": "K1:" + least["label"], "x": least["x"], "y": least["y"], "t": least["t"], "side": "1"}]
    k2_pose = [{"label": "K2:" + wr["label"], "x": tok(wx), "y": tok(wy), "t": wr["t"], "side": "1"}]
    Path(f"{base}-k1-pose.json").write_text(json.dumps(k1_pose) + "\n", encoding="utf-8")
    Path(f"{base}-k2-pose.json").write_text(json.dumps(k2_pose) + "\n", encoding="utf-8")
    out = {
        "program": "r1224_controls.py plan",
        "field": Path(a.field).name,
        "rows_considered": len(rows),
        "least": {"label": least["label"], "capture": least["capture"], "capture_float": float(c_min), "x": least["x"], "y": least["y"],
                  "t": least["t"], "cell": f"{i},{j}"},
        "phi": tok(phi),
        "phi_times_c_min_below_1": phi * c_min < 1,
        "least_wall": {"label": wr["label"], "capture_float": float(wc), "at_x_wall": at_x, "at_y_wall": at_y,
                       "padded_pose": k2_pose[0], "padded_cell": f"{wi},{wj}"},
        "wall_rows": len(walls),
        "pad": a.pad,
    }
    Path(a.out).write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
    print(f"PLAN {Path(a.field).name}: least={float(c_min)!r} at {least['label']} cell {i},{j} phi={tok(phi)} "
          f"wall={float(wc)!r} at {wr['label']} padded cell {wi},{wj}")
    return 0


def cmd_corner(a: argparse.Namespace) -> int:
    field = rf.read_field(a.field)
    c = field.side - Fraction(1, 2)
    poses = [{"label": "corner:t=0", "x": tok(c), "y": tok(c), "t": "0", "side": "1"}]
    Path(a.out).write_text(json.dumps(poses) + "\n", encoding="utf-8")
    print(f"CORNER {Path(a.field).name}: centre {tok(c)}")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("scale")
    p.add_argument("field")
    p.add_argument("--factor", required=True)
    p.add_argument("--out", required=True)
    p = sub.add_parser("pad")
    p.add_argument("field")
    p.add_argument("--pad", required=True)
    p.add_argument("--out", required=True)
    p = sub.add_parser("cell")
    p.add_argument("field")
    p.add_argument("--x", required=True)
    p.add_argument("--y", required=True)
    p.add_argument("--per-unit", type=int, default=4)
    p.add_argument("--pad", default="0")
    p = sub.add_parser("k4")
    p.add_argument("field")
    p.add_argument("--out", required=True)
    p = sub.add_parser("plan")
    p.add_argument("field")
    p.add_argument("--exact", nargs="+", required=True)
    p.add_argument("--pad", default="1/1000")
    p.add_argument("--out", required=True)
    p = sub.add_parser("corner")
    p.add_argument("field")
    p.add_argument("--out", required=True)
    a = ap.parse_args()
    return {"scale": cmd_scale, "pad": cmd_pad, "cell": cmd_cell, "k4": cmd_k4, "plan": cmd_plan, "corner": cmd_corner}[a.cmd](a)


if __name__ == "__main__":
    raise SystemExit(main())
