"""C3 of the review plan for issue 1115: one test per quantitative statement of proof.md.

Written from the statements of proof.md (read at the pin 096d5e4a) before verify.py was
opened. Notation as in the proof: d = L - 4, r = 0.618, h = d - r, k = (1 - d) / 2,
B_i = i + (1 + d) / 2, gap centres G_ij = (i + 1 + d/2, j + 1 + d/2).

T1  every numeric inequality the proof states, exactly, over 4.82 <= L < 4.824; each is
    affine in d, so it is decided at the two ends, and its breaking point is reported.
T2  the point lemma: every unit interval in [0, L] has a mark a L / 5 strictly inside.
T3  the labelling: random packings of 16 parallel squares in the box, produced by a
    Markov chain of accepted moves and teleports, keep the bijection with the marks, the
    bounds and monotonicity of the offsets, and the common regions.
T4  the diamond of radius r lies in every unit square of reduced tilt in [36, 45] degrees.
T5  the nine gaps: a diamond in the box that misses the 16 common regions has its centre
    within sum-distance h of a gap centre. Exact, on a grid of centres.
T6  the neighbour inequality and its three reflections. Exact, on a grid of (u, v, p, q).
T7  the 45 unordered pairs of gaps and which rule removes each.
T8  the final overlap: on a grid of offsets allowed by T6 for gaps (0,0) and (2,2).

Controls (each must FAIL, to show the test has power): T2 at L = 5; T4 at 35 degrees;
T5 and T6 at d = 0.83; T1 at L = 4.824 and at r = 0.62.

Exact means Python integers or fractions.Fraction; T3 is floating point with a 1e-12
guard. The lane's own program: standard library and NumPy (integer arrays) only.
"""

from __future__ import annotations

import json
import random
import sys
from fractions import Fraction as Fr
from itertools import combinations_with_replacement

import numpy as np

R = Fr(618, 1000)
L_LO, L_HI = Fr(482, 100), Fr(603, 125)


def t1_constants(r: Fr = R, lo: Fr = L_LO, hi: Fr = L_HI) -> dict[str, object]:
    """Each inequality as f(d) > 0 with f affine: (name, f, where the proof uses it)."""

    def h(d: Fr) -> Fr:
        return d - r

    def k(d: Fr) -> Fr:
        return (1 - d) / 2

    checks = [
        ("0 < h", lambda d: h(d), "setup"),
        ("h < r", lambda d: r - h(d), "setup; same-gap pair (2h < 2r)"),
        ("0 < d", lambda d: d, "setup"),
        ("d < 1", lambda d: 1 - d, "setup; common regions non-empty; final overlap (1 - d > 0)"),
        ("4h < d", lambda d: d - 4 * h(d), "setup; disjoint ranges; final overlap (1 + 4h - d < 1)"),
        ("L/5 < 1", lambda d: 1 - (4 + d) / 5, "point lemma"),
        ("(1+d)/2 - r < 1/2", lambda d: Fr(1, 2) - ((1 + d) / 2 - r), "rho <= 1/2 outside the centre lines"),
        ("d/2 < r", lambda d: r - d / 2, "both terms positive"),
        ("(1+d)/2 - r < 1/2 - h", lambda d: Fr(1, 2) - h(d) - ((1 + d) / 2 - r), "no centre outside the extreme lines"),
        ("k - h > -1/2", lambda d: k(d) - h(d) + Fr(1, 2), "X, Y > -1/2"),
        ("d/2 + h < r", lambda d: r - d / 2 - h(d), "|X| <= 1/2 forces overlap"),
        ("k > 0", lambda d: k(d), "common regions have interior"),
    ]
    d0, d1 = lo - 4, hi - 4
    out = []
    ok = True
    for name, f, where in checks:
        f0, f1 = f(d0), f(d1)
        # affine: positive on [d0, d1) iff f(d0) > 0 and f(d1) >= 0
        good = f0 > 0 and f1 >= 0
        ok = ok and good
        slope = (f1 - f0) / (d1 - d0)
        root = None if slope == 0 else d0 - f0 / slope
        out.append(
            {
                "inequality": name,
                "used": where,
                "holds_on_range": good,
                "value_at_lo": str(f0),
                "value_at_hi_limit": str(f1),
                "breaks_at_L": None if root is None else str(4 + root),
            }
        )
    # r below 1 / (2 cos 36 deg) = (sqrt 5 - 1) / 2: (2r + 1)^2 < 5
    inscribed = (2 * r + 1) ** 2 < 5
    return {"all_hold": ok and inscribed, "r_below_golden": inscribed, "checks": out}


