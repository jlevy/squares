"""Lane r1113's decision of one packing: walls, route G by methods A and B, and route E.

``decide`` returns the facts the receipts and the controls read. Squares are numbered
from 1 in what it returns, in the file's order.
"""

from __future__ import annotations

from fractions import Fraction

import r1113_exhaustive
import r1113_geometry as geo
from r1113_reader import Square

WALLS = ("left", "bottom", "right", "top")


def decide(side: Fraction, squares: tuple[Square, ...] | list[Square], exhaustive: bool, workers: int = 2) -> dict:
    n = len(squares)
    clear = [geo.clearances(sq, side) for sq in squares]
    crossings = [(k + 1, WALLS[w]) for k, cl in enumerate(clear) for w in range(4) if cl[w] < 0]
    contacts = [(k + 1, WALLS[w]) for k, cl in enumerate(clear) for w in range(4) if cl[w] == 0]

    pairs = geo.candidate_pairs(squares)
    margins: dict[tuple[int, int], Fraction] = {}
    overlap_a, overlap_b, touching = [], [], []
    for i, j in pairs:
        m = geo.margin(squares[i], squares[j])
        margins[(i + 1, j + 1)] = m
        if m < 0:
            overlap_a.append((i + 1, j + 1))
        elif m == 0:
            touching.append((i + 1, j + 1))
        meets, _ = geo.hull_overlap(squares[i], squares[j])
        if meets:
            overlap_b.append((i + 1, j + 1))
    problems = []
    if overlap_a != overlap_b:
        problems.append("methods A and B disagree")

    route_e = None
    if exhaustive:
        raw = r1113_exhaustive.decide(squares, workers)
        e_touch = [(i + 1, j + 1) for i, j in raw["touching"]]
        e_over = [(i + 1, j + 1) for i, j in raw["overlapping"]]
        route_e = {
            "pairs": raw["pairs"],
            "apart": raw["apart"],
            "touching": len(e_touch),
            "overlapping": len(e_over),
            "overlapping_equals_route_g": e_over == overlap_a,
            "touching_equals_route_g": e_touch == touching,
            "position_denominator_bits": raw["position_denominator_bits"],
            "direction_denominator_bits": raw["direction_denominator_bits"],
            "direction_classes": raw["direction_classes"],
        }
        if e_over != overlap_a or e_touch != touching:
            problems.append("routes G and E disagree")
        if raw["pairs"] != n * (n - 1) // 2:
            problems.append("route E did not visit every pair")

    accepted = not crossings and not overlap_a and not overlap_b and not problems
    return {
        "n": n,
        "side": side,
        "accepted": accepted,
        "problems": problems,
        "clearances": clear,
        "crossings": crossings,
        "wall_contacts": contacts,
        "candidates": len(pairs),
        "margins": margins,
        "overlapping_a": overlap_a,
        "overlapping_b": overlap_b,
        "touching": touching,
        "route_e": route_e,
    }


def least_positive(margins: dict[tuple[int, int], Fraction]) -> tuple[tuple[int, int], Fraction] | None:
    positive = [(m, pair) for pair, m in margins.items() if m > 0]
    if not positive:
        return None
    m, pair = min(positive)
    return pair, m
