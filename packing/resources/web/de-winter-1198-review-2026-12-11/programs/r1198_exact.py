"""Lane r1198: clean-room exact geometry for packings of unit squares.

Standard library only. Every verdict is taken in ``fractions.Fraction``; floats
appear only in fields whose name ends in ``_approx``.

A square is held as four exact corners in counter-clockwise order, whichever data
form it came from. Two readers build it:

* ``read_exact_json``: ``[center_x, center_y, cos, sin]`` per square;
* ``read_witness_yaml``: four corners per square, in the one YAML layout the
  subject's files have, read line by line with no YAML library.

Two deciders work on the corners alone and share nothing but the corners:

* method A, ``sat_pair``: separating edge normals;
* method B, ``clip_pair``: bounding boxes, then Sutherland-Hodgman clipping and
  the shoelace area.

Written before any program of the source was read.
"""

from __future__ import annotations

import itertools
import json
import re
from fractions import Fraction as Fr

ZERO = Fr(0)
ONE = Fr(1)
HALF = Fr(1, 2)

WALLS = ("left", "right", "bottom", "top")
THRESHOLDS = ("1e-50", "1e-30", "1e-12", "1e-9", "1e-6", "1e-3")


class ReaderError(Exception):
    """A data file that this lane's readers refuse."""


# ---------------------------------------------------------------- scalars

_INT = re.compile(r"-?[0-9]+")
_RAT = re.compile(r"(-?[0-9]+)/([0-9]+)")
_DEC = re.compile(r"-?[0-9]+\.[0-9]+")


def scalar(text: object) -> Fr:
    """The exact rational a text denotes: an integer, ``p/q`` or a plain decimal."""
    if isinstance(text, Fr):
        return text
    if isinstance(text, bool):
        raise ReaderError("a boolean where a rational was expected")
    if isinstance(text, int):
        return Fr(text)
    if not isinstance(text, str):
        raise ReaderError(f"not a rational: {type(text).__name__}")
    if _INT.fullmatch(text):
        return Fr(int(text))
    m = _RAT.fullmatch(text)
    if m:
        q = int(m.group(2))
        if q == 0:
            raise ReaderError("zero denominator")
        return Fr(int(m.group(1)), q)
    if _DEC.fullmatch(text):
        return Fr(text)
    raise ReaderError(f"not a rational: {text[:48]!r}")


def frac_str(x: Fr) -> str:
    return str(x.numerator) if x.denominator == 1 else f"{x.numerator}/{x.denominator}"


def dec_floor(x: Fr, places: int) -> str:
    """``x`` rounded towards minus infinity at ``places`` decimals, exactly."""
    scaled = (x.numerator * 10**places) // x.denominator
    sign = "-" if scaled < 0 else ""
    digits = str(abs(scaled)).rjust(places + 1, "0")
    return f"{sign}{digits[:-places]}.{digits[-places:]}" if places else f"{sign}{digits}"


