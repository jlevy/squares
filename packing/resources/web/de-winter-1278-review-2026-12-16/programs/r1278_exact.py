#!/usr/bin/env python3
"""Clean-room exact verifier for the blind stage 4 review of issue 1278 (lane-r1278).

Written from packing/witnesses/witness.schema.yaml and the geometry alone, before any
object of JoostdeWinter/square-packing was fetched. Imports nothing of sqpack, devtools or
the source. Standard library plus PyYAML (parsing only). All decisions are made in
fractions.Fraction; no float takes part in a verdict.

A Witness/v2 document with rational scalars proves s(n) <= S iff

  H2  n == len(squares), ids unique;
  H3  every square is an exact unit square;
  H4  every corner lies in [0, S]^2;
  H5  every unordered pair of squares has disjoint interiors.

H5 is decided twice on every pair that needs deciding:

  Method A  separating axes: the pair's gap is the greatest, over the four edge normals
            of the two squares, of the signed distance between their shadows. Interiors
            are disjoint iff gap >= 0.
  Method B  Sutherland-Hodgman clipping of one square by the other's four half-planes
            and the exact twice-area of the result. Interiors are disjoint iff it is 0.

Which pairs are decided. With centre difference d, the gap along an edge normal u of one
square is |u.d| - 1/2 - h, h <= sqrt(2)/2 the other's half-width along u, and one of that
square's two normals has |u.d| >= |d|/sqrt(2). So |d|^2 >= 8 gives gap >= 2 - (1 +
sqrt(2))/2 > 3/4: such a pair is disjoint and cannot hold the least gap once the least gap
found is at most 3/4 (asserted). Every pair with |d|^2 < 8 goes through Method A. Method B
runs on every such pair whose closed axis-aligned bounding boxes meet; a pair whose
bounding boxes are apart along x or y is disjoint on that axis, and Method B records it
as disjoint without clipping. A disagreement between the two methods on any pair refuses
the witness.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import random
import re
import sys
import time
from fractions import Fraction
from pathlib import Path
from typing import Any

import yaml

F = Fraction
Point = tuple[Fraction, Fraction]
_TOKEN = re.compile(r"^[+-]?(?:\d+(?:/[1-9]\d*)?|\d+\.\d+)$")
FAR2 = F(8)
FAR_GAP = F(3, 4)


class Refused(ValueError):
    """The document is not a proof of the bound."""


def rational(token: Any) -> Fraction:
    if isinstance(token, bool):
        raise Refused(f"boolean where a scalar was expected: {token!r}")
    if isinstance(token, int):
        return F(token)
    if not isinstance(token, str) or not _TOKEN.match(token):
        raise Refused(f"not an exact rational literal: {token!r}")
    return F(token)


def point(value: Any) -> Point:
    if not isinstance(value, list) or len(value) != 2:
        raise Refused(f"not a point: {value!r}")
    return rational(value[0]), rational(value[1])


def dot(a: Point, b: Point) -> Fraction:
    return a[0] * b[0] + a[1] * b[1]


def sub(a: Point, b: Point) -> Point:
    return a[0] - b[0], a[1] - b[1]


def corners_of(document: dict[str, Any]) -> tuple[list[list[Point]], Fraction, list[str]]:
    """H2 and H3: return corners in lower-left coordinates, the side, and problems."""
    problems: list[str] = []
    if document.get("square_size") != "1":
        problems.append("square_size is not '1'")
    if (document.get("scalar") or {}).get("kind") != "rational":
        problems.append("scalar.kind is not rational")
    side = rational(document.get("side"))
    if side <= 0:
        problems.append("side is not positive")
    entries = document.get("squares")
    if not isinstance(entries, list):
        raise Refused("squares is not a list")
    if document.get("n") != len(entries):
        problems.append(f"n={document.get('n')!r} but {len(entries)} squares")
    ids = [entry.get("id") for entry in entries]
    if len(set(map(repr, ids))) != len(ids):
        problems.append("square ids are not unique")
    origin = (document.get("coordinates") or {}).get("origin")
    if origin == "lower-left":
        shift = F(0)
    elif origin == "container-center":
        shift = side / 2
    else:
        raise Refused(f"unknown origin {origin!r}")
    representation = document.get("representation")
    half = F(1, 2)
    out: list[list[Point]] = []
    for index, entry in enumerate(entries):
        if representation == "corners":
            raw = entry.get("corners")
            if not isinstance(raw, list) or len(raw) != 4:
                raise Refused(f"square {index}: not four corners")
            quad = [point(p) for p in raw]
        elif representation == "center-basis":
            cx, cy = point(entry.get("center"))
            c, s = point(entry.get("basis"))
            if c * c + s * s != 1:
                problems.append(f"square {index}: basis is not a unit vector")
            u, v = (c * half, s * half), (-s * half, c * half)
            quad = [
                (cx - u[0] - v[0], cy - u[1] - v[1]),
                (cx + u[0] - v[0], cy + u[1] - v[1]),
                (cx + u[0] + v[0], cy + u[1] + v[1]),
                (cx - u[0] + v[0], cy - u[1] + v[1]),
            ]
        else:
            raise Refused(f"representation {representation!r} is not exact geometry")
        quad = [(x + shift, y + shift) for x, y in quad]
        edges = [sub(quad[(k + 1) % 4], quad[k]) for k in range(4)]
        for k in range(4):
            if dot(edges[k], edges[k]) != 1:
                problems.append(f"square {index}: edge {k} does not have length 1")
            if dot(edges[k], edges[(k + 1) % 4]) != 0:
                problems.append(f"square {index}: corner {k} is not a right angle")
        cross = edges[0][0] * edges[1][1] - edges[0][1] * edges[1][0]
        if cross == 0:
            problems.append(f"square {index}: degenerate")
        if cross < 0:  # make counter-clockwise for the clipper
            quad = [quad[0], quad[3], quad[2], quad[1]]
        out.append(quad)
    return out, side, problems


def shadow(quad: list[Point], axis: Point) -> tuple[Fraction, Fraction]:
    values = [dot(p, axis) for p in quad]
    return min(values), max(values)


def gap_a(left: list[Point], right: list[Point]) -> Fraction:
    """Method A: greatest signed shadow distance over the four edge normals."""
    best: Fraction | None = None
    for quad in (left, right):
        for k in (0, 1):
            axis = sub(quad[k + 1], quad[k])  # a unit edge; normals of a square are edges
            llo, lhi = shadow(left, axis)
            rlo, rhi = shadow(right, axis)
            gap = max(rlo - lhi, llo - rhi)
            if best is None or gap > best:
                best = gap
    assert best is not None
    return best


def twice_area_b(left: list[Point], right: list[Point]) -> Fraction:
    """Method B: twice the area of the intersection, by exact clipping (both CCW)."""
    polygon = list(right)
    for k in range(4):
        a, b = left[k], left[(k + 1) % 4]
        ex, ey = b[0] - a[0], b[1] - a[1]

        def inside(p: Point, a: Point = a, ex: Fraction = ex, ey: Fraction = ey) -> Fraction:
            return ex * (p[1] - a[1]) - ey * (p[0] - a[0])

        clipped: list[Point] = []
        for i, current in enumerate(polygon):
            previous = polygon[i - 1]
            sc, sp = inside(current), inside(previous)
            if sc >= 0:
                if sp < 0:
                    t = sp / (sp - sc)
                    clipped.append(
                        (
                            previous[0] + t * (current[0] - previous[0]),
                            previous[1] + t * (current[1] - previous[1]),
                        )
                    )
                clipped.append(current)
            elif sp >= 0:
                t = sp / (sp - sc)
                clipped.append(
                    (
                        previous[0] + t * (current[0] - previous[0]),
                        previous[1] + t * (current[1] - previous[1]),
                    )
                )
        polygon = clipped
        if len(polygon) < 3:
            return F(0)
    return sum(
        (
            polygon[i - 1][0] * polygon[i][1] - polygon[i][0] * polygon[i - 1][1]
            for i in range(len(polygon))
        ),
        F(0),
    )


def decide(document: dict[str, Any], *, expect_n: int | None = None) -> dict[str, Any]:
    """Decide one Witness/v2 document. Never raises on a refusal; reports it."""
    started = time.perf_counter()
    try:
        quads, side, problems = corners_of(document)
    except Refused as error:
        return {"valid": False, "problems": [str(error)]}
    n = len(quads)
    if expect_n is not None and n != expect_n:
        problems.append(f"{n} squares where {expect_n} were claimed")

    wall = None
    wall_violations = 0
    wall_contacts = 0
    for quad in quads:
        for x, y in quad:
            clearance = min(x, y, side - x, side - y)
            if wall is None or clearance < wall:
                wall = clearance
            if clearance < 0:
                wall_violations += 1
            elif clearance == 0:
                wall_contacts += 1
    assert wall is not None
    if wall_violations:
        problems.append(f"{wall_violations} corners outside the box")

    centres = [(sum(p[0] for p in q) / 4, sum(p[1] for p in q) / 4) for q in quads]
    boxes = [
        (min(p[0] for p in q), max(p[0] for p in q), min(p[1] for p in q), max(p[1] for p in q))
        for q in quads
    ]
    order = sorted(range(n), key=lambda i: centres[i][0])
    least_gap: Fraction | None = None
    least_pair: tuple[int, int] | None = None
    near = clipped = touching = overlaps_a = overlaps_b = disagreements = 0
    box_apart_near = 0
    worst: list[tuple[int, int]] = []
    three = F(3)
    for position, i in enumerate(order):
        xi, yi = centres[i]
        for j in order[position + 1 :]:
            dx = centres[j][0] - xi
            if dx >= three:
                break
            dy = centres[j][1] - yi
            if dy >= three or dy <= -three or dx * dx + dy * dy >= FAR2:
                continue
            near += 1
            lo, hi = (i, j) if i < j else (j, i)
            gap = gap_a(quads[lo], quads[hi])
            if least_gap is None or gap < least_gap or (gap == least_gap and (lo, hi) < least_pair):
                least_gap, least_pair = gap, (lo, hi)
            overlap_a = gap < 0
            touching += gap == 0
            bi, bj = boxes[lo], boxes[hi]
            apart = bi[1] < bj[0] or bj[1] < bi[0] or bi[3] < bj[2] or bj[3] < bi[2]
            if apart:
                box_apart_near += 1
                overlap_b = False
            else:
                clipped += 1
                overlap_b = twice_area_b(quads[lo], quads[hi]) > 0
            overlaps_a += overlap_a
            overlaps_b += overlap_b
            if overlap_a != overlap_b:
                disagreements += 1
            if (overlap_a or overlap_b) and len(worst) < 5:
                worst.append((lo, hi))
    if n > 1 and least_gap is None:
        least_gap = FAR_GAP  # no pair within the near radius
    if least_gap is not None and least_gap > FAR_GAP:
        least_gap = None  # the near filter does not bound it; report unknown
    if overlaps_a or overlaps_b:
        problems.append(f"overlapping pairs: A={overlaps_a} B={overlaps_b} first={worst}")
    if disagreements:
        problems.append(f"{disagreements} Method A/B disagreements")
    return {
        "valid": not problems,
        "problems": problems[:12],
        "n": n,
        "representation": document.get("representation"),
        "side": str(side),
        "pairs_total": n * (n - 1) // 2,
        "pairs_far_by_centre_distance": n * (n - 1) // 2 - near,
        "pairs_method_a": near,
        "pairs_method_b_clipped": clipped,
        "pairs_method_b_box_apart": box_apart_near,
        "touching_pairs": int(touching),
        "method_ab_disagreements": disagreements,
        "wall_contacts": wall_contacts,
        "least_wall_clearance": str(wall),
        "least_pair_gap": None if least_gap is None else str(least_gap),
        "least_pair": least_pair,
        "seconds": round(time.perf_counter() - started, 2),
    }


def ceil12(value: Fraction) -> Fraction:
    scaled = value * 10**12
    whole = scaled.numerator // scaled.denominator
    if whole != scaled:
        whole += 1
    return F(whole, 10**12)


def decimal_text(value: Fraction, places: int) -> str:
    sign = "-" if value < 0 else ""
    value = abs(value)
    scaled = value.numerator * 10**places // value.denominator
    whole, frac = divmod(scaled, 10**places)
    return f"{sign}{whole}.{frac:0{places}d}"


def load(path: Path) -> dict[str, Any]:
    with path.open("rb") as handle:
        document = yaml.load(handle, Loader=yaml.CSafeLoader)  # noqa: S506 - safe loader
    if not isinstance(document, dict):
        raise Refused("not a mapping")
    return document


def unwrap(document: dict[str, Any]) -> dict[str, Any]:
    """The witness inside its softschema envelope, or the document itself."""
    inner = document.get("witness")
    return inner if isinstance(inner, dict) else document


# ---------------------------------------------------------------- synthetic self-tests


def _doc(corner_sets: list[list[tuple[Any, Any]]], side: Any, n: int | None = None) -> dict:
    return {
        "id": "W-selftest",
        "n": len(corner_sets) if n is None else n,
        "side": str(side),
        "square_size": "1",
        "representation": "corners",
        "scalar": {"kind": "rational"},
        "coordinates": {"origin": "lower-left", "axes": "x-right-y-up", "angle_unit": "not-applicable"},
        "squares": [
            {"id": k + 1, "corners": [[str(F(x)), str(F(y))] for x, y in quad]}
            for k, quad in enumerate(corner_sets)
        ],
    }


def _axis(x: Any, y: Any) -> list[tuple[Fraction, Fraction]]:
    x, y = F(x), F(y)
    return [(x, y), (x + 1, y), (x + 1, y + 1), (x, y + 1)]


def _rot345(x: Any, y: Any) -> list[tuple[Fraction, Fraction]]:
    """Unit square with edge direction (3/5, 4/5), lowest corner at (x, y)."""
    x, y = F(x), F(y)
    u, v = (F(3, 5), F(4, 5)), (F(-4, 5), F(3, 5))
    return [(x, y), (x + u[0], y + u[1]), (x + u[0] + v[0], y + u[1] + v[1]), (x + v[0], y + v[1])]


def selftest() -> dict[str, Any]:
    eps = F(1, 10**30)
    results: dict[str, Any] = {}
    grid = [_axis(0, 0), _axis(1, 0), _axis(0, 1), _axis(1, 1)]
    r = decide(_doc(grid, 2))
    basis = _doc(grid, 2)
    basis["representation"] = "center-basis"
    basis["squares"] = [
        {"id": k + 1, "center": [str(q[0][0] + F(1, 2)), str(q[0][1] + F(1, 2))], "basis": ["1", "0"]}
        for k, q in enumerate(grid)
    ]
    rb = decide(basis)
    results["K0a"] = (
        r["valid"] and r["touching_pairs"] == 6 and r["least_pair_gap"] == "0"
        and r["least_wall_clearance"] == "0" and rb["valid"] and rb["touching_pairs"] == 6
    )
    # rotated square whose lowest corner (x, 1) rests on the top edge y = 1 of an axis square
    rot = [_axis(1, 0), _rot345(F(3, 2), 1)]
    r = decide(_doc(rot, 4))
    results["K0b"] = r["valid"] and r["least_pair_gap"] == "0" and r["touching_pairs"] == 1
    bad = [_axis(0, 0), [(x - eps, y) for x, y in _axis(1, 0)], _axis(0, 1), _axis(1, 1)]
    r = decide(_doc(bad, 2))
    results["K0c"] = (not r["valid"]) and r["method_ab_disagreements"] == 0 and r["least_pair_gap"] == str(-eps)
    bad = [_axis(1, 0), [(x, y - eps) for x, y in _rot345(F(3, 2), 1)]]
    r = decide(_doc(bad, 4))
    results["K0d"] = (not r["valid"]) and r["method_ab_disagreements"] == 0 and r["least_pair_gap"] == str(-eps)
    r = decide(_doc(grid, 2 - eps))
    results["K0e"] = (not r["valid"]) and r["least_wall_clearance"] == str(-eps)
    stretched = [(F(0), F(0)), (1 + eps, F(0)), (1 + eps, F(1)), (F(0), F(1))]
    skew = [(F(0), F(0)), (F(1), F(0)), (1 + eps, F(1)), (eps, F(1))]
    notunit = _doc(grid, 2)
    notunit["representation"] = "center-basis"
    notunit["squares"] = [{"id": 1, "center": ["1/2", "1/2"], "basis": [str(1 + eps), "0"]}]
    notunit["n"] = 1
    dup = _doc(grid, 2)
    dup["squares"][3]["id"] = 1
    results["K0f"] = not any(
        decide(d)["valid"]
        for d in (_doc([stretched], 3), _doc([skew], 3), notunit, _doc(grid, 2, n=5), dup)
    ) and decide(_doc([_axis(0, 0)], 1))["valid"]
    rng = random.Random(1278)
    both = {True: 0, False: 0}
    zero = 0
    disagreements = 0
    triples = [(3, 4, 5), (5, 12, 13), (8, 15, 17), (7, 24, 25), (20, 21, 29), (1, 0, 1), (0, 1, 1)]
    for trial in range(300):
        quads = []
        for _ in range(2):
            a, b, c = rng.choice(triples)
            u = (F(a, c), F(b, c))
            v = (-u[1], u[0])
            scale = 1000 if trial % 3 else 4
            x, y = F(rng.randrange(0, 2 * scale), scale), F(rng.randrange(0, 2 * scale), scale)
            quads.append([(x, y), (x + u[0], y + u[1]), (x + u[0] + v[0], y + u[1] + v[1]), (x + v[0], y + v[1])])
        g = gap_a(quads[0], quads[1])
        area = twice_area_b(quads[0], quads[1])
        both[g < 0] += 1
        zero += g == 0
        disagreements += (g < 0) != (area > 0)
    results["K0g"] = disagreements == 0 and both[True] > 20 and both[False] > 20
    results["K0g_counts"] = {"overlapping": both[True], "disjoint": both[False], "touching": int(zero)}
    x = F(18973352742316, 10**12)
    results["K0h"] = ceil12(x) == x and ceil12(x + eps) == x + F(1, 10**12) and decimal_text(x, 12) == "18.973352742316"
    results["all_passed"] = all(v for k, v in results.items() if isinstance(v, bool))
    return results


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("witness", nargs="*", type=Path)
    parser.add_argument("--selftest", action="store_true")
    parser.add_argument("--json-out", type=Path)
    args = parser.parse_args()
    out: dict[str, Any] = {"program": "r1278_exact.py", "python": sys.version.split()[0]}
    ok = True
    if args.selftest:
        out["selftest"] = selftest()
        ok = out["selftest"]["all_passed"]
        print("SELFTEST", json.dumps(out["selftest"]))
    out["decisions"] = {}
    for path in args.witness:
        data = path.read_bytes()
        try:
            result = decide(unwrap(load(path)))
        except Refused as error:
            result = {"valid": False, "problems": [str(error)]}
        result["bytes"] = len(data)
        result["sha256"] = hashlib.sha256(data).hexdigest()
        if result.get("side"):
            side = F(result["side"])
            result["side_ceil12"] = decimal_text(ceil12(side), 12)
            result["side_decimal_30"] = decimal_text(side, 30)
        out["decisions"][path.name] = result
        ok = ok and result["valid"]
        print(path.name, "VALID" if result["valid"] else "REFUSED", result.get("side_ceil12"), result.get("problems"))
    if args.json_out:
        args.json_out.write_text(json.dumps(out, indent=1, sort_keys=True) + "\n")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
