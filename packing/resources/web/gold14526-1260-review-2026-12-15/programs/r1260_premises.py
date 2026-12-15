#!/usr/bin/env python3
"""Clean-room exact Fraction premises checker, D4 completion, and pose-capture probe for #1260.

Written strictly blind BEFORE downloading or inspecting squares28-proof.zip or any producer code.
"""

from __future__ import annotations

import argparse
from dataclasses import dataclass
from fractions import Fraction
import json
import random
from pathlib import Path
from typing import Iterable


@dataclass(frozen=True)
class Rect:
    x0: Fraction
    y0: Fraction
    x1: Fraction
    y1: Fraction
    mass: Fraction

    @property
    def area(self) -> Fraction:
        return (self.x1 - self.x0) * (self.y1 - self.y0)

    @property
    def density(self) -> Fraction:
        return self.mass / self.area


def parse_rect_rows(
    lines: Iterable[str],
    coord_scale: Fraction = Fraction(1),
    mass_scale: Fraction = Fraction(1),
    x_offset: Fraction = Fraction(0),
) -> list[Rect]:
    """Parse 5-column (x0, y0, x1, y1, mass) rows using exact Fraction arithmetic.

    Blank lines, '#' comments, and non-numeric header lines (only if the very first
    non-comment line has alphabetic characters) are skipped.
    """
    rows: list[Rect] = []
    seen_data = False
    for raw in lines:
        s = raw.strip()
        if not s or s.startswith("#"):
            continue
        toks = s.replace(",", " ").split()
        if not seen_data and any(any(c.isalpha() for c in t) for t in toks):
            # Allow a textual header line or metadata key-value line
            continue
        if len(toks) < 5:
            raise ValueError(f"MALFORMED_ROW: expected >= 5 fields, got {len(toks)}: {s!r}")
        x0 = Fraction(toks[0]) * coord_scale + x_offset
        y0 = Fraction(toks[1]) * coord_scale + x_offset
        x1 = Fraction(toks[2]) * coord_scale + x_offset
        y1 = Fraction(toks[3]) * coord_scale + x_offset
        mass = Fraction(toks[4]) * mass_scale
        rows.append(Rect(x0, y0, x1, y1, mass))
        seen_data = True
    return rows


def d4_images(r: Rect, board_lo: Fraction, board_hi: Fraction) -> list[Rect]:
    """Return all 8 D4 dihedral images of r inside [board_lo, board_hi]^2."""
    s = board_lo + board_hi  # 2 * center
    imgs: list[Rect] = []
    for flip_x in (False, True):
        rx0, rx1 = (s - r.x1, s - r.x0) if flip_x else (r.x0, r.x1)
        for flip_y in (False, True):
            ry0, ry1 = (s - r.y1, s - r.y0) if flip_y else (r.y0, r.y1)
            imgs.append(Rect(rx0, ry0, rx1, ry1, r.mass))
            imgs.append(Rect(ry0, rx0, ry1, rx1, r.mass))
    return imgs


