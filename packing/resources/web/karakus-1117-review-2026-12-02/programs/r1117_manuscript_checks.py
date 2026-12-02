"""Checks of the elementary steps of the two manuscripts of issue 1117, lane r1117.

Written from the manuscripts' statements (read at the pin 258736fc after the statement
audit was frozen), sharing no code with the source. Standard library only. It decides
nothing about the two theorems: those rest on the Lean build. It tests the steps of the
papers that can be tested without the analysis, so that the review's "re-derived" has a
receipt, and each test has a control that must fail.

M1  The exponent of paper 1. Its master inequality (the display before the parameter
    choice in the section on the rigidity exponent) bounds A_{<=T/E} / E^2 by a sum of six
    terms, with E the waste and T, M, R free. Writing T = E^t, M = E^mu, R = E^r, the
    seam bound is k <~ E^(2 - m) with m = min(t, mu, 1 - mu - t, 1 - r, 2 - mu - 2r,
    r - t) (the cost E / tau with tau = T / E is the term t). The program checks, in exact
    rationals, that the paper's choice t = mu = 1/3, r = 2/3 gives m = 1/3, and that no
    choice gives more, by the certificate 2(r - t) + 2t + mu + (2 - mu - 2r) = 2 >= 6m,
    and by a rational grid. So the inequality as stated gives k <~ E^(5/3) and no better.
M2  The exponent of paper 2. Its last display is b <~ E^2 + E^2 / t + E A_{<=Kt}; with
    t = T / E and paper 1's bound the exponent is 3 - min(t, m) and is least at 8/3.
M3  The mixed-mode identity of paper 1 (its expansion of S(a) S(b)): for a unit square Q
    with centre (x, y) and angle th, and integers m, n with m n != 0, the integral of
    exp(2 pi i (m X + n Y)) over Q equals exp(2 pi i (m x + n y)) S(a) S(b) with
    a = m cos th + n sin th, b = -m sin th + n cos th, S(t) = sin(pi t) / (pi t), and
    this is -th^2 exp(2 pi i (m (x - 1/2) + n (y - 1/2))) + O(M th^3). Checked against a
    product Simpson quadrature and on a range of angles; the constant of the O is
    measured.
M4  The chord profile of paper 2: a horizontal line at height y_Q + d meets a unit square
    of inclination al in a chord of length sec(al) for |d| < r = (cos al - sin al) / 2,
    the chords outside that band have total area tan(al) <= 2 al, and
    | |d| - 1/2 | <= al wherever an end chord has positive length.
M5  The marked-tile lemma of paper 2: if al <= 1/16 and a height in H (distance at least
    1/4 from the integers) cuts an end section of Q, then y - (v + 1/2) is at distance at
    least 1/8 from the integers at every point of Q. The least distance found is
    reported.
M6  The drift identity of paper 1: 1 - cos th - tan th sin th = 1 - sec th, and the
    parity of the four-copy waste, (2k + 1)^2 - 4n = 1 mod 4.

M1 also reports that three sub-families of the six terms each force m <= 1/3 alone:
(1/T, T/R, R/E), (1/T, 1/M, MT/E) and (1/T, 1/M, T/R, MR^2/E^2).

Controls, each of which must FAIL: M1 with the three terms that have E in the denominator
dropped (the optimum is then above 1/3); M3 with the sign of th^2 flipped; M4 with the band (cos al + sin al) / 2;
M5 at al = 1/7, where the lemma's bound 1/4 - 2 al falls below 1/8.

Usage: python -I r1117_manuscript_checks.py > out/manuscript-checks.json
"""

from __future__ import annotations

import cmath
import json
import math
import sys
from fractions import Fraction as Fr
from itertools import product


TERMS = ("1/T", "1/M", "MT/E", "R/E", "MR^2/E^2", "T/R")


def m_of(t: Fr, mu: Fr, r: Fr, *, drop: frozenset[str] = frozenset()) -> Fr:
    """The exponent gained: the least of the six terms' exponents, negated."""
    exps = dict(zip(TERMS, (t, mu, 1 - mu - t, 1 - r, 2 - mu - 2 * r, r - t), strict=True))
    return min(v for k, v in exps.items() if k not in drop)


