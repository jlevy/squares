"""Audit the transverse B/C angle coverage and verify the sixteen-square witness."""
from argparse import ArgumentParser
from fractions import Fraction as F
from pathlib import Path
import json

from n18_center_expansion import position_box
from n18_end_joint import T
from n18_fourteen_witness import validate
from n18_free_angles import MAX_U
from n18_free_angles_audit import controls
from n18_interior_grid_cover import direction
from n18_reverse_cover import remaining, rows


def new_axis_gap(data, owner):
    both = {tile["name"]: tile for tile in data["squares"] if tile["name"] in ("B", "C")}
    b, c = both["B"], both["C"]
    u, v = F(b["tan_half"]), F(c["tan_half"])
    h, k = (u, v) if owner == "B" else (v, u)
    co, si = direction(h)
    rel_cos, rel_sin = direction((k-h)/(1+k*h))
    x, y = (F(c[t]) - F(b[t]) for t in ("x", "y"))
    return -si*x + co*y - (1 + abs(rel_cos) + abs(rel_sin))/2


def verify_subset(data, active, owner):
    squares = data["squares"][14:]
    if owner not in ("B", "C") or "".join(tile["name"] for tile in squares) != active or F(data["side"]) != T:
        return False
    for tile in squares:
        u = F(tile["tan_half"])
        if u >= 0 or (1-u)**2 > 2:
            return False
        if any(not lo <= F(tile[key]) <= hi for key, (lo, hi) in zip(("x", "y"), position_box()[tile["name"]])):
            return False
    return validate(data, tilt_count=len(active)) and new_axis_gap(data, owner) >= 0


def audit(root):
    for filename, expected in (("n18_bc_transverse_full.jsonl", 1), ("n18_bc_transverse_split.jsonl", 4)):
        path = root / filename
        entered = list(rows(path))
        assert len(entered) == expected and all(row["full_chord"] for row in entered)
        assert remaining([path], (4,), bc_transverse=True) == {"ABCD": []}
    print("18-square case: both the unsplit model and its four-way angle split exclude the whole case.")
    for group in ("ABC", "BCD"):
        row = json.loads((root / f"n18_bc_transverse_diag_{group}.json").read_text(encoding="utf-8"))
        controls(row)
        assert row["status"] == "INFEASIBLE" and row["full_chord"] and row["bc_transverse"]
        assert row["active_tilts"] == group and set(row["surviving_angle_bands"]) == set(group)
        assert tuple(map(F, row["angle_half_tan"])) == (0, MAX_U)
        for tile, count in row["surviving_angle_bands"].items():
            assert count > 0, tile
        print(f"{group}: 17-square case excluded.")
    witness = json.loads((root / "n18_bc_transverse_witness_BC.json").read_text(encoding="utf-8"))
    assert witness["active"] == "BC"
    assert verify_subset(witness["packing"], "BC", witness["axis_owner"])
    print("BC: 16 squares verified; B/C gap on the proposed axis =",
          float(new_axis_gap(witness["packing"], witness["axis_owner"])))


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O.")
    p = ArgumentParser(description=__doc__)
    p.add_argument("directory", type=Path, nargs="?", default=Path("."))
    audit(p.parse_args().directory)
