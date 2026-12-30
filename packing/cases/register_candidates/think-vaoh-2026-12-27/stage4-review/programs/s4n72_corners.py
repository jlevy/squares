"""Write the registered certificate as a corners Witness/v2 file, for the project's checkers.

``devtools.check_rational_witness_independent`` reads rational *corners* witnesses only,
and the run retained its view in the center-basis form. This program computes each
square's four corners exactly from the certificate's centre and half-angle tangent, with
this review's own geometry (``s4n72_geom.corners``), and writes them in the order
``p + (-e - f)/2, p + (e - f)/2, p + (e + f)/2, p + (-e + f)/2`` (counter-clockwise, from
the lower left of an upright square), ids 1..n, with a ``claim`` block so that the
schema admits it. It then reads the file back with PyYAML's safe loader and holds every
corner and the side to the certificate's, exactly. It decides nothing.

Usage::

    packing/.venv/bin/python -I s4n72_corners.py CERT OUT.yaml
"""

from __future__ import annotations

import hashlib
import json
import sys
from fractions import Fraction
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))

import s4n72_geom as g  # noqa: E402


def ordered_corners(q: g.Square):
    c = g.corners(q)  # (+e+f), (-e+f), (-e-f), (+e-f)
    return (c[2], c[3], c[0], c[1])


def main() -> None:
    cert, out = sys.argv[1], Path(sys.argv[2])
    pk = g.read_evand_cert(cert)
    lines = [
        "softschema:",
        "  contract: packing.squares:Witness/v2",
        "  schema: witness.schema.yaml",
        "  envelope: witness",
        "  status: enforced",
        "witness:",
        "  id: W-s4-review-n072-corners",
        f"  n: {pk.n}",
        f"  side: '{g.fstr(pk.side)}'",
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
    for k, q in enumerate(pk.squares, start=1):
        lines.append(f"  - id: {k}")
        lines.append("    corners:")
        for x, y in ordered_corners(q):
            lines.append(f"    - - '{g.fstr(x)}'")
            lines.append(f"      - '{g.fstr(y)}'")
    lines += [
        "  claim:",
        "    coordinate_provenance: reported",
        "    method: exact-algebraic",
        "    limitations: 'A stage 4 review copy: the registered certificate''s squares written as exact corners; proves only s(72) <= side.'",
    ]
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    back = yaml.load(out.read_text(encoding="utf-8"), Loader=yaml.CSafeLoader)["witness"]
    assert Fraction(back["side"]) == pk.side
    assert len(back["squares"]) == pk.n
    for q, item in zip(pk.squares, back["squares"], strict=True):
        got = tuple((Fraction(x), Fraction(y)) for x, y in item["corners"])
        assert got == ordered_corners(q)
    print(json.dumps({"certificate": cert, "written": str(out),
                      "sha256": hashlib.sha256(out.read_bytes()).hexdigest(),
                      "squares": pk.n, "read_back_identical": True}, indent=1))


if __name__ == "__main__":
    main()
