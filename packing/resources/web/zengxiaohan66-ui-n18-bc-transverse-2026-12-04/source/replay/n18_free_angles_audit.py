"""Recompute the floor screen and audit the signed-angle solver logs."""
from argparse import ArgumentParser
from fractions import Fraction as F
from pathlib import Path
import json

from n18_free_angles import ANCHORS, LARGE, MAX_U, OUTER, SMALL, footprint


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def controls(row):
    assert F(row["radius"]) == OUTER and not row["focus"]
    assert row["extra_flat_cuts"] and row["line_budgets"] and row["fixed_core_boxes"]
    assert not {"position_limits", "spatial_escape", "shell"} & row.keys()
    assert row["status"] in {"INFEASIBLE", "UNKNOWN", "OPTIMAL", "FEASIBLE"}


def covered(spans):
    result = []
    for lo, hi in sorted(spans):
        if result and lo <= result[-1][1]:
            result[-1] = (result[-1][0], max(result[-1][1], hi))
        else:
            result.append((lo, hi))
    return [list(map(str, span)) for span in result]


def audit(root, fresh=False, complete=False):
    singles = {f"{n}-{d}": [] for n in ANCHORS for d in ("low", "high")}
    name_sets = [root.glob("n18_free_?_low.json"), root.glob("n18_free_?_high.json"),
                 root.glob("n18_free_refine_*.json")]
    for files in name_sets:
        for path in files:
            row = load(path)
            controls(row)
            name, direction = row["name"].split("-")
            limits = {n: tuple(map(F, row["angle_limits"][n])) for n in ANCHORS}
            assert all(span == (SMALL, LARGE) for n, span in limits.items() if n != name)
            a, b = limits[name]
            lo, hi = (F(".21"), SMALL) if direction == "low" else (LARGE, F(".41"))
            assert lo <= a < b <= hi
            assert tuple(map(F, row["angle_half_tan"])) == (
                min(x for x, _ in limits.values()), max(y for _, y in limits.values()))
            if row["status"] == "INFEASIBLE":
                singles[row["name"]].append((a, b))
    for n in ANCHORS:
        file = root / f"n18_free_{n}_one_reverse.json"
        row = load(file)
        controls(row)
        assert row["status"] == "INFEASIBLE" and not row.get("angle_limits")
        assert tuple(map(F, row["angle_half_tan"])) == (0, MAX_U)
        assert row["groups"] == {t: ["negative" if t == n else "middle"] for t in ANCHORS}
        if fresh:
            assert row == load(root / f"fresh_{n}_one_reverse.json")
    print("One reversed, other three at their prior angles: all four excluded.")
    for name, spans in singles.items():
        union = covered(spans)
        print(name, union)
        if complete:
            assert union == ([['21/100', '6/25']] if name.endswith("-low") else [['17/50', '41/100']])
    saved = load(root / "n18_free_footprint.json")
    assert {n: [list(map(str, span)) for span in spans]
            for n, spans in footprint(F(".01")).items()} == saved
    print("Exact floor screen rebuilt and matched.")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O.")
    p = ArgumentParser(description=__doc__)
    p.add_argument("directory", type=Path, nargs="?", default=Path("."))
    p.add_argument("--check-fresh", action="store_true")
    p.add_argument("--require-complete", action="store_true")
    a = p.parse_args()
    audit(a.directory, a.check_fresh, a.require_complete)
