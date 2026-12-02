"""Self-test of the reader, both methods and the decision (lane r264).

    python -I -B r264_selftest.py OUT.json

Every expected value below is derived by hand or is an identity; no certificate is
read. Prints PASSED k of k, or the failures.
"""

from __future__ import annotations

import json
import os
import random
import sys
from fractions import Fraction as F

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import r264_clip
import r264_decide
import r264_reader
import r264_sat

EPS = F(1, 10**30)
RESULTS: list[tuple[str, bool]] = []


def expect(name: str, condition: bool) -> None:
    RESULTS.append((name, bool(condition)))


def refused(data: bytes) -> bool:
    try:
        r264_reader.read_bytes(data)
    except r264_reader.ReadError:
        return True
    return False


def reader_checks() -> None:
    good = b"# a comment\n2 2\n1/2 1/2 0\n3/2 1/2 0\n"
    cert = r264_reader.read_bytes(good)
    expect("reader: good file", cert.n == 2 and cert.side == 2 and len(cert.rows) == 2)
    expect("reader: rows", cert.rows[1] == (F(3, 2), F(1, 2), F(0)))
    expect("reader: comment kept", cert.comments == ["# a comment"])
    expect("reader: forms", cert.forms == {"integer": 3, "fraction": 4, "decimal": 0})
    expect("reader: length and digest", cert.length == len(good) and len(cert.sha256) == 64)
    cert = r264_reader.read_bytes(b"1 1.5\n0.5 -0.25 -1/3\n")
    expect("reader: decimals", cert.side == F(3, 2) and cert.rows[0] == (F(1, 2), F(-1, 4), F(-1, 3)))
    cert = r264_reader.read_bytes(b"1 2\r\n2/4 1/2 0\r\n")
    expect("reader: CR LF", cert.carriage_returns == 2 and cert.rows[0][0] == F(1, 2))
    expect("reader: not lowest terms counted", cert.not_lowest_terms == 1)
    cert = r264_reader.read_bytes(b"\n1 2\n\n1/2 1/2 -0")
    expect("reader: blanks, no final newline", cert.blank_lines == 2 and not cert.final_newline)
    expect("reader: negative zero counted", cert.negative_zero == 1 and cert.rows[0][2] == 0)
    long_scalar = b"1/" + b"7" * 6000
    cert = r264_reader.read_bytes(b"1 2\n1/2 1/2 " + long_scalar + b"\n")
    expect("reader: a 6,000-digit scalar is read", cert.longest_scalar == 6002)
    bad = {
        "count too small": b"1 2\n1/2 1/2 0\n3/2 1/2 0\n",
        "count too large": b"3 2\n1/2 1/2 0\n3/2 1/2 0\n",
        "four tokens": b"1 2\n1/2 1/2 0 0\n",
        "two tokens": b"1 2\n1/2 1/2\n",
        "zero denominator": b"1 2\n1/0 1/2 0\n",
        "exponent": b"1 2\n1e0 1/2 0\n",
        "plus sign": b"1 2\n+1/2 1/2 0\n",
        "nan": b"1 2\nnan 1/2 0\n",
        "inf": b"1 2\ninf 1/2 0\n",
        "negative side": b"1 -2\n1/2 1/2 0\n",
        "zero side": b"1 0\n1/2 1/2 0\n",
        "no header": b"# only\n",
        "empty": b"",
        "header of three": b"1 2 3\n1/2 1/2 0\n",
        "signed count": b"-1 2\n",
        "non-ASCII": b"1 2\n1/2\xc2\xa01/2 0\n",
        "control character": b"1 2\n1/2\x0b1/2 0\n",
        "inner CR": b"1 2\n1/2\r1/2 0\n",
        "double slash": b"1 2\n1/2/3 1/2 0\n",
        "negative denominator": b"1 2\n1/-2 1/2 0\n",
        "bare dot": b"1 2\n.5 1/2 0\n",
        "trailing dot": b"1 2\n5. 1/2 0\n",
        "hex": b"1 2\n0x1 1/2 0\n",
        "underscore": b"1 2\n1_0 1/2 0\n",
        "decimal over": b"1 2\n1.5/2 1/2 0\n",
    }
    for name, data in bad.items():
        expect(f"reader refuses: {name}", refused(data))
    text = r264_reader.write_text(2, F(2), [(F(1, 2), F(1, 2), F(0)), (F(3, 2), F(1, 2), F(-1, 3))])
    again = r264_reader.read_bytes(text.encode())
    expect("writer round trip", again.rows[1] == (F(3, 2), F(1, 2), F(-1, 3)) and again.side == 2)


