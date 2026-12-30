"""Damaged-table and planted-error controls on the checkers of issue 1513 (E1, E2c, E2e, E2f).

Written by lane-r1513. Unlike the other programs of this packet it runs the source's own
code: it imports proofcheck.py from a copy of the folder and calls its table readers, its
compiler call and its engines, on tables this program damages and on engines this program
mutates. A full run of a damaged table through check.py would wait for every root, so each
control runs chosen roots through the same steps as proofcheck.run_area: write the grid,
write the angle tree at depths 5, 6, 7, 8, call the engine, and pass its answer to
proofcheck.assess.

A control passes when the checker refuses what is wrong (E1), or when the mutated checker
accepts something the original refuses, which shows the tests can tell the two apart
(E2). A mutation with no visible effect is reported as blind.

Run it with an empty environment and no network, on one core:
  env -i PATH=/usr/bin:/bin unshare -n taskset -c N python -IB r1513_controls.py \
      FOLDER_COPY POSES_PROGRAM WORKDIR OUT_JSON
"""

from __future__ import annotations

import importlib.util
import json
import shutil
import subprocess
import sys
import time
import types
from fractions import Fraction
from pathlib import Path
from typing import Any

TIMEOUT = 240
DEPTHS = (5, 6, 7, 8)


def load(name: str, path: Path) -> types.ModuleType:
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise ImportError(str(path))
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def main() -> int:  # noqa: C901, PLR0912, PLR0915
    folder, poses_path, work, out_path = (Path(a).resolve() for a in sys.argv[1:5])
    work.mkdir(parents=True, exist_ok=True)
    sys.path.insert(0, str(folder))
    import proofcheck as pc  # noqa: PLC0415  (the source's module)

    poses = load("r1513_poses", poses_path)
    geometry = pc.geometry
    began = time.process_time()
    rows: list[dict[str, Any]] = []

    def note(row: dict[str, Any]) -> None:
        rows.append(row)
        sys.stdout.write(json.dumps(row) + "\n")
        sys.stdout.flush()

    # ---- engines -----------------------------------------------------------------
    def compile_area(name: str, edits: list[tuple[str, str, str]]) -> Path:
        engine = work / f"engine-{name}"
        if engine.exists():
            shutil.rmtree(engine)
        shutil.copytree(folder / "engine", engine)
        for rel, old, new in edits:
            text = (engine / rel).read_text(encoding="utf-8")
            if text.count(old) < 1:
                raise ValueError(f"mutation site not found in {rel}: {old}")
            (engine / rel).write_text(text.replace(old, new), encoding="utf-8")
        binary = work / f"area-{name}.exe"
        flags = ["-O3", "-std=c++17", "-pthread", "-ffp-contract=off", "-Wno-psabi", "-march=native",
                 "-fsanitize=signed-integer-overflow,shift", "-fsanitize-undefined-trap-on-error"]
        subprocess.run(["g++", *flags, str(engine / "accelerated/check.cpp"), "-o", str(binary)], check=True)
        return binary

    area_exe = work / "area.exe"
    pc.compile_program(area_exe, "area", trap=True)
    periodic_exe = work / "periodic.exe"
    pc.compile_program(periodic_exe, "periodic", trap=True)

    # ---- one root of one table, as proofcheck.run_area runs it -------------------
    def area_root(path: Path, pair: str, j: int, exe: Path, tree_maker: Any = None, floor: int = 2**48) -> dict[str, Any]:
        n, side, _mass, windows = pc.area_table(path)
        if n == 50:
            raise ValueError("the controls use the ordinary depth schedule")
        tmp = work / "root"
        if tmp.exists():
            shutil.rmtree(tmp)
        tmp.mkdir()
        geometry.write_grid(tmp / pair, windows[pair])
        t0 = time.monotonic()
        last = ""
        for depth in DEPTHS:
            tree = tmp / f"{pair}-{j}"
            (tree_maker or geometry.angle_tree)(j, depth, pc.domain(pair, side), tree)
            bins = int(tree.read_text().split("\n", 1)[0])
            tree.write_bytes(b"1\n" + tree.read_bytes())
            try:
                done = subprocess.run([str(exe), "--batch", str(tmp / pair), str(tree), "full"],
                                      capture_output=True, text=True, timeout=TIMEOUT, check=False)
            except subprocess.TimeoutExpired:
                return {"outcome": "not accepted", "why": f"no answer in {TIMEOUT} s at depth {depth}",
                        "seconds": round(time.monotonic() - t0, 1)}
            if done.returncode == 0:
                fields = done.stdout.split()
                least = int(fields[-2])
                try:
                    if least < floor:
                        raise ValueError("least mass below the floor")
                    if floor == 2**48:
                        pc.assess(done.stdout)
                except ValueError as error:
                    return {"outcome": "refused", "why": f"engine said PASS, the driver refused: {error}", "depth": depth,
                            "least_over_2_48": least / 2**48, "seconds": round(time.monotonic() - t0, 1)}
                return {"outcome": "accepted", "depth": depth, "angle_bins": bins, "least_over_2_48": least / 2**48,
                        "seconds": round(time.monotonic() - t0, 1)}
            if done.returncode != 1:
                return {"outcome": "refused", "why": f"engine exit {done.returncode}", "seconds": round(time.monotonic() - t0, 1)}
            last = done.stdout.strip()[:80]
        return {"outcome": "refused", "why": f"unresolved at depths {DEPTHS}: {last}", "seconds": round(time.monotonic() - t0, 1)}

    def rewrite_area(source: Path, target: Path, change: Any) -> None:
        lines = [row.split() for row in source.read_text(encoding="ascii").splitlines()]
        change(lines)
        target.write_text("\n".join(" ".join(row) for row in lines) + "\n", encoding="ascii")

    def least_exact(path: Path, centres: list[tuple[Fraction, Fraction]], slopes: list[Fraction]) -> float:
        board = poses.read_area(path)
        return min(float(poses.exact_mass(board, (cx, cy, t))) for cx, cy in centres for t in slopes)

    small = folder / "area/A-442-21.1544.txt"
    large = folder / "area/A-627-25.1497.txt"
    damaged = work / "tables"
    damaged.mkdir(exist_ok=True)

    # ---- positive controls: the same roots on the undamaged tables ---------------
    probes = [(small, "ff", 0), (small, "ff", 41), (small, "ff", 83), (large, "ll", 0), (large, "hh", 41)]
    for path, pair, j in probes:
        note({"control": "E0+", "what": f"undamaged {path.name}, window {pair}, root {j}", "expect": "accepted",
              **area_root(path, pair, j, area_exe)})

    # ---- E1a: densities scaled by 999/1000 ---------------------------------------
    def scale(lines: list[list[str]]) -> None:
        lines[2] = [str(int(v) * 999 // 1000) for v in lines[2]]

    scaled_small, scaled_large = damaged / "A-442-21.1544.txt", damaged / "A-627-25.1497.txt"
    rewrite_area(small, scaled_small, scale)
    rewrite_area(large, scaled_large, scale)
    scaled_probes = [(scaled_small, "ff", 0), (scaled_small, "ff", 41), (scaled_large, "ll", 0), (scaled_large, "hh", 41)]
    for path, pair, j in scaled_probes:
        note({"control": "E1a", "what": f"{path.name} with densities times 999/1000, window {pair}, root {j}",
              "expect": "refused", **area_root(path, pair, j, area_exe)})

    # ---- E1b: one orbit set to zero ----------------------------------------------
    header, knots, dens = (row.split() for row in small.read_text(encoding="ascii").splitlines())
    cells = int(header[2])
    half = (cells + 1) // 2
    side = Fraction(int(header[1]), 10**9)

    def centre_of(i: int) -> Fraction:
        return Fraction(int(knots[i]) + int(knots[i + 1]), 2 * 10**9)

    heaviest = max(range(2, half - 1), key=lambda b: int(dens[b * (b + 1) // 2]))
    orbits = {"wall": (0, heaviest), "interior": (half // 2, half // 2 + 3)}

    def lowest(path: Path, cx: Fraction, cy: Fraction) -> tuple[float, int]:
        """The least exact mass a short search finds near a cell, and the angular root of that square."""
        board = poses.read_area(path)
        best: tuple[Fraction, Fraction] | None = None
        evals = [0]
        for th in (0.0, 0.2, 0.4, 0.6, 0.785):
            for lift in (0.0, 0.15):
                _, pose = poses.descend(board, (float(cx), float(cy) + lift, th), evals, 400)
                exact_pose = poses.rational_pose(board, pose)
                value = poses.exact_mass(board, exact_pose)
                if best is None or value < best[0]:
                    best = (value, exact_pose[2])
        if best is None:
            raise ValueError("no pose")
        t = best[1]
        if 200 * t > 83:  # past 45 degrees: the mirror image in the diagonal
            t = (1 - t) / (1 + t)
        return float(best[0]), round(200 * t)

    for label, (a, b) in orbits.items():
        target = damaged / f"A-442-zero-{label}.txt"
        index = b * (b + 1) // 2 + a

        def zero(lines: list[list[str]], index: int = index) -> None:
            lines[2][index] = "0"

        rewrite_area(small, target, zero)
        cx, cy = centre_of(b), max(centre_of(a), Fraction(1, 2))
        truth, root = lowest(target, cx, cy)
        before, _ = lowest(small, cx, cy)
        for j in sorted({0, root}):
            note({"control": "E1b", "what": f"A-442 with the {label} orbit ({a}, {b}) of density {dens[index]}/10^10 set to zero, "
                  f"window ff, root {j}", "least_exact_mass_found_near_the_cell": truth, "the_same_search_before_the_damage": before,
                  "root_of_that_square": root,
                  "expect": "refused" if truth < 1 else "either: no square below one was found, the damage may be inside the slack",
                  **area_root(target, "ff", j, area_exe)})

    # ---- E1c, E1d: refused on reading ----------------------------------------------
    def reading(label: str, what: str, change: Any) -> None:
        target = damaged / f"A-442-{label}.txt"
        rewrite_area(small, target, change)
        try:
            pc.area_table(target)
            note({"control": label, "what": what, "expect": "refused on reading", "outcome": "accepted"})
        except (ValueError, AssertionError, IndexError) as error:
            note({"control": label, "what": what, "expect": "refused on reading", "outcome": "refused", "why": str(error)[:80]})

    def overweight(lines: list[list[str]]) -> None:
        i = len(lines[2]) // 2
        lines[2][i] = str(int(lines[2][i]) + 10**8)

    def stretch(lines: list[list[str]]) -> None:
        lines[0][1] = str(int(lines[0][1]) + 1)

    reading("E1c", "A-442 with one density raised by 0.01, so that the total passes 442", overweight)
    reading("E1d", "A-442 with the side of the header raised by 1e-9 and the knots unmoved", stretch)

    # ---- E1e, E1f: a periodic table ------------------------------------------------
    base = folder / "periodic/W-21.1763-8ba504.txt"
    text = base.read_text(encoding="ascii").splitlines()
    head = text[0].split()
    k_count, h_count = int(head[3]), int(head[4])
    a_rows = (k_count + 1) // 2

    def periodic(label: str, what: str, lines: list[str], expect: str) -> None:
        target = damaged / f"W-{label}.txt"
        target.write_text("\n".join(lines) + "\n", encoding="ascii")
        try:
            pc.periodic_table(target)
        except (ValueError, AssertionError, IndexError) as error:
            note({"control": label, "what": what, "expect": expect, "outcome": "refused",
                  "why": f"on reading: {str(error)[:80]}"})
            return
        t0 = time.monotonic()
        try:
            done = subprocess.run([str(periodic_exe), str(target), "1"], capture_output=True, text=True,
                                  timeout=4 * TIMEOUT, check=False)
        except subprocess.TimeoutExpired:
            note({"control": label, "what": what, "expect": expect, "outcome": "not accepted",
                  "why": f"no answer in {4 * TIMEOUT} s", "seconds": round(time.monotonic() - t0, 1)})
            return
        ok = done.returncode == 0 and done.stdout.strip().startswith("PASS")
        note({"control": label, "what": what, "expect": expect, "outcome": "accepted" if ok else "refused",
              "why": f"exit {done.returncode}: {done.stdout.strip()[-70:]}", "seconds": round(time.monotonic() - t0, 1)})

    periodic("E0+p", "undamaged W-21.1763", text, "accepted")
    raised = [" ".join([head[0], head[1], str(int(head[2]) * 1001 // 1000), head[3], head[4]]), *text[1:]]
    periodic("E1e-T", "W-21.1763 with the threshold T raised by 1/1000", raised, "refused")
    scaled = text[:3] + [" ".join(str(int(v) * 999 // 1000) for v in row.split()) for row in text[3 : 3 + a_rows]] + text[3 + a_rows :]
    periodic("E1e-cells", "W-21.1763 with cell densities times 999/1000", scaled, "refused")
    no_line = list(text)
    no_line[3 + a_rows] = " ".join("0" for _ in text[3 + a_rows].split())
    periodic("E1e-line", "W-21.1763 with the outermost weighted line (and its mirror images) set to zero", no_line, "refused")
    # a cell of the first period, far from the diagonal fold, raised by one
    depth_c = 9
    cell_knots = [int(v) for v in text[1].split()]
    first = cell_knots.index(depth_c * 10**9)
    broken = list(text)
    row = broken[3 + 2].split()
    row[first - 2 + 1] = str(int(row[first - 2 + 1]) + 1)
    broken[3 + 2] = " ".join(row)
    periodic("E1f", "W-21.1763 with one cell density of the repeating part raised by 1/2^24", broken, "refused on reading")

    # ---- E2c: the two triangles of a box, max in place of min -----------------------
    exe_max = compile_area("E2c", [("accelerated/spatial.h", "bound = std::max(bound, full + std::min(a, d));",
                                    "bound = std::max(bound, full + std::max(a, d));")])
    for path, pair, j in [(small, "ff", 0), *scaled_probes[:2], (damaged / "A-442-zero-wall.txt", "ff", 0),
                          (damaged / "A-442-zero-interior.txt", "ff", 0), (damaged / "A-442-zero-interior.txt", "ff", 41)]:
        note({"control": "E2c", "what": f"engine with max of the two triangle bounds, {path.parent.name}/{path.name}, window {pair}, root {j}",
              "expect": "a damaged table accepted, or blind", **area_root(path, pair, j, exe_max)})

    # ---- E2e: an engine that credits 1/500 more mass than there is ------------------
    # Changed after the plan was frozen: the plan lowered the pass threshold, which the
    # engine holds in three places with two units. Inflating the credited mass at its two
    # sources is the same error and one mutation.
    exe_fat = compile_area("E2e", [
        ("smallhigh/speedup/split.cpp",
         "return (I)((WideUnsigned(area2) * r.den) / (WideUnsigned(2) * G * G / (M / DS)));",
         "I credited = (I)((WideUnsigned(area2) * r.den) / (WideUnsigned(2) * G * G / (M / DS))); return credited + credited / 500;"),
        ("accelerated/check.cpp", "r.inner = area_mass(", "r.m += r.m / 500;\n    r.inner = area_mass("),
    ])
    for path, pair, j in [scaled_probes[0], scaled_probes[1]]:
        note({"control": "E2e", "what": f"engine crediting 1/500 more mass, {path.name} with densities times 999/1000, "
              f"window {pair}, root {j}", "expect": "accepted, where the engine at the pin refuses", **area_root(path, pair, j, exe_fat)})

    # ---- E2f: an angle tree with a third of the children missing ---------------------
    source = (folder / "engine/ref/upstream/geometry.py").read_text(encoding="utf-8")
    site = "for r in (3*a-1, 3*a, 3*a+1):"
    if source.count(site) != 1:
        raise ValueError("mutation site of E2f")
    thin = types.ModuleType("geometry_thin")
    thin.__file__ = str(folder / "engine/ref/upstream/geometry.py")
    exec(compile(source.replace(site, "for r in (3*a, 3*a+1):"), "geometry_thin", "exec"), thin.__dict__)  # noqa: S102
    full = area_root(small, "ff", 41, area_exe)
    cut = area_root(small, "ff", 41, area_exe, tree_maker=thin.angle_tree)
    note({"control": "E2f", "what": "undamaged A-442, window ff, root 41, with the children 3a - 1 left out of the angle tree",
          "expect": "accepted: the engine does not check that the children cover their parent",
          "angle_bins_full_tree": full.get("angle_bins"), **cut})

    summary = {
        "cpu_seconds_of_this_process": round(time.process_time() - began, 1),
        "rows": rows,
    }
    out_path.write_text(json.dumps(summary, indent=1) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
