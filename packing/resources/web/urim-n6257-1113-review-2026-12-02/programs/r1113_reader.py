"""Lane r1113's reader of a rational packing certificate (clean-room, review of issue 1113).

The format, as controls-plan.json states it: comment lines begin with ``#``; the first
other line is ``n S``; then ``n`` rows ``x y t``. A scalar is ``p`` or ``p/q`` in ASCII
digits, with an optional leading minus and a non-zero denominator. Nothing else is read:
no decimal point, exponent, sign ``+``, underscore or blank inside a scalar.

A row is the unit square with centre ``(x, y)`` and edge directions ``(c, s)`` and
``(-s, c)``, where ``c = (1 - t^2)/(1 + t^2)`` and ``s = 2t/(1 + t^2)``.
"""

from __future__ import annotations

import hashlib
import re
from fractions import Fraction
from math import gcd
from typing import NamedTuple

SCALAR = re.compile(r"-?[0-9]+(?:/[0-9]+)?\Z")
COUNT = re.compile(r"[0-9]+\Z")


class Refused(ValueError):
    """The text is not a certificate in the stated format."""


class Square(NamedTuple):
    x: Fraction
    y: Fraction
    t: Fraction
    c: Fraction
    s: Fraction


class Certificate(NamedTuple):
    n: int
    side: Fraction
    squares: tuple[Square, ...]
    noncanonical: int
    sha256: str


def scalar(token: str, where: str) -> tuple[Fraction, bool]:
    """The exact value of a scalar and whether it is written in lowest terms."""
    if SCALAR.match(token) is None:
        raise Refused(f"{where}: not an exact scalar: {token[:40]!r}")
    if "/" in token:
        p_text, q_text = token.split("/")
        p, q = int(p_text), int(q_text)
        if q == 0:
            raise Refused(f"{where}: a zero denominator")
        canonical = gcd(p, q) == 1 and q != 1 and not (p == 0 and p_text.startswith("-"))
        return Fraction(p, q), canonical
    canonical = token not in ("-0",) and (token.lstrip("-") == "0" or token.lstrip("-")[0] != "0")
    return Fraction(int(token)), canonical


def direction(t: Fraction) -> tuple[Fraction, Fraction]:
    """(cos, sin) of the turn whose half-angle tangent is t; cos^2 + sin^2 = 1 exactly."""
    d = 1 + t * t
    return (1 - t * t) / d, 2 * t / d


def make(x: Fraction, y: Fraction, t: Fraction) -> Square:
    c, s = direction(t)
    if c * c + s * s != 1:
        raise AssertionError("the half-angle identity failed")
    return Square(x, y, t, c, s)


def read_text(text: str, digest: str = "") -> Certificate:
    lines = [ln for ln in text.split("\n") if ln.strip() and not ln.lstrip().startswith("#")]
    if not lines:
        raise Refused("no header")
    head = lines[0].split()
    if len(head) != 2 or COUNT.match(head[0]) is None:
        raise Refused("the header is not 'n S'")
    n = int(head[0])
    side, canonical = scalar(head[1], "side")
    noncanonical = 0 if canonical else 1
    if side <= 0:
        raise Refused("the side is not positive")
    if n != len(lines) - 1:
        raise Refused(f"n is {n} and {len(lines) - 1} squares are listed")
    squares = []
    for k, line in enumerate(lines[1:], 1):
        tokens = line.split()
        if len(tokens) != 3:
            raise Refused(f"row {k}: {len(tokens)} tokens, not 3")
        values = []
        for name, token in zip("xyt", tokens, strict=True):
            value, canonical = scalar(token, f"row {k} {name}")
            noncanonical += 0 if canonical else 1
            values.append(value)
        squares.append(make(*values))
    return Certificate(n, side, tuple(squares), noncanonical, digest)


def read_path(path: str) -> Certificate:
    with open(path, "rb") as stream:
        data = stream.read()
    try:
        text = data.decode("ascii")
    except UnicodeDecodeError as error:
        raise Refused("not ASCII") from error
    if "\r" in text:
        raise Refused("a carriage return")
    return read_text(text, hashlib.sha256(data).hexdigest())


def write_text(n: int, side: Fraction, rows: list[tuple[Fraction, Fraction, Fraction]]) -> str:
    """A certificate's text, every scalar in lowest terms (for the controls and self-test)."""
    out = [f"{n} {side}"]
    out.extend(f"{x} {y} {t}" for x, y, t in rows)
    return "\n".join(out) + "\n"


def decimal(value: Fraction, places: int = 30) -> str:
    """value cut (toward zero) at ``places`` decimals, for display only."""
    sign = "-" if value < 0 else ""
    value = abs(value)
    whole = value.numerator // value.denominator
    frac = (value - whole) * 10**places
    digits = frac.numerator // frac.denominator
    return f"{sign}{whole}.{digits:0{places}d}"


def scientific(value: Fraction, digits: int = 7) -> str:
    """value in scientific notation, cut at ``digits`` significant digits, display only."""
    if value == 0:
        return "0"
    sign = "-" if value < 0 else ""
    value = abs(value)
    exponent = 0
    while value >= 10:
        value /= 10
        exponent += 1
    while value < 1:
        value *= 10
        exponent -= 1
    scaled = value * 10 ** (digits - 1)
    mantissa = str(scaled.numerator // scaled.denominator)
    return f"{sign}{mantissa[0]}.{mantissa[1:]}e{exponent}"
