"""Read a FINITE cell-and-segment table as data and compute its total mass exactly.

Written for the triage of jlevy/squares#1496 (bead think-tqpp). It runs and imports no
program of the source. The format is the one ``extend/CHECK24.md`` and page 2 of
``Proof.pdf`` state: the header ``FINITE K 24 d``, then ``h = 12K`` rows of ``h``
area integers (the lower-left quarter, symmetric under exchange of coordinates), then
``l = floor(K/2)`` rows of ``h`` line integers for the lines ``x = 1..l`` in order of
increasing height. A cell of side 1/24 with integer ``a`` has mass ``a / (576 d)``, and
a segment of length 1/24 with integer ``b`` has mass ``b / (24 d)``.

The total is computed by rebuilding the whole board from the stated reflections across
the two midlines and the exchange of coordinates, cell by cell and line by line, and not
from the source's closed form. The closed form, ``(4A + 4q(2L - Z)) / (q^2 d)``, is then
compared with it, as are the source's stated sums and totals.

Usage, from ``packing/``::

    .venv/bin/python -I PACKET/checks/mass.py TABLE K N [TABLE K N ...]
"""

import hashlib
import re
import sys
from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path

Q = 24
_INTEGER = re.compile(rb"[0-9]+")

#: What the source states for each side: ``Proof.pdf`` page 2 for A, L and Z, and
#: ``README.md`` for the total. Side 31 is the control, the table of jlevy/squares#1490
#: (T-579), whose total that intake recorded.
STATED: dict[int, dict[str, int | Fraction]] = {
    30: {
        "A": 384_185_956_635_747,
        "L": 3_593_989_227_242,
        "Z": 235_292_540_200,
        "mass": Fraction(61_227_824_286_507, 68_719_476_736),
    },
    41: {
        "A": 775_785_781_548_777,
        "L": 5_368_290_283_935,
        "Z": 0,
        "mass": Fraction(344_487_905_059_219, 206_158_430_208),
    },
    31: {"mass": Fraction(2_299_914_148_327, 2_415_919_104)},
}


@dataclass(frozen=True)
class Table:
    """A parsed table: its side, denominator, area quarter and line rows."""

    side: int
    denominator: int
    area: list[list[int]]
    lines: list[list[int]]


def parse(data: bytes, side: int) -> Table:
    """Parse ``data`` as a FINITE table of side ``side``, refusing anything malformed."""
    tokens = data.split()
    if len(tokens) < 4 or tokens[0] != b"FINITE":
        raise ValueError("the header is not FINITE K 24 d")
    if tokens[1] != str(side).encode() or tokens[2] != b"24":
        raise ValueError(f"the header names side {tokens[1]!r} and mesh {tokens[2]!r}")
    if not _INTEGER.fullmatch(tokens[3]):
        raise ValueError("the denominator is not a decimal integer")
    denominator = int(tokens[3])
    if denominator <= 0 or denominator & (denominator - 1):
        raise ValueError("the denominator is not a power of two")
    half, nlines = 12 * side, side // 2
    body = tokens[4:]
    if len(body) != half * (half + nlines):
        raise ValueError(f"{len(body)} entries, not {half * (half + nlines)}")
    if not all(_INTEGER.fullmatch(t) for t in body):
        raise ValueError("an entry is not an unsigned decimal integer")
    values = [int(t) for t in body]
    if max(values) > 16 * denominator:
        raise ValueError("an entry exceeds 16 d")
    area = [values[i * half : (i + 1) * half] for i in range(half)]
    rest = values[half * half :]
    lines = [rest[r * half : (r + 1) * half] for r in range(nlines)]
    for i in range(half):
        for j in range(i):
            if area[i][j] != area[j][i]:
                raise ValueError(f"the area quarter is not symmetric at ({i}, {j})")
    return Table(side, denominator, area, lines)


def fold(index: int, size: int) -> int:
    """The stored index of full-board index ``index`` on an axis of ``size`` cells."""
    return index if index < size // 2 else size - 1 - index


def board_mass(table: Table) -> Fraction:
    """The total mass, summed over every cell and segment of the rebuilt board."""
    k, cells = table.side, Q * table.side
    area = sum(
        table.area[fold(i, cells)][fold(j, cells)] for i in range(cells) for j in range(cells)
    )
    line_total = 0
    for _direction in ("x = j", "y = j"):
        for j in range(1, k):
            row = table.lines[min(j, k - j) - 1]
            line_total += sum(row[fold(t, cells)] for t in range(cells))
    return Fraction(area, Q * Q * table.denominator) + Fraction(
        line_total, Q * table.denominator
    )


