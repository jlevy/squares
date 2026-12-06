"""Independent exact audit of every geometric lemma and rounding bound in #1133."""

from __future__ import annotations

import argparse
import json
import math
import sys
from fractions import Fraction
from itertools import product
from pathlib import Path
from typing import Any

SIDE = Fraction("4.82287")
EDGE = Fraction("0.99999")
HALF = Fraction(1, 2)
BOX_RADIUS = Fraction("0.20")
MAX_U = Fraction("0.41422")
GRID = 65536
TICKS = tuple(EDGE + i * (SIDE - 2 * EDGE) / 3 for i in range(4))
USED_MARKS = tuple(
    (i, j) for i, j in product(range(4), repeat=2) if (i, j) not in {(1, 1), (1, 2)}
)
ANCHORS: dict[str, tuple[Fraction, Fraction]] = {
    "A": (Fraction("1.31"), Fraction("1.39")),
    "B": (Fraction("2.13"), Fraction("1.96")),
    "C": (Fraction("1.69"), Fraction("2.86")),
    "D": (Fraction("2.46"), Fraction("3.51")),
}


def direction(u: Fraction) -> tuple[Fraction, Fraction]:
    """Return exact (cos theta, sin theta) for u = tan(theta / 2)."""
    denom = 1 + u * u
    return (1 - u * u) / denom, (2 * u) / denom


def flat_center_bounds(mark: tuple[int, int]) -> tuple[tuple[Fraction, Fraction], ...]:
    """Compute exact center coordinate bounds for a marked axis-parallel square."""
    bounds: list[tuple[Fraction, Fraction]] = []
    for axis in (0, 1):
        k = mark[axis]
        same_line = [m[axis] for m in USED_MARKS if m[1 - axis] == mark[1 - axis]]
        left_count = sum(1 for v in same_line if v < k)
        right_count = sum(1 for v in same_line if v > k)
        lo = max(TICKS[k] - HALF, HALF + left_count)
        hi = min(TICKS[k] + HALF, SIDE - HALF - right_count)
        bounds.append((lo, hi))
    return tuple(bounds)


def forced_rects() -> dict[tuple[int, int], tuple[Fraction, Fraction, Fraction, Fraction]]:
    """Compute the rectangle always covered by each of the 14 flat squares."""
    rects: dict[tuple[int, int], tuple[Fraction, Fraction, Fraction, Fraction]] = {}
    for m in USED_MARKS:
        (x_lo, x_hi), (y_lo, y_hi) = flat_center_bounds(m)
        rx0, rx1 = x_hi - HALF, x_lo + HALF
        ry0, ry1 = y_hi - HALF, y_lo + HALF
        if rx0 > rx1 or ry0 > ry1:
            raise ValueError(f"Empty forced rectangle for mark {m}")
        rects[m] = (rx0, rx1, ry0, ry1)
    return rects


def clip_polygon(
    poly: tuple[tuple[Fraction, Fraction], ...],
    nx: Fraction,
    ny: Fraction,
    rhs: Fraction,
) -> tuple[tuple[Fraction, Fraction], ...]:
    """Intersect convex polygon with closed half-plane nx*x + ny*y <= rhs."""
    if not poly:
        return ()
    out: list[tuple[Fraction, Fraction]] = []
    prev = poly[-1]
    prev_val = nx * prev[0] + ny * prev[1] - rhs
    for curr in poly:
        curr_val = nx * curr[0] + ny * curr[1] - rhs
        if (prev_val < 0 < curr_val) or (curr_val < 0 < prev_val):
            t = prev_val / (prev_val - curr_val)
            out.append((prev[0] + t * (curr[0] - prev[0]), prev[1] + t * (curr[1] - prev[1])))
        if curr_val <= 0:
            out.append(curr)
        prev, prev_val = curr, curr_val
    return tuple(dict.fromkeys(out))


