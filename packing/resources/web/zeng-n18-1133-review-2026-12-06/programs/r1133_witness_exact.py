"""Clean-room exact rational verification of the #1133 16-square BC witness."""

from __future__ import annotations

import argparse
import copy
import json
import math
import sys
from fractions import Fraction
from itertools import combinations, product
from pathlib import Path
from typing import Any

SIDE = Fraction("4.82287")
EDGE = Fraction("0.99999")
HALF = Fraction(1, 2)
BOX_RADIUS = Fraction("0.20")
TICKS = tuple(EDGE + i * (SIDE - 2 * EDGE) / 3 for i in range(4))
REQUIRED_MARKS = {
    (i, j) for i, j in product(range(4), repeat=2) if (i, j) not in {(1, 1), (1, 2)}
}
ANCHORS: dict[str, tuple[Fraction, Fraction]] = {
    "A": (Fraction("1.31"), Fraction("1.39")),
    "B": (Fraction("2.13"), Fraction("1.96")),
    "C": (Fraction("1.69"), Fraction("2.86")),
    "D": (Fraction("2.46"), Fraction("3.51")),
}


def rotation_from_tan_half(u: Fraction) -> tuple[Fraction, Fraction]:
    """Return exact (cos theta, sin theta) from u = tan(theta / 2)."""
    denom = 1 + u * u
    c = (1 - u * u) / denom
    s = (2 * u) / denom
    if c * c + s * s != 1:
        raise ValueError("Rotation vector is not unit length.")
    return c, s


def square_corners(
    x: Fraction,
    y: Fraction,
    c: Fraction,
    s: Fraction,
) -> tuple[tuple[Fraction, Fraction], ...]:
    """Return the four exact corners of the unit square centered at (x, y)."""
    return tuple(
        (x + (a * c - b * s) * HALF, y + (a * s + b * c) * HALF)
        for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))
    )


def pair_sat_clearance(
    axes_a: tuple[tuple[Fraction, Fraction], tuple[Fraction, Fraction]],
    corners_a: tuple[tuple[Fraction, Fraction], ...],
    axes_b: tuple[tuple[Fraction, Fraction], tuple[Fraction, Fraction]],
    corners_b: tuple[tuple[Fraction, Fraction], ...],
) -> Fraction:
    """Return max separating-axis gap between two unit squares (>= 0 iff disjoint)."""
    best: Fraction | None = None
    for nx, ny in (*axes_a, *axes_b):
        proj_a = [nx * px + ny * py for px, py in corners_a]
        proj_b = [nx * px + ny * py for px, py in corners_b]
        gap = max(min(proj_a) - max(proj_b), min(proj_b) - max(proj_a))
        if best is None or gap > best:
            best = gap
    if best is None:
        raise RuntimeError("No candidate separating axes.")
    return best