def closed_form(table: Table) -> tuple[int, int, int, Fraction]:
    """The sums A, L and Z and the source's closed form for the total mass."""
    a = sum(map(sum, table.area))
    big_l = sum(map(sum, table.lines))
    z = sum(table.lines[-1]) if table.side % 2 == 0 else 0
    mass = Fraction(4 * a + 4 * Q * (2 * big_l - z), Q * Q * table.denominator)
    return a, big_l, z, mass


def controls(data: bytes, side: int, count: int) -> list[tuple[str, bool]]:
    """Altered copies of a table, each of which the checks above must refuse."""
    tokens = data.split()
    half = 12 * side
    asymmetric = list(tokens)
    asymmetric[4 + half] = b"%d" % (int(tokens[4 + half]) + 1)  # area[1][0] against area[0][1]
    heavy = list(tokens)
    heavy[4] = b"%d" % (16 * int(tokens[3]))
    cases = {
        "an asymmetric quarter": b" ".join(asymmetric),
        "another side in the header": b" ".join(
            [tokens[0], str(side + 1).encode(), *tokens[2:]]
        ),
        "one trailing entry": b" ".join([*tokens, b"0"]),
        "a signed entry": b" ".join([*tokens[:5], b"-" + tokens[5], *tokens[6:]]),
    }
    out: list[tuple[str, bool]] = []
    for name, altered in cases.items():
        try:
            parse(altered, side)
        except ValueError:
            out.append((name, True))
        else:
            out.append((name, False))
    out.append(
        (
            "the corner cell at 16 d, so mass >= n",
            board_mass(parse(b" ".join(heavy), side)) >= count,
        )
    )
    return out


def report(path: Path, side: int, count: int) -> list[str]:
    """The receipt lines for one table, ending in a verdict line."""
    data = path.read_bytes()
    out = [f"{path.name}: sha256 {hashlib.sha256(data).hexdigest()}, {len(data)} bytes"]
    table = parse(data, side)
    nonzero = sum(v > 0 for row in table.area for v in row)
    out.append(
        f"  header FINITE {side} 24 {table.denominator}; {len(table.area)} x {len(table.area)}"
        f" area entries ({nonzero} nonzero) and {len(table.lines)} line rows of"
        f" {len(table.lines[0])}; all unsigned, at most 16 d, quarter symmetric"
    )
    mass = board_mass(table)
    a, big_l, z, formula = closed_form(table)
    deficit = side * side - mass
    out.extend(
        [
            f"  A = {a}, L = {big_l}, Z = {z}",
            f"  mass, rebuilt board = {mass.numerator}/{mass.denominator} = {float(mass):.9f}",
            f"  closed form (4A + 4q(2L - Z))/(q^2 d) equal: {formula == mass}",
            (
                f"  n - mass = {count - mass} = {float(count - mass):.12f};"
                f" K^2 - mass = {float(deficit):.10f}; mass < n: {mass < count}"
            ),
        ]
    )
    stated = STATED.get(side, {})
    checks = [mass < count, formula == mass]
    for key, value in stated.items():
        mine = {"A": a, "L": big_l, "Z": z, "mass": mass}[key]
        checks.append(mine == value)
        out.append(f"  stated {key} = {value}: {'agrees' if mine == value else 'DIFFERS'}")
    for name, refused in controls(data, side, count):
        checks.append(refused)
        out.append(f"  control, {name}: {'refused' if refused else 'NOT REFUSED'}")
    out.append(f"  verdict: {'PASS' if all(checks) else 'FAIL'}")
    return out


def main(argv: list[str]) -> int:
    """Check each ``TABLE K N`` triple and print the receipt."""
    if not argv or len(argv) % 3:
        sys.stderr.write(__doc__ or "")
        return 2
    lines: list[str] = []
    for start in range(0, len(argv), 3):
        path, side, count = Path(argv[start]), int(argv[start + 1]), int(argv[start + 2])
        lines.extend(report(path, side, count))
    sys.stdout.write("\n".join(lines) + "\n")
    return 0 if all(not line.endswith("FAIL") for line in lines) else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
