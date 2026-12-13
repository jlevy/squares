"""Lane r1224: strict reader, exact premises and eight-fold expansion of a rectangle field.

A field file is JSON (optionally gzip) with exactly the keys n, L, points, rectangles and
total_mass. Each rectangle entry has exactly the keys rectangle ([x0, y0, x1, y1]) and
mass, every number an exact rational written "p" or "p/q". The measure it defines puts
mass m/8 uniformly on each of the eight images of the row's rectangle under the
symmetries of the board [0, L]^2, keeping multiplicity.

Written by lane r1224 from the field files' structure and the packages' prose (PROOF.md
section 1, METHOD.md), before any program of either package, and before r1185_common.py,
was read. Standard library only; run with python3 -I.
"""

from __future__ import annotations

import gzip
import hashlib
import json
import re
from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path

FIELD_KEYS = frozenset({"n", "L", "points", "rectangles", "total_mass"})
ROW_KEYS = frozenset({"rectangle", "mass"})
_NUM = re.compile(r"(-?)(0|[1-9][0-9]*)(?:/([1-9][0-9]*))?")


class FieldError(ValueError):
    """The file is not a field in the strict format."""


def q(text: object, what: str) -> Fraction:
    """An exact rational from its string form, refusing anything else."""
    if not isinstance(text, str):
        raise FieldError(f"{what}: not a string")
    m = _NUM.fullmatch(text)
    if m is None:
        raise FieldError(f"{what}: malformed number {text[:40]!r}")
    sign, num, den = m.groups()
    value = Fraction(int(num), int(den) if den else 1)
    return -value if sign else value


def _no_duplicates(pairs: list[tuple[str, object]]) -> dict[str, object]:
    out: dict[str, object] = {}
    for key, value in pairs:
        if key in out:
            raise FieldError(f"duplicate key {key!r}")
        out[key] = value
    return out


@dataclass(frozen=True)
class Field:
    n: int
    side: Fraction
    total: Fraction
    rows: tuple[tuple[Fraction, Fraction, Fraction, Fraction, Fraction], ...]
    sha256: str
    raw_sha256: str


def read_bytes(path: str | Path) -> tuple[bytes, bytes]:
    data = Path(path).read_bytes()
    raw = gzip.decompress(data) if data[:2] == b"\x1f\x8b" else data
    return data, raw


def parse_field(raw: bytes, file_sha: str = "", raw_sha: str = "") -> Field:
    try:
        doc = json.loads(raw.decode("utf-8"), object_pairs_hook=_no_duplicates)
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise FieldError(f"not JSON: {exc}") from exc
    if not isinstance(doc, dict) or set(doc) != FIELD_KEYS:
        got = sorted(doc) if isinstance(doc, dict) else type(doc).__name__
        raise FieldError(f"keys {got} != {sorted(FIELD_KEYS)}")
    n = doc["n"]
    if not isinstance(n, int) or isinstance(n, bool) or n <= 0:
        raise FieldError("n: not a positive integer")
    side = q(doc["L"], "L")
    if side <= 0:
        raise FieldError("L: not positive")
    if doc["points"] != []:
        raise FieldError("points: not empty")
    total = q(doc["total_mass"], "total_mass")
    rects = doc["rectangles"]
    if not isinstance(rects, list) or not rects:
        raise FieldError("rectangles: not a non-empty list")
    rows = []
    for i, entry in enumerate(rects):
        if not isinstance(entry, dict) or set(entry) != ROW_KEYS:
            raise FieldError(f"row {i}: keys")
        r = entry["rectangle"]
        if not isinstance(r, list) or len(r) != 4:
            raise FieldError(f"row {i}: rectangle is not four numbers")
        x0, y0, x1, y1 = (q(v, f"row {i} coordinate") for v in r)
        m = q(entry["mass"], f"row {i} mass")
        rows.append((x0, y0, x1, y1, m))
    return Field(n, side, total, tuple(rows), file_sha, raw_sha)


def read_field(path: str | Path) -> Field:
    data, raw = read_bytes(path)
    return parse_field(raw, hashlib.sha256(data).hexdigest(), hashlib.sha256(raw).hexdigest())


