"""The one inequality of PROOF.md Step 5 that this review did not settle by algebra alone.

For a half width H(t) = (p + q t) / (2 A sqrt(1 + t^2)) with (p, q) = 2 L (cos phi, sin phi),
H''(t) = (L / A) g(t, phi), g = ((2 t^2 - 1) cos phi - 3 t sin phi) / (1 + t^2)^(5/2).
PROOF.md and verify.rs use g <= min(2 t, 65/100) for 0 <= t <= 1 and -pi/4 <= phi <= pi/2.

Where phi >= 0 the inequality is algebra: for t <= 1/sqrt(2) both terms of the numerator
are <= 0, and for t >= 1/sqrt(2) the numerator is at most 2 t^2 - 1 <= 1 while
(1 + t^2)^(5/2) >= 1.5^2.5 > 2.75, so g < 0.37 < 65/100 <= 2 t. This program settles the
rest, -pi/4 <= phi <= 0: it bounds the slack min(2 t, 65/100) - g from below on a grid and
turns the grid into a statement about the whole rectangle with a Lipschitz bound: there
|dg/dt| <= 12 and |dg/dphi| <= 4 (termwise, in a comment below), and min(2 t, 65/100) is
2-Lipschitz in t, so between grid points the slack falls by at most (14 dt + 4 dphi) / 2.
It also prints the least slack on a grid of the part with phi >= 0.

It also evaluates the actual second derivatives of the 14 half widths H0 and H1 on each
slope range against (LEN100 / (100 A)) * min(2 t, 65/100), by central differences in
50-digit arithmetic, as a check that the reduction to g is right.

Run: python3 -I r1526_bounds.py
"""

import math

import mpmath as mp
import numpy as np


def main() -> int:
    nt, nphi = 8001, 4001
    t = np.linspace(0.0, 1.0, nt)[:, None]

    def slack_on(phi_lo, phi_hi):
        phi = np.linspace(phi_lo, phi_hi, nphi)[None, :]
        g = ((2 * t * t - 1) * np.cos(phi) - 3 * t * np.sin(phi)) / (1 + t * t) ** 2.5
        slack = np.minimum(2 * t, 0.65) - g
        i = np.unravel_index(np.argmin(slack), slack.shape)
        return float(slack[i]), float(t[i[0], 0]), float(phi[0, i[1]])

    least, at_t, at_phi = slack_on(-math.pi / 4, 0.0)
    dt, dphi = 1.0 / (nt - 1), (math.pi / 4) / (nphi - 1)
    fall = (14 * dt + 4 * dphi) / 2
    print("phi in [-pi/4, 0]: grid", nt, "x", nphi, "least slack", least, "at t", at_t, "phi", at_phi)
    print("largest fall between grid points (Lipschitz)", fall)
    print("slack on the whole rectangle is at least", least - fall, "-> inequality holds there:", least - fall > 0)
    least2, at_t2, at_phi2 = slack_on(0.0, math.pi / 2)
    print("phi in [0, pi/2] (settled by algebra): grid least slack", least2, "at t", at_t2, "phi", at_phi2, "-> nonnegative:", least2 >= -1e-15)
    # Lipschitz constants, termwise on 0 <= t <= 1: g = N / D with
    #   N = (2 t^2 - 1) cos(phi) - 3 t sin(phi), |N| <= 4, |dN/dt| <= 4 + 3 = 7, |dN/dphi| <= 1 + 3 = 4,
    #   D = (1 + t^2)^(5/2) >= 1, (dD/dt) / D^2 = 5 t (1 + t^2)^(-7/2) <= 5/4,
    # so |dg/dt| <= 7 + 4 * 5/4 = 12 and |dg/dphi| <= 4.
    mp.mp.dps = 50
    rays = [(8, 1, 571), (4, 1, 292), (2, 1, 159), (1, 1, 100), (1, 2, 159), (1, 4, 292), (1, 8, 571)]
    cuts = [mp.mpf(0), mp.mpf(1) / 8, mp.mpf(1) / 4, mp.mpf(1) / 2, mp.mpf(1)]
    worst = mp.mpf(-10)
    hstep = mp.mpf(10) ** -12
    for a, b, length in rays:
        for kind in (0, 1):
            def hh(x, a=a, b=b, kind=kind):
                r = mp.sqrt(1 + x * x)
                if kind == 0:
                    return (a + b * x + abs(b - a * x)) / (2 * a * r)
                return (b + a * x + abs(a - b * x)) / (2 * a * r)
            for c0, c1 in zip(cuts, cuts[1:]):
                for j in range(1, 400):
                    x = c0 + (c1 - c0) * j / 400
                    second = (hh(x + hstep) - 2 * hh(x) + hh(x - hstep)) / hstep**2
                    bound = mp.mpf(length) / (100 * a) * min(2 * x, mp.mpf(65) / 100)
                    worst = max(worst, second - bound)
    print("14 half widths, 2 kinds, 4 slope ranges, 399 interior slopes each: largest H'' minus its bound", mp.nstr(worst, 8), "-> never above:", worst <= 0)
    lens = [(a, b, length, math.ceil(100 * math.sqrt((a * a + b * b) / 2) - 1e-12)) for a, b, length in rays]
    print("LEN100 against ceil(100 sqrt((a^2+b^2)/2)):", all(x[2] == x[3] for x in lens), [x[3] for x in lens])
    # the two Step 6 minorants, on a grid in 50 digits
    w1 = w2 = mp.mpf(10)
    for j in range(1, 2001):
        x = mp.mpf(j) / 2000 / 128
        r = mp.sqrt(1 + x * x)
        w1 = min(w1, (r - 1) / (2 * x) - mp.mpf(65535) / 262144 * x)
        w2 = min(w2, ((1 + x) / (2 * r) - mp.mpf(1) / 2) / x - (mp.mpf(1) / 2 - mp.mpf(65) / 256 * x))
    print("Step 6 minorants on (0, 1/128], 2000 slopes: least slack", mp.nstr(w1, 6), mp.nstr(w2, 6), "-> both nonnegative:", w1 >= 0 and w2 >= 0)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
