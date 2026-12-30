"""Differential tests for the review of issue 1512: the bounds of verify.c against exact
values of the 1424 packet's clean-room evaluator (r1424_spot.py, unchanged).

It is r1424_diff.py of the 1424 packet carried to this checker, and what differs is
stated here in full:

1. lengths are in 2^-48 of a cell of the table's own mesh (1/24 of a unit), and a tick
   is 1/(mesh^2 * 2^44); the checker has no sub-mesh;
2. a box never contains u = 1/64 in its interior, because verify.c takes one code path
   on the first interval of u and another after it, and never bounds a box across it;
3. the area test is the statement the notes of the source make (extend/AllTilts.md,
   display 1): area(p) >= F0 + G.d - (hx V0 + hy V1 + ht V2) - SLACK at every point p
   of the box, with the half-widths of the box and not the displacement of p. The
   stronger form with the displacement, which the 1424 packet tested on the older
   checker, is counted beside it and is not a violation;
4. two kinds of box are added: `sharp`, wide boxes at tilts below 1/64 placed on cell
   boundaries, for the routine of that name; `wide`, boxes whose edges cross six grid
   lines or more, which is where the eight-lane path of `crossings` runs.

The exact values are computed once and kept in a corpus file, so that the unchanged
checker, its scalar build and every mutated copy are judged on the same boxes and the
same numbers. A value is kept as the floor of mu(Q) - 1 in ticks.

Modes:
  corpus TABLE SHIM SEED OUT RANDOM POINT ANGLE TREE SHARP WIDE CURVE
  holes TABLE SHIM SEED OUT COUNT A B          (boxes beside the cell (A, B), see hole_box)
  run CORPUS SHIM TABLE OUT
  between CORPUS SHIM SHIM_B TABLE OUT
  pairmin SHIM TABLE SEED COUNT OUT [LOW]     (u0 from 2^LOW, default -16)

Usage: r1512_diff.py SPOT_DIR MODE ...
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
from typing import Protocol, cast

F_BITS = 48
M_BITS = 50
R_BITS = 52
ONE = 1 << F_BITS
FIRST = 1 << (M_BITS - 6)
FAIL_BELOW = -(1 << 60)
I64 = ctypes.c_int64
Point = tuple[int, int, int]
Vertex = tuple[Fraction, Fraction]


class Table(Protocol):
    side: int
    mesh: int
    sha256: str

    def line(self, index: int, piece: int) -> int: ...
    def measure(self, poly: list[Vertex]) -> Fraction: ...


class Spot(Protocol):
    def Measure(self, path: Path) -> Table: ...  # noqa: N802
    def chord(self, poly: list[Vertex], axis: int, at: Fraction) -> list[Fraction]: ...
    def square(
        self, mesh: int, x0: Fraction, y0: Fraction, u: Fraction
    ) -> tuple[list[Vertex], Fraction]: ...


def load_spot(spot_dir: str) -> Spot:
    sys.path.insert(0, spot_dir)
    import r1424_spot  # noqa: PLC0415  # pyright: ignore[reportMissingImports]

    return cast("Spot", r1424_spot)


class Lib:
    def __init__(self, library: str, table: str) -> None:
        self.lib = ctypes.CDLL(library)
        self.lib.t_info.restype = I64
        self.lib.t_load_any.argtypes = [ctypes.c_char_p]
        self.removed = int(self.lib.t_load_any(table.encode()))
        if self.removed < 0:
            raise ValueError("the library refused the table")
        self.cells = int(self.lib.t_info(0))
        self.side = int(self.lib.t_info(1))
        self.columns = int(self.lib.t_info(2))
        self.umax = int(self.lib.t_info(3))
        self.slack = int(self.lib.t_info(4))
        self.lanes = int(self.lib.t_info(5))
        self.mesh = self.cells // self.side

    def bound(self, box: list[int]) -> list[int]:
        out = (I64 * 4)()
        self.lib.t_bound((I64 * 6)(*box), out)
        return [int(v) for v in out]

    def ctx(self, box: list[int]) -> list[int] | None:
        out = (I64 * 13)()
        if not self.lib.t_ctx((I64 * 6)(*box), out):
            return None
        return [int(v) for v in out]

    def tree(self, root: list[int], seed: int, rate: int, cap: int) -> list[list[int]] | None:
        store = (I64 * (8 * cap))()
        count = int(self.lib.t_tree(*root, ctypes.c_uint64(seed), rate, cap, store))
        if count < 0:
            return None
        return [[int(v) for v in store[8 * e : 8 * e + 8]] for e in range(count)]

    def angle(self, u: int) -> tuple[int, int, int]:
        out = (I64 * 4)()
        self.lib.t_angle(I64(u), out)
        return int(out[0]), int(out[1]), int(out[2])


def exact_parts(spot: Spot, m: Table, p: Point) -> tuple[int, int]:
    """Floors of mu(Q) - 1 and of its area part (area integral of density - 1), in ticks.
    x and y in 2^-48 of a cell, u in 2^-50."""
    x, y, u = p
    unit = m.mesh * ONE
    ticks = m.mesh * m.mesh * 2**44
    poly, _ = spot.square(
        m.mesh, Fraction(x, unit), Fraction(y, unit), Fraction(u, 1 << M_BITS)
    )
    total = m.measure(poly)
    on_lines = Fraction(0)
    for axis in (0, 1):
        lo = min(v[axis] for v in poly)
        hi = max(v[axis] for v in poly)
        for index in range(1, m.side):
            at = Fraction(m.mesh * index)
            if at < lo or at > hi:
                continue
            ends = spot.chord(poly, axis, at)
            a, b = min(ends), max(ends)
            for piece in range(a.__floor__(), b.__ceil__()):
                overlap = min(b, Fraction(piece + 1)) - max(a, Fraction(piece))
                if overlap > 0:
                    on_lines += m.line(index, piece) * overlap
    line_part = on_lines / (m.mesh * (1 << 32))
    return ((total - 1) * ticks).__floor__(), ((total - line_part - 1) * ticks).__floor__()


def one_slab(u0: int, u1: int, rng: random.Random) -> tuple[int, int]:
    """Cut an interval of u that contains 1/64 in its interior to one side of it."""
    if u0 < FIRST < u1:
        return (u0, FIRST) if rng.random() < 0.5 else (FIRST, u1)
    return u0, u1


def inner_points(rng: random.Random, box: list[int], corners: int, inner: int) -> list[Point]:
    """The centre, some corners and some inner points of the box; u is kept above 0."""
    parts_list: list[list[Fraction]] = [[Fraction(1, 2)] * 3]
    parts_list.extend([Fraction(rng.choice((0, 1))) for _ in range(3)] for _ in range(corners))
    parts_list.extend(
        [Fraction(rng.randrange(1025), 1024) for _ in range(3)] for _ in range(inner)
    )
    out: list[Point] = []
    for parts in parts_list:
        p = [int(box[2 * e] + parts[e] * (box[2 * e + 1] - box[2 * e])) for e in range(3)]
        out.append((p[0], p[1], max(p[2], 1)))
    return out


def random_start(rng: random.Random, lib: Lib, width: int, size: float) -> int:
    span = lib.mesh * lib.columns
    r = rng.random()
    if r < 0.25:  # on an integer line or a wall, or a hair from it
        hair = rng.choice((-1, 0, 1)) * rng.randrange(1 + int(size * ONE))
        v = rng.randrange(lib.columns + 1) * lib.mesh * ONE + hair
    elif r < 0.45:  # on a boundary of the table's cells, or a hair from it
        v = rng.randrange(span) * ONE + rng.choice((-1, 0, 1)) * rng.randrange(1 + width)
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
    return one_slab(min(u0, u1 - 1), u1, rng)


def random_box(rng: random.Random, lib: Lib) -> list[int]:
    size = 2.0 ** rng.uniform(-30, 0)
    widths = [max(2, int(size * 2.0 ** rng.uniform(-8, 0) * ONE)) for _ in range(2)]
    wu = max(2, int(size * 2.0 ** rng.uniform(-8, 0) * FIRST))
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
    u0, u1 = one_slab(min(u0, u1 - 2), u1, rng)
    return [x, x, y, y, u0, u1]


def sharp_box(rng: random.Random, lib: Lib) -> list[int]:
    """A box of the first interval of u, up to a cell wide, on or beside a cell boundary:
    the edges of its squares run along grid lines, which is the case of `sharp`."""
    span = lib.mesh * lib.columns
    widths = [max(2, int(2.0 ** rng.uniform(-12, 0) * ONE)) for _ in range(2)]
    low = []
    for e in range(2):
        v = rng.randrange(span) * ONE + rng.choice((-1, 0, 0, 1)) * rng.randrange(1 + widths[e])
        low.append(min(max(v, 0), span * ONE - widths[e]))
    u0 = 0 if rng.random() < 0.3 else int(2.0 ** rng.uniform(-30, -6) * (1 << M_BITS))
    u0 = min(u0, FIRST - 2)
    u1 = min(FIRST, u0 + max(2, int(2.0 ** rng.uniform(-14, 0) * FIRST)))
    return [low[0], low[0] + widths[0], low[1], low[1] + widths[1], u0, u1]


def wide_box(rng: random.Random, lib: Lib) -> list[int]:
    """A box of tilt above 14 degrees, so that both families of grid lines have six
    members or more across every edge, of the sizes at which the search accepts."""
    widths = [max(2, int(2.0 ** rng.uniform(-9, 0) * ONE)) for _ in range(2)]
    low = [random_start(rng, lib, widths[e], 1.0) for e in range(2)]
    u0 = rng.randrange(lib.umax // 3, lib.umax - 4)
    u1 = min(lib.umax, u0 + max(2, int(2.0 ** rng.uniform(-9, 0) * FIRST)))
    return [low[0], low[0] + widths[0], low[1], low[1] + widths[1], u0, u1]


def curve_box(rng: random.Random, lib: Lib) -> list[int] | None:
    """One corner and the widest interval of tilts, no wider than a start box of the
    search (1/64 in u), on which the first-order bound still gives a value, placed so
    that an integer line cuts the square next to a vertex."""
    span = lib.mesh * lib.columns * ONE
    u0 = int(2.0 ** rng.uniform(-10, -2) * (1 << M_BITS))
    c, s, _ = lib.angle(u0)
    corner = []
    for _ in range(2):
        line = rng.randrange(1, lib.columns + 1) * lib.mesh * ONE
        r = rng.random()
        if r < 0.4:  # the line a little inside the near vertex
            v = line - rng.randrange(s + 1)
        elif r < 0.8:  # the line a little inside the far vertex
            v = line - c - rng.randrange(s + 1)
        else:
            v = rng.randrange(span)
        corner.append(min(max(v, 0), span))
    for per_cent in (60, 40, 25, 15, 8, 4, 1):
        u1 = min(lib.umax, u0 + min(FIRST, u0 * per_cent // 100))
        if u0 < FIRST < u1:
            u1 = FIRST
        box = [corner[0], corner[0], corner[1], corner[1], u0, u1]
        if u1 > u0 + 4 and lib.bound(box)[2] > FAIL_BELOW:
            return box
    return None


def entry(
    spot: Spot, m: Table, kind: str, box: list[int], pts: list[Point]
) -> dict[str, object]:
    rows = []
    for p in pts:
        total, area = exact_parts(spot, m, p)
        rows.append([p[0], p[1], p[2], total, area])
    return {"kind": kind, "box": box, "points": rows}


def hole_box(rng: random.Random, lib: Lib, a: int, b: int) -> list[int]:
    """A box whose central square has a point of one edge a little outside the cell
    (a, b), beside it or diagonally off it, with position widths up to a cell. For a
    table whose only change of density is that cell (the 1424 planter's `pinhole`), the
    edge of the central square then meets no change, or only the changes of the lines
    it crosses, while squares elsewhere in the box cut into the cell: what they lose
    must be paid by the jumps looked up around the reference crossing."""
    wu = max(2, int(2.0 ** rng.uniform(-12, -1) * FIRST))
    if rng.random() < 0.3:
        u0 = int(2.0 ** rng.uniform(-9, 0) * FIRST)
    else:
        u0 = rng.randrange(FIRST, lib.umax - 4)
    u0, u1 = one_slab(min(u0, lib.umax - 2), min(lib.umax, u0 + wu), rng)
    c, s, _ = lib.angle((u0 + u1) >> 1)
    vertices = [(0, c), (s, 0), (s + c, s), (c, s + c)]
    e = rng.randrange(4)
    part = Fraction(rng.randrange(52, 973), 1024)
    (x0, y0), (x1, y1) = vertices[e], vertices[(e + 1) % 4]
    on_edge = (int(x0 + part * (x1 - x0)), int(y0 + part * (y1 - y0)))
    off = [int(rng.uniform(-0.5, 1.5) * ONE), int(rng.uniform(-0.5, 1.5) * ONE)]
    axis = rng.randrange(2)
    gap = int(2.0 ** rng.uniform(-8, 0.3) * ONE)
    off[axis] = -gap if rng.random() < 0.5 else ONE + gap
    target = (a * ONE + off[0], b * ONE + off[1])
    widths = [max(2, int(2.0 ** rng.uniform(-7, 0) * ONE)) for _ in range(2)]
    low = [max(0, target[k] - on_edge[k] - widths[k] // 2) for k in range(2)]
    return [low[0], low[0] + widths[0], low[1], low[1] + widths[1], u0, u1]


def run_holes(spot: Spot, argv: list[str]) -> int:
    table, shim, seed, out_path = argv[0], argv[1], int(argv[2]), argv[3]
    count, a, b = int(argv[4]), int(argv[5]), int(argv[6])
    lib = Lib(shim, table)
    m = spot.Measure(Path(table))
    rng = random.Random(seed)
    started = time.process_time()
    entries = []
    for _ in range(count):
        box = hole_box(rng, lib, a, b)
        entries.append(entry(spot, m, "hole", box, inner_points(rng, box, 6, 4)))
    report = {
        "table_sha256": m.sha256,
        "side": m.side,
        "mesh": m.mesh,
        "seed": seed,
        "cell": [a, b],
        "slack_of_the_shim": lib.slack,
        "eight_lane_path_in_the_shim": lib.lanes,
        "cpu_seconds": round(time.process_time() - started, 1),
        "entries": entries,
    }
    Path(out_path).write_text(json.dumps(report) + "\n", encoding="utf-8")
    brief = {"boxes": {"hole": count}, "cpu_seconds": report["cpu_seconds"]}
    sys.stdout.write(json.dumps(brief) + "\n")
    return 0


def run_corpus(spot: Spot, argv: list[str]) -> int:
    table, shim, seed, out_path = argv[0], argv[1], int(argv[2]), argv[3]
    counts = [int(v) for v in argv[4:11]]
    lib = Lib(shim, table)
    m = spot.Measure(Path(table))
    rng = random.Random(seed)
    started = time.process_time()
    entries: list[dict[str, object]] = []
    for _ in range(counts[0]):
        box = random_box(rng, lib)
        entries.append(entry(spot, m, "random", box, inner_points(rng, box, 3, 2)))
    for _ in range(counts[1]):
        box = point_box(rng, lib)
        entries.append(entry(spot, m, "point", box, [(box[0], box[2], box[4])]))
    for _ in range(counts[2]):
        box = angle_box(rng, lib)
        mid = (box[4] + box[5]) >> 1
        pts = [(box[0], box[2], u) for u in (box[4], box[5], mid, (box[4] + mid) >> 1)]
        entries.append(entry(spot, m, "angle", box, pts))
    taken = unresolved = 0
    while taken < counts[3]:
        root = [
            rng.randrange(lib.columns),
            rng.randrange(lib.columns),
            rng.randrange(lib.mesh),
            rng.randrange(lib.mesh),
            0 if rng.random() < 0.3 else rng.randrange(27),
        ]
        rows = lib.tree(root, rng.randrange(1 << 40), rng.choice((3, 30, 300)), 12)
        if rows is None:
            unresolved += 1
            continue
        for row in rows:
            box = row[:6]
            kind = "leaf" if row[7] else "parent"
            if kind == "parent" and lib.ctx(box) is None:
                continue
            entries.append(entry(spot, m, kind, box, inner_points(rng, box, 4, 2)))
            taken += 1
    for _ in range(counts[4]):
        box = sharp_box(rng, lib)
        entries.append(entry(spot, m, "sharp", box, inner_points(rng, box, 4, 2)))
    for _ in range(counts[5]):
        box = wide_box(rng, lib)
        entries.append(entry(spot, m, "wide", box, inner_points(rng, box, 4, 2)))
    made = tried = 0
    while made < counts[6]:
        tried += 1
        found = curve_box(rng, lib)
        if found is None:
            continue
        pts = [
            (found[0], found[2], found[4] + (found[5] - found[4]) * k // 4) for k in range(5)
        ]
        entries.append(entry(spot, m, "curve", found, pts))
        made += 1
    report = {
        "table_sha256": m.sha256,
        "side": m.side,
        "mesh": m.mesh,
        "seed": seed,
        "slack_of_the_shim": lib.slack,
        "eight_lane_path_in_the_shim": lib.lanes,
        "roots_with_an_unresolved_box": unresolved,
        "curve_corners_tried": tried,
        "cpu_seconds": round(time.process_time() - started, 1),
        "entries": entries,
    }
    Path(out_path).write_text(json.dumps(report) + "\n", encoding="utf-8")
    kinds: dict[str, int] = {}
    for e in entries:
        kinds[str(e["kind"])] = kinds.get(str(e["kind"]), 0) + 1
    sys.stdout.write(json.dumps({"boxes": kinds, "cpu_seconds": report["cpu_seconds"]}) + "\n")
    return 0


def tilt_difference(u: int, centre: int) -> float:
    """theta(u) - theta(centre) in radians, by one arctangent of an exact quotient."""
    a, b = Fraction(u, 1 << M_BITS), Fraction(centre, 1 << M_BITS)
    return 2.0 * math.atan(float((a - b) / (1 + a * b)))


def ceil_shift(value: int, bits: int) -> int:
    return -((-value) >> bits)


def area_margins(ctx: list[int], slack: int, p: list[int]) -> tuple[float, float, float]:
    """(exact area - the bound of the notes, exact area - the bound with the displacement
    of p in place of the half-widths, fall over allowance or -1)."""
    f0, g, v = ctx[0], ctx[1:4], ctx[4:7]
    hx, hy, ht = ctx[7], ctx[8], ctx[9]
    dx, dy = p[0] - ctx[10], p[1] - ctx[11]
    dt = tilt_difference(p[2], ctx[12])
    linear = f0 + float(Fraction(g[0] * dx + g[1] * dy, ONE)) + g[2] * dt
    box_allowance = (
        ceil_shift(v[0] * hx, F_BITS)
        + ceil_shift(v[1] * hy, F_BITS)
        + ceil_shift(v[2] * ht, R_BITS)
    )
    own = float(Fraction(v[0] * abs(dx) + v[1] * abs(dy), ONE)) + v[2] * abs(dt)
    ratio = (linear - p[4]) / box_allowance if box_allowance > 4 * slack else -1.0
    return p[4] - (linear - box_allowance - slack), p[4] - (linear - own - slack), ratio


def run_run(argv: list[str]) -> int:
    corpus, shim, table, out_path = argv[0], argv[1], argv[2], argv[3]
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
        for name, value in (("returned", out[0]), ("paired", out[1]), ("first_order", out[2])):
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
        count(kind, "area_boxes")
        for p in pts:
            margin, own, ratio = area_margins(ctx, lib.slack, p)
            note(kind, "area_least_exact_minus_bound", margin, least=True)
            if ratio >= 0:
                note(kind, "area_largest_fall_over_allowance", ratio, least=False)
            if own < -16:
                count(kind, "area_below_the_form_with_the_displacement")
            if margin < -16:
                count(kind, "area_violations")
                if len(first) < 30:
                    row = {"kind": kind, "test": "area", "box": box, "point": p[:3]}
                    first.append({**row, "exact_minus_bound": margin})
        if kind == "point":
            note(kind, "area_value_above_exact_most", ctx[0] - pts[0][4], least=False)
            note(kind, "area_value_below_exact_most", pts[0][4] - ctx[0], least=False)
    report = {
        "corpus": Path(corpus).name,
        "table_sha256": data["table_sha256"],
        "side": data["side"],
        "mesh": data["mesh"],
        "slack": lib.slack,
        "eight_lane_path": lib.lanes,
        "by_kind": by_kind,
        "violations": sum(
            int(v)
            for row in by_kind.values()
            for k, v in row.items()
            if k.endswith("violations")
        ),
        "first_violations": first,
        "cpu_seconds": round(time.process_time() - started, 1),
    }
    Path(out_path).write_text(json.dumps(report, indent=1) + "\n", encoding="utf-8")
    brief = {"violations": report["violations"], "lanes": lib.lanes, "by_kind": by_kind}
    sys.stdout.write(json.dumps(brief) + "\n")
    return 0


def run_between(argv: list[str]) -> int:
    corpus, shim, shim_b, table, out_path = argv[0:5]
    data = json.loads(Path(corpus).read_text(encoding="utf-8"))
    one, two = Lib(shim, table), Lib(shim_b, table)
    largest = {"returned": 0, "paired": 0, "first_order": 0, "area_value": 0}
    higher = {"returned": 0, "paired": 0, "first_order": 0}
    variation = {"largest_fall": 0, "largest_rise": 0}
    counts = {"boxes": 0, "boxes_where_a_bound_differs": 0, "boxes_where_V_differs": 0}
    least_ratio = 1.0
    for e in data["entries"]:
        box = e["box"]
        counts["boxes"] += 1
        a, b = one.bound(box), two.bound(box)
        differs = False
        for name, i in (("returned", 0), ("paired", 1), ("first_order", 2)):
            if (a[i] <= FAIL_BELOW) != (b[i] <= FAIL_BELOW):
                largest[name] = max(largest[name], 1 << 60)
                differs = True
            elif a[i] > FAIL_BELOW:
                largest[name] = max(largest[name], abs(a[i] - b[i]))
                higher[name] += int(b[i] > a[i])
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
        "boxes_where_the_second_checker_is_higher": higher,
        "variation_V_ticks_per_unit": variation,
        "least_ratio_of_V": least_ratio,
    }
    Path(out_path).write_text(json.dumps(report, indent=1) + "\n", encoding="utf-8")
    sys.stdout.write(json.dumps(report) + "\n")
    return 0


def run_pairmin(argv: list[str]) -> int:
    shim, table, seed, count, out_path = argv[0], argv[1], int(argv[2]), int(argv[3]), argv[4]
    low = float(argv[5]) if len(argv) > 5 else -16.0
    lib = Lib(shim, table)
    rng = random.Random(seed)
    lib.lib.t_pair.restype = I64
    lib.lib.t_pair_value.restype = I64
    quarter = lib.mesh // 4  # q u in length integers is (q / 4) U, U having two bits more
    tested = above = failed = 0
    worst = within = 0
    examples: list[dict[str, object]] = []
    while tested < count:
        # A Pair as lines_small() builds it for a box [Y0, Y1] x [u0, u1].
        y0 = random_start(rng, lib, 0, 1.0)
        y1 = y0 + int(2.0 ** rng.uniform(-20, -1) * ONE)
        if rng.random() < 0.25:  # zero tilt at the lower end, where the switch is floored
            u0 = rng.choice((0, 0, 1, 2))
            u1 = u0 + max(1, int(2.0 ** rng.uniform(low, -6) * (1 << M_BITS)))
        else:
            u0 = int(2.0 ** rng.uniform(low, -3) * (1 << M_BITS))
            u1 = u0 + max(1, int(u0 * 2.0 ** rng.uniform(-12, 0)))
        c0, s0, _ = lib.angle(u0)
        c1, s1, n1 = lib.angle(u1)
        t1 = -((-((u1 << 13) << 60)) // (n1 - 1))
        t1sq = -((-(t1 * t1)) >> 60)
        pair = [y0, y1, u0, u1, t1sq, s0 - 2, c1 - 2, s0 + c0 - 5, c0 + 2, s1 + 2]
        la = rng.randrange(1, lib.side)
        lb = la - 1 if la > 1 and rng.random() < 0.8 else rng.randrange(1, lib.side)
        w0 = y0 - rng.randrange(8 * ONE)
        w1 = w0 + rng.randrange(1, 28 * ONE)
        vec = (I64 * 10)(*pair)
        got = int(lib.lib.t_pair(la, lb, I64(w0), I64(w1), vec))
        if got <= FAIL_BELOW:
            failed += 1
            continue
        tested += 1
        knots = set()
        for k in range(w0 // ONE, w1 // ONE + 2):
            for w in (k * ONE, k * ONE - quarter * u0):
                if w0 <= w <= w1:
                    knots.add(w)
        knots.update(rng.randrange(w0, w1 + 1) for _ in range(40))
        least = min(int(lib.lib.t_pair_value(la, lb, I64(w), vec)) for w in knots)
        within = max(within, min(got - least, 4))
        if got > least + 4:  # the integrand rounds each end by less than a tick
            above += 1
            worst = max(worst, got - least)
            if len(examples) < 10:
                row = {"la": la, "lb": lb, "w0": w0, "w1": w1, "pair": pair}
                examples.append({**row, "pairmin": got, "least": least})
    report = {
        "tested": tested,
        "least_exponent_of_u0": low,
        "pairmin_gave_no_value": failed,
        "pairmin_above_the_least_of_its_integrand": above,
        "largest_excess_ticks": worst,
        "largest_excess_within_the_tolerance_of_4_ticks": within,
        "examples": examples,
    }
    Path(out_path).write_text(json.dumps(report, indent=1) + "\n", encoding="utf-8")
    sys.stdout.write(json.dumps({k: v for k, v in report.items() if k != "examples"}) + "\n")
    return 1 if above else 0


def main(argv: list[str]) -> int:
    mode, rest = argv[2], argv[3:]
    if mode == "corpus":
        return run_corpus(load_spot(argv[1]), rest)
    if mode == "holes":
        return run_holes(load_spot(argv[1]), rest)
    if mode == "run":
        return run_run(rest)
    if mode == "between":
        return run_between(rest)
    if mode == "pairmin":
        return run_pairmin(rest)
    raise ValueError(mode)


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
