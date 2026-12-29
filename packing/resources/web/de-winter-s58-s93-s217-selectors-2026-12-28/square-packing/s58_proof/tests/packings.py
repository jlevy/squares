"""The table on real packings, with code that is separate from verify.cpp and follows the definition in PROOF.md.

python3 packings.py ../data58.txt        (needs numpy, takes the packings whose side is a little below the side of the board)
"""
import json
import os
import sys

import numpy as np

here = os.path.dirname(os.path.abspath(__file__))
words = open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(here, "..", "data58.txt")).read().split()
K, U, nh, ns, W = map(int, words[:5])
at = 5
heights = np.array(words[at:at + nh], float) / U; at += nh
ends = np.array(words[at:at + ns + 1], float) / U; at += ns + 1
rows = int(words[at]); at += 1
table = np.array(words[at:at + 17 * rows], float).reshape(rows, 17); at += 17 * rows
n, tn, td = map(int, words[at:at + 3])
threshold = tn / td
h, a, b = heights[table[:, 0].astype(int)], ends[table[:, 1].astype(int)], ends[table[:, 1].astype(int) + 1]
w, f = table[:, 2] / W, table[:, 3:] / 128
rays = np.array([(8, 1), (4, 1), (2, 1), (1, 1), (1, 2), (1, 4), (1, 8)], float)
fan = np.vstack([[1, 0], rays, [0, 1]])


def shift(v):
    """f(v) for every row of the table, v in the upper half plane."""
    half = 0 if v[0] >= 0 else 7
    values = np.c_[np.zeros(rows), f[:, half:half + 7], np.zeros(rows)]
    for i in range(8):
        c = np.linalg.solve(np.array([fan[i], fan[i + 1]]).T, [abs(v[0]), v[1]])
        if c.min() >= -1e-12:
            return c[0] * values[:, i] + c[1] * values[:, i + 1]


def claimed(x, y, angle):
    """For every row the interval of X on [a,b] that the square claims."""
    u = np.array([np.cos(angle), np.sin(angle)]); v = np.array([-u[1], u[0]])
    lo, hi, meets = a.copy(), b.copy(), np.ones(rows, bool)
    tests = [((1., 0.), 0.), ((0., 1.), 0.)]
    tests += [((s * r[0], r[1]), f[:, i + (0 if s > 0 else 7)]) for s in (1, -1) for i, r in enumerate(rays)]
    tests += [(tuple(d if d[1] > 0 else -d), None) for d in (u, v)]
    for d, value in tests:
        d = np.array(d)
        if value is None:
            value = shift(d)
        half = (abs(d @ u) + abs(d @ v)) / 2
        rest = h * d[1] + value - x * d[0] - y * d[1]          # |X d0 + rest| <= half
        if abs(d[0]) < 1e-14:
            meets &= np.abs(rest) <= half
        else:
            e = np.sort([(-half - rest) / d[0], (half - rest) / d[0]], axis=0)
            lo, hi = np.maximum(lo, e[0]), np.minimum(hi, e[1])
    return lo, np.where(meets, hi, lo - 1)


def images(x, y, angle):
    for g in range(8):
        p, q, t = x, y, angle
        if g & 4: p, q, t = q, p, np.pi / 2 - t
        if g & 1: p, t = K - p, np.pi - t
        if g & 2: q, t = K - q, -t
        yield g, p, q, t % (np.pi / 2)


weight = 8 * (w * (b - a)).sum()
print(f"total weight {weight:.6f}, threshold {threshold}")
good = True
for count, squares in json.load(open(os.path.join(here, "packings.json")))["packings"].items():
    p = np.array(squares); r = (abs(np.cos(p[:, 2])) + abs(np.sin(p[:, 2]))) / 2
    side = max((p[:, 0] + r).max(), (p[:, 1] + r).max())
    if not K - .7 < side <= K:
        continue
    p[:, :2] *= K / side * (1 - 1e-9)                         # spread the centres over the board
    p[:, 2] = np.where(abs(np.sin(2 * p[:, 2])) < 1e-6, p[:, 2] + 1e-5, p[:, 2])
    sums, use = [], {}
    for x, y, t in p:
        total = 0.
        for g, *q in images(x, y, t):
            lo, hi = claimed(*q); size = np.maximum(hi - lo, 0); total += (w * size).sum()
            for j in np.nonzero(size)[0]: use.setdefault((g, j), []).append((lo[j], hi[j]))
        sums.append(total)
    overlap = max((x[1] - y[0] for v in use.values() for x, y in zip(sorted(v), sorted(v)[1:])), default=0)
    ok = min(sums) >= threshold and sum(sums) <= weight and overlap < 1e-9
    good &= ok
    print(f"{count} squares, side {side:.6f}: least claim {min(sums):.6f}, sum {sum(sums):.6f}, overlap of claims {max(overlap, 0):.1e} {'ok' if ok else 'WRONG'}")
print("passed" if good else "FAILED")
sys.exit(int(not good))
