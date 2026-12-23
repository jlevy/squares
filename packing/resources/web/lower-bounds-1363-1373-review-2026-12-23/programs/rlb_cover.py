"""Exact check that a mark set hits every unit tile of a square board, strictly.

Clean-room program of review lane lane-rlb (bead think-ofdu), written from the two
issues, the sources' prose and their mark coordinates, before any program of either
source was opened. Standard library only; run with ``python3 -I``.

Statement decided. Board ``[-H, H]^2`` with ``H = L/2``; marks are integer points in
millionths. HIT: every closed unit tile inside the closed board, at any angle, has a mark
strictly inside it. HIT is what makes a nearest-mark assignment injective for tiles with
disjoint interiors, with no dilation.

Method: three lemmas proved by hand in the review, each applied only where its
hypotheses are checked here in exact integers or rationals.

T (triangle). If three points are pairwise at Euclidean distance below 1, a tile centred
  anywhere in their closed triangle has one of them strictly inside. Applied to every
  triple of marks with all three squared distances below ``U^2``.
W (wall). Marks ``P``, ``Q`` at heights ``h``, ``k`` in ``(0, 1)`` above a wall,
  ``0 < d < 1`` apart along it, ``|PQ| < 1``, and
  ``p(t) = (1-h) + 2(1-d)t + (2h-4k)t^2 + 2(1+d)t^3 - (1+h)t^4 > 0`` on ``[0, 1]``.
  Then a tile inside the board centred in the trapezoid between the wall and ``PQ`` has
  ``P`` or ``Q`` strictly inside. Positivity is decided by a Sturm sequence over the
  rationals (no root in ``(0, 1]``, ``p(0) > 0``).
C (corner). A mark at distances ``a, b < 1`` from the two walls of a corner is strictly
  inside every tile inside the board whose centre lies in the rectangle between the
  corner and the mark.

The region of possible centres is ``[-(H - 1/2), H - 1/2]^2``. The closed regions of T,
W and C are subtracted from it exactly; ``full`` mode accepts when nothing of positive
area is left.

``pocket`` mode (issue 1363) accepts a weaker statement: what is left lies in the
rectangles ``|x| <= a``, ``|y| <= b`` between the two central rows, after subtracting the
two outer quadrilaterals to which lemma Q applies:

Q (quadrilateral). Corners ``(a, b), (e, f), (e, -f), (a, -b)`` with all four sides below
  1, ``d = e - a``, ``g = b + f``, ``1 > d > g > 0`` and ``(d + g)^2 < 2``. For a tile
  angle in ``[0, pi/4]`` the diagonal ``(d, -g)`` has both tile-frame components below 1
  in absolute value, so the two triangles it cuts satisfy lemma T in the tile's maximum
  norm; the other angles follow by the reflection ``y -> -y``.

and it checks the constants of the localization argument (a tile centred in a central
rectangle that misses every mark has ``0.43 < |x| < 0.57`` and ``|y| < 0.10``).

The polygon subtraction is ``subtract`` of ``r1287_hitting.py`` on main (review of issue
1287), loaded by path and checked by digest; nothing else of that program is used.

An unhit pose found by the float probe is re-evaluated exactly before it is reported.
"""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import math
import random
import sys
import time
from fractions import Fraction as F
from itertools import combinations
from pathlib import Path
from typing import Any

U = 1_000_000
R1287_SHA256 = "f668ce4c6231e39aa525c688e4fd9a643c66e4c6ad7f781113f6d51ca3896be3"

IPoint = tuple[int, int]
Point = tuple[F, F]
Poly = list[Point]
HalfPlane = tuple[F, F, F]


