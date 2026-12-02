"""C2 of the review plan for issue 1115: an exact checker for a claimed packing.

Input: JSON {"side": q, "squares": [[x, y, t], ...]} with rational strings; t is
tan(theta / 2) of the square's angle theta (t = "0" for an axis-parallel square), so
cos theta = (1 - t^2) / (1 + t^2) and sin theta = 2 t / (1 + t^2) are rational.

Decides, in fractions.Fraction and with no floating point:

- every square lies in [0, side]^2;
- every pair has disjoint interiors, by the separating-axis test on the edge normals of
  both squares;
- the family of issue 1115: exactly 16 squares with t = 0 and two with angle in
  [36, 54] degrees.

The tilt range is decided exactly rather than by rational enclosures (a deviation from
the plan's wording that removes an approximation): for 0 < t < 1 and T = tan^2 theta
= (2t / (1 - t^2))^2,
    theta >= 36 deg  <=>  T >= tan^2 36 = 5 - 2 sqrt 5  <=>  5 - T <= 0 or (5 - T)^2 <= 20,
    theta <= 54 deg  <=>  T <= tan^2 54 = 1 + 2 / sqrt 5 <=>  T - 1 <= 0 or 5 (T - 1)^2 <= 4.
(tan^2 36 and tan^2 54 are the roots of 5 u^2 - 10 u + 1 = 0 scaled: u = tan^2 18 = 1 - 2/sqrt 5
and 1/u' with u' = tan^2 36 = 5 - 2 sqrt 5; the selftest checks both identities in
floating point as a guard against a transcription slip.)

--from-float turns a floating-point configuration of r1115_search.py into rational input:
angles are replaced by a rational t near tan(theta/2), then the centres are scaled out
until the exact test passes, so the side it reports is exact for the rational packing.

The lane's own program; imports only the standard library.
"""

from __future__ import annotations

import json
import math
import sys
from fractions import Fraction as Fr
from pathlib import Path


def axes(t: Fr) -> tuple[tuple[Fr, Fr], tuple[Fr, Fr]]:
    """Edge directions of a square with tan(theta/2) = t, scaled by 1 + t^2 (not unit)."""
    c, s = 1 - t * t, 2 * t
    return (c, s), (-s, c)


def half_support(t: Fr, d: tuple[Fr, Fr]) -> Fr:
    """(1 + t^2) times the support of the unit square (half-side 1/2) along vector d."""
    u, v = axes(t)
    return (abs(d[0] * u[0] + d[1] * u[1]) + abs(d[0] * v[0] + d[1] * v[1])) / 2


def pair_gap_sign(a: tuple[Fr, Fr, Fr], b: tuple[Fr, Fr, Fr]) -> tuple[int, Fr]:
    """Sign of the best separation of two squares, and the best scaled gap.

    Returns (1, g) separated with room, (0, 0) touching, (-1, g) overlapping interiors.
    The gap g is in true length units along the best axis.
    """
    dx, dy = b[0] - a[0], b[1] - a[1]
    best: Fr | None = None
    for owner, other in ((a, b), (b, a)):
        n2 = 1 + owner[2] * owner[2]
        m2 = 1 + other[2] * other[2]
        for d in axes(owner[2]):
            # true gap = |d.D|/n2 - 1/2 - half_support(other, d)/(n2 m2)
            gap = abs(d[0] * dx + d[1] * dy) / n2 - Fr(1, 2) - half_support(other[2], d) / (n2 * m2)
            if best is None or gap > best:
                best = gap
    assert best is not None
    return (best > 0) - (best < 0), best


def wall_slack(side: Fr, sq: tuple[Fr, Fr, Fr]) -> Fr:
    """The least slack of a square against the four walls (negative: outside)."""
    t = sq[2]
    w = (abs(1 - t * t) + abs(2 * t)) / (2 * (1 + t * t))
    return min(sq[0] - w, sq[1] - w, side - sq[0] - w, side - sq[1] - w)


def tilt_in_range(t: Fr) -> bool:
    """Whether the angle with tan(theta/2) = t, 0 < t < 1, lies in [36, 54] degrees."""
    if not (0 < t < 1):
        return False
    big = (2 * t / (1 - t * t)) ** 2
    ge36 = (5 - big <= 0) or ((5 - big) ** 2 <= 20)
    le54 = (big - 1 <= 0) or (5 * (big - 1) ** 2 <= 4)
    return ge36 and le54


def check(data: dict[str, object], family: bool = True) -> dict[str, object]:
    side = Fr(str(data["side"]))
    sqs = [(Fr(str(x)), Fr(str(y)), Fr(str(t))) for x, y, t in data["squares"]]  # type: ignore[union-attr]
    n = len(sqs)
    worst_wall = min(wall_slack(side, s) for s in sqs)
    overlaps, touching = [], 0
    worst_pair: Fr | None = None
    for i in range(n):
        for j in range(i + 1, n):
            sign, gap = pair_gap_sign(sqs[i], sqs[j])
            if sign < 0:
                overlaps.append((i, j))
            elif sign == 0:
                touching += 1
            if worst_pair is None or gap < worst_pair:
                worst_pair = gap
    parallel = sum(1 for s in sqs if s[2] == 0)
    tilted_ok = all(tilt_in_range(s[2]) for s in sqs if s[2] != 0)
    in_family = n == 18 and parallel == 16 and tilted_ok
    ok = worst_wall >= 0 and not overlaps and (in_family or not family)
    return {
        "verdict": "PACKING_VALID" if ok else "REFUSED",
        "n": n,
        "side": str(side),
        "side_float": float(side),
        "below_603_125": side < Fr(603, 125),
        "parallel": parallel,
        "tilts_in_range": tilted_ok,
        "in_family": in_family,
        "worst_wall_slack": float(worst_wall),
        "worst_pair_gap": float(worst_pair) if worst_pair is not None else None,
        "overlapping_pairs": overlaps,
        "touching_pairs": touching,
    }


