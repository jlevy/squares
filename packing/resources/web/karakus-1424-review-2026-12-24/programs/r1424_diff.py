"""Differential tests for the review of issue 1424: the verifier's bounds against exact
values of this lane's clean-room evaluator (r1424_spot.py).

Written after the source was read. The exact values are computed once per table and kept
in a corpus file, so that the unchanged verifier and every mutated copy are judged on the
same boxes and the same numbers. A value is kept as the floor of mu(Q) - 1 in ticks of
1/(144 * 2^44), which loses nothing: a bound is an integer, and it is above the exact
value exactly when it is above that floor.

Modes:

  corpus TABLE SHIM SEED OUT [RANDOM POINT ANGLE TREE]
      boxes of four kinds and exact values at points of each:
        random  boxes of sizes from 2^-30 of a cell to one cell, placed on walls, integer
                lines and cell boundaries of the table's own mesh as often as not
        point   boxes of one position: what the bound gives up there is rounding alone
        angle   boxes of one corner (x0, y0) and an interval of tilts, tested at both
                ends of the interval: a second-order remainder shows there
        tree    boxes of the verifier's own search of random roots: accepted leaves and
                the refused boxes above them
      SHIM must be built from the unchanged source; it gives the search and the sizes.
  pinhole TABLE SHIM SEED OUT COUNT
      for the synthetic table of r1424_plant.py (density 1 except single cells of
      density 0, three units apart): boxes whose reference square has its top vertex diagonally below a
      hole and whose positions push that vertex into it (`tip`), and boxes of up to two
      cells whose reference square is a cell away from a hole (`skip`)
  curve TABLE SHIM SEED OUT COUNT [PER_CENT ...]
      boxes of one corner and the widest interval of tilts, out of the widths given in
      per cent of the lower tilt (60 40 25 15 8 4 1 if none is given), on which the
      first-order bound still gives a value; the corner is placed so that an integer line cuts the square next to a
      vertex, where the end of the chord moves as a cotangent of the tilt. Exact values
      at five tilts. Built for the second-order remainder of a line end alone
  between CORPUS SHIM SHIM_B TABLE OUT
      how far two copies of the verifier differ on the boxes of a corpus: the largest
      difference of the two line bounds, of the area value and of the variation V. For a
      planted error that no corpus detects, it says how large the error's effect is
  run CORPUS SHIM TABLE OUT
      the bounds of one library on the corpus:
        total   the paired bound and the first-order bound, each against the least exact
                value at the points of the box: a bound above it is a violation
        area    area(p) against F0 + G.d - V.|d| - SLACK at every point p, with F0, G, V
                from prepare(): less is a violation
        point   on boxes of one position: the first-order bound, the paired bound and
                the area value F0 against the exact value, which measures the rounding
  deep CORPUS SHIM TABLE OUT TOP SEED
      the TOP boxes of the corpus on which the area part fell furthest against its
      allowance V.|d|, and the TOP boxes whose bound came nearest an exact value, sampled
      again at 59 points each: the 27 points of the 3 x 3 x 3 lattice of the box and 32
      random ones. The same three tests as `run`; it is where a remainder that is right
      at four points and wrong between them would show
  versus CORPUS SHIM TABLE SHIM_OLD TABLE_OLD OUT
      the same boxes through two checkers on one measure in two files (the old one at
      mesh 12): the area values F0, the line parts and both bounds side by side
  pairmin SHIM TABLE SEED COUNT OUT
      pairmin() against the least of its own integrand over every knot of the table's
      mesh and random points of the range

Usage: r1424_diff.py MODE ...
"""

from __future__ import annotations

import ctypes
import json
import math
import random
import sys
import time
from fractions import Fraction
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from r1424_spot import Measure, chord, square

F_BITS = 48
M_BITS = 50
ONE = 1 << F_BITS
FAIL_BELOW = -(1 << 60)
TICKS = 144 * 2**44
I64 = ctypes.c_int64
Point = tuple[int, int, int]


