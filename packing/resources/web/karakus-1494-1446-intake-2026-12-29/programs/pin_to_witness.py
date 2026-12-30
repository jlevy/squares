"""Convert a centre and half-angle-tangent `.pin` certificate to a rational-corner Witness/v2.

Written by lane-aq-1229 on 29 December 2026 from the format the source's README describes
(header `n H D`; each following line `X Y T`: centre (X/D, Y/D) and half-angle tangent
T/D), without running or importing the source's programs. It decides nothing: it writes
exact rational corners, and the project's verifiers (`packing-witness verify` and
`devtools.check_rational_witness_independent`) decide feasibility.

The corners are the centre plus or minus half of u and v, where u = ((1 - t^2), 2t)/(1 + t^2)
and v is u turned by a right angle, the same exact map as
`devtools.import_half_angle_witness`, whose admission ceiling of 64 squares is below 688.

Usage: python -I pin_to_witness.py PIN OUT_YAML WITNESS_ID
"""

from __future__ import annotations

import hashlib
import sys
from fractions import Fraction
from pathlib import Path


def literal(value: Fraction) -> str:
    """An exact rational as the witness contract writes it."""
    if value.denominator == 1:
        return str(value.numerator)
    return f"{value.numerator}/{value.denominator}"


def corners(cx: Fraction, cy: Fraction, t: Fraction) -> list[tuple[Fraction, Fraction]]:
    """The four corners of the unit square at centre (cx, cy) turned by 2 atan t."""
    den = 1 + t * t
    ux, uy = (1 - t * t) / den, 2 * t / den
    vx, vy = -uy, ux
    return [
        (cx - ux / 2 - vx / 2, cy - uy / 2 - vy / 2),
        (cx + ux / 2 - vx / 2, cy + uy / 2 - vy / 2),
        (cx + ux / 2 + vx / 2, cy + uy / 2 + vy / 2),
        (cx - ux / 2 + vx / 2, cy - uy / 2 + vy / 2),
    ]


def main() -> int:
    pin, out, wid = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3]
    raw = pin.read_bytes()
    lines = raw.decode("ascii").splitlines()
    n, side_num, den = (int(x) for x in lines[0].split())
    if len(lines) != n + 1 or den <= 0:
        sys.stderr.write("header and line count disagree\n")
        return 2
    side = Fraction(side_num, den)
    rows = [
        "softschema:",
        "  contract: packing.squares:Witness/v2",
        "witness:",
        f"  id: {wid}",
        f"  n: {n}",
        f"  side: '{literal(side)}'",
        "  square_size: '1'",
        "  representation: corners",
        "  scalar:",
        "    kind: rational",
        "  coordinates:",
        "    origin: lower-left",
        "    axes: x-right-y-up",
        "    angle_unit: not-applicable",
        "  squares:",
    ]
    for index, line in enumerate(lines[1:], 1):
        x, y, t = (int(v) for v in line.split())
        rows += [f"    - id: s{index}", "      corners:"]
        rows += [
            f"        - ['{literal(px)}', '{literal(py)}']"
            for px, py in corners(Fraction(x, den), Fraction(y, den), Fraction(t, den))
        ]
    digest = hashlib.sha256(raw).hexdigest()
    rows += [
        "  claim:",
        "    coordinate_provenance: reported",
        "    method: exact-algebraic",
        "    limitations: >-",
        f"      Exact rational corners derived from {pin.name} (SHA-256 {digest})",
        "      by pin_to_witness.py; the verify operation decides feasibility, not optimality.",
    ]
    out.write_text("\n".join(rows) + "\n", encoding="utf-8")
    sys.stdout.write(f"{n} {literal(side)} {float(side)} {digest}\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
