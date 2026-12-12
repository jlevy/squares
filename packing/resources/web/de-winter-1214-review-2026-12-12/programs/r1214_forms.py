"""Lane r1214: strict readers for the two data forms of issue 1214.

Standard library only. Both readers build the exact ``Square`` and ``Packing``
objects of ``r1198_exact`` (the clean-room checker of lane r1198, reused byte for
byte), so that its two deciders work on the corners unchanged.

* ``parse_tangent_cert``: lines starting ``#`` before the header, then one line
  ``n S``, then one line ``x y t`` per square, where ``t`` is the tangent of half
  the angle of an edge direction: u = ((1 - t^2)/(1 + t^2), 2t/(1 + t^2)).
* ``parse_centre_basis_yaml``: a rational centre-basis ``Witness/v2`` in the one
  layout the subject's file has (``center: ['x', 'y']`` and ``basis: ['c', 's']``
  on one line each), read line by line with no YAML library.

A ``Form`` keeps, beside the packing, the rows as the file states them, so that a
control can restate a square in the file's own terms.

Written after the two data files were looked at as data, and before any program
of the source's folder ``n210`` was read.
"""

from __future__ import annotations

import gzip
import os
import re
import sys
from fractions import Fraction as Fr

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import r1198_exact as ex  # noqa: E402

TANGENT = "tangent-cert"
BASIS = "centre-basis-yaml"


class Form:
    """A packing and the rows it was read from."""

    __slots__ = ("kind", "packing", "rows")

    def __init__(self, kind: str, packing: ex.Packing, rows: list[tuple[Fr, ...]]) -> None:
        self.kind = kind
        self.packing = packing
        self.rows = rows


def tangent_direction(t: Fr) -> tuple[Fr, Fr]:
    """The unit direction whose half-angle has tangent ``t``."""
    d = 1 + t * t
    return (1 - t * t) / d, 2 * t / d


def square_from_tangent(cx: Fr, cy: Fr, t: Fr) -> ex.Square:
    ux, uy = tangent_direction(t)
    return ex.Square.from_centre_direction(cx, cy, ux, uy)


def square_from_basis(cx: Fr, cy: Fr, ux: Fr, uy: Fr) -> ex.Square:
    return ex.Square.from_centre_direction(cx, cy, ux, uy)


def read_text(path: str) -> str:
    if path.endswith(".gz"):
        with gzip.open(path, "rt", encoding="ascii", newline="") as fh:
            return fh.read()
    with open(path, encoding="ascii", newline="") as fh:
        return fh.read()


# ---------------------------------------------------------------- tangent form


def parse_tangent_cert(text: str) -> Form:
    if not text.endswith("\n"):
        raise ex.ReaderError("the file does not end with a newline")
    lines = text[:-1].split("\n")
    pos = 0
    while pos < len(lines) and lines[pos].startswith("#"):
        pos += 1
    if pos == len(lines):
        raise ex.ReaderError("no header line")
    head = lines[pos].split(" ")
    if len(head) != 2:
        raise ex.ReaderError(f"header with {len(head)} tokens, not 'n S'")
    if not re.fullmatch(r"[0-9]+", head[0]):
        raise ex.ReaderError("the count in the header is not a natural number")
    n = int(head[0])
    side = ex.scalar(head[1])
    rows: list[tuple[Fr, ...]] = []
    squares = []
    for k, line in enumerate(lines[pos + 1 :], 1):
        tok = line.split(" ")
        if len(tok) != 3:
            raise ex.ReaderError(f"row {k}: {len(tok)} tokens, not 'x y t'")
        cx, cy, t = (ex.scalar(v) for v in tok)
        rows.append((cx, cy, t))
        squares.append(square_from_tangent(cx, cy, t))
    return Form(TANGENT, ex.Packing(n, side, squares, TANGENT), rows)


def read_tangent_cert(path: str) -> Form:
    return parse_tangent_cert(read_text(path))


