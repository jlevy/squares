"""The certificate against T-343, by this lane's own arithmetic (after the findings' freeze).

    python -I -B r264_against.py CERT T343.yaml[.gz] T343_SHA256 OUT.json

Reads T-343's retained certificate, a Witness/v2 corner list, with a strict reader of
its own, turns each square into a row ``x y t`` and proves the conversion by recomputing
the four corners. It then decides T-343 with the frozen checker, takes its uniform
contraction to first contact, and compares, all in exact rationals:

- the two sides, the gain, T-343's contraction margin and the side less T-343
  contracted (the quantity the owner's option D asks for);
- the squares one to one in file order: displacements, turns, and a fit of the
  squares that barely moved;
- the two contact graphs, pair by pair.

It imports the frozen reader and methods and nothing of this repository.
"""

from __future__ import annotations

import gzip
import hashlib
import json
import math
import os
import re
import sys
from fractions import Fraction as F

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import r264_clip
import r264_decide
import r264_reader
import r264_sat

_SCALAR = re.compile(r"'?(-?[0-9]+(?:/[0-9]+)?)'?\Z")


def scalar(text: str, where: int) -> F:
    match = _SCALAR.match(text.strip())
    if not match:
        raise ValueError(f"line {where}: not a rational: {text[:40]!r}")
    return F(match.group(1))


def read_corners(data: bytes) -> tuple[F, list[list[tuple[F, F]]]]:
    """The side and the corner lists of a Witness/v2 file with rational corners."""
    lines = data.decode("ascii").split("\n")
    side: F | None = None
    start = None
    for number, line in enumerate(lines, start=1):
        if line.startswith("  side: "):
            side = scalar(line[len("  side: ") :], number)
        if line == "  squares:":
            start = number
            break
    if side is None or start is None:
        raise ValueError("no side or no squares")
    if "  representation: corners" not in lines[:start] or "    kind: rational" not in lines[:start]:
        raise ValueError("not a rational corner list")
    squares: list[list[tuple[F, F]]] = []
    index = start
    while index < len(lines) and lines[index].startswith("  - id: "):
        if int(lines[index][len("  - id: ") :]) != len(squares) + 1:
            raise ValueError(f"line {index + 1}: ids are not 1, 2, 3, ...")
        if lines[index + 1] != "    corners:":
            raise ValueError(f"line {index + 2}: no corners")
        corners = []
        for k in range(4):
            first = lines[index + 2 + 2 * k]
            second = lines[index + 3 + 2 * k]
            if not first.startswith("    - - ") or not second.startswith("      - "):
                raise ValueError(f"line {index + 3 + 2 * k}: not a corner")
            corners.append(
                (scalar(first[len("    - - ") :], index + 3 + 2 * k), scalar(second[len("      - ") :], index + 4 + 2 * k))
            )
        squares.append(corners)
        index += 10
    if index < len(lines) and lines[index].startswith("    "):
        raise ValueError(f"line {index + 1}: a square with more than four corners")
    return side, squares


def row_of(corners: list[tuple[F, F]]) -> tuple[F, F, F]:
    """The row ``x y t`` of a unit square given by four cyclic corners, proved exactly."""
    (ax, ay), (bx, by), (cx, cy), (dx, dy) = corners
    if (ax + cx, ay + cy) != (bx + dx, by + dy):
        raise ValueError("not a parallelogram")
    ux, uy = bx - ax, by - ay
    wx, wy = dx - ax, dy - ay
    if ux * ux + uy * uy != 1 or wx * wx + wy * wy != 1 or ux * wx + uy * wy != 0:
        raise ValueError("not a unit square")
    x, y = (ax + cx) / 2, (ay + cy) / 2
    if ux == -1:
        ux, uy = F(1), F(0)
    t = uy / (1 + ux)
    if sorted(r264_clip.corners(x, y, t)) != sorted(corners):
        raise ValueError("the row does not give back the corners")
    return (x, y, t)