def complete_d4_and_check(
    rows: list[Rect],
    board_lo: Fraction,
    board_hi: Fraction,
    n_squares: int = 28,
    dedup_mode: str = "unique",
) -> tuple[bool, list[str], list[Rect], dict[str, object]]:
    """Validate input rows, complete under D4, and verify all exact measure premises.

    dedup_mode:
      - 'unique': keep each distinct geometric rectangle once; require identical mass on collision.
      - 'orbit_avg': distribute each row's mass equally over all 8 images (coalescing duplicates by sum).
    """
    errors: list[str] = []
    if not rows:
        return False, ["EMPTY_INPUT"], [], {"input_rows": 0}
    if board_hi <= board_lo:
        return False, ["INVALID_BOARD"], [], {"input_rows": len(rows)}

    for idx, r in enumerate(rows):
        if r.x1 <= r.x0 or r.y1 <= r.y0:
            errors.append(f"INVALID_RECT:row={idx}")
        if r.mass <= 0:
            errors.append(f"NONPOSITIVE_MASS:row={idx}")
        if r.x0 < board_lo or r.x1 > board_hi or r.y0 < board_lo or r.y1 > board_hi:
            errors.append(f"OUTSIDE_BOARD:row={idx}")

    if errors:
        return False, errors, [], {"input_rows": len(rows)}

    completed_map: dict[tuple[Fraction, Fraction, Fraction, Fraction], Fraction] = {}
    collision_same_mass = 0
    collision_diff_mass = 0

    for idx, r in enumerate(rows):
        imgs = d4_images(r, board_lo, board_hi)
        if dedup_mode == "unique":
            seen_in_row: set[tuple[Fraction, Fraction, Fraction, Fraction]] = set()
            for im in imgs:
                key = (im.x0, im.y0, im.x1, im.y1)
                if key in seen_in_row:
                    continue
                seen_in_row.add(key)
                if key in completed_map:
                    if completed_map[key] == im.mass:
                        collision_same_mass += 1
                    else:
                        collision_diff_mass += 1
                        errors.append(f"MASS_CONFLICT:row={idx}")
                else:
                    completed_map[key] = im.mass
        elif dedup_mode == "orbit_avg":
            w = r.mass / 8
            for im in imgs:
                key = (im.x0, im.y0, im.x1, im.y1)
                completed_map[key] = completed_map.get(key, Fraction(0)) + w
        else:
            raise ValueError(f"Unknown dedup_mode: {dedup_mode}")

    completed = [Rect(k[0], k[1], k[2], k[3], m) for k, m in sorted(completed_map.items())]
    total_mass = sum((r.mass for r in completed), Fraction(0))
    if total_mass >= Fraction(n_squares):
        errors.append("TOTAL_MASS_GE_N")

    # Verify exact D4 invariance of the completed measure
    d4_invariant = True
    for r in completed:
        for im in d4_images(r, board_lo, board_hi):
            key = (im.x0, im.y0, im.x1, im.y1)
            if completed_map.get(key) != r.mass:
                d4_invariant = False
                errors.append("D4_NOT_INVARIANT")
                break
        if not d4_invariant:
            break

    side = board_hi - board_lo
    meta: dict[str, object] = {
        "input_rows": len(rows),
        "completed_rects": len(completed),
        "collision_same_mass": collision_same_mass,
        "collision_diff_mass": collision_diff_mass,
        "board_lo": str(board_lo),
        "board_hi": str(board_hi),
        "side_exact": str(side),
        "side_float": float(side),
        "n_squares": n_squares,
        "total_mass_exact": str(total_mass),
        "total_mass_float": float(total_mass),
        "margin_below_n_exact": str(Fraction(n_squares) - total_mass),
        "margin_below_n_float": float(Fraction(n_squares) - total_mass),
        "d4_invariant": d4_invariant,
        "min_rect_area_float": float(min(r.area for r in completed)),
        "max_rect_density_float": float(max(r.density for r in completed)),
        "min_x_exact": str(min(r.x0 for r in completed)),
        "max_x_exact": str(max(r.x1 for r in completed)),
        "min_y_exact": str(min(r.y0 for r in completed)),
        "max_y_exact": str(max(r.y1 for r in completed)),
    }
    return len(errors) == 0, errors, completed, meta


def unit_square_vertices(cx: Fraction, cy: Fraction, t: Fraction) -> list[tuple[Fraction, Fraction]]:
    """Exact CCW vertices of the unit square centered at (cx, cy) with tan(theta/2) = t."""
    denom = 1 + t * t
    c = (1 - t * t) / denom
    s = (2 * t) / denom
    hx_u, hy_u = c / 2, s / 2
    hx_v, hy_v = -s / 2, c / 2
    return [
        (cx + hx_u + hx_v, cy + hy_u + hy_v),
        (cx - hx_u + hx_v, cy - hy_u + hy_v),
        (cx - hx_u - hx_v, cy - hy_u - hy_v),
        (cx + hx_u - hx_v, cy + hy_u - hy_v),
    ]


