"""The 32 marks of the source's reduction, transcribed from its exposition (PROOF.md,
section 2) and from nothing else: six rows on the board of side B = 5.82445 centred at
the origin, abscissas 0.957 (j - (m - 1)/2) in a row of length m.

Written by the review lane after reading the source's prose and before opening any of
its programs. Standard library only.
"""

from __future__ import annotations

from fractions import Fraction

BOARD = Fraction(582445, 100000)
SPACING = Fraction(957, 1000)
ROWS: list[tuple[Fraction, int]] = [
    (Fraction(933, 1000), 5),
    (Fraction(1809, 1000), 6),
    (Fraction(2685, 1000), 5),
    (BOARD - Fraction(2685, 1000), 5),
    (BOARD - Fraction(1809, 1000), 6),
    (BOARD - Fraction(933, 1000), 5),
]


def marks() -> list[tuple[Fraction, Fraction]]:
    """Mark coordinates relative to the board's centre, labels 0 to 31 in the source's
    order: rows from the bottom, left to right."""
    out: list[tuple[Fraction, Fraction]] = []
    for height, length in ROWS:
        for j in range(length):
            out.append((SPACING * (j - Fraction(length - 1, 2)), height - BOARD / 2))
    return out


def reflections() -> list[list[int]]:
    """The four permutations of the labels induced by the identity, the two reflections
    and the half turn, each found by matching coordinates exactly."""
    pts = marks()
    index = {p: i for i, p in enumerate(pts)}
    out: list[list[int]] = []
    for sx, sy in ((1, 1), (-1, 1), (1, -1), (-1, -1)):
        out.append([index[(sx * x, sy * y)] for x, y in pts])
    return out