def verify_witness(payload: dict[str, Any]) -> dict[str, Any]:
    """Independently check all geometric and scope requirements in exact rationals."""
    errors: list[str] = []
    packing = payload["packing"]
    side = Fraction(packing["side"])
    if side != SIDE:
        errors.append(f"Expected side {SIDE}, got {side}")

    squares = packing["squares"]
    if len(squares) != 16:
        errors.append(f"Expected 16 squares, got {len(squares)}")

    seen_marks: set[tuple[int, int]] = set()
    min_wall_margin: Fraction | None = None
    min_mark_margin: Fraction | None = None
    min_box_margin: Fraction | None = None
    geometries: list[
        tuple[
            str,
            tuple[tuple[Fraction, Fraction], tuple[Fraction, Fraction]],
            tuple[tuple[Fraction, Fraction], ...],
        ]
    ] = []
    tilted_info: dict[str, tuple[Fraction, Fraction, Fraction]] = {}

    for item in squares:
        name = str(item["name"])
        x = Fraction(item["x"])
        y = Fraction(item["y"])
        u = Fraction(item["tan_half"])
        c, s = rotation_from_tan_half(u)
        axes = ((c, s), (-s, c))
        corners = square_corners(x, y, c, s)

        # Verify unit edge lengths and orthogonality directly from corners.
        e0 = (corners[1][0] - corners[0][0], corners[1][1] - corners[0][1])
        e1 = (corners[3][0] - corners[0][0], corners[3][1] - corners[0][1])
        if e0[0] * e0[0] + e0[1] * e0[1] != 1 or e1[0] * e1[0] + e1[1] * e1[1] != 1:
            errors.append(f"{name}: edge length squared != 1")
        if e0[0] * e1[0] + e0[1] * e1[1] != 0:
            errors.append(f"{name}: edges not orthogonal")

        for cx, cy in corners:
            margins = (cx, side - cx, cy, side - cy)
            local_min = min(margins)
            if min_wall_margin is None or local_min < min_wall_margin:
                min_wall_margin = local_min
            if local_min < 0:
                errors.append(f"{name}: corner ({float(cx)}, {float(cy)}) outside [0, L]^2")

        if "mark" in item:
            if u != 0:
                errors.append(f"{name}: marked flat square has tan_half={u} != 0")
            i, j = int(item["mark"][0]), int(item["mark"][1])
            mark = (i, j)
            if mark in seen_marks:
                errors.append(f"{name}: duplicate mark {mark}")
            seen_marks.add(mark)
            if mark not in REQUIRED_MARKS:
                errors.append(f"{name}: unexpected mark {mark}")
            else:
                mx = HALF - abs(x - TICKS[i])
                my = HALF - abs(y - TICKS[j])
                mm = min(mx, my)
                if min_mark_margin is None or mm < min_mark_margin:
                    min_mark_margin = mm
                if mm <= 0:
                    errors.append(f"{name}: mark {mark} not strictly interior (margin={mm})")
        elif name not in ("B", "C"):
            errors.append(f"Unexpected tilted square name: {name}")
        else:
            ax, ay = ANCHORS[name]
            bm = min(BOX_RADIUS - abs(x - ax), BOX_RADIUS - abs(y - ay))
            if min_box_margin is None or bm < min_box_margin:
                min_box_margin = bm
            if bm < 0:
                errors.append(f"{name}: center outside +/-0.20 box (margin={float(bm)})")
            if u > 0 or (1 - u) * (1 - u) > 2:
                errors.append(f"{name}: tan_half={u} outside [-sqrt(2)+1, 0]")
            tilted_info[name] = (x, y, u)

        geometries.append((name, axes, corners))

    if seen_marks != REQUIRED_MARKS:
        errors.append(
            f"Mark set mismatch: missing={sorted(REQUIRED_MARKS - seen_marks)}, "
            f"extra={sorted(seen_marks - REQUIRED_MARKS)}"
        )

    min_pair_gap: Fraction | None = None
    min_pair_names: tuple[str, str] | None = None
    for (name_a, axes_a, corners_a), (name_b, axes_b, corners_b) in combinations(
        geometries,
        2,
    ):
        gap = pair_sat_clearance(axes_a, corners_a, axes_b, corners_b)
        if min_pair_gap is None or gap < min_pair_gap:
            min_pair_gap = gap
            min_pair_names = (name_a, name_b)
        if gap < 0:
            errors.append(f"Overlap between {name_a} and {name_b}: gap={float(gap)}")

    # Exact transverse B/C normal clearances for both owners B and C.
    bc_transverse: dict[str, dict[str, Any]] = {}
    if "B" in tilted_info and "C" in tilted_info:
        bx, by, ub = tilted_info["B"]
        cx, cy, uc = tilted_info["C"]
        dx_bc = cx - bx
        dy_bc = cy - by
        for owner, u_own, u_other in (("B", ub, uc), ("C", uc, ub)):
            co, si = rotation_from_tan_half(u_own)
            # Edge normal (-sin theta, cos theta) dotted with (C - B).
            proj_fwd = -si * dx_bc + co * dy_bc
            proj_bwd = -proj_fwd
            u_rel = (u_other - u_own) / (1 + u_other * u_own)
            rc, rs = rotation_from_tan_half(u_rel)
            req = (1 + abs(rc) + abs(rs)) * HALF
            gap_fwd = proj_fwd - req
            gap_bwd = proj_bwd - req
            bc_transverse[owner] = {
                "angle_deg": math.degrees(2.0 * math.atan(float(u_own))),
                "forward_projection": float(proj_fwd),
                "backward_projection": float(proj_bwd),
                "required_support": float(req),
                "forward_clearance": float(gap_fwd),
                "backward_clearance": float(gap_bwd),
                "forward_separates": gap_fwd >= 0,
            }
        if not any(v["forward_separates"] for v in bc_transverse.values()):
            errors.append("Neither B nor C separates B/C along the transverse normal.")
    else:
        errors.append("Missing B or C in tilted squares.")

    return {
        "valid": len(errors) == 0,
        "errors": errors,
        "square_count": len(squares),
        "pair_count": len(squares) * (len(squares) - 1) // 2,
        "min_wall_margin": float(min_wall_margin) if min_wall_margin is not None else None,
        "min_mark_margin": float(min_mark_margin) if min_mark_margin is not None else None,
        "min_box_margin": float(min_box_margin) if min_box_margin is not None else None,
        "min_pair_gap": float(min_pair_gap) if min_pair_gap is not None else None,
        "min_pair_names": list(min_pair_names) if min_pair_names is not None else None,
        "bc_dy": float(tilted_info["C"][1] - tilted_info["B"][1])
        if {"B", "C"} <= tilted_info.keys()
        else None,
        "bc_dx": float(tilted_info["B"][0] - tilted_info["C"][0])
        if {"B", "C"} <= tilted_info.keys()
        else None,
        "bc_transverse": bc_transverse,
    }