# ---------------------------------------------------------------- centre-basis form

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
    "  representation": "center-basis",
    "    kind": "rational",
    "    origin": "lower-left",
    "    axes": "x-right-y-up",
}
_POINT = r"\['([^' ]+)', '([^' ]+)'\]"
_ID = re.compile(r"  - id: ([0-9]+)")
_CENTER = re.compile(r"    center: " + _POINT)
_BASIS = re.compile(r"    basis: " + _POINT)


def _unquote(text: str) -> str:
    if len(text) >= 2 and text[0] == "'" and text[-1] == "'":
        return text[1:-1]
    return text


def parse_centre_basis_yaml(text: str) -> Form:
    if not text.endswith("\n"):
        raise ex.ReaderError("the file does not end with a newline")
    lines = text[:-1].split("\n")
    head: dict[str, str] = {}
    pos = 0
    while pos < len(lines) and lines[pos] != "  squares:":
        line = lines[pos]
        if not any(p.fullmatch(line) for p in _HEAD_PATTERNS):
            raise ex.ReaderError(f"line {pos + 1}: unexpected header line {line[:60]!r}")
        if ": " in line:
            key, value = line.split(": ", 1)
            if key in head:
                raise ex.ReaderError(f"line {pos + 1}: {key.strip()!r} given twice")
            head[key] = value
        pos += 1
    if pos == len(lines):
        raise ex.ReaderError("no squares block")
    for key, want in _REQUIRED_HEAD.items():
        if head.get(key) != want:
            raise ex.ReaderError(f"header {key.strip()!r} is {head.get(key)!r}, not {want!r}")
    for key in ("  n", "  side", "  square_size"):
        if key not in head:
            raise ex.ReaderError(f"header {key.strip()!r} is missing")
    if not re.fullmatch(r"[0-9]+", head["  n"]):
        raise ex.ReaderError("n is not a natural number")
    n = int(head["  n"])
    side = ex.scalar(_unquote(head["  side"]))
    if ex.scalar(_unquote(head["  square_size"])) != 1:
        raise ex.ReaderError("square_size is not 1")
    pos += 1
    rows: list[tuple[Fr, ...]] = []
    squares = []
    k = 0
    while pos < len(lines):
        k += 1
        m = _ID.fullmatch(lines[pos])
        if not m or int(m.group(1)) != k:
            raise ex.ReaderError(f"line {pos + 1}: expected the id of square {k}")
        if pos + 2 >= len(lines):
            raise ex.ReaderError(f"square {k}: center or basis is missing")
        mc = _CENTER.fullmatch(lines[pos + 1])
        mb = _BASIS.fullmatch(lines[pos + 2])
        if not mc:
            raise ex.ReaderError(f"line {pos + 2}: expected the center of square {k}")
        if not mb:
            raise ex.ReaderError(f"line {pos + 3}: expected the basis of square {k}")
        cx, cy = ex.scalar(mc.group(1)), ex.scalar(mc.group(2))
        ux, uy = ex.scalar(mb.group(1)), ex.scalar(mb.group(2))
        rows.append((cx, cy, ux, uy))
        squares.append(square_from_basis(cx, cy, ux, uy))
        pos += 3
    return Form(BASIS, ex.Packing(n, side, squares, BASIS), rows)


def read_centre_basis_yaml(path: str) -> Form:
    return parse_centre_basis_yaml(read_text(path))


# ---------------------------------------------------------------- helpers


def same_square(a: ex.Square, b: ex.Square) -> bool:
    return frozenset(a.corners) == frozenset(b.corners)


def sci_round(x: Fr, sig: int) -> str:
    """``x`` in scientific notation rounded half away from zero at ``sig`` digits, exactly."""
    if x == 0:
        return "0"
    sign = "-" if x < 0 else ""
    a = abs(x)
    e = len(str(a.numerator)) - len(str(a.denominator))
    while a >= Fr(10) ** (e + 1):
        e += 1
    while a < Fr(10) ** e:
        e -= 1
    mant = (a / Fr(10) ** e * 10 ** (sig - 1) + Fr(1, 2)).__floor__()
    if mant == 10**sig:
        mant //= 10
        e += 1
    s = str(mant)
    return f"{sign}{s[0]}.{s[1:]}e{e:+d}" if sig > 1 else f"{sign}{s}e{e:+d}"
