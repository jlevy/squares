"""Every computed fact that CHAINS.md and ALIGNMENT.md of issue 1512 use, recomputed.

Written from the two proof texts, before contacts.py, strip_check.py, rectangles.py and
rectangle/corners.py of the source were opened. The side-27 table is read by the loader
of the 1424 packet (r1424_spot.py, unchanged); the C9 table is read here from its text.
All arithmetic is in integers and fractions.

Part A, the side-27 table:
  the mass M; for each internal line the largest mass B_i(m) of up to m unit intervals
  with disjoint interiors (CHAINS.md, section 3), by the recurrence stated there and,
  for m <= 3 on every line, by a search over every mesh start that does not use it;
  H = min_i B_i(27); the six columns of the table for 720 to 729 tiles;
  the mass deficit of the measure restricted to (0, a) x (0, b) for 2 <= a <= b <= 27
  (ALIGNMENT.md, section 2); the sizes whose deficit is at most d, for d = 1 to 9, and
  the largest a * b - d among them (section 4).

Part B, asa.jp's C9 table (COVER 18 12 2^20):
  the block masses A, V; the row identity; D(a, b) for a, b <= 18 by the formula of
  ALIGNMENT.md and by adding up the pattern of a square of side 62 cell by cell over the
  corner, for every 2 <= a <= b <= 30; the three comparisons of section 2.

Part C, the line cover of ALIGNMENT.md, section 3: its totals and the three numerical
inequalities, exactly.

Usage: r1512_facts.py SPOT_DIR SIDE27.txt COVER_C9.txt OUT.json
"""

from __future__ import annotations

import hashlib
import json
import sys
from fractions import Fraction
from pathlib import Path
from typing import Protocol, cast

SCALE = 2**32
EXCEPTIONS = {(2, 2), (2, 3), (2, 4), (3, 3)}


class Table(Protocol):
    side: int
    mesh: int
    n: int
    sha256: str

    def cell(self, i: int, j: int) -> int: ...
    def line(self, index: int, piece: int) -> int: ...
    def total(self) -> Fraction: ...


def load_side27(spot_dir: Path, path: Path) -> Table:
    sys.path.insert(0, str(spot_dir))
    import r1424_spot  # noqa: PLC0415  # pyright: ignore[reportMissingImports]

    return cast("Table", r1424_spot.Measure(path))


def capacities(row: list[int], width: int, most: int) -> list[int]:
    """B(m) for m = 0..most: the recurrence of CHAINS.md, section 3."""
    size = len(row)
    prefix = [0]
    for value in row:
        prefix.append(prefix[-1] + value)
    previous = [0] * (size + 1)
    out = [0]
    for _ in range(most):
        current = [0] * (size + 1)
        for j in range(width, size + 1):
            current[j] = max(
                current[j - 1], previous[j - width] + prefix[j] - prefix[j - width]
            )
        out.append(current[size])
        previous = current
    return out


def capacities_by_search(row: list[int], width: int) -> list[int]:
    """B(1), B(2), B(3) over every choice of mesh starts, without the recurrence."""
    size = len(row)
    prefix = [0]
    for value in row:
        prefix.append(prefix[-1] + value)
    window = [prefix[s + width] - prefix[s] for s in range(size - width + 1)]
    best_from = [0] * (len(window) + width + 1)
    for s in range(len(window) - 1, -1, -1):
        best_from[s] = max(best_from[s + 1], window[s])
    one = best_from[0]
    two = max((window[s] + best_from[s + width] for s in range(len(window))), default=0)
    pair_from = [0] * (len(window) + width + 1)
    for s in range(len(window) - 1, -1, -1):
        pair_from[s] = max(pair_from[s + 1], window[s] + best_from[s + width])
    three = max((window[s] + pair_from[s + width] for s in range(len(window))), default=0)
    return [one, max(one, two), max(one, two, three)]