def from_float(cfg: dict[str, object], denom: int = 10**12) -> dict[str, object]:
    """A rational packing near a floating-point one, scaled out until exactly valid."""
    side = Fr(float(cfg["side"])).limit_denominator(denom)  # type: ignore[arg-type]
    xs, ys, angs = cfg["x"], cfg["y"], cfg["angle_deg"]
    sqs = []
    for x, y, a in zip(xs, ys, angs, strict=True):  # type: ignore[arg-type]
        t = Fr(math.tan(math.radians(a) / 2)).limit_denominator(denom) if abs(a) > 1e-12 else Fr(0)
        sqs.append((Fr(x).limit_denominator(denom), Fr(y).limit_denominator(denom), t))
    lam = Fr(1)
    for _ in range(60):
        cand = {
            "side": str(lam * side),
            "squares": [[str(lam * x), str(lam * y), str(t)] for x, y, t in sqs],
        }
        res = check(cand, family=False)
        if res["verdict"] == "PACKING_VALID":
            return cand
        need = max(-res["worst_wall_slack"], -(res["worst_pair_gap"] or 0.0), 1e-13)  # type: ignore[operator]
        lam *= 1 + Fr(3 * need).limit_denominator(10**18)
    raise ValueError("could not make the configuration exactly feasible")


def selftest() -> None:
    # identities used by tilt_in_range, as a transcription guard
    assert abs(math.tan(math.radians(36)) ** 2 - (5 - 2 * math.sqrt(5))) < 1e-12
    assert abs(math.tan(math.radians(54)) ** 2 - (1 + 2 / math.sqrt(5))) < 1e-12
    for deg, want in ((35.9, False), (36.1, True), (45, True), (53.9, True), (54.1, False)):
        t = Fr(math.tan(math.radians(deg) / 2)).limit_denominator(10**9)
        assert tilt_in_range(t) is want, deg
    # s(5) = 2 + 1/sqrt 2 = 2.70710678...: four corner squares and a centre square. 45 degrees
    # has irrational t, so the centre square takes t = 2/5 (43.6 degrees); the packing must
    # pass at side 2.72 and be refused at 2.70.
    def five(side: Fr) -> dict[str, object]:
        h = Fr(1, 2)
        return {
            "side": str(side),
            "squares": [
                [str(h), str(h), "0"],
                [str(side - h), str(h), "0"],
                [str(h), str(side - h), "0"],
                [str(side - h), str(side - h), "0"],
                [str(side / 2), str(side / 2), "2/5"],
            ],
        }

    assert check(five(Fr(272, 100)), family=False)["verdict"] == "PACKING_VALID"
    assert check(five(Fr(270, 100)), family=False)["verdict"] == "REFUSED"
    # two touching squares pass, the same pair closed by 1e-30 is refused
    two = {"side": "2", "squares": [["1/2", "1/2", "0"], ["3/2", "1/2", "0"]]}
    assert check(two, family=False)["verdict"] == "PACKING_VALID"
    two["squares"][1][0] = str(Fr(3, 2) - Fr(1, 10**30))  # type: ignore[index]
    assert check(two, family=False)["verdict"] == "REFUSED"
    # a tilted pair: corner of a t = 1/3 square against an axis square, exact contact refused when closed
    t = Fr(1, 3)
    w = (abs(1 - t * t) + 2 * t) / (2 * (1 + t * t))
    pair = {"side": "4", "squares": [["1/2", "1", "0"], [str(1 + w), "1", "1/3"]]}
    assert check(pair, family=False)["verdict"] == "PACKING_VALID"
    pair["squares"][1][0] = str(1 + w - Fr(1, 10**30))  # type: ignore[index]
    assert check(pair, family=False)["verdict"] == "REFUSED"
    print("EXACT_SELFTEST_OK")


def main() -> int:
    if len(sys.argv) >= 2 and sys.argv[1] == "selftest":
        selftest()
        return 0
    if len(sys.argv) >= 3 and sys.argv[1] == "--from-float":
        cfg = json.loads(Path(sys.argv[2]).read_text(encoding="utf-8"))
        cand = from_float(cfg)
        res = check(cand)
        print(json.dumps({"packing": cand, "result": res}, indent=1))
        return 0 if res["verdict"] == "PACKING_VALID" else 1
    data = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    res = check(data)
    print(json.dumps(res, indent=1))
    return 0 if res["verdict"] == "PACKING_VALID" else 1


if __name__ == "__main__":
    sys.exit(main())