def dec_ceil(x: Fr, places: int) -> str:
    """``x`` rounded towards plus infinity at ``places`` decimals, exactly."""
    scaled = -((-x.numerator * 10**places) // x.denominator)
    sign = "-" if scaled < 0 else ""
    digits = str(abs(scaled)).rjust(places + 1, "0")
    return f"{sign}{digits[:-places]}.{digits[-places:]}"


def sci(x: Fr, sig: int = 9) -> str:
    """``x`` in scientific notation, truncated towards zero at ``sig`` digits, exactly."""
    if x == 0:
        return "0"
    sign = "-" if x < 0 else ""
    a = abs(x)
    e = len(str(a.numerator)) - len(str(a.denominator))
    while a >= Fr(10) ** (e + 1):
        e += 1
    while a < Fr(10) ** e:
        e -= 1
    mant = (a / Fr(10) ** e * 10 ** (sig - 1)).__floor__()
    s = str(mant)
    return f"{sign}{s[0]}.{s[1:]}e{e:+d}" if sig > 1 else f"{sign}{s}e{e:+d}"


# ---------------------------------------------------------------- squares

_uid = itertools.count(1)


def _dot(ax: Fr, ay: Fr, bx: Fr, by: Fr) -> Fr:
    return ax * bx + ay * by


class Square:
    """Four exact corners, counter-clockwise, with what the deciders need."""

    __slots__ = (
        "axes",
        "axis_n2",
        "bbox",
        "centre",
        "corners",
        "direction_defect",
        "proj",
        "shape",
        "uid",
        "unit",
    )

    def __init__(self, corners: list[tuple[Fr, Fr]], direction_defect: Fr | None = None) -> None:
        if len(corners) != 4:
            raise ReaderError(f"a square with {len(corners)} corners")
        area2 = _shoelace2(corners)
        if area2 == 0:
            raise ReaderError("a square of zero area")
        if area2 < 0:
            corners = [corners[0], corners[3], corners[2], corners[1]]
        self.corners = tuple(corners)
        self.uid = next(_uid)
        self.direction_defect = direction_defect
        p0, p1, p2, p3 = self.corners
        edges = [
            (self.corners[(i + 1) % 4][0] - self.corners[i][0], self.corners[(i + 1) % 4][1] - self.corners[i][1])
            for i in range(4)
        ]
        for i in range(4):
            ex, ey = edges[i]
            fx, fy = edges[(i + 1) % 4]
            if ex * fy - ey * fx <= 0:
                raise ReaderError("four corners that are not a convex quadrilateral")
        parallelogram = p0[0] + p2[0] == p1[0] + p3[0] and p0[1] + p2[1] == p1[1] + p3[1]
        e1, e2 = edges[0], (p3[0] - p0[0], p3[1] - p0[1])
        dot = _dot(e1[0], e1[1], e2[0], e2[1])
        l1 = _dot(e1[0], e1[1], e1[0], e1[1]) - 1
        l2 = _dot(e2[0], e2[1], e2[0], e2[1]) - 1
        self.shape = {"parallelogram": parallelogram, "dot": dot, "len1_defect": l1, "len2_defect": l2}
        self.unit = parallelogram and dot == 0 and l1 == 0 and l2 == 0 and not direction_defect
        # Outward normals of the edges; a parallelogram has two up to sign.
        use = edges[:2] if parallelogram else edges
        self.axes = tuple((ey, -ex) for ex, ey in use)
        self.axis_n2 = tuple(nx * nx + ny * ny for nx, ny in self.axes)
        self.proj = tuple(_interval(self.corners, nx, ny) for nx, ny in self.axes)
        xs = [p[0] for p in self.corners]
        ys = [p[1] for p in self.corners]
        self.bbox = (min(xs), max(xs), min(ys), max(ys))
        self.centre = (sum(xs, ZERO) / 4, sum(ys, ZERO) / 4)

    # -- constructors and exact transformations (each returns a new square)

    @classmethod
    def from_centre_direction(cls, cx: Fr, cy: Fr, ux: Fr, uy: Fr) -> Square:
        if ux == 0 and uy == 0:
            raise ReaderError("a zero direction")
        vx, vy = -uy, ux
        corners = [
            (cx + (ux + vx) / 2, cy + (uy + vy) / 2),
            (cx + (-ux + vx) / 2, cy + (-uy + vy) / 2),
            (cx + (-ux - vx) / 2, cy + (-uy - vy) / 2),
            (cx + (ux - vx) / 2, cy + (uy - vy) / 2),
        ]
        return cls(corners, direction_defect=ux * ux + uy * uy - 1)

    def mapped(self, fn) -> Square:  # noqa: ANN001
        return Square([fn(x, y) for x, y in self.corners])

    def translated(self, dx: Fr, dy: Fr) -> Square:
        return self.mapped(lambda x, y: (x + dx, y + dy))

    def scaled_about_centre(self, f: Fr) -> Square:
        cx, cy = self.centre
        return self.mapped(lambda x, y: (cx + f * (x - cx), cy + f * (y - cy)))

    def mirrored_in_place(self) -> Square:
        cx = self.centre[0]
        return self.mapped(lambda x, y: (2 * cx - x, y))

    def quarter_turned_listing(self) -> Square:
        c = self.corners
        return Square([c[1], c[2], c[3], c[0]])

    def with_corner_moved(self, k: int, dx: Fr, dy: Fr) -> Square:
        c = list(self.corners)
        c[k] = (c[k][0] + dx, c[k][1] + dy)
        return Square(c)

    def is_axis_parallel(self) -> bool:
        (ax, ay) = self.axes[0]
        return ax == 0 or ay == 0


def _shoelace2(poly) -> Fr:  # noqa: ANN001
    total = ZERO
    m = len(poly)
    for i in range(m):
        x1, y1 = poly[i]
        x2, y2 = poly[(i + 1) % m]
        total += x1 * y2 - x2 * y1
    return total


def _interval(corners, nx: Fr, ny: Fr) -> tuple[Fr, Fr]:  # noqa: ANN001
    vals = [nx * x + ny * y for x, y in corners]
    return min(vals), max(vals)


class Packing:
    __slots__ = ("form", "n_declared", "side", "squares")

    def __init__(self, n_declared: int, side: Fr, squares: list[Square], form: str) -> None:
        if side <= 0:
            raise ReaderError("a side that is not positive")
        self.n_declared = n_declared
        self.side = side
        self.squares = squares
        self.form = form

    def replaced(self, index: int, square: Square) -> Packing:
        sq = list(self.squares)
        sq[index] = square
        return Packing(self.n_declared, self.side, sq, self.form)

    def with_side(self, side: Fr) -> Packing:
        return Packing(self.n_declared, side, list(self.squares), self.form)

    def mapped(self, fn, side: Fr | None = None) -> Packing:  # noqa: ANN001
        return Packing(
            self.n_declared, self.side if side is None else side, [s.mapped(fn) for s in self.squares], self.form
        )


# ---------------------------------------------------------------- readers


def _no_duplicates(pairs: list[tuple[str, object]]) -> dict[str, object]:
    out: dict[str, object] = {}
    for k, v in pairs:
        if k in out:
            raise ReaderError(f"duplicate key {k!r}")
        out[k] = v
    return out


def _refuse_constant(text: str) -> object:
    raise ReaderError(f"non-finite number {text}")


JSON_KEYS = {"n", "side", "square_size", "format", "squares"}


def parse_exact_json(text: str) -> Packing:
    try:
        doc = json.loads(text, parse_float=Fr, parse_constant=_refuse_constant, object_pairs_hook=_no_duplicates)
    except ValueError as exc:
        raise ReaderError(f"not JSON: {exc}") from exc
    if not isinstance(doc, dict):
        raise ReaderError("top level is not an object")
    extra = set(doc) - JSON_KEYS
    missing = {"n", "side", "square_size", "squares"} - set(doc)
    if extra or missing:
        raise ReaderError(f"unexpected keys {sorted(extra)} or missing keys {sorted(missing)}")
    n = doc["n"]
    if isinstance(n, bool) or not isinstance(n, int):
        raise ReaderError("n is not an integer")
    if scalar(doc["square_size"]) != 1:
        raise ReaderError("square_size is not 1")
    rows = doc["squares"]
    if not isinstance(rows, list):
        raise ReaderError("squares is not a list")
    squares = []
    for k, row in enumerate(rows, 1):
        if not isinstance(row, list) or len(row) != 4:
            raise ReaderError(f"square {k}: not four scalars")
        cx, cy, ux, uy = (scalar(v) for v in row)
        squares.append(Square.from_centre_direction(cx, cy, ux, uy))
    return Packing(n, scalar(doc["side"]), squares, "centre-direction")


def read_exact_json(path: str) -> Packing:
    with open(path, encoding="ascii") as fh:
        return parse_exact_json(fh.read())


_HEAD_PATTERNS = [
    re.compile(r"softschema:"),
    re.compile(r"witness:"),
    re.compile(r"  (contract|schema|envelope|status): \S.*"),
    re.compile(r"  (id|n|side|square_size|representation): \S.*"),
    re.compile(r"  (scalar|coordinates|claim):"),
    re.compile(r"    (kind|origin|axes|angle_unit|coordinate_provenance|method|limitations): \S.*"),
]
_REQUIRED_HEAD = {
    "  contract": "packing.squares:Witness/v2",
    "  representation": "corners",
    "    kind": "rational",
    "    origin": "lower-left",
    "    axes": "x-right-y-up",
}


def _unquote(text: str) -> str:
    if len(text) >= 2 and text[0] == "'" and text[-1] == "'":
        return text[1:-1]
    return text


def parse_witness_yaml(text: str) -> Packing:
    lines = text.split("\n")
    if lines and lines[-1] == "":
        lines.pop()
    head: dict[str, str] = {}
    pos = 0
    while pos < len(lines) and lines[pos] != "  squares:":
        line = lines[pos]
        if not any(p.fullmatch(line) for p in _HEAD_PATTERNS):
            raise ReaderError(f"line {pos + 1}: unexpected header line {line[:60]!r}")
        if ": " in line:
            key, value = line.split(": ", 1)
            if key in head:
                raise ReaderError(f"line {pos + 1}: {key.strip()!r} given twice")
            head[key] = value
        pos += 1
    if pos == len(lines):
        raise ReaderError("no squares block")
    for key, want in _REQUIRED_HEAD.items():
        if head.get(key) != want:
            raise ReaderError(f"header {key.strip()!r} is {head.get(key)!r}, not {want!r}")
    for key in ("  n", "  side", "  square_size"):
        if key not in head:
            raise ReaderError(f"header {key.strip()!r} is missing")
    if not _INT.fullmatch(head["  n"]):
        raise ReaderError("n is not an integer")
    n = int(head["  n"])
    side = scalar(_unquote(head["  side"]))
    if scalar(_unquote(head["  square_size"])) != 1:
        raise ReaderError("square_size is not 1")
    pos += 1
    squares = []
    k = 0
    first = re.compile(r"    - - (\S+)")
    second = re.compile(r"      - (\S+)")
    while pos < len(lines):
        k += 1
        if lines[pos] != f"  - id: square-{k}":
            raise ReaderError(f"line {pos + 1}: expected the id of square {k}")
        if pos + 1 >= len(lines) or lines[pos + 1] != "    corners:":
            raise ReaderError(f"line {pos + 2}: expected 'corners:'")
        pos += 2
        corners = []
        while pos + 1 < len(lines) and (m1 := first.fullmatch(lines[pos])):
            m2 = second.fullmatch(lines[pos + 1])
            if not m2:
                raise ReaderError(f"line {pos + 2}: expected a second coordinate")
            corners.append((scalar(_unquote(m1.group(1))), scalar(_unquote(m2.group(1)))))
            pos += 2
        if len(corners) != 4:
            raise ReaderError(f"square {k}: {len(corners)} corners")
        squares.append(Square(corners))
    return Packing(n, side, squares, "corners")


def read_witness_yaml(path: str) -> Packing:
    with open(path, encoding="ascii") as fh:
        return parse_witness_yaml(fh.read())


# ---------------------------------------------------------------- method A


def sat_pair(a: Square, b: Square) -> dict:
    """Separating edge normals. ``status`` is strict, touching or overlap.

    ``key`` orders axes by signed distance: the gap itself when every normal has
    unit length, otherwise sign(g) g^2 / |n|^2. ``lam`` is the least factor by
    which the two centres can be contracted about the origin with the pair still
    interior-disjoint (None when some axis has the centres at the same height).
    """
    unit_axes = all(v == 1 for v in a.axis_n2) and all(v == 1 for v in b.axis_n2)
    best_key: Fr | None = None
    best_gap = ZERO
    best_axis = (0, 0)
    lam: Fr | None = None
    for who, (s, t) in enumerate(((a, b), (b, a))):
        for k, (nx, ny) in enumerate(s.axes):
            lo, hi = s.proj[k]
            vals = [nx * x + ny * y for x, y in t.corners]
            tlo, thi = min(vals), max(vals)
            g = max(tlo - hi, lo - thi)
            if unit_axes:
                key = g
            else:
                key = g * g / s.axis_n2[k]
                if g < 0:
                    key = -key
            if best_key is None or key > best_key:
                best_key, best_gap, best_axis = key, g, (who, k)
            dcen = abs((tlo + thi) - (lo + hi)) / 2
            if dcen > 0:
                la = ((hi - lo) + (thi - tlo)) / 2 / dcen
                if lam is None or la < lam:
                    lam = la
    assert best_key is not None
    status = "strict" if best_key > 0 else ("touching" if best_key == 0 else "overlap")
    return {
        "status": status,
        "key": best_key,
        "gap": best_gap,
        "axis": best_axis,
        "margin": best_gap if unit_axes else None,
        "lam": lam,
    }


# ---------------------------------------------------------------- method B


def clip_pair(a: Square, b: Square) -> dict:
    """Bounding boxes, then ``b`` clipped to ``a``; ``area2`` is twice the area."""
    axlo, axhi, aylo, ayhi = a.bbox
    bxlo, bxhi, bylo, byhi = b.bbox
    if axhi <= bxlo or bxhi <= axlo or ayhi <= bylo or byhi <= aylo:
        return {"route": "bbox", "area2": ZERO}
    poly = list(b.corners)
    for i in range(4):
        if not poly:
            break
        px, py = a.corners[i]
        qx, qy = a.corners[(i + 1) % 4]
        ex, ey = qx - px, qy - py
        vals = [ex * (y - py) - ey * (x - px) for x, y in poly]
        out = []
        m = len(poly)
        for j in range(m):
            p, q = poly[j], poly[(j + 1) % m]
            sp, sq = vals[j], vals[(j + 1) % m]
            if sp >= 0:
                out.append(p)
                if sq < 0:
                    t = sp / (sp - sq)
                    out.append((p[0] + t * (q[0] - p[0]), p[1] + t * (q[1] - p[1])))
            elif sq > 0:
                t = sp / (sp - sq)
                out.append((p[0] + t * (q[0] - p[0]), p[1] + t * (q[1] - p[1])))
        poly = out
    area2 = _shoelace2(poly) if len(poly) >= 3 else ZERO
    if area2 < 0:
        raise AssertionError("clipping produced a negative area")
    return {"route": "clip", "area2": area2}


# ---------------------------------------------------------------- the decision


def wall_slacks(s: Square, side: Fr) -> tuple[Fr, Fr, Fr, Fr]:
    xlo, xhi, ylo, yhi = s.bbox
    return (xlo, side - xhi, ylo, side - yhi)


def wall_lambda(s: Square, side: Fr) -> Fr | None:
    """Least contraction factor about the origin that keeps the square in the box."""
    xlo, xhi, ylo, yhi = s.bbox
    cx, cy = s.centre
    hx, hy = (xhi - xlo) / 2, (yhi - ylo) / 2
    out: Fr | None = None
    for h, c in ((hx, cx), (hx, side - cx), (hy, cy), (hy, side - cy)):
        if c <= 0:
            return None
        la = h / c
        if out is None or la > out:
            out = la
    return out


def decide(p: Packing, expected_n: int, cache: dict | None = None, detail: bool = True) -> dict:
    """Decide one packing by both methods. ``cache`` maps a pair of square uids to
    the two methods' results, so that a variant differing in one square recomputes
    only the pairs that contain it."""
    if cache is None:
        cache = {}
    sq = p.squares
    n = len(sq)
    failures: list[str] = []
    if not (p.n_declared == n == expected_n):
        failures.append("count")

    # shape
    not_unit = []
    for i, s in enumerate(sq, 1):
        if not s.unit:
            sh = s.shape
            is_square = sh["parallelogram"] and sh["dot"] == 0 and sh["len1_defect"] == sh["len2_defect"]
            not_unit.append(
                {
                    "square": i,
                    "parallelogram": sh["parallelogram"],
                    "perpendicular": sh["dot"] == 0,
                    "len1_defect": sci(sh["len1_defect"]),
                    "len2_defect": sci(sh["len2_defect"]),
                    "direction_defect": None if s.direction_defect is None else sci(s.direction_defect),
                    "is_a_square": is_square,
                    "larger_than_unit": is_square and sh["len1_defect"] > 0,
                }
            )
    if not_unit:
        failures.append("shape")

    # walls
    wall_neg, wall_zero = [], []
    least_wall: tuple[Fr, int, str] | None = None
    lam_star: Fr | None = ZERO
    lam_bind: object = None
    for i, s in enumerate(sq, 1):
        for name, v in zip(WALLS, wall_slacks(s, p.side), strict=True):
            if v < 0:
                wall_neg.append((i, name, v))
            elif v == 0:
                wall_zero.append((i, name))
            elif least_wall is None or v < least_wall[0]:
                least_wall = (v, i, name)
        la = wall_lambda(s, p.side)
        if la is None:
            lam_star = None
        elif lam_star is not None and la > lam_star:
            lam_star, lam_bind = la, {"wall_of_square": i}
    if wall_neg:
        failures.append("wall")

    # pairs
    counts_a = {"strict": 0, "touching": 0, "overlap": 0}
    counts_b = {"bbox": 0, "clip_zero": 0, "clip_positive": 0}
    touching, overlaps_a, overlaps_b, disagree = [], [], [], []
    below = dict.fromkeys(THRESHOLDS, 0)
    thr = [(t, Fr(t)) for t in THRESHOLDS]
    least_pos: tuple[Fr, int, int] | None = None
    margins_exact = True
    near: list[tuple[int, int, Fr]] = []
    for i in range(n):
        a = sq[i]
        for j in range(i + 1, n):
            b = sq[j]
            ck = (a.uid, b.uid)
            hit = cache.get(ck)
            if hit is None:
                hit = (sat_pair(a, b), clip_pair(a, b))
                cache[ck] = hit
            ra, rb = hit
            counts_a[ra["status"]] += 1
            if rb["route"] == "bbox":
                counts_b["bbox"] += 1
            elif rb["area2"] == 0:
                counts_b["clip_zero"] += 1
            else:
                counts_b["clip_positive"] += 1
                overlaps_b.append((i + 1, j + 1, rb["area2"]))
            if (ra["status"] == "overlap") != (rb["area2"] > 0):
                disagree.append((i + 1, j + 1))
            if ra["status"] == "overlap":
                overlaps_a.append((i + 1, j + 1, ra["margin"], ra["key"]))
            elif ra["status"] == "touching":
                touching.append((i + 1, j + 1))
            m = ra["margin"]
            if m is None:
                margins_exact = False
            elif m > 0:
                if least_pos is None or m < least_pos[0]:
                    least_pos = (m, i + 1, j + 1)
                for t, tv in thr:
                    if m < tv:
                        below[t] += 1
                if m < thr[3][1]:
                    near.append((i + 1, j + 1, m))
            la = ra["lam"]
            if la is not None and lam_star is not None and la > lam_star:
                lam_star, lam_bind = la, {"pair": [i + 1, j + 1]}
    if overlaps_a or overlaps_b:
        failures.append("overlap")
    if disagree:
        failures.append("method-disagreement")

    extent = max(max(s.bbox[1], s.bbox[3]) for s in sq) if sq else ZERO
    lowest = min(min(s.bbox[0], s.bbox[2]) for s in sq) if sq else ZERO
    out: dict = {
        "verdict": "VALID" if not failures else "REFUSED",
        "failures": failures,
        "form": p.form,
        "n_declared": p.n_declared,
        "n_squares": n,
        "expected_n": expected_n,
        "pairs_total": n * (n - 1) // 2,
        "not_unit_count": len(not_unit),
        "not_unit": not_unit[:20],
        "all_squares_at_least_unit": all(r["larger_than_unit"] for r in not_unit) if not_unit else True,
        "walls": {
            "negative": len(wall_neg),
            "zero": len(wall_zero),
            "positive": 4 * n - len(wall_neg) - len(wall_zero),
            "negative_first": [[i, w, sci(v)] for i, w, v in wall_neg[:20]],
            "least_positive": None if least_wall is None else [sci(least_wall[0]), least_wall[1], least_wall[2]],
        },
        "method_a": dict(counts_a),
        "method_b": dict(counts_b),
        "method_disagreements": disagree[:20],
        "overlaps_a_first": [[i, j, None if m is None else sci(m), sci(k)] for i, j, m, k in overlaps_a[:20]],
        "overlaps_b_first": [[i, j, sci(a2)] for i, j, a2 in overlaps_b[:20]],
        "least_positive_margin": None if least_pos is None else [sci(least_pos[0]), least_pos[1], least_pos[2]],
        "margins_exact": margins_exact,
        "positive_margin_below": below,
        "extent": frac_str(extent),
        "side_minus_extent": sci(p.side - extent),
        "lowest_corner_coordinate": sci(lowest),
        "lambda_star": None if lam_star is None else frac_str(lam_star),
        "one_minus_lambda_star": None if lam_star is None else sci(1 - lam_star),
        "lambda_binding": lam_bind,
        "contracted_side": None if lam_star is None else frac_str(lam_star * p.side),
    }
    if detail:
        out["wall_contacts"] = [[i, w] for i, w in wall_zero]
        out["touching_pairs"] = [[i, j] for i, j in touching]
        out["near_pairs_below_1e-9"] = [[i, j, sci(m)] for i, j, m in near]
    out["_private"] = {
        "least_pos": least_pos,
        "touching": touching,
        "near": near,
        "extent": extent,
        "lam_star": lam_star,
        "least_wall": least_wall,
    }
    return out


def public(result: dict) -> dict:
    return {k: v for k, v in result.items() if k != "_private"}


# ---------------------------------------------------------------- comparing two forms


def compare_forms(p: Packing, q: Packing) -> dict:
    """Whether two packings are the same squares, exactly."""
    same_side = p.side == q.side
    by_index = 0
    differ_first = []
    if len(p.squares) == len(q.squares):
        for i, (a, b) in enumerate(zip(p.squares, q.squares, strict=True), 1):
            if frozenset(a.corners) == frozenset(b.corners):
                by_index += 1
            elif len(differ_first) < 10:
                worst = min(
                    max(
                        max(abs(a.corners[k][0] - b.corners[(k + r) % 4][0]), abs(a.corners[k][1] - b.corners[(k + r) % 4][1]))
                        for k in range(4)
                    )
                    for r in range(4)
                )
                differ_first.append([i, sci(worst)])
    set_p = sorted(sorted((frac_str(x), frac_str(y)) for x, y in s.corners) for s in p.squares)
    set_q = sorted(sorted((frac_str(x), frac_str(y)) for x, y in s.corners) for s in q.squares)
    return {
        "same_side": same_side,
        "side_difference": sci(p.side - q.side),
        "n": [len(p.squares), len(q.squares)],
        "squares_equal_by_index": by_index,
        "squares_differing_by_index": len(p.squares) - by_index if len(p.squares) == len(q.squares) else None,
        "first_differences": differ_first,
        "same_multiset_of_squares": set_p == set_q,
        "same_packing_exactly": same_side and set_p == set_q,
        "same_order": same_side and len(p.squares) == len(q.squares) and by_index == len(p.squares),
    }
