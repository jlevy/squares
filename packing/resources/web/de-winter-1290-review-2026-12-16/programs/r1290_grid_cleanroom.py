"""Area-grid certificates of issue 1290, checked with the review of issue 1246's clean room.

A thin adapter, written after this review's checker freeze. It imports the first-party
modules of `packing/resources/web/de-winter-1246-review-2026-12-14/programs/` unchanged
(`r1246_exact`, `r1246_decide_core_v2`, and the grid loader and probe of
`r1246_run_cleanroom`), which were written blind to the author's programs, and points
them at a grid file of the `lower_bounds_dec16` folder, whose format is the same. A
`.json.gz` rectangle field (the `tiny` family) goes through that review's field loader.

For each grid it checks the exact premises (nonnegative D4-symmetric density, exact total
below the count), evaluates exact unit-square poses, and with `--decide` runs the
clean-room whole-board decision that every unit square in the board captures at least 1.

Usage: python -I r1290_grid_cleanroom.py R1246_PROGRAMS BUILD_DIR OUT_JSON [--decide] [--workers N]
           GRID_FILE:N:SIDE[:BOARD_SIDE] [...]

With BOARD_SIDE the density keeps its own frame of side SIDE, is zero outside it, and sits
concentric in a board of side BOARD_SIDE; this is the statement of the source's
"extra strip" rows, decided here over the whole enlarged board at once.
"""

from __future__ import annotations

import dataclasses
import json
import sys
import time
from fractions import Fraction
from pathlib import Path


def main() -> None:
    args = sys.argv[1:]
    sys.path.insert(0, args[0])
    build_dir = Path(args[1])
    out_path = Path(args[2])
    rest = args[3:]
    decide = "--decide" in rest
    workers = 2
    if "--workers" in rest:
        workers = int(rest[rest.index("--workers") + 1])
        del rest[rest.index("--workers") : rest.index("--workers") + 2]
    rest = [a for a in rest if a != "--decide"]

    from r1246_decide_core_v2 import decide_field_v2
    from r1246_exact import check_field_premises
    from r1246_run_cleanroom import load_grid_as_fieldspec, load_json_field_as_fieldspec, probe_field_exact

    results = []
    for item in rest:
        board_s = None
        if item.count(":") >= 3 and item.rsplit(":", 3)[1].isdigit():
            path_s, n_s, side_s, board_s = item.rsplit(":", 3)
        else:
            path_s, n_s, side_s = item.rsplit(":", 2)
        n, side = int(n_s), Fraction(side_s)
        loader = load_json_field_as_fieldspec if path_s.endswith(".json.gz") else load_grid_as_fieldspec
        spec, meta = loader(Path(path_s), n, side)
        if board_s is not None:
            # The same density, extended by zero, on a larger concentric board.
            board = Fraction(board_s)
            if board < spec.side:
                raise SystemExit("BOARD_SIDE is below the grid side")
            spec = dataclasses.replace(spec, side=board)
        prem = check_field_premises(spec)
        probe = probe_field_exact(prem["rects"], spec.side, seed=1290 + n, n_rand=60)
        entry = {
            "grid": Path(path_s).name,
            "n": n,
            "side": str(side),
            "board_side": str(spec.side),
            "loader": meta,
            "premises_ok": prem["ok"],
            "premise_errors": prem.get("errors"),
            "n_minus_total": str(prem.get("n_minus_total")),
            "exact_pose_probe": probe,
        }
        if decide and meta["ok"] and prem["ok"]:
            t0 = time.perf_counter()
            dec = decide_field_v2(spec, workers=workers, build_dir=build_dir)
            entry["cleanroom_decision"] = dec
            entry["decision_wall_s"] = round(time.perf_counter() - t0, 1)
        results.append(entry)
        out_path.write_text(json.dumps({"results": results}, indent=1, default=str) + "\n", encoding="utf-8")
        sys.stdout.write(f"{entry['grid']}: premises={prem['ok']} probe_below_one={probe['below_one']} "
                         f"decision={entry.get('cleanroom_decision', {}).get('status')}\n")
        sys.stdout.flush()


if __name__ == "__main__":
    main()