def pose_in_board(
    cx: Fraction, cy: Fraction, t: Fraction, board_lo: Fraction, board_hi: Fraction
) -> bool:
    for vx, vy in unit_square_vertices(cx, cy, t):
        if vx < board_lo or vx > board_hi or vy < board_lo or vy > board_hi:
            return False
    return True


def _clip_axis(
    poly: list[tuple[Fraction, Fraction]],
    axis: int,
    bound: Fraction,
    keep_ge: bool,
) -> list[tuple[Fraction, Fraction]]:
    if not poly:
        return []
    out: list[tuple[Fraction, Fraction]] = []
    n = len(poly)
    for i in range(n):
        p1 = poly[i]
        p2 = poly[(i + 1) % n]
        v1 = p1[axis] - bound if keep_ge else bound - p1[axis]
        v2 = p2[axis] - bound if keep_ge else bound - p2[axis]
        in1 = v1 >= 0
        in2 = v2 >= 0
        if in1:
            out.append(p1)
        if in1 != in2:
            # Intersection along p1 -> p2
            denom = p2[axis] - p1[axis]
            alpha = (bound - p1[axis]) / denom
            ix = bound if axis == 0 else p1[0] + alpha * (p2[0] - p1[0])
            iy = bound if axis == 1 else p1[1] + alpha * (p2[1] - p1[1])
            out.append((ix, iy))
    return out


def polygon_area_exact(poly: list[tuple[Fraction, Fraction]]) -> Fraction:
    if len(poly) < 3:
        return Fraction(0)
    acc = Fraction(0)
    n = len(poly)
    for i in range(n):
        x1, y1 = poly[i]
        x2, y2 = poly[(i + 1) % n]
        acc += x1 * y2 - x2 * y1
    return abs(acc) / 2


def rect_poly_intersection_area_exact(
    r: Rect, poly: list[tuple[Fraction, Fraction]]
) -> Fraction:
    p = _clip_axis(poly, 0, r.x0, True)
    p = _clip_axis(p, 0, r.x1, False)
    p = _clip_axis(p, 1, r.y0, True)
    p = _clip_axis(p, 1, r.y1, False)
    return polygon_area_exact(p)


def exact_pose_capture(
    rects: list[Rect], cx: Fraction, cy: Fraction, t: Fraction
) -> Fraction:
    """Exact Fraction capture of the unit square centered at (cx, cy) with tan(theta/2) = t."""
    poly = unit_square_vertices(cx, cy, t)
    px0 = min(v[0] for v in poly)
    px1 = max(v[0] for v in poly)
    py0 = min(v[1] for v in poly)
    py1 = max(v[1] for v in poly)
    total = Fraction(0)
    for r in rects:
        if r.x1 <= px0 or r.x0 >= px1 or r.y1 <= py0 or r.y0 >= py1:
            continue
        if px0 <= r.x0 and r.x1 <= px1 and py0 <= r.y0 and r.y1 <= py1:
            # Check if all 4 corners of r are inside the square? No, square may be rotated!
            pass
        area = rect_poly_intersection_area_exact(r, poly)
        if area > 0:
            total += r.mass * area / r.area
    return total