class Lib:
    def __init__(self, library: str, table: str, *, strict: bool = False) -> None:
        self.lib = ctypes.CDLL(library)
        self.lib.t_info.restype = I64
        self.lib.t_load.argtypes = [ctypes.c_char_p]
        self.lib.t_load_any.argtypes = [ctypes.c_char_p]
        load = self.lib.t_load if strict else self.lib.t_load_any
        self.removed = int(load(table.encode()))
        if self.removed < 0:
            raise ValueError("the library refused the table")
        self.cells = int(self.lib.t_info(0))
        self.side = int(self.lib.t_info(1))
        self.columns = int(self.lib.t_info(2))
        self.umax = int(self.lib.t_info(3))
        self.slack = int(self.lib.t_info(4))
        self.sub = int(self.lib.t_info(5))
        self.roots = int(self.lib.t_info(6))

    def bound(self, box: list[int]) -> list[int]:
        out = (I64 * 4)()
        self.lib.t_bound((I64 * 6)(*box), out)
        return [int(v) for v in out]

    def ctx(self, box: list[int]) -> list[int] | None:
        out = (I64 * 13)()
        if not self.lib.t_ctx((I64 * 6)(*box), out):
            return None
        return [int(v) for v in out]

    def tree(self, root: int, seed: int, rate: int, cap: int) -> list[list[int]] | None:
        store = (I64 * (8 * cap))()
        count = int(self.lib.t_tree(root, ctypes.c_uint64(seed), rate, cap, store))
        if count < 0:
            return None
        return [[int(v) for v in store[8 * e : 8 * e + 8]] for e in range(count)]


def exact_parts(m: Measure, p: Point) -> tuple[int, int]:
    """Floors of mu(Q) - 1 and of its area part (area integral of density - 1), in ticks.
    x and y in 2^-48 of a twelfth of a unit, u in 2^-50."""
    x, y, u = p
    poly, _ = square(m.mesh, Fraction(x, 12 * ONE), Fraction(y, 12 * ONE), Fraction(u, 1 << M_BITS))
    total = m.measure(poly)
    on_lines = Fraction(0)
    for axis in (0, 1):
        lo = min(q[axis] for q in poly)
        hi = max(q[axis] for q in poly)
        for index in range(1, m.side):
            at = Fraction(m.mesh * index)
            if at < lo or at > hi:
                continue
            ends = chord(poly, axis, at)
            a, b = min(ends), max(ends)
            for piece in range(a.__floor__(), b.__ceil__()):
                overlap = min(b, Fraction(piece + 1)) - max(a, Fraction(piece))
                if overlap > 0:
                    on_lines += m.line(index, piece) * overlap
    line_part = on_lines / (m.mesh * (1 << 32))
    return ((total - 1) * TICKS).__floor__(), ((total - line_part - 1) * TICKS).__floor__()


def inner_points(rng: random.Random, box: list[int], corners: int, inner: int) -> list[Point]:
    """The centre, some corners and some inner points of the box; u is kept above 0."""
    parts_list: list[list[Fraction]] = [[Fraction(1, 2)] * 3]
    for _ in range(corners):
        parts_list.append([Fraction(rng.choice((0, 1))) for _ in range(3)])
    for _ in range(inner):
        parts_list.append([Fraction(rng.randrange(1025), 1024) for _ in range(3)])
    out: list[Point] = []
    for parts in parts_list:
        p = [int(box[2 * e] + parts[e] * (box[2 * e + 1] - box[2 * e])) for e in range(3)]
        out.append((p[0], p[1], max(p[2], 1)))
    return out


def random_start(rng: random.Random, lib: Lib, width: int, size: float) -> int:
    step = ONE // lib.sub
    span = 12 * lib.columns
    r = rng.random()
    if r < 0.25:  # on an integer line or a wall, or a hair from it
        v = rng.randrange(lib.columns + 1) * 12 * ONE + rng.choice((-1, 0, 1)) * rng.randrange(
            1 + int(size * step)
        )
    elif r < 0.45:  # on a boundary of the table's cells, or a hair from it
        v = rng.randrange(span * lib.sub) * step + rng.choice((-1, 0, 1)) * rng.randrange(1 + width)
    else:
        v = rng.randrange(span * ONE)
    return min(max(v, 0), span * ONE - width)


def random_tilt(rng: random.Random, lib: Lib, wu: int) -> tuple[int, int]:
    r = rng.random()
    if r < 0.2:
        u0 = 0
    elif r < 0.35:
        u0 = max(0, lib.umax - wu - rng.randrange(1 + 4 * wu))
    elif r < 0.65:
        u0 = int(2.0 ** rng.uniform(-24, -2) * (1 << M_BITS))
    else:
        u0 = rng.randrange(lib.umax - 4)
    u1 = min(lib.umax, u0 + wu)
    return min(u0, u1 - 1), u1