def part_a(m: Table) -> dict[str, object]:
    k, q, n = m.side, m.mesh, m.n
    mass = m.total()
    unit_line = q * SCALE  # D of CHAINS.md
    unit_area = q * q * SCALE  # U of ALIGNMENT.md
    rows = {i: [m.line(i, t) for t in range(n)] for i in range(1, k)}
    caps = {i: capacities(rows[i], q, k) for i in rows}
    search_agrees = all(capacities_by_search(rows[i], q) == caps[i][1:4] for i in rows)
    line_totals = {i: sum(rows[i]) for i in rows}
    full_is_total = all(caps[i][k] == line_totals[i] for i in rows)
    ceiling = min(caps[i][k] for i in rows)
    breakpoints = sorted({b for i in rows for b in caps[i] if b <= ceiling})

    def need(i: int, x: int) -> int:
        if i in (0, k) or x <= 0:
            return 0
        return next(c for c, b in enumerate(caps[i]) if b >= x)

    def graph_size(x: int) -> int:
        return sum(max(need(j, x), need(j + 1, x)) for j in range(k))

    def up(z: Fraction) -> int:
        return -((-z.numerator) // z.denominator)

    table: list[dict[str, int]] = []
    for tiles in range(k * k - 9, k * k + 1):
        d = tiles - (mass.numerator // mass.denominator)
        delta = unit_line * (tiles - mass)
        general = k * d - d * d // 4
        one_axis = graph_size(up(delta / 2))
        total = min(
            graph_size(x) + graph_size(max(0, up(delta - x)))
            for x in breakpoints
            if delta - x <= ceiling
        )
        both = delta > ceiling
        grid = max(0, total - tiles, d - 1 if both and d >= 2 else 0)
        table.append(
            {
                "tiles": tiles,
                "d": d,
                "chain_bound": general,
                "one_graph": one_axis,
                "sum_of_graph_sizes": total,
                "upright_at_least": max(general, one_axis),
                "grid_at_least": grid,
                "both_directions_forced": int(both),
            }
        )

    # Restriction to (0, a) x (0, b): cells, the lines x = 1..a-1 and y = 1..b-1.
    cell_block = [
        [
            sum(m.cell(q * i + u, q * j + v) for u in range(q) for v in range(q))
            for j in range(k)
        ]
        for i in range(k)
    ]
    # left[i][j]: the line x = i over the unit interval j of heights (0 for i = 0)
    left = [[0] * k] + [
        [sum(rows[i][q * j : q * j + q]) for j in range(k)] for i in range(1, k)
    ]
    deficits: dict[tuple[int, int], Fraction] = {}
    for a in range(2, k + 1):
        for b in range(a, k + 1):
            area = sum(cell_block[i][j] for i in range(a) for j in range(b))
            vertical = sum(left[i][j] for i in range(1, a) for j in range(b))
            horizontal = sum(left[j][i] for j in range(1, b) for i in range(a))
            units = area + q * (vertical + horizontal)
            deficits[a, b] = a * b - Fraction(units, unit_area)
    least_all = min(deficits.values())
    outside = {s: v for s, v in deficits.items() if s not in EXCEPTIONS}
    least_outside_size = min(outside, key=lambda s: outside[s])
    remaining: list[dict[str, object]] = []
    for d in range(1, 10):
        stuck = [s for s, v in deficits.items() if v <= d]
        if not stuck:
            remaining.append({"d": d, "stuck_sizes": 0})
            continue
        best = max(stuck, key=lambda s: s[0] * s[1])
        remaining.append(
            {
                "d": d,
                "stuck_sizes": len(stuck),
                "largest_stuck": list(best),
                "tilted_at_most": best[0] * best[1] - d,
                "upright_at_least_side_27": k * k - d - (best[0] * best[1] - d),
            }
        )
    return {
        "sha256": m.sha256,
        "mass": str(mass),
        "floor_mass": mass.numerator // mass.denominator,
        "line_unit": unit_line,
        "recurrence_equals_search_for_1_2_3_windows": search_agrees,
        "capacity_of_27_windows_is_line_total": full_is_total,
        "line_totals": line_totals,
        "cut_ceiling_H": ceiling,
        "H_over_D": float(Fraction(ceiling, unit_line)),
        "mass_plus_H_over_D": float(mass + Fraction(ceiling, unit_line)),
        "both_directions_from": next(
            t for t in range(k * k - 9, k * k + 1) if unit_line * (t - mass) > ceiling
        ),
        "chain_table": table,
        "restricted_sizes": len(deficits),
        "least_deficit": str(least_all),
        "least_deficit_float": float(least_all),
        "every_deficit_above_1": least_all > 1,
        "exception_deficits": {
            f"{a}x{b}": float(deficits[a, b]) for a, b in sorted(EXCEPTIONS)
        },
        "least_outside_exceptions": str(outside[least_outside_size]),
        "least_outside_exceptions_numerator_over_U": int(
            outside[least_outside_size] * unit_area
        ),
        "least_outside_exceptions_at": list(least_outside_size),
        "least_outside_exceptions_above_2": outside[least_outside_size] > 2,
        "deficit_27x27": str(deficits[k, k]),
        "remaining_by_d": remaining,
    }


def read_c9(
    path: Path,
) -> tuple[
    int, int, int, dict[tuple[int, int], list[list[int]]], dict[tuple[int, int], list[int]]
]:
    words = path.read_text(encoding="ascii").split()
    if words[0] != "COVER":
        raise ValueError("header")
    depth, q, scale = int(words[1]), int(words[2]), int(words[3])
    at = 4
    blocks: dict[tuple[int, int], list[list[int]]] = {}
    lines: dict[tuple[int, int], list[int]] = {}
    for a in range(depth + 1):
        for b in range(a + 1):
            if words[at] != "B" or int(words[at + 1]) != a or int(words[at + 2]) != b:
                raise ValueError("block order")
            at += 3
            grid = [[int(words[at + q * u + v]) for v in range(q)] for u in range(q)]
            at += q * q
            blocks[a, b] = grid
            blocks[b, a] = [[grid[v][u] for v in range(q)] for u in range(q)]
            first = [int(w) for w in words[at : at + q]]
            second = [int(w) for w in words[at + q : at + 2 * q]]
            at += 2 * q
            lines[a, b] = first
            if a == b and first != second:
                raise ValueError("lines of a diagonal block")
            lines[b, a] = second
    if at != len(words):
        raise ValueError("length")
    return depth, q, scale, blocks, lines


def part_b(path: Path) -> dict[str, object]:
    depth, q, scale, blocks, lines = read_c9(path)
    unit = q * q * scale  # C of ALIGNMENT.md
    area = {s: sum(sum(r) for r in g) for s, g in blocks.items()}
    edge = {s: q * sum(v) for s, v in lines.items()}  # V_ij: the line x = i over row j
    wall_free = all(edge[0, j] == 0 for j in range(depth + 1))
    row_identity = all(
        area[depth, j] + edge[depth, j] + edge[j + 1, depth] == unit for j in range(depth)
    )
    centre = area[depth, depth] == unit and edge[depth, depth] == 0

    def cost(i: int, j: int) -> int:
        return unit - area[i, j] - edge[i, j] - edge[j, i]

    def formula(a: int, b: int) -> int:
        a, b = min(a, b), max(a, b)
        if b <= depth:
            return sum(cost(i, j) for i in range(a) for j in range(b))
        if a <= depth:
            return formula(a, depth) + (b - depth) * edge[a, depth]
        return formula(depth, depth)

    # The pattern on a square of side 62, cell by cell, restricted to the corner.
    big = 62

    def cls(i: int) -> int:
        return min(i, big - 1 - i, depth)

    def lcls(i: int) -> int:
        return min(i, big - i, depth)

    def direct(a: int, b: int) -> int:
        total = 0
        for i in range(a):
            for j in range(b):
                total += area[cls(i), cls(j)]
        for i in range(1, a):
            for j in range(b):
                total += edge[lcls(i), cls(j)]
        for j in range(1, b):
            for i in range(a):
                total += edge[lcls(j), cls(i)]
        return a * b * unit - total

    sizes = [(a, b) for a in range(2, 31) for b in range(a, 31)]
    formula_is_direct = all(formula(a, b) == direct(a, b) for a, b in sizes)
    small = {(a, b): formula(a, b) for a in range(2, depth + 1) for b in range(a, depth + 1)}
    outside = {s: v for s, v in small.items() if s not in EXCEPTIONS}
    least_outside = min(outside, key=lambda s: outside[s])
    at_depth = {a: formula(a, depth) for a in range(2, depth + 1)}
    far = {a: formula(a, depth) + 10 * edge[a, depth] for a in range(5, depth + 1)}
    return {
        "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
        "header": ["COVER", depth, q, scale],
        "unit_C": unit,
        "no_line_on_the_wall": wall_free,
        "row_identity_holds_in_every_row": row_identity,
        "centre_block_is_plain_area": centre,
        "formula_equals_cell_sum_for_2_le_a_le_b_le_30": formula_is_direct,
        "sizes_compared": len(sizes),
        "pairs_up_to_depth": len(small),
        "every_deficit_above_1": min(small.values()) > unit,
        "least_outside_exceptions": outside[least_outside],
        "least_outside_exceptions_at": list(least_outside),
        "least_outside_exceptions_above_2C": outside[least_outside] > 2 * unit,
        "least_D_a_18": min(at_depth.values()),
        "least_D_a_18_above_3C": min(at_depth.values()) > 3 * unit,
        "D_18_18": at_depth[depth],
        "D_18_18_above_4C": at_depth[depth] > 4 * unit,
        "least_D_a_18_plus_10V_for_a_from_5": min(far.values()),
        "that_above_4C": min(far.values()) > 4 * unit,
        "D_18_18_over_C": str(Fraction(formula(depth, depth), unit)),
    }


def part_c() -> dict[str, object]:
    density = Fraction(29, 24)
    trim = Fraction(1, 16)

    def total(a: int, b: int) -> Fraction:
        return (a - 1) * (b - 2 * trim) * density

    three = {f"{a}x{b}": str(total(a, b)) for a, b in ((2, 3), (2, 4), (3, 3))}
    below = all(total(a, b) < a * b - 2 for a, b in ((2, 3), (2, 4), (3, 3)))
    # a * b - total(a, b) is affine in b with slope a - (a - 1) * 29 / 24 > 0 for a <= 4.
    slopes = [a - (a - 1) * density for a in (2, 3, 4)]
    thin = all(s > 0 for s in slopes) and all(a * 28 - total(a, 28) > 4 for a in (2, 3, 4))
    need = Fraction(24, 29)
    # 2 / (1 + sqrt 2) > 24 / 29  <=>  58 > 24 + 24 sqrt 2  <=>  (17 / 12)^2 > 2
    silver = Fraction(17, 12) ** 2 > 2
    return {
        "totals": three,
        "each_below_ab_minus_2": below,
        "ab_minus_total_above_4_for_a_2_3_4_and_b_from_28": thin,
        "two_over_one_plus_root_two_above_24_over_29": silver,
        "small_tilt_24_over_25_less_two_trims_above_24_over_29": Fraction(24, 25) - 2 * trim
        > need,
        "one_less_two_trims_above_24_over_29": 1 - 2 * trim > need,
        "one_less_one_trim_above_24_over_29": 1 - trim > need,
        "value_at_one_twelfth": str(12 - trim * 144),
        "root_two_less_an_eighth_above_1": Fraction(9, 8) ** 2 < 2,
    }


def main(argv: list[str]) -> int:
    spot_dir, side27, c9, out_path = (Path(a) for a in argv[1:5])
    out = {
        "side_27": part_a(load_side27(spot_dir, side27)),
        "c9": part_b(c9),
        "line_cover": part_c(),
    }
    out_path.write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
    side = cast("dict[str, object]", out["side_27"])
    sys.stdout.write(
        f"mass {side['mass']}; H {side['cut_ceiling_H']}; both directions from "
        f"{side['both_directions_from']}; least deficit outside the exceptions "
        f"{side['least_outside_exceptions_numerator_over_U']} at "
        f"{side['least_outside_exceptions_at']}\n"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
