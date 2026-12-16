"""Exact decision of the near-axis band for a rectangle field (review of issue 1286).

Clean-room: written before either attachment of issue 1286 or the upstream archive was
downloaded, from the mathematics alone. It is not a branch-and-bound.

The fact it uses. For a density that is a finite sum of constants on axis-parallel
rectangles, the mass captured by an axis-parallel square of half-width `a` centred at
`(cx, cy)` is bilinear in `(cx, cy)` on every cell of the arrangement of the lines
`cx = x_b - a`, `cx = x_b + a`, `cy = y_b - a`, `cy = y_b + a` over the rectangle edges
`x_b`, `y_b`. A bilinear function on a rectangle attains its minimum at a corner, so the
minimum over a centre box is attained at a vertex of that arrangement cut by the box. The
program evaluates every such vertex.

How a vertex is evaluated. Densities are floored to multiples of `2^-QBITS` (less mass, so
a lower bound), and the cumulative mass tables of that floored field are exact integers.
Each table entry is converted to binary64 by one correctly rounded division, and a vertex
value is four table look-ups of the form `Cg + dx*U + dy*V + dx*dy*R` with nonnegative
terms, combined as `((C11 - C01) - C10) + C00`. With `u = 2^-53` and total mass `M < 38`:
every term has relative error at most `5u`, three additions add at most `u` each, so each
`C` is within `9u*M`; the three final operations add at most `u*2M` each. The computed
value is within `42*u*M < 1.8e-13` of the floored field's capture. `E = 1e-11` is used.
A vertex passes outright when its binary64 value is at least `1 + E`; every other vertex
is evaluated exactly in `Fraction` on the unfloored field, and passes when that is at
least one. Nothing is accepted on a binary64 comparison closer than `E`.

The band. For `t = tan(theta/2)` in `[t_a, t_b]` inside `[0, sqrt 2 - 1]`, a square of
half-width `w` at angle `theta` contains the axis-parallel square of half-width
`w/(cos theta + sin theta)` with the same centre, and `cos + sin` increases on
`[0, pi/4]`, so every such square contains the one for `t_b`:
`a = w (1 + t_b^2)/(1 + 2 t_b - t_b^2)`. A unit square at angle `theta` inside the board
of side `L` centred at the origin has `|cx|, |cy| <= L/2 - h(t)` with
`h(t) = (1 + 2t - t^2)/(2(1 + t^2))` increasing, so `d = L/2 - h(t_a)` bounds the centres
of the whole node. A node passes when the axis decision passes for `(a, d)`; a node that
does not pass is bisected. A node that fails at the floor width leaves the band undecided:
it is never a refutation of the claim, since the inner square is smaller than the square.
"""

from __future__ import annotations

import argparse
import bisect
import json
import math
import sys
import time
from fractions import Fraction
from pathlib import Path
from typing import Any

import numpy as np
from r1286_field import (
    Field,
    Rect,
    centred_rects,
    field_from_doc,
    parse_field,
    premises,
    read_field_bytes,
    scale_masses,
)

QBITS = 160
E_FLOAT = 1e-11
KEEP = 4000
MAX_CELLS = 40_000_000


def half_extent(t: Fraction) -> Fraction:
    return (1 + 2 * t - t * t) / (2 * (1 + t * t))


def inner_half_width(w: Fraction, t_b: Fraction) -> Fraction:
    return w * (1 + t_b * t_b) / (1 + 2 * t_b - t_b * t_b)


