"""The area engine's clipping primitives against exact geometry (controls E2a, E2b, E2d).

Written by lane-r1513. The engine of issue 1513 credits a tile with the mass of a cell
through three functions of engine/smallhigh/speedup/split.cpp: `short_clip` and
`green_clip` return a lower bound for the mass of the cell inside a common inner octagon
P of every unit square of an angle bin, and `enclosed` says that the cell lies in P for
every centre of a box. P is |u| + e|v| <= 1/2 and |v| + e|u| <= 1/2, with u, v the
coordinates along the bin's central direction (C, H)/E and e = num/AQ.

This program draws random bins, cells and centres on the engine's lattice, asks the shim
(r1513_shim.cpp, which calls the engine's own functions) for the three answers, and
compares with exact rational arithmetic:

- the mass credited by each clip is at most M times the exact area of the cell inside P;
- an enclosed cell has all four corners in P from all four corners of the box of centres,
  which by convexity is the whole statement;
- P itself lies in the unit square at the two ends and the middle of the bin, the step
  the hand argument supplies.

It then repeats the test on mutated copies of the engine. A mutation that the test does
not catch is reported as one the test is blind to.

Usage: r1513_clip.py ENGINE_DIR SHIM_CPP WORKDIR OUT_JSON [--cases N] [--seed S]
"""

from __future__ import annotations

import argparse
import json
import math
import random
import subprocess
import sys
from fractions import Fraction
from pathlib import Path
from typing import Any

G, M, AQ = 2**30, 2**48, 10**7
Point = tuple[Fraction, Fraction]

MUTANTS: dict[str, tuple[str, str, int, str]] = {
    # name: (old text, new text, which occurrence, what it is)
    "E2a": ("constexpr I K = (G / 2 - 4) * G;", "constexpr I K = (G / 2 + 4) * G;", 1,
            "short_clip: the allowance 4G for coefficient error reversed"),
    "E2b": ("WideUnsigned numerator = num + (sign == 1 ? 0 : den - 1);", "WideUnsigned numerator = num;", 0,
            "green_clip: negative terms rounded toward zero"),
    "E2d": ("constexpr I K = (G / 2 - 4) * G;", "constexpr I K = (G / 2 - 4) * G + G * (G / 16);", 0,
            "enclosed: threshold raised by G*G/16"),
    "E2g": ("I h = G / 2 - 2;", "I h = G / 2 + 2;", 0,
            "fill_edges: the lattice octagon grown instead of shrunk (added after the plan was frozen)"),
    "E2h": ("return WideUnsigned(sq(z) - sq(z - X) - sq(z - Y)) / (WideUnsigned(A) * B);",
            "return WideUnsigned(sq(z) - sq(z - X)) / (WideUnsigned(A) * B);", 0,
            "twice: one corner term of the inclusion and exclusion dropped (added after the plan was frozen)"),
}


