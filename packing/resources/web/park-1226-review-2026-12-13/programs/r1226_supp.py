"""Clean-room exact checkers for the four supplementary claims in issue #1226.

Written strictly from the mathematical specifications in the PDF notes and prose READMEs
before inspecting any executable source file in either submission archive.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path
from typing import Any

from r1226_exact import clip_rect_exact, unit_dir_from_t, unit_square_halfplanes
from r1226_premises import UNIT_SCALE, Rect, d4_images_int, half_width_h

# ---------------------------------------------------------------------------
# Supplementary Claim 1: Restricted optimum s_restricted(30) = 6 (charges.json)
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class Cell:
    kind: str  # "S" or "D"
    a: int
    b: int
    ranges: tuple[tuple[int, int], tuple[int, int], tuple[int, int], tuple[int, int]]


def _build_restricted_cells() -> list[Cell]:
    cells: list[Cell] = []
    # 2,500 straight cells: x in (a, a+1), y in (b, b+1), a,b in -25..24.
    for a in range(-25, 25):
        for b in range(-25, 25):
            rx = (a - 4, a + 5)
            ry = (b - 4, b + 5)
            ru = (a + b - 8, a + b + 10)
            rv = (a - b - 9, a - b + 9)
            cells.append(Cell("S", a, b, (rx, ry, ru, rv)))

    # 4,324 diamond cells: u in (i, i+1), v in (j, j+1), min|u| + min|v| < 46.
    for i in range(-46, 46):
        min_u = i if i >= 0 else -i - 1
        for j in range(-46, 46):
            min_v = j if j >= 0 else -j - 1
            if min_u + min_v < 46:
                s = i + j
                d = i - j - 1
                rx = ((s + 3) // 2 - 7, s // 2 + 7)
                ry = ((d + 3) // 2 - 7, d // 2 + 7)
                ru = (i - 6, i + 7)
                rv = (j - 6, j + 7)
                cells.append(Cell("D", i, j, (rx, ry, ru, rv)))
    return cells


def _d4_cell_orbit(kind: str, a: int, b: int) -> set[tuple[str, int, int]]:
    out: set[tuple[str, int, int]] = set()
    for aa in (a, -a - 1):
        for bb in (b, -b - 1):
            out.add((kind, aa, bb))
            out.add((kind, bb, aa))
    return out


def _ranges_conflict(
    r1: tuple[tuple[int, int], tuple[int, int], tuple[int, int], tuple[int, int]],
    r2: tuple[tuple[int, int], tuple[int, int], tuple[int, int], tuple[int, int]],
) -> bool:
    return all(r1[c][0] <= r2[c][1] and r2[c][0] <= r1[c][1] for c in range(4))


def verify_restricted_charges(data: Any) -> dict[str, Any]:
    if not isinstance(data, list) or len(data) != 2:
        raise ValueError("charges.json must be [marks, rounds]")
    marks_raw, rounds_raw = data
    marks: list[tuple[int, int, int, int]] = [
        (int(m[0]), int(m[1]), int(m[2]), int(m[3])) for m in marks_raw
    ]
    n_marks = len(marks)

    cells = _build_restricted_cells()
    straight_n = sum(1 for c in cells if c.kind == "S")
    diamond_n = sum(1 for c in cells if c.kind == "D")
    cell_by_key = {(c.kind, c.a, c.b): idx for idx, c in enumerate(cells)}

    # Precompute marks hitting each cell.
    cell_marks: list[list[int]] = []
    for c in cells:
        (x0, x1), (y0, y1), (u0, u1), (v0, v1) = c.ranges
        hits = [
            mi
            for mi, (mx, my, mu, mv) in enumerate(marks)
            if x0 <= mx <= x1 and y0 <= my <= y1 and u0 <= mu <= u1 and v0 <= mv <= v1
        ]
        cell_marks.append(hits)

    active = [True] * len(cells)
    round_logs: list[dict[str, Any]] = []
    total_eliminated = 0

    for r_idx, weights_raw in enumerate(rounds_raw):
        if len(weights_raw) != n_marks:
            raise ValueError(f"round {r_idx} weight length mismatch")
        weights = [int(w) for w in weights_raw]
        if any(w < 0 for w in weights):
            raise ValueError(f"round {r_idx} has negative weight")
        w_total = sum(weights)

        scores = [sum(weights[mi] for mi in cell_marks[ci]) if active[ci] else -1 for ci in range(len(cells))]
        active_indices = [ci for ci in range(len(cells)) if active[ci]]
        min_score = min(scores[ci] for ci in active_indices)

        if r_idx < len(rounds_raw) - 1:
            low_cells = [ci for ci in active_indices if 29 * scores[ci] <= w_total]
            # Eliminate every active cell that explicitly conflicts with EVERY low cell.
            if not low_cells:
                raise ValueError(f"round {r_idx} has no low cells; direct contradiction already?")
            # Fast bounding box for candidate filtering, then explicit pairwise verification!
            max_lo = [max(cells[ci].ranges[k][0] for ci in low_cells) for k in range(4)]
            min_hi = [min(cells[ci].ranges[k][1] for ci in low_cells) for k in range(4)]
            anchors: list[int] = []
            for ci in active_indices:
                r = cells[ci].ranges
                if all(r[k][0] <= min_hi[k] and max_lo[k] <= r[k][1] for k in range(4)):
                    # Explicitly check pairwise conflict against every low cell.
                    assert all(_ranges_conflict(r, cells[lj].ranges) for lj in low_cells)
                    anchors.append(ci)
            to_elim: set[int] = set()
            for ci in anchors:
                c = cells[ci]
                for key in _d4_cell_orbit(c.kind, c.a, c.b):
                    if key in cell_by_key and active[cell_by_key[key]]:
                        to_elim.add(cell_by_key[key])
            for ci in to_elim:
                active[ci] = False
            total_eliminated += len(to_elim)
            round_logs.append(
                {
                    "round": r_idx,
                    "total_weight": w_total,
                    "active_before": len(active_indices),
                    "low_cells": len(low_cells),
                    "anchors": len(anchors),
                    "eliminated_with_symmetry": len(to_elim),
                    "min_score": min_score,
                }
            )
        else:
            contradiction = 30 * min_score > w_total
            round_logs.append(
                {
                    "round": r_idx,
                    "total_weight": w_total,
                    "active_remaining": len(active_indices),
                    "min_score": min_score,
                    "lhs_30_times_min": 30 * min_score,
                    "contradiction": contradiction,
                }
            )
            if not contradiction:
                return {
                    "ok": False,
                    "reason": f"final round failed: 30*{min_score} = {30*min_score} <= {w_total}",
                    "rounds": round_logs,
                }

    return {
        "ok": True,
        "marks": n_marks,
        "straight_cells": straight_n,
        "diamond_cells": diamond_n,
        "total_cells": len(cells),
        "total_eliminated": total_eliminated,
        "remaining_cells": sum(1 for a in active if a),
        "rounds": round_logs,
    }


# ---------------------------------------------------------------------------
# Supplementary Claim 2: Single-measure barrier B = 5 + 2*sqrt(2)/3 in Q(sqrt(2))
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class QSqrt2:
    """Exact element a + b*sqrt(2) of Q(sqrt(2))."""

    a: Fraction
    b: Fraction

    @staticmethod
    def from_val(x: int | Fraction | QSqrt2) -> QSqrt2:
        if isinstance(x, QSqrt2):
            return x
        return QSqrt2(Fraction(x), Fraction(0))

    def __add__(self, other: QSqrt2 | Fraction | int) -> QSqrt2:
        o = QSqrt2.from_val(other)
        return QSqrt2(self.a + o.a, self.b + o.b)

    def __sub__(self, other: QSqrt2 | Fraction | int) -> QSqrt2:
        o = QSqrt2.from_val(other)
        return QSqrt2(self.a - o.a, self.b - o.b)

    def __neg__(self) -> QSqrt2:
        return QSqrt2(-self.a, -self.b)

    def __mul__(self, other: QSqrt2 | Fraction | int) -> QSqrt2:
        o = QSqrt2.from_val(other)
        return QSqrt2(self.a * o.a + 2 * self.b * o.b, self.a * o.b + self.b * o.a)

    def __truediv__(self, other: QSqrt2 | Fraction | int) -> QSqrt2:
        o = QSqrt2.from_val(other)
        denom = o.a * o.a - 2 * o.b * o.b
        if denom == 0:
            raise ZeroDivisionError("division by zero in Q(sqrt(2))")
        return QSqrt2(
            (self.a * o.a - 2 * self.b * o.b) / denom,
            (self.b * o.a - self.a * o.b) / denom,
        )

    def sign(self) -> int:
        if self.a == 0 and self.b == 0:
            return 0
        if self.a >= 0 and self.b >= 0:
            return 1
        if self.a <= 0 and self.b <= 0:
            return -1
        # Opposite signs: compare a^2 vs 2*b^2.
        diff = self.a * self.a - 2 * self.b * self.b
        if self.a > 0:
            return 1 if diff > 0 else -1
        return -1 if diff > 0 else 1

    def __lt__(self, other: QSqrt2 | Fraction | int) -> bool:
        return (self - other).sign() < 0

    def __le__(self, other: QSqrt2 | Fraction | int) -> bool:
        return (self - other).sign() <= 0

    def __gt__(self, other: QSqrt2 | Fraction | int) -> bool:
        return (self - other).sign() > 0

    def __ge__(self, other: QSqrt2 | Fraction | int) -> bool:
        return (self - other).sign() >= 0


SQRT2 = QSqrt2(Fraction(0), Fraction(1))


def build_barrier_tiles(extra_origin_tile: bool = False) -> tuple[QSqrt2, list[tuple[str, QSqrt2, QSqrt2, int]]]:
    """Build the 180-copy multiset directly from page 4 of Thirty-Squares-Two-Results.pdf."""
    t = SQRT2 / 6  # sqrt(2)/6
    half_side = QSqrt2(Fraction(5, 2), Fraction(0)) + t * 2  # 5/2 + 2t

    # (kind, cx, cy, copies_each) from page 4 table
    spec = [
        ("S", t * 2, t * 2, 1),
        ("S", t * 2, QSqrt2.from_val(1) + t * 2, 2),
        ("S", t * 2, QSqrt2.from_val(2) + t * 2, 3),
        ("S", QSqrt2.from_val(1) - t * 2, QSqrt2.from_val(1) + t * 2, 1),
        ("S", QSqrt2.from_val(1) - t * 2, QSqrt2.from_val(2) + t * 2, 2),
        ("S", QSqrt2.from_val(1) + t * 2, QSqrt2.from_val(1) + t * 2, 2),
        ("S", QSqrt2.from_val(1) + t * 2, QSqrt2.from_val(2) + t * 2, 4),
        ("S", QSqrt2.from_val(2) + t * 2, QSqrt2.from_val(2) + t * 2, 6),
        ("D", t, QSqrt2.from_val(Fraction(1, 2)), 1),
        ("D", t * 2, QSqrt2.from_val(Fraction(1, 2)) + t, 1),
        ("D", QSqrt2.from_val(Fraction(1, 2)), QSqrt2.from_val(Fraction(3, 2)) - t, 1),
        ("D", QSqrt2.from_val(Fraction(1, 2)), QSqrt2.from_val(Fraction(3, 2)) + t, 1),
        ("D", QSqrt2.from_val(Fraction(3, 2)) - t, QSqrt2.from_val(Fraction(3, 2)), 1),
        ("D", QSqrt2.from_val(Fraction(3, 2)), QSqrt2.from_val(Fraction(3, 2)) + t, 1),
    ]

    tiles: list[tuple[str, QSqrt2, QSqrt2, int]] = []
    for kind, x, y, mult in spec:
        orbit: set[tuple[QSqrt2, QSqrt2]] = set()
        for sx in (1, -1):
            for sy in (1, -1):
                orbit.add((x * sx, y * sy))
                orbit.add((y * sy, x * sx))
        for cx, cy in orbit:
            tiles.append((kind, cx, cy, mult))
    if extra_origin_tile:
        # Add an extra tile at a depth-6 witness point (or origin) for control K7.
        tiles.append(("S", t * 2, t * 2, 1))
    return half_side, tiles


def verify_barrier_tiles(
    half_side: QSqrt2, tiles: list[tuple[str, QSqrt2, QSqrt2, int]]
) -> dict[str, Any]:
    """Exact Q(sqrt(2)) containment and maximum open-interior depth check by slab sweep."""
    half = QSqrt2.from_val(Fraction(1, 2))
    diag_r = SQRT2 / 2  # 3t = sqrt(2)/2

    # 1. Verify containment in [-half_side, half_side]^2.
    straight_copies = 0
    diamond_copies = 0
    for kind, cx, cy, mult in tiles:
        rad = half if kind == "S" else diag_r
        if cx - rad < -half_side or cx + rad > half_side or cy - rad < -half_side or cy + rad > half_side:
            return {"ok": False, "reason": f"tile {(kind, cx, cy)} outside board"}
        if kind == "S":
            straight_copies += mult
        else:
            diamond_copies += mult

    # 2. Collect all x-events: vertical lines, diamond vertices, and pairwise edge-line crossings.
    # Straight tile edges: x = cx +- 1/2 (vertical), y = cy +- 1/2 (horizontal).
    # Diamond tile edges: y = x + (cy - cx +- r) (slope +1), y = -x + (cy + cx +- r) (slope -1).
    x_events: set[QSqrt2] = set()
    h_lines: set[QSqrt2] = set()  # y = c
    p_lines: set[QSqrt2] = set()  # y - x = c  => y = x + c
    m_lines: set[QSqrt2] = set()  # y + x = c  => y = -x + c

    for kind, cx, cy, _ in tiles:
        if kind == "S":
            x_events.add(cx - half)
            x_events.add(cx + half)
            h_lines.add(cy - half)
            h_lines.add(cy + half)
        else:
            x_events.add(cx - diag_r)
            x_events.add(cx)
            x_events.add(cx + diag_r)
            p_lines.add(cy - cx + diag_r)
            p_lines.add(cy - cx - diag_r)
            m_lines.add(cy + cx + diag_r)
            m_lines.add(cy + cx - diag_r)

    # Intersections of non-vertical line families:
    # horizontal y = h with y = x + p => x = h - p
    for h in h_lines:
        for p in p_lines:
            x_events.add(h - p)
        for m in m_lines:
            x_events.add(m - h)
    # y = x + p with y = -x + m => x = (m - p) / 2
    for p in p_lines:
        for m in m_lines:
            x_events.add((m - p) / 2)

    xs = sorted(x_events)
    max_depth = 0
    max_witness: tuple[str, str] | None = None
    slabs_tested = 0

    for idx in range(len(xs) - 1):
        xm = (xs[idx] + xs[idx + 1]) / 2
        if xm <= -half_side or xm >= half_side:
            continue
        slabs_tested += 1
        # Collect open y-intervals (ylo, yhi) with weight mult at x = xm.
        y_deltas: dict[QSqrt2, int] = {}
        for kind, cx, cy, mult in tiles:
            if kind == "S":
                if cx - half < xm < cx + half:
                    ylo = cy - half
                    yhi = cy + half
                    y_deltas[ylo] = y_deltas.get(ylo, 0) + mult
                    y_deltas[yhi] = y_deltas.get(yhi, 0) - mult
            else:
                dx = xm - cx
                abs_dx = dx if dx >= 0 else -dx
                rem = diag_r - abs_dx
                if rem > 0:
                    ylo = cy - rem
                    yhi = cy + rem
                    y_deltas[ylo] = y_deltas.get(ylo, 0) + mult
                    y_deltas[yhi] = y_deltas.get(yhi, 0) - mult
        ys = sorted(y_deltas.keys())
        depth = 0
        for j in range(len(ys) - 1):
            depth += y_deltas[ys[j]]
            if depth > max_depth:
                max_depth = depth
                ym = (ys[j] + ys[j + 1]) / 2
                max_witness = (f"{xm.a}+{xm.b}*sqrt(2)", f"{ym.a}+{ym.b}*sqrt(2)")

    return {
        "ok": True,
        "positions": len(tiles),
        "straight_copies": straight_copies,
        "diamond_copies": diamond_copies,
        "total_copies": straight_copies + diamond_copies,
        "slabs_tested": slabs_tested,
        "max_interior_depth": max_depth,
        "max_depth_witness": max_witness,
    }


# ---------------------------------------------------------------------------
# Supplementary Claim 3: Projection-Note invalid 30-square layout
# ---------------------------------------------------------------------------


def verify_projection_note_example() -> dict[str, Any]:
    """Exact Fraction verification of the 30-square invalid layout in Projection-Note.md."""
    # Tilt (24/25, 7/25), N=4 grid (x, y, x+y, x-y).
    c = Fraction(24, 25)
    s = Fraction(7, 25)
    # D(a) = 1 + 2 sin(a) sin(pi/4 - a) / sin(pi/4) = 1 + 2 s (c - s) = 1 + 2*(7/25)*(17/25) = 863/625.
    d_val = 1 + 2 * s * (c - s)
    r_val = Fraction(1, 1) / d_val
    assert d_val == Fraction(863, 625)

    # Full projected widths in (x, y, x+y, x-y):
    # |e.n| + |f.n| for e=(c, s), f=(-s, c):
    # n=(1,0): c + s = 31/25
    # n=(0,1): s + c = 31/25
    # n=(1,1): |c+s| + |c-s| = 2c = 48/25
    # n=(1,-1): |c-s| + |-(c+s)| = 2c = 48/25
    widths = [c + s, c + s, 2 * c, 2 * c]
    corr_widths = [r_val * w for w in widths]

    px = Fraction(91, 100)
    py = Fraction(101, 100)
    offset = Fraction(42, 100)
    half_ext = (c + s) / 2  # 31/50 = 0.62

    centers: list[tuple[Fraction, Fraction]] = []
    for col in range(6):
        x = half_ext + col * px
        y_off = offset if (col % 2 == 1) else Fraction(0)
        for row in range(5):
            y = half_ext + y_off + row * py
            centers.append((x, y))

    max_x = max(x + half_ext for x, _ in centers)
    max_y = max(y + half_ext for _, y in centers)
    fits_579 = max_x <= Fraction(579, 100) and max_y <= Fraction(579, 100)

    total_pairs = 0
    pass_corrected_4dir = 0
    pass_dist_gt_1 = 0
    min_dist_sq: Fraction | None = None
    true_overlaps = 0

    for i in range(len(centers)):
        x1, y1 = centers[i]
        for j in range(i + 1, len(centers)):
            total_pairs += 1
            x2, y2 = centers[j]
            dx = x2 - x1
            dy = y2 - y1
            d2 = dx * dx + dy * dy
            if min_dist_sq is None or d2 < min_dist_sq:
                min_dist_sq = d2
            if d2 > 1:
                pass_dist_gt_1 += 1
            projs = [abs(dx), abs(dy), abs(dx + dy), abs(dx - dy)]
            # Separated in at least one corrected projection (strict or weak >= corr_width):
            if any(projs[k] >= corr_widths[k] for k in range(4)):
                pass_corrected_4dir += 1
            # True overlap along identical tile axes e=(c,s), f=(-s,c):
            u = abs(dx * c + dy * s)
            v = abs(-dx * s + dy * c)
            if u < 1 and v < 1:
                true_overlaps += 1

    return {
        "ok": fits_579 and pass_corrected_4dir == 435 and pass_dist_gt_1 == 435 and true_overlaps == 61,
        "tiles": len(centers),
        "D_exact": str(d_val),
        "max_x_exact": str(max_x),
        "max_y_exact": str(max_y),
        "fits_579": fits_579,
        "total_pairs": total_pairs,
        "pass_corrected_4dir": pass_corrected_4dir,
        "pass_dist_gt_1": pass_dist_gt_1,
        "min_dist_sq_exact": str(min_dist_sq),
        "true_overlapping_pairs": true_overlaps,
    }


# ---------------------------------------------------------------------------
# Supplementary Claim 4: Zip 2 limit/obstruction.json at L = 5.896
# ---------------------------------------------------------------------------


def verify_zip2_obstruction(
    obstruction_path: Path,
    zip2_measure_path: Path,
    increase_cap: Fraction = Fraction(7396, 10000),
    tau: Fraction = Fraction(3321991545, 10**11),
) -> dict[str, Any]:
    """Exact Fraction verification of Zip 2's 5.896 fixed-orbit reweighting obstruction."""
    obs = json.loads(obstruction_path.read_text(encoding="utf-8"))
    meas = json.loads(zip2_measure_path.read_text(encoding="utf-8"))

    orbits_raw, poses_raw, baseline_raw = obs
    side = Fraction(5896, 1000)
    l_int = int(side * UNIT_SCALE)

    # 1. Verify baseline matches zip2/measure.json (481 + 142 zeros) and endpoint shifts in [0, 0.0008].
    m_rows = meas["rects"]
    if len(baseline_raw) != len(orbits_raw):
        raise ValueError("baseline length != orbits length")
    if len(m_rows) > len(orbits_raw):
        raise ValueError("more measure rows than orbits")

    max_shift = Fraction(0)
    min_shift = Fraction(0)
    baseline_match = True
    for i, mrow in enumerate(m_rows):
        if int(baseline_raw[i]) != int(mrow[4]):
            baseline_match = False
        orow = orbits_raw[i]
        for k in range(4):
            sh = Fraction(int(orow[k]) - int(mrow[k]), UNIT_SCALE)
            if sh < min_shift:
                min_shift = sh
            if sh > max_shift:
                max_shift = sh
    extra_zeros = all(int(baseline_raw[i]) == 0 for i in range(len(m_rows), len(orbits_raw)))
    shift_ok = min_shift >= 0 and max_shift <= Fraction(8, 10000)

    # 2. Verify all 170 poses are legal unit squares inside [0, 5.896]^2.
    poses: list[tuple[Fraction, Fraction, Fraction, int, list[tuple[Fraction, Fraction, Fraction]]]] = []
    total_pose_w = 0
    for idx, prow in enumerate(poses_raw):
        cx = Fraction(int(prow[0]), UNIT_SCALE)
        cy = Fraction(int(prow[1]), UNIT_SCALE)
        t = Fraction(int(prow[2]), UNIT_SCALE)
        w = int(prow[3])
        if w <= 0:
            raise ValueError(f"pose {idx} has non-positive weight {w}")
        c, s = unit_dir_from_t(t)
        h = (abs(c) + abs(s)) / 2
        if cx - h < 0 or cx + h > side or cy - h < 0 or cy + h > side:
            raise ValueError(f"pose {idx} outside [0, {side}]^2")
        hps = unit_square_halfplanes(cx, cy, t)
        poses.append((cx, cy, t, w, hps))
        total_pose_w += w

    # 3. Compute exact expected fraction a_i of each orbit captured by the weighted pose distribution.
    w_vec = [Fraction(int(b), UNIT_SCALE) for b in baseline_raw]
    w_sum = sum(w_vec, Fraction(0))

    a_exact: list[Fraction] = []
    for orow in orbits_raw:
        x0, y0, x1, y1 = int(orow[0]), int(orow[1]), int(orow[2]), int(orow[3])
        if not (0 <= x0 < x1 <= l_int and 0 <= y0 < y1 <= l_int):
            raise ValueError(f"orbit rect {orow} outside board")
        imgs = [
            Rect(
                Fraction(a, UNIT_SCALE),
                Fraction(b, UNIT_SCALE),
                Fraction(c, UNIT_SCALE),
                Fraction(d, UNIT_SCALE),
                Fraction(1, 8),
            )
            for a, b, c, d in d4_images_int(x0, y0, x1, y1, l_int)
        ]
        orbit_area = imgs[0].area
        weighted_area = Fraction(0)
        for cx, cy, t, pw, hps in poses:
            h = half_width_h(t)
            xmin, xmax = cx - h, cx + h
            ymin, ymax = cy - h, cy + h
            pose_area = Fraction(0)
            for r in imgs:
                if r.x1 <= xmin or r.x0 >= xmax or r.y1 <= ymin or r.y0 >= ymax:
                    continue
                if (
                    r.x0 >= xmin
                    and r.x1 <= xmax
                    and r.y0 >= ymin
                    and r.y1 <= ymax
                    and all(
                        a * x + b * y <= c
                        for a, b, c in hps
                        for x in (r.x0, r.x1)
                        for y in (r.y0, r.y1)
                    )
                ):
                    pose_area += r.area
                else:
                    pose_area += clip_rect_exact(r, hps)
            if pose_area > 0:
                weighted_area += pw * pose_area
        # Expected fraction of the 8-image orbit: weighted_area / (8 * orbit_area * total_pose_w)
        a_exact.append(weighted_area / (8 * orbit_area * total_pose_w))

    b_vec = [max(ai, tau) for ai in a_exact]
    b_max = max(b_vec)
    # Exact upper bound:
    # For any x >= 0 with sum x_i <= 30 and sum max(x_i - w_i, 0) <= increase_cap:
    # sum x_i a_i <= sum x_i b_i = tau * sum x_i + sum x_i (b_i - tau)
    # <= 30*tau + sum w_i (b_i - tau) + sum max(x_i - w_i, 0) * (b_i - tau)
    # <= 30*tau + sum w_i (b_i - tau) + increase_cap * (b_max - tau).
    rhs = 30 * tau + sum(wi * (bi - tau) for wi, bi in zip(w_vec, b_vec)) + increase_cap * (b_max - tau)

    return {
        "ok": baseline_match and extra_zeros and shift_ok and rhs < 1,
        "orbits": len(orbits_raw),
        "poses": len(poses),
        "baseline_match_zip2": baseline_match,
        "extra_orbits_zero": extra_zeros,
        "min_endpoint_shift": str(min_shift),
        "max_endpoint_shift": str(max_shift),
        "shift_in_0_to_0p0008": shift_ok,
        "baseline_mass_sum": str(w_sum),
        "tau": str(tau),
        "increase_cap": str(increase_cap),
        "B_max_float": f"{float(b_max):.15f}",
        "rhs_exact_float": f"{float(rhs):.12f}",
        "rhs_lt_1": rhs < 1,
        "margin_below_1": f"{float(1 - rhs):.3e}",
    }


