"""Check the 0.20 center boxes with independent signed square rotations."""
from argparse import ArgumentParser
from fractions import Fraction as F
from itertools import product
from pathlib import Path
import json

from n18_center_expansion import OUTER, position_box
from n18_end_joint import ANCHORS, bands, check, core_boxes, forced_rectangles
from n18_fifteen_census import signed_interval
from n18_fourteen_positions import TARGET
from n18_interior_grid_cover import THIRD_EDGES


MAX_U = THIRD_EDGES[-1]
SMALL, LARGE = F(".24"), F(".34")
GROUPS = {
    "negative": ((F(0), MAX_U, -1),),
    "flatward": ((F(0), SMALL, 1),),
    "middle": ((SMALL, LARGE, 1),),
    "steeper": ((LARGE, MAX_U, 1),),
}


def choices(step, selected=GROUPS):
    return tuple((band, sign) for group in selected for a, b, sign in GROUPS[group]
                 for band in bands(a, b, step))


def footprint(step):
    marks = sorted(set(product(range(4), repeat=2)) - set(TARGET))
    fixed = tuple(forced_rectangles({"squares": [{"name": str(p), "mark": p} for p in marks]}).items())
    angle_bands = sorted(signed_interval(pose) for pose in choices(step))
    summary = {}
    for tile, window in position_box().items():
        merged = []
        for a, b in angle_bands:
            if core_boxes(window, fixed, (a, b)):
                if merged and a == merged[-1][1]:
                    merged[-1] = (merged[-1][0], b)
                else:
                    merged.append((a, b))
        summary[tile] = merged
    return summary


def main():
    if not __debug__:
        raise SystemExit("Run without -O.")
    p = ArgumentParser(description=__doc__)
    p.add_argument("--footprint", action="store_true")
    p.add_argument("--case", nargs=2, action="append", metavar=("TILE", "GROUP"))
    p.add_argument("--positive-step", nargs=2, metavar=("TILE", "LOW_OR_HIGH"))
    p.add_argument("--tile-window", nargs=2, type=F, metavar=("LOW", "HIGH"))
    p.add_argument("--output", type=Path, required=True)
    p.add_argument("--step", type=F, default=F(".025"))
    p.add_argument("--seconds", type=int, default=95)
    p.add_argument("--search-workers", type=int, default=4)
    args = p.parse_args()
    assert (1 + MAX_U)**2 > 2
    if not 0 < args.step <= F(".04"):
        p.error("Use an angle step between 0 and 0.04.")
    if args.footprint:
        result = {n: [list(map(str, span)) for span in spans] for n, spans in footprint(args.step).items()}
    elif args.positive_step:
        tile, direction = args.positive_step
        window = {"low": (F(".21"), SMALL), "high": (LARGE, F(".41"))}
        if tile not in ANCHORS or direction not in window:
            p.error("Use tile A, B, C or D and direction low or high.")
        a, b = args.tile_window or window[direction]
        lo, hi = window[direction]
        if not lo <= a < b <= hi:
            p.error("Keep the tile window inside the selected positive range.")
        limits = {name: (SMALL, LARGE) for name in ANCHORS}
        limits[tile] = a, b
        job = (f"{tile}-{direction}", OUTER, min(lo for lo, _ in limits.values()),
               max(hi for _, hi in limits.values()), args.step, 65536, args.seconds, ())
        result = check(job, search_workers=args.search_workers, use_chain=True, use_directed=True,
                       angle_limits=limits, use_line_budgets=True, extra_flat_cuts=True, use_fixed_core=True)
    else:
        groups = {n: tuple(GROUPS) for n in ANCHORS}
        for tile, group in args.case or []:
            if tile not in ANCHORS or group not in GROUPS:
                p.error("Use tile A, B, C or D, and group " + ", ".join(GROUPS))
            groups[tile] = (group,)
        domains = {n: choices(args.step, g) for n, g in groups.items()}
        assert all((1 + lo)**2 < 2 for domain in domains.values() for (lo, _), _ in domain)
        job = "signed", OUTER, F(0), MAX_U, args.step, 65536, args.seconds, ()
        result = check(job, search_workers=args.search_workers, use_line_budgets=True, extra_flat_cuts=True,
                       use_fixed_core=True, signed_domains=domains)
        result["groups"] = groups
    args.output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print({k: v for k, v in result.items() if k not in {"flat_centers", "remaining_outer_witness"}})


if __name__ == "__main__":
    main()
