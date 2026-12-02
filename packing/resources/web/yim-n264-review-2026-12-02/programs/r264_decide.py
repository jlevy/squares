"""One packing decided by both methods, every pair and every wall (lane r264).

``decide`` takes a side and rows as the reader gives them. Method A (r264_sat) and
method B (r264_clip) each decide every wall and every unordered pair, with no filter;
the decision requires them to agree everywhere. Facts of the packing are recorded
beside the verdict. Square numbers in the output count from 1, in file order.
"""

from __future__ import annotations

import hashlib
import multiprocessing
from fractions import Fraction

import r264_clip
import r264_sat

Row = tuple[Fraction, Fraction, Fraction]
WALLS = ("left", "right", "bottom", "top")
NEAR = Fraction(1, 1000)
THRESHOLDS = (6, 8, 10, 12, 14, 16, 20, 30)

_STATE: dict[str, list] = {}


def show(value: Fraction) -> str:
    """An exact rational as ``p/q``."""
    if value.denominator == 1:
        return str(value.numerator)
    return f"{value.numerator}/{value.denominator}"


def sci(value: Fraction, digits: int = 24) -> str:
    """A rational in scientific notation, truncated towards zero (display only)."""
    if value == 0:
        return "0"
    sign = "-" if value < 0 else ""
    num, den = abs(value.numerator), value.denominator
    exponent = len(str(num)) - len(str(den))
    if num < den * 10**exponent if exponent >= 0 else num * 10**-exponent < den:
        exponent -= 1
    shift = digits - 1 - exponent
    mantissa = num * 10**shift // den if shift >= 0 else num // (den * 10**-shift)
    text = str(mantissa)
    return f"{sign}{text[0]}.{text[1:]}e{exponent:+d}"


def fixed(value: Fraction, places: int = 40) -> str:
    """A rational to ``places`` decimals, truncated towards zero (display only)."""
    sign = "-" if value < 0 else ""
    scaled = abs(value.numerator) * 10**places // value.denominator
    text = str(scaled).rjust(places + 1, "0")
    return f"{sign}{text[:-places]}.{text[-places:]}"


def pair_a(a: Row, b: Row) -> tuple[Fraction, int]:
    """Method A on two rows: the pair's margin and the axis that attains it."""
    num, den, axis = r264_sat.pair_margin(r264_sat.int_square(*a), r264_sat.int_square(*b))
    return Fraction(num, den), axis


def pair_b(a: Row, b: Row) -> Fraction:
    """Method B on two rows: the area of the intersection."""
    return r264_clip.overlap_area(r264_clip.corners(*a), r264_clip.corners(*b))


def _pairs_worker(part: tuple[int, int]) -> dict:
    """Decide the pairs ``(i, j)`` with ``i % modulus == residue`` by both methods."""
    residue, modulus = part
    squares = _STATE["squares"]
    polygons = _STATE["polygons"]
    count = len(squares)
    signs: list[tuple[int, int, int, bool]] = []
    digests: list[bytes] = []
    near: list[tuple[int, int, Fraction, int]] = []
    overlaps_b: list[tuple[int, int, Fraction]] = []
    best_factor: tuple[int, int] | None = None
    binding = (0, 0)
    least: tuple[Fraction, int, int, int] | None = None
    for i in range(residue, count, modulus):
        for j in range(i + 1, count):
            numerators, den, factors = r264_sat.pair_numerators(squares[i], squares[j])
            axis = max(range(4), key=lambda k: numerators[k])
            num = numerators[axis]
            sign = (num > 0) - (num < 0)
            margin = Fraction(num, den)
            digests.append(hashlib.sha256(show(margin).encode()).digest())
            if margin < NEAR:
                near.append((i, j, margin, axis))
            if least is None or margin < least[0]:
                least = (margin, i, j, axis)
            factor: tuple[int, int] | None = None
            for fnum, fden in factors:
                if fden and (factor is None or fnum * factor[1] < factor[0] * fden):
                    factor = (fnum, fden)
            if factor is not None and (
                best_factor is None or factor[0] * best_factor[1] > best_factor[0] * factor[1]
            ):
                best_factor = factor
                binding = (i, j)
            common = r264_clip.overlap_area(polygons[i], polygons[j])
            if common > 0:
                overlaps_b.append((i, j, common))
            signs.append((i, j, sign, common > 0))
    return {
        "signs": signs,
        "digests": digests,
        "near": near,
        "overlaps_b": overlaps_b,
        "factor": best_factor,
        "binding": binding,
        "least": least,
    }


