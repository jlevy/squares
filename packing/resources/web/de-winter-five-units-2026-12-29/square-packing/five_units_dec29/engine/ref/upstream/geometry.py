"""Run the common angular and spatial subdivision for finite and periodic measures."""
from concurrent.futures import ThreadPoolExecutor
from fractions import Fraction as F
from math import ceil, floor
import os
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
G, M, DS, AQ = 2**30, 2**48, 2**32, 10**7


def compile_checker(work, name, *flags):
    binary = work / name
    subprocess.run([os.environ.get("CXX", "c++"), "-std=c++17", "-O3",
                    "-fsanitize=undefined", "-fno-sanitize-recover=all", *flags,
                    ROOT / (name + ".cpp"), "-o", binary], check=True)
    return binary


def write_grid(path, rows):
    """Use inward rounding for clipping and outward rounding for enclosure."""
    with path.open("w") as out:
        print(len(rows), file=out)
        for (x, y, X, Y), mass in rows:
            inner = ceil(x*G), ceil(y*G), floor(X*G), floor(Y*G)
            outer = floor(x*G), floor(y*G), ceil(X*G), ceil(Y*G)
            density = floor(DS * mass / ((X-x)*(Y-y)))
            assert min(outer) >= 0 and max(outer) < 12*G
            assert inner[0] < inner[2] and inner[1] < inner[3]
            assert 0 < density < 2**63 and 0 < mass < 4
            assert 2*(outer[2]-outer[0])*(outer[3]-outer[1])*density < 2**126
            print(*inner, *outer, density, floor(mass*M), file=out)


def angle_tree(j, depth, box, path):
    """Each (a,b) covers [(2a-1)/(2b), (2a+1)/(2b)] in tan(theta/2)."""
    bins = [(j, 200, 0)]
    rows = []
    for a, b, d in bins:
        first = len(bins)
        if d < depth:
            for r in (3*a-1, 3*a, 3*a+1):
                # Retain precisely the children meeting [0, sqrt(2)-1].
                if r >= 0 and (2*r-1+6*b)**2 < 2*(6*b)**2:
                    bins.append((r, 3*b, d+1))
            assert len(bins) > first
        p, q = max(0, 2*a-1), 2*b
        span = F(G*(q*q+2*p*q-p*p), 2*(q*q+p*p))
        x, y, X, Y = box(span, 2*a+1, q)
        assert 0 <= x <= X and 0 <= y <= Y
        assert b*b+a*a <= 10**13
        rows.append((b*b-a*a, 2*a*b, b*b+a*a, G//2, 0,
                     x, y, X, Y, (AQ+b-1)//b, first, len(bins)-first))
    with path.open("w") as out:
        print(len(rows), file=out)
        for row in rows:
            print(*row, file=out)


def replay(work, binary, workers, label, rows, box, depth, *, wall=False):
    """For a wall, a separate small-angle proof extends to tan(theta/2)=0.01."""
    grid = work / "grid"
    write_grid(grid, rows)
    first = 2 if wall else 0
    assert (2*83+1+400)**2 >= 2*400**2
    assert first == 0 or F(2*first-1, 400) <= F(1, 100)

    def job(j):
        path = work / str(j)
        angle_tree(j, depth(j), box, path)
        r = subprocess.run([binary, grid, path, "30000000"], capture_output=True, text=True)
        fields = r.stdout.split()
        if r.returncode or len(fields) != 7 or fields[0] != "PASS":
            raise RuntimeError((label, j, r.stdout, r.stderr))
        nodes, leaves, _, _, least, changes = map(int, fields[1:])
        assert leaves > 0 and least >= M
        return nodes, leaves, least, changes

    with ThreadPoolExecutor(workers) as pool:
        blocks = list(pool.map(job, range(first, 84)))
    assert len(blocks) == 84-first
    print("PASS", label, "roots", len(blocks), "nodes", sum(t[0] for t in blocks),
          "leaves", sum(t[1] for t in blocks), "least", min(t[2] for t in blocks),
          "angular splits", sum(t[3] for t in blocks), flush=True)