def random_box(rng: random.Random, lib: Lib) -> list[int]:
    step = ONE // lib.sub
    size = 2.0 ** rng.uniform(-30, 0)
    widths = [max(2, int(size * 2.0 ** rng.uniform(-8, 0) * step)) for _ in range(2)]
    wu = max(2, int(size * 2.0 ** rng.uniform(-8, 0) * (1 << M_BITS) / (24 * lib.sub)))
    low = [random_start(rng, lib, widths[e], size) for e in range(2)]
    u0, u1 = random_tilt(rng, lib, wu)
    return [low[0], low[0] + widths[0], low[1], low[1] + widths[1], u0, u1]


def point_box(rng: random.Random, lib: Lib) -> list[int]:
    x = random_start(rng, lib, 0, 1.0)
    y = random_start(rng, lib, 0, 1.0)
    u, _ = random_tilt(rng, lib, 2)
    u = max(u, 1)
    return [x, x, y, y, u, u]


def angle_box(rng: random.Random, lib: Lib) -> list[int]:
    x = random_start(rng, lib, 0, 1.0)
    y = random_start(rng, lib, 0, 1.0)
    u0 = int(2.0 ** rng.uniform(-9, -1.3) * (1 << M_BITS))
    wu = int(2.0 ** rng.uniform(-14, -7) * (1 << M_BITS))
    u1 = min(lib.umax, u0 + wu)
    return [x, x, y, y, min(u0, u1 - 2), u1]


def entry(m: Measure, kind: str, box: list[int], pts: list[Point]) -> dict[str, object]:
    rows = []
    for p in pts:
        total, area = exact_parts(m, p)
        rows.append([p[0], p[1], p[2], total, area])
    return {"kind": kind, "box": box, "points": rows}


def run_corpus(argv: list[str]) -> int:
    table, shim, seed, out_path = argv[2], argv[3], int(argv[4]), argv[5]
    counts = [int(v) for v in argv[6:10]] if len(argv) >= 10 else [1500, 1500, 600, 1500]
    lib = Lib(shim, table)
    m = Measure(Path(table))
    rng = random.Random(seed)
    started = time.process_time()
    entries: list[dict[str, object]] = []
    for _ in range(counts[0]):
        box = random_box(rng, lib)
        entries.append(entry(m, "random", box, inner_points(rng, box, 2, 2)))
    for _ in range(counts[1]):
        box = point_box(rng, lib)
        entries.append(entry(m, "point", box, [(box[0], box[2], box[4])]))
    for _ in range(counts[2]):
        box = angle_box(rng, lib)
        mid = (box[4] + box[5]) >> 1
        pts = [(box[0], box[2], u) for u in (box[4], box[5], mid, (box[4] + mid) >> 1)]
        entries.append(entry(m, "angle", box, pts))
    taken = unresolved = 0
    while taken < counts[3]:
        root = rng.randrange(lib.roots)
        rows = lib.tree(root, rng.randrange(1 << 40), rng.choice((3, 30, 300)), 12)
        if rows is None:
            unresolved += 1
            continue
        for row in rows:
            box = row[:6]
            kind = "leaf" if row[7] else "parent"
            if kind == "parent" and lib.ctx(box) is None:
                continue
            entries.append(entry(m, kind, box, inner_points(rng, box, 4, 2)))
            taken += 1
    report = {
        "table_sha256": m.sha256,
        "side": m.side,
        "mesh": m.mesh,
        "seed": seed,
        "slack_of_the_shim": lib.slack,
        "roots_with_an_unresolved_box": unresolved,
        "cpu_seconds": round(time.process_time() - started, 1),
        "entries": entries,
    }
    Path(out_path).write_text(json.dumps(report) + "\n", encoding="utf-8")
    kinds: dict[str, int] = {}
    for e in entries:
        kinds[str(e["kind"])] = kinds.get(str(e["kind"]), 0) + 1
    sys.stdout.write(json.dumps({"boxes": kinds, "cpu_seconds": report["cpu_seconds"]}) + "\n")
    return 0


