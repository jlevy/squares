"""Lane r1198: self-tests of the clean-room checker on synthetic inputs (K0a to K0e).

usage: r1198_selftest.py OUT_JSON SCRATCH_DIR

Nothing here reads the subject. Standard library only; run with ``-I``.
"""

from __future__ import annotations

import json
import os
import random
import sys
from fractions import Fraction as Fr

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import r1198_exact as ex  # noqa: E402

E40 = Fr(1, 10**40)
RESULTS: list[dict] = []


def record(test_id: str, name: str, ok: bool, detail: str = "") -> None:
    RESULTS.append({"id": test_id, "name": name, "ok": bool(ok), "detail": detail})


def cd(cx, cy, ux=1, uy=0) -> ex.Square:  # noqa: ANN001
    return ex.Square.from_centre_direction(Fr(cx), Fr(cy), Fr(ux), Fr(uy))


def pack(side, squares, n=None) -> ex.Packing:  # noqa: ANN001
    return ex.Packing(len(squares) if n is None else n, Fr(side), list(squares), "synthetic")


def summary(r: dict) -> str:
    return (
        f"{r['verdict']} {r['failures']} A={r['method_a']} B={r['method_b']} "
        f"walls={r['walls']['negative']}/{r['walls']['zero']}"
    )


def expect_valid(test_id: str, name: str, p: ex.Packing, touching: int, wall_contacts: int) -> None:
    r = ex.decide(p, len(p.squares))
    ok = (
        r["verdict"] == "VALID"
        and r["method_a"]["touching"] == touching
        and r["method_a"]["overlap"] == 0
        and r["method_b"]["clip_positive"] == 0
        and r["walls"]["zero"] == wall_contacts
    )
    record(test_id, name, ok, summary(r))


def expect_refused(test_id: str, name: str, p: ex.Packing, failure: str, n: int | None = None, pair=None) -> None:  # noqa: ANN001
    r = ex.decide(p, len(p.squares) if n is None else n)
    ok = r["verdict"] == "REFUSED" and failure in r["failures"]
    if failure == "overlap":
        ok = ok and r["method_a"]["overlap"] >= 1 and r["method_b"]["clip_positive"] == r["method_a"]["overlap"]
        if pair is not None:
            ok = ok and list(pair) in [x[:2] for x in r["overlaps_a_first"]]
            ok = ok and list(pair) in [x[:2] for x in r["overlaps_b_first"]]
    if failure == "wall":
        ok = ok and r["walls"]["negative"] >= 1
    record(test_id, name, ok, summary(r))


# ------------------------------------------------------------------ K0a, K0b

T345 = (Fr(3, 5), Fr(4, 5))


def grid() -> list[ex.Square]:
    return [cd(Fr(1, 2), Fr(1, 2)), cd(Fr(3, 2), Fr(1, 2)), cd(Fr(1, 2), Fr(3, 2)), cd(Fr(3, 2), Fr(3, 2))]


def corner_on_edge() -> list[ex.Square]:
    return [cd(Fr(3, 2), Fr(1, 2)), cd(Fr(7, 5), Fr(17, 10), *T345)]


def k0a() -> None:
    expect_valid("K0a", "grid 2 by 2 in side 2: six touching pairs, eight wall contacts", pack(2, grid()), 6, 8)
    expect_valid("K0a", "3-4-5 square corner on an edge, side 12/5", pack(Fr(12, 5), corner_on_edge()), 1, 2)
    expect_valid("K0a", "corner to corner, side 2", pack(2, [cd(Fr(1, 2), Fr(1, 2)), cd(Fr(3, 2), Fr(3, 2))]), 1, 4)
    expect_valid("K0a", "one 3-4-5 square with a corner on each wall, side 7/5", pack(Fr(7, 5), [cd(Fr(7, 10), Fr(7, 10), *T345)]), 0, 4)
    loose = pack(Fr(12, 5), [cd(Fr(3, 5), Fr(3, 5)), cd(Fr(9, 5), Fr(3, 5))])
    r = ex.decide(loose, 2)
    ok = r["verdict"] == "VALID" and r["lambda_star"] == "5/6" and r["contracted_side"] == "2"
    record("K0a", "contraction to first contact of a loose pair: lambda* = 5/6, side 2", ok, f"{r['lambda_star']} {r['contracted_side']}")
    r = ex.decide(pack(2, grid()), 4)
    record("K0a", "contraction of the touching grid: lambda* = 1", r["lambda_star"] == "1", str(r["lambda_star"]))
    # the corner form of the same grid, listed clockwise and counter-clockwise
    for name, order in (("counter-clockwise", (0, 1, 2, 3)), ("clockwise", (0, 3, 2, 1)), ("rotated start", (2, 3, 0, 1))):
        sq = [ex.Square([s.corners[k] for k in order]) for s in grid()]
        expect_valid("K0a", f"grid in corner form, corners listed {name}", pack(2, sq), 6, 8)


