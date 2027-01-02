"""Does a table of issue 1550 still certify a larger side? A search for a tile that says no.

    python3 -I r1550_nextside.py TABLE.dat SCAN.json [TABLE.dat SCAN.json ...]

For each table the side is raised by 1/1024 and by 4/1024 with every row where it was
(the board grows; the rows keep their distance from the walls, and the strip that
opens in the middle carries no weight), as r1550_mutate.py does for its controls
side-raised-1 and side-raised-4. The mass is unchanged, so the mass inequality still
holds; the question is coverage. The search (binary64: the low tiles of the unaltered
table, 6,000 random tiles weighted towards the middle, 24 descents) looks for a tile
whose claim is below the table's threshold, and the least it finds is evaluated
exactly. One such tile shows that the table is not a certificate for that side. If
none is found the line says so: that is not evidence that the table certifies it.
"""

from __future__ import annotations

import copy
import json
import os
import sys
from fractions import Fraction

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import r1550_claim as rc  # noqa: E402
from r1550_mass import read  # noqa: E402
from r1550_mutate import grid_tile, low_tiles, mass_of, slope, tab_of, tile_record  # noqa: E402


def main(argv: list[str]) -> int:
    for dpath, spath in zip(argv[0::2], argv[1::2]):
        orig = read(dpath)
        with open(spath) as fh:
            scan = json.load(fh)
        n = orig["n"]
        rng = np.random.default_rng(1550 * 2000 + n)
        base = tab_of(orig)
        seeds = []
        for _v, x, y, t in scan["descents"][:40]:
            gx, gy, gs = grid_tile(base.side, x, y, t)
            seeds.append((float(gx), float(gy), float(slope(gs))))
        for mult, add in ((2, 2), (1, 4)):
            t2 = copy.deepcopy(orig)
            t2["u"] = orig["u"] * mult
            t2["side"] = orig["side"] * mult + add
            t2["heights"] = [h * mult for h in orig["heights"]]
            t2["ends"] = [e * mult for e in orig["ends"]] + [t2["side"] // 2]
            tb = tab_of(t2)
            assert mass_of(t2) == mass_of(orig)
            found = low_tiles(tb, seeds, 6000, rng, near_middle=True)
            best = None
            for _v, fx, fy, ft in found[:8]:
                gx, gy, gs = grid_tile(tb.side, fx, fy, ft)
                val = rc.claim_exact(tb, gx, gy, gs)
                if best is None or val < best[0]:
                    best = (val, gx, gy, gs)
            rec = tile_record(tb, best[1], best[2], best[3])
            raised = Fraction(t2["side"], t2["u"]) - Fraction(orig["side"], orig["u"])
            print(
                f"n={n} side {orig['side']}/{orig['u']} raised by {raised} to {t2['side']}/{t2['u']}: least exact claim found "
                f"{rec['claim_float']:.9f} at ({float(best[1]):.6f}, {float(best[2]):.6f}, slope {rec['at'][2]}); threshold "
                f"{float(tb.theta):.9f}; threshold minus claim {rec['threshold_minus_claim']:.3e}: "
                f"{'NOT a certificate for this side' if rec['below_threshold'] else 'no tile below the threshold found'}",
                flush=True,
            )
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