def m1(*, drop: frozenset[str] = frozenset()) -> dict[str, object]:
    third = Fr(1, 3)
    at_choice = m_of(third, third, Fr(2, 3), drop=drop)
    # Certificate: 2 (r - t) + 2 t + mu + (2 - mu - 2 r) is identically 2, and each
    # bracket is at least m, so 6 m <= 2. Checked as an identity on a rational grid.
    grid = [Fr(i, 24) for i in range(0, 49)]
    identity = all(
        2 * (r - t) + 2 * t + mu + (2 - mu - 2 * r) == 2
        for t, mu, r in product(grid[:9], grid[:9], grid[:9])
    )
    best = max(
        (m_of(t, mu, r, drop=drop), t, mu, r)
        for t, mu, r in product(grid, grid, grid)
    )
    ok = at_choice == third and identity and best[0] == third
    # Which sub-families of terms already force m <= 1/3: each is a separate obstruction.
    forcing = {}
    if not drop:
        for keep in (("1/T", "T/R", "R/E"), ("1/T", "1/M", "MT/E"),
                     ("1/T", "1/M", "T/R", "MR^2/E^2")):
            dropped = frozenset(TERMS) - frozenset(keep)
            forcing[" + ".join(keep)] = str(
                max(m_of(t, mu, r, drop=dropped) for t, mu, r in product(grid, grid, grid))
            )
    return {
        "terms_forcing_one_third_alone": forcing,
        "m_at_paper_choice": str(at_choice),
        "certificate_identity": identity,
        "grid_step": "1/24 on [0, 2]^3",
        "grid_best": [str(v) for v in best],
        "seam_exponent": str(2 - best[0]),
        "pass": ok,
    }


def m2() -> dict[str, object]:
    grid = [Fr(i, 24) for i in range(0, 49)]
    best = min(
        (3 - min(t, m_of(t, mu, r)), t, mu, r) for t, mu, r in product(grid, grid, grid)
    )
    return {"least_exponent": str(best[0]), "at": [str(v) for v in best[1:]],
            "pass": best[0] == Fr(8, 3)}


def sinc(t: float) -> float:
    return 1.0 if t == 0 else math.sin(math.pi * t) / (math.pi * t)


def square_mode_quadrature(x: float, y: float, th: float, m: int, n: int, k: int = 120) -> complex:
    """Product Simpson rule for the integral of exp(2 pi i (m X + n Y)) over the square."""
    c, s = math.cos(th), math.sin(th)
    h = 1.0 / k
    w = [1 if i in (0, k) else (4 if i % 2 else 2) for i in range(k + 1)]
    tot = 0j
    for i in range(k + 1):
        u = -0.5 + i * h
        for j in range(k + 1):
            v = -0.5 + j * h
            px = x + u * c - v * s
            py = y + u * s + v * c
            tot += w[i] * w[j] * cmath.exp(2j * math.pi * (m * px + n * py))
    return tot * h * h / 9.0


def m3(*, flip: bool = False) -> dict[str, object]:
    worst_quad = 0.0
    worst_ratio = 0.0
    cases = 0
    for m, n in [(1, 1), (1, -2), (3, 2), (-4, 5), (7, 7), (2, -7)]:
        big = max(abs(m), abs(n)) + 1
        for th in [0.0, 1e-3, -2e-3, 5e-3, -1e-2, 2e-2]:
            for x, y in [(0.3, 0.9), (2.5, 7.25), (-1.1, 0.4)]:
                a = m * math.cos(th) + n * math.sin(th)
                b = -m * math.sin(th) + n * math.cos(th)
                closed = cmath.exp(2j * math.pi * (m * x + n * y)) * sinc(a) * sinc(b)
                if abs(th) in (5e-3, 2e-2) and (x, y) == (0.3, 0.9):
                    quad = square_mode_quadrature(x, y, th, m, n)
                    worst_quad = max(worst_quad, abs(quad - closed))
                sign = 1.0 if flip else -1.0
                lead = sign * th * th * cmath.exp(
                    2j * math.pi * (m * (x - 0.5) + n * (y - 0.5))
                )
                if th != 0.0:
                    worst_ratio = max(worst_ratio, abs(closed - lead) / (big * abs(th) ** 3))
                else:
                    worst_ratio = max(worst_ratio, abs(closed) * 1e12)
                cases += 1
    return {
        "cases": cases,
        "closed_form_minus_quadrature_max": worst_quad,
        "error_over_M_theta_cubed_max": worst_ratio,
        "pass": worst_quad < 1e-7 and worst_ratio < 50.0,
    }


def chord(al: float, d: float) -> float:
    """Length cut from the unit square of angle al, centred at 0, by the line Y = d."""
    c, s = math.cos(al), math.sin(al)
    pts = [(u * c - v * s, u * s + v * c) for u, v in [(-.5, -.5), (.5, -.5), (.5, .5), (-.5, .5)]]
    xs = []
    for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1], strict=True):
        if (y0 - d) * (y1 - d) < 0:
            xs.append(x0 + (x1 - x0) * (d - y0) / (y1 - y0))
    return max(xs) - min(xs) if len(xs) >= 2 else 0.0