def k0b() -> None:
    g = grid()
    g[1] = g[1].translated(-E40, Fr(0))
    expect_refused("K0b", "grid, square 2 moved 1e-40 into square 1", pack(2, g), "overlap", pair=(1, 2))
    expect_refused("K0b", "grid, side lowered by 1e-40", pack(2 - E40, grid()), "wall")
    g = grid()
    g[3] = ex.Square(list(g[0].corners))
    expect_refused("K0b", "grid, square 4 a copy of square 1", pack(2, g), "overlap", pair=(1, 4))
    g = grid()
    g[0] = g[0].translated(-E40, Fr(0))
    expect_refused("K0b", "grid, square 1 moved 1e-40 through the left wall", pack(2, g), "wall")
    c = corner_on_edge()
    c[1] = c[1].translated(Fr(0), -E40)
    expect_refused("K0b", "3-4-5 square moved 1e-40 into the edge", pack(Fr(12, 5), c), "overlap", pair=(1, 2))
    c = corner_on_edge()
    c[1] = c[1].translated(Fr(0), E40)
    r = ex.decide(pack(Fr(12, 5) + E40, c), 2)
    ok = r["verdict"] == "VALID" and r["method_a"]["strict"] == 1 and r["least_positive_margin"][0] == "1.00000000e-40"
    record("K0b", "3-4-5 square moved 1e-40 away: strict, margin exactly 1e-40", ok, str(r["least_positive_margin"]))
    d = [cd(Fr(1, 2), Fr(1, 2)), cd(Fr(3, 2) - E40, Fr(3, 2) - E40)]
    expect_refused("K0b", "corner to corner, moved 1e-40 along the diagonal", pack(2, d), "overlap", pair=(1, 2))


# ------------------------------------------------------------------ K0c


def k0c() -> None:
    for f, word in ((1 + E40, "larger"), (1 - E40, "smaller")):
        g = grid()
        g[0] = ex.Square.from_centre_direction(Fr(1, 2), Fr(1, 2), f, Fr(0))
        r = ex.decide(pack(2, g), 4)
        nu = r["not_unit"][0] if r["not_unit"] else {}
        ok = r["verdict"] == "REFUSED" and "shape" in r["failures"] and nu.get("larger_than_unit") == (word == "larger")
        record("K0c", f"centre-direction form, direction scaled {word} by 1e-40", ok, summary(r))
        g = grid()
        g[0] = ex.Square(list(g[0].corners)).scaled_about_centre(f)
        r = ex.decide(pack(2, g), 4)
        nu = r["not_unit"][0] if r["not_unit"] else {}
        ok = r["verdict"] == "REFUSED" and "shape" in r["failures"] and nu.get("larger_than_unit") == (word == "larger")
        record("K0c", f"corner form, corners scaled {word} by 1e-40", ok, summary(r))
    g = grid()
    g[0] = g[0].with_corner_moved(2, E40, Fr(0))
    r = ex.decide(pack(2, g), 4)
    ok = r["verdict"] == "REFUSED" and "shape" in r["failures"] and r["not_unit"][0]["parallelogram"] is False
    record("K0c", "corner form, one corner moved 1e-40: not a parallelogram", ok, summary(r))
    rect = ex.Square([(Fr(0), Fr(0)), (Fr(1), Fr(0)), (Fr(1), 1 - E40), (Fr(0), 1 - E40)])
    r = ex.decide(pack(2, [rect]), 1)
    ok = r["verdict"] == "REFUSED" and r["failures"] == ["shape"] and r["not_unit"][0]["is_a_square"] is False
    record("K0c", "corner form, a 1 by (1 - 1e-40) rectangle", ok, summary(r))
    rhomb = ex.Square([(Fr(0), Fr(0)), (Fr(1), Fr(0)), (Fr(8, 5), Fr(4, 5)), (Fr(3, 5), Fr(4, 5))])
    r = ex.decide(pack(3, [rhomb]), 1)
    ok = r["verdict"] == "REFUSED" and r["failures"] == ["shape"] and r["not_unit"][0]["perpendicular"] is False
    record("K0c", "corner form, a unit rhombus that is not a square", ok, summary(r))
    r = ex.decide(pack(2, grid(), n=5), 4)
    record("K0c", "declared count 5 with four squares", r["failures"] == ["count"], summary(r))
    r = ex.decide(pack(2, grid()), 5)
    record("K0c", "expected count 5 with four squares", r["failures"] == ["count"], summary(r))


