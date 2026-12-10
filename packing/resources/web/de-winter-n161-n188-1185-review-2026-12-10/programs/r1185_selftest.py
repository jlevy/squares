"""Lane r1185: tests of the clean-room programs on synthetic measures with known answers.

    python3 -I r1185_selftest.py WORKDIR OUT.json

Nothing here reads the subject's files. Each test has an expected outcome fixed in the
code; the program exits 0 only when every test meets it.
"""

from __future__ import annotations

import json
import random
import subprocess
import sys
from fractions import Fraction as F
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import r1185_common as rc  # noqa: E402
import r1185_cover  # noqa: E402
import r1185_decide as rd  # noqa: E402

RESULTS: list[dict[str, object]] = []


def note(name: str, ok: bool, **detail: object) -> None:
    RESULTS.append({"test": name, "ok": bool(ok), **detail})
    print(("ok   " if ok else "FAIL ") + name, json.dumps(detail)[:200], flush=True)


def uniform(side: F, dens: F) -> rc.Mu:
    return rc.Mu(side, ((F(0), F(0), side, side, dens),))


def holed(side: F, dens: F, h: F) -> rc.Mu:
    """Density `dens` on the board minus the central square of side h, as a symmetric list."""
    a, b = side / 2 - h / 2, side / 2 + h / 2
    cuts = [(F(0), a), (a, b), (b, side)]
    rects = [(x0, y0, x1, y1, dens) for ix, (x0, x1) in enumerate(cuts) for iy, (y0, y1) in enumerate(cuts) if (ix, iy) != (1, 1)]
    return rc.Mu(side, tuple(rects))


def test_tree() -> None:
    note("tmax above the fold", not rc.below_fold(rc.TMAX))
    ok = all(rc.tree_bin(0, i).b == rc.tree_bin(0, i + 1).a for i in range(rc.LEVEL0 - 1))
    ok = ok and rc.tree_bin(0, 0).a == 0 and rc.tree_bin(0, rc.LEVEL0 - 1).b == rc.TMAX
    note("level 0 tiles [0, tmax]", ok)
    rng = random.Random(1185)
    ok = True
    for _ in range(200):
        level = rng.randrange(0, 6)
        index = rng.randrange(0, rc.LEVEL0 * 4**level)
        b = rc.tree_bin(level, index)
        kids = [rc.tree_bin(level + 1, 4 * index + k) for k in range(4)]
        ok = ok and kids[0].a == b.a and kids[3].b == b.b and all(kids[k].b == kids[k + 1].a for k in range(3))
        ok = ok and rc.bin_premise(b)["ok"] is True and all(rc.bin_premise(k)["ok"] is True for k in kids)
    note("children partition their parent; premises hold", ok)
    b = rc.tree_bin(0, 100)
    z = (b.node - b.a) / (1 + b.a * b.node)
    bad = rc.tree_bin(0, 100, core=1 - z)
    note("K6: core 1 - z refused by the premise", rc.bin_premise(bad)["ok"] is False)
    # the premise is what it says: a unit square at the ends of the bin contains the core
    ok = True
    for level, index in ((0, 0), (0, 150), (0, 295), (2, 77), (4, 12345)):
        b = rc.tree_bin(level, index)
        cc, cs = rc.cos_sin(b.node)
        core = rc.square_polygon(b.core, cc, cs, F(0), F(0))
        for t in (b.a, b.b, (b.a + b.node) / 2):
            c, s = rc.cos_sin(t)
            for px, py in core:
                ok = ok and abs(c * px + s * py) <= F(1, 2) and abs(-s * px + c * py) <= F(1, 2)
    note("core corners lie in the unit squares of the bin", ok)


def test_exact() -> None:
    mu = uniform(F(5), F(3, 2))
    note("uniform: axis square", rc.capture(mu.rects, F(1), F(0), F(2), F(2)) == F(3, 2))
    note("uniform: rotated square", rc.capture(mu.rects, F(1), F(1, 3), F(2), F(2)) == F(3, 2))
    note("uniform: square half outside", rc.capture(mu.rects, F(1), F(0), F(0), F(2)) == F(3, 4))
    two = rc.Mu(F(5), ((F(0), F(0), F(2), F(5), F(1)), (F(2), F(0), F(5), F(5), F(3))))
    # square at 45 degrees (t = tan(pi/8) is irrational; use the 3-4-5 direction instead)
    t = F(1, 3)  # cos = 4/5, sin = 3/5
    whole = rc.capture(two.rects, F(1), t, F(2), F(2))
    note("two halves: symmetric square gives the mean", whole == 2, value=str(whole))
    note("inside_board", rc.inside_board(F(1), t, F(7, 10), F(7, 10), F(0), F(5)) and not rc.inside_board(F(1), t, F(69, 100), F(2), F(0), F(5)))
    note("rho", rc.rho(t) == F(7, 10))