def halfplanes(c: int, h: int, e: int, num: int) -> list[tuple[int, int, int]]:
    """P as a x + b y <= d in lattice units, eight rows."""
    cap = e * AQ * (G // 2)
    rows = []
    for s1 in (1, -1):
        for s2 in (1, -1):
            rows.append((s1 * AQ * c - s2 * num * h, s1 * AQ * h + s2 * num * c, cap))
            rows.append((-s1 * AQ * h + s2 * num * c, s1 * AQ * c + s2 * num * h, cap))
    return rows


def cut(poly: list[Point], a: int, b: int, d: int) -> list[Point]:
    out: list[Point] = []
    count = len(poly)
    for i in range(count):
        p, q = poly[i], poly[(i + 1) % count]
        fp, fq = a * p[0] + b * p[1] - d, a * q[0] + b * q[1] - d
        if fp <= 0:
            out.append(p)
        if (fp < 0 < fq) or (fq < 0 < fp):
            r = fp / (fp - fq)
            out.append((p[0] + (q[0] - p[0]) * r, p[1] + (q[1] - p[1]) * r))
    return out


def twice_area(poly: list[Point]) -> Fraction:
    total = Fraction(0)
    for i in range(1, len(poly) - 1):
        total += (poly[i][0] - poly[0][0]) * (poly[i + 1][1] - poly[0][1]) - (poly[i + 1][0] - poly[0][0]) * (
            poly[i][1] - poly[0][1]
        )
    return abs(total)


def octagon(rows: list[tuple[int, int, int]]) -> list[Point]:
    big = Fraction(4 * G)
    poly: list[Point] = [(-big, -big), (big, -big), (big, big), (-big, big)]
    for a, b, d in rows:
        poly = cut(poly, a, b, d)
    return poly


def cases(rng: random.Random, count: int) -> list[tuple[int, ...]]:
    out = []
    while len(out) < count:
        depth = rng.choice([0, 0, 1, 2, 3, 5, 8, 10])
        b = 200 * 3**depth
        a = rng.randint(0, math.isqrt(2 * b * b) - b)
        c, h, e = b * b - a * a, 2 * a * b, b * b + a * a
        num = (AQ + b - 1) // b
        if e > 2 * 10**14 or num > AQ // 20:
            continue
        px, py = 4 * G + rng.randint(0, G), 4 * G + rng.randint(0, G)
        w, hgt = rng.randint(G // 64, G), rng.randint(G // 64, G)
        if rng.random() < 0.5:  # a typical cell of a table
            w, hgt = rng.randint(G // 40, G // 5), rng.randint(G // 40, G // 5)
        style = rng.random()
        if style < 0.6:  # a cell near the boundary of the tile
            angle = rng.uniform(0, 2 * math.pi)
            reach = rng.uniform(0.3, 0.8) * G
            mx, my = px + int(reach * math.cos(angle)), py + int(reach * math.sin(angle))
        else:
            mx, my = px + rng.randint(-G, G), py + rng.randint(-G, G)
        x0, y0 = mx - w // 2, my - hgt // 2
        bw, bh = (rng.randint(0, G // 16), rng.randint(0, G // 16)) if rng.random() < 0.7 else (0, 0)
        out.append((c, h, e, num, x0, y0, x0 + w, y0 + hgt, px, py, bw, bh))
    return out


def judge(case: tuple[int, ...], answer: tuple[int, int, int, int]) -> dict[str, Any]:
    c, h, e, num, x0, y0, x1, y1, px, py, bw, bh = case
    shortcut, green, inside, _inner = answer
    rows = halfplanes(c, h, e, num)
    rect: list[Point] = [
        (Fraction(x0 - px), Fraction(y0 - py)), (Fraction(x1 - px), Fraction(y0 - py)),
        (Fraction(x1 - px), Fraction(y1 - py)), (Fraction(x0 - px), Fraction(y1 - py)),
    ]
    poly = rect
    for a, b, d in rows:
        poly = cut(poly, a, b, d)
        if len(poly) < 3:
            break
    exact = twice_area(poly) / 2**13 if len(poly) >= 3 else Fraction(0)  # in units of 1/M at density one
    whole = Fraction(2 * (x1 - x0) * (y1 - y0), 2**13)
    truly_inside = all(
        a * (x - px - qx) + b * (y - py - qy) <= d
        for a, b, d in rows for x in (x0, x1) for y in (y0, y1) for qx in (0, bw) for qy in (0, bh)
    )
    return {
        "short_over": shortcut > exact, "green_over": green > exact,
        "short_excess": float(shortcut - exact) / M, "green_excess": float(green - exact) / M,
        "false_enclosure": bool(inside) and not truly_inside, "enclosed": bool(inside), "truly_enclosed": truly_inside,
        "partial": 0 < exact < whole, "empty": exact == 0, "full": exact == whole,
        "short_gap": float(exact - shortcut) / M, "green_gap": float(exact - green) / M,
    }


def octagon_in_squares(rng: random.Random, count: int) -> dict[str, Any]:
    """P against the unit squares at the ends and the middle of its bin, exactly."""
    worst = Fraction(-1)
    bad = 0
    for _ in range(count):
        depth = rng.choice([0, 1, 2, 3, 5, 8, 10])
        b = 200 * 3**depth
        a = rng.randint(0, math.isqrt(2 * b * b) - b)
        c, h, e = b * b - a * a, 2 * a * b, b * b + a * a
        num = (AQ + b - 1) // b
        if e > 2 * 10**14:
            continue
        verts = octagon(halfplanes(c, h, e, num))
        for t in (Fraction(max(0, 2 * a - 1), 2 * b), Fraction(a, b), Fraction(2 * a + 1, 2 * b)):
            cos, sin = (1 - t * t) / (1 + t * t), 2 * t / (1 + t * t)
            for x, y in verts:
                reach = max(abs(cos * x + sin * y), abs(-sin * x + cos * y)) - Fraction(G, 2)
                worst = max(worst, reach / G)
                if reach > 0:
                    bad += 1
    return {"bins": count, "vertices_outside_a_square": bad, "largest_reach_beyond_the_half_side": float(worst)}


def build(engine: Path, shim: Path, work: Path, name: str) -> Path | None:
    source = (engine / "smallhigh/speedup/split.cpp").read_text(encoding="utf-8")
    if name != "original":
        old, new, which, _ = MUTANTS[name]
        parts = source.split(old)
        if len(parts) < which + 2:
            raise ValueError(f"mutation site of {name} not found")
        source = old.join(parts[: which + 1]) + new + old.join(parts[which + 1 :])
    target = work / f"split-{name}.cpp"
    target.write_text(source, encoding="utf-8")
    binary = work / f"shim-{name}"
    done = subprocess.run(
        ["g++", "-O2", "-std=c++17", "-Wno-psabi", f'-DSPLIT_PATH="{target}"', str(shim), "-o", str(binary)],
        capture_output=True, text=True, check=False,
    )
    if done.returncode:
        sys.stderr.write(done.stderr[-2000:])
        return None
    return binary


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("engine", type=Path)
    parser.add_argument("shim", type=Path)
    parser.add_argument("work", type=Path)
    parser.add_argument("out", type=Path)
    parser.add_argument("--cases", type=int, default=4000)
    parser.add_argument("--seed", type=int, default=1513)
    args = parser.parse_args()
    args.work.mkdir(parents=True, exist_ok=True)
    rng = random.Random(args.seed)
    batch = cases(rng, args.cases)
    text = "".join(" ".join(map(str, c)) + "\n" for c in batch)
    report: dict[str, Any] = {"seed": args.seed, "cases": len(batch), "octagon_in_squares": octagon_in_squares(rng, 300)}
    lines = [f"cases {len(batch)}, seed {args.seed}", f"octagon against the squares of its bin: {json.dumps(report['octagon_in_squares'])}"]
    failed = report["octagon_in_squares"]["vertices_outside_a_square"] > 0
    for name in ["original", *MUTANTS]:
        binary = build(args.engine, args.shim, args.work, name)
        if binary is None:
            report[name] = {"built": False}
            failed = True
            continue
        done = subprocess.run([str(binary)], input=text, capture_output=True, text=True, check=False)
        answers = [tuple(int(v) for v in row.split()) for row in done.stdout.splitlines()]
        row: dict[str, Any] = {"built": True, "exit": done.returncode, "answered": len(answers)}
        if name != "original":
            row["mutation"] = MUTANTS[name][3]
        if done.returncode or len(answers) != len(batch):
            row["verdict"] = "the engine's own check stopped it" if name != "original" else "FAILED TO RUN"
            failed = failed or name == "original"
        else:
            judged = [judge(c, a) for c, a in zip(batch, answers)]  # type: ignore[arg-type]
            row.update({
                "partial_cells": sum(1 for j in judged if j["partial"]),
                "empty_cells": sum(1 for j in judged if j["empty"]),
                "full_cells": sum(1 for j in judged if j["full"]),
                "short_clip_above_exact": sum(1 for j in judged if j["short_over"]),
                "green_clip_above_exact": sum(1 for j in judged if j["green_over"]),
                "largest_short_excess": max(j["short_excess"] for j in judged),
                "largest_green_excess": max(j["green_excess"] for j in judged),
                "median_short_gap_on_partial": sorted(j["short_gap"] for j in judged if j["partial"])[
                    sum(1 for j in judged if j["partial"]) // 2
                ],
                "largest_short_gap": max(j["short_gap"] for j in judged),
                "enclosed": sum(1 for j in judged if j["enclosed"]),
                "truly_enclosed": sum(1 for j in judged if j["truly_enclosed"]),
                "false_enclosures": sum(1 for j in judged if j["false_enclosure"]),
            })
            caught = row["short_clip_above_exact"] + row["green_clip_above_exact"] + row["false_enclosures"]
            if name == "original":
                row["verdict"] = "no violation" if caught == 0 else "VIOLATION"
                failed = failed or caught > 0
            else:
                row["verdict"] = "caught" if caught else "blind: the test does not see this mutation"
        report[name] = row
        lines.append(f"{name}: {json.dumps(row)}")
    report["failed"] = failed
    args.out.write_text(json.dumps(report, indent=1) + "\n", encoding="utf-8")
    sys.stdout.write("\n".join(lines) + "\n")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