# ------------------------------------------------------------------ K0d


def pythagorean(rng: random.Random) -> tuple[Fr, Fr]:
    t = Fr(rng.randint(-40, 40), rng.randint(1, 40))
    return (1 - t * t) / (1 + t * t), 2 * t / (1 + t * t)


def k0d() -> None:
    rng = random.Random(1198)
    counts = {"strict": 0, "touching": 0, "overlap": 0}
    bad = 0
    for _ in range(2000):
        a = cd(Fr(rng.randint(0, 3000), 1000), Fr(rng.randint(0, 3000), 1000), *pythagorean(rng))
        b = cd(Fr(rng.randint(0, 3000), 1000), Fr(rng.randint(0, 3000), 1000), *pythagorean(rng))
        ra, rb = ex.sat_pair(a, b), ex.clip_pair(a, b)
        counts[ra["status"]] += 1
        if (ra["status"] == "overlap") != (rb["area2"] > 0):
            bad += 1
    record("K0d", "2,000 random pairs: methods A and B agree", bad == 0 and counts["overlap"] > 200 and counts["strict"] > 200, f"{counts} disagreements={bad}")

    wrong = {"touching": 0, "in": 0, "out": 0}
    clipped_touching = 0
    for k in range(200):
        ux, uy = pythagorean(rng)
        vx, vy = -uy, ux
        cx, cy = Fr(rng.randint(0, 3000), 1000), Fr(rng.randint(0, 3000), 1000)
        a = cd(cx, cy, ux, uy)
        s = Fr(rng.randint(-499, 499), 1000)
        if k % 2 == 0:  # edge to edge, same direction, offset along the edge
            s2 = Fr(rng.randint(-999, 999), 1000)
            b = cd(cx + ux + s2 * vx, cy + uy + s2 * vy, ux, uy)
        else:  # a corner of b on the edge of a that faces +u, at lateral position s
            wx, wy = pythagorean(rng)
            b0 = cd(Fr(0), Fr(0), wx, wy)
            proj = [ux * x + uy * y for x, y in b0.corners]
            lowest = b0.corners[proj.index(min(proj))]
            if proj.count(min(proj)) != 1:
                b = cd(cx + ux, cy + uy, ux, uy)
            else:
                tx, ty = cx + ux / 2 + s * vx, cy + uy / 2 + s * vy
                b = b0.translated(tx - lowest[0], ty - lowest[1])
        for name, shift in (("touching", Fr(0)), ("in", -E40), ("out", E40)):
            bb = b.translated(shift * ux, shift * uy)
            ra, rb = ex.sat_pair(a, bb), ex.clip_pair(a, bb)
            want = {"touching": "touching", "in": "overlap", "out": "strict"}[name]
            good = ra["status"] == want and (rb["area2"] > 0) == (want == "overlap")
            if name == "out":
                good = good and ra["margin"] is not None and ra["margin"] >= E40
            if not good:
                wrong[name] += 1
            if name == "touching" and rb["route"] == "clip":
                clipped_touching += 1
    record("K0d", "200 built pairs: touching, 1e-40 in (overlap), 1e-40 out (strict)", not any(wrong.values()), str(wrong))
    record("K0d", "method B reached its clipping route on built touching pairs and found area 0", clipped_touching >= 50, f"clipped={clipped_touching}")


# ------------------------------------------------------------------ K0e

GOOD_JSON = {"n": 1, "side": "2", "square_size": "1", "squares": [["1/2", "1/2", "1", "0"]]}

GOOD_YAML = """softschema:
  contract: packing.squares:Witness/v2
  envelope: witness
witness:
  id: W-test
  n: 1
  side: 2/1
  square_size: '1'
  representation: corners
  scalar:
    kind: rational
  coordinates:
    origin: lower-left
    axes: x-right-y-up
  squares:
  - id: square-1
    corners:
    - - '1'
      - '1'
    - - '0'
      - '1'
    - - '0'
      - '0'
    - - '1'
      - 0/3
"""


def refuses(fn, text: str) -> tuple[bool, str]:  # noqa: ANN001
    try:
        fn(text)
    except ex.ReaderError as exc:
        return True, str(exc)[:70]
    return False, "accepted"


