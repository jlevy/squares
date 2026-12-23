"""Exact check of a packing of unit squares over Q(sqrt 2) (issue 1375, lane-r1375).

Clean-room: written from the definition of a packing alone, before any program of the
source was opened.  Standard library only; run with ``python3 -I``.

A number is a pair (a, b) of fractions meaning a + b*sqrt(2).  A square is a centre
(x, y) and a unit direction (c, s) of one side, all four in Q(sqrt 2), c*c + s*s = 1.

A packing file is JSON::

    {"side": [a, b], "squares": [{"c": [[a, b], [a, b]], "dir": [[a, b], [a, b]]}, ...]}

with every a, b a string such as "13/2".

Commands:
    check FILE [--json OUT]       containment in [0, side]^2 and pairwise disjoint interiors
    build OUT                     this lane's own Goebel packing of 38 squares, a = 5
    compare FILE_A FILE_B         the two are the same set of squares up to the box's 8 symmetries
    selftest [--json OUT]         controls K0a to K0d
"""

from __future__ import annotations

import json
import sys
from fractions import Fraction
from itertools import combinations

Q2 = tuple[Fraction, Fraction]
Square = tuple[Q2, Q2, Q2, Q2]

ZERO: Q2 = (Fraction(0), Fraction(0))
HALF: Q2 = (Fraction(1, 2), Fraction(0))
ONE: Q2 = (Fraction(1), Fraction(0))


def q(a: int | str | Fraction, b: int | str | Fraction = 0) -> Q2:
    """The number a + b*sqrt(2)."""
    return (Fraction(a), Fraction(b))


def add(u: Q2, v: Q2) -> Q2:
    """Sum."""
    return (u[0] + v[0], u[1] + v[1])


def sub(u: Q2, v: Q2) -> Q2:
    """Difference."""
    return (u[0] - v[0], u[1] - v[1])


def mul(u: Q2, v: Q2) -> Q2:
    """Product in Q(sqrt 2)."""
    return (u[0] * v[0] + 2 * u[1] * v[1], u[0] * v[1] + u[1] * v[0])


def sign(u: Q2) -> int:
    """Exact sign of a + b*sqrt(2)."""
    a, b = u
    sa = (a > 0) - (a < 0)
    sb = (b > 0) - (b < 0)
    if sa == sb or sb == 0:
        return sa
    if sa == 0:
        return sb
    # Opposite signs: compare a^2 with 2 b^2.
    diff = a * a - 2 * b * b
    return sa * ((diff > 0) - (diff < 0))


def absq(u: Q2) -> Q2:
    """Absolute value."""
    return u if sign(u) >= 0 else (-u[0], -u[1])


def le(u: Q2, v: Q2) -> bool:
    """u <= v."""
    return sign(sub(v, u)) >= 0


def lt(u: Q2, v: Q2) -> bool:
    """u < v."""
    return sign(sub(v, u)) > 0


def half(u: Q2) -> Q2:
    """u / 2."""
    return (u[0] / 2, u[1] / 2)


def unit(sq: Square) -> bool:
    """The direction has length one."""
    _, _, c, s = sq
    return sub(add(mul(c, c), mul(s, s)), ONE) == ZERO


def reach(sq: Square, ex: Q2, ey: Q2) -> Q2:
    """Half-width of the square along the unit axis (ex, ey)."""
    _, _, c, s = sq
    along = add(mul(ex, c), mul(ey, s))
    across = sub(mul(ey, c), mul(ex, s))
    return half(add(absq(along), absq(across)))


def inside(sq: Square, side: Q2) -> bool:
    """The closed square lies in [0, side]^2."""
    x, y, _, _ = sq
    rx = reach(sq, ONE, ZERO)
    ry = reach(sq, ZERO, ONE)
    return le(rx, x) and le(add(x, rx), side) and le(ry, y) and le(add(y, ry), side)