def m4(*, wrong_band: bool = False) -> dict[str, object]:
    worst_band = 0.0
    worst_area = 0.0
    worst_end = -1.0
    ok_tan = True
    for i in range(0, 158):
        al = i * 0.005  # 0 to 0.785 < pi/4
        r = (math.cos(al) + math.sin(al)) / 2 if wrong_band else (math.cos(al) - math.sin(al)) / 2
        big_r = (math.cos(al) + math.sin(al)) / 2
        steps = 4000
        end_area = 0.0
        for j in range(steps):
            d = -big_r + (j + 0.5) * (2 * big_r) / steps
            length = chord(al, d)
            if abs(d) < r:
                worst_band = max(worst_band, abs(length - 1 / math.cos(al)))
            else:
                end_area += length * (2 * big_r) / steps
                if length > 0:
                    worst_end = max(worst_end, abs(abs(d) - 0.5) - al)
        worst_area = max(worst_area, abs(end_area - math.tan(al)))
        ok_tan = ok_tan and math.tan(al) <= 2 * al + 1e-15
    return {
        "chord_minus_sec_in_band_max": worst_band,
        "end_area_minus_tan_max": worst_area,
        "end_height_offset_minus_alpha_max": worst_end,
        "tan_le_2alpha": ok_tan,
        "pass": worst_band < 1e-9 and worst_area < 2e-3 and worst_end <= 1e-12 and ok_tan,
    }


def dist_z(t: float) -> float:
    return abs(t - round(t))


def m5(al_max: float = 1 / 16) -> dict[str, object]:
    least = 1.0
    marked = 0
    for si in (1, -1):
        for i in range(0, 41):
            th = si * al_max * i / 40
            al = abs(th)
            r = (math.cos(al) - math.sin(al)) / 2
            big_r = (math.cos(al) + math.sin(al)) / 2
            for j in range(0, 400):
                yq = j / 400
                # Is some height of H (distance >= 1/4 from Z) in an end section?
                hit = False
                for k in range(0, 201):
                    d = r + (big_r - r) * k / 200
                    for sg in (1, -1):
                        if 0 < k < 200 and dist_z(yq + sg * d) >= 0.25:
                            hit = True
                if not hit:
                    continue
                marked += 1
                hq = yq - 0.5
                for u in (-0.5, 0.0, 0.5):
                    for v in (-0.5, 0.0, 0.5):
                        hp = hq + u * math.sin(th) + v * (math.cos(th) - 1)
                        least = min(least, dist_z(hp))
    return {"alpha_max": al_max, "marked_cases": marked, "least_distance_to_Z": least,
            "pass": marked > 0 and least >= 0.125 - 1e-12}


def m6() -> dict[str, object]:
    worst = max(
        abs((1 - math.cos(t) - math.tan(t) * math.sin(t)) - (1 - 1 / math.cos(t)))
        for t in [i * 0.01 - 0.78 for i in range(157)]
    )
    parity = all(((2 * k + 1) ** 2 - 4 * n) % 4 == 1 for k in range(0, 60) for n in range(0, 200))
    return {"drift_identity_max_error": worst, "four_copy_parity": parity,
            "pass": worst < 1e-13 and parity}


def main() -> int:
    out: dict[str, object] = {
        "program": "r1117_manuscript_checks.py",
        "python": sys.version.split()[0],
        "M1": m1(), "M2": m2(), "M3": m3(), "M4": m4(), "M5": m5(), "M6": m6(),
        "controls": {
            "M1_without_the_three_terms_over_E": m1(drop=frozenset({"MT/E", "R/E", "MR^2/E^2"})),
            "M3_sign_flipped": m3(flip=True),
            "M4_wrong_band": m4(wrong_band=True),
            "M5_at_alpha_one_seventh": m5(1 / 7),
        },
    }
    tests = all(out[k]["pass"] for k in ("M1", "M2", "M3", "M4", "M5", "M6"))  # type: ignore[index]
    controls = all(not v["pass"] for v in out["controls"].values())  # type: ignore[union-attr]
    out["all_tests_pass"] = tests
    out["all_controls_fail"] = controls
    json.dump(out, sys.stdout, indent=1)
    sys.stdout.write("\n")
    return 0 if tests and controls else 1


if __name__ == "__main__":
    raise SystemExit(main())
