"""Two disjoint squares never claim the same selector: random pairs of squares that just do not touch and random shifts.

python3 pairs.py        (needs numpy)
"""
import numpy as np

rng = np.random.default_rng(3)
rays = np.array([(8, 1), (4, 1), (2, 1), (1, 1), (1, 2), (1, 4), (1, 8)], float)
fan = np.vstack([[1, 0], rays, [0, 1]])


def shift(a, b, values):
    g = np.r_[0, values, 0]
    for i in range(8):
        c = np.linalg.solve(np.array([fan[i], fan[i + 1]]).T, [a, b])
        if c.min() >= -1e-12:
            return c @ g[i:i + 2]


def claimed(centre, angle, h, right, left):
    """Interval of X, or None. right and left: the shift at (a,b) and at (-a,b)."""
    c, s = np.cos(angle), np.sin(angle); d = h - centre[1]; r = (c + s) / 2
    if abs(d) > r:
        return None
    ends = [(-r, r)]
    for (a, b), f, g in zip(rays, right, left):
        p, q = (abs(a * c + b * s) + abs(-a * s + b * c)) / 2, (abs(-a * c + b * s) + abs(a * s + b * c)) / 2
        ends += [((-p - d * b - f) / a, (p - d * b - f) / a), ((-q + d * b + g) / a, (q + d * b + g) / a)]
    f, g = shift(c, s, right), shift(s, c, left)
    ends += [((-.5 - d * s - f) / c, (.5 - d * s - f) / c), ((-.5 + d * c + g) / s, (.5 + d * c + g) / s)]
    lo, hi = max(e[0] for e in ends), min(e[1] for e in ends)
    return (lo + centre[0], hi + centre[0]) if hi > lo else None


def gap(p, s, t):
    """Largest separation of two unit squares over the normals of their sides."""
    half = lambda x: (abs(np.cos(x)) + abs(np.sin(x))) / 2
    return max(abs(p[0] * np.cos(q) + p[1] * np.sin(q)) - half(s - q) - half(t - q) for q in (s, s + np.pi / 2, t, t + np.pi / 2))


both, worst = 0, -np.inf
for _ in range(60000):
    s, t = rng.uniform(1e-3, np.pi / 2 - 1e-3, 2); way = rng.uniform(0, 2 * np.pi); lo, hi = 0., 2.
    for _ in range(40):
        m = (lo + hi) / 2
        if gap((m * np.cos(way), m * np.sin(way)), s, t) > 1e-9: hi = m
        else: lo = m
    size = rng.choice([.05, .3, 1.]); right, left = rng.normal(0, size, (2, 7)); h = rng.uniform(-.7, .7)
    a, b = claimed((0, 0), s, h, right, left), claimed((hi * np.cos(way), hi * np.sin(way)), t, h, right, left)
    if a and b:
        both += 1; worst = max(worst, min(a[1], b[1]) - max(a[0], b[0]))
print(f"60000 pairs, both squares claim part of the line in {both} of them, largest overlap {worst:.1e}")
print("passed" if worst < 0 else "FAILED")