def test_slit() -> None:
    field = rc.Field(9, F(3), F(9), ((F(0), F(0), F(3), F(3), F(9)),), 0, "")
    mu = rc.expand(field)
    cut = rc.slit(mu, F(1), F(1, 10))
    strips = rc.slit_strips(F(3), F(1), F(1, 10))
    prem = rc.mu_premises(cut, 10, F(9), strips)
    note("slit: premises", prem["ok"] is True and cut.side == F(16, 5), rects=len(cut.rects))
    note("slit: square astride a strip loses w", rc.capture(cut.rects, F(1), F(0), F(21, 20), F(1, 2)) == F(9, 10))
    note("slit: square off the strips keeps 1", rc.capture(cut.rects, F(1), F(0), F(8, 5), F(8, 5)) == 1)
    note("slit: square at a crossing", rc.capture(cut.rects, F(1), F(0), F(21, 20), F(21, 20)) == F(81, 100))
    shifted = rc.Mu(cut.side, tuple((x0 + F(1, 100), y0, x1 + F(1, 100), y1, d) for x0, y0, x1, y1, d in cut.rects if x1 <= 1))
    note("premises refuse an asymmetric list", rc.mu_premises(shifted, 10, None, [])["symmetric"] is False)
    filled = rc.Mu(cut.side, (*cut.rects, (F(1), F(0), F(11, 10), F(1), F(1))))
    note("premises refuse mass in a strip", rc.mu_premises(filled, 10, None, strips)["strips_empty"] is False)
    note("premises refuse a wrong total", rc.mu_premises(cut, 10, F(9) - F(1, 10**9), strips)["total_is_wanted"] is False)
    # a field with rows: the eight images of an off-centre row
    f2 = rc.Field(2, F(4), F(1), ((F(0), F(1), F(1), F(3), F(1)),), 0, "")
    m2 = rc.expand(f2)
    note("expand: images and total", len(m2.rects) == 4 and rc.total_mass(m2) == 1 and rc.symmetric(m2), rects=len(m2.rects))


def test_cover() -> None:
    side = F(4)
    cell = (F(2), F(9, 4), F(2), F(9, 4))
    full = {(0, i): [cell] for i in range(rc.LEVEL0)}
    note("cover: every level-0 bin on the cell", r1185_cover.gaps(cell, full, side, 2) == [])
    less = dict(full)
    del less[(0, 17)]
    note("K2a: a level-0 leaf removed", len(r1185_cover.gaps(cell, less, side, 2)) == 16)
    for k in range(4):
        less[(1, 4 * 17 + k)] = [cell]
    note("cover: children in its place", r1185_cover.gaps(cell, less, side, 2) == [])
    half = (F(2), F(17, 8), F(2), F(9, 4))
    less[(1, 4 * 17 + 2)] = [half]
    got = r1185_cover.gaps(cell, less, side, 1)
    note("K2a: half a child's box missing", len(got) == 1 and got[0][2] == [(F(17, 8), F(9, 4), F(2), F(9, 4))])
    # the last bins: children wholly above the fold owe nothing
    top = dict(full)
    del top[(0, rc.LEVEL0 - 1)]
    kids = [rc.tree_bin(1, 4 * (rc.LEVEL0 - 1) + k) for k in range(4)]
    for k, kid in enumerate(kids):
        if rc.below_fold(kid.a):
            top[(1, 4 * (rc.LEVEL0 - 1) + k)] = [cell]
    note("cover: bins above the fold owe nothing", r1185_cover.gaps(cell, top, side, 1) == [], above=[not rc.below_fold(k.a) for k in kids])
    # near the wall a bin owes only centres up to side - rho(a)
    wall = (F(13, 4), F(7, 2), F(2), F(9, 4))
    owed = {}
    for i in range(rc.LEVEL0):
        hi = side - rc.rho(rc.tree_bin(0, i).a)
        if hi >= wall[0]:
            owed[(0, i)] = [(wall[0], min(wall[1], hi), wall[2], wall[3])]
    note("cover: the wall cell owes centres up to side - rho(a)", r1185_cover.gaps(wall, owed, side, 0) == [])
    short = dict(owed)
    b0 = rc.tree_bin(0, 0)
    short[(0, 0)] = [(wall[0], side - rc.rho(b0.a) - F(1, 10**9), wall[2], wall[3])]
    note("K2a: a wall leaf short by 1e-9", len(r1185_cover.gaps(wall, short, side, 0)) == 1)


