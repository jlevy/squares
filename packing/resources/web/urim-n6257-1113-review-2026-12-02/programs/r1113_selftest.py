"""Lane r1113: the checker against packings with hand-derived answers. Reads no certificate.

    python -I -B r1113_selftest.py OUT.json
"""

from __future__ import annotations

import json
import os
import random
import sys
from fractions import Fraction as Q
from itertools import combinations

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import r1113_decide
import r1113_exhaustive
import r1113_geometry as geo
import r1113_reader as reader

RESULTS: list[tuple[str, bool]] = []
EPS = Q(1, 10**30)


def check(name: str, ok: bool) -> None:
    RESULTS.append((name, bool(ok)))


def sq(x, y, t=0):
    return reader.make(Q(x), Q(y), Q(t))


def refused(text: str) -> bool:
    try:
        reader.read_text(text)
    except reader.Refused:
        return True
    return False


def reader_tests() -> None:
    good = "# a comment\n2 2\n1/2 1/2 0\n\n3/2 1/2 -1/3\n"
    cert = reader.read_text(good)
    check("reader: reads a good file", cert.n == 2 and cert.side == 2 and cert.squares[1].t == Q(-1, 3))
    check("reader: canonical scalars", cert.noncanonical == 0)
    check("reader: 2/4 flagged", reader.read_text("1 2\n2/4 1/2 0\n").noncanonical == 1)
    check("reader: 3/1 flagged", reader.read_text("1 3/1\n1/2 1/2 0\n").noncanonical == 1)
    for name, text in {
        "n too large": "3 2\n1/2 1/2 0\n3/2 1/2 0\n",
        "n too small": "1 2\n1/2 1/2 0\n3/2 1/2 0\n",
        "four tokens": "1 2\n1/2 1/2 0 0\n",
        "two tokens": "1 2\n1/2 1/2\n",
        "decimal point": "1 2\n0.5 1/2 0\n",
        "exponent": "1 2\n5e-1 1/2 0\n",
        "plus sign": "1 2\n+1/2 1/2 0\n",
        "underscore": "1 2\n1_0/2 1/2 0\n",
        "zero denominator": "1 2/0\n1/2 1/2 0\n",
        "zero denominator in a row": "1 2\n1/0 1/2 0\n",
        "negative denominator": "1 2\n1/-2 1/2 0\n",
        "empty": "# nothing\n",
        "header of three": "1 2 3\n1/2 1/2 0\n",
        "side zero": "1 0\n1/2 1/2 0\n",
        "side negative": "1 -2\n1/2 1/2 0\n",
        "n negative": "-1 2\n",
        "float n": "1.0 2\n1/2 1/2 0\n",
    }.items():
        check(f"reader refuses: {name}", refused(text))
    rows = [(Q(1, 2), Q(1, 2), Q(0)), (Q(3, 2), Q(1, 2), Q(-1, 3))]
    back = reader.read_text(reader.write_text(2, Q(2), rows))
    check("writer round trip", [(s.x, s.y, s.t) for s in back.squares] == rows and back.noncanonical == 0)
    check("decimal", reader.decimal(Q(1, 3), 5) == "0.33333" and reader.decimal(Q(-7, 2), 2) == "-3.50")
    check("scientific", reader.scientific(Q(1, 8), 3) == "1.25e-1" and reader.scientific(Q(1234), 3) == "1.23e3")


def direction_tests() -> None:
    check("direction 0", reader.direction(Q(0)) == (1, 0))
    check("direction 1/2", reader.direction(Q(1, 2)) == (Q(3, 5), Q(4, 5)))
    check("direction -1/2", reader.direction(Q(-1, 2)) == (Q(3, 5), Q(-4, 5)))
    check("direction 1", reader.direction(Q(1)) == (0, 1))
    c = geo.corners(sq(0, 0, Q(1, 2)))
    check("corners of the 3-4-5 square", c[3] == (Q(-7, 10), Q(-1, 10)) and c[0] == (Q(1, 10), Q(-7, 10)))
    area = sum(c[k][0] * c[(k + 1) % 4][1] - c[k][1] * c[(k + 1) % 4][0] for k in range(4)) / 2
    check("corners counterclockwise, area 1", area == 1)


def pair(name: str, p, q, margin, state: str) -> None:
    """state is 'apart', 'touching' or 'overlapping'; margin None skips the exact value."""
    m = geo.margin(p, q)
    if margin is not None:
        check(f"{name}: A's margin", m == margin and geo.margin(q, p) == margin)
    a_state = "apart" if m > 0 else "touching" if m == 0 else "overlapping"
    check(f"{name}: A's state", a_state == state)
    meets, witness = geo.hull_overlap(p, q)
    check(f"{name}: B", meets == (state == "overlapping") and (witness is not None) == meets)
    check(f"{name}: B swapped", geo.hull_overlap(q, p)[0] == meets)
    raw = r1113_exhaustive.decide([p, q], 1)
    e_state = "overlapping" if raw["overlapping"] else "touching" if raw["touching"] else "apart"
    check(f"{name}: E", e_state == state)