def k0e() -> None:
    p = ex.parse_exact_json(json.dumps(GOOD_JSON))
    r = ex.decide(p, 1)
    record("K0e", "the good JSON is read and decided", r["verdict"] == "VALID" and r["walls"]["zero"] == 2, summary(r))
    p = ex.parse_witness_yaml(GOOD_YAML)
    r = ex.decide(p, 1)
    record("K0e", "the good YAML is read and decided", r["verdict"] == "VALID" and r["walls"]["zero"] == 2, summary(r))

    def j(**kw) -> str:  # noqa: ANN003
        d = dict(GOOD_JSON)
        d.update(kw)
        return json.dumps(d)

    cases = [
        ("JSON zero denominator", ex.parse_exact_json, j(side="2/0")),
        ("JSON NaN", ex.parse_exact_json, '{"n": 1, "side": NaN, "square_size": "1", "squares": []}'),
        ("JSON missing coordinate", ex.parse_exact_json, j(squares=[["1/2", "1/2", "1"]])),
        ("JSON non-positive side", ex.parse_exact_json, j(side="0")),
        ("JSON negative side", ex.parse_exact_json, j(side="-2")),
        ("JSON exponent text", ex.parse_exact_json, j(squares=[["5e-1", "1/2", "1", "0"]])),
        ("JSON unknown key", ex.parse_exact_json, j(tolerance="1e-9")),
        ("JSON duplicate key", ex.parse_exact_json, '{"n": 1, "n": 1, "side": "2", "square_size": "1", "squares": []}'),
        ("JSON square_size not 1", ex.parse_exact_json, j(square_size="2")),
        ("JSON zero direction", ex.parse_exact_json, j(squares=[["1/2", "1/2", "0", "0"]])),
        ("YAML zero denominator", ex.parse_witness_yaml, GOOD_YAML.replace("0/3", "3/0")),
        ("YAML NaN", ex.parse_witness_yaml, GOOD_YAML.replace("0/3", ".nan")),
        ("YAML three corners", ex.parse_witness_yaml, GOOD_YAML.replace("    - - '1'\n      - 0/3\n", "")),
        ("YAML missing second coordinate", ex.parse_witness_yaml, GOOD_YAML.replace("      - 0/3\n", "")),
        ("YAML unexpected header line", ex.parse_witness_yaml, GOOD_YAML.replace("  n: 1\n", "  n: 1\n  tolerance: 1e-9\n")),
        ("YAML second side", ex.parse_witness_yaml, GOOD_YAML.replace("  square_size", "  side: 3\n  square_size")),
        ("YAML wrong representation", ex.parse_witness_yaml, GOOD_YAML.replace("corners\n", "center-basis\n")),
        ("YAML square id out of sequence", ex.parse_witness_yaml, GOOD_YAML.replace("square-1", "square-2")),
        ("YAML non-positive side", ex.parse_witness_yaml, GOOD_YAML.replace("side: 2/1", "side: 0")),
        ("YAML degenerate square", ex.parse_witness_yaml, GOOD_YAML.replace("- - '0'\n      - '1'", "- - '1'\n      - '1'")),
    ]
    for name, fn, text in cases:
        ok, detail = refuses(fn, text)
        record("K0e", name + " is refused by the reader", ok, detail)
    p = ex.parse_exact_json(j(n=2))
    r = ex.decide(p, 1)
    record("K0e", "JSON count that differs from the number of squares", r["failures"] == ["count"], summary(r))
    p = ex.parse_exact_json(json.dumps({"n": 1, "side": 2.5, "square_size": "1", "squares": [[0.5, "1/2", "1", "0"]]}))
    record("K0e", "a JSON number 2.5 is read as 5/2 from its text", p.side == Fr(5, 2) and p.squares[0].centre == (Fr(1, 2), Fr(1, 2)), ex.frac_str(p.side))


def k0f() -> None:
    record("K0f", "dec_ceil", ex.dec_ceil(Fr(123456, 100000), 3) == "1.235" and ex.dec_ceil(Fr(1234, 1000), 3) == "1.234", "")
    record("K0f", "dec_floor", ex.dec_floor(Fr(123456, 100000), 3) == "1.234" and ex.dec_floor(Fr(-1, 3), 3) == "-0.334", "")
    record("K0f", "sci", ex.sci(Fr(1, 10**58)) == "1.00000000e-58" and ex.sci(Fr(-12345, 10)) == "-1.23450000e+3" and ex.sci(Fr(0)) == "0", "")
    p = pack(2, grid())
    q = pack(2, [ex.Square([s.corners[k] for k in (2, 1, 0, 3)]) for s in grid()])
    c = ex.compare_forms(p, q)
    record("K0f", "compare_forms: the same squares listed otherwise are the same packing", c["same_packing_exactly"] and c["same_order"], "")
    q2 = pack(2, list(reversed(q.squares)))
    c = ex.compare_forms(p, q2)
    record("K0f", "compare_forms: reversed order is the same multiset, not the same order", c["same_packing_exactly"] and not c["same_order"], "")
    g = grid()
    g[2] = g[2].translated(E40, Fr(0))
    c = ex.compare_forms(p, pack(2, g))
    record("K0f", "compare_forms: one square moved 1e-40 is a different packing", not c["same_packing_exactly"] and c["squares_differing_by_index"] == 1, str(c["first_differences"]))
    c = ex.compare_forms(p, pack(2 + E40, grid()))
    record("K0f", "compare_forms: a side changed by 1e-40 is a different packing", not c["same_packing_exactly"] and not c["same_side"], "")


