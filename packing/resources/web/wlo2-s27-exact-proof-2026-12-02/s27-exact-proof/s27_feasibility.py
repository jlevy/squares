"""Reproduce the s27 mark cover, symmetry census and bounded exclusion pilot.

python3 -B s27_feasibility.py
python3 -B s27_feasibility.py --engine-dir PATH

The default cover checker is from the attached squaremath project. For the
optional pilot, put sqlib.py, compiled engine and compiled e1check together
in PATH, from MichaelLLi/packing-26-unit-squares tag replay-complete-2026-11-27
(exclusion/engine.cpp, exclusion/sqlib.py, independent_check/e1check.cpp).
The feasibility pilot checks a uniform orbit sample, an endpoint control and
a second sample of orbits one vacancy exchange away from that control.
"""
import argparse
import importlib.util
import itertools
import math
import random
import subprocess
import tempfile
from fractions import Fraction as F
from pathlib import Path

BOARD = F("5.70712")
CORE = F("0.9999")
DEFAULT_COVER = Path(__file__).resolve().parent.parent / "squaremath/s31_marks/tools/cover6.py"


def marks():
    low = [F(".900"), F("1.770"), F("2.640")]
    rows = low + [BOARD - y for y in reversed(low)]
    return [(BOARD / 2 + (j - F(n - 1, 2)) * F(".955"), y)
            for y, n in zip(rows, (5, 6, 5, 5, 6, 5)) for j in range(n)]


def load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def verify_cover(checker, points):
    # Enlarge the board and the marks by 1/CORE. A closed unit tile upstairs
    # corresponds to a closed CORE-side tile downstairs. Every unit tile
    # downstairs contains its concentric CORE-side square strictly inside.
    scaled = [(x / CORE, y / CORE) for x, y in points]
    assert {(BOARD - x, y) for x, y in points} == set(points)
    assert 2 * (BOARD - 5) ** 2 > 1 and BOARD > 5

    def visit(lo, hi, depth):
        if checker.strip_ok(lo, hi, scaled, BOARD / CORE):
            return 1
        if depth == 18:
            raise ValueError(f"uncovered angle interval {lo}..{hi}")
        mid = (lo + hi) / 2
        return visit(lo, mid, depth + 1) + visit(mid, hi, depth + 1)

    # Reflection in the vertical midline and square symmetry reduce theta
    # to [0, pi/4]. tan(pi/8) = sqrt(2)-1 < 5/12.
    return visit(F(0), F(5, 12), 0)


def permutations(points):
    ids = {p: i for i, p in enumerate(points)}
    result = []
    for swap, fx, fy in itertools.product((False, True), repeat=3):
        axes = [(y, x) if swap else (x, y) for x, y in points]
        image = [(BOARD - x if fx else x, BOARD - y if fy else y) for x, y in axes]
        if all(p in ids for p in image):
            result.append(tuple(ids[p] for p in image))
    return result


def census(points):
    perms = permutations(points)
    seen, reps = set(), []
    for vacancies in itertools.combinations(range(len(points)), 5):
        if vacancies in seen:
            continue
        reps.append(vacancies)
        seen.update(tuple(sorted(p[i] for i in vacancies)) for p in perms)
    assert len(seen) == math.comb(32, 5)
    return reps


def try_case(directory, tmp, lib, points, vacancies, bins, nodes, timeout):
    assigned = sorted(set(range(len(points))) - set(vacancies))
    grid = lib.angle_grid(bins)
    tree, bundle = str(tmp / "tree"), str(tmp / "certificate")
    r = lib.run_engine(BOARD, CORE / 2, points, assigned, assigned, K=bins,
                       grid=grid, maxnodes=nodes, cert=tree, workdir=str(tmp),
                       timeout=timeout)
    verdict = r["result"]
    if verdict == "EXCLUDED":
        lib.write_bundle(bundle, BOARD, CORE / 2, points, assigned, assigned, grid, tree)
        key = ",".join(map(str, vacancies))
        subprocess.run([directory / "e1check", tmp / "board", bundle, key],
                       check=True, stdout=subprocess.DEVNULL)
        verdict = "CHECKED"
    if verdict not in ("CHECKED", "UNDECIDED", "TIMEOUT"):
        raise RuntimeError(r)
    print(f"{vacancies}  bins={bins} nodes={nodes}  {verdict}", flush=True)
    return verdict


def pilot(directory, tmp, lib, points, sample, retry_timeout):
    remaining = []
    for vacancies in sample:
        if try_case(directory, tmp, lib, points, vacancies, 32, 1, 20) != "CHECKED":
            remaining.append(vacancies)
    for vacancies in remaining:
        if try_case(directory, tmp, lib, points, vacancies, 64, 9, retry_timeout) != "CHECKED":
            try_case(directory, tmp, lib, points, vacancies, 128, 41, 45)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cover-checker", type=Path, default=DEFAULT_COVER)
    parser.add_argument("--engine-dir", type=Path)
    args = parser.parse_args()
    points = marks()
    cover = load_module("cover6", args.cover_checker)
    print("Certified angle intervals:", verify_cover(cover, points))
    reps = census(points)
    print("Vacancy sets, board symmetries, orbits:", math.comb(32, 5),
          len(permutations(points)), len(reps))
    if not args.engine_dir:
        return
    directory = args.engine_dir.resolve()
    lib = load_module("sqlib", directory / "sqlib.py")
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        (tmp / "board").write_text(f"L {BOARD}\nRHO {CORE / 2}\nN 27\nMARKS 32\n" +
                                  "".join(f"{x} {y}\n" for x, y in points))
        print("Uniform sample of 48 orbits")
        pilot(directory, tmp, lib, points, random.Random(27).sample(reps, 48), 60)
        # Recovered from exact endpoint witnesses by s27_endpoints.py.
        endpoint = (11, 12, 13, 19, 20)
        print("Endpoint control")
        for bins, nodes in [(32, 1), (64, 9)]:
            if try_case(directory, tmp, lib, points, endpoint, bins, nodes, 20) != "UNDECIDED":
                raise RuntimeError("expected the feasible class to survive")
        neighbors = set()
        perms = permutations(points)
        for old in endpoint:
            for new in set(range(len(points))) - set(endpoint):
                v = set(endpoint) - {old} | {new}
                neighbors.add(min(tuple(sorted(p[i] for i in v)) for p in perms))
        print(f"Sample of 16 of {len(neighbors)} one-exchange neighbor orbits")
        pilot(directory, tmp, lib, points, random.Random(27).sample(sorted(neighbors), 16), 20)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run with Python assertions enabled.")
    main()
