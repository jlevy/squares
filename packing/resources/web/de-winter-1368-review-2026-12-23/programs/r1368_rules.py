"""Pose-level fuzz of four geometric rules of the search of issue 1368.

Written by review lane r30 from the notes (paper.tex equation (1); background/PROOF.md
sections 5 and 6; Bands.md section 1; FourViews.md "Filtering edges") AFTER the checker
freeze and before the headers implementing these rules (deepmark.h, sight.h, plus.cc) were
read for them.  It tests the mathematical statements at random poses with the chord of a
tile computed directly from the four side inequalities, in binary64 with a 1e-9 guard.
A failure is a counterexample to a displayed statement; passes are a test, not a proof.

  chord    the chord length on an axis-parallel line at distance d equals
           min(1/max(c,s), ((c+s)/2 - d)/(cs)), and is >= 1 when d <= (c+s)/2 - cs
  reach    PROOF.md s6: at a shift e <= min(T, (c-s)/2) towards the leftmost vertex the
           chord's left end is at distance min((c+s)/2, 1/(2c) + (s/c)e) from the centre
           abscissa (c >= s)
  bands    Bands.md (1): a tile whose vertical chord at offset 0 <= d <= 1/2 contains no
           integer level satisfies both displayed strict inequalities
  views    FourViews.md: two points of one closed unit square satisfy |u.z| <= 1 and
           |det(u, z)| <= 1 for its side direction u
  control  the bands statement with 1/2 replaced by 0.55 must fail

Usage: python3 -I r1368_rules.py OUT.json [SAMPLES]
"""

from __future__ import annotations

import json
import math
import random
import sys
from pathlib import Path

EPS = 1e-9


def chord(theta: float, d: float) -> tuple[float, float] | None:
    """Heights (relative to the centre) of the tile on the vertical line at offset d."""
    c, s = math.cos(theta), math.sin(theta)
    lo, hi = -math.inf, math.inf
    # |c*d + s*y| <= 1/2 and |-s*d + c*y| <= 1/2
    for a, b in ((s, c * d), (c, -s * d)):
        if abs(a) < 1e-15:
            if abs(b) > 0.5:
                return None
            continue
        y0, y1 = sorted(((-0.5 - b) / a, (0.5 - b) / a))
        lo, hi = max(lo, y0), min(hi, y1)
    return (lo, hi) if lo <= hi else None


def run(n: int, rng: random.Random, half: float) -> dict[str, int]:
    bad = {"chord": 0, "reach": 0, "bands": 0, "views": 0, "bands_inactive_cases": 0}
    for _ in range(n):
        theta = rng.choice([rng.uniform(0, math.pi / 2), rng.uniform(0, 0.05), rng.uniform(0.7, 0.87)])
        c, s = math.cos(theta), math.sin(theta)
        d = rng.uniform(0, (c + s) / 2)
        ch = chord(theta, d)
        if ch is not None and c * s > 1e-6:
            formula = min(1 / max(c, s), ((c + s) / 2 - d) / (c * s))
            bad["chord"] += abs((ch[1] - ch[0]) - formula) > 1e-7
            if d <= (c + s) / 2 - c * s:
                bad["chord"] += ch[1] - ch[0] < 1 - EPS
        # reach: horizontal line, tile with c >= s, leftmost vertex at height (c - s)/2
        th = rng.uniform(0, math.pi / 4)
        c2, s2 = math.cos(th), math.sin(th)
        e = rng.uniform(0, 0.5)
        shift = min(e, (c2 - s2) / 2)
        hz = chord(math.pi / 2 - th, shift)  # transpose: horizontal line at height shift
        if hz is not None:
            want = min((c2 + s2) / 2, 1 / (2 * c2) + (s2 / c2) * e)
            bad["reach"] += abs(-hz[0] - want) > 1e-7  # the left end, measured leftwards
        # bands
        y = rng.uniform(0.5, 5.5)
        d2 = rng.uniform(0, 0.5)
        ch2 = chord(theta, d2)
        if ch2 is not None and c * s > 1e-9:
            lo, hi = y + ch2[0], y + ch2[1]
            j = math.floor(lo)
            if lo > 0 and hi < 6 and lo > j + EPS and hi < j + 1 - EPS:
                bad["bands_inactive_cases"] += 1
                first = (half - c * (y - j)) / s
                second = (half - s * (j + 1 - y)) / c
                bad["bands"] += not (d2 > first - EPS and d2 > second - EPS)
        # views: two points of the closed unit square
        p = [(rng.uniform(-0.5, 0.5), rng.uniform(-0.5, 0.5)) for _ in range(2)]
        zx = (p[1][0] - p[0][0]) * c - (p[1][1] - p[0][1]) * s
        zy = (p[1][0] - p[0][0]) * s + (p[1][1] - p[0][1]) * c
        bad["views"] += abs(c * zx + s * zy) > 1 + EPS or abs(c * zy - s * zx) > 1 + EPS
    return bad


def main() -> None:
    n = int(sys.argv[2]) if len(sys.argv) > 2 else 400000
    rng = random.Random(1368)
    rule = run(n, rng, 0.5)
    ctrl = run(n // 4, rng, 0.55)
    record = {"samples": n, "failures": rule, "control_half_0_55": ctrl,
              "pass": all(v == 0 for k, v in rule.items() if k != "bands_inactive_cases")
              and rule["bands_inactive_cases"] > 1000 and ctrl["bands"] > 0}
    Path(sys.argv[1]).write_text(json.dumps(record, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(record))


if __name__ == "__main__":
    main()