def run_negative_controls(payload: dict[str, Any]) -> list[dict[str, Any]]:
    """Verify the exact checker rejects mutated invalid witnesses."""
    controls: list[dict[str, Any]] = []

    # 1. Push F1 outside left wall.
    m1 = copy.deepcopy(payload)
    m1["packing"]["squares"][0]["x"] = "0.49999"
    r1 = verify_witness(m1)
    controls.append({"mutation": "wall_violation_F1", "rejected": not r1["valid"]})

    # 2. Push B outside its +/-0.20 box.
    m2 = copy.deepcopy(payload)
    m2["packing"]["squares"][14]["x"] = "1.92999"
    r2 = verify_witness(m2)
    controls.append({"mutation": "box_violation_B", "rejected": not r2["valid"]})

    # 3. Flip B angle to counterclockwise (> 0).
    m3 = copy.deepcopy(payload)
    m3["packing"]["squares"][14]["tan_half"] = "0.01"
    r3 = verify_witness(m3)
    controls.append({"mutation": "positive_angle_B", "rejected": not r3["valid"]})

    # 4. Move C down so B and C overlap.
    m4 = copy.deepcopy(payload)
    m4["packing"]["squares"][15]["y"] = "2.66"
    r4 = verify_witness(m4)
    controls.append({"mutation": "bc_overlap", "rejected": not r4["valid"]})

    # 5. Shift F1 so mark (0, 0) is on the boundary, not interior.
    m5 = copy.deepcopy(payload)
    m5["packing"]["squares"][0]["x"] = "1.49999"
    r5 = verify_witness(m5)
    controls.append({"mutation": "mark_on_boundary_F1", "rejected": not r5["valid"]})

    return controls


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--witness", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()

    payload = json.loads(args.witness.read_text(encoding="utf-8"))
    result = verify_witness(payload)
    controls = run_negative_controls(payload)
    receipt = {
        "witness_check": result,
        "negative_controls": controls,
        "all_controls_rejected": all(c["rejected"] for c in controls),
    }
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    sys.stdout.write(
        f"WITNESS_VALID={result['valid']} "
        f"CONTROLS_ALL_REJECTED={receipt['all_controls_rejected']} "
        f"B_GAP={result['bc_transverse']['B']['forward_clearance']:.10f} "
        f"C_GAP={result['bc_transverse']['C']['forward_clearance']:.10f}\n"
    )
    return 0 if (result["valid"] and receipt["all_controls_rejected"]) else 1


if __name__ == "__main__":
    raise SystemExit(main())