def random_mu(rng: random.Random, side: F, count: int) -> rc.Mu:
    rects = []
    for _ in range(count):
        x0 = F(rng.randrange(0, 4000), 1000) * side / 4
        y0 = F(rng.randrange(0, 4000), 1000) * side / 4
        w = F(rng.choice([1, 3, 20, 150, 700]), 1000)
        h = F(rng.choice([1, 3, 20, 150, 700]), 1000)
        rects.append((x0, y0, min(side, x0 + w), min(side, y0 + h), F(rng.randrange(1, 400), 10)))
    rects = [r for r in rects if r[0] < r[2] and r[1] < r[3]]
    return rc.Mu(side, tuple(rects))


def run_lines(exe: Path, measure: Path, lines: list[str]) -> list[dict[str, object]]:
    got = subprocess.run([str(exe), str(measure)], input="\n".join(lines) + "\n", capture_output=True, text=True, check=True)
    return [json.loads(line) for line in got.stdout.splitlines()]


def test_kernel(workdir: Path) -> None:
    rng = random.Random(11850)
    side = F(4)
    mu = random_mu(rng, side, 400)
    exe = rd.build_bnb(workdir)
    measure = workdir / "selftest-random.bin"
    rd.write_measure(mu, measure)
    worst_pose = F(0)
    pose_ok = box_ok = True
    tight = 0
    lines: list[str] = []
    cases = []
    for key in range(60):
        level = rng.choice([0, 0, 1, 3, 5])
        b = rc.tree_bin(level, rng.randrange(0, rc.LEVEL0 * 4**level))
        c, s = rc.cos_sin(b.node)
        half = b.core / 2
        x0 = F(rng.randrange(1000, 2800), 1000)
        y0 = F(rng.randrange(1000, 2800), 1000)
        size = F(1, rng.choice([8, 64, 512, 4096]))
        box = (float(x0), float(x0 + size), float(y0), float(y0 + size))
        prefix = " ".join(v.hex() for v in [float(c), float(s), rc.f_dn(half), rc.f_up(half), *box])
        lines.append(f"box {key} {prefix} " + " ".join(v.hex() for v in box))
        px = box[0] + (box[1] - box[0]) * rng.random()
        py = box[2] + (box[3] - box[2]) * rng.random()
        lines.append(f"pose {key} {prefix} {px.hex()} {py.hex()}")
        cases.append((b, box, px, py))
    recs = run_lines(exe, measure, lines)
    for n, (b, box, px, py) in enumerate(cases):
        brec, prec = recs[2 * n], recs[2 * n + 1]
        bound = F(float.fromhex(str(brec["bound"])))
        ebound = F(float.fromhex(str(brec["ebound"])))
        est = F(float.fromhex(str(prec["est"])))
        exact_pose = rc.capture(mu.rects, b.core, b.node, F(px), F(py))
        pose_ok = pose_ok and est <= exact_pose
        worst_pose = max(worst_pose, exact_pose - est)
        low = exact_pose
        inner = [(box[0] + (box[1] - box[0]) * rng.random(), box[2] + (box[3] - box[2]) * rng.random()) for _ in range(3)]
        for qx, qy in ((box[0], box[2]), (box[1], box[2]), (box[0], box[3]), (box[1], box[3]), ((box[0] + box[1]) / 2, (box[2] + box[3]) / 2), *inner):
            low = min(low, rc.capture(mu.rects, b.core, b.node, F(qx), F(qy)))
        box_ok = box_ok and bound <= low and ebound <= low
        if low > 0 and bound > low * F(9, 10):
            tight += 1
    note("kernel: no estimate above the exact capture", pose_ok, largest_shortfall=float(worst_pose))
    note("kernel: estimates within 1e-9 of exact", worst_pose < F(1, 10**9))
    note("kernel: no box bound above an exact capture in the box", box_ok, bounds_within_10_percent=tight)
    note("kernel: some box bounds are tight", tight >= 10)
    # a job outside its cell is refused
    b = rc.tree_bin(0, 5)
    c, s = rc.cos_sin(b.node)
    prefix = " ".join(v.hex() for v in [float(c), float(s), rc.f_dn(b.core / 2), rc.f_up(b.core / 2), 2.0, 2.5, 2.0, 2.5])
    recs = run_lines(exe, measure, [f"cell 0 {2.0.hex()} {2.25.hex()} {2.0.hex()} {2.25.hex()}", f"decide 1 {prefix} {1.0.hex()} 1000 {1e-5.hex()} {0.03.hex()} {0.0.hex()}"])
    note("kernel: a job outside its cell is refused", recs[1]["status"] == "BAD_JOB")