def t2_points(side: Fr, samples: int = 20000, seed: int = 1) -> dict[str, object]:
    """Every [t, t+1] in [0, side] has some a * side / 5, a in 1..4, strictly inside."""
    rng = random.Random(seed)
    marks = [a * side / 5 for a in (1, 2, 3, 4)]
    ts = [Fr(0), side - 1] + [m for m in marks if m <= side - 1] + [m - 1 for m in marks if m - 1 >= 0]
    eps = Fr(1, 10**12)
    ts += [t + s * eps for t in list(ts) for s in (-1, 1) if 0 <= t + s * eps <= side - 1]
    ts += [Fr(rng.randrange(0, 10**9), 10**9) * (side - 1) for _ in range(samples)]
    bad = [t for t in ts if not any(t < m < t + 1 for m in marks)]
    return {"side": str(side), "tested": len(ts), "failures": len(bad), "first_failure": str(bad[0]) if bad else None}


def t3_labelling(side: float, steps: int, seed: int) -> dict[str, object]:
    """A Markov chain over packings of 16 parallel unit squares in [0, side]^2."""
    rng = random.Random(seed)
    d = side - 4.0
    cx = [i + 0.5 for j in range(4) for i in range(4)]
    cy = [j + 0.5 for j in range(4) for i in range(4)]
    n = 16

    def free(idx: int, x: float, y: float) -> bool:
        if not (0.5 <= x <= side - 0.5 and 0.5 <= y <= side - 0.5):
            return False
        return all(m == idx or abs(cx[m] - x) >= 1.0 or abs(cy[m] - y) >= 1.0 for m in range(n))

    marks = [a * side / 5 for a in (1, 2, 3, 4)]
    accepted = teleports = tested = 0
    failures: list[str] = []
    for step in range(steps):
        idx = rng.randrange(n)
        if rng.random() < 0.2:
            x, y = rng.uniform(0.5, side - 0.5), rng.uniform(0.5, side - 0.5)
            tele = True
        else:
            amp = rng.choice((0.01, 0.05, 0.3, 0.9))
            x, y = cx[idx] + rng.uniform(-amp, amp), cy[idx] + rng.uniform(-amp, amp)
            tele = False
        if free(idx, x, y):
            moved = abs(x - cx[idx]) + abs(y - cy[idx])
            cx[idx], cy[idx] = x, y
            accepted += 1
            teleports += tele and moved > 0.9
        if step % 50 == 0:
            tested += 1
            label: dict[tuple[int, int], int] = {}
            for m in range(n):
                inside = [
                    (a, b)
                    for a in range(4)
                    for b in range(4)
                    if abs(marks[a] - cx[m]) < 0.5 and abs(marks[b] - cy[m]) < 0.5
                ]
                if len(inside) != 1 or inside[0] in label:
                    failures.append(f"step {step}: square {m} holds marks {inside}")
                    break
                label[inside[0]] = m
            else:
                p = [[cx[label[i, j]] - i - 0.5 for j in range(4)] for i in range(4)]
                q = [[cy[label[i, j]] - j - 0.5 for j in range(4)] for i in range(4)]
                tol = 1e-12
                for i in range(4):
                    for j in range(4):
                        if not (-tol <= p[i][j] <= d + tol and -tol <= q[i][j] <= d + tol):
                            failures.append(f"step {step}: offset out of [0, d] at {(i, j)}")
                        if i < 3 and p[i + 1][j] < p[i][j] - tol:
                            failures.append(f"step {step}: p not monotone at {(i, j)}")
                        if j < 3 and q[i][j + 1] < q[i][j] - tol:
                            failures.append(f"step {step}: q not monotone at {(i, j)}")
            if len(failures) > 5:
                break
    spread = max(max(cx) - min(cx), max(cy) - min(cy))
    return {
        "side": side,
        "steps": steps,
        "accepted": accepted,
        "accepted_long_teleports": int(teleports),
        "configurations_tested": tested,
        "failures": failures[:5],
        "final_spread": spread,
    }