def pair_tests() -> None:
    a = sq(0, 0)
    pair("aligned edge contact", a, sq(1, 0), 0, "touching")
    pair("aligned corner contact", a, sq(1, 1), 0, "touching")
    pair("aligned corner contact, other diagonal", a, sq(-1, 1), 0, "touching")
    pair("aligned hair overlap", a, sq(1 - EPS, 0), -EPS, "overlapping")
    pair("aligned hair apart", a, sq(1 + EPS, 0), EPS, "apart")
    pair("aligned half overlap", a, sq(Q(1, 2), 0), Q(-1, 2), "overlapping")
    pair("aligned diagonal overlap", a, sq(Q(1, 2), Q(1, 2)), Q(-1, 2), "overlapping")
    pair("identical", a, sq(0, 0), -1, "overlapping")
    pair("identical tilted", sq(3, 4, Q(2, 7)), sq(3, 4, Q(2, 7)), -1, "overlapping")
    pair("far", a, sq(3, 0), 2, "apart")
    pair("same centre, turned 3-4-5", a, sq(0, 0, Q(1, 2)), Q(-6, 5), "overlapping")
    t = Q(1, 2)
    pair("tilted corner on aligned edge", a, sq(Q(6, 5), 0, t), 0, "touching")
    pair("tilted corner past aligned edge", a, sq(Q(6, 5) - EPS, 0, t), -EPS, "overlapping")
    pair("tilted corner short of aligned edge", a, sq(Q(6, 5) + EPS, 0, t), EPS, "apart")
    pair("aligned corner on tilted edge", a, sq(Q(18, 25), Q(24, 25), t), 0, "touching")
    pair("aligned corner in tilted edge", a, sq(Q(18, 25) - EPS * 3 / 5, Q(24, 25) - EPS * 4 / 5, t), -EPS, "overlapping")
    pair("aligned corner off tilted edge", a, sq(Q(18, 25) + EPS * 3 / 5, Q(24, 25) + EPS * 4 / 5, t), EPS, "apart")
    pair("tilted neighbours along the row", sq(0, 0, t), sq(Q(3, 5), Q(4, 5), t), 0, "touching")
    pair("tilted neighbours, hair overlap", sq(0, 0, t), sq(Q(3, 5) * (1 - EPS), Q(4, 5) * (1 - EPS), t), -EPS, "overlapping")
    pair("tilted neighbours across the row", sq(0, 0, t), sq(Q(-4, 5), Q(3, 5), t), 0, "touching")
    pair("tilted neighbours, slid along the edge", sq(0, 0, t), sq(Q(3, 5) - Q(4, 50), Q(4, 5) + Q(3, 50), t), 0, "touching")
    pair("the wrong way round", sq(0, 0, t), sq(Q(3, 5), Q(4, 5), -t), None, "overlapping")
    # a quarter turn is the same square: t -> (t - 1)/(t + 1)
    quarter = (t - 1) / (t + 1)
    pair("quarter turn, same square", sq(0, 0, quarter), sq(Q(3, 5), Q(4, 5), t), 0, "touching")
    pair("quarter turn of an aligned square", sq(0, 0, -1), sq(1, 0), 0, "touching")


def wall_tests() -> None:
    s = sq(Q(7, 10), Q(7, 10), Q(1, 2))
    check("walls: the 3-4-5 square fills side 7/5", geo.clearances(s, Q(7, 5)) == (0, 0, 0, 0))
    check("walls: side lowered", geo.clearances(s, Q(7, 5) - EPS) == (0, 0, -EPS, -EPS))
    check("walls: aligned", geo.clearances(sq(Q(1, 2), 2), Q(3)) == (0, Q(3, 2), 2, Q(1, 2)))
    facts = r1113_decide.decide(Q(7, 5) - EPS, [s], True)
    check("walls: refused with two crossings", not facts["accepted"] and facts["crossings"] == [(1, "right"), (1, "top")])
    facts = r1113_decide.decide(Q(7, 5), [s], True)
    check("walls: accepted at contact", facts["accepted"] and len(facts["wall_contacts"]) == 4)


def grid(k: int) -> list:
    return [sq(Q(1, 2) + i, Q(1, 2) + j) for i in range(k) for j in range(k)]