def premises(field: Field, claimed_n: int | None = None, claimed_side: Fraction | None = None) -> dict[str, object]:
    """The premises a lower-bound certificate needs, each decided exactly."""
    side = field.side
    bad_inside = bad_mass = bad_area = 0
    total = Fraction(0)
    for x0, y0, x1, y1, m in field.rows:
        if not (0 <= x0 and x1 <= side and 0 <= y0 and y1 <= side):
            bad_inside += 1
        if not (x0 < x1 and y0 < y1):
            bad_area += 1
        if not m > 0:
            bad_mass += 1
        total += m
    out: dict[str, object] = {
        "n": field.n,
        "side": str(side),
        "rows": len(field.rows),
        "rows_outside_board": bad_inside,
        "rows_without_positive_area": bad_area,
        "rows_without_positive_mass": bad_mass,
        "sum_of_row_masses": str(total),
        "declared_total": str(field.total),
        "sum_equals_declared": total == field.total,
        "n_minus_total": str(field.n - total),
        "total_below_n": total < field.n,
    }
    if claimed_n is not None:
        out["n_as_claimed"] = field.n == claimed_n
    if claimed_side is not None:
        out["side_as_claimed"] = side == claimed_side
    keys = ["rows_outside_board", "rows_without_positive_area", "rows_without_positive_mass"]
    ok = all(out[k] == 0 for k in keys) and out["sum_equals_declared"] and out["total_below_n"]
    ok = ok and out.get("n_as_claimed", True) and out.get("side_as_claimed", True)
    out["ok"] = bool(ok)
    return out


Rect = tuple[Fraction, Fraction, Fraction, Fraction]


def symmetries(side: Fraction):
    """The eight maps of the board, as functions on points."""
    s = side
    return [
        lambda x, y: (x, y),
        lambda x, y: (s - x, y),
        lambda x, y: (x, s - y),
        lambda x, y: (s - x, s - y),
        lambda x, y: (y, x),
        lambda x, y: (s - y, x),
        lambda x, y: (y, s - x),
        lambda x, y: (s - y, s - x),
    ]


def image(g, r: Rect) -> Rect:
    ax, ay = g(r[0], r[1])
    bx, by = g(r[2], r[3])
    return (min(ax, bx), min(ay, by), max(ax, bx), max(ay, by))


def expand(field: Field) -> dict[Rect, Fraction]:
    """The measure as a map from rectangle to density, images merged by summing densities."""
    out: dict[Rect, Fraction] = {}
    maps = symmetries(field.side)
    for x0, y0, x1, y1, m in field.rows:
        area = (x1 - x0) * (y1 - y0)
        dens = m / (8 * area)
        for g in maps:
            key = image(g, (x0, y0, x1, y1))
            out[key] = out.get(key, Fraction(0)) + dens
    return out


def measure_premises(field: Field, measure: dict[Rect, Fraction]) -> dict[str, object]:
    side = field.side
    total = Fraction(0)
    inside = positive = True
    for (x0, y0, x1, y1), d in measure.items():
        total += d * (x1 - x0) * (y1 - y0)
        inside = inside and 0 <= x0 < x1 <= side and 0 <= y0 < y1 <= side
        positive = positive and d > 0
    symmetric = True
    for g in symmetries(side)[1:]:
        for key, d in measure.items():
            if measure.get(image(g, key)) != d:
                symmetric = False
                break
        if not symmetric:
            break
    out = {
        "distinct_rectangles": len(measure),
        "inside_board": inside,
        "densities_positive": positive,
        "total": str(total),
        "total_equals_declared": total == field.total,
        "symmetric_under_eight_maps": symmetric,
    }
    out["ok"] = bool(inside and positive and symmetric and total == field.total)
    return out


def to_float_rows(measure: dict[Rect, Fraction]) -> list[tuple[float, float, float, float, float]]:
    return [(float(a), float(b), float(c), float(d), float(v)) for (a, b, c, d), v in measure.items()]


def write_float_file(measure: dict[Rect, Fraction], side: Fraction, path: str | Path) -> None:
    """Rectangles for the float search helper: a header, then x0 y0 x1 y1 density per line."""
    rows = to_float_rows(measure)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(f"{float(side)!r} {len(rows)}\n")
        for r in rows:
            fh.write(" ".join(repr(v) for v in r) + "\n")
