"""Reconstruct the periodic inputs from the pinned raw witnesses. Python 3.10+.
With --geometry, also run the original C++ covering checker on every base board.
"""
import argparse
import subprocess
import tempfile
from bisect import bisect_right
from collections import defaultdict
from dataclasses import dataclass
from fractions import Fraction as F
from hashlib import sha256
from pathlib import Path

PIN = "03286901c9b91389e570e367b8ab7e10ac9c923e77b5a552d52441687743c0e3"
G = 10**9
D = 2**24
P = F(16777753, D)


def check(ok, detail):
    if not ok:
        raise ArithmeticError(str(detail))


def read_pinned(root):
    listing = (root / 'SHA256SUMS').read_bytes()
    check(sha256(listing).hexdigest() == PIN, 'wrong witness distribution')
    expected = {filename: digest for digest, filename in
                (line.split() for line in listing.decode().splitlines())}

    def read(name):
        data = (root / name).read_bytes()
        check(sha256(data).hexdigest() == expected[name], name)
        return data.decode('utf-8').splitlines()
    return read


@dataclass(frozen=True)
class Pattern:
    b: F
    c: int
    C: F
    S: F
    q: F
    bands: tuple


def layer_bands(knots, minimum):
    """Collect connected superlevel intervals at each height up to density one."""
    left = knots[len(minimum)]
    levels = sorted({D} | {z for z in minimum if 0 < z < D})
    last = 0
    bands = defaultdict(int)
    for level in levels:
        width = 0
        for i, height in enumerate(minimum):
            if height >= level:
                width += knots[i+1] - knots[i]
            elif width:
                # One jump disappears if the interval starts at the outer wall.
                bands[width, 1 if width == knots[i] else 2] += level-last
                width = 0
        if width:
            # The interval joins the density-one core, replacing its old jump.
            bands[width, -1 if width == left else 0] += level-last
        last = level
    return tuple(sorted(bands.items()))