def decide(side: Fraction, rows: list[Row], workers: int = 2) -> dict:
    """Decide the packing of ``rows`` in ``[0, side]^2`` by both methods."""
    count = len(rows)
    squares = [r264_sat.int_square(*row) for row in rows]
    polygons = [r264_clip.corners(*row) for row in rows]
    problems: list[str] = []

    # walls
    outside_a: list[tuple[int, str]] = []
    outside_b: list[tuple[int, str]] = []
    clearances: list[tuple[Fraction, int, str]] = []
    wall_values_agree = True
    for index, (square, polygon) in enumerate(zip(squares, polygons, strict=True)):
        signs = r264_sat.wall_signs(square, side)
        values_a = r264_sat.wall_clearances(square, side)
        values_b = r264_clip.wall_clearances(polygon, side)
        if values_a != values_b:
            wall_values_agree = False
        for wall, sign, value_a, value_b in zip(WALLS, signs, values_a, values_b, strict=True):
            if (sign < 0) != (value_a < 0):
                wall_values_agree = False
            if sign < 0:
                outside_a.append((index + 1, wall))
            if value_b < 0:
                outside_b.append((index + 1, wall))
            clearances.append((value_a, index + 1, wall))
    if outside_a != outside_b:
        problems.append("the methods disagree on a wall")
    if not wall_values_agree:
        problems.append("the methods' wall clearances differ")
    if outside_a or outside_b:
        problems.append("H4: a square crosses a wall")

    # pairs
    _STATE["squares"] = squares
    _STATE["polygons"] = polygons
    workers = max(1, min(workers, 2))
    parts = [(residue, workers) for residue in range(workers)]
    if workers == 1 or count < 8:
        results = [_pairs_worker((0, 1))]
    else:
        with multiprocessing.get_context("fork").Pool(workers) as pool:
            results = pool.map(_pairs_worker, parts)
    signs = sorted(entry for result in results for entry in result["signs"])
    digests = sorted(digest for result in results for digest in result["digests"])
    near = sorted(entry for result in results for entry in result["near"])
    overlaps_b = sorted(entry for result in results for entry in result["overlaps_b"])
    expected_pairs = count * (count - 1) // 2
    if len(signs) != expected_pairs or len({(i, j) for i, j, _, _ in signs}) != expected_pairs:
        problems.append("not every pair was decided")
    overlaps_a = [(i, j) for i, j, sign, _ in signs if sign < 0]
    disagreements = [(i + 1, j + 1) for i, j, sign, flag in signs if (sign < 0) != flag]
    if disagreements:
        problems.append("the methods disagree on a pair")
    if overlaps_a or overlaps_b:
        problems.append("H5: a pair's interiors meet")
    touching = [(i + 1, j + 1) for i, j, sign, _ in signs if sign == 0]
    identical = [
        (i + 1, j + 1)
        for i, j, margin, _ in near
        if margin == -1 and sorted(polygons[i]) == sorted(polygons[j])
    ]
    if identical:
        problems.append("H6: two squares are the same set")

    near_by_margin = sorted(near, key=lambda entry: (entry[2], entry[0], entry[1]))
    leasts = sorted(result["least"] for result in results if result["least"] is not None)
    tightest = None if not leasts else (leasts[0][1], leasts[0][2], leasts[0][0], leasts[0][3])

    # contraction
    factor: Fraction | None = None
    binding = (0, 0)
    for result in results:
        if result["factor"] is None:
            continue
        value = Fraction(*result["factor"])
        if factor is None or value > factor:
            factor = value
            binding = result["binding"]
    contraction: dict[str, object] = {}
    extent_x, extent_y = r264_sat.extents(squares)
    if factor is not None:
        scaled_x, scaled_y = r264_sat.extents(squares, factor)
        scaled_side = max(scaled_x, scaled_y)
        contraction = {
            "lambda_star": show(factor),
            "one_minus_lambda_star": sci(1 - factor),
            "binding_pair": [binding[0] + 1, binding[1] + 1],
            "side_at_lambda_star": show(scaled_side),
            "side_at_lambda_star_decimal": fixed(scaled_side),
            "margin_side_less_contracted_side": sci(side - scaled_side),
            "margin_extent_less_contracted_side": sci(max(extent_x, extent_y) - scaled_side),
        }

    clearances.sort()
    least_by_wall = {}
    for wall in WALLS:
        value, index, _ = min(entry for entry in clearances if entry[2] == wall)
        least_by_wall[wall] = {"square": index, "clearance": show(value), "decimal": sci(value)}
    verdict = "ACCEPT" if not problems else "REFUSE"
    return {
        "verdict": verdict,
        "problems": problems,
        "squares": count,
        "tilts": {
            "t_zero": sum(1 for _, _, t in rows if t == 0),
            "t_plus_or_minus_one": sum(1 for _, _, t in rows if abs(t) == 1),
            "other": sum(1 for _, _, t in rows if t != 0 and abs(t) != 1),
        },
        "walls": {
            "inequalities": 4 * count,
            "outside_by_a": [[index, wall] for index, wall in outside_a],
            "outside_by_b": [[index, wall] for index, wall in outside_b],
            "clearances_equal_between_methods": wall_values_agree,
            "least": least_by_wall,
            "contacts": [[index, wall] for value, index, wall in clearances if value == 0],
            "smallest_positive": next(
                (
                    {"square": index, "wall": wall, "clearance": show(value), "decimal": sci(value)}
                    for value, index, wall in clearances
                    if value > 0
                ),
                None,
            ),
            "extent_x": show(extent_x),
            "extent_y": show(extent_y),
            "slack_side_less_larger_extent": sci(side - max(extent_x, extent_y)),
            "slack_is_zero": side == max(extent_x, extent_y),
        },
        "pairs": {
            "decided": len(signs),
            "overlapping_by_a": [[i + 1, j + 1] for i, j in overlaps_a],
            "overlapping_by_b": [[i + 1, j + 1, show(common)] for i, j, common in overlaps_b],
            "disagreements": [list(pair) for pair in disagreements],
            "touching": [list(pair) for pair in touching],
            "touching_count": len(touching),
            "identical": [list(pair) for pair in identical],
            "least_margin": None
            if tightest is None
            else {
                "pair": [tightest[0] + 1, tightest[1] + 1],
                "axis": r264_sat.AXES[tightest[3]],
                "margin": show(tightest[2]),
                "decimal": sci(tightest[2]),
            },
            "margins_at_most_1e_minus": {
                str(k): sum(1 for entry in near if entry[2] <= Fraction(1, 10**k))
                for k in THRESHOLDS
            },
            "positive_margins_at_most_1e_minus": {
                str(k): sum(1 for entry in near if 0 < entry[2] <= Fraction(1, 10**k))
                for k in THRESHOLDS
            },
            "margin_multiset_sha256": hashlib.sha256(b"".join(digests)).hexdigest(),
            "near": [
                [i + 1, j + 1, r264_sat.AXES[axis], sci(margin, 12)]
                for i, j, margin, axis in near_by_margin
                if margin <= Fraction(1, 10**6)
            ],
        },
        "contraction": contraction,
    }