def _float_capture(
    frects: list[tuple[float, float, float, float, float]], cx: float, cy: float, t: float
) -> float:
    """Fast float approximation ONLY for proposing low-capture poses (never trusted for verdicts)."""
    d = 1.0 + t * t
    c = (1.0 - t * t) / d
    s = (2.0 * t) / d
    hx_u, hy_u = 0.5 * c, 0.5 * s
    hx_v, hy_v = -0.5 * s, 0.5 * c
    verts = (
        (cx + hx_u + hx_v, cy + hy_u + hy_v),
        (cx - hx_u + hx_v, cy - hy_u + hy_v),
        (cx - hx_u - hx_v, cy - hy_u - hy_v),
        (cx + hx_u - hx_v, cy + hy_u - hy_v),
    )
    px0 = min(v[0] for v in verts)
    px1 = max(v[0] for v in verts)
    py0 = min(v[1] for v in verts)
    py1 = max(v[1] for v in verts)

    def clip(poly: list[tuple[float, float]], axis: int, bnd: float, ge: bool) -> list[tuple[float, float]]:
        if not poly:
            return []
        out: list[tuple[float, float]] = []
        m = len(poly)
        for i in range(m):
            p1 = poly[i]
            p2 = poly[(i + 1) % m]
            in1 = (p1[axis] >= bnd) if ge else (p1[axis] <= bnd)
            in2 = (p2[axis] >= bnd) if ge else (p2[axis] <= bnd)
            if in1:
                out.append(p1)
            if in1 != in2:
                a = (bnd - p1[axis]) / (p2[axis] - p1[axis])
                out.append(
                    (bnd, p1[1] + a * (p2[1] - p1[1]))
                    if axis == 0
                    else (p1[0] + a * (p2[0] - p1[0]), bnd)
                )
        return out

    tot = 0.0
    vlist = list(verts)
    for x0, y0, x1, y1, dens in frects:
        if x1 <= px0 or x0 >= px1 or y1 <= py0 or y0 >= py1:
            continue
        p = clip(vlist, 0, x0, True)
        p = clip(p, 0, x1, False)
        p = clip(p, 1, y0, True)
        p = clip(p, 1, y1, False)
        if len(p) >= 3:
            acc = 0.0
            m = len(p)
            for i in range(m):
                acc += p[i][0] * p[(i + 1) % m][1] - p[(i + 1) % m][0] * p[i][1]
            tot += 0.5 * abs(acc) * dens
    return tot


def probe_poses(
    rects: list[Rect],
    board_lo: Fraction,
    board_hi: Fraction,
    n_random: int = 80,
    seed: int = 1260,
) -> dict[str, object]:
    """Evaluate structured, random, and locally refined rational poses in exact Fraction arithmetic."""
    rng = random.Random(seed)
    mid = (board_lo + board_hi) / 2
    side = board_hi - board_lo

    def half_extent(t: Fraction) -> Fraction:
        return (1 + 2 * t - t * t) / (2 * (1 + t * t))

    candidates: list[tuple[str, Fraction, Fraction, Fraction]] = []
    # Structured poses at various angles
    for label, t in [
        ("t0", Fraction(0)),
        ("t_small", Fraction(1, 20)),
        ("t_mid", Fraction(1, 5)),
        ("t_high", Fraction(1, 3)),
        ("t_45approx", Fraction(4142, 10000)),
    ]:
        h = half_extent(t)
        hi = board_hi - h
        candidates.append((f"{label}_corner", hi, hi, t))
        candidates.append((f"{label}_wall_mid", hi, mid, t))
        candidates.append((f"{label}_center", mid, mid, t))
        candidates.append((f"{label}_diag_mid", (mid + hi) / 2, (mid + hi) / 2, t))
        if hi - mid > Fraction(1):
            candidates.append((f"{label}_one_in", hi - 1, hi, t))
            candidates.append((f"{label}_one_one", hi - 1, hi - 1, t))

    # Random rational poses across fundamental domain
    for i in range(n_random):
        t = Fraction(rng.randint(0, 41421), 100000)
        h = half_extent(t)
        hi = board_hi - h
        u = Fraction(rng.randint(0, 10000), 10000)
        v = Fraction(rng.randint(0, 10000), 10000)
        cx = mid + u * (hi - mid)
        cy = mid + v * (hi - mid)
        candidates.append((f"rand_{i}", cx, cy, t))

    # Float coordinate-search refinement from best 8 float seeds
    frects = [(float(r.x0), float(r.y0), float(r.x1), float(r.y1), float(r.density)) for r in rects]
    fmid = float(mid)
    fhi_board = float(board_hi)
    scored = []
    for lbl, cx, cy, t in candidates:
        scored.append((_float_capture(frects, float(cx), float(cy), float(t)), lbl, float(cx), float(cy), float(t)))
    scored.sort(key=lambda z: z[0])

    for rank, (_, _, x, y, t) in enumerate(scored[:8]):
        step_xy = 0.05
        step_t = 0.02
        cur = _float_capture(frects, x, y, t)
        for _ in range(18):
            improved = False
            for dx, dy, dt in (
                (step_xy, 0, 0), (-step_xy, 0, 0),
                (0, step_xy, 0), (0, -step_xy, 0),
                (0, 0, step_t), (0, 0, -step_t),
            ):
                nt = min(0.414213, max(0.0, t + dt))
                nh = (1.0 + 2.0 * nt - nt * nt) / (2.0 * (1.0 + nt * nt))
                lim = fhi_board - nh - 1e-9
                nx = min(lim, max(fmid, x + dx))
                ny = min(lim, max(fmid, y + dy))
                val = _float_capture(frects, nx, ny, nt)
                if val < cur - 1e-12:
                    x, y, t, cur = nx, ny, nt, val
                    improved = True
            if not improved:
                step_xy *= 0.5
                step_t *= 0.5
        # Quantize back to exact feasible rational
        qt = Fraction(int(round(t * 100000)), 100000)
        qh = half_extent(qt)
        qhi = board_hi - qh
        qcx = min(qhi, max(mid, Fraction(int(round(x * 100000)), 100000)))
        qcy = min(qhi, max(mid, Fraction(int(round(y * 100000)), 100000)))
        candidates.append((f"refined_{rank}", qcx, qcy, qt))

    results = []
    below_one = 0
    min_item = None
    for lbl, cx, cy, t in candidates:
        assert pose_in_board(cx, cy, t, board_lo, board_hi), f"Pose out of board: {lbl}"
        val = exact_pose_capture(rects, cx, cy, t)
        if val < 1:
            below_one += 1
        rec = {
            "label": lbl,
            "cx": str(cx),
            "cy": str(cy),
            "t": str(t),
            "capture_exact": str(val),
            "capture_float": float(val),
        }
        results.append(rec)
        if min_item is None or val < Fraction(min_item["capture_exact"]):
            min_item = rec

    return {
        "n_poses": len(results),
        "below_one": below_one,
        "min_pose": min_item,
        "top_10_lowest": sorted(results, key=lambda r: Fraction(r["capture_exact"]))[:10],
        "side_exact": str(side),
    }