def unpack(name, lines):
    meta, knots, heights, *payload = [list(map(int, s.split())) for s in lines]
    grid, size, target, n, h = meta
    check(grid == target == G and size == G*F(name), name)
    check(len(knots) == n+1 and knots[0] == 0 and knots[-1] == size, name)
    check(len(heights) == h and heights[0] >= 0 and heights[-1] <= size, name)
    for seq in (knots, heights):
        check(seq == sorted(set(seq)) and seq == [size-x for x in reversed(seq)], name)
    check(min(min(row) for row in payload) >= 0, "negative density")
    a = (n+1)//2
    check(len(payload) == a+(h+1)//2, name)

    # Eight symmetry images of each triangular input value.
    cells = [[None]*n for _ in range(n)]
    for i, row in enumerate(payload[:a]):
        check(len(row) == a-i, name)
        for j, value in enumerate(row, i):
            for x in (i, n-1-i):
                for y in (j, n-1-j):
                    cells[x][y] = cells[y][x] = value
    rails = {}
    for y, row in zip(heights, payload[a:]):
        check(len(row) == a, name)
        full = row + row[:n-a][::-1]
        if any(full):
            rails[y] = rails[size-y] = full

    # Largest integer depth leaving at least 1+sqrt(2) units in the core.
    depth = 0
    while size-2*(depth+1)*G-G >= 0 and (size-2*(depth+1)*G-G)**2 >= 2*G*G:
        depth += 1
    left, right = depth*G, size-depth*G
    check(left > 0 and right-left > G and (right-left-G)**2 >= 2*G*G, "core too narrow")
    check(left in knots and right in knots, "missing core boundary")

    def interval(x):
        return bisect_right(knots, x)-1

    # Both partitions must be refined before comparing translated densities.
    stops = sorted({v for x in knots for v in (x, x-G) if left <= v <= right-G}
                   | {left, right-G})
    for x in stops[:-1]:
        i, j = interval(x), interval(x+G)
        check(cells[i] == cells[j] and all(row[i] == row[j] for row in rails.values()),
              ("tangential translation", name, x))
    for y, row in rails.items():
        if left <= y <= right:
            for yp in (y-G, y+G):
                if left <= yp <= right:
                    check(rails.get(yp) == row, ("normal translation", name, y, yp))
    core = range(interval(left), interval(right))
    check(all(cells[i][j] == P*D for i in core for j in core), "core density")
    check(not any(row[i] for y, row in rails.items() if left <= y <= right for i in core),
          "line mass in the core")

    def spans(lo, hi):
        for i, (x, y) in enumerate(zip(knots, knots[1:])):
            width = min(y, hi)-max(x, lo)
            if width > 0:
                yield i, width

    def rail_mass(lo, hi, other):
        # Half-open strips include their far edge only at the board boundary.
        return sum(row[i]*w for z, row in rails.items()
                   if lo <= z < hi or z == hi == size for i, w in other)

    def mass(x1, x2, y1, y2):
        xs, ys = list(spans(x1, x2)), list(spans(y1, y2))
        bulk = sum(cells[i][j]*w*v for i, w in xs for j, v in ys)
        line = rail_mass(x1, x2, ys) + rail_mass(y1, y2, xs)
        return F(bulk+D*line, D*G*G)

    C = mass(0, size, 0, size)
    S = mass(left, left+G, 0, size)
    check(mass(0, size, right-G, right) == S, "strip phase")
    check(mass(left, left+G, right-G, right) == P, "period intersection")
    for x in stops:
        check(mass(x, x+G, 0, size) == S, ("strip translation", name, x))

    lowest = [min(cells[i][j] for j in core) for i in range(interval(left))]
    q = F(sum(y*w for y, (_, w) in zip(lowest, spans(0, left))), D*G)
    q += F(sum(min(row[j] for j in core) for y, row in rails.items() if y < left), G)
    return Pattern(F(name), depth, C, S, q, layer_bands(knots, lowest))


def encode(patterns):
    lines = ["base,depth,C,S,q,bands"]
    for p in patterns:
        bands = " ".join(f"{w}/{n}/{h}" for (w, n), h in p.bands)
        lines.append(f"{p.b},{p.c},{p.C},{p.S},{p.q},{bands}")
    return "\n".join(lines) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--geometry", action="store_true", help="compile and replay the 62 boards")
    parser.add_argument("--jobs", type=int, default=2, help="C++ threads per board")
    parser.add_argument("--cxx", default="c++")
    args = parser.parse_args()
    here = Path(__file__).resolve().parent
    root = here / "winter"
    read = read_pinned(root)
    read("LICENSE")
    read("src/check.cpp")
    names = sorted(f.stem for f in (root / "witnesses").glob("*.txt"))
    check(len(set(map(F, names))) == 62, "expected 62 distinct sides")
    patterns = [unpack(name, read("witnesses/" + name + ".txt")) for name in names]
    check(encode(patterns) == (here / "profiles.csv").read_text(), "profile mismatch")
    print("Rebuilt all 62 profiles from the pinned boards.", flush=True)
    if not args.geometry:
        return
    check(args.jobs > 0, "positive thread count required")
    with tempfile.TemporaryDirectory() as tmp:
        exe = Path(tmp) / "check"
        subprocess.run([args.cxx, "-std=c++17", "-O3", "-pthread",
                        str(root / "src/check.cpp"), "-o", str(exe)], check=True)
        for i, name in enumerate(names, 1):
            line = subprocess.run(
                [str(exe), str(root / "witnesses" / (name + ".txt")), str(args.jobs)],
                stdout=subprocess.PIPE, text=True, check=True).stdout.strip()
            check(len(line.splitlines()) == 1 and line.startswith(f"PASS side {F(name)*G}/{G} "),
                  (name, line))
            print(f"{i}/{len(names)} {line}", flush=True)


if __name__ == "__main__":
    main()
