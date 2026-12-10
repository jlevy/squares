"""Lane r1185: whether decided jobs cover every pose of a cell, exactly.

A leaf is (level, index, x0, x1, y0, y1): for bin `index` of level `level` of the tree of
r1185_common, the core capture was proved for every centre of the closed box. The poses
to cover in a cell are the pairs (t, centre) with t in [0, sqrt 2 - 1], centre in the
cell and in [side/2, side - rho(t)]^2. Because rho increases on [0, sqrt 2 - 1], the
centres a bin [a, b] must answer for lie in [side/2, side - rho(a)]^2, and a bin with
a > sqrt 2 - 1 answers for none.

The check walks the tree. For a bin and a region of centres still owed, it clips the
region to the bin's domain, removes the bin's own leaves, and hands what is left to the
bin's four children, which partition it. What is left at the last level is a gap.
Regions are finite unions of closed rational rectangles; all arithmetic is exact.
"""

from __future__ import annotations

from fractions import Fraction as F

import r1185_common as rc

Box = tuple[F, F, F, F]  # x0, x1, y0, y1


def clip(region: list[Box], lo: F, hi: F) -> list[Box]:
    """The part of the region inside [lo, hi]^2 (possibly degenerate boxes are kept)."""
    out: list[Box] = []
    for x0, x1, y0, y1 in region:
        a0, a1, b0, b1 = max(x0, lo), min(x1, hi), max(y0, lo), min(y1, hi)
        if a0 <= a1 and b0 <= b1:
            out.append((a0, a1, b0, b1))
    return out


def subtract(region: list[Box], box: Box) -> list[Box]:
    """Closed rectangles whose union contains region minus the closed box."""
    bx0, bx1, by0, by1 = box
    out: list[Box] = []
    for x0, x1, y0, y1 in region:
        if bx1 < x0 or bx0 > x1 or by1 < y0 or by0 > y1:
            out.append((x0, x1, y0, y1))
            continue
        if bx0 > x0:
            out.append((x0, bx0, y0, y1))
        if bx1 < x1:
            out.append((bx1, x1, y0, y1))
        mx0, mx1 = max(x0, bx0), min(x1, bx1)
        if mx0 < mx1 or x0 == x1:  # a middle column of no width lies in a side piece already
            if by0 > y0:
                out.append((mx0, mx1, y0, by0))
            if by1 < y1:
                out.append((mx0, mx1, by1, y1))
    return out


def gaps(
    cell: Box, leaves: dict[tuple[int, int], list[Box]], side: F, last_level: int
) -> list[tuple[int, int, list[Box]]]:
    """Every (level, index, region) left owed at the last level; empty when the cell is covered."""
    half = side / 2
    found: list[tuple[int, int, list[Box]]] = []

    def walk(level: int, index: int, region: list[Box]) -> None:
        b = rc.tree_bin(level, index)
        if not rc.below_fold(b.a):
            return
        owed = clip(region, half, side - rc.rho(b.a))
        for box in leaves.get((level, index), ()):
            if not owed:
                return
            owed = subtract(owed, box)
        if not owed:
            return
        if level == last_level:
            found.append((level, index, owed))
            return
        for k in range(4):
            walk(level + 1, 4 * index + k, owed)

    for index in range(rc.LEVEL0):
        walk(0, index, [cell])
    return found
