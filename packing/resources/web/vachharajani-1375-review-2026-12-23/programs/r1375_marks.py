"""Exact branch and bound for the 45-mark cover statement of issue 1375 (lane-r1375).

Clean-room: written from the statement in the source's prose (PROOF.md, Lemma 1) before
any program or proof file of the source was opened.  Standard library only; run with
``python3 -I``.

Statement.  B = 83839/12500.  Every unit square T inside [0, B]^2, at any angle, has one
of the 45 marks p with |p|_T <= rho = 9999/20000, where |p|_T is the larger absolute
coordinate of p in the frame of T.

Method.  A pose is (x, y, theta).  A quarter turn of the frame leaves |p|_T unchanged, the
reflection x -> B - x sends theta to -theta, and the half turn of the board keeps theta;
the mark set is checked to be invariant under both reflections.  So theta in [0, pi/4]
and x <= B/2 suffice.  theta = 2 atan(t) with t rational, so cos and sin are rational at
the ends of a range.  A box of poses is proved covered by one mark p if, at each of the
four corners (x, y) of the box, with w = p - (x, y), the maxima over the range of
|cos*wx + sin*wy| and |-sin*wx + cos*wy| are at most rho: for a fixed angle both are
convex in (x, y), so the corners decide the rectangle.  The maximum of |a cos + b sin|
over a range is at an end, or equals sqrt(a^2 + b^2) when the direction of +-(a, b) lies
in the range; all three are compared in integers.  Floating point only proposes a mark
and a split.  A box is dropped without proof only when it lies outside the centres that
some angle of its range allows, which is decided in integers.

Commands:
    run [--json OUT]        the statement
    selftest [--json OUT]   controls K0e (a mark removed) and K0f (rho lowered)
"""

from __future__ import annotations

import json
import math
import sys
import time
from fractions import Fraction

UNIT = 50000
B_UNITS = 335356  # B = 83839/12500 in units of 1/50000
ROW_A = (48303, 96053, 143803, 191553, 239303, 287053)
ROW_B = (24428, 72178, 119928, 167678, 215428, 263178, 310928)
ROWS = ((45000, ROW_A), (88500, ROW_B), (132000, ROW_A), (167678, ROW_B), (203356, ROW_A), (246856, ROW_B), (290356, ROW_A))
MARKS: list[tuple[int, int]] = [(x, y) for y, row in ROWS for x in row]
RHO = Fraction(9999, 20000)

SHIFT = 24  # coordinates are integers in units of 1/(50000 * 2^24)
SC = UNIT << SHIFT
TBITS = 40  # t = tan(theta/2) is an integer over 2^40
TQ = 1 << TBITS


def symmetric(marks: list[tuple[int, int]]) -> bool:
    """The mark set is invariant under both reflections of the board."""
    have = set(marks)
    return all((B_UNITS - x, y) in have and (x, B_UNITS - y) in have for x, y in marks)


def trig(p: int) -> tuple[int, int, int]:
    """(C, S, R) with cos = C/R, sin = S/R for t = p / 2^TBITS, reduced by powers of two."""
    q = TQ
    while p and not (p & 1) and not (q & 1):
        p >>= 1
        q >>= 1
    if p == 0:
        return (1, 0, 1)
    return (q * q - p * p, 2 * p * q, q * q + p * p)


