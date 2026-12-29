"""Evaluate at n = 1590 every lower bound the record's general entries state, and walk the
border step from s(1590) = 40.

Written for the triage of jlevy/squares#1500 (bead think-9c2z). It reads no program of
the source and no file of the packet: its inputs are the formulas the register entries
state, transcribed below with their ids, and T-180's 34 certified lines, read as data
from the retained ``intervals.json.gz`` of the packet wand125-closed-form-2026-10-14.
Each value is printed rounded down to 12 places, from 60-digit decimal arithmetic or
exact fractions, with ``>`` where the entry states a strict bound.

The border step is G-007's ``s(m + 2 floor(s(m)) + 1) <= s(m) + 1`` used downward: for
``m`` in ``((K - 1)^2, K^2]``, ``s(m) < K`` would give ``floor(s(m)) = K - 1`` and so
``s(m) >= s(m + 2K - 1) - 1``; where ``s(m + 2K - 1) = K + 1`` that contradicts
``s(m) < K``, so ``s(m) = K``. The walk starts at ``s(1590) = 40`` and stops where the next
``m`` leaves its row.

Usage, from ``packing/``::

    .venv/bin/python -I PACKET/checks/neighbours.py INTERVALS_JSON_GZ
"""

import gzip
import json
import math
import sys
from decimal import ROUND_FLOOR, Decimal, localcontext
from fractions import Fraction
from pathlib import Path

N = 1590
PREC = 60
#: T-458's sigma, which T-462 uses too.
SIGMA = Fraction(2197817169088645079, 312500000000000000)


def dec(value: Fraction | int) -> Decimal:
    """``value`` as a decimal to the working precision."""
    v = Fraction(value)
    return Decimal(v.numerator) / Decimal(v.denominator)


def down(value: Decimal) -> str:
    """``value`` rounded down to 12 places."""
    return str(value.quantize(Decimal("1e-12"), rounding=ROUND_FLOOR))


def t180(n: int, path: Path) -> tuple[Decimal, int]:
    """Hosono's a(n): the largest of min(2a + sqrt(4a^2 + n + 4b - 4ak), k + d1) over the
    intervals whose root exceeds k + d0, and k where none does."""
    doc = json.loads(gzip.decompress(path.read_bytes()))
    if doc.get("schema") != "closed-form-intervals/v1" or len(doc["intervals"]) != 34:
        raise ValueError("not T-180's 34 intervals")
    k = math.isqrt(n)
    best, best_index = Decimal(k), 0
    for row in doc["intervals"]:
        d0, d1 = Fraction(row["d0"]), Fraction(row["d1"])
        a = Fraction(row["certified_line"]["alpha"])
        b = Fraction(row["certified_line"]["beta"])
        disc = 4 * a * a + n + 4 * b - 4 * a * k
        if disc < 0:
            continue
        root = dec(2 * a) + dec(disc).sqrt()
        if root > dec(k + d0):
            candidate = min(root, dec(k + d1))
            if candidate > best:
                best, best_index = candidate, int(row["index"])
    return best, best_index