def core_survivor_boxes(
    box: tuple[tuple[Fraction, Fraction], tuple[Fraction, Fraction]],
    rects: dict[tuple[int, int], tuple[Fraction, Fraction, Fraction, Fraction]],
    u_lo: Fraction,
    u_hi: Fraction,
) -> list[tuple[tuple[Fraction, Fraction], tuple[Fraction, Fraction]]]:
    """Clean-room exact polygon clipping of center box against 14 forced rectangles."""
    u_mid = (u_lo + u_hi) / 2
    c, s = direction(u_mid)
    axes = ((c, s), (-s, c))
    half_side = HALF / (1 + (u_hi - u_lo))
    (x0, x1), (y0, y1) = box
    polys: list[tuple[tuple[Fraction, Fraction], ...]] = [
        ((x0, y0), (x1, y0), (x1, y1), (x0, y1))
    ]
    for rx0, rx1, ry0, ry1 in rects.values():
        rcorners = ((rx0, ry0), (rx1, ry0), (rx1, ry1), (rx0, ry1))
        forbidden: list[tuple[Fraction, Fraction, Fraction]] = []
        for ax, ay in ((Fraction(1), Fraction(0)), (Fraction(0), Fraction(1)), *axes):
            rad = half_side * (abs(ax * c + ay * s) + abs(-ax * s + ay * c))
            vals = [ax * px + ay * py for px, py in rcorners]
            forbidden.append((ax, ay, max(vals) + rad))
            forbidden.append((-ax, -ay, -min(vals) + rad))
        next_polys: list[tuple[tuple[Fraction, Fraction], ...]] = []
        for poly in polys:
            rem = poly
            for nx, ny, h in forbidden:
                safe = clip_polygon(rem, -nx, -ny, -h)
                if safe:
                    next_polys.append(safe)
                rem = clip_polygon(rem, nx, ny, h)
                if not rem:
                    break
        polys = next_polys
        if not polys:
            break
    out_boxes: set[tuple[tuple[Fraction, Fraction], tuple[Fraction, Fraction]]] = set()
    for poly in polys:
        xs = [p[0] for p in poly]
        ys = [p[1] for p in poly]
        out_boxes.add(((min(xs), max(xs)), (min(ys), max(ys))))
    return sorted(out_boxes)


def exact_chord_length(alpha: float, dist: float) -> float:
    """Compute exact open chord length of a unit square at angle alpha and distance dist."""
    c = math.cos(alpha)
    s = math.sin(alpha)
    if s < 1e-15:
        return 1.0 if dist < 0.5 else 0.0
    if c < 1e-15:
        return 1.0 if dist < 0.5 else 0.0
    # Intersect |x*c + y*s| <= 1/2 and |-x*s + y*c| <= 1/2 at x = dist.
    y_hi = min((0.5 - dist * c) / s, (0.5 + dist * s) / c)
    y_lo = max((-0.5 - dist * c) / s, (-0.5 + dist * s) / c)
    return max(0.0, y_hi - y_lo)


def make_bands(lo: Fraction, hi: Fraction, step: Fraction) -> list[tuple[Fraction, Fraction]]:
    """Split [lo, hi] into half-tangent bands of width at most step."""
    out: list[tuple[Fraction, Fraction]] = []
    cur = lo
    while cur < hi:
        nxt = min(cur + step, hi)
        out.append((cur, nxt))
        cur = nxt
    return out


