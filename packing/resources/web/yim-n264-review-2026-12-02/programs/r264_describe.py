"""Describe a certificate: nothing here decides (lane r264; after the checker's freeze).

    python -I -B r264_describe.py CERT OUT.json

Counts read from the frozen reader and method A: how long the scalars are, how the
squares are turned, how the pair margins and wall clearances are spread by decade, the
contact graph at three thresholds, and the decimal prints of the side.
"""

from __future__ import annotations

import json
import math
import os
import sys
from collections import Counter
from fractions import Fraction as F

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import r264_decide
import r264_reader
import r264_sat


def decade(value: F) -> int:
    """The exponent ``e`` with ``10^e <= value < 10^(e+1)``, for a positive value."""
    return int(r264_decide.sci(value, 3).split("e")[1])


def ceiling(value: F, places: int) -> str:
    scaled = -((-value.numerator * 10**places) // value.denominator)
    text = str(scaled)
    return f"{text[:-places]}.{text[-places:]}"


def main(argv: list[str]) -> int:
    certificate = r264_reader.read_path(argv[1])
    side, rows = certificate.side, certificate.rows
    squares = [r264_sat.int_square(*row) for row in rows]
    n = len(rows)
    denominators = Counter()
    for x, y, t in rows:
        denominators[("centre", len(str(x.denominator)))] += 1
        denominators[("centre", len(str(y.denominator)))] += 1
        denominators[("tangent", len(str(t.denominator)))] += 1
    # tilt: the angle between the square's direction and the nearest axis, in degrees
    tilt_decades = Counter()
    largest_tilt = (0.0, 0)
    for index, (_, _, t) in enumerate(rows):
        cos = (1 - t * t) / (1 + t * t)
        sin = 2 * t / (1 + t * t)
        low = min(abs(cos), abs(sin))
        if low == 0:
            tilt_decades["axis-aligned"] += 1
            continue
        degrees = math.degrees(math.asin(float(low)))
        if degrees > largest_tilt[0]:
            largest_tilt = (degrees, index + 1)
        tilt_decades[f"1e{math.floor(math.log10(degrees))} degrees"] += 1
    margin_decades = Counter()
    graph = {8: [], 30: [], 50: []}
    degree = {k: Counter() for k in graph}
    for i in range(n):
        for j in range(i + 1, n):
            num, den, _ = r264_sat.pair_margin(squares[i], squares[j])
            margin = F(num, den)
            if margin == 0:
                margin_decades["0"] += 1
            elif margin < 0:
                margin_decades["negative"] += 1
            else:
                e = decade(margin)
                margin_decades[f"1e{e}" if e < -5 else "1e-5 or more"] += 1
            for k in graph:
                if margin <= F(1, 10**k):
                    graph[k].append([i + 1, j + 1])
                    degree[k][i + 1] += 1
                    degree[k][j + 1] += 1
    wall_decades = Counter()
    for square in squares:
        for value in r264_sat.wall_clearances(square, side):
            if value == 0:
                wall_decades["0"] += 1
            elif value < F(1, 10**5):
                wall_decades[f"1e{decade(value)}"] += 1
            else:
                wall_decades["1e-5 or more"] += 1

    def ordered(counter: Counter) -> dict[str, int]:
        def key(name: str) -> float:
            if name.startswith("1e-5 or"):
                return 1e9
            if name.startswith("1e"):
                return float(name.split()[0][2:])
            return -1e9

        return {name: counter[name] for name in sorted(counter, key=key)}

    receipt = {
        "program": "r264_describe.py",
        "python": sys.version.split()[0],
        "file_sha256": certificate.sha256,
        "squares": n,
        "side_prints": {
            "truncated_40": r264_decide.fixed(side, 40),
            "ceiling_12": ceiling(side, 12),
            "ceiling_14": ceiling(side, 14),
            "ceiling_16": ceiling(side, 16),
            "ceiling_12_less_side": r264_decide.sci(F(ceiling(side, 12)) - side, 8),
        },
        "denominator_digits": {
            f"{kind}, {digits} digits": count for (kind, digits), count in sorted(denominators.items())
        },
        "tilt_from_nearest_axis": ordered(tilt_decades),
        "largest_tilt_degrees": {"degrees": round(largest_tilt[0], 6), "square": largest_tilt[1]},
        "pair_margins_by_decade": ordered(margin_decades),
        "wall_clearances_by_decade": ordered(wall_decades),
        "contact_graph": {
            f"margin at most 1e-{k}": {
                "pairs": len(graph[k]),
                "squares_in_a_pair": len(degree[k]),
                "largest_degree": max(degree[k].values(), default=0),
            }
            for k in graph
        },
        "pairs_at_most_1e-8": graph[8],
    }
    with open(argv[2], "w", encoding="ascii") as handle:
        json.dump(receipt, handle, indent=1)
        handle.write("\n")
    for key in ("side_prints", "denominator_digits", "tilt_from_nearest_axis", "largest_tilt_degrees", "pair_margins_by_decade", "wall_clearances_by_decade", "contact_graph"):
        print(key, json.dumps(receipt[key]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
