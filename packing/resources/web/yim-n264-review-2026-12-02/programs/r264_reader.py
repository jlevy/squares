"""The reading of a certificate in the layout the plan states (lane r264).

A comment line begins with '#'. The first other line is the header ``n S``. Exactly
``n`` rows ``x y t`` follow: a rational centre and the rational tangent of the square's
half-angle. Every scalar is an exact rational written ``p``, ``p/q`` or as a finite
decimal. Nothing here decides geometry.

Standard library only; imports nothing of this repository or of the source.
"""

from __future__ import annotations

import hashlib
import re
import sys
from dataclasses import dataclass, field
from fractions import Fraction
from math import gcd

# Scalars of a few hundred digits are expected; the interpreter's default limit on
# integer strings is 4,300 digits. Raised so that a long scalar is read, not refused
# for its length; the reader records the longest it met.
sys.set_int_max_str_digits(200_000)

_FRACTION = re.compile(r"(-?)([0-9]+)(?:/([0-9]+))?\Z")
_DECIMAL = re.compile(r"(-?)([0-9]+)\.([0-9]+)\Z")


class ReadError(Exception):
    """The file is not a certificate under the plan's reading."""


@dataclass
class Certificate:
    """A certificate as read: the count, the side and the rows, with what was noticed."""

    n: int
    side: Fraction
    rows: list[tuple[Fraction, Fraction, Fraction]]
    comments: list[str] = field(default_factory=list)
    blank_lines: int = 0
    carriage_returns: int = 0
    final_newline: bool = True
    forms: dict[str, int] = field(default_factory=dict)
    not_lowest_terms: int = 0
    negative_zero: int = 0
    longest_scalar: int = 0
    sha256: str = ""
    length: int = 0


def scalar(token: str, notes: dict[str, int]) -> Fraction:
    """Read one scalar exactly, counting its form in ``notes``."""
    notes["longest"] = max(notes.get("longest", 0), len(token))
    match = _FRACTION.match(token)
    if match:
        sign, digits, den_digits = match.groups()
        numerator = int(digits)
        if den_digits is None:
            notes["integer"] = notes.get("integer", 0) + 1
            denominator = 1
        else:
            notes["fraction"] = notes.get("fraction", 0) + 1
            denominator = int(den_digits)
            if denominator == 0:
                raise ReadError(f"zero denominator in {token[:40]!r}")
            if gcd(numerator, denominator) != 1:
                notes["not_lowest_terms"] = notes.get("not_lowest_terms", 0) + 1
        if sign and numerator == 0:
            notes["negative_zero"] = notes.get("negative_zero", 0) + 1
        value = Fraction(numerator, denominator)
        return -value if sign else value
    match = _DECIMAL.match(token)
    if match:
        sign, whole, part = match.groups()
        notes["decimal"] = notes.get("decimal", 0) + 1
        value = Fraction(int(whole + part), 10 ** len(part))
        if sign and value == 0:
            notes["negative_zero"] = notes.get("negative_zero", 0) + 1
        return -value if sign else value
    raise ReadError(f"not a scalar: {token[:40]!r}")


def read_bytes(data: bytes) -> Certificate:
    """Read a certificate from its bytes, or raise ReadError."""
    try:
        text = data.decode("ascii")
    except UnicodeDecodeError as error:
        raise ReadError(f"not ASCII: {error}") from None
    final_newline = text.endswith("\n")
    lines = text.split("\n")
    if final_newline:
        lines.pop()
    carriage_returns = 0
    comments: list[str] = []
    blank_lines = 0
    content: list[tuple[int, list[str]]] = []
    for number, raw in enumerate(lines, start=1):
        line = raw
        if line.endswith("\r"):
            line = line[:-1]
            carriage_returns += 1
        for character in line:
            if character != "\t" and not " " <= character <= "~":
                raise ReadError(f"line {number}: control character {character!r}")
        stripped = line.strip(" \t")
        if stripped == "":
            blank_lines += 1
            continue
        if stripped.startswith("#"):
            comments.append(line)
            continue
        content.append((number, stripped.split()))
    if not content:
        raise ReadError("no header")
    notes: dict[str, int] = {}
    number, header = content[0]
    if len(header) != 2:
        raise ReadError(f"line {number}: the header has {len(header)} tokens, not 2")
    if not re.fullmatch(r"[0-9]+", header[0]):
        raise ReadError(f"line {number}: the count is not unsigned digits")
    n = int(header[0])
    side = scalar(header[1], notes)
    if side <= 0:
        raise ReadError(f"line {number}: the side is not positive")
    body = content[1:]
    if len(body) != n:
        raise ReadError(f"the header says {n} rows and the file has {len(body)}")
    rows: list[tuple[Fraction, Fraction, Fraction]] = []
    for number, tokens in body:
        if len(tokens) != 3:
            raise ReadError(f"line {number}: a row has {len(tokens)} tokens, not 3")
        x, y, t = (scalar(token, notes) for token in tokens)
        rows.append((x, y, t))
    return Certificate(
        n=n,
        side=side,
        rows=rows,
        comments=comments,
        blank_lines=blank_lines,
        carriage_returns=carriage_returns,
        final_newline=final_newline,
        forms={key: notes.get(key, 0) for key in ("integer", "fraction", "decimal")},
        not_lowest_terms=notes.get("not_lowest_terms", 0),
        negative_zero=notes.get("negative_zero", 0),
        longest_scalar=notes.get("longest", 0),
        sha256=hashlib.sha256(data).hexdigest(),
        length=len(data),
    )


def read_path(path: str) -> Certificate:
    """Read a certificate file."""
    with open(path, "rb") as handle:
        return read_bytes(handle.read())


def write_text(n: int, side: Fraction, rows: list[tuple[Fraction, Fraction, Fraction]]) -> str:
    """Write a certificate in the layout, scalars in lowest terms (for controls)."""

    def show(value: Fraction) -> str:
        if value.denominator == 1:
            return str(value.numerator)
        return f"{value.numerator}/{value.denominator}"

    out = [f"{n} {show(side)}"]
    out.extend(f"{show(x)} {show(y)} {show(t)}" for x, y, t in rows)
    return "\n".join(out) + "\n"