def separated(a: Square, b: Square) -> bool:
    """The open interiors are disjoint: some side direction of a or b separates them."""
    dx = sub(b[0], a[0])
    dy = sub(b[1], a[1])
    for sq in (a, b):
        _, _, c, s = sq
        for ex, ey in ((c, s), ((-s[0], -s[1]), c)):
            gap = absq(add(mul(ex, dx), mul(ey, dy)))
            if le(add(reach(a, ex, ey), reach(b, ex, ey)), gap):
                return True
    return False


def check(side: Q2, squares: list[Square]) -> dict[str, object]:
    """Decide every wall and every pair exactly."""
    bad_unit = [i for i, sq in enumerate(squares) if not unit(sq)]
    outside = [i for i, sq in enumerate(squares) if not inside(sq, side)]
    overlap = [[i, j] for (i, a), (j, b) in combinations(enumerate(squares), 2) if not separated(a, b)]
    return {
        "squares": len(squares),
        "pairs": len(squares) * (len(squares) - 1) // 2,
        "not_unit": bad_unit,
        "outside": outside,
        "overlapping_pairs": overlap,
        "accepted": not bad_unit and not outside and not overlap,
    }


def gobel(a: int = 5) -> tuple[Q2, list[Square]]:
    """This lane's Goebel strip: staircases, two corner squares, a row of diamonds.

    The band a + 1 <= x + y <= a + 1 + sqrt(2) holds diamonds whose centres lie on
    x + y = side, sqrt(2) apart in x - y, placed symmetrically.
    """
    side = q(a + 1, Fraction(1, 2))
    up = (ONE, ZERO)
    squares: list[Square] = []
    for i in range(a):
        for j in range(a - i):
            lo = (q(Fraction(2 * i + 1, 2)), q(Fraction(2 * j + 1, 2)))
            squares.append((lo[0], lo[1], *up))
            squares.append((sub(side, lo[0]), sub(side, lo[1]), *up))
    squares.append((sub(side, HALF), HALF, *up))
    squares.append((HALF, sub(side, HALF), *up))
    m = 0
    while 2 * (a - 1) * (a - 1) >= (m + 1) * (m + 1):
        m += 1
    m += 1  # floor((a - 1) sqrt 2) + 1
    diag = (q(0, Fraction(1, 2)), q(0, Fraction(1, 2)))
    for k in range(m):
        d = q(0, Fraction(2 * k - (m - 1), 2))
        squares.append((half(add(side, d)), half(sub(side, d)), *diag))
    return side, squares


def corners(sq: Square) -> tuple[Q2, ...]:
    """The four corners, sorted: a canonical name of the square as a point set."""
    x, y, c, s = sq
    out = []
    for e1 in (1, -1):
        for e2 in (1, -1):
            px = add(x, half(sub((e1 * c[0], e1 * c[1]), (e2 * s[0], e2 * s[1]))))
            py = add(y, half(add((e1 * s[0], e1 * s[1]), (e2 * c[0], e2 * c[1]))))
            out.append((px, py))
    return tuple(sorted(out))


def image(sq: Square, side: Q2, k: int) -> Square:
    """One of the 8 symmetries of the box applied to a square."""
    x, y, c, s = sq
    if k & 1:
        x, c = sub(side, x), (-c[0], -c[1])
    if k & 2:
        y, s = sub(side, y), (-s[0], -s[1])
    if k & 4:
        x, y, c, s = y, x, s, c
    return (x, y, c, s)


def compare(side_a: Q2, a: list[Square], side_b: Q2, b: list[Square]) -> dict[str, object]:
    """Whether b is an image of a under a symmetry of the box, and the nearest miss."""
    out: dict[str, object] = {"same_side": side_a == side_b, "squares": [len(a), len(b)]}
    names_b = {corners(sq) for sq in b}
    common = []
    for k in range(8):
        names = {corners(image(sq, side_a, k)) for sq in a}
        common.append(len(names & names_b))
    out["common_squares_by_symmetry"] = common
    out["identical_up_to_symmetry"] = side_a == side_b and len(a) == len(b) and max(common) == len(b)
    return out


