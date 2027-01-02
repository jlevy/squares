"""Does the converted table mean what the author's table means?

    python3 -I r1550_selftest.py AUTHOR_random_tiles.py TABLE.dat TABLE.json [TILES]

Written for the stage 4 review of issue 1550. Two evaluators of the claim of one
tile are compared at the same random tiles:

* the author's, the functions `claim` and `claimed` of his tests/random_tiles.py,
  which read TABLE.dat. Only the definitions of that file are executed here: its text
  is cut before the line that starts the search ("weight = 8 *"), so the search it
  would run is not run. The file is read from the path given; it was read by the
  reviewer first.
* r1550_claim (the evaluator of the reviews of issues 1526 and 1537, unchanged but
  for its name), which reads TABLE.json as r1550_convert.py wrote it.

They were written by different authors from the same definition. If the converter
had exchanged the two lists of shift values, mistaken a piece for another or
misread a unit, the two would differ at tiles that meet a shifted row. The test also
compares r1550_claim's exact evaluation with its binary64 one at a few tiles.

It decides nothing about coverage.
"""

from __future__ import annotations

import math
import os
import random
import sys
from fractions import Fraction

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import r1550_claim as C  # noqa: E402


def author_functions(script: str, table: str) -> dict:
    with open(script) as fh:
        text = fh.read()
    cut = text.index("\nweight = 8 *")
    ns: dict = {"__name__": "author_random_tiles"}
    old = sys.argv
    sys.argv = [script, table]
    try:
        exec(compile(text[:cut], script, "exec"), ns)  # the definitions only
    finally:
        sys.argv = old
    return ns


def main(argv: list[str]) -> int:
    script, dat, js = argv[:3]
    tiles = int(argv[3]) if len(argv) > 3 else 300
    ns = author_functions(script, dat)
    tab = C.load(js)
    ft = C.to_float(tab)
    side = float(tab.side)
    rng = random.Random(1550)
    worst = 0.0
    least = math.inf
    shifted_hits = 0
    for i in range(tiles):
        t = rng.uniform(0.0, 1.0) if i % 3 else 10 ** rng.uniform(-5, 0)
        r = (1 + t) / 2 / math.sqrt(1 + t * t)
        x = rng.uniform(r, side / 2)
        y = rng.uniform(r, side / 2)
        a = float(ns["claim"](x, y, t))
        b = C.claim_float(ft, x, y, t)
        worst = max(worst, abs(a - b))
        least = min(least, b)
    # exact against binary64, at tiles with rational sine and cosine
    worst_exact = 0.0
    for _ in range(12):
        s = Fraction(rng.randrange(1, 400), 1000)  # tan(angle / 2), angle below 45 degrees
        t = 2 * s / (1 - s * s)
        tf = float(t)
        r = (1 + tf) / 2 / math.sqrt(1 + tf * tf)
        x = Fraction(rng.uniform(r + 1e-6, side / 2)).limit_denominator(1 << 20)
        y = Fraction(rng.uniform(r + 1e-6, side / 2)).limit_denominator(1 << 20)
        e, parts = C.claim_exact(tab, x, y, s, detail=True)
        shifted_hits += sum(1 for (_g, ri, _l, _w) in parts if not tab.rows[ri][6])
        worst_exact = max(worst_exact, abs(float(e) - C.claim_float(ft, float(x), float(y), tf)))
    # the total weight, by both
    m_author = float(8 * (ns["w"] * (ns["b"] - ns["a"])).sum())
    m_here = float(8 * sum(r[5] * (r[2] - r[1]) for r in tab.rows))
    ok = worst < 1e-9 and worst_exact < 1e-9 and abs(m_author - m_here) < 1e-9
    print(
        f"n={tab.n} side={side:.7f}: {tiles} tiles, greatest difference between the author's evaluator and r1550_claim "
        f"{worst:.3e}; least claim among them {least:.6f}; exact against binary64 at 12 tiles {worst_exact:.3e} "
        f"({shifted_hits} claimed pieces on rows with a shift); total weight {m_author:.9f} against {m_here:.9f}: "
        f"{'passed' if ok else 'FAILED'}"
    )
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