def both(name: str, a, b, margin: F, common: F) -> None:
    got_margin, _ = r264_decide.pair_a(a, b)
    got_area = r264_decide.pair_b(a, b)
    expect(f"A {name}", got_margin == margin)
    expect(f"B {name}", got_area == common)
    back_margin, _ = r264_decide.pair_a(b, a)
    expect(f"A {name}, order exchanged", back_margin == margin)
    expect(f"B {name}, order exchanged", r264_decide.pair_b(b, a) == common)


def pair_checks() -> None:
    o = F(0)
    unit = (F(1, 2), F(1, 2), o)
    both("edge touching", unit, (F(3, 2), F(1, 2), o), o, o)
    both("edge gap 1/4", unit, (F(7, 4), F(1, 2), o), F(1, 4), o)
    both("edge overlap 1/4", unit, (F(5, 4), F(1, 2), o), F(-1, 4), F(1, 4))
    both("corner touching", unit, (F(3, 2), F(3, 2), o), o, o)
    both("coincident", unit, unit, F(-1), F(1))
    both("diagonal gap", unit, (F(7, 4), F(8, 5), o), F(1, 4), o)
    both("corner overlap 1/10 by 1/5", unit, (F(7, 5), F(13, 10), o), F(-1, 10), F(1, 50))
    # a 3-4-5 square: t = 1/2 gives u = (3/5, 4/5), half-extent 7/10 on each axis
    turned = (o, o, F(1, 2))
    expect("direction of t = 1/2", r264_sat.int_square(*turned)[3:] == (3, 4, 5))
    expect("half-extent of the 3-4-5 square", r264_sat.half_extent(r264_sat.int_square(*turned)) == F(7, 10))
    expect(
        "corners of the 3-4-5 square",
        r264_clip.corners(*turned)
        == [(F(1, 10), F(-7, 10)), (F(7, 10), F(1, 10)), (F(-1, 10), F(7, 10)), (F(-7, 10), F(-1, 10))],
    )
    both("vertex on edge", turned, (F(6, 5), o, o), o, o)
    both("vertex off edge by 1/1000", turned, (F(6, 5) + F(1, 1000), o, o), F(1, 1000), o)
    both("vertex in by 1/100", turned, (F(6, 5) - F(1, 100), o, o), F(-1, 100), F(1, 9600))
    both("vertex in by 1e-30", turned, (F(6, 5) - EPS, o, o), -EPS, F(25, 24) * EPS * EPS)
    # two squares of one tilt, apart along u by 1 + g
    for gap, common in ((o, o), (F(1, 7), o), (F(-1, 8), F(1, 8))):
        other = ((1 + gap) * F(3, 5), (1 + gap) * F(4, 5), F(1, 2))
        both(f"same tilt, gap {gap}", turned, other, gap, common)
    # the quarter turn of t = 1/2 is t = 3: the same square
    both("quarter-turned copy", turned, (o, o, F(3)), F(-1), F(1))
    both("t = 1 is axis-aligned", (o, o, F(1)), (F(1), o, o), o, o)
    both("t = -1 is axis-aligned", (o, o, F(-1)), (o, F(5, 4), F(1)), F(1, 4), o)
    # mirror of the vertex-on-edge case: t = -1/2 below, the upright square above
    both("mirrored vertex on edge", (o, o, F(-1, 2)), (o, F(6, 5), o), o, o)
    # tilts 1/2 and 1/3: u = (3/5, 4/5) and (4/5, 3/5); far apart along x
    # the angle between them has cosine 24/25 and sine 7/25, so each axis reaches
    # 1/2 + 31/50; the two axes with |a.d| = 8/5 give the margin 8/5 - 28/25 = 12/25
    both("two tilts, centre distance 2", turned, (F(2), o, F(1, 3)), F(12, 25), o)


