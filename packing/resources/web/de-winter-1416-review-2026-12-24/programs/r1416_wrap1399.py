"""Run the 1399 lane's clean-room program r1399_measure.py on a FINITE file of any side.

That program's loader asks for exactly 12 line rows, which is right for sides 24 and 25
and wrong for side 22, whose file has 22 // 2 = 11. This wrapper loads the program from
its file unchanged, replaces the one function `read_finite` with a copy that asks for
K // 2 line rows, and hands the command line on. Everything that computes (the measure,
the exact upright scan, the sampler, the exact rechecks) is the 1399 lane's code.

Written after the freeze of this lane's table program, when the loader refused side 22.

Usage: r1416_wrap1399.py R1399_MEASURE.py MODE FILE ...    (modes as in that program)
"""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path


def main(argv: list[str]) -> int:
    spec = importlib.util.spec_from_file_location("r1399_measure", argv[1])
    if spec is None or spec.loader is None:
        raise ValueError(argv[1])
    module = importlib.util.module_from_spec(spec)
    sys.modules["r1399_measure"] = module
    spec.loader.exec_module(module)

    def read_finite(path: Path) -> object:
        lines = path.read_text(encoding="ascii").split("\n")
        head = lines[0].split()
        if head[0] != "FINITE" or head[2:] != ["12", str(module.SCALE)]:
            raise ValueError("header")
        side = int(head[1])
        half = 6 * side
        rows = [[int(t) for t in line.split()] for line in lines[1:] if line.strip()]
        if len(rows) != half + side // 2 or any(len(r) != half for r in rows):
            raise ValueError("shape")
        if any(v < 0 for r in rows for v in r):
            raise ValueError("negative density")
        n = 12 * side

        def fold(i: int) -> int:
            return i if i < half else n - 1 - i

        area = [[rows[fold(x)][fold(y)] for y in range(n)] for x in range(n)]
        vline = {}
        for index in range(1, side):
            source = rows[half + min(index, side - index) - 1]
            vline[index] = [source[fold(y)] for y in range(n)]
        return module.Measure(side, area, vline)

    module.read_finite = read_finite
    return int(module.main([argv[1], *argv[2:]]))


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