def t4_diamond(r: Fr, deg_lo: int = 36) -> dict[str, object]:
    """Vertices (+-r, 0), (0, +-r) in the unit square at reduced tilt theta >= deg_lo.

    The largest body-axis projection is r cos(theta) for theta in [0, 45], decreasing in
    theta, so the endpoint decides. At 36 degrees cos = (1 + sqrt 5) / 4 exactly:
    r (1 + sqrt 5) / 4 <= 1/2  <=>  r sqrt 5 <= 2 - r  <=>  5 r^2 <= (2 - r)^2.
    Other endpoints are decided in floating point with a 1e-9 margin (a control only).
    """
    import math

    if deg_lo == 36:
        exact = 5 * r * r <= (2 - r) ** 2 and 2 - r > 0
        return {"tilt_lo_deg": 36, "inscribed": exact, "margin": float(Fr(1, 2)) - float(r) * math.cos(math.radians(36))}
    val = float(r) * math.cos(math.radians(deg_lo))
    return {"tilt_lo_deg": deg_lo, "inscribed": val <= 0.5 - 1e-9, "margin": 0.5 - val}


UNIT = 20000  # integer units per 1


def t5_gaps(d: Fr, r: Fr = R, step: int = 80, shift: int = 0) -> dict[str, object]:
    """Centres on a grid; those missing all 16 common regions must lie in a gap diamond."""
    di, ri = int(d * UNIT), int(r * UNIT)
    assert Fr(di, UNIT) == d and Fr(ri, UNIT) == r
    hi_ = di - ri
    side = 4 * UNIT + di
    k2 = UNIT - di  # 2k in units
    xs = np.arange(ri + shift, side - ri + 1, step, dtype=np.int64)
    if xs[-1] != side - ri:
        xs = np.append(xs, side - ri)
    gx, gy = np.meshgrid(xs, xs, indexing="ij")
    # doubled coordinates so that B_i and k are integers: B_i = i + (1 + d)/2
    x2, y2 = 2 * gx, 2 * gy
    admissible = np.ones(gx.shape, dtype=bool)
    for i in range(4):
        b2 = 2 * i * UNIT + UNIT + di
        dxr = np.maximum(np.abs(x2 - b2) - k2, 0)
        for j in range(4):
            c2 = 2 * j * UNIT + UNIT + di
            dyr = np.maximum(np.abs(y2 - c2) - k2, 0)
            # sum-distance to region (doubled) must be >= 2r
            admissible &= (dxr + dyr) >= 2 * ri
    in_gap = np.zeros(gx.shape, dtype=bool)
    for i in range(3):
        g2 = 2 * (i + 1) * UNIT + di
        for j in range(3):
            e2 = 2 * (j + 1) * UNIT + di
            in_gap |= (np.abs(x2 - g2) + np.abs(y2 - e2)) <= 2 * hi_
    bad = admissible & ~in_gap
    idx = np.argwhere(bad)
    first = None
    if len(idx):
        a, b = idx[0]
        first = [str(Fr(int(gx[a, b]), UNIT)), str(Fr(int(gy[a, b]), UNIT))]
    return {
        "d": str(d),
        "centres": int(gx.size),
        "admissible": int(admissible.sum()),
        "admissible_outside_gaps": int(bad.sum()),
        "first": first,
    }