def main() -> None:
    import argparse

    ap = argparse.ArgumentParser(description="Clean-room checkers for #1226 supplementary claims.")
    ap.add_argument("--zip1-dir", type=Path, required=True)
    ap.add_argument("--zip2-dir", type=Path, required=True)
    ap.add_argument("--out", type=Path, default=None)
    args = ap.parse_args()

    charges = json.loads((args.zip1_dir / "fast" / "charges.json").read_text(encoding="utf-8"))
    res_t1 = verify_restricted_charges(charges)
    hs, tiles = build_barrier_tiles(extra_origin_tile=False)
    res_t2 = verify_barrier_tiles(hs, tiles)
    res_proj = verify_projection_note_example()
    res_obs = verify_zip2_obstruction(
        args.zip2_dir / "limit" / "obstruction.json",
        args.zip2_dir / "measure.json",
    )
    out = {
        "theorem1_restricted_optimum": res_t1,
        "theorem2_measure_barrier": res_t2,
        "projection_note_layout": res_proj,
        "zip2_obstruction_5896": res_obs,
        "all_ok": bool(res_t1["ok"] and res_t2["ok"] and res_proj["ok"] and res_obs["ok"]),
    }
    text = json.dumps(out, indent=2) + "\n"
    if args.out is not None:
        args.out.write_text(text, encoding="utf-8")
    print(text, end="")


if __name__ == "__main__":
    main()
