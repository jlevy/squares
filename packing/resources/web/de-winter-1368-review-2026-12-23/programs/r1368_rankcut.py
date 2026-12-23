"""The forbidden interval of the width cut (RankCut.md), re-derived and fuzzed.

Clean-room: written by review lane r30 from RankCut.md and paper.tex ("Using the width
constraint") before any program of the source was opened.  Standard library, integers.

For 30 coordinate intervals and one chosen tile, `interval` returns the set of values t
of that tile's coordinate for which the note's bound
    clamp(t, a, b) - clamp(t, c, d) <= W
holds for all six groups (a, b, c, d the neighbouring sorted bounds of the other 29).

Checks on random instances:
  exact     the returned interval equals the set found by evaluating the six bounds at
            every integer t of a window (the note's "exactly the interval" claim);
  sound     for t in the interval and ANY actual coordinates of the other tiles inside
            their intervals, all six true group widths (by sorting) are at most W -- this
            is what makes the rectangle forbidden once the grouping result is granted;
  control   with the bound index shifted by one (entries r+2, r+3 instead of r+3, r+4)
            the soundness check must fail on some instance.

Usage: python3 -I r1368_rankcut.py OUT.json [INSTANCES]
"""

from __future__ import annotations

import json
import random
import sys
from pathlib import Path

W = 414213
BIG = 10**9


def clamp(t: int, u: int, v: int) -> int:
    return min(v, max(u, t))


def bounds(lo: list[int], hi: list[int], r: int, shift: int = 0) -> tuple[int, int, int, int]:
    """(a, b, c, d) for the group starting at r, from the other 29 sorted bounds."""
    c = lo[r - 1] if r > 0 else -BIG
    d = lo[r]
    a = hi[r + 3 - shift]
    b = hi[r + 4 - shift] if r + 4 - shift < len(hi) else BIG
    return a, b, c, d


def interval(los: list[int], his: list[int], i: int, shift: int = 0) -> tuple[int, int] | None:
    lo = sorted(v for k, v in enumerate(los) if k != i)
    hi = sorted(v for k, v in enumerate(his) if k != i)
    left, right = -BIG, BIG
    for r in range(0, 30, 5):
        a, b, c, d = bounds(lo, hi, r, shift)
        if a - d > W:
            return None
        if c < a - W:
            left = max(left, a - W)
        if b > d + W:
            right = min(right, d + W)
    return (left, right) if left <= right else None


def brute(los: list[int], his: list[int], i: int, t: int) -> bool:
    lo = sorted(v for k, v in enumerate(los) if k != i)
    hi = sorted(v for k, v in enumerate(his) if k != i)
    return all(
        clamp(t, a, b) - clamp(t, c, d) <= W
        for a, b, c, d in (bounds(lo, hi, r) for r in range(0, 30, 5))
    )


def instance(rng: random.Random) -> tuple[list[int], list[int]]:
    los, his = [], []
    spread = rng.choice([20000, 100000, 250000, 450000])
    for col in range(6):
        base = 500000 + 1000000 * col + rng.randint(-60000, 60000)
        for _ in range(5):
            centre = base + rng.randint(-spread // 2, spread // 2)
            half = rng.randint(0, rng.choice([1, 2000, 40000, 150000]))
            los.append(centre - half)
            his.append(centre + half)
    order = list(range(30))
    rng.shuffle(order)
    return [los[k] for k in order], [his[k] for k in order]


def run(instances: int, shift: int, rng: random.Random) -> dict[str, int]:
    exact_bad = sound_bad = nonempty = 0
    for _ in range(instances):
        los, his = instance(rng)
        i = rng.randrange(30)
        got = interval(los, his, i, shift)
        if shift == 0:
            for t in rng.sample(range(los[i] - 700000, his[i] + 700000), 60):
                inside = got is not None and got[0] <= t <= got[1]
                exact_bad += inside != brute(los, his, i, t)
        if got is None:
            continue
        nonempty += 1
        for _trial in range(20):
            t = rng.choice([got[0], got[1], rng.randint(max(got[0], 0), min(got[1], 6000000))])
            if not 0 <= t <= 6000000:
                continue
            actual = [rng.choice([los[k], his[k], rng.randint(los[k], his[k])]) for k in range(30)]
            actual[i] = t
            srt = sorted(actual)
            sound_bad += any(srt[r + 4] - srt[r] > W for r in range(0, 30, 5))
    return {"instances": instances, "nonempty_intervals": nonempty,
            "exactness_failures": exact_bad, "soundness_failures": sound_bad}


def main() -> None:
    n = int(sys.argv[2]) if len(sys.argv) > 2 else 20000
    rng = random.Random(1368)
    record = {"W": W, "rule": run(n, 0, rng), "control_shifted_index": run(n, 1, rng)}
    record["pass"] = (
        record["rule"]["exactness_failures"] == 0
        and record["rule"]["soundness_failures"] == 0
        and record["rule"]["nonempty_intervals"] > 100
        and record["control_shifted_index"]["soundness_failures"] > 0
    )
    Path(sys.argv[1]).write_text(json.dumps(record, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(record))


if __name__ == "__main__":
    main()