def direction(t: F) -> tuple[F, F]:
    return ((1 - t * t) / (1 + t * t), 2 * t / (1 + t * t))


def fit(old: list[F], new: list[F]) -> tuple[F, F, F]:
    """Least squares ``new = a old + b``: ``a``, ``b`` and the largest residual."""
    n = len(old)
    mean_old, mean_new = sum(old) / n, sum(new) / n
    a = sum((o - mean_old) * (w - mean_new) for o, w in zip(old, new, strict=True)) / sum(
        (o - mean_old) ** 2 for o in old
    )
    b = mean_new - a * mean_old
    return a, b, max(abs(w - a * o - b) for o, w in zip(old, new, strict=True))


def root(value: F) -> str:
    """The square root of a rational, shown to 12 digits."""
    scaled = math.isqrt(value.numerator * 10**160 // value.denominator)
    return r264_decide.sci(F(scaled, 10**80), 12)


def main(argv: list[str]) -> int:
    cert_path, old_path, old_digest, out_path = argv[1:5]
    new = r264_reader.read_path(cert_path)
    with open(old_path, "rb") as handle:
        raw = handle.read()
    data = gzip.decompress(raw) if old_path.endswith(".gz") else raw
    digest = hashlib.sha256(data).hexdigest()
    if digest != old_digest:
        raise SystemExit("T-343's bytes do not have the stated SHA-256")
    old_side, corner_lists = read_corners(data)
    old_rows = [row_of(corners) for corners in corner_lists]
    n = len(old_rows)
    if n != new.n:
        raise SystemExit("the counts differ")
    sci = r264_decide.sci

    old_decision = r264_decide.decide(old_side, old_rows, 2)
    new_decision = r264_decide.decide(new.side, new.rows, 2)
    lam = F(old_decision["contraction"]["lambda_star"])
    contracted = F(old_decision["contraction"]["side_at_lambda_star"])
    # the contracted packing is itself decided, in its own box, moved to the corner
    squares = [r264_sat.int_square(*row) for row in old_rows]
    lows = [min(lam * F(s[axis], s[2]) - r264_sat.half_extent(s) for s in squares) for axis in (0, 1)]
    shrunk_rows = [(lam * x - lows[0], lam * y - lows[1], t) for x, y, t in old_rows]
    shrunk_decision = r264_decide.decide(contracted, shrunk_rows, 2)
    margin = old_side - contracted
    gain = old_side - new.side
    beyond = contracted - new.side
    option_d = {
        "t343_side": r264_decide.fixed(old_side, 40),
        "new_side": r264_decide.fixed(new.side, 40),
        "t343_one_minus_lambda_star": sci(1 - lam, 12),
        "t343_binding_pair": old_decision["contraction"]["binding_pair"],
        "t343_contracted_side": r264_decide.fixed(contracted, 40),
        "t343_contracted_side_fraction": r264_decide.show(contracted),
        "t343_contracted_packing": {
            "verdict": shrunk_decision["verdict"],
            "touching": shrunk_decision["pairs"]["touching"],
            "wall_contacts": shrunk_decision["walls"]["contacts"],
        },
        "t343_contraction_margin": sci(margin, 12),
        "gain_t343_side_less_new_side": sci(gain, 12),
        "gain_over_margin": sci(gain / margin, 12),
        "t343_contracted_side_less_new_side": sci(beyond, 12),
        "t343_contracted_side_less_new_side_fraction": r264_decide.show(beyond),
        "that_over_margin": sci(beyond / margin, 12),
        "that_over_new_side": sci(beyond / new.side, 12),
        "new_side_is_below_t343_contracted": beyond > 0,
        "new_one_minus_lambda_star": new_decision["contraction"]["one_minus_lambda_star"],
        "new_binding_pair": new_decision["contraction"]["binding_pair"],
        "new_contraction_margin": new_decision["contraction"]["margin_side_less_contracted_side"],
    }

    # identity, squares paired in file order
    moves = []
    turns = []
    for (xo, yo, to), (xn, yn, tn) in zip(old_rows, new.rows, strict=True):
        moves.append((xn - xo) ** 2 + (yn - yo) ** 2)
        co, so = direction(to)
        cn, sn = direction(tn)
        # the sine of the angle between the two squares, taken modulo a quarter turn
        turns.append(min(abs(co * sn - so * cn), abs(co * cn + so * sn)))
    worst = max(range(n), key=lambda k: moves[k])
    worst_turn = max(range(n), key=lambda k: turns[k])
    # is each new centre nearest to the old centre of its own number?
    own_nearest = 0
    for k, (xn, yn, _) in enumerate(new.rows):
        nearest = min(range(n), key=lambda m: (old_rows[m][0] - xn) ** 2 + (old_rows[m][1] - yn) ** 2)
        own_nearest += nearest == k
    second_nearest = min(
        (old_rows[m][0] - old_rows[k][0]) ** 2 + (old_rows[m][1] - old_rows[k][1]) ** 2
        for k in range(n)
        for m in range(k + 1, n)
    )
    # the squares that moved by at most 1e-9 on both axes, fitted as x' = a x + b
    far_limit = F(1, 10**9)
    deltas = [(w[0] - o[0], w[1] - o[1]) for o, w in zip(old_rows, new.rows, strict=True)]
    near_set = [k for k, (dx, dy) in enumerate(deltas) if abs(dx) <= far_limit and abs(dy) <= far_limit]
    far_set = [k for k in range(n) if k not in near_set]
    ax, bx, rx = fit([old_rows[k][0] for k in near_set], [new.rows[k][0] for k in near_set])
    ay, by, ry = fit([old_rows[k][1] for k in near_set], [new.rows[k][1] for k in near_set])
    move_decades: dict[str, int] = {}
    for value in moves:
        key = "0" if value == 0 else "1e" + root(value).split("e")[1]
        move_decades[key] = move_decades.get(key, 0) + 1
    # against T-343 contracted uniformly to first contact and moved to the corner
    from_shrunk = [
        (xn - xs) ** 2 + (yn - ys) ** 2
        for (xs, ys, _), (xn, yn, _) in zip(shrunk_rows, new.rows, strict=True)
    ]
    identity = {
        "pairing": "file order: square k of the certificate with square k of T-343",
        "each_new_centre_nearest_to_its_own_number": own_nearest,
        "least_distance_between_two_t343_centres": root(second_nearest),
        "largest_move": {"square": worst + 1, "distance": root(moves[worst])},
        "rms_move": root(sum(moves) / n),
        "moved_beyond": {
            f"1e-{k}": sum(1 for m in moves if m > F(1, 10 ** (2 * k))) for k in (9, 10, 11, 12, 13, 14)
        },
        "largest_turn": {
            "square": worst_turn + 1,
            "sine": sci(turns[worst_turn], 12),
            "degrees": sci(F(math.degrees(math.asin(float(turns[worst_turn])))), 6),
        },
        "squares_turned_at_all": sum(1 for s in turns if s != 0),
        "tangents_equal": sum(1 for o, w in zip(old_rows, new.rows, strict=True) if o[2] == w[2]),
        "tangent_classes": {
            "t343": old_decision["tilts"],
            "certificate": new_decision["tilts"],
        },
        "moves_by_decade": dict(sorted(move_decades.items(), key=lambda item: int(item[0][2:] or 0))),
        "moved_left_or_stayed_on_x": sum(1 for dx, _ in deltas if dx <= 0),
        "moved_down_or_stayed_on_y": sum(1 for _, dy in deltas if dy <= 0),
        "moved_beyond_1e-9_on_an_axis": {
            "squares": len(far_set),
            "on_x_only": sum(1 for k in far_set if abs(deltas[k][0]) > far_limit >= abs(deltas[k][1])),
            "on_y_only": sum(1 for k in far_set if abs(deltas[k][1]) > far_limit >= abs(deltas[k][0])),
            "on_both": sum(1 for k in far_set if abs(deltas[k][0]) > far_limit < abs(deltas[k][1])),
            "list": [[k + 1, sci(deltas[k][0], 6), sci(deltas[k][1], 6)] for k in far_set],
        },
        "the_others": {
            "squares": len(near_set),
            "largest_move_on_x": sci(max(abs(deltas[k][0]) for k in near_set), 6),
            "largest_move_on_y": sci(max(abs(deltas[k][1]) for k in near_set), 6),
            "fit_x": {"one_minus_scale": sci(1 - ax, 9), "shift": sci(bx, 6), "largest_residual": sci(rx, 6)},
            "fit_y": {"one_minus_scale": sci(1 - ay, 9), "shift": sci(by, 6), "largest_residual": sci(ry, 6)},
        },
        "against_t343_contracted": {
            "largest_move": root(max(from_shrunk)),
            "rms_move": root(sum(from_shrunk) / n),
        },
        "extents": {
            "t343": {
                "x_less_side": sci(F(old_decision["walls"]["extent_x"]) - old_side, 12),
                "y_less_side": sci(F(old_decision["walls"]["extent_y"]) - old_side, 12),
            },
            "certificate": {
                "x_less_side": sci(F(new_decision["walls"]["extent_x"]) - new.side, 12),
                "y_less_side": sci(F(new_decision["walls"]["extent_y"]) - new.side, 12),
            },
            "x_extent_shrinks_by": sci(F(old_decision["walls"]["extent_x"]) - F(new_decision["walls"]["extent_x"]), 12),
            "y_extent_shrinks_by": sci(F(old_decision["walls"]["extent_y"]) - F(new_decision["walls"]["extent_y"]), 12),
        },
        "wall_contacts": {
            "t343": old_decision["walls"]["contacts"],
            "certificate": new_decision["walls"]["contacts"],
        },
    }

    old_near = {(i, j): text for i, j, _, text in old_decision["pairs"]["near"]}
    new_near = {(i, j): text for i, j, _, text in new_decision["pairs"]["near"]}
    old_graph, new_graph = set(old_near), set(new_near)
    contact = {
        "threshold": "pairs with margin at most 1e-6, which in both packings are the pairs at most 1e-8",
        "t343_pairs": len(old_graph),
        "certificate_pairs": len(new_graph),
        "in_both": len(old_graph & new_graph),
        "only_in_t343": sorted(old_graph - new_graph),
        "only_in_certificate": [[i, j, new_near[(i, j)]] for i, j in sorted(new_graph - old_graph)],
        "t343_margins_at_most_1e_minus": old_decision["pairs"]["margins_at_most_1e_minus"],
        "certificate_margins_at_most_1e_minus": new_decision["pairs"]["margins_at_most_1e_minus"],
        "t343_least_margin": old_decision["pairs"]["least_margin"],
        "t343_touching": old_decision["pairs"]["touching"],
        "certificate_touching": new_decision["pairs"]["touching"],
    }
    receipt = {
        "program": "r264_against.py",
        "python": sys.version.split()[0],
        "certificate_sha256": new.sha256,
        "t343": {
            "sha256": digest,
            "squares": n,
            "decision": {
                "verdict": old_decision["verdict"],
                "problems": old_decision["problems"],
                "pairs": old_decision["pairs"]["decided"],
                "touching": old_decision["pairs"]["touching_count"],
                "wall_contacts": old_decision["walls"]["contacts"],
            },
        },
        "option_d": option_d,
        "identity": identity,
        "contact_graph": contact,
    }
    with open(out_path, "w", encoding="ascii") as handle:
        json.dump(receipt, handle, indent=1)
        handle.write("\n")
    for key in ("option_d", "identity", "contact_graph"):
        print(key, json.dumps({k: v for k, v in receipt[key].items() if "fraction" not in k and k != "only_in_certificate"}, indent=1)[:6000])
    print("only_in_certificate", len(contact["only_in_certificate"]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