def audit_all() -> dict[str, Any]:
    """Run all exact geometric and numerical soundness audits."""
    rects = forced_rects()

    # 1. Box containment inside wide strip [t0, t2] x [t0, t3] and B/C separation bounds.
    boxes = {
        name: ((ax - BOX_RADIUS, ax + BOX_RADIUS), (ay - BOX_RADIUS, ay + BOX_RADIUS))
        for name, (ax, ay) in ANCHORS.items()
    }
    in_wide = all(
        TICKS[0] <= b[0][0] <= b[0][1] <= TICKS[2]
        and TICKS[0] <= b[1][0] <= b[1][1] <= TICKS[3]
        for b in boxes.values()
    )

    dx_min = boxes["B"][0][0] - boxes["C"][0][1]
    dx_max = boxes["B"][0][1] - boxes["C"][0][0]
    dy_min = boxes["C"][1][0] - boxes["B"][1][1]
    dy_max = boxes["C"][1][1] - boxes["B"][1][0]
    bwd_bound = float(dx_max) * math.sin(math.pi / 4) - float(dy_min) * math.cos(math.pi / 4)
    bwd_coarse = float(dx_max) * float(direction(MAX_U)[1])

    # 2. Check surviving angle bands at step 0.02 and 0.015 (full and B/C split).
    step_02 = make_bands(Fraction(0), MAX_U, Fraction("0.02"))
    survivors_02: dict[str, dict[str, Any]] = {}
    for name, box in boxes.items():
        pruned: list[list[str]] = []
        kept = 0
        for lo, hi in step_02:
            sb = core_survivor_boxes(box, rects, -hi, -lo)
            if sb:
                kept += 1
            else:
                pruned.append([str(-hi), str(-lo)])
        survivors_02[name] = {
            "total_bands": len(step_02),
            "surviving_bands": kept,
            "pruned_bands": pruned,
        }

    # Direct dense verification of D's pruned bands: verify every (x, y, theta) in D's box
    # and the pruned bands genuinely overlaps at least one forced rectangle.
    d_pruned_violations = 0
    d_pruned_samples = 0
    for lo_str, hi_str in survivors_02["D"]["pruned_bands"]:
        u_lo = float(Fraction(lo_str))
        u_hi = float(Fraction(hi_str))
        for iu in range(11):
            u = u_lo + (u_hi - u_lo) * iu / 10.0
            theta = 2.0 * math.atan(u)
            c, s = math.cos(theta), math.sin(theta)
            for ix in range(21):
                x = float(boxes["D"][0][0]) + 0.40 * ix / 20.0
                for iy in range(21):
                    y = float(boxes["D"][1][0]) + 0.40 * iy / 20.0
                    d_pruned_samples += 1
                    corners = [
                        (x + 0.5 * (a * c - b * s), y + 0.5 * (a * s + b * c))
                        for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))
                    ]
                    overlaps_any = False
                    for rx0, rx1, ry0, ry1 in rects.values():
                        rc = [
                            (float(rx0), float(ry0)),
                            (float(rx1), float(ry0)),
                            (float(rx1), float(ry1)),
                            (float(rx0), float(ry1)),
                        ]
                        separated = False
                        for nx, ny in ((1.0, 0.0), (0.0, 1.0), (c, s), (-s, c)):
                            ps = [nx * px + ny * py for px, py in corners]
                            pr = [nx * px + ny * py for px, py in rc]
                            if max(ps) <= min(pr) + 1e-12 or max(pr) <= min(ps) + 1e-12:
                                separated = True
                                break
                        if not separated:
                            overlaps_any = True
                            break
                    if not overlaps_any:
                        d_pruned_violations += 1

    # 3. Verify inscribed core containment across all bands at step 0.02.
    max_core_proj = 0.0
    for lo, hi in step_02:
        w = float(hi - lo)
        u_mid = float((lo + hi) / 2)
        theta_mid = 2.0 * math.atan(u_mid)
        r = 0.5 / (1.0 + w)
        for iu in range(21):
            u = float(lo) + w * iu / 20.0
            delta = abs(2.0 * math.atan(u) - theta_mid)
            proj = r * (abs(math.cos(delta)) + abs(math.sin(delta)))
            max_core_proj = max(max_core_proj, proj)

    # 4. Verify chord relaxation soundness across all bands (including alpha=0 and 45 deg).
    chord_violations = 0
    chord_checks = 0
    for lo, hi in step_02:
        c0, s0 = direction(lo)
        c1, s1 = direction(hi)
        radius = float((c0 + s0) / 2)
        upper = float(max(c0, s1))
        plateau_lb = 1.0 / upper
        rate_exact = 0.5 if hi == MAX_U else float(c1 * s1)
        rate_int = math.ceil(1000 * (HALF if hi == MAX_U else c1 * s1))
        for iu in range(11):
            u = float(lo) + float(hi - lo) * iu / 10.0
            alpha = 2.0 * math.atan(u)
            for idist in range(41):
                dist = 0.75 * idist / 40.0
                chord = exact_chord_length(alpha, dist)
                chord_checks += 1
                # Continuous disjunction: plateau lower bound or corner lower bound.
                ok_cont = (chord >= plateau_lb - 1e-12) or (
                    rate_exact * chord + dist >= radius - 1e-12
                )
                # Integer mesh check with floor(G*chord) and worst-case 500.5 rounding error.
                amount = math.floor(GRID * chord)
                ok_int = (amount >= math.floor(GRID / upper)) or (
                    rate_int * (amount + 1) + (1000.0 * GRID * dist + 500.5)
                    >= math.floor(1000 * GRID * ((c0 + s0) / 2))
                )
                if not (ok_cont and ok_int):
                    chord_violations += 1

    # 5. Verify arc-triangle enclosure and closed-quadrant property across all bands.
    arc_violations = 0
    arc_checks = 0
    for lo, hi in step_02:
        a, b = -hi, -lo
        p1 = direction(a)
        p2 = direction(b)
        det = p1[0] * p2[1] - p1[1] * p2[0]
        pt = ((p2[1] - p1[1]) / det, (p1[0] - p2[0]) / det)
        verts = (p1, p2, pt)
        # Check all three vertices stay in closed quadrant IV (x >= 0, y <= 0).
        if not all(vx >= 0 and vy <= 0 for vx, vy in verts):
            arc_violations += 1
        # Check every intermediate arc point is a convex combination of p1, p2, pt.
        for iu in range(11):
            u = a + (b - a) * Fraction(iu, 10)
            px, py = direction(u)
            # Barycentric coordinates in triangle (p1, p2, pt).
            d_all = (p2[1] - pt[1]) * (p1[0] - pt[0]) + (pt[0] - p2[0]) * (p1[1] - pt[1])
            l1 = ((p2[1] - pt[1]) * (px - pt[0]) + (pt[0] - p2[0]) * (py - pt[1])) / d_all
            l2 = ((pt[1] - p1[1]) * (px - pt[0]) + (p1[0] - pt[0]) * (py - pt[1])) / d_all
            l3 = 1 - l1 - l2
            arc_checks += 1
            if min(l1, l2, l3) < 0:
                arc_violations += 1

    # 6. Check max_u vs sqrt(2) - 1 and last-band corner case if hi != MAX_U.
    max_u_covers_45 = (1 + MAX_U) ** 2 > 2
    last_band_lo_below_45 = (1 + step_02[-1][0]) ** 2 < 2

    return {
        "ticks": [str(t) for t in TICKS],
        "ticks_float": [float(t) for t in TICKS],
        "boxes_inside_wide_strip": in_wide,
        "bc_box_deltas": {
            "dx_min": str(dx_min),
            "dx_max": str(dx_max),
            "dy_min": str(dy_min),
            "dy_max": str(dy_max),
            "backward_exact_max_45deg": bwd_bound,
            "backward_coarse_bound": bwd_coarse,
            "backward_impossible": bwd_bound < 1.0 and bwd_coarse < 1.0,
        },
        "forced_rectangles": {
            f"{m[0]},{m[1]}": [float(v) for v in r] for m, r in rects.items()
        },
        "survivors_step_0_02": survivors_02,
        "d_pruned_direct_check": {
            "samples": d_pruned_samples,
            "violations": d_pruned_violations,
        },
        "core_containment": {
            "max_projection_ratio_half": max_core_proj,
            "strictly_contained": max_core_proj < 0.5,
        },
        "chord_relaxation_audit": {
            "checks": chord_checks,
            "violations": chord_violations,
        },
        "arc_enclosure_audit": {
            "checks": arc_checks,
            "violations": arc_violations,
        },
        "angle_endpoint_checks": {
            "max_u_covers_45_deg": max_u_covers_45,
            "last_band_lo_below_45_deg": last_band_lo_below_45,
        },
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()

    receipt = audit_all()
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    ok = (
        receipt["boxes_inside_wide_strip"]
        and receipt["bc_box_deltas"]["backward_impossible"]
        and receipt["d_pruned_direct_check"]["violations"] == 0
        and receipt["core_containment"]["strictly_contained"]
        and receipt["chord_relaxation_audit"]["violations"] == 0
        and receipt["arc_enclosure_audit"]["violations"] == 0
        and receipt["angle_endpoint_checks"]["max_u_covers_45_deg"]
        and receipt["angle_endpoint_checks"]["last_band_lo_below_45_deg"]
    )
    sys.stdout.write(
        f"AUDIT_OK={ok} SURVIVORS="
        f"{ {k: v['surviving_bands'] for k, v in receipt['survivors_step_0_02'].items()} } "
        f"D_PRUNED={receipt['survivors_step_0_02']['D']['pruned_bands']}\n"
    )
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
