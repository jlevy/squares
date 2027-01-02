"""Run every checker on every altered table of r1550_mutate.py and tabulate what each said.

    python3 -I r1550_controls.py CONTROLS_DIR TABLE.dat TABLE.json VERIFY DRIVER COVER PYTHON OUT_DIR [THREADS]

The checkers, each run offline (unshare -n) with an empty environment:

  verify   the author's program, unchanged, on NAME.dat with the tree the control names.
           Exit 0 accepted; 1 cannot be read; 2 the mass; 3 starting boxes cannot be made;
           4 the tree does not fit the table; 5 a box failed.
  driver   r1550_driver at: the author's bound, no tree, on the starting boxes that hold the
           control's deficient tile, to depth 24 (coverage controls only). Exit 5 not
           certified; 0 certified; 1, 2, 3 as above.
  cover    r1550_cover on NAME.json: with --at the deficient tile for a coverage control
           (partial: the root boxes that hold the tile), whole otherwise until its first
           refusal. Exit 0 holds; 1 not proved; 2 refused when read or on the mass.
  mass     r1550_mass.py on NAME.dat: the two exact facts that need no search. Exit 0 the
           mass is below n times the threshold and the shape is sound; 1 not.

For each coverage control the driver and r1550_cover are also run at the same tile on the
unaltered table, where they must certify: without that, a refusal of the altered table
would say nothing.

A refusal is classed by what it decided:
  decided    the checker looked at the altered quantity and found the table wanting;
  no tree    the author's program stopped because his tree file does not fit the altered
             table: a refusal, but not a decision about the table;
  read       refused when read.
Writes OUT_DIR/NAME.CHECKER.log and OUT_DIR/summary.json, and prints one line per control.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
import time


def run(cmd: list[str], log: str, limit: int = 3000) -> tuple[int | str, str, float]:
    start = time.time()
    full = ["unshare", "-n", "env", "-i", "PATH=/usr/bin:/bin"] + cmd
    try:
        p = subprocess.run(full, capture_output=True, timeout=limit, check=False)
        code: int | str = p.returncode
        text = p.stdout.decode(errors="replace") + p.stderr.decode(errors="replace")
    except subprocess.TimeoutExpired as e:
        code = "timeout"
        text = (e.stdout or b"").decode(errors="replace")
    wall = time.time() - start
    with open(log, "w") as fh:
        fh.write("command: " + " ".join(os.path.basename(c) if "/" in c else c for c in cmd) + "\n" + text + f"exit: {code}\nwall seconds: {wall:.1f}\n")
    lines = [ln for ln in text.strip().splitlines() if ln.strip()]
    return code, (lines[-1] if lines else "")[:160], wall


def main() -> int:
    cdir, dat, js, verify, driver, cover, py, out = sys.argv[1:9]
    threads = sys.argv[9] if len(sys.argv) > 9 else "1"
    here = os.path.dirname(os.path.abspath(__file__))
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(cdir, "controls.json")) as fh:
        controls = json.load(fh)["controls"]
    summary = {}
    for name, rec in controls.items():
        row: dict = {"kind": rec["kind"], "why": rec["why"], "probe": rec["probe"]}
        cd = os.path.join(cdir, name + ".dat")
        tile = rec.get("deficient_tile")
        below = bool(tile and tile["below_threshold"])
        code, last, wall = run([verify, cd, rec["tree"], threads], os.path.join(out, name + ".verify.log"))
        row["verify"] = {"exit": code, "last": last, "wall": round(wall, 1)}
        if rec["kind"] != "tree":
            code, last, wall = run([py, "-I", os.path.join(here, "r1550_mass.py"), cd], os.path.join(out, name + ".mass.log"))
            row["mass"] = {"exit": code, "last": last, "wall": round(wall, 1)}
        if tile:
            code, last, wall = run([driver, "at", cd, "24", *tile["at"]], os.path.join(out, name + ".driver.log"))
            row["driver"] = {"exit": code, "last": last, "wall": round(wall, 1)}
            if rec["kind"] == "coverage" and not name.startswith(("side-raised", "threshold-raised")):
                code, last, wall = run([driver, "at", dat, "45", *tile["at"]], os.path.join(out, name + ".driver-unaltered.log"))
                row["driver_unaltered"] = {"exit": code, "last": last, "wall": round(wall, 1)}
        if rec.get("json"):
            cj = os.path.join(cdir, rec["json"])
            if tile:
                extra = ["--at", *tile["at"], "--max-fail", "1"]
            elif rec["kind"] in ("should be accepted", "strictness probe"):
                extra = ["--slab", "1"]
            else:
                extra = ["--first", "--max-fail", "1"]
            code, last, wall = run([cover, "cover", cj, *extra], os.path.join(out, name + ".cover.log"))
            row["cover"] = {"exit": code, "last": last, "wall": round(wall, 1), "partial": bool(tile) or "--slab" in extra}
            if tile and rec["kind"] == "coverage" and not name.startswith(("side-raised", "threshold-raised")):
                code, last, wall = run([cover, "cover", js, "--at", *tile["at"], "--max-fail", "1"], os.path.join(out, name + ".cover-unaltered.log"))
                row["cover_unaltered"] = {"exit": code, "last": last, "wall": round(wall, 1)}
        elif rec["kind"] != "tree":
            row["cover"] = {"exit": "not run", "last": "refused by this lane's reader before r1550_cover: " + rec.get("refused_by_this_lane_reader", ""), "wall": 0}
        row["deficient_tile_below_threshold"] = below
        summary[name] = row
        parts = [f"{k} {v['exit']}" for k, v in row.items() if isinstance(v, dict)]
        print(name, "|", rec["kind"], "|", " | ".join(parts), flush=True)
    with open(os.path.join(out, "summary.json"), "w") as fh:
        json.dump(summary, fh, indent=1)
        fh.write("\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
