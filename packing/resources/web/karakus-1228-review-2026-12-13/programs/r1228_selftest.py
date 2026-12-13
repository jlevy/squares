"""Lane r1228: self-tests of this packet's programs on synthetic data (controls K3 and K4).

Run before the checkers were frozen and before they read any of the source's data. No
test reads a file of the source.

    python3 -I r1228_selftest.py SCRATCH_DIR
"""

from __future__ import annotations

import json
import math
import random
import sys
from fractions import Fraction as F
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import r1185_common as rc  # noqa: E402
import r1228_assemble as ra  # noqa: E402
import r1228_data as rd  # noqa: E402
import r1228_r1185_adapt as rad  # noqa: E402
import r1228_register as rr  # noqa: E402

D = rd.DUNIT
CHECKS: list[str] = []


def check(name: str, cond: bool) -> None:
    if not cond:
        raise AssertionError(name)
    CHECKS.append(name)


def refuses(fn: object, *args: object) -> bool:
    try:
        fn(*args)  # type: ignore[operator]
    except (ValueError, ZeroDivisionError):
        return True
    return False


# ---------------------------------------------------------------- r1228_data


def test_rational() -> None:
    check("rational 13/2", rd.rational("13/2") == F(13, 2))
    check("rational 36", rd.rational("36") == 36)
    check("rational -3/4", rd.rational("-3/4") == F(-3, 4))
    for bad in ("1.5", "1/0", "1/-2", "", "1//2", " 1", "1e3", "+1", "1/2/3", "1-2"):
        check(f"rational refuses {bad!r}", refuses(rd.rational, bad))


def test_measure(scratch: Path) -> None:
    d = scratch / "measure"
    (d / "finite").mkdir(parents=True, exist_ok=True)
    rd.PAPER_FINITE[2] = ("3", "3", 2, "1.5")
    inputs = {2: (F(3), 1)}
    path = d / "finite" / "2.txt"
    path.write_text("2 3 3/2\n0 0 1 1 1\n1 1 2 2 1/2\n")
    got = rd.measure_facts(2, path, inputs)
    check("measure synthetic ok", got["ok"] is True)
    check("measure n minus total", got["n_minus_total"] == "1/2")
    check("measure frame equal", got["frame_vs_side"] == "equal")
    for text, key in (
        ("2 3 2\n0 0 1 1 1\n1 1 2 2 1\n", "total_below_n"),
        ("2 3 3/2\n0 0 1 1 1\n1 1 2 2 1\n", "sum_is_header"),
        ("2 3 3/2\n0 0 4 1 1\n1 1 2 2 1/2\n", "rows_inside_frame_positive"),
        ("2 3 3/2\n0 0 1 1 3/2\n", "rows_is_paper_orbits"),
        ("2 5/2 3/2\n0 0 1 1 1\n1 1 2 2 1/2\n", "frame_is_paper"),
    ):
        path.write_text(text)
        bad = rd.measure_facts(2, path, inputs)
        check(f"measure mutation refused by {key}", bad[key] is False and bad["ok"] is False)
    path.write_text("2 3 3/2\n0 0 1 1 1.0\n")
    check("measure decimal refused", refuses(rd.read_measure, path))
    del rd.PAPER_FINITE[2]


def test_e_values() -> None:
    K, m = 2, 4
    flat = [[D, D] for _ in range(m)]
    check("E uniform is zero", all(e == 0 for e in rd.e_values(flat, K, m)))
    wall = [[0, 0], [2 * D, 2 * D], [D, D], [D, D]]
    check("E synthetic", rd.e_values(wall, K, m) == [F(0), F(1, 2), F(0), F(0)])