class Cover:
    """One run of the branch and bound."""

    def __init__(self, marks: list[tuple[int, int]], rho: Fraction, min_width: float = 2.0**-14) -> None:
        self.marks = [(x << SHIFT, y << SHIFT) for x, y in marks]
        self.fmarks = [(x / UNIT, y / UNIT) for x, y in marks]
        self.rho_n = rho.numerator
        self.rho_d = rho.denominator
        self.frho = float(rho)
        self.min_width = min_width
        self.boxes = 0
        self.proved = 0
        self.outside = 0
        self.max_depth = 0
        self.open: list[dict[str, object]] = []
        self.witness: dict[str, object] | None = None

    def maxabs_le(self, a: int, b: int, t0: tuple[int, int, int], t1: tuple[int, int, int]) -> bool:
        """max over the range of |a cos + b sin| <= rho * SC, exactly."""
        c0, s0, r0 = t0
        c1, s1, r1 = t1
        if abs(a * c0 + b * s0) * self.rho_d > self.rho_n * SC * r0:
            return False
        if abs(a * c1 + b * s1) * self.rho_d > self.rho_n * SC * r1:
            return False
        cross0 = c0 * b - s0 * a
        cross1 = a * s1 - b * c1
        if (cross0 >= 0 and cross1 >= 0) or (cross0 <= 0 and cross1 <= 0):
            return (a * a + b * b) * self.rho_d * self.rho_d <= self.rho_n * self.rho_n * SC * SC
        return True

    def mark_serves(self, m: int, box: tuple[int, int, int, int], t0: tuple[int, int, int], t1: tuple[int, int, int]) -> bool:
        """Mark m is within rho of every pose of the box."""
        px, py = self.marks[m]
        x0, x1, y0, y1 = box
        for x in (x0, x1):
            for y in (y0, y1):
                wx, wy = px - x, py - y
                if not self.maxabs_le(wx, wy, t0, t1):
                    return False
                if not self.maxabs_le(wy, -wx, t0, t1):
                    return False
        return True

    def propose(self, x: float, y: float, theta: float) -> list[int]:
        """Marks in order of their frame norm at one pose (floating point, a proposal only)."""
        c, s = math.cos(theta), math.sin(theta)
        scored = []
        for m, (px, py) in enumerate(self.fmarks):
            wx, wy = px - x, py - y
            if abs(wx) > 0.75 or abs(wy) > 0.75:
                continue
            scored.append((max(abs(c * wx + s * wy), abs(-s * wx + c * wy)), m))
        scored.sort()
        return [m for _, m in scored[:3]]

    def exact_uncovered(self, x: int, y: int, p: int) -> bool:
        """The pose (x, y, t = p/2^TBITS) is a square inside the board with no mark within rho."""
        c, s, r = trig(p)
        # Inside the board: x >= (c + s)/(2r) and x <= B - (c + s)/(2r), for 0 <= theta <= pi/2.
        h2 = (c + s) * SC  # 2 r h in coordinate units
        for z in (x, y):
            if 2 * r * z < h2 or 2 * r * ((B_UNITS << SHIFT) - z) < h2:
                return False
        for px, py in self.marks:
            wx, wy = px - x, py - y
            u = abs(c * wx + s * wy) * self.rho_d
            v = abs(-s * wx + c * wy) * self.rho_d
            if u <= self.rho_n * SC * r and v <= self.rho_n * SC * r:
                return False
        return True

    def run(self, t_hi: int, stop_at_witness: bool, limit: int = 30_000_000) -> None:
        """Depth-first search over boxes (x0, x1, y0, y1, p0, p1)."""
        bmax = B_UNITS << SHIFT
        stack = [(0, bmax // 2 + 1, 0, bmax, 0, t_hi, 0)]
        while stack:
            x0, x1, y0, y1, p0, p1, depth = stack.pop()
            self.boxes += 1
            if self.boxes > limit:
                self.open.append({"reason": "box limit", "left": len(stack) + 1})
                return
            self.max_depth = max(self.max_depth, depth)
            t0, t1 = trig(p0), trig(p1)
            # Centres some angle of the range allows: z >= h, z <= B - h, with h >= h(theta0)
            # on [0, pi/4], where h = (cos + sin)/2 increases.  Clip to a superset, in integers.
            c0, s0, r0 = t0
            lo = ((c0 + s0) * SC) // (2 * r0)  # floor of h(theta0) in coordinate units
            hi = bmax - lo
            x0, x1, y0, y1 = max(x0, lo), min(x1, hi), max(y0, lo), min(y1, hi)
            if x0 > x1 or y0 > y1:
                self.outside += 1
                continue
            theta0 = 2 * math.atan(p0 / TQ)
            theta1 = 2 * math.atan(p1 / TQ)
            fx, fy = (x0 + x1) / (2 * SC), (y0 + y1) / (2 * SC)
            done = False
            for m in self.propose(fx, fy, (theta0 + theta1) / 2):
                if self.mark_serves(m, (x0, x1, y0, y1), t0, t1):
                    done = True
                    break
            if done:
                self.proved += 1
                continue
            wx, wy = (x1 - x0) / SC, (y1 - y0) / SC
            wt = (theta1 - theta0) * 0.71
            if max(wx, wy, wt) < self.min_width:
                xm, ym, pm = (x0 + x1) // 2, (y0 + y1) // 2, (p0 + p1) // 2
                if self.exact_uncovered(xm, ym, pm):
                    self.witness = {
                        "x": str(Fraction(xm, SC)),
                        "y": str(Fraction(ym, SC)),
                        "tan_half_theta": str(Fraction(pm, TQ)),
                        "meaning": "a unit square inside the board with every mark farther than rho, decided in integers",
                    }
                    if stop_at_witness:
                        return
                self.open.append({"box": [x0 / SC, x1 / SC, y0 / SC, y1 / SC, theta0, theta1], "reason": "minimum width"})
                if len(self.open) > 1000:
                    return
                continue
            if wx >= wy and wx >= wt:
                xm = (x0 + x1) // 2
                stack.append((x0, xm, y0, y1, p0, p1, depth + 1))
                stack.append((xm, x1, y0, y1, p0, p1, depth + 1))
            elif wy >= wt:
                ym = (y0 + y1) // 2
                stack.append((x0, x1, y0, ym, p0, p1, depth + 1))
                stack.append((x0, x1, ym, y1, p0, p1, depth + 1))
            else:
                pm = (p0 + p1) // 2
                stack.append((x0, x1, y0, y1, p0, pm, depth + 1))
                stack.append((x0, x1, y0, y1, pm, p1, depth + 1))

    def report(self) -> dict[str, object]:
        """What the run decided."""
        return {
            "boxes": self.boxes,
            "proved_by_one_mark": self.proved,
            "dropped_outside_centre_domain": self.outside,
            "max_depth": self.max_depth,
            "open_boxes": len(self.open),
            "first_open": self.open[:3],
            "uncovered_pose": self.witness,
            "cover_proved": not self.open and self.witness is None,
        }


def t_upper() -> int:
    """An integer p with p/2^TBITS >= tan(pi/8) = sqrt(2) - 1, checked by (1 + t)^2 >= 2."""
    p = int((math.sqrt(2) - 1) * TQ) + 2
    assert (TQ + p) * (TQ + p) >= 2 * TQ * TQ
    return p


def statement(marks: list[tuple[int, int]], rho: Fraction, stop_at_witness: bool = False) -> dict[str, object]:
    """Run the cover for a mark set and a radius."""
    start = time.process_time()
    cover = Cover(marks, rho)
    out: dict[str, object] = {
        "marks": len(marks),
        "rho": str(rho),
        "board_side": str(Fraction(B_UNITS, UNIT)),
        "marks_symmetric_under_both_reflections": symmetric(marks),
        "angle_range": "theta in [0, 2 atan(p/2^40)] with (1 + p/2^40)^2 >= 2, so [0, pi/4] is covered",
        "centre_range": "x <= B/2, every y",
    }
    cover.run(t_upper(), stop_at_witness)
    out.update(cover.report())
    out["cpu_seconds"] = round(time.process_time() - start, 1)
    return out


def main(argv: list[str]) -> int:
    """Command line."""
    out_path = None
    if "--json" in argv:
        at = argv.index("--json")
        out_path = argv[at + 1]
        del argv[at : at + 2]
    if argv[0] == "run":
        result = statement(MARKS, RHO)
        ok = bool(result["cover_proved"]) and bool(result["marks_symmetric_under_both_reflections"])
    elif argv[0] == "selftest":
        # K0e: with a mark removed the symmetry reduction no longer holds, so the removed mark
        # is taken with its three images (the centre mark is its own image).
        centre = (167678, 167678)
        corner = {(48303, 45000), (287053, 45000), (48303, 290356), (287053, 290356)}
        k0e_centre = statement([m for m in MARKS if m != centre], RHO, stop_at_witness=True)
        k0e_corner = statement([m for m in MARKS if m not in corner], RHO, stop_at_witness=True)
        k0f = statement(MARKS, Fraction(9, 20), stop_at_witness=True)
        result = {"K0e_centre_mark_removed": k0e_centre, "K0e_corner_orbit_removed": k0e_corner, "K0f_rho_9_20": k0f}
        ok = all(not r["cover_proved"] and r["uncovered_pose"] is not None for r in (k0e_centre, k0e_corner, k0f))
        result["all_as_expected"] = ok
    else:
        raise SystemExit(__doc__)
    text = json.dumps(result, indent=1)
    if out_path:
        with open(out_path, "w", encoding="utf-8") as handle:
            handle.write(text + "\n")
    sys.stdout.write(text[:4000] + "\n")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