def t6_neighbours(d: Fr, r: Fr = R, step: int = 200) -> dict[str, object]:
    """The four neighbour inequalities on a grid of (u, v, p, q), exactly.

    Gap centre at the origin; the diamond centre is (u, v), |u| + |v| <= h. The SW square
    has centre (-(1+d)/2 + p, -(1+d)/2 + q), the SE square ((1+d)/2 - (d - p), ...) and
    so on, with p, q in [0, d] the offsets of the proof. Claims:
      SW: p + q <= h + u + v          SE: (d - p) + q <= h - u + v
      NW: p + (d - q) <= h + u - v    NE: (d - p) + (d - q) <= h - u - v
    whenever the open diamond misses the open square.
    """
    di, ri = int(d * UNIT), int(r * UNIT)
    hi_ = di - ri
    us = np.arange(-hi_, hi_ + 1, step, dtype=np.int64)
    if us[-1] != hi_:
        us = np.append(us, hi_)
    ps = np.arange(0, di + 1, step, dtype=np.int64)
    if ps[-1] != di:
        ps = np.append(ps, di)
    u, v = np.meshgrid(us, us, indexing="ij")
    keep = (np.abs(u) + np.abs(v)) <= hi_
    u, v = u[keep], v[keep]
    p, q = np.meshgrid(ps, ps, indexing="ij")
    p, q = p.ravel(), q.ravel()
    uu, vv = u[:, None], v[:, None]
    pp, qq = p[None, :], q[None, :]
    results = {}
    total = 0
    for name, sx, sy in (("SW", -1, -1), ("SE", 1, -1), ("NW", -1, 1), ("NE", 1, 1)):
        # doubled coordinates. Square centre along x: sx * (1 + d)/2 - sx * (offset from its
        # near wall side): for west squares the offset is p, for east squares d - p.
        offx = pp if sx < 0 else di - pp
        offy = qq if sy < 0 else di - qq
        cx2 = sx * (UNIT + di) - sx * 2 * offx
        cy2 = sy * (UNIT + di) - sy * 2 * offy
        dist2 = np.maximum(np.abs(2 * uu - cx2) - UNIT, 0) + np.maximum(np.abs(2 * vv - cy2) - UNIT, 0)
        disjoint = dist2 >= 2 * ri
        claim = (offx + offy) <= hi_ - sx * uu - sy * vv
        bad = disjoint & ~claim
        total += int(disjoint.size)
        results[name] = {"disjoint_cases": int(disjoint.sum()), "violations": int(bad.sum())}
    return {"d": str(d), "points_per_neighbour": total // 4, "by_neighbour": results}


def t7_pairs() -> dict[str, object]:
    """All 45 unordered pairs of gaps and the rule that removes each.

    Rules, from the neighbour bounds (left p <= 2h, right p >= d - 2h, lower q <= 2h,
    upper q >= d - 2h) and monotone offsets:
      same    both centres in one gap;
      row     the gaps are in different columns and some row m is adjacent to both: the
              left gap's right neighbour (i+1, m) and the right gap's left neighbour
              (a, m), i + 1 <= a, contradict monotone p along row m;
      column  the same with the axes exchanged.
    A gap (i, j) is adjacent to rows j and j + 1 and to columns i and i + 1.
    """
    gaps = [(i, j) for i in range(3) for j in range(3)]
    removed = {"same": 0, "row": 0, "column": 0}
    left = []
    for g1, g2 in combinations_with_replacement(gaps, 2):
        if g1 == g2:
            removed["same"] += 1
            continue
        (i, j), (a, b) = g1, g2
        rule = None
        if i != a and {j, j + 1} & {b, b + 1}:
            rule = "row"
        elif j != b and {i, i + 1} & {a, a + 1}:
            rule = "column"
        if rule:
            removed[rule] += 1
        else:
            left.append([list(g1), list(g2)])
    return {"pairs": 45, "removed": removed, "remaining": left}


def t8_final(d: Fr, r: Fr = R, step: int = 400) -> dict[str, object]:
    """Squares (1,1) and (2,2) with offsets allowed by gaps (0,0) and (2,2) always overlap."""
    di, ri = int(d * UNIT), int(r * UNIT)
    h2 = 2 * (di - ri)
    hi_vals = np.arange(di - h2, di + 1, step, dtype=np.int64)  # offsets of (1,1): >= d - 2h
    lo_vals = np.arange(0, h2 + 1, step, dtype=np.int64)  # offsets of (2,2): <= 2h
    if lo_vals[-1] != h2:
        lo_vals = np.append(lo_vals, h2)
    if hi_vals[-1] != di:
        hi_vals = np.append(hi_vals, di)
    delta = UNIT + lo_vals[None, :] - hi_vals[:, None]  # centre difference in one coordinate
    worst_hi, worst_lo = int(delta.max()), int(delta.min())
    return {
        "d": str(d),
        "delta_min": str(Fr(worst_lo, UNIT)),
        "delta_max": str(Fr(worst_hi, UNIT)),
        "always_overlap": bool(0 < worst_lo and worst_hi < UNIT),
    }


def main() -> int:
    out: dict[str, object] = {}
    ds = [Fr(82, 100), Fr(822, 1000), Fr(8239, 10000)]
    out["T1"] = t1_constants()
    out["T1_control_hi_4.83"] = t1_constants(hi=Fr(483, 100))["all_hold"]
    out["T1_control_r_0.62"] = t1_constants(r=Fr(62, 100))["all_hold"]
    out["T1_control_lo_4.5"] = t1_constants(lo=Fr(45, 10))["all_hold"]
    out["T2"] = [t2_points(4 + d) for d in ds]
    out["T2_control_L5"] = t2_points(Fr(5))
    out["T3"] = [t3_labelling(4.82, 400000, 3), t3_labelling(4.8239, 400000, 4)]
    out["T4"] = t4_diamond(R)
    out["T4_control_35deg"] = t4_diamond(R, 35)
    out["T5"] = [t5_gaps(d) for d in ds] + [t5_gaps(ds[0], shift=37)]
    out["T5_control_d083"] = t5_gaps(Fr(83, 100))
    out["T6"] = [t6_neighbours(d) for d in ds]
    out["T6_control_d083"] = t6_neighbours(Fr(83, 100))
    out["T7"] = t7_pairs()
    out["T8"] = [t8_final(d) for d in ds]
    out["T8_control_d083"] = t8_final(Fr(83, 100))
    t5_ok = all(x["admissible_outside_gaps"] == 0 for x in out["T5"])  # type: ignore[union-attr]
    t6_ok = all(n["violations"] == 0 for x in out["T6"] for n in x["by_neighbour"].values())  # type: ignore[union-attr]
    verdict = {
        "T1": out["T1"]["all_hold"],  # type: ignore[index]
        "T2": all(x["failures"] == 0 for x in out["T2"]),  # type: ignore[union-attr]
        "T3": all(not x["failures"] for x in out["T3"]),  # type: ignore[union-attr]
        "T4": out["T4"]["inscribed"],  # type: ignore[index]
        "T5": t5_ok,
        "T6": t6_ok,
        "T7": out["T7"]["remaining"] == [[[0, 0], [2, 2]], [[0, 2], [2, 0]]],  # type: ignore[index]
        "T8": all(x["always_overlap"] for x in out["T8"]),  # type: ignore[union-attr]
    }
    controls = {
        "T1_hi_4.83_fails": out["T1_control_hi_4.83"] is False,
        "T1_r_0.62_fails": out["T1_control_r_0.62"] is False,
        "T2_L5_fails": out["T2_control_L5"]["failures"] > 0,  # type: ignore[index]
        "T4_35deg_fails": out["T4_control_35deg"]["inscribed"] is False,  # type: ignore[index]
        "T5_d083_fails": out["T5_control_d083"]["admissible_outside_gaps"] > 0,  # type: ignore[index]
        "T6_d083_fails": any(n["violations"] > 0 for n in out["T6_control_d083"]["by_neighbour"].values()),  # type: ignore[index]
        "T8_d083_fails": out["T8_control_d083"]["always_overlap"] is False,  # type: ignore[index]
    }
    out["verdict"] = verdict
    out["controls_refused"] = controls
    out["summary"] = "LEMMAS_HOLD" if all(verdict.values()) and all(controls.values()) else "SEE_VERDICT"
    json.dump(out, sys.stdout, indent=1)
    print()
    return 0 if out["summary"] == "LEMMAS_HOLD" else 1


if __name__ == "__main__":
    sys.exit(main())