def synthetic_field(K: int, m: int) -> tuple[list[list[int]], list[list[int]]]:
    corner = [[D // 2] * m for _ in range(m)]
    wall = [[D] * K for _ in range(m)]
    return corner, wall


def write_field(path: Path, corner: list[list[int]], wall: list[list[int]]) -> None:
    path.write_text("\n".join(" ".join(str(v) for v in r) for r in corner + wall) + "\n")


def test_field_facts(scratch: Path) -> None:
    K, m, T, beta = 2, 4, F(2), F(1, 100)
    corner, wall = synthetic_field(K, m)
    R = T + F(3, 2)
    mC = F(sum(map(sum, corner)), K * K * D)
    sigma = 4 * (T * T - mC - R * R * beta)
    rd.PAPER_FIELDS[K] = (m, T, beta, sum(map(sum, corner)), sigma)
    path = scratch / "field2.txt"
    write_field(path, corner, wall)
    got = rd.field_facts(K, path)
    check("field synthetic ok", got["ok"] is True and got["sigma"] == "751/100")

    def mutated(fn: object) -> dict[str, object]:
        c = [r[:] for r in corner]
        w = [r[:] for r in wall]
        fn(c, w)  # type: ignore[operator]
        write_field(path, c, w)
        return rd.field_facts(K, path)

    def m_sym(c: list[list[int]], w: list[list[int]]) -> None:
        c[0][1] += 1

    def m_rev(c: list[list[int]], w: list[list[int]]) -> None:
        w[0][0] += 1

    def m_sum(c: list[list[int]], w: list[list[int]]) -> None:
        c[0][0] += 1

    def m_last(c: list[list[int]], w: list[list[int]]) -> None:
        w[m - 1] = [D - 1] * K

    def m_low(c: list[list[int]], w: list[list[int]]) -> None:
        w[1] = [D - 1] * K

    for name, fn, key in (
        ("corner symmetry", m_sym, "corner_symmetric"),
        ("wall reversal", m_rev, "wall_rows_reversal_invariant"),
        ("saving", m_sum, "sigma_is_paper"),
        ("last rows", m_last, "last_rows_at_least_one"),
        ("period mass", m_low, "wall_period_mass_is_T"),
        ("E_i", m_low, "E_all_nonnegative"),
    ):
        bad = mutated(fn)
        check(f"K4 {name} refused by {key}", bad[key] is False and bad["ok"] is False)
    del rd.PAPER_FIELDS[K]


def random_arrays(K: int, m: int, rng: random.Random) -> tuple[list[list[int]], list[list[int]]]:
    corner = [[0] * m for _ in range(m)]
    for i in range(m):
        for j in range(i + 1):
            corner[i][j] = corner[j][i] = rng.randrange(0, 3 * D)
    wall = []
    for _ in range(m):
        half = [rng.randrange(0, 3 * D) for _ in range(K // 2)]
        wall.append(half + half[::-1])
    return corner, wall


def test_envelope_and_board() -> None:
    rng = random.Random(1228)
    K, m, T, beta = 4, 8, F(2), F(1, 1000)
    ra.PAPER[K] = (m, T, beta, F(0))
    corner, wall = random_arrays(K, m, rng)
    for p in (2, 3, 4):
        a, b = 2 * T + p, 2 * T + 2
        board = ra.Board(corner, wall, K, a, b, beta)
        check(f"board tiles p={p}", board.tiling_ok())
        mC = F(sum(map(sum, corner)), K * K * D)
        period = F(sum(map(sum, wall)), K * K * D)
        R = T + F(3, 2)
        want = 4 * mC + 2 * period * ((a - 2 * T) + (b - 2 * T)) + (a - 2 * T) * (b - 2 * T) + 4 * R * R * beta
        check(f"board total p={p}", board.total() == want)
        check(f"board central p={p}", board.central_at_least_one())
        for depth, run in ((5, 6), (3, 9)):
            g = board.grid
            env_x = [F(int(g[ix, :depth].max()), D) for ix in range(board.nx)]
            best = max(sum(env_x[s : s + run], F(0)) for s in range(len(env_x) - run + 1))
            brute = best / K + 2 * beta * F(run, K)
            got = rd.envelope_runs(corner, wall, K, m, beta, p, depth, run)
            check(f"envelope against the assembled board p={p} depth={depth} run={run}", F(got["with_two_supplements"]) == brute)
            env_y = [F(int(g[:depth, iy].max()), D) for iy in range(board.ny)]
            if board.ny == board.nx:
                check("envelope symmetric walls", env_y == env_x)
    # the field facts' wall period mass equals T exactly when the board's total is ab - sigma
    a = b = 2 * T + 3
    flat_c, flat_w = synthetic_field(K, m)
    board = ra.Board(flat_c, flat_w, K, a, b, beta)
    mC = F(sum(map(sum, flat_c)), K * K * D)
    sigma = 4 * (T * T - mC - (T + F(3, 2)) ** 2 * beta)
    check("board total is ab - sigma", board.total() == a * b - sigma)
    del ra.PAPER[K]


def test_clip_and_exact() -> None:
    sq = [(F(0), F(0)), (F(1), F(0)), (F(1), F(1)), (F(0), F(1))]
    check("clip whole", ra.clip_area(sq, F(0), F(1), F(0), F(1)) == 1)
    check("clip half", ra.clip_area(sq, F(1, 2), F(2), F(0), F(2)) == F(1, 2))
    check("clip none", ra.clip_area(sq, F(2), F(3), F(0), F(1)) == 0)
    t = F(1, 2)
    c, s = (1 - t * t) / (1 + t * t), 2 * t / (1 + t * t)
    h = F(1, 2)
    cx = cy = F(5)
    poly = [(cx + h * (su * c - sv * s), cy + h * (su * s + sv * c)) for su, sv in ((1, 1), (-1, 1), (-1, -1), (1, -1))]
    check("rotated square area 1", ra.clip_area(poly, F(0), F(10), F(0), F(10)) == 1)
    check("rotated square halved through its centre", ra.clip_area(poly, F(0), F(5), F(0), F(10)) == F(1, 2))
    rng = random.Random(7)
    K, m, T, beta = 4, 8, F(2), F(1, 1000)
    ra.PAPER[K] = (m, T, beta, F(0))
    corner, wall = random_arrays(K, m, rng)
    board = ra.Board(corner, wall, K, F(10), F(10), beta)
    flat_c, flat_w = synthetic_field(K, m)
    flat_w = [[D] * K for _ in range(m)]
    central = ra.Board(flat_c, flat_w, K, F(10), F(10), beta)
    check("exact central tile is 1", central.exact_mass(F(5), F(5), F(1, 2)) == 1)
    worst = 0.0
    for _ in range(25):
        tt = F(rng.randrange(0, 4142), 10000)
        cc, ss = (1 - tt * tt) / (1 + tt * tt), 2 * tt / (1 + tt * tt)
        hw = (cc + ss) / 2
        X = hw + F(rng.randrange(0, 10**6), 10**6) * (10 - 2 * hw)
        Y = hw + F(rng.randrange(0, 10**6), 10**6) * (10 - 2 * hw)
        ex = float(board.exact_mass(X, Y, tt))
        th = 2 * math.atan(float(tt))
        fl = float(board.masses(np.array([float(X)]), np.array([float(Y)]), np.array([th]), 400)[0])
        worst = max(worst, abs(ex - fl))
    check(f"exact mass against fine quadrature (worst {worst:.2e})", worst < 0.02)
    del ra.PAPER[K]


def test_probe_liveness() -> None:
    K, m, T, beta = 4, 8, F(2), F(1, 1000)
    ra.PAPER[K] = (m, T, beta, F(0))
    flat_c, flat_w = synthetic_field(K, m)
    board = ra.Board(flat_c, flat_w, K, F(8), F(8), beta, zero_corner=True)
    got = ra.probe(board, np.random.default_rng(3), 3000, 4, 3, 3.0)
    check("probe finds a tile below 1 when the corner is zero", got["any_exact_below_one"] is True)
    del ra.PAPER[K]


def test_arithmetic() -> None:
    s8, s16 = rd.PAPER_FIELDS[8][4], rd.PAPER_FIELDS[16][4]
    a = rd.arithmetic(s8, s16)
    falses = [k for k, v in a.items() if v is False]
    check(f"arithmetic with the paper's savings (false: {falses})", not falses)
    weak = rd.arithmetic(F(21, 4), s16)
    check("saving 21/4 refused by integrality", weak["rectangle_counts_k_l_12_to_39"] is False and weak["square_counts_k_12_to_399"] is False)
    weak16 = rd.arithmetic(s8, F(23, 4))
    check("saving16 23/4 refused by integrality", weak16["rectangle_counts_k_l_12_to_39"] is False)
    tb = {k * k + k - 5: (k + F(1, 2)) + (1 / (84 * (k + F(1, 2))) if k >= 16 else 0) for k in range(6, 18)}
    got = rd.issue_entries(tb)
    check(f"issue entries reproduced ({got['count']})", got["all_ok"] is True and got["count"] == 39)
    tb[267] = F(33, 2)
    check("a missing gain refused", rd.issue_entries(tb)["all_ok"] is False)
    check("K7 border control refused", rd.border_control()["refused"] is True)


# ---------------------------------------------------------------- adapter (K3)


def test_adapter(scratch: Path) -> None:
    src = scratch / "m.txt"
    src.write_text("2 3 3/2\n0 0 1 1 1\n1/2 1 2 5/2 1/2\n")
    dest = scratch / "m.json"
    rad.convert(src, dest)
    field = rc.load_field(dest)
    check("K3 converted field premises", rc.field_premises(field)["ok"] is True)
    mu = rc.expand(field)
    check("K3 expanded total is the header", rc.total_mass(mu) == F(3, 2))
    check("K3 expanded symmetric", rc.symmetric(mu))
    padded = rc.pad(mu, F(1, 4))
    check("K3 padded symmetric, inside, same total", rc.mu_premises(padded, 2, F(3, 2), [])["ok"] is True)
    e = F(1, 4)
    cropped = rad.crop(mu, e)
    check("K3 cropped side", cropped.side == F(5, 2))
    prem = rc.mu_premises(cropped, 2, None, [])
    check("K3 cropped symmetric and inside", prem["ok"] is True)
    outside = F(0)
    for x0, y0, x1, y1, dens in mu.rects:
        a0, a1, b0, b1 = max(x0, e), min(x1, 3 - e), max(y0, e), min(y1, 3 - e)
        inner = (a1 - a0) * (b1 - b0) if a0 < a1 and b0 < b1 else F(0)
        outside += dens * ((x1 - x0) * (y1 - y0) - inner)
    check("K3 crop removes exactly the mass outside the board", rc.total_mass(mu) - rc.total_mass(cropped) == outside and outside > 0)
    check("K3 crop of zero refused", refuses(rad.crop, mu, F(0)))
    check("K3 crop of the whole frame refused", refuses(rad.crop, mu, F(3, 2)))


# ---------------------------------------------------------------- register


def test_register() -> None:
    def contains(form: str, value_sq_test: object) -> bool:
        lo, hi = rr.interval(form)
        return lo <= hi and value_sq_test(lo, hi)  # type: ignore[operator]

    check("register rational", rr.interval("13/2") == (F(13, 2), F(13, 2)))
    check("register 3 + 4 sqrt(2)", contains("3 + 4 sqrt(2)", lambda lo, hi: ((lo - 3) / 4) ** 2 <= 2 <= ((hi - 3) / 4) ** 2 and hi - lo < F(1, 10**30)))
    check("register (16+5*sqrt(2))/3", contains("(16+5*sqrt(2))/3", lambda lo, hi: ((3 * lo - 16) / 5) ** 2 <= 2 <= ((3 * hi - 16) / 5) ** 2))
    check("register 5 + (5/2)sqrt(2)", contains("5 + (5/2)sqrt(2)", lambda lo, hi: ((lo - 5) * 2 / 5) ** 2 <= 2 <= ((hi - 5) * 2 / 5) ** 2))
    check("register (11/2) + 3 sqrt(2)", contains("(11/2) + 3 sqrt(2)", lambda lo, hi: ((lo - F(11, 2)) / 3) ** 2 <= 2 <= ((hi - F(11, 2)) / 3) ** 2))
    check("register strip form", contains("1/2 + sqrt(37 - floor(sqrt(37)) + 1/4)", lambda lo, hi: (lo - F(1, 2)) ** 2 <= F(125, 4) <= (hi - F(1, 2)) ** 2))
    check("register root form", rr.interval("root(89s^5-5450s^4+1, 13.88, 13.89)") == (F("13.88"), F("13.89")))
    check("register refuses", refuses(rr.interval, "pi"))
    check("standing above", rr.standing(F(7), ["6", "13/2"]) == "above")
    check("standing below", rr.standing(F(6), ["13/2", "7"]) == "below")
    check("standing undecided", rr.standing(F(7), ["7", "8"]) == "undecided")
    check("standing equal", rr.standing(F(7), ["7", "7"]) == "equal")
    check("register 39 counted entries", len(rr.ENTRIES) == 39 and len({n for n, _, _ in rr.ENTRIES}) == 39)


def main() -> int:
    scratch = Path(sys.argv[1])
    scratch.mkdir(parents=True, exist_ok=True)
    test_rational()
    test_measure(scratch)
    test_e_values()
    test_field_facts(scratch)
    test_envelope_and_board()
    test_clip_and_exact()
    test_probe_liveness()
    test_arithmetic()
    test_adapter(scratch)
    test_register()
    (scratch / "selftest.json").write_text(json.dumps({"program": "r1228_selftest.py", "checks": CHECKS, "count": len(CHECKS)}, indent=1) + "\n")
    print(f"SELFTEST ok {len(CHECKS)} checks")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