def closing_checks() -> None:
    rng = random.Random(264)
    tilts = [F(0), F(1, 2), F(-1, 2), F(1, 3), F(-1, 3), F(1), F(2), F(1, 7), F(-3, 4), F(2, 11)]
    agree = closed = passed_over = invariant = 0
    trials = 4000
    touching_seen = overlapping_seen = apart_seen = 0
    for _ in range(trials):
        a = (F(rng.randrange(0, 60), 20), F(rng.randrange(0, 60), 20), rng.choice(tilts))
        b = (F(rng.randrange(0, 60), 20), F(rng.randrange(0, 60), 20), rng.choice(tilts))
        margin, _ = r264_decide.pair_a(a, b)
        common = r264_decide.pair_b(a, b)
        agree += (margin < 0) == (common > 0)
        touching_seen += margin == 0
        overlapping_seen += margin < 0
        apart_seen += margin > 0
        shift = (F(rng.randrange(-9, 9), 7), F(rng.randrange(-9, 9), 13))
        a2 = (a[0] + shift[0], a[1] + shift[1], a[2])
        b2 = (b[0] + shift[0], b[1] + shift[1], b[2])
        quarter = lambda t: t if t == 1 else (1 + t) / (1 - t)  # noqa: E731
        a3 = (a2[0], a2[1], quarter(a2[2]))
        invariant += r264_decide.pair_a(a3, b2)[0] == margin and r264_decide.pair_b(a3, b2) == common
        if a[:2] == b[:2]:
            closed += 1
            passed_over += 1
            continue
        num, den, _ = r264_sat.pair_factor(r264_sat.int_square(*a), r264_sat.int_square(*b))
        r = F(num, den)
        at = (a[0] + r * (b[0] - a[0]), a[1] + r * (b[1] - a[1]), b[2])
        past = (a[0] + r * (1 - EPS) * (b[0] - a[0]), a[1] + r * (1 - EPS) * (b[1] - a[1]), b[2])
        closed += r264_decide.pair_a(a, at)[0] == 0 and r264_decide.pair_b(a, at) == 0
        passed_over += r264_decide.pair_a(a, past)[0] < 0 and r264_decide.pair_b(a, past) > 0
        expect_r = (r <= 1) == (margin >= 0)
        agree += 0 if expect_r else -trials
    expect("random pairs: A and B agree on every pair", agree == trials)
    expect("random pairs: translation and quarter turn change nothing", invariant == trials)
    expect("random pairs: closed by r, every pair touches by A and B", closed == trials)
    expect("random pairs: closed past r by 1e-30, every pair overlaps by A and B", passed_over == trials)
    expect("random pairs: touching, overlapping and apart all occur", touching_seen > 0 and min(overlapping_seen, apart_seen) > 100)