class AxisField:
    """Cumulative tables of a centred rectangle field, exact below and binary64 on top."""

    def __init__(self, rects: list[Rect]) -> None:
        self.rects = rects
        self.inv_area = [1 / ((x1 - x0) * (y1 - y0)) for x0, y0, x1, y1, _m in rects]
        self.total = sum((r[4] for r in rects), Fraction(0))
        den = 1
        for x0, y0, x1, y1, _m in rects:
            for v in (x0, y0, x1, y1):
                den = math.lcm(den, v.denominator)
        self.den = den
        xi = sorted({int(v * den) for r in rects for v in (r[0], r[2])})
        yi = sorted({int(v * den) for r in rects for v in (r[1], r[3])})
        self.xi, self.yi = xi, yi
        nx, ny = len(xi), len(yi)
        if (nx - 1) * (ny - 1) > MAX_CELLS:
            raise MemoryError(f"grid too large: {nx} x {ny}")
        xpos = {v: k for k, v in enumerate(xi)}
        ypos = {v: k for k, v in enumerate(yi)}
        q_one = 1 << QBITS
        diff: list[dict[int, int]] = [dict() for _ in range(nx)]
        for x0, y0, x1, y1, m in rects:
            i0, i1 = xpos[int(x0 * den)], xpos[int(x1 * den)]
            j0, j1 = ypos[int(y0 * den)], ypos[int(y1 * den)]
            wid, hgt = xi[i1] - xi[i0], yi[j1] - yi[j0]
            q = (m.numerator * q_one * den * den) // (m.denominator * wid * hgt)
            for i, j, s in ((i0, j0, q), (i1, j0, -q), (i0, j1, -q), (i1, j1, q)):
                diff[i][j] = diff[i].get(j, 0) + s
        dxs = [xi[k + 1] - xi[k] for k in range(nx - 1)]
        dys = [yi[k + 1] - yi[k] for k in range(ny - 1)]
        cells_x, cells_y = nx - 1, ny - 1
        self.cg = np.zeros((cells_x, cells_y))
        self.u = np.zeros((cells_x, cells_y))
        self.v = np.zeros((cells_x, cells_y))
        self.r = np.zeros((cells_x, cells_y))
        s_cg = q_one * den * den
        s_uv = q_one * den
        col = [0] * ny  # column sums of diff over rows 0..i
        cg_prev = [0] * ny  # Cg at node row i
        v_prev = [0] * cells_y  # V at node row i
        for i in range(cells_x):
            for j, s in diff[i].items():
                col[j] += s
            rho = [0] * cells_y
            acc = 0
            for j in range(cells_y):
                acc += col[j]
                if acc < 0:
                    raise ArithmeticError("negative density")
                rho[j] = acc
            u_row = [0] * cells_y
            acc = 0
            for j in range(cells_y):
                u_row[j] = acc
                acc += rho[j] * dys[j]
            self.cg[i, :] = [cg_prev[j] / s_cg for j in range(cells_y)]
            self.u[i, :] = [u_row[j] / s_uv for j in range(cells_y)]
            self.v[i, :] = [v_prev[j] / s_uv for j in range(cells_y)]
            self.r[i, :] = [rho[j] / q_one for j in range(cells_y)]
            dx = dxs[i]
            cg_next = [0] * ny
            acc = 0  # mass of row-cells i, columns < j
            for j in range(1, ny):
                acc += rho[j - 1] * dx * dys[j - 1]
                cg_next[j] = cg_prev[j] + acc
            cg_prev = cg_next
            v_prev = [v_prev[j] + rho[j] * dx for j in range(cells_y)]
        self.x_edges = [Fraction(v, den) for v in xi]
        self.y_edges = [Fraction(v, den) for v in yi]

    def _locate(self, values: list[Fraction], grid: list[int]) -> tuple[np.ndarray, np.ndarray]:
        den = self.den
        lo, hi = Fraction(grid[0], den), Fraction(grid[-1], den)
        idx = np.zeros(len(values), dtype=np.int64)
        off = np.zeros(len(values))
        for k, val in enumerate(values):
            v = min(max(val, lo), hi)
            i = bisect.bisect_right(grid, v * den) - 1
            i = min(max(i, 0), len(grid) - 2)
            idx[k] = i
            off[k] = float(v - Fraction(grid[i], den))
        return idx, off

    def _cum(
        self, ix: np.ndarray, dx: np.ndarray, jy: np.ndarray, dy: np.ndarray
    ) -> np.ndarray:
        rows = ix[:, None]
        cols = jy[None, :]
        dxc = dx[:, None]
        dyc = dy[None, :]
        out = self.cg[rows, cols] + dxc * self.u[rows, cols]
        out = out + dyc * self.v[rows, cols]
        return out + (dxc * dyc) * self.r[rows, cols]

    def _values(
        self,
        ix0: np.ndarray,
        dx0: np.ndarray,
        ix1: np.ndarray,
        dx1: np.ndarray,
        jy0: np.ndarray,
        dy0: np.ndarray,
        jy1: np.ndarray,
        dy1: np.ndarray,
    ) -> np.ndarray:
        f = self._cum(ix1, dx1, jy1, dy1) - self._cum(ix0, dx0, jy1, dy1)
        f = f - self._cum(ix1, dx1, jy0, dy0)
        return f + self._cum(ix0, dx0, jy0, dy0)

    def float_grid(self, cxs: list[Fraction], cys: list[Fraction], a: Fraction) -> np.ndarray:
        """Binary64 captures on a product grid, by the path `decide` uses."""
        ix0, dx0 = self._locate([c - a for c in cxs], self.xi)
        ix1, dx1 = self._locate([c + a for c in cxs], self.xi)
        jy0, dy0 = self._locate([c - a for c in cys], self.yi)
        jy1, dy1 = self._locate([c + a for c in cys], self.yi)
        return self._values(ix0, dx0, ix1, dx1, jy0, dy0, jy1, dy1)

    def exact_capture(self, cx: Fraction, cy: Fraction, a: Fraction) -> Fraction:
        """Exact mass of the unfloored field in the axis-parallel square."""
        qx0, qx1, qy0, qy1 = cx - a, cx + a, cy - a, cy + a
        total = Fraction(0)
        for (x0, y0, x1, y1, m), inv in zip(self.rects, self.inv_area, strict=True):
            ox = min(qx1, x1) - max(qx0, x0)
            if ox <= 0:
                continue
            oy = min(qy1, y1) - max(qy0, y0)
            if oy <= 0:
                continue
            total += m * ox * oy * inv
        return total

    def candidates(self, edges: list[Fraction], a: Fraction, lo: Fraction, d: Fraction) -> list[Fraction]:
        out = {lo, d}
        for e in edges:
            for val in (e - a, e + a):
                if lo < val < d:
                    out.add(val)
        return sorted(out)

    def decide(self, a: Fraction, d: Fraction, *, quadrant: bool) -> dict[str, Any]:
        """Decide min capture >= 1 over centres in [-d, d]^2 (or [0, d]^2 by symmetry)."""
        if d < 0:
            return {"status": "PASS", "vertices": 0, "empty_domain": True}
        lo = Fraction(0) if quadrant else -d
        cxs = self.candidates(self.x_edges, a, lo, d)
        cys = self.candidates(self.y_edges, a, lo, d)
        ix0, dx0 = self._locate([c - a for c in cxs], self.xi)
        ix1, dx1 = self._locate([c + a for c in cxs], self.xi)
        jy0, dy0 = self._locate([c - a for c in cys], self.yi)
        jy1, dy1 = self._locate([c + a for c in cys], self.yi)
        thr = 1.0 + E_FLOAT
        n_below = 0
        kept_val: list[np.ndarray] = []
        kept_idx: list[np.ndarray] = []
        chunk = max(1, 2_000_000 // max(1, len(cys)))
        for start in range(0, len(cxs), chunk):
            sl = slice(start, min(len(cxs), start + chunk))
            f = self._values(ix0[sl], dx0[sl], ix1[sl], dx1[sl], jy0, dy0, jy1, dy1)
            n_below += int(np.count_nonzero(f < thr))
            flat = f.ravel()
            k = min(KEEP, flat.size)
            part = np.argpartition(flat, k - 1)[:k]
            kept_val.append(flat[part])
            kept_idx.append(part + start * len(cys))
        vals = np.concatenate(kept_val)
        idxs = np.concatenate(kept_idx)
        order = np.argsort(vals, kind="stable")[:KEEP]
        vals, idxs = vals[order], idxs[order]
        fmin = float(vals[0])
        exact_min: Fraction | None = None
        arg: tuple[Fraction, Fraction] | None = None
        n_exact = 0
        group_cut = fmin + 3 * E_FLOAT
        need_all = n_below > 0
        truncated = False
        for val, flat_index in zip(vals.tolist(), idxs.tolist(), strict=True):
            in_group = val <= group_cut
            in_below = val < thr
            if not (in_group or (need_all and in_below)):
                break
            cx = cxs[flat_index // len(cys)]
            cy = cys[flat_index % len(cys)]
            ex = self.exact_capture(cx, cy, a)
            n_exact += 1
            if exact_min is None or ex < exact_min:
                exact_min, arg = ex, (cx, cy)
            if ex < 1:
                break
        else:
            truncated = bool(vals[-1] <= group_cut) and len(vals) == KEEP
        assert exact_min is not None and arg is not None
        if exact_min < 1:
            status = "REFUSED"
        elif n_below == 0:
            status = "PASS"
        elif n_below <= len(vals):
            status = "PASS"  # every vertex below 1 + E was evaluated exactly, all >= 1
        else:
            status = "UNDECIDED"
        return {
            "status": status,
            "vertices": len(cxs) * len(cys),
            "float_min": fmin,
            "below_threshold": n_below,
            "exact_evaluations": n_exact,
            "exact_min_at_evaluated": str(exact_min),
            "exact_min_minus_one": float(exact_min - 1),
            "argmin": [str(arg[0]), str(arg[1])],
            "min_group_truncated": truncated,
        }


def decide_band(
    fld: AxisField,
    side: Fraction,
    w: Fraction,
    t_lo: Fraction,
    t_hi: Fraction,
    *,
    min_width: Fraction,
    max_nodes: int,
    deadline: float,
    quadrant: bool,
) -> dict[str, Any]:
    """Decide every square of half-width w with a unit square's centre domain, t in band."""
    stack = [(t_lo, t_hi)]
    leaves: list[dict[str, Any]] = []
    nodes = 0
    least: Fraction | None = None
    while stack:
        t_a, t_b = stack.pop()
        nodes += 1
        if nodes > max_nodes or time.monotonic() > deadline:
            return {"status": "UNDECIDED", "reason": "budget", "nodes": nodes, "leaves": len(leaves)}
        a = inner_half_width(w, t_b)
        d = side / 2 - half_extent(t_a)
        res = fld.decide(a, d, quadrant=quadrant)
        if res["status"] == "PASS":
            if not res.get("empty_domain"):
                ex = Fraction(res["exact_min_at_evaluated"])
                least = ex if least is None or ex < least else least
            leaves.append({"t_a": str(t_a), "t_b": str(t_b), "min_minus_one": res.get("exact_min_minus_one")})
            continue
        if (t_b - t_a) / 2 < min_width:
            return {
                "status": "UNDECIDED",
                "reason": "floor width",
                "node": [str(t_a), str(t_b)],
                "node_result": res,
                "nodes": nodes,
                "leaves": len(leaves),
            }
        mid = (t_a + t_b) / 2
        stack.append((mid, t_b))
        stack.append((t_a, mid))
    leaves.sort(key=lambda leaf: Fraction(leaf["t_a"]))
    cover_ok = Fraction(leaves[0]["t_a"]) == t_lo and Fraction(leaves[-1]["t_b"]) == t_hi
    for prev, nxt in zip(leaves, leaves[1:], strict=False):
        cover_ok = cover_ok and prev["t_b"] == nxt["t_a"]
    widths = [float(Fraction(leaf["t_b"]) - Fraction(leaf["t_a"])) for leaf in leaves]
    return {
        "status": "PASS" if cover_ok else "UNDECIDED",
        "nodes": nodes,
        "leaves": len(leaves),
        "cover_contiguous": cover_ok,
        "least_leaf_min_minus_one": None if least is None else float(least - 1),
        "narrowest_leaf": min(widths),
        "widest_leaf": max(widths),
        "leaf_list": leaves if len(leaves) <= 400 else leaves[:200] + leaves[-200:],
    }


def largest_side_at_axis(
    fld: AxisField, w: Fraction, lo: Fraction, hi: Fraction, steps: int, *, quadrant: bool
) -> dict[str, Any]:
    """Bisect the largest side at which every axis-parallel query passes (monotone in side)."""
    def passes(side: Fraction) -> bool:
        return fld.decide(w, side / 2 - Fraction(1, 2), quadrant=quadrant)["status"] == "PASS"

    if not passes(lo):
        return {"status": "LOW_END_FAILS"}
    if passes(hi):
        return {"status": "HIGH_END_PASSES", "hi": str(hi)}
    for _ in range(steps):
        mid = (lo + hi) / 2
        if passes(mid):
            lo = mid
        else:
            hi = mid
    return {"status": "BRACKETED", "passes_at": str(lo), "fails_at": str(hi), "passes_at_float": float(lo), "fails_at_float": float(hi)}


def heaviest_boundary_row(field: Field) -> int:
    best, best_mass = -1, Fraction(-1)
    for idx, (x0, y0, x1, y1, m) in enumerate(field.rows):
        if (x0 == 0 or y0 == 0 or x1 == field.frame or y1 == field.frame) and m > best_mass:
            best, best_mass = idx, m
    return best


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--zip", type=Path)
    ap.add_argument("--member")
    ap.add_argument("--path", type=Path)
    ap.add_argument("--side", required=True)
    ap.add_argument("--expect-rows", type=int, default=664)
    ap.add_argument("--expect-distinct", type=int, default=5288)
    ap.add_argument("--band-top", default="1/2500000")
    ap.add_argument("--shrink-bits", type=int, default=28)
    ap.add_argument("--max-nodes", type=int, default=6000)
    ap.add_argument("--budget-seconds", type=float, default=1500.0)
    ap.add_argument("--skip-controls", action="store_true")
    ap.add_argument("--out", type=Path, required=True)
    args = ap.parse_args()

    t_start = time.monotonic()
    side = Fraction(args.side)
    field = field_from_doc(parse_field(read_field_bytes(args.zip, args.member, args.path)))
    prem = premises(field, side)
    prem["rows_as_expected"] = prem["rows"] == args.expect_rows
    prem["distinct_as_expected"] = prem["distinct_rectangles"] == args.expect_distinct
    prem["total_is_38_minus_1e-9"] = Fraction(prem["total_mass"]) == 38 - Fraction(1, 10**9)
    out: dict[str, Any] = {"side": str(side), "premises": prem}
    if not prem["ok"]:
        args.out.write_text(json.dumps(out, indent=1) + "\n")
        sys.exit(1)
    quadrant = bool(prem["symmetric"])
    fld = AxisField(centred_rects(field))
    out["grid"] = {"x_edges": len(fld.xi), "y_edges": len(fld.yi), "denominator": str(fld.den)}
    print("tables built", round(time.monotonic() - t_start, 1), file=sys.stderr)

    half = Fraction(1, 2)
    r = 1 - Fraction(1, 2**args.shrink_bits)
    d0 = side / 2 - half
    out["axis_unit"] = fld.decide(half, d0, quadrant=quadrant)
    out["axis_shrunk"] = fld.decide(r * half, d0, quadrant=quadrant)
    out["shrink_factor"] = str(r)
    print("axis done", round(time.monotonic() - t_start, 1), file=sys.stderr)

    band_top = Fraction(args.band_top)
    min_width = band_top / 2**16
    for name, w in (("band_unit", half), ("band_shrunk", r * half)):
        deadline = time.monotonic() + args.budget_seconds / 2
        out[name] = decide_band(
            fld, side, w, Fraction(0), band_top,
            min_width=min_width, max_nodes=args.max_nodes, deadline=deadline, quadrant=quadrant,
        )
        out[name]["band"] = ["0", str(band_top)]
        print(name, out[name]["status"], round(time.monotonic() - t_start, 1), file=sys.stderr)

    if not args.skip_controls:
        ctl: dict[str, Any] = {}
        k1 = AxisField(centred_rects(scale_masses(field, Fraction(99, 100))))
        ctl["K1_masses_99_100"] = k1.decide(half, d0, quadrant=quadrant)
        ctl["K2_side_plus_1_1000"] = fld.decide(
            half, (side + Fraction(1, 1000)) / 2 - half, quadrant=quadrant
        )
        ctl["K3_largest_side_unit"] = largest_side_at_axis(
            fld, half, side, side + Fraction(1, 1000), 44, quadrant=quadrant
        )
        ctl["K3_largest_side_shrunk"] = largest_side_at_axis(
            fld, r * half, side, side + Fraction(1, 1000), 44, quadrant=quadrant
        )
        ctl["K6_shrunk_by_1_1000"] = fld.decide(
            (1 - Fraction(1, 1000)) * half, d0, quadrant=quadrant
        )
        drop = heaviest_boundary_row(field)
        rows = tuple(row for idx, row in enumerate(field.rows) if idx != drop)
        k7 = AxisField(centred_rects(Field(field.n, field.frame, rows, None, 0)))
        ctl["K7_drop_heaviest_boundary_row"] = {"row": drop} | k7.decide(half, d0, quadrant=quadrant)
        bumped = list(field.rows)
        x0, y0, x1, y1, m = bumped[0]
        bumped[0] = (x0, y0, x1, y1, m + Fraction(1, 10**9))
        ctl["K4_total_reaches_n"] = premises(Field(field.n, field.frame, tuple(bumped), None, 0), side)["errors"]
        out["controls"] = ctl
    out["wall_seconds"] = round(time.monotonic() - t_start, 1)
    args.out.write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps({k: (v.get("status") if isinstance(v, dict) else v) for k, v in out.items()}, indent=1))


if __name__ == "__main__":
    main()