def dump(side: Q2, squares: list[Square]) -> dict[str, object]:
    """JSON form."""

    def s(u: Q2) -> list[str]:
        return [str(u[0]), str(u[1])]

    return {"side": s(side), "squares": [{"c": [s(x), s(y)], "dir": [s(c), s(d)]} for x, y, c, d in squares]}


def load(path: str) -> tuple[Q2, list[Square]]:
    """Read a packing file."""
    with open(path, encoding="utf-8") as handle:
        data = json.load(handle)

    def n(u: list[str]) -> Q2:
        return (Fraction(u[0]), Fraction(u[1]))

    return n(data["side"]), [(n(e["c"][0]), n(e["c"][1]), n(e["dir"][0]), n(e["dir"][1])) for e in data["squares"]]


def selftest() -> dict[str, object]:
    """K0a to K0d: the accepted packing, then four planted defects."""
    side, squares = gobel(5)
    base = check(side, squares)
    out: dict[str, object] = {"gobel_38_at_6_plus_half_sqrt2": base}
    # K0a: the first staircase square moved 1/1000 toward its right neighbour.
    moved = list(squares)
    x, y, c, s = moved[0]
    moved[0] = (add(x, q(Fraction(1, 1000))), y, c, s)
    out["K0a_translated"] = check(side, moved)
    # K0b: the side lowered by 1/1000000.
    out["K0b_side_lowered"] = check(sub(side, q(Fraction(1, 1000000))), squares)
    # K0c: one square duplicated in place of another.
    dup = list(squares)
    dup[1] = dup[0]
    out["K0c_duplicate"] = check(side, dup)
    # K0d: a 39th square: one more diamond at the end of the row, and one in the grid part.
    d = q(0, Fraction(7, 2))
    diag = (q(0, Fraction(1, 2)), q(0, Fraction(1, 2)))
    out["K0d_extra_diamond"] = check(side, [*squares, (half(add(side, d)), half(sub(side, d)), *diag)])
    out["K0d_extra_upright"] = check(side, [*squares, (q(Fraction(9, 2)), q(Fraction(3, 2)), ONE, ZERO)])
    # A tilted square that only touches must be accepted, and a sign test on a near tie.
    out["sign_near_tie"] = [sign(q(Fraction(-1414213562, 1000000000), 1)), sign(q(Fraction(-1414213563, 1000000000), 1))]
    expected = (
        base["accepted"] is True
        and base["squares"] == 38
        and not out["K0a_translated"]["accepted"]  # type: ignore[index]
        and not out["K0b_side_lowered"]["accepted"]  # type: ignore[index]
        and not out["K0c_duplicate"]["accepted"]  # type: ignore[index]
        and not out["K0d_extra_diamond"]["accepted"]  # type: ignore[index]
        and not out["K0d_extra_upright"]["accepted"]  # type: ignore[index]
        and out["sign_near_tie"] == [1, -1]
    )
    out["all_as_expected"] = expected
    return out


def main(argv: list[str]) -> int:
    """Command line."""
    out_path = None
    if "--json" in argv:
        at = argv.index("--json")
        out_path = argv[at + 1]
        del argv[at : at + 2]
    command = argv[0]
    if command == "check":
        result = check(*load(argv[1]))
        ok = bool(result["accepted"])
    elif command == "build":
        with open(argv[1], "w", encoding="utf-8") as handle:
            json.dump(dump(*gobel(5)), handle, indent=1)
        return 0
    elif command == "compare":
        result = compare(*load(argv[1]), *load(argv[2]))
        ok = bool(result["identical_up_to_symmetry"])
    elif command == "selftest":
        result = selftest()
        ok = bool(result["all_as_expected"])
    else:
        raise SystemExit(__doc__)
    text = json.dumps(result, indent=1)
    if out_path:
        with open(out_path, "w", encoding="utf-8") as handle:
            handle.write(text + "\n")
    sys.stdout.write(text[:3000] + "\n")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