def wall_and_decision_checks() -> None:
    o = F(0)
    four = [(F(1, 2), F(1, 2), o), (F(3, 2), F(1, 2), o), (F(1, 2), F(3, 2), o), (F(3, 2), F(3, 2), F(1))]
    decision = r264_decide.decide(F(2), four, 1)
    expect("2 by 2: accepted", decision["verdict"] == "ACCEPT")
    expect("2 by 2: six touching pairs", decision["pairs"]["touching_count"] == 6)
    expect("2 by 2: eight wall contacts", len(decision["walls"]["contacts"]) == 8)
    expect("2 by 2: lambda* = 1", decision["contraction"]["lambda_star"] == "1")
    expect("2 by 2: no slack", decision["walls"]["slack_is_zero"])
    expect("2 by 2: tilt counts", decision["tilts"] == {"t_zero": 3, "t_plus_or_minus_one": 1, "other": 0})
    decision = r264_decide.decide(F(2) - EPS, four, 1)
    expect("2 by 2 in a box 1e-30 smaller: refused", decision["verdict"] == "REFUSE")
    expect("2 by 2 smaller box: four crossings by A", len(decision["walls"]["outside_by_a"]) == 4)
    expect("2 by 2 smaller box: four crossings by B", len(decision["walls"]["outside_by_b"]) == 4)
    turned = [(F(7, 10), F(7, 10), F(1, 2))]
    square = r264_sat.int_square(*turned[0])
    expect("3-4-5 square in its box: A clearances zero", r264_sat.wall_clearances(square, F(7, 5)) == (o, o, o, o))
    expect("3-4-5 square in its box: A signs zero", r264_sat.wall_signs(square, F(7, 5)) == (0, 0, 0, 0))
    polygon = r264_clip.corners(*turned[0])
    expect("3-4-5 square in its box: B clearances zero", r264_clip.wall_clearances(polygon, F(7, 5)) == (o, o, o, o))
    expect("3-4-5 square, box smaller: A right and top negative", r264_sat.wall_signs(square, F(7, 5) - EPS)[1] < 0 > r264_sat.wall_signs(square, F(7, 5) - EPS)[3])
    expect("3-4-5 square, box smaller: B right negative", r264_clip.wall_clearances(polygon, F(7, 5) - EPS)[1] == -EPS)
    expect("3-4-5 square moved left: A left negative", r264_sat.wall_signs(r264_sat.int_square(F(7, 10) - EPS, F(7, 10), F(1, 2)), F(7, 5))[0] < 0)
    # the mirror of the 3-4-5 square, t = -1/2, has the same half-extent
    mirrored = r264_sat.int_square(F(7, 10), F(7, 10), F(-1, 2))
    expect("mirrored 3-4-5 square: half-extent 7/10", r264_sat.half_extent(mirrored) == F(7, 10))
    expect("mirrored 3-4-5 square in its box: A signs zero", r264_sat.wall_signs(mirrored, F(7, 5)) == (0, 0, 0, 0))
    expect("mirrored 3-4-5 square in its box: A clearances zero", r264_sat.wall_clearances(mirrored, F(7, 5)) == (o, o, o, o))
    expect("mirrored 3-4-5 square in its box: B clearances zero", r264_clip.wall_clearances(r264_clip.corners(F(7, 10), F(7, 10), F(-1, 2)), F(7, 5)) == (o, o, o, o))
    # a square in the top left corner of a box of side 2: clearances 0, 1, 1, 0
    corner = r264_sat.int_square(F(1, 2), F(3, 2), o)
    signs = r264_sat.wall_signs(corner, F(2))
    expect("corner square: A signs left and top zero, right and bottom positive", signs[0] == 0 == signs[3] and signs[1] > 0 < signs[2])
    expect("corner square: A clearances", r264_sat.wall_clearances(corner, F(2)) == (o, F(1), F(1), o))
    expect("corner square: B clearances", r264_clip.wall_clearances(r264_clip.corners(F(1, 2), F(3, 2), o), F(2)) == (o, F(1), F(1), o))
    decision = r264_decide.decide(F(2), [(F(1, 2), F(7, 4), o), (F(3, 2), F(1, 2), o)], 1)
    expect("one square through the top wall: named by A and by B", decision["walls"]["outside_by_a"] == [[1, "top"]] == decision["walls"]["outside_by_b"])
    decision = r264_decide.decide(F(2), [(F(1, 2), F(1, 2), o), (F(-1, 4), F(3, 2), F(1))], 1)
    expect("one square through the left wall: named by A and by B", decision["walls"]["outside_by_a"] == [[2, "left"]] == decision["walls"]["outside_by_b"])
    # a broken method B must be caught as a disagreement, and a broken method A too
    overlapping = [(F(1, 2), F(1, 2), o), (F(5, 4), F(1, 2), o), (F(3), F(3), o)]
    keep_b = r264_clip.overlap_area
    r264_clip.overlap_area = lambda a, b: F(0)
    decision = r264_decide.decide(F(4), overlapping, 1)
    r264_clip.overlap_area = keep_b
    expect("method B blinded: a disagreement is reported", decision["verdict"] == "REFUSE" and decision["pairs"]["disagreements"] == [[1, 2]] and "the methods disagree on a pair" in decision["problems"])
    keep_a = r264_sat.pair_numerators
    r264_sat.pair_numerators = lambda a, b: ([1, 1, 1, 1], 1, [(1, 2)] * 4)
    decision = r264_decide.decide(F(4), overlapping, 1)
    r264_sat.pair_numerators = keep_a
    expect("method A blinded: a disagreement is reported", decision["verdict"] == "REFUSE" and decision["pairs"]["disagreements"] == [[1, 2]] and decision["pairs"]["overlapping_by_b"] == [[1, 2, "1/4"]])
    keep_w = r264_clip.wall_clearances
    r264_clip.wall_clearances = lambda a, side: (F(1), F(1), F(1), F(1))
    decision = r264_decide.decide(F(2), [(F(1, 2), F(7, 4), o)], 1)
    r264_clip.wall_clearances = keep_w
    expect("method B's walls blinded: refused, the difference reported", decision["verdict"] == "REFUSE" and "the methods disagree on a wall" in decision["problems"])
    # three squares in a row with gaps 1/4 and 3/4: lambda* = 4/5, S(lambda*) = 17/5
    row = [(F(1, 2), F(1, 2), o), (F(7, 4), F(1, 2), o), (F(7, 2), F(1, 2), o)]
    decision = r264_decide.decide(F(4), row, 1)
    expect("row of three: accepted", decision["verdict"] == "ACCEPT")
    expect("row of three: lambda* = 4/5", decision["contraction"]["lambda_star"] == "4/5")
    expect("row of three: binding pair 1, 2", decision["contraction"]["binding_pair"] == [1, 2])
    expect("row of three: contracted side 17/5", decision["contraction"]["side_at_lambda_star"] == "17/5")
    expect("row of three: least margin 1/4 at 1, 2", decision["pairs"]["least_margin"]["margin"] == "1/4" and decision["pairs"]["least_margin"]["pair"] == [1, 2])
    expect("row of three: extents", decision["walls"]["extent_x"] == "4" and decision["walls"]["extent_y"] == "1")
    lam, binding = r264_sat.contraction([r264_sat.int_square(*r) for r in row])
    expect("row of three: contraction() agrees", lam == F(4, 5) and binding == (0, 1))
    duplicate = [*four[:3], four[0]]
    decision = r264_decide.decide(F(2), duplicate, 1)
    expect("duplicate: refused", decision["verdict"] == "REFUSE")
    expect("duplicate: identical pair named", decision["pairs"]["identical"] == [[1, 4]])
    expect("duplicate: area 1 by B", decision["pairs"]["overlapping_by_b"] == [[1, 4, "1"]])
    expect("duplicate: overlap by A", decision["pairs"]["overlapping_by_a"] == [[1, 4]])
    # a tilted square inside a ring of eight upright squares: 3 by 3 with the middle turned
    ring = [(F(1, 2) + i, F(1, 2) + j, o) for i in range(3) for j in range(3) if (i, j) != (1, 1)]
    decision = r264_decide.decide(F(3), [*ring, (F(3, 2), F(3, 2), F(1, 2))], 2)
    expect("turned middle square: refused by both", decision["verdict"] == "REFUSE" and len(decision["pairs"]["overlapping_by_a"]) == 4 == len(decision["pairs"]["overlapping_by_b"]))
    expect("turned middle square: methods agree", decision["pairs"]["disagreements"] == [])
    decision = r264_decide.decide(F(3), [*ring, (F(3, 2), F(3, 2), F(1))], 2)
    expect("3 by 3 on two workers: accepted", decision["verdict"] == "ACCEPT" and decision["pairs"]["decided"] == 36)
    expect("3 by 3: 20 touching pairs", decision["pairs"]["touching_count"] == 20)
    expect("display: sci", r264_decide.sci(F(1, 3), 5) == "3.3333e-1" and r264_decide.sci(F(-25, 2), 3) == "-1.25e+1")
    expect("display: sci at a power of ten", r264_decide.sci(EPS, 3) == "1.00e-30" and r264_decide.sci(F(999, 1000), 3) == "9.99e-1")
    expect("display: fixed", r264_decide.fixed(F(50, 3), 4) == "16.6666" and r264_decide.fixed(F(-1, 8), 2) == "-0.12")


def main(argv: list[str]) -> int:
    reader_checks()
    pair_checks()
    closing_checks()
    wall_and_decision_checks()
    failures = [name for name, ok in RESULTS if not ok]
    summary = {"program": "r264_selftest.py", "python": sys.version.split()[0], "checks": len(RESULTS), "failures": failures}
    if len(argv) > 1:
        with open(argv[1], "w", encoding="ascii") as handle:
            json.dump(summary, handle, indent=1)
            handle.write("\n")
    for name in failures:
        print("FAILED", name)
    print(f"{'PASSED' if not failures else 'FAILED'} {len(RESULTS) - len(failures)} of {len(RESULTS)}")
    return 0 if not failures else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
