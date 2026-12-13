"""Lane r1223: synthetic tests of the deciders, on inputs whose answers are known.

Standard library only; run with `-I` from outside the source directory:

    python -I r1223_selftest.py [--write-inputs DIR]

`--write-inputs` writes the two hand-built inputs (four squares in a 2 x 2 grid, and the
five-square packing with a tilted middle square) so that the proposer can be run on the
grid once; its hint is kept as `data/selftest-grid4-hint.json`.
"""

from __future__ import annotations

import json
import random
import sys
import tempfile
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import r1223_foc as foc  # noqa: E402
import r1223_geometry as geometry  # noqa: E402
import r1223_inner as inner  # noqa: E402
import r1223_root as root  # noqa: E402
from r1223_model import QA, Iv, Model, Poly, Span  # noqa: E402

RESULTS: list[tuple[str, bool]] = []


def check(name: str, ok: bool) -> None:
    RESULTS.append((name, bool(ok)))
    print(("PASS " if ok else "FAIL ") + name)


def grid4() -> dict:
    """Four unit squares in [0, 2]^2; the side is fixed by the face row of squares 0 and 1
    and repeated by that of squares 0 and 2 (an exact dependency). The wall contacts are
    identities of the parametrization (a square at L - 1/2 touches the far wall)."""
    terms = [[-1, 1], [-1, 1], [0, -1], [-1, 1], [-1, 1], [0, -1], [0, -1], [0, -1]]
    return {
        "n": 4, "frames": [0, 0, 0, 0], "terms": terms,
        "walls": [], "pairs": [[0, 1, 0, 1, 1, 0], [0, 2, 1, 1, 1, 0]],
        "scale": 10**40, "other": [None], "root": [2 * 10**40 + 7], "stationary": False,
    }


def five() -> dict:
    """The five-square packing: corner squares and a middle square near 45 degrees, centred
    input, stationary (the side is the minimum over the middle angle)."""
    corner_terms = [
        [[-1, 1, 1, -1], [-1, 1, 1, -1]],
        [[-1, -1, 1, 1], [-1, 1, 1, -1]],
        [[-1, 1, 1, -1], [-1, -1, 1, 1]],
        [[-1, -1, 1, 1], [-1, -1, 1, 1]],
    ]
    terms = [t for pair in corner_terms for t in pair] + [[-1, 0, 1, 0], [-1, 0, 1, 0]]
    t = Fraction(41421356237309504880168872420969807856967, 10**41)
    L = Fraction(27071067811865475244008443621048490392848, 10**40)
    scale = 10**40
    return {
        "n": 5, "frames": [0, 0, 0, 0, 1], "terms": terms, "centered": True, "pivot": 0,
        "walls": [], "pairs": [[4, 0, 0, -1, 1, -1], [4, 3, 0, 1, 1, -1], [4, 1, 1, -1, 1, -1], [4, 2, 1, 1, 1, -1]],
        "scale": scale, "other": [None, None], "root": [int(L * scale), int(t * scale), 0], "stationary": True,
    }


def test_intervals() -> None:
    rng = random.Random(1223)
    ok = True
    for _ in range(300):
        a = Fraction(rng.randint(-10**30, 10**30), rng.randint(1, 10**25))
        b = Fraction(rng.randint(-10**30, 10**30), rng.randint(1, 10**25))
        ia, ib = Iv.of(a), Iv.of(b)
        for val, iv in ((a + b, ia + ib), (a - b, ia - ib), (a * b, ia * ib), (a * a, ia.sq())):
            ok &= iv.lo_f() <= val <= iv.hi_f()
        if b != 0:
            q = ia / ib
            ok &= q.lo_f() <= a / b <= q.hi_f()
    check("intervals enclose +, -, *, /, square of 300 random rational pairs", ok)


def test_poly_span() -> None:
    x, y = Poly.var(0), Poly.var(1)
    p = x * x * y + x * 3 - 2
    dp = p.deriv(0)
    ok = (dp - (x * y * 2 + 3)).is_zero()
    vals = {0: Fraction(3, 7), 1: Fraction(-5, 2)}
    ok &= p.eval(vals) == Fraction(3, 7) ** 2 * Fraction(-5, 2) + Fraction(9, 7) - 2
    sp = Span([p, x * y - 1, p * 2 - (x * y - 1) * 3])
    ok &= sp.rank == 2 and [i for i, _ in sp.dependent] == [2]
    ok &= sp.contains(p * 5 + (x * y - 1) * 7) and not sp.contains(x)
    check("polynomial derivative, evaluation and exact span membership", ok)


def test_qalpha() -> None:
    p = [Fraction(-2), Fraction(0), Fraction(1)]  # L^2 - 2
    r = QA([0, 1], p)
    ok = (r * r - 2).is_zero() and not (r * r - 3).is_zero()
    s3 = QA([1, 1], p)  # 1 + sqrt 2
    ok &= (s3 * s3 - r * 2 - 3).is_zero()
    check("arithmetic in Q[L]/(L^2 - 2)", ok)


