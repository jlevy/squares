"""Exact captures of rotated squares on a rectangle field (review of issue 1286).

Clean-room: written before either attachment was downloaded. A falsification test only:
it evaluates finitely many poses and proves nothing about the others.

A pose is a centre (cx, cy), board-centred, and t = tan(theta/2) rational, so cos and sin
are rational. The square of half-width w is clipped against each rectangle with
Sutherland-Hodgman in `Fraction`; the capture is the sum of density times clipped area.
A pose is admissible when the unit square with that centre and angle lies in the board.
"""

from __future__ import annotations

import argparse
import json
import random
import time
from fractions import Fraction
from pathlib import Path
from typing import Any

from r1286_field import Rect, centred_rects, field_from_doc, parse_field, read_field_bytes

Pt = tuple[Fraction, Fraction]


def cos_sin(t: Fraction) -> tuple[Fraction, Fraction]:
    den = 1 + t * t
    return (1 - t * t) / den, 2 * t / den


def half_extent(t: Fraction) -> Fraction:
    c, s = cos_sin(t)
    return (abs(c) + abs(s)) / 2


def square(cx: Fraction, cy: Fraction, t: Fraction, w: Fraction) -> list[Pt]:
    c, s = cos_sin(t)
    return [
        (cx + c * u - s * v, cy + s * u + c * v) for u, v in ((w, -w), (w, w), (-w, w), (-w, -w))
    ]


def _clip(poly: list[Pt], axis: int, bound: Fraction, keep_less: bool) -> list[Pt]:
    out: list[Pt] = []
    n = len(poly)
    for k in range(n):
        p, q = poly[k], poly[(k + 1) % n]
        pin = p[axis] <= bound if keep_less else p[axis] >= bound
        qin = q[axis] <= bound if keep_less else q[axis] >= bound
        if pin:
            out.append(p)
        if pin != qin:
            lam = (bound - p[axis]) / (q[axis] - p[axis])
            out.append((p[0] + lam * (q[0] - p[0]), p[1] + lam * (q[1] - p[1])))
    return out


def area(poly: list[Pt]) -> Fraction:
    total = Fraction(0)
    n = len(poly)
    for k in range(n):
        x0, y0 = poly[k]
        x1, y1 = poly[(k + 1) % n]
        total += x0 * y1 - x1 * y0
    return abs(total) / 2


def capture(rects: list[Rect], poly: list[Pt]) -> Fraction:
    xs = [p[0] for p in poly]
    ys = [p[1] for p in poly]
    bx0, bx1, by0, by1 = min(xs), max(xs), min(ys), max(ys)
    total = Fraction(0)
    for x0, y0, x1, y1, m in rects:
        if x1 <= bx0 or x0 >= bx1 or y1 <= by0 or y0 >= by1:
            continue
        piece = _clip(poly, 0, x1, True)
        piece = _clip(piece, 0, x0, False) if piece else piece
        piece = _clip(piece, 1, y1, True) if piece else piece
        piece = _clip(piece, 1, y0, False) if piece else piece
        if len(piece) >= 3:
            total += m * area(piece) / ((x1 - x0) * (y1 - y0))
    return total


def poses(side: Fraction, seed: int, n_random: int, extra: list[Pt]) -> list[tuple[str, Fraction, Fraction, Fraction]]:
    rng = random.Random(seed)
    out: list[tuple[str, Fraction, Fraction, Fraction]] = []
    small = [
        "0", "1/1000000000", "1/100000000", "1/20000000", "1/10000000", "1/5000000",
        "1/2500000", "1/1000000", "1/100000", "1/10000", "1/1000", "1/100", "1/20", "1/10",
        "1/5", "3/10", "2/5", "207/500",
    ]
    for ts in small:
        t = Fraction(ts)
        d = side / 2 - half_extent(t)
        fracs = [Fraction(0), Fraction(1), Fraction(1, 3), Fraction(7, 11), Fraction(-1, 2)]
        for f in fracs:
            out.append((f"wall t={ts} y={f}", d, d * f, t))
        for cx, cy in extra:
            if abs(cx) <= d and abs(cy) <= d:
                out.append((f"axis-argmin t={ts}", cx, cy, t))
            else:
                out.append((f"axis-argmin-clamped t={ts}", min(cx, d), min(cy, d), t))
    for k in range(n_random):
        t = Fraction(rng.randrange(0, 414213562), 10**9)
        d = side / 2 - half_extent(t)
        cx = d * Fraction(rng.randrange(-(10**6), 10**6 + 1), 10**6)
        cy = d * Fraction(rng.randrange(-(10**6), 10**6 + 1), 10**6)
        out.append((f"random {k}", cx, cy, t))
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--zip", type=Path)
    ap.add_argument("--member")
    ap.add_argument("--path", type=Path)
    ap.add_argument("--side", required=True)
    ap.add_argument("--shrink-bits", type=int, default=28)
    ap.add_argument("--random", type=int, default=150)
    ap.add_argument("--argmin", nargs="*", default=[])
    ap.add_argument("--out", type=Path, required=True)
    args = ap.parse_args()
    t0 = time.monotonic()
    side = Fraction(args.side)
    field = field_from_doc(parse_field(read_field_bytes(args.zip, args.member, args.path)))
    rects = centred_rects(field)
    r = 1 - Fraction(1, 2**args.shrink_bits)
    extra = [
        (Fraction(args.argmin[k]), Fraction(args.argmin[k + 1]))
        for k in range(0, len(args.argmin) - 1, 2)
    ]
    rows: list[dict[str, Any]] = []
    least: tuple[Fraction, str] | None = None
    below = 0
    for label, cx, cy, t in poses(side, 1286, args.random, extra):
        d = side / 2 - half_extent(t)
        assert abs(cx) <= d and abs(cy) <= d
        shrunk = capture(rects, square(cx, cy, t, r / 2))
        if shrunk < 1:
            below += 1
        if least is None or shrunk < least[0]:
            least = (shrunk, label)
        rows.append({"pose": label, "t": str(t), "shrunk_capture_minus_one": float(shrunk - 1)})
    assert least is not None
    out = {
        "side": str(side),
        "poses": len(rows),
        "below_one": below,
        "least_shrunk_capture_minus_one": float(least[0] - 1),
        "least_pose": least[1],
        "wall_seconds": round(time.monotonic() - t0, 1),
        "rows": rows,
    }
    args.out.write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps({k: v for k, v in out.items() if k != "rows"}, indent=1))


if __name__ == "__main__":
    main()