def main() -> int:
    ap = argparse.ArgumentParser(description="Clean-room exact premises & pose-capture checker.")
    ap.add_argument("rect_file", type=Path)
    ap.add_argument("--board-lo", default="-0.00054")
    ap.add_argument("--board-hi", default="5.74554")
    ap.add_argument("--n-squares", type=int, default=28)
    ap.add_argument("--coord-scale", default="1")
    ap.add_argument("--mass-scale", default="1")
    ap.add_argument("--x-offset", default="0")
    ap.add_argument("--dedup-mode", choices=("unique", "orbit_avg"), default="unique")
    ap.add_argument("--probe", action="store_true")
    ap.add_argument("--n-random", type=int, default=80)
    ap.add_argument("--out", type=Path)
    args = ap.parse_args()

    board_lo = Fraction(args.board_lo)
    board_hi = Fraction(args.board_hi)
    rows = parse_rect_rows(
        args.rect_file.read_text(encoding="utf-8").splitlines(),
        coord_scale=Fraction(args.coord_scale),
        mass_scale=Fraction(args.mass_scale),
        x_offset=Fraction(args.x_offset),
    )
    ok, errors, completed, meta = complete_d4_and_check(
        rows, board_lo, board_hi, n_squares=args.n_squares, dedup_mode=args.dedup_mode
    )
    out: dict[str, object] = {"ok": ok, "errors": errors, "premises": meta}
    if ok and args.probe:
        out["probe"] = probe_poses(completed, board_lo, board_hi, n_random=args.n_random)
    text = json.dumps(out, indent=2)
    if args.out:
        args.out.write_text(text + "\n", encoding="utf-8")
    else:
        print(text)
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