def load_r1287(path: Path) -> Any:
    data = path.read_bytes()
    digest = hashlib.sha256(data).hexdigest()
    if digest != R1287_SHA256:
        raise SystemExit(f"r1287_hitting.py digest {digest} is not the one on main")
    spec = importlib.util.spec_from_file_location("r1287_hitting", path)
    if spec is None or spec.loader is None:
        raise SystemExit("cannot load r1287_hitting.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def ccw(poly: Poly) -> Poly:
    total = F(0)
    for i, p in enumerate(poly):
        q = poly[(i + 1) % len(poly)]
        total += p[0] * q[1] - q[0] * p[1]
    return poly if total > 0 else poly[::-1]


def halfplanes(poly: Poly) -> list[HalfPlane]:
    """Closed half-planes ``a x + b y <= c`` whose intersection is the convex polygon."""
    poly = ccw(poly)
    out: list[HalfPlane] = []
    for i, p in enumerate(poly):
        q = poly[(i + 1) % len(poly)]
        a = q[1] - p[1]
        b = -(q[0] - p[0])
        out.append((a, b, a * p[0] + b * p[1]))
    return out


def area2(poly: Poly) -> F:
    total = F(0)
    for i, p in enumerate(poly):
        q = poly[(i + 1) % len(poly)]
        total += p[0] * q[1] - q[0] * p[1]
    return total


# ---------------------------------------------------------------- Sturm on [0, 1]

PolyQ = list[F]


def p_trim(p: PolyQ) -> PolyQ:
    while p and p[-1] == 0:
        p = p[:-1]
    return p


def p_eval(p: PolyQ, x: F) -> F:
    acc = F(0)
    for c in reversed(p):
        acc = acc * x + c
    return acc


def p_rem(a: PolyQ, b: PolyQ) -> PolyQ:
    a = list(a)
    while len(a) >= len(b) and a:
        k = a[-1] / b[-1]
        shift = len(a) - len(b)
        for i, c in enumerate(b):
            a[shift + i] -= k * c
        a = p_trim(a)
    return a


def sign_changes(values: list[F]) -> int:
    signs = [1 if v > 0 else -1 for v in values if v != 0]
    return sum(1 for s, t in zip(signs, signs[1:], strict=False) if s != t)


def positive_on_unit_interval(p: PolyQ) -> bool:
    """``p > 0`` on ``[0, 1]``, by a Sturm sequence; endpoints must not be roots."""
    p = p_trim(p)
    if p_eval(p, F(0)) <= 0 or p_eval(p, F(1)) <= 0:
        return False
    chain = [p, p_trim([i * c for i, c in enumerate(p)][1:])]
    while chain[-1]:
        r = p_rem(chain[-2], chain[-1])
        if not r:
            break
        chain.append([-c for c in r])
    roots = sign_changes([p_eval(q, F(0)) for q in chain]) - sign_changes([p_eval(q, F(1)) for q in chain])
    return roots == 0


# ---------------------------------------------------------------- regions


def frame(wall: str, half: F, m: IPoint) -> tuple[F, F]:
    x, y = F(m[0]), F(m[1])
    if wall == "bottom":
        return (x, y + half)
    if wall == "top":
        return (x, half - y)
    if wall == "left":
        return (y, x + half)
    return (y, half - x)


def unframe(wall: str, half: F, u: F, v: F) -> Point:
    if wall == "bottom":
        return (u, v - half)
    if wall == "top":
        return (u, half - v)
    if wall == "left":
        return (v - half, u)
    return (half - v, u)


def dist2(p: IPoint, q: IPoint) -> int:
    return (p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2


def triangle_regions(marks: list[IPoint]) -> tuple[list[Poly], int]:
    near = {(i, j) for i, j in combinations(range(len(marks)), 2) if dist2(marks[i], marks[j]) < U * U}
    out: list[Poly] = []
    worst = 0
    for i, j, k in combinations(range(len(marks)), 3):
        if (i, j) in near and (i, k) in near and (j, k) in near:
            tri: Poly = [(F(marks[t][0]), F(marks[t][1])) for t in (i, j, k)]
            if area2(tri) != 0:
                out.append(tri)
                worst = max(worst, dist2(marks[i], marks[j]), dist2(marks[i], marks[k]), dist2(marks[j], marks[k]))
    return out, worst


def wall_regions(marks: list[IPoint], half: F) -> tuple[list[Poly], int]:
    out: list[Poly] = []
    tested = 0
    for wall in ("bottom", "top", "left", "right"):
        framed = [frame(wall, half, m) for m in marks]
        for i, (up, h) in enumerate(framed):
            for j, (uq, k) in enumerate(framed):
                d = uq - up
                if i == j or not (0 < d < U and 0 < h < U and 0 < k < U):
                    continue
                if dist2(marks[i], marks[j]) >= U * U:
                    continue
                tested += 1
                quartic = [F(U) - h, 2 * (F(U) - d), 2 * h - 4 * k, 2 * (F(U) + d), -(F(U) + h)]
                if positive_on_unit_interval(quartic):
                    quad = [(up, F(0)), (uq, F(0)), (uq, k), (up, h)]
                    out.append([unframe(wall, half, a, b) for a, b in quad])
    return out, tested


def corner_regions(marks: list[IPoint], half: F) -> list[Poly]:
    out: list[Poly] = []
    for sx in (-1, 1):
        for sy in (-1, 1):
            for m in marks:
                a = half - sx * m[0]
                b = half - sy * m[1]
                if 0 < a < U and 0 < b < U:
                    cx, cy = sx * half, sy * half
                    out.append([(cx, cy), (F(m[0]), cy), (F(m[0]), F(m[1])), (cx, F(m[1]))])
    return out


def subtract_all(r1287: Any, pieces: list[Poly], regions: list[Poly]) -> list[Poly]:
    for region in regions:
        if not pieces:
            break
        pieces = r1287.subtract(pieces, halfplanes(region))
    return pieces


# ---------------------------------------------------------------- pocket mode


def pocket_checks(marks: list[IPoint], pieces: list[Poly], r1287: Any) -> dict[str, Any]:
    mset = set(marks)
    rows = sorted({m[1] for m in marks if m[1] > 0})
    b = rows[0]
    xs = sorted(m[0] for m in marks if m[1] == b and m[0] >= 0)
    if xs[0] != 0 or len(xs) < 2:
        raise SystemExit("central row is not of the stated shape")
    a = xs[1]
    outer = sorted(m for m in marks if m[0] > a and 0 < m[1] < U // 2)
    e, f = outer[0]
    need = [(0, b), (0, -b), (a, b), (a, -b), (-a, b), (-a, -b), (e, f), (e, -f), (-e, f), (-e, -f)]
    present = all(p in mset for p in need)
    d = e - a
    g = b + f
    sides = [dist2((a, b), (e, f)), dist2((e, f), (e, -f)), dist2((a, b), (a, -b))]
    lemma_q = {
        "a": a,
        "b": b,
        "outer_mark": [e, f],
        "d": d,
        "g": g,
        "marks_present": present,
        "sides_squared_below_U2": all(s < U * U for s in sides),
        "1_gt_d_gt_g_gt_0": U > d > g > 0,
        "(d+g)^2_lt_2": (d + g) ** 2 < 2 * U * U,
        "(d+g)^2": (d + g) ** 2,
    }
    quads = [
        [(F(s * a), F(b)), (F(s * e), F(f)), (F(s * e), F(-f)), (F(s * a), F(-b))] for s in (1, -1)
    ]
    left = subtract_all(r1287, pieces, quads)
    inside = all(abs(x) <= a and abs(y) <= b for piece in left for x, y in piece)
    area = sum((abs(area2(piece)) / 2 for piece in left), F(0))
    q = F
    constants = {
        "b_lt_1/4": F(b, U) < q(1, 4),
        "a_lt_1": a < U,
        "0.43^2+0.25^2_lt_1/4": q(43, 100) ** 2 + q(1, 4) ** 2 < q(1, 4),
        "a-0.43_lt_0.57": F(a, U) - q(43, 100) < q(57, 100),
        "b-0.10_lt_0.15": F(b, U) - q(1, 10) < q(15, 100),
        "0.47^2+0.15^2_lt_1/4": q(47, 100) ** 2 + q(15, 100) ** 2 < q(1, 4),
        "a-0.47_lt_0.53": F(a, U) - q(47, 100) < q(53, 100),
        "(0.53+0.15)^2_lt_1/2": (q(53, 100) + q(15, 100)) ** 2 < q(1, 2),
        "0.47_gt_0.15": q(47, 100) > q(15, 100),
        "2*(0.57+0.10)^2_lt_1": 2 * (q(57, 100) + q(1, 10)) ** 2 < 1,
        "pockets_disjoint_0.43_gt_0.10": q(43, 100) > q(1, 10),
    }
    ok = present and all(v for k, v in lemma_q.items() if isinstance(v, bool)) and inside and all(constants.values())
    return {
        "lemma_Q": lemma_q,
        "left_after_quadrilaterals": {
            "pieces": len(left),
            "area": str(area),
            "area_float": float(area) / U / U,
            "inside_central_rectangles": inside,
            "expected_area_4ab": str(F(4 * a * b)),
        },
        "localization_constants": constants,
        "ok": ok,
    }


# ---------------------------------------------------------------- probe


def strictly_hit_exact(marks: list[IPoint], cx: F, cy: F, c: F, s: F) -> bool:
    """Some mark strictly inside the unit tile at centre (cx, cy), axis (c, s), exactly."""
    half = F(U, 2)
    for mx, my in marks:
        dx, dy = mx - cx, my - cy
        if abs(c * dx + s * dy) < half and abs(-s * dx + c * dy) < half:
            return True
    return False


def probe(marks: list[IPoint], half: F, poses: int, seed: int) -> dict[str, Any]:
    rng = random.Random(seed)
    misses: list[dict[str, str]] = []
    hf = float(half)
    for _ in range(poses):
        t = F(rng.randrange(0, 4097), 4096)
        c, s = (1 - t * t) / (1 + t * t), 2 * t / (1 + t * t)
        reach = hf - (float(c) + float(s)) * U / 2
        cxf = rng.uniform(-reach, reach)
        cyf = rng.uniform(-reach, reach)
        cf, sf = float(c), float(s)
        if any(
            abs(cf * (mx - cxf) + sf * (my - cyf)) < U / 2 - 1 and abs(-sf * (mx - cxf) + cf * (my - cyf)) < U / 2 - 1
            for mx, my in marks
        ):
            continue
        cx, cy = F(math.floor(cxf)), F(math.floor(cyf))
        inside = abs(cx) + (c + s) * U / 2 <= half and abs(cy) + (c + s) * U / 2 <= half
        if inside and not strictly_hit_exact(marks, cx, cy, c, s):
            misses.append({"t": str(t), "cx": str(cx), "cy": str(cy)})
    return {"poses": poses, "seed": seed, "exact_misses": len(misses), "first_misses": misses[:5], "all": misses}


# ---------------------------------------------------------------- main


def check(marks: list[IPoint], side: int, mode: str, r1287: Any, probes: int) -> dict[str, Any]:
    started = time.time()
    half = F(side, 2)
    if len(set(marks)) != len(marks):
        raise SystemExit("repeated mark")
    if not all(abs(x) < half and abs(y) < half for x, y in marks):
        raise SystemExit("mark outside the open board")
    reach = half - F(U, 2)
    domain: list[Poly] = [[(-reach, -reach), (reach, -reach), (reach, reach), (-reach, reach)]]
    triangles, worst = triangle_regions(marks)
    walls, tested = wall_regions(marks, half)
    corners = corner_regions(marks, half)
    left = subtract_all(r1287, domain, triangles)
    after_triangles = sum((abs(area2(p)) / 2 for p in left), F(0))
    left = subtract_all(r1287, left, walls)
    left = subtract_all(r1287, left, corners)
    area = sum((abs(area2(p)) / 2 for p in left), F(0))
    out: dict[str, Any] = {
        "side_millionths": side,
        "marks": len(marks),
        "mode": mode,
        "triangles_with_all_edges_below_1": len(triangles),
        "largest_squared_edge_used": worst,
        "wall_pairs_tested": tested,
        "wall_trapezoids_accepted": len(walls),
        "corner_rectangles": len(corners),
        "centre_domain_area": str((2 * reach) ** 2),
        "area_left_after_triangles": str(after_triangles),
        "pieces_left": len(left),
        "area_left": str(area),
        "area_left_float": float(area) / U / U,
    }
    if mode == "full":
        out["verdict"] = "accepted" if not left else "undecided"
        if left:
            out["left_pieces_float"] = [[[float(x) / U, float(y) / U] for x, y in p] for p in left[:8]]
    else:
        pocket = pocket_checks(marks, left, r1287)
        out["pocket"] = pocket
        out["verdict"] = "accepted_outside_pockets" if pocket["ok"] else "undecided"
    if probes:
        res = probe(marks, half, probes, 20261223)
        allm = res.pop("all")
        out["probe"] = res
        if mode == "full" and allm:
            out["verdict"] = "refused"
        if mode == "pocket":
            bad = [
                m
                for m in allm
                if not (F(43, 100) * U < abs(F(m["cx"])) < F(57, 100) * U and abs(F(m["cy"])) < F(1, 10) * U)
            ]
            out["probe"]["exact_misses_outside_pockets"] = len(bad)
            if bad:
                out["verdict"] = "refused"
    out["seconds"] = round(time.time() - started, 2)
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description=(__doc__ or "").split("\n", maxsplit=1)[0])
    ap.add_argument("marks", help='JSON {"side_millionths": L, "marks": [[x, y], ...]} centred, in millionths')
    ap.add_argument("--mode", choices=["full", "pocket"], default="full")
    ap.add_argument("--r1287", required=True, help="path of r1287_hitting.py on main")
    ap.add_argument("--probe", type=int, default=0, help="random poses for the float probe")
    ap.add_argument("--out")
    args = ap.parse_args()
    data = json.loads(Path(args.marks).read_text(encoding="utf-8"))
    marks = [(int(x), int(y)) for x, y in data["marks"]]
    result = check(marks, int(data["side_millionths"]), args.mode, load_r1287(Path(args.r1287)), args.probe)
    text = json.dumps(result, indent=1)
    if args.out:
        Path(args.out).write_text(text + "\n", encoding="utf-8")
    print(text)
    return 0 if result["verdict"].startswith("accepted") else 1


if __name__ == "__main__":
    sys.exit(main())