def decision_tests() -> None:
    for k, cand in ((2, 6), (3, 20), (5, 72)):
        facts = r1113_decide.decide(Q(k), grid(k), True)
        total = k * k * (k * k - 1) // 2
        check(f"grid {k}: accepted", facts["accepted"])
        check(f"grid {k}: candidates and contacts", facts["candidates"] == cand and len(facts["touching"]) == cand)
        e = facts["route_e"]
        check(f"grid {k}: route E", e["pairs"] == total and e["touching"] == cand and e["apart"] == total - cand and e["overlapping"] == 0)
        check(f"grid {k}: refused one unit lower", not r1113_decide.decide(Q(k) - EPS, grid(k), True)["accepted"])
    doubled = [*grid(3), sq(Q(1, 2), Q(1, 2))]
    facts = r1113_decide.decide(Q(3), doubled, True)
    check("duplicate: refused", not facts["accepted"])
    check("duplicate: exactly the pair", facts["overlapping_a"] == [(1, 10)] and facts["overlapping_b"] == [(1, 10)])
    check("duplicate: margin -1", facts["margins"][(1, 10)] == -1)
    check("duplicate: route E agrees", facts["route_e"]["overlapping_equals_route_g"] and facts["route_e"]["touching_equals_route_g"])
    # the grid filter: cells two apart, negative coordinates, d^2 exactly 2
    far = [sq(Q(99, 100), 0), sq(Q(201, 100), 0), sq(Q(-1, 2), Q(-1, 2)), sq(Q(1, 2), Q(1, 2)), sq(Q(7, 5) + Q(99, 100), Q(1, 5))]
    check("filter: equals the direct list", geo.candidate_pairs(far) == geo.all_pairs_within(far))
    check("filter: holds the pair two cells apart", (0, 1) in geo.candidate_pairs(far))
    check("filter: holds d^2 = 2", (2, 3) in geo.candidate_pairs(far) and (0, 4) in geo.candidate_pairs(far))
    check("filter: floor of a negative", geo.floor(Q(-1, 2)) == -1 and geo.floor(Q(-2)) == -2 and geo.floor(Q(5, 2)) == 2)


def random_tests() -> None:
    rng = random.Random(1113)
    tilts = [Q(0), Q(1, 2), Q(-1, 3), Q(2, 7), Q(1), Q(-5, 4), Q(123, 1000), Q(-226, 1000)]
    for trial in range(3):
        squares = [sq(Q(rng.randrange(0, 97 * 9), 97), Q(rng.randrange(0, 97 * 9), 97), rng.choice(tilts)) for _ in range(160)]
        cands = geo.candidate_pairs(squares)
        check(f"random {trial}: the filter equals the direct list", cands == geo.all_pairs_within(squares))
        raw = r1113_exhaustive.decide(squares, 1)
        e_over, e_touch = set(raw["overlapping"]), set(raw["touching"])
        a_over, a_touch, b_over = set(), set(), set()
        for i, j in combinations(range(len(squares)), 2):
            m = geo.margin(squares[i], squares[j])
            if m < 0:
                a_over.add((i, j))
            elif m == 0:
                a_touch.add((i, j))
            if geo.hull_overlap(squares[i], squares[j])[0]:
                b_over.add((i, j))
        check(f"random {trial}: some overlap and some do not", 100 < len(a_over) < len(squares) * (len(squares) - 1) // 2 - 100)
        check(f"random {trial}: A, B and E agree on every pair", a_over == b_over == e_over and a_touch == e_touch)
        check(f"random {trial}: every overlap is a candidate", a_over <= set(cands) and a_touch <= set(cands))
        facts = r1113_decide.decide(Q(20), squares, True)
        check(f"random {trial}: the decision refuses and its routes agree", not facts["accepted"] and not facts["problems"])
    # touching pairs at random tilts: a neighbour along the row, slid along the shared edge
    for trial in range(40):
        t = Q(rng.randrange(-300, 300), 211)
        c, s = reader.direction(t)
        slide = Q(rng.randrange(-90, 90), 100)
        base = sq(Q(rng.randrange(0, 500), 50), Q(rng.randrange(0, 500), 50), t)
        mate = reader.make(base.x + c - slide * s, base.y + s + slide * c, t)
        pair(f"random contact {trial}", base, mate, 0, "touching")


def main(argv: list[str]) -> int:
    reader_tests()
    direction_tests()
    pair_tests()
    wall_tests()
    decision_tests()
    random_tests()
    failed = [name for name, ok in RESULTS if not ok]
    with open(argv[1], "w", encoding="ascii") as stream:
        json.dump({"program": "r1113_selftest.py", "checks": len(RESULTS), "passed": len(RESULTS) - len(failed), "failed": failed}, stream, indent=1)
        stream.write("\n")
    print(f"{'PASSED' if not failed else 'FAILED'} {len(RESULTS) - len(failed)} of {len(RESULTS)}")
    for name in failed:
        print("  failed:", name)
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
