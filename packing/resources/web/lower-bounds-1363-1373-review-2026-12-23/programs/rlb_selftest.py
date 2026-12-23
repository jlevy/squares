"""Synthetic self-tests K0 of the clean-room programs of review lane lane-rlb.

Reads nothing of either source. ``python3 -I rlb_selftest.py R1287_HITTING ENGINE OUT``.
"""

from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path
from typing import Any


def load(name: str) -> Any:
    path = Path(__file__).resolve().parent / f"{name}.py"
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise SystemExit(f"cannot load {name}")
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def main() -> int:
    cover = load("rlb_cover")
    run = load("rlb_run")
    r1287 = cover.load_r1287(Path(sys.argv[1]))
    engine = sys.argv[2]
    work = Path(sys.argv[3]).parent / "selftest-work"
    grid = sorted(
        ((2 * i - 3) * 350_000, (2 * j - 3) * 350_000) for i in range(4) for j in range(4)
    )
    full = cover.check(grid, 2_800_000, "full", r1287, 20_000)
    holed = cover.check([m for m in grid if m != (350_000, 350_000)], 2_800_000, "full", r1287, 20_000)
    quartic_bad = cover.positive_on_unit_interval([1, -3, 2])  # roots 1/2 and 1
    quartic_good = cover.positive_on_unit_interval([1, -3, 3])  # no real root
    by_yx = sorted(grid, key=lambda p: (p[1], p[0]))
    orbits = run.classes_of(by_yx, 2)
    orbits.pop("reps")
    synthetic = run.cmd_synthetic(
        type("A", (), {"engine": engine, "nodes": 300, "class_seconds": 60.0, "work": str(work)})()
    )
    tests = {
        "K0a_cover_accepts_4x4_grid_at_spacing_0.7": full["verdict"] == "accepted",
        "K0b_cover_refuses_the_grid_with_one_mark_removed": holed["verdict"] == "refused"
        and holed["probe"]["exact_misses"] > 0,
        "K0c_sturm_rejects_a_quadratic_with_roots_in_the_interval": quartic_bad is False,
        "K0d_sturm_accepts_a_positive_quadratic": quartic_good is True,
        "K0e_orbits_enumeration_equals_burnside_full_D4": orbits["classes_by_enumeration"]
        == int(orbits["classes_by_burnside"])
        and len(orbits["symmetries"]) == 8,
        "K0f_engine_leaves_a_5x5_grid_open": synthetic["K3d_5x5_grid_in_side_5.00001"]["pass"],
        "K0g_engine_excludes_two_marks_0.1_apart": synthetic["K4a_two_marks_0.1_apart_in_side_1.2"]["pass"],
    }
    out = {
        "all_pass": all(tests.values()),
        "tests": tests,
        "cover_full": full,
        "cover_holed": holed,
        "orbits": orbits,
        "synthetic": synthetic,
    }
    Path(sys.argv[3]).write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
    print(json.dumps({"all_pass": out["all_pass"], "tests": tests}, indent=1))
    return 0 if out["all_pass"] else 1


if __name__ == "__main__":
    sys.exit(main())