def k0g(scratch: str) -> None:
    """The check and controls programs end to end on a synthetic pair of files."""
    import contextlib
    import io

    import r1198_check
    import r1198_controls

    rows = [(Fr(1, 2), Fr(1, 2), Fr(1), Fr(0)), (Fr(8, 5), Fr(1, 2), Fr(1), Fr(0)), (Fr(43, 10), Fr(43, 10), *T345)]
    doc = {"n": 3, "side": "5", "square_size": "1", "format": "synthetic", "squares": [[ex.frac_str(v) for v in r] for r in rows]}
    jpath, ypath = os.path.join(scratch, "synthetic_exact.json"), os.path.join(scratch, "synthetic_witness.yaml")
    with open(jpath, "w", encoding="ascii") as fh:
        json.dump(doc, fh)
    head = GOOD_YAML.split("  squares:\n")[0].replace("n: 1", "n: 3").replace("side: 2/1", "side: 5")
    lines = [head + "  squares:"]
    for k, r in enumerate(rows, 1):
        s = ex.Square.from_centre_direction(*r)
        lines.append(f"  - id: square-{k}\n    corners:")
        for x, y in (s.corners[2], s.corners[1], s.corners[0], s.corners[3]):
            lines.append(f"    - - {ex.frac_str(x)}\n      - '{ex.frac_str(y)}'")
    with open(ypath, "w", encoding="ascii") as fh:
        fh.write("\n".join(lines) + "\n")
    args = ["x", jpath, ypath, "3", "5.000000000000"]
    sink = io.StringIO()
    with contextlib.redirect_stdout(sink):
        rc_check = r1198_check.main([*args, os.path.join(scratch, "synthetic-check.json")])
        rc_controls = r1198_controls.main([*args, os.path.join(scratch, "synthetic-controls.json")])
    with open(os.path.join(scratch, "synthetic-check.json"), encoding="ascii") as fh:
        chk = json.load(fh)
    with open(os.path.join(scratch, "synthetic-controls.json"), encoding="ascii") as fh:
        ctl = json.load(fh)
    ok = rc_check == 0 and chk["verdict"] == "VALID" and chk["forms_compared"]["same_packing_exactly"] and chk["forms_compared"]["same_order"]
    record("K0g", "check program on synthetic files: VALID, both forms the same packing", ok, f"rc={rc_check} {chk['forms_compared']['same_packing_exactly']}")
    ok = rc_controls == 0 and ctl["unexpected"] == 0 and ctl["as_expected"] >= 40
    record("K0g", "controls program on synthetic files: nothing unexpected", ok, f"rc={rc_controls} records={ctl['records']} as_expected={ctl['as_expected']} probes={ctl['probes']} unexpected={ctl['unexpected']}")
    refused = [r for r in ctl["controls"] if r.get("kind") == "must-refuse"]
    ok = len(refused) >= 20 and all(r["observed"]["verdict"] == "REFUSED" for r in refused if "observed" in r)
    record("K0g", "every must-refuse control on the synthetic files was refused", ok, f"must-refuse={len(refused)}")


def main(argv: list[str]) -> int:
    for fn in (k0a, k0b, k0c, k0d, k0e, k0f):
        fn()
    k0g(argv[2])
    passed = sum(1 for r in RESULTS if r["ok"])
    out = {"lane": "r1198", "tests": len(RESULTS), "passed": passed, "results": RESULTS}
    with open(argv[1], "w", encoding="ascii") as fh:
        json.dump(out, fh, indent=1)
        fh.write("\n")
    for r in RESULTS:
        if not r["ok"]:
            print("FAIL", r["id"], r["name"], r["detail"])
    print(f"SELFTEST {passed}/{len(RESULTS)}")
    return 0 if passed == len(RESULTS) else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