def bounds(path: Path) -> list[tuple[str, str, Decimal, str]]:
    """Each entry's bound at N: its id and rungs, the relation, the value, and how."""
    k = math.isqrt(N)  # 39, with N = k^2 + 69
    big, d = 40, 40 * 40 - N  # N = 40^2 - 10
    m = N - k * k
    out: list[tuple[str, str, Decimal, str]] = []
    out.append(
        (
            "G-001 (T-083, V3/C3)",
            ">=",
            Decimal("0.5") + dec(Fraction(4 * (N - k) + 1, 4)).sqrt(),
            "1/2 + sqrt(n - floor(sqrt n) + 1/4)",
        )
    )
    value, index = t180(N, path)
    out.append(("G-002 (T-180, V3/C3)", ">=", value, f"a(n), active interval {index}"))
    out.append(
        (
            "T-584 (V0/C0)",
            ">=",
            min(Decimal(k + 1), dec(N + 5).sqrt(), 4 + dec((k - 4) ** 2 + m).sqrt()),
            f"min(k + 1, sqrt(n + 5), 4 + sqrt((k - 4)^2 + m)), k = {k}, m = {m}",
        )
    )
    if not 8 <= d <= 7 + (big - 14) // 6:
        raise ValueError("T-458's range does not reach d")
    out.append(
        (
            "T-458 (V3/C2)",
            ">",
            dec(big - (d - SIGMA) / (2 * (big - 14))),
            "k - (d - sigma)/(2(k - 14)), k = 40, d = 10 <= 7 + floor((k - 14)/6) = 11",
        )
    )
    a, r = Fraction("13.92"), 5
    if not 8 <= d <= 7 + math.floor((big - a) / r):
        raise ValueError("T-462's row does not reach d")
    out.append(
        (
            "T-462 (V3/C2), row k >= 32",
            ">",
            dec(big - (d - SIGMA) / (2 * (big - a))),
            "k - (d - sigma)/(2(k - 13.92)), d <= 7 + floor((k - 13.92)/5) = 12",
        )
    )
    # T-462's inequality: d <= sigma + 2(k - 13.864)x - x^2 gives s(k^2 - d) > k - x for
    # 0 < x <= 0.015(1.0103k - 25.44); the least such x solves the quadratic.
    c = Fraction("13.864")
    half = dec(big - c)
    x = half - (half * half - dec(d - SIGMA)).sqrt()
    reach = dec(Fraction("0.015") * (Fraction("1.0103") * big - Fraction("25.44")))
    if not 0 < x <= reach:
        raise ValueError("T-462's inequality does not reach d")
    out.append(
        (
            "T-462 (V3/C2), inequality",
            ">",
            Decimal(big) - x,
            f"k - x, least x = {down(x)} <= 0.015(1.0103k - 25.44) = {down(reach)}",
        )
    )
    j = d - 8
    for label, offset, cap, row in (
        ("T-543 (V3/C2), row k >= 30", Fraction("19.10"), 6 * j <= big - 20, "6j <= k - 20"),
        ("T-543 (V3/C2), row k >= 32", Fraction("18.69"), 5 * j <= big - 19, "5j <= k - 19"),
    ):
        if not cap:
            raise ValueError(f"{label} does not reach j = {j}")
        out.append(
            (
                label,
                ">",
                dec(big - Fraction(j, 2) / (big - offset)),
                f"k - j/(2(k - {dec(offset)})), k = 40, j = {j}, {row}",
            )
        )
    # T-395 at k = 39 gives s(39^2 + 39 - 5) = s(1555) > L + 1/(84L), L = 39.5, and
    # monotonicity (G-006) carries it to 1590.
    big_l = Fraction(79, 2)
    out.append(
        (
            "T-395 (V3/C3) and G-006",
            ">",
            dec(big_l + 1 / (84 * big_l)),
            "s(1555) > L + 1/(84L), L = 39.5, then monotonicity",
        )
    )
    return out


def walk() -> list[str]:
    """The border step downward from s(1590) = 40, as the docstring states it."""
    out, m, value = [], N, 40
    while True:
        big = value - 1
        below = m - (2 * big - 1)
        if not (big - 1) ** 2 < below <= big * big:
            out.append(
                f"  {below} = {m} - {2 * big - 1} is not in (({big} - 1)^2, {big}^2]: the walk"
                " stops"
            )
            return out
        out.append(
            f"  s({below}) = {big}: {below} = {big}^2 - {big * big - below},"
            f" from s({m}) = {value}"
        )
        m, value = below, big


def main(argv: list[str]) -> int:
    """Print the receipt for the intervals file ``argv[0]``."""
    if len(argv) != 1:
        sys.stderr.write(__doc__ or "")
        return 2
    with localcontext() as ctx:
        ctx.prec = PREC
        rows = bounds(Path(argv[0]))
    width = max(len(row[0]) for row in rows)
    out = [f"n = {N} = 40^2 - 10 = 39^2 + 69; lower bounds the record's entries state there:"]
    out.extend(f"  {i:<{width}}  s({N}) {rel} {down(v)}  ({how})" for i, rel, v, how in rows)
    best = max(rows, key=lambda row: row[2])
    out.append(f"largest: {best[0]}, s({N}) {best[1]} {down(best[2])}")
    out.append(f"G-007's border step downward from s({N}) = 40:")
    out.extend(walk())
    sys.stdout.write("\n".join(out) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
