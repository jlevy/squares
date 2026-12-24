#!/usr/bin/env python3
"""Exact extent of a packing as placed: is the stated side the least enclosing side?

Written by lane-r1418 after the folder's listing, README and data files were read and
before any program of the source of issue 1418 was opened, to the plan's "Padding and
slack". Exact rationals throughout. It parses the integer certificate with
`r1318_exact.parse_pin`, imported unchanged from the 1318 packet, and reports the least
and greatest corner coordinate along each axis. The least axis-parallel square that
encloses the layout as placed has side max(x extent, y extent); `slack` is the stated
side less that. It also counts the squares by the tangent parameter t (t = 0 is an
upright square) and the corner coordinates lying exactly on a wall. It decides nothing
about validity.

    python3 -I r1418_extent.py DIR_OF_r1318_exact N FILE.pin OUT.json
"""

from __future__ import annotations

import hashlib
import json
import sys
from fractions import Fraction
from pathlib import Path


def sci(value: Fraction) -> str:
    if value == 0:
        return "0"
    return f"{float(value):.3e}" if abs(value) > Fraction(1, 10**300) else _tiny(value)


def _tiny(value: Fraction) -> str:
    sign, value = ("-", -value) if value < 0 else ("", value)
    exponent = 0
    while value < 1:
        value *= 10
        exponent -= 1
    return f"{sign}{float(value):.3f}e{exponent}"


def main() -> int:
    exact_dir, n_text, pin_path, out_path = sys.argv[1:5]
    sys.path.insert(0, str(Path(exact_dir).resolve()))
    import r1318_exact as clean  # noqa: PLC0415

    data = Path(pin_path).read_bytes()
    text = data.decode("ascii")
    packing = clean.parse_pin(text)
    lines = [line.split() for line in text.splitlines() if line.strip()]
    count, height, denominator = (int(v) for v in lines[0][:3])
    tangents = [int(row[2]) for row in lines[1 : 1 + count]]
    xs = [x for quad in packing.quads for x, _ in quad]
    ys = [y for quad in packing.quads for _, y in quad]
    side = packing.side
    x_lo, x_hi, y_lo, y_hi = min(xs), max(xs), min(ys), max(ys)
    enclosing = max(x_hi - x_lo, y_hi - y_lo)
    power = 0
    d = denominator
    while d % 10 == 0:
        d //= 10
        power += 1
    row = {
        "program": "r1418_extent.py",
        "python": sys.version.split()[0],
        "n": int(n_text),
        "file": Path(pin_path).name,
        "bytes": len(data),
        "sha256": hashlib.sha256(data).hexdigest(),
        "header_n": count,
        "squares_read": len(packing.quads),
        "D": str(denominator),
        "D_is_power_of_ten": d == 1,
        "D_power": power if d == 1 else None,
        "side": str(side),
        "side_equals_H_over_D": side == Fraction(height, denominator),
        "upright_squares_t_zero": sum(t == 0 for t in tangents),
        "tilted_squares_t_nonzero": sum(t != 0 for t in tangents),
        "least_abs_nonzero_t_over_D": sci(
            min((Fraction(abs(t), denominator) for t in tangents if t), default=Fraction(0))
        ),
        "x_min": str(x_lo),
        "x_max": str(x_hi),
        "y_min": str(y_lo),
        "y_max": str(y_hi),
        "x_extent": str(x_hi - x_lo),
        "y_extent": str(y_hi - y_lo),
        "enclosing_side_as_placed": str(enclosing),
        "enclosing_side_decimal_30": clean.decimal_text(enclosing, 30),
        "slack_side_less_enclosing": str(side - enclosing),
        "slack_approx": sci(side - enclosing),
        "side_is_least_enclosing_side_as_placed": side == enclosing,
        "clearance_low_x": sci(x_lo),
        "clearance_low_y": sci(y_lo),
        "clearance_high_x": sci(side - x_hi),
        "clearance_high_y": sci(side - y_hi),
        "x_extent_less_y_extent": sci((x_hi - x_lo) - (y_hi - y_lo)),
        "corner_coordinates_on_wall_low_x": sum(x == 0 for x in xs),
        "corner_coordinates_on_wall_high_x": sum(x == side for x in xs),
        "corner_coordinates_on_wall_low_y": sum(y == 0 for y in ys),
        "corner_coordinates_on_wall_high_y": sum(y == side for y in ys),
        "enclosing_ceil12": str(clean.ceil_at(enclosing, 12)),
        "side_ceil12": str(clean.ceil_at(side, 12)),
    }
    Path(out_path).write_text(json.dumps(row, indent=1) + "\n", encoding="utf-8")
    sys.stdout.write(
        f"{n_text} slack {row['slack_approx']} least-enclosing {side == enclosing} "
        f"upright {row['upright_squares_t_zero']}\n"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