def test_krawczyk() -> None:
    x = Poly.var(0)
    eqs = [x * x - 2]
    J = root.jacobian(eqs, 1)
    good = root.krawczyk(eqs, J, [Fraction(141421356237, 10**11)], Fraction(1, 10**8))
    lo, hi = good["box"][0].lo_f(), good["box"][0].hi_f()
    ok1 = good["ok"] and lo * lo < 2 < hi * hi
    bad = root.krawczyk(eqs, J, [Fraction(13, 10)], Fraction(1, 10**8))
    check("Krawczyk proves the root of x^2 - 2 near 1.41421356237", ok1)
    check("Krawczyk refuses a box at 1.3 that holds no root", not bad["ok"])


def test_grid(tmp: Path) -> None:
    path = tmp / "grid4.json"
    path.write_text(json.dumps(grid4()))
    model = Model(path)
    r = root.decide(model)
    L = r["box"][0]
    check("grid: Krawczyk proves the side 2 (a face row and its exact duplicate)",
          r["krawczyk_ok"] and L.lo_f() <= 2 <= L.hi_f() and len(r["dependent_rows"]) == 1)
    dec = geometry.decide(model, r["box"])
    check("grid: geometry decides a packing with 4 face contacts and 8 wall contacts",
          not dec.refusals and len(dec.faces) == 4 and len(dec.walls) == 8)
    bad = grid4()
    bad["other"] = [None, 14 * 10**39]  # a fixed slot holding 1.4
    bad["terms"][2] = [1, 0]  # square 1 at x = 1.4, 0.1 into square 0
    path2 = tmp / "grid4-bad.json"
    path2.write_text(json.dumps(bad))
    m2 = Model(path2)
    d2 = geometry.decide(m2, r["box"])
    check("grid: geometry refuses square 1 moved 0.1 into square 0", bool(d2.refusals))
    hint = json.loads((HERE / "data" / "selftest-grid4-hint.json").read_text())
    ctx = {"model": model, "constraints": foc.build(model, dec, [], 1000)[0]}
    good = foc.certify(ctx, hint)
    check("grid: the first-order certificate is accepted", good["certified"])
    neg = foc.certify(ctx, hint, target_sign=-1)
    check("grid: balance against -e_L is refused", not neg["certified"])
    no_right = foc.certify(ctx, hint, drop=lambda c: c["kind"] == "wall" and c["id"].split(":")[1] in ("01", "11"))
    check("grid: without the right and top walls the certificate is refused", not no_right["certified"])


def test_five(tmp: Path) -> None:
    path = tmp / "five.json"
    path.write_text(json.dumps(five()))
    model = Model(path)
    r = root.decide(model)
    L = r["box"][0]
    lo, hi = L.lo_f(), L.hi_f()
    ok = r["krawczyk_ok"] and 2 * (lo - 2) ** 2 < 1 < 2 * (hi - 2) ** 2
    check("five: the stationary system encloses the side 2 + 1/sqrt 2", ok)
    dec = geometry.decide(model, r["box"])
    check("five: geometry decides a packing with 4 corner-on-edge contacts", not dec.refusals and len(dec.corner_edge) == 4)
    cons, _ = foc.build(model, dec, [], 1000)
    ids = [c["id"] for c in cons]
    hint = {"support": ids, "weights": {i: "0.25" for i in ids}, "basis": ids[: 1 + 3 * 5]}
    res = foc.certify({"model": model, "constraints": cons}, hint)
    why = "; ".join(res["refusals"])[:120]
    check(f"five: a first-order certificate is refused ({why})", not res["certified"])


def test_inner() -> None:
    poses = [(Fraction(1, 2), Fraction(1, 2), Fraction(0)), (Fraction(3, 2), Fraction(1, 2), Fraction(0))]
    ok = inner.check(2, Fraction(2), poses)["ok"]
    poses_bad = [(Fraction(1, 2), Fraction(1, 2), Fraction(0)), (Fraction(3, 2) - Fraction(1, 10**30), Fraction(1, 2), Fraction(0))]
    bad = inner.check(2, Fraction(2), poses_bad)["ok"]
    t = Fraction(1, 5)
    tilted = [(Fraction(1), Fraction(1), t)]
    ok2 = inner.check(1, Fraction(2), tilted)["ok"] and not inner.check(1, Fraction(13, 10), tilted)["ok"]
    check("inner: exact decisions of two touching squares, an overlap of 1e-30, a tilted square", ok and not bad and ok2)


def main() -> None:
    if len(sys.argv) == 3 and sys.argv[1] == "--write-inputs":
        out = Path(sys.argv[2])
        out.mkdir(parents=True, exist_ok=True)
        (out / "grid4.json").write_text(json.dumps(grid4()))
        (out / "five.json").write_text(json.dumps(five()))
        return
    test_intervals()
    test_poly_span()
    test_qalpha()
    test_krawczyk()
    test_inner()
    with tempfile.TemporaryDirectory() as d:
        test_grid(Path(d))
        test_five(Path(d))
    failed = [n for n, ok in RESULTS if not ok]
    print(f"{len(RESULTS) - len(failed)} of {len(RESULTS)} passed")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
