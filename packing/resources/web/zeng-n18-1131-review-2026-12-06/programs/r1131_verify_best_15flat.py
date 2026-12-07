"""Verify an exact-rational 15-flat + 3-tilted packing from counterexample-search.json."""

from __future__ import annotations

import json
import math
import sys
from fractions import Fraction
from itertools import combinations
from pathlib import Path

SEARCH_JSON = Path(
    "/Volumes/spud-ext3/squares-intake-2026-12-06/staging/review-1131/"
    "packing/resources/web/zeng-n18-1131-review-2026-12-06/out/counterexample-search.json"
)
OUT_PATH = Path(
    "/Volumes/spud-ext3/squares-intake-2026-12-06/staging/review-1131/"
    "packing/resources/web/zeng-n18-1131-review-2026-12-06/out/best-15flat-exact.json"
)


def direction(u: Fraction) -> tuple[Fraction, Fraction]:
    d = 1 + u * u
    return (1 - u * u) / d, (2 * u) / d


def exact_check(
    xs: list[Fraction], ys: list[Fraction], us: list[Fraction], side_l: Fraction
) -> tuple[bool, int, int]:
    """Exact rational SAT check of 18 unit squares inside [0, side_l]^2."""
    half = Fraction(1, 2)
    axes_list = []
    for x, y, u in zip(xs, ys, us, strict=True):
        c, s = direction(u)
        hw = (abs(c) + abs(s)) * half
        if not (hw <= x <= side_l - hw and hw <= y <= side_l - hw):
            return False, 0, 0
        axes_list.append(((c, s), (-s, c)))

    pairs_ok = 0
    for i, j in combinations(range(len(xs)), 2):
        dx = xs[j] - xs[i]
        dy = ys[j] - ys[i]
        a_i = axes_list[i]
        a_j = axes_list[j]
        separated = False
        for nx, ny in (*a_i, *a_j):
            proj = abs(dx * nx + dy * ny)
            ri = (
                abs(a_i[0][0] * nx + a_i[0][1] * ny) + abs(a_i[1][0] * nx + a_i[1][1] * ny)
            ) * half
            rj = (
                abs(a_j[0][0] * nx + a_j[0][1] * ny) + abs(a_j[1][0] * nx + a_j[1][1] * ny)
            ) * half
            if proj >= ri + rj:
                separated = True
                break
        if not separated:
            return False, 72, pairs_ok
        pairs_ok += 1
    return True, 72, pairs_ok


def main() -> None:
    data = json.loads(SEARCH_JSON.read_text(encoding="utf-8"))
    pose = data["best_pose"]
    l_float = float(pose["L"])
    xs_f = [float(v) for v in pose["x"]]
    ys_f = [float(v) for v in pose["y"]]
    th_deg = [float(v) for v in pose["theta_deg"]]
    th_red = [((a + 45.0) % 90.0) - 45.0 for a in th_deg]

    for scale_eps in (1e-5, 5e-5, 1e-4, 5e-4, 1e-3):
        scale = 1.0 + scale_eps
        l_rat = Fraction(math.ceil(l_float * scale * 100000), 100000)
        xs = [Fraction(round(x * scale * 100000), 100000) for x in xs_f]
        ys = [Fraction(round(y * scale * 100000), 100000) for y in ys_f]
        us = [
            Fraction(0)
            if i < 15
            else Fraction(round(math.tan(math.radians(th_red[i]) / 2.0) * 100000), 100000)
            for i in range(18)
        ]
        ok, walls, pairs = exact_check(xs, ys, us, l_rat)
        if ok:
            edge = Fraction(".99999")
            lines = [edge + i * (l_rat - 2 * edge) / 3 for i in range(4)]
            occupied = set()
            for k in range(15):
                for ix in range(4):
                    for iy in range(4):
                        if (
                            abs(xs[k] - lines[ix]) < Fraction(1, 2)
                            and abs(ys[k] - lines[iy]) < Fraction(1, 2)
                        ):
                            occupied.add((ix, iy))
            missing = sorted({(ix, iy) for ix in range(4) for iy in range(4)} - occupied)
            result = {
                "valid_exact_rational": True,
                "L_float_search": l_float,
                "L_exact_str": str(l_rat),
                "L_exact_float": float(l_rat),
                "walls_checked": walls,
                "pairs_checked": pairs,
                "flat_count": 15,
                "tilted_angles_deg_reduced": [round(th_red[i], 4) for i in range(15, 18)],
                "tilted_u_exact": [str(us[i]) for i in range(15, 18)],
                "tilted_centers_float": [
                    [round(float(xs[i]), 5), round(float(ys[i]), 5)] for i in range(15, 18)
                ],
                "unassigned_marks": missing,
            }
            OUT_PATH.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
            sys.stdout.write(json.dumps(result, indent=2) + "\n")
            return
    raise SystemExit("Failed to rationalize search packing.")


if __name__ == "__main__":
    main()
