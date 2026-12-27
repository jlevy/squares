"""Decide a packing certificate exactly, with self-tests and controls.

Subcommands:

* ``selftest``: synthetic pairs and boxes with known answers, then random and adversarial
  pairs on which Method A (separating axes) and Method B (clipping area) must agree.
* ``verify FORMAT PATH``: decide one file (``evand``, ``bailey-json`` or ``center-basis``)
  at the side it states; ``--out`` writes the verdict as JSON.
* ``controls PATH``: decide mutants of an ``evand`` certificate that must be refused or
  accepted: the tightest pair closed to contact and 10^-60 past it, the box at the
  packing's extent and 10^-60 inside it, a duplicated square, a square pushed 10^-60
  through its nearest wall, and a basis 10^-60 off unit length.

Run with the project interpreter in isolated mode, e.g.::

    packing/.venv/bin/python -I s4n72_verify.py verify evand CERT --out OUT.json
"""

from __future__ import annotations

import argparse
import hashlib
import json
import random
import sys
import time
from fractions import Fraction
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import s4n72_geom as g  # noqa: E402

READERS = {
    "evand": g.read_evand_cert,
    "bailey-json": g.read_bailey_json,
    "center-basis": g.read_center_basis_yaml,
}


def sha256(path: str | Path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


# --------------------------------------------------------------------------- self-tests


def _sq(x, y, t=Fraction(0)) -> g.Square:
    return g.from_half_angle(Fraction(x), Fraction(y), Fraction(t))


def _pk(side, squares) -> g.Packing:
    return g.Packing(len(squares), Fraction(side), squares, "synthetic", "synthetic")


def selftest() -> dict:
    eps = Fraction(1, 10**30)
    cases = []

    def case(name, pk, expect_accept, expect_touch=None):
        v = g.decide(pk)
        ok = v.accepted == expect_accept
        if expect_touch is not None:
            ok = ok and (len(v.touching_a) == expect_touch)
        cases.append({"case": name, "accepted": v.accepted, "expected": expect_accept,
                      "touching": len(v.touching_a), "ok": ok})

    case("side by side, touching", _pk(2, [_sq("1/2", "1/2"), _sq("3/2", "1/2")]), True, 1)
    case("side by side, 1e-30 overlap",
         _pk(2, [_sq("1/2", "1/2"), _sq(Fraction(3, 2) - eps, Fraction(1, 2))]), False)
    case("diagonal corner contact", _pk(2, [_sq("1/2", "1/2"), _sq("3/2", "3/2")]), True, 1)
    case("identical squares", _pk(2, [_sq("1/2", "1/2"), _sq("1/2", "1/2")]), False)
    # t = 1/3 gives (c, s) = (4/5, 3/5); its leftmost corner is p + (-7/10, 1/10).
    case("3-4-5 corner on an edge", _pk(3, [_sq(1, 1), _sq("11/5", 1, "1/3")]), True, 1)
    case("3-4-5 corner 1e-30 inside the edge",
         _pk(3, [_sq(1, 1), _sq(Fraction(11, 5) - eps, 1, Fraction(1, 3))]), False)
    case("3-4-5 corner 1e-30 clear of the edge",
         _pk(3, [_sq(1, 1), _sq(Fraction(11, 5) + eps, 1, Fraction(1, 3))]), True, 0)
    case("square 1e-40 through the left wall",
         _pk(2, [_sq(Fraction(1, 2) - Fraction(1, 10**40), Fraction(1, 2))]), False)
    case("square exactly at the corner", _pk(1, [_sq("1/2", "1/2")]), True)
    case("box 1e-40 too small", _pk(Fraction(1) - Fraction(1, 10**40), [_sq("1/2", "1/2")]), False)
    nonunit = g.Square(Fraction(1), Fraction(1), Fraction(1), Fraction(1, 10**30))
    case("basis 1e-30 off unit", _pk(2, [nonunit]), False)
    # Two equal tilted squares sliding along a shared edge: contact along a segment.
    p = _sq(2, 2, "1/3")
    q = g.Square(p.x + p.c, p.y + p.s, p.c, p.s)  # moved by one edge vector e
    case("tilted squares sharing an edge", _pk(5, [p, q]), True, 1)
    q2 = g.Square(p.x + p.c - eps * p.c, p.y + p.s - eps * p.s, p.c, p.s)
    case("tilted squares sharing an edge, 1e-30 overlap", _pk(5, [p, q2]), False)

    # Random and adversarial pairs: A and B must agree on every one.
    rng = random.Random(20261227)
    agree = 0
    disagree = []
    kinds = {"random": 0, "contact": 0, "past contact": 0, "clear": 0}
    outcomes: dict[str, int] = {}
    for trial in range(3000):
        tp = Fraction(rng.randint(-40, 40), rng.randint(1, 40))
        tq = Fraction(rng.randint(-40, 40), rng.randint(1, 40))
        a = _sq(0, 0, tp)
        b = _sq(Fraction(rng.randint(-1600, 1600), 1000), Fraction(rng.randint(-1600, 1600), 1000), tq)
        tests = [("random", b)]
        sep, which = g.sat_separation(a, b)
        ux, uy = g.normals(a, b)[which]
        sign = 1 if ux * (b.x - a.x) + uy * (b.y - a.y) >= 0 else -1
        for label, extra in (("contact", Fraction(0)), ("past contact", eps), ("clear", -eps)):
            shift = sep + extra
            tests.append((label, g.Square(b.x - sign * shift * ux, b.y - sign * shift * uy, b.c, b.s)))
        for label, bb in tests:
            kinds[label] += 1
            s_a, _ = g.sat_separation(a, bb)
            area = g.clip_area(a, bb)
            outcome = "touching" if s_a == 0 else ("overlapping" if s_a < 0 else "apart")
            outcomes[f"{label}: {outcome}"] = outcomes.get(f"{label}: {outcome}", 0) + 1
            if (s_a >= 0) == (area == 0):
                agree += 1
            else:
                disagree.append({"trial": trial, "kind": label, "sep": float(s_a), "area": float(area)})
    return {
        "cases": cases,
        "cases_ok": sum(c["ok"] for c in cases),
        "cases_total": len(cases),
        "pair_agreement": {"agree": agree, "disagree": len(disagree), "kinds": kinds,
                            "outcomes": dict(sorted(outcomes.items())), "examples": disagree[:5]},
        "all_ok": all(c["ok"] for c in cases) and not disagree,
    }


# --------------------------------------------------------------------------- controls


def controls(path: str) -> dict:
    pk = g.read_evand_cert(path)
    base = g.decide(pk)
    i, j = base.min_sep_pair
    sep = base.min_sep
    p, q = pk.squares[i], pk.squares[j]
    ux, uy = g.normals(p, q)[base.min_sep_normal]
    sign = 1 if ux * (q.x - p.x) + uy * (q.y - p.y) >= 0 else -1
    tiny = Fraction(1, 10**60)
    out = []

    def run(name, squares, side, expect):
        mutant = g.Packing(len(squares), side, squares, "control", "control")
        v = g.decide(mutant)
        out.append({"control": name, "expected_accept": expect, "accepted": v.accepted,
                    "least_separation": float(v.min_sep), "least_wall": float(v.min_wall),
                    "as_expected": v.accepted == expect})

    def moved(shift):
        sq = list(pk.squares)
        sq[j] = g.Square(q.x - sign * shift * ux, q.y - sign * shift * uy, q.c, q.s, q.t)
        return sq

    run("unchanged", list(pk.squares), pk.side, True)
    run("tightest pair closed to exact contact", moved(sep), pk.side, True)
    run("tightest pair 1e-60 past contact", moved(sep + tiny), pk.side, False)
    lo_x, hi_x = base.extent_x
    lo_y, hi_y = base.extent_y
    shifted = [g.Square(s.x - lo_x, s.y - lo_y, s.c, s.s, s.t) for s in pk.squares]
    extent = max(hi_x - lo_x, hi_y - lo_y)
    run("box at the packing's extent", shifted, extent, True)
    run("box 1e-60 inside the packing's extent", shifted, extent - tiny, False)
    dup = list(pk.squares)
    dup[-1] = dup[0]
    run("last square replaced by the first", dup, pk.side, False)
    k, wall = base.min_wall_at
    push = base.min_wall + tiny
    s0 = pk.squares[k]
    dx = {"left": -push, "right": push}.get(wall, Fraction(0))
    dy = {"bottom": -push, "top": push}.get(wall, Fraction(0))
    pushed = list(pk.squares)
    pushed[k] = g.Square(s0.x + dx, s0.y + dy, s0.c, s0.s, s0.t)
    run(f"square {k} pushed 1e-60 through the {wall} wall", pushed, pk.side, False)
    bent = list(pk.squares)
    s1 = pk.squares[1]
    bent[1] = g.Square(s1.x, s1.y, s1.c + tiny, s1.s)
    run("square 1 basis 1e-60 off unit length", bent, pk.side, False)
    return {
        "certificate": path,
        "sha256": sha256(path),
        "tightest_pair_0based": [i, j],
        "tightest_separation": g.fstr(sep),
        "controls": out,
        "all_as_expected": all(c["as_expected"] for c in out),
    }


# --------------------------------------------------------------------------- main


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("selftest")
    v = sub.add_parser("verify")
    v.add_argument("format", choices=sorted(READERS))
    v.add_argument("path")
    v.add_argument("--no-clip", action="store_true", help="skip Method B")
    v.add_argument("--out")
    c = sub.add_parser("controls")
    c.add_argument("path")
    c.add_argument("--out")
    args = ap.parse_args()
    t0 = time.process_time()
    if args.cmd == "selftest":
        result = selftest()
    elif args.cmd == "verify":
        pk = READERS[args.format](args.path)
        verdict = g.decide(pk, method_b=not args.no_clip)
        i, j = verdict.min_sep_pair
        result = {
            "file": args.path,
            "sha256": sha256(args.path),
            "form": pk.form,
            "header_comments": pk.notes,
            **verdict.summary(),
            "least_pair_euclidean_distance_float": float(g.dist2_disjoint(pk.squares[i], pk.squares[j])) ** 0.5
            if verdict.min_sep >= 0
            else None,
        }
    else:
        result = controls(args.path)
    result["cpu_seconds"] = round(time.process_time() - t0, 2)
    text = json.dumps(result, indent=1)
    if getattr(args, "out", None):
        Path(args.out).write_text(text + "\n", encoding="utf-8")
    print(text)


if __name__ == "__main__":
    main()