def run_pinhole(argv: list[str]) -> int:
    table, shim, seed, out_path, count = argv[2], argv[3], int(argv[4]), argv[5], int(argv[6])
    lib = Lib(shim, table)
    m = Measure(Path(table))
    rng = random.Random(seed)
    step = ONE // lib.sub
    half = m.half
    line = list(range(2 * m.mesh + 5, half - m.mesh, 3 * m.mesh))
    holes = [(i, j) for i in line for j in line]
    entries: list[dict[str, object]] = []
    angle = (I64 * 4)()
    while len(entries) < 2 * count:
        hi, hj = rng.choice(holes)
        u = int(2.0 ** rng.uniform(-12, -5) * (1 << M_BITS))
        lib.lib.t_angle(I64(u), angle)
        c, s = int(angle[0]), int(angle[1])
        if len(entries) < count:
            # The top vertex A4 = (x + C, y + S + C) sits a little below and to the left
            # of the lower left corner of the hole; half-widths of a quarter cell.
            kind, h = "tip", step // 4
            ax = hi * step - step // 16
            ay = hj * step - step // 16
            pts_parts = [(1, 1), (0, 0), (1, 0), (0, 1)]
        else:
            # The right edge is a cell and a half to the left of the hole and the top
            # vertex above it; half-widths of a cell and three quarters, which only a
            # wrong radius test lets through.
            kind, h = "skip", step + 3 * step // 4
            ax = hi * step - step - step // 2
            ay = hj * step + 2 * step + step // 2
            pts_parts = [(1, 1), (1, 0), (0, 1), (0, 0)]
        x, y = ax - c, ay - s - c
        box = [x - h, x + h, y - h, y + h, u, u]
        pts = [(box[0] + a * 2 * h, box[2] + b * 2 * h, u) for a, b in pts_parts]
        pts.append((x, y, u))
        entries.append(entry(m, kind, box, pts))
    report = {"table_sha256": m.sha256, "side": m.side, "mesh": m.mesh, "seed": seed, "entries": entries}
    Path(out_path).write_text(json.dumps(report) + "\n", encoding="utf-8")
    sys.stdout.write(json.dumps({"boxes": len(entries)}) + "\n")
    return 0