def decide_all(mu: rc.Mu, workdir: Path, cells: str, levels: int) -> tuple[str, list[dict[str, object]], rd.Decider]:
    prem = rc.mu_premises(mu, 10**6, None, [])
    if prem["ok"] is not True:
        raise RuntimeError("a synthetic measure failed its premises")
    decider = rd.Decider(mu, workdir, levels=levels)
    chosen = rd.parse_cells(cells, decider.count)
    records = decider.decide(chosen, workers=4)
    verdicts = {str(r["verdict"]) for r in records}
    status = "REFUTED" if "REFUTED" in verdicts else "DECIDED" if verdicts == {"DECIDED"} else "NOT_DECIDED"
    return status, records, decider


def test_driver(workdir: Path) -> None:
    side = F(4)
    sample = "0,0;5,5;5,2;2,5;3,0"
    status, records, _ = decide_all(uniform(side, 1 + F(1, 1000)), workdir / "k0a", "all", 4)
    note("K0a: uniform 1 + 1e-3 is decided on every cell", status == "DECIDED", cells=len(records), least=min(float(str(r["least_accepted_bound"])) for r in records))
    leaves = json.loads((workdir / "k0a" / "leaves-0-0.json").read_text())
    by: dict[tuple[int, int], list[r1185_cover.Box]] = {}
    for lv, idx, *box in leaves[1:]:
        by.setdefault((lv, idx), []).append(tuple(F(float.fromhex(v)) for v in box))  # type: ignore[arg-type]
    cell = rd.cell_box(side, 4, 0, 0)
    note("K2a: a real leaf removed leaves a gap", len(r1185_cover.gaps(cell, by, side, 4)) >= 1)
    status, records, _ = decide_all(uniform(side, F(1)), workdir / "k0b1", sample, 2)
    note("K0b: uniform 1 is not decided and not refuted", status == "NOT_DECIDED")
    status, records, _ = decide_all(uniform(side, 1 - F(1, 10**6)), workdir / "k0b2", sample, 2)
    wit = [r["witness"] for r in records if "witness" in r]
    note("K0b: uniform 1 - 1e-6 is refuted exactly", status == "REFUTED" and all(F(str(w["exact"])) == 1 - F(1, 10**6) for w in wit), witnesses=len(wit))  # type: ignore[index]
    status, records, _ = decide_all(uniform(side, F(99, 100)), workdir / "k0b3", sample, 2)
    note("K0b: uniform 99/100 is refuted", status == "REFUTED")
    h = F(1, 10)
    status, records, _ = decide_all(holed(side, (1 + F(2, 1000)) / (1 - h * h), h), workdir / "k0c1", "all", 4)
    note("K0c: holed field with worst square 1 + 2e-3 is decided", status == "DECIDED", least=min(float(str(r["least_accepted_bound"])) for r in records))
    status, records, _ = decide_all(holed(side, (1 - F(1, 10**4)) / (1 - h * h), h), workdir / "k0c2", "all", 4)
    wit = [r["witness"] for r in records if "witness" in r]
    note("K0c: holed field with worst square 1 - 1e-4 is refuted at that value", status == "REFUTED" and any(F(str(w["exact"])) == 1 - F(1, 10**4) for w in wit), witnesses=len(wit))  # type: ignore[index]
    base = rc.expand(rc.Field(9, F(3), F(9), ((F(0), F(0), F(3), F(3), F(9)),), 0, ""), 1 + F(1, 1000))
    status, records, _ = decide_all(rc.slit(base, F(1), F(1, 5000)), workdir / "k0d1", "all", 4)
    note("K0d: slit of width 1/5000 under density 1.001 is decided", status == "DECIDED")
    status, records, _ = decide_all(rc.slit(base, F(1), F(1, 500)), workdir / "k0d2", "all", 4)
    wit = [r["witness"] for r in records if "witness" in r]
    note("K0d: slit of width 1/500 under density 1.001 is refuted", status == "REFUTED", witnesses=len(wit), lowest=min((float(str(w["capture"])) for w in wit), default=None))  # type: ignore[index]


def main() -> int:
    workdir = Path(sys.argv[1])
    workdir.mkdir(parents=True, exist_ok=True)
    test_tree()
    test_exact()
    test_slit()
    test_cover()
    test_kernel(workdir)
    test_driver(workdir)
    passed = sum(1 for r in RESULTS if r["ok"])
    rc.dump({"program": "r1185_selftest.py", "passed": passed, "tests": len(RESULTS), "results": RESULTS}, sys.argv[2])
    print(f"{passed} of {len(RESULTS)} tests pass")
    return 0 if passed == len(RESULTS) else 1


if __name__ == "__main__":
    raise SystemExit(main())
