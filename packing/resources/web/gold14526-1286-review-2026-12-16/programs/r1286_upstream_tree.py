"""Upstream's reference kernel on upstream's angular trees at a new side (issue 1286).

Written AFTER the checker freeze and after reading, in full, every upstream file it
executes: `upstream/coverage.cpp`, `upstream/geometry.py`, `upstream/finite.py` and
`extension.py` of `SquarePacking-LowerBounds.zip` (JoostdeWinter/square-packing at
284c9ff0, SHA-256 33bee8cb...). It was written because the proxy refused the links to the
issue's own archive, so the author's driver could not be read or replayed. It is this
lane's reconstruction of the two reference runs the issue describes, not the author's
program, and it shares upstream's kernel, field loader and tree generator.

What it runs. For each of the 84 root bins it writes upstream's field grid and angular
tree for the concentric board of the given side, exactly as `replay.directions` does
(depths 5 to 8 until the kernel returns PASS), and runs `coverage.cpp`.

Root 0 is different. With `--drop-zero-leaf` the tree of root 0 is written at depth 8
and its one depth-8 leaf with a = 0, the bin t in [0, 1/(2 * 200 * 3^8)], is unlinked
from its parent, whose child list (a = 0, a = 1) becomes (a = 1) alone. The kernel then
proves nothing about poses whose only route was that leaf; they all have
t <= 1/2624400 < 1/2500000 and belong to `r1286_axis.py`'s band. Without the flag, root 0
is run as upstream would run it, which is the control: it is expected not to pass.

`--tight` applies the one-line change the issue states, `ocap = W(E) * AQ * (G / 2)` to
`W(E) * AQ * (G / 2 - 2)`, to a copy of the kernel. `ocap` is the only place the size of
the common polygon enters an exact comparison (`enclosed` and `within`); the constant
`side = G / 2 - 3` only steers floating-point proposals that `within` then checks. The
polygon becomes |u| + eps |v| <= 1/2 - 2/G and its transpose, which lies in every square
of half-width 1/2 - 2/G whose angle is within eps of the bin's direction. The centre
boxes are unchanged: they are those of unit squares.

`--mass-factor` scales every mass, and `--cap-reduction` replaces the 2 of the tight cap
by another number of lattice units, each for a negative control.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from fractions import Fraction
from pathlib import Path
from typing import Any

OLD = "ocap = W(E) * AQ * (G / 2);"
NEW = "ocap = W(E) * AQ * (G / 2 - {});"
B8 = 200 * 3**8


def drop_zero_leaf(path: Path) -> dict[str, Any]:
    lines = path.read_text().split("\n")
    count = int(lines[0])
    rows = [line.split() for line in lines[1 : 1 + count]]
    leaf = [
        k for k, row in enumerate(rows)
        if int(row[1]) == 0 and int(row[2]) == B8 * B8 and int(row[11]) == 0
    ]
    if len(leaf) != 1:
        raise SystemExit(f"expected one depth-8 leaf at a = 0, found {len(leaf)}")
    parent = [
        k for k, row in enumerate(rows)
        if int(row[10]) == leaf[0] and int(row[11]) == 2 and int(row[1]) == 0
        and int(row[2]) == (B8 // 3) ** 2
    ]
    if len(parent) != 1:
        raise SystemExit("parent of the zero leaf not found")
    sibling = rows[leaf[0] + 1]
    b = B8
    if (int(sibling[0]), int(sibling[1]), int(sibling[2])) != (b * b - 1, 2 * b, b * b + 1):
        raise SystemExit("the remaining child is not the bin a = 1 at depth 8")
    rows[parent[0]][10] = str(leaf[0] + 1)
    rows[parent[0]][11] = "1"
    path.write_text("\n".join([lines[0], *(" ".join(row) for row in rows)]) + "\n")
    return {
        "leaf_row": leaf[0],
        "parent_row": parent[0],
        "leaf_t_interval": ["0", f"1/{2 * B8}"],
        "inside_axis_band": Fraction(1, 2 * B8) < Fraction(1, 2500000),
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--upstream", type=Path, required=True)
    ap.add_argument("--work", type=Path, required=True)
    ap.add_argument("--side", required=True)
    ap.add_argument("--tight", action="store_true")
    ap.add_argument("--drop-zero-leaf", action="store_true")
    ap.add_argument("--cap-reduction", type=int, default=2)
    ap.add_argument("--sanitize", action="store_true")
    ap.add_argument("--mass-factor", default="1")
    ap.add_argument("--roots", default="0-83")
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--out", type=Path, required=True)
    args = ap.parse_args()

    sys.dont_write_bytecode = True
    sys.path.insert(0, str(args.upstream))
    sys.path.insert(0, str(args.upstream / "upstream"))
    import extension  # noqa: PLC0415
    import geometry  # noqa: PLC0415

    t0 = time.monotonic()
    side = Fraction(args.side)
    factor = Fraction(args.mass_factor)
    frame, old, total, rows = extension.measure(38)
    assert old < side and 0 < total < 38
    rows = [(box, mass * factor) for box, mass in rows]
    box = extension.domain(frame, old, side, "full")

    args.work.mkdir(parents=True, exist_ok=True)
    source = (args.upstream / "upstream" / "coverage.cpp").read_text()
    upstream_digest = hashlib.sha256(source.encode()).hexdigest()
    if args.tight:
        if source.count(OLD) != 1:
            raise SystemExit("the cap line was not found exactly once")
        source = source.replace(OLD, NEW.format(args.cap_reduction))
    kernel_src = args.work / "kernel.cpp"
    kernel_src.write_text(source)
    binary = args.work / "kernel"
    flags = ["-fsanitize=undefined", "-fno-sanitize-recover=all"] if args.sanitize else []
    subprocess.run(["g++", "-std=c++17", "-O3", *flags, str(kernel_src), "-o", str(binary)], check=True)
    grid = args.work / "grid"
    geometry.write_grid(grid, rows)

    lo, hi = (int(v) for v in args.roots.split("-"))
    dropped: dict[str, Any] = {}

    def job(j: int) -> dict[str, Any]:
        path = args.work / f"tree_{j}"
        first = 8 if (j == 0 and args.drop_zero_leaf) else 5
        last: dict[str, Any] = {}
        for depth in range(first, 9):
            geometry.angle_tree(j, depth, box, path)
            if j == 0 and args.drop_zero_leaf:
                dropped.update(drop_zero_leaf(path))
            run = subprocess.run(
                [str(binary), str(grid), str(path), "30000000"],
                capture_output=True, text=True, check=False,
            )
            out = run.stdout.split()
            last = {
                "root": j, "depth": depth, "returncode": run.returncode,
                "stdout": run.stdout.strip(), "stderr": run.stderr.strip()[-300:],
            }
            if run.returncode == 0 and len(out) == 7 and out[0] == "PASS":
                nodes, leaves, _clips, _level, least, splits = (int(v) for v in out[1:])
                ok = nodes >= leaves > 0 and least >= geometry.M
                return last | {"pass": ok, "nodes": nodes, "leaves": leaves, "least": least, "splits": splits}
            if run.returncode != 1 or not out or out[0] != "UNDECIDED":
                break
        return last | {"pass": False}

    with ThreadPoolExecutor(args.workers) as pool:
        results = list(pool.map(job, range(lo, hi + 1)))
    passed = [res for res in results if res["pass"]]
    out = {
        "side": str(side),
        "tight": args.tight,
        "cap_reduction": args.cap_reduction if args.tight else 0,
        "sanitize": args.sanitize,
        "mass_factor": str(factor),
        "drop_zero_leaf": args.drop_zero_leaf,
        "dropped": dropped,
        "upstream_coverage_cpp_sha256": upstream_digest,
        "kernel_sha256": hashlib.sha256(source.encode()).hexdigest(),
        "field_rows_kept": len(rows),
        "total_mass": str(total * factor),
        "roots": [lo, hi],
        "roots_passed": len(passed),
        "all_pass": len(passed) == len(results),
        "nodes": sum(res["nodes"] for res in passed),
        "leaves": sum(res["leaves"] for res in passed),
        "least": min((res["least"] for res in passed), default=None),
        "threshold": geometry.M,
        "failed": [res for res in results if not res["pass"]],
        "per_root": [
            [res["root"], res["depth"], res.get("nodes"), res.get("leaves"), res.get("least")]
            for res in results
        ],
        "wall_seconds": round(time.monotonic() - t0, 1),
    }
    args.out.write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps({k: v for k, v in out.items() if k != "per_root"}, indent=1))


if __name__ == "__main__":
    main()