def run_curve(argv: list[str]) -> int:
    table, shim, seed, out_path, count = argv[2], argv[3], int(argv[4]), argv[5], int(argv[6])
    lib = Lib(shim, table)
    m = Measure(Path(table))
    rng = random.Random(seed)
    span = 12 * lib.columns * ONE
    angle = (I64 * 4)()
    entries: list[dict[str, object]] = []
    widths: dict[str, int] = {}
    per_cents = [int(v) for v in argv[7:]] or [60, 40, 25, 15, 8, 4, 1]
    tried = 0
    while len(entries) < count:
        tried += 1
        u0 = int(2.0 ** rng.uniform(-10, -2) * (1 << M_BITS))
        lib.lib.t_angle(I64(u0), angle)
        c, s = int(angle[0]), int(angle[1])
        corner = []
        for _ in range(2):
            line = rng.randrange(1, lib.side) * 12 * ONE
            r = rng.random()
            if r < 0.4:  # the line a little inside the near vertex
                v = line - rng.randrange(s + 1)
            elif r < 0.8:  # the line a little inside the far vertex
                v = line - c - rng.randrange(s + 1)
            else:
                v = rng.randrange(span)
            corner.append(min(max(v, 0), span))
        for per_cent in per_cents:
            u1 = min(lib.umax, u0 + u0 * per_cent // 100)
            box = [corner[0], corner[0], corner[1], corner[1], u0, u1]
            if u1 > u0 + 4 and lib.bound(box)[2] > FAIL_BELOW:
                pts = [(corner[0], corner[1], u0 + (u1 - u0) * k // 4) for k in range(5)]
                entries.append(entry(m, "curve", box, pts))
                widths[str(per_cent)] = widths.get(str(per_cent), 0) + 1
                break
    report = {
        "table_sha256": m.sha256,
        "side": m.side,
        "mesh": m.mesh,
        "seed": seed,
        "corners_tried": tried,
        "boxes_by_width_per_cent": widths,
        "entries": entries,
    }
    Path(out_path).write_text(json.dumps(report) + "\n", encoding="utf-8")
    sys.stdout.write(json.dumps({"boxes": len(entries), "tried": tried, "widths": widths}) + "\n")
    return 0


def tilt_difference(u: int, centre: int) -> float:
    """theta(u) - theta(centre) in radians, by one arctangent of an exact quotient."""
    a, b = Fraction(u, 1 << M_BITS), Fraction(centre, 1 << M_BITS)
    return 2.0 * math.atan(float((a - b) / (1 + a * b)))


def run_run(argv: list[str]) -> int:
    corpus, shim, table, out_path = argv[2], argv[3], argv[4], argv[5]
    data = json.loads(Path(corpus).read_text(encoding="utf-8"))
    lib = Lib(shim, table)
    started = time.process_time()
    by_kind: dict[str, dict[str, float]] = {}
    first: list[dict[str, object]] = []

    def note(kind: str, key: str, value: float, *, least: bool) -> None:
        row = by_kind.setdefault(kind, {})
        if key not in row or (value < row[key] if least else value > row[key]):
            row[key] = value

    def count(kind: str, key: str, add: int = 1) -> None:
        row = by_kind.setdefault(kind, {})
        row[key] = row.get(key, 0) + add

    for e in data["entries"]:
        kind, box, pts = e["kind"], e["box"], e["points"]
        count(kind, "boxes")
        least_total = min(p[3] for p in pts)
        out = lib.bound(box)
        for name, value in (("paired", out[1]), ("first_order", out[2])):
            if value <= FAIL_BELOW:
                continue
            count(kind, f"{name}_bounds")
            count(kind, f"{name}_positive", int(value > 0))
            note(kind, f"{name}_least_exact_minus_bound", least_total - value, least=True)
            if value > least_total:
                count(kind, f"{name}_violations")
                if len(first) < 30:
                    row = {"kind": kind, "test": name, "box": box, "bound": value}
                    first.append({**row, "least_exact": least_total})
        ctx = lib.ctx(box)
        if ctx is None:
            count(kind, "refused_by_prepare")
            continue
        f0, g, v = ctx[0], ctx[1:4], ctx[4:7]
        cx, cy, cu = ctx[10], ctx[11], ctx[12]
        count(kind, "area_boxes")
        for p in pts:
            dx, dy = (p[0] - cx) / ONE, (p[1] - cy) / ONE
            dt = tilt_difference(p[2], cu)
            linear = f0 + g[0] * dx + g[1] * dy + g[2] * dt
            allowed = v[0] * abs(dx) + v[1] * abs(dy) + v[2] * abs(dt)
            margin = p[4] - (linear - allowed - lib.slack)
            note(kind, "area_least_exact_minus_bound", margin, least=True)
            if allowed > 4 * lib.slack:
                note(kind, "area_largest_drop_over_allowance", (linear - p[4]) / allowed, least=False)
            if margin < -4:
                count(kind, "area_violations")
                if len(first) < 30:
                    row = {"kind": kind, "test": "area", "box": box, "point": p[:3]}
                    first.append({**row, "exact_minus_bound": margin})
        if kind == "point":
            note(kind, "area_value_above_exact_most", f0 - pts[0][4], least=False)
            note(kind, "area_value_below_exact_most", pts[0][4] - f0, least=False)
    report = {
        "corpus": Path(corpus).name,
        "table_sha256": data["table_sha256"],
        "side": data["side"],
        "mesh": data["mesh"],
        "slack": lib.slack,
        "by_kind": by_kind,
        "violations": sum(
            int(v) for row in by_kind.values() for k, v in row.items() if k.endswith("violations")
        ),
        "first_violations": first,
        "cpu_seconds": round(time.process_time() - started, 1),
    }
    Path(out_path).write_text(json.dumps(report, indent=1) + "\n", encoding="utf-8")
    sys.stdout.write(json.dumps({"violations": report["violations"], "by_kind": by_kind}) + "\n")
    return 0


def run_between(argv: list[str]) -> int:
    corpus, shim, shim_b, table, out_path = argv[2:7]
    data = json.loads(Path(corpus).read_text(encoding="utf-8"))
    one, two = Lib(shim, table), Lib(shim_b, table)
    largest = {"paired": 0, "first_order": 0, "area_value": 0}
    variation = {"largest_fall": 0, "largest_rise": 0}
    counts = {"boxes": 0, "boxes_where_a_bound_differs": 0, "boxes_where_V_differs": 0}
    least_ratio = 1.0
    for e in data["entries"]:
        box = e["box"]
        counts["boxes"] += 1
        a, b = one.bound(box), two.bound(box)
        differs = False
        for name, i in (("paired", 1), ("first_order", 2)):
            if (a[i] <= FAIL_BELOW) != (b[i] <= FAIL_BELOW):
                largest[name] = max(largest[name], 1 << 60)
                differs = True
            elif a[i] > FAIL_BELOW:
                largest[name] = max(largest[name], abs(a[i] - b[i]))
                differs = differs or a[i] != b[i]
        counts["boxes_where_a_bound_differs"] += int(differs)
        ca, cb = one.ctx(box), two.ctx(box)
        if ca is None or cb is None:
            if (ca is None) != (cb is None):
                largest["area_value"] = 1 << 60
            continue
        largest["area_value"] = max(largest["area_value"], abs(ca[0] - cb[0]))
        if ca[4:7] != cb[4:7]:
            counts["boxes_where_V_differs"] += 1
        for va, vb in zip(ca[4:7], cb[4:7], strict=True):
            variation["largest_fall"] = max(variation["largest_fall"], va - vb)
            variation["largest_rise"] = max(variation["largest_rise"], vb - va)
            if va > 0:
                least_ratio = min(least_ratio, vb / va)
    report = {
        "corpus": Path(corpus).name,
        "table_sha256": data["table_sha256"],
        "slack": one.slack,
        **counts,
        "largest_difference_of_a_bound_ticks": largest,
        "variation_V_ticks_per_unit": variation,
        "least_ratio_of_V": least_ratio,
    }
    Path(out_path).write_text(json.dumps(report, indent=1) + "\n", encoding="utf-8")
    sys.stdout.write(json.dumps(report) + "\n")
    return 0


def area_ratio(ctx: list[int], slack: int, p: list[int]) -> tuple[float, float]:
    """(exact area - bound, fall over allowance) at one point; the second is -1 where the
    allowance is not above four times the rounding allowance."""
    f0, g, v = ctx[0], ctx[1:4], ctx[4:7]
    dx, dy = (p[0] - ctx[10]) / ONE, (p[1] - ctx[11]) / ONE
    dt = tilt_difference(p[2], ctx[12])
    linear = f0 + g[0] * dx + g[1] * dy + g[2] * dt
    allowed = v[0] * abs(dx) + v[1] * abs(dy) + v[2] * abs(dt)
    ratio = (linear - p[4]) / allowed if allowed > 4 * slack else -1.0
    return p[4] - (linear - allowed - slack), ratio


def run_deep(argv: list[str]) -> int:
    corpus, shim, table, out_path = argv[2], argv[3], argv[4], argv[5]
    top, seed = int(argv[6]), int(argv[7])
    data = json.loads(Path(corpus).read_text(encoding="utf-8"))
    lib = Lib(shim, table)
    m = Measure(Path(table))
    rng = random.Random(seed)
    started = time.process_time()
    by_ratio: list[tuple[float, int]] = []
    by_margin: list[tuple[int, int]] = []
    for index, e in enumerate(data["entries"]):
        box, pts = e["box"], e["points"]
        if box[0] == box[1] and box[2] == box[3] and box[4] == box[5]:
            continue
        ctx = lib.ctx(box)
        if ctx is None:
            continue
        by_ratio.append((max(area_ratio(ctx, lib.slack, p)[1] for p in pts), index))
        out = lib.bound(box)
        best = max(v for v in out[1:3])
        if best > FAIL_BELOW:
            by_margin.append((min(p[3] for p in pts) - best, index))
    by_ratio.sort(reverse=True)
    by_margin.sort()
    chosen = {i: "ratio" for _, i in by_ratio[:top]}
    for _, i in by_margin[:top]:
        chosen.setdefault(i, "margin")
    report_rows = []
    violations = 0
    largest_ratio = 0.0
    least_area_margin = float("inf")
    least_total_margin: int | None = None
    points = 0
    for index, why in chosen.items():
        e = data["entries"][index]
        box = e["box"]
        ctx = lib.ctx(box)
        assert ctx is not None
        parts_list = [
            [Fraction(a, 2), Fraction(b, 2), Fraction(c, 2)]
            for a in range(3)
            for b in range(3)
            for c in range(3)
        ]
        parts_list += [[Fraction(rng.randrange(1025), 1024) for _ in range(3)] for _ in range(32)]
        rows = []
        for parts in parts_list:
            q = [int(box[2 * k] + parts[k] * (box[2 * k + 1] - box[2 * k])) for k in range(3)]
            q[2] = max(q[2], 1)
            total, area = exact_parts(m, (q[0], q[1], q[2]))
            rows.append([q[0], q[1], q[2], total, area])
        points += len(rows)
        out = lib.bound(box)
        least = min(r[3] for r in rows)
        row_ratio = max(area_ratio(ctx, lib.slack, r)[1] for r in rows)
        row_area = min(area_ratio(ctx, lib.slack, r)[0] for r in rows)
        bad = int(row_area < -4)
        for value in out[1:3]:
            if value > FAIL_BELOW:
                margin = least - value
                if least_total_margin is None or margin < least_total_margin:
                    least_total_margin = margin
                bad += int(value > least)
        violations += bad
        largest_ratio = max(largest_ratio, row_ratio)
        least_area_margin = min(least_area_margin, row_area)
        report_rows.append(
            {
                "kind": e["kind"],
                "chosen_by": why,
                "box": box,
                "fall_over_allowance_at_the_corpus_points": max(
                    area_ratio(ctx, lib.slack, p)[1] for p in e["points"]
                ),
                "fall_over_allowance_at_59_points": row_ratio,
                "area_least_exact_minus_bound": row_area,
                "violations": bad,
            }
        )
    report = {
        "corpus": Path(corpus).name,
        "table_sha256": data["table_sha256"],
        "slack": lib.slack,
        "boxes": len(chosen),
        "points": points,
        "violations": violations,
        "largest_fall_over_allowance": largest_ratio,
        "area_least_exact_minus_bound": least_area_margin,
        "total_least_exact_minus_bound": least_total_margin,
        "cpu_seconds": round(time.process_time() - started, 1),
        "rows": sorted(report_rows, key=lambda r: -float(r["fall_over_allowance_at_59_points"]))[:40],
    }
    Path(out_path).write_text(json.dumps(report, indent=1) + "\n", encoding="utf-8")
    sys.stdout.write(json.dumps({k: v for k, v in report.items() if k != "rows"}) + "\n")
    return 1 if violations else 0


def run_versus(argv: list[str]) -> int:
    corpus, shim, table, shim_old, table_old, out_path = argv[2:8]
    data = json.loads(Path(corpus).read_text(encoding="utf-8"))
    new = Lib(shim, table)
    old = Lib(shim_old, table_old)
    rows = {"boxes": 0, "both_prepared": 0}
    worst: dict[str, float] = {}
    ratios: list[float] = []
    violations = {"new": 0, "old": 0}

    def note(key: str, value: float) -> None:
        if key not in worst or value > worst[key]:
            worst[key] = value

    for e in data["entries"]:
        box, pts = e["box"], e["points"]
        rows["boxes"] += 1
        a, b = new.ctx(box), old.ctx(box)
        if a is None or b is None:
            continue
        rows["both_prepared"] += 1
        note("area_value_difference_ticks", abs(a[0] - b[0]))
        for k in range(3):
            note(f"gradient_{k}_difference_ticks_per_unit", abs(a[1 + k] - b[1 + k]))
            if b[4 + k] > 1000:
                ratios.append(a[4 + k] / b[4 + k])
        least = min(p[3] for p in pts)
        na, nb = new.bound(box), old.bound(box)
        if na[3] > FAIL_BELOW and nb[3] > FAIL_BELOW:
            note("line_part_small_tilt_difference_ticks", abs(na[3] - nb[3]))
        for name, lib_out in (("new", na), ("old", nb)):
            for value in lib_out[1:3]:
                if value > FAIL_BELOW and value > least:
                    violations[name] += 1
        if na[1] > FAIL_BELOW and nb[1] > FAIL_BELOW:
            rows["paired_both"] = rows.get("paired_both", 0) + 1
            rows["paired_new_higher"] = rows.get("paired_new_higher", 0) + int(
                na[1] + new.slack > nb[1] + old.slack
            )
        if na[2] > FAIL_BELOW and nb[2] > FAIL_BELOW:
            rows["first_order_both"] = rows.get("first_order_both", 0) + 1
            rows["first_order_new_higher"] = rows.get("first_order_new_higher", 0) + int(
                na[2] + new.slack > nb[2] + old.slack
            )
    ratios.sort()
    report = {
        "corpus": Path(corpus).name,
        "slack_new": new.slack,
        "slack_old": old.slack,
        **rows,
        "largest_differences": worst,
        "variation_new_over_old": {
            "count": len(ratios),
            "least": ratios[0] if ratios else None,
            "median": ratios[len(ratios) // 2] if ratios else None,
            "largest": ratios[-1] if ratios else None,
            "above_one": sum(1 for r in ratios if r > 1),
        },
        "bounds_above_an_exact_value": violations,
    }
    Path(out_path).write_text(json.dumps(report, indent=1) + "\n", encoding="utf-8")
    sys.stdout.write(json.dumps(report) + "\n")
    return 0


def run_pairmin(argv: list[str]) -> int:
    shim, table, seed, count, out_path = argv[2], argv[3], int(argv[4]), int(argv[5]), argv[6]
    lib = Lib(shim, table)
    rng = random.Random(seed)
    step = ONE // lib.sub
    lib.lib.t_pair.restype = I64
    lib.lib.t_pair_value.restype = I64
    angle = (I64 * 4)()

    def ang(u: int) -> tuple[int, int, int]:
        lib.lib.t_angle(I64(u), angle)
        return int(angle[0]), int(angle[1]), int(angle[2])

    tested = above = failed = 0
    worst = 0
    examples: list[dict[str, object]] = []
    while tested < count:
        # A Pair as lines_small() builds it for a box [Y0, Y1] x [u0, u1].
        y0 = random_start(rng, lib, 0, 1.0)
        y1 = y0 + int(2.0 ** rng.uniform(-20, -1) * step)
        u0 = int(2.0 ** rng.uniform(-16, -3) * (1 << M_BITS))
        u1 = u0 + max(1, int(u0 * 2.0 ** rng.uniform(-12, -3)))
        c0, s0, _ = ang(u0)
        c1, s1, n1 = ang(u1)
        t1 = -((-((u1 << 13) << 60)) // (n1 - 1))
        t1sq = -((-(t1 * t1)) >> 60)
        pair = [y0, y1, u0, u1, t1sq, s0 - 2, c1 - 2, s0 + c0 - 5, c0 + 2, s1 + 2]
        la = rng.randrange(1, lib.side)
        lb = la - 1 if la > 1 and rng.random() < 0.8 else rng.randrange(1, lib.side)
        w0 = y0 - rng.randrange(4 * ONE)
        w1 = w0 + rng.randrange(1, 14 * ONE)
        vec = (I64 * 10)(*pair)
        got = int(lib.lib.t_pair(la, lb, I64(w0), I64(w1), vec))
        if got <= FAIL_BELOW:
            failed += 1
            continue
        tested += 1
        knots = set()
        for k in range(w0 // step, w1 // step + 2):
            for w in (k * step, k * step - 3 * u0):
                if w0 <= w <= w1:
                    knots.add(w)
        knots.update(rng.randrange(w0, w1 + 1) for _ in range(40))
        least = min(int(lib.lib.t_pair_value(la, lb, I64(w), vec)) for w in knots)
        if got > least + 4:  # the integrand rounds each end by less than a tick
            above += 1
            worst = max(worst, got - least)
            if len(examples) < 10:
                row = {"la": la, "lb": lb, "w0": w0, "w1": w1, "pair": pair}
                examples.append({**row, "pairmin": got, "least": least})
    report = {
        "tested": tested,
        "pairmin_gave_no_value": failed,
        "pairmin_above_the_least_of_its_integrand": above,
        "largest_excess_ticks": worst,
        "examples": examples,
    }
    Path(out_path).write_text(json.dumps(report, indent=1) + "\n", encoding="utf-8")
    sys.stdout.write(json.dumps({k: v for k, v in report.items() if k != "examples"}) + "\n")
    return 1 if above else 0


def main(argv: list[str]) -> int:
    mode = argv[1]
    if mode == "corpus":
        return run_corpus(argv)
    if mode == "pinhole":
        return run_pinhole(argv)
    if mode == "curve":
        return run_curve(argv)
    if mode == "run":
        return run_run(argv)
    if mode == "between":
        return run_between(argv)
    if mode == "deep":
        return run_deep(argv)
    if mode == "versus":
        return run_versus(argv)
    if mode == "pairmin":
        return run_pairmin(argv)
    raise ValueError(mode)


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
