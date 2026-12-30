"""Read a FINITE cell-and-segment table as data and compute its total mass exactly.

Written for the triage of jlevy/squares#1498 (bead think-mpqw), after the program of the
same name in the packet de-winter-s891-s1671-exact-2026-12-29. It runs and imports no
program of the source. The format is the one ``extend/CHECK24.md`` and page 2 of
``SquareMath-775-832.pdf`` state: the header ``FINITE K 24 d``, then ``h = 12K`` rows of
``h`` area integers (the lower-left quarter, symmetric under exchange of coordinates),
then ``l = floor(K/2)`` rows of ``h`` line integers for the lines ``x = 1..l`` in order of
increasing height, and, for the tables of sides 28 and 29, a last line that reads
``# GPT-6.3 Astra`` and nothing after it. A cell of side 1/24 with integer ``a`` has mass
``a / (576 d)``, and a segment of length 1/24 with integer ``b`` has mass ``b / (24 d)``.

The total is computed by rebuilding the whole board from the stated reflections across
the two midlines and the exchange of coordinates, cell by cell and line by line, and not
from the source's closed form. On the even board the line ``x = K/2`` is its own mirror
image and is counted once in each direction. The closed form,
``(4A + 4q(2L - Z)) / (q^2 d)``, is then compared with it, as are the source's stated
sums and totals.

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
D = 2**32
_INTEGER = re.compile(rb"[0-9]+")
#: The line the tables of sides 28 and 29 end with (``Changes.md``, ``extend/CHECK24.md``).
ATTRIBUTION = b"# GPT-6.3 Astra"
#: The sides whose tables carry it; the two controls, of #1490 and #1496, do not.
ATTRIBUTED = frozenset({28, 29})

#: What the source states for each side: ``SquareMath-775-832.pdf`` page 2 for A, L and Z,
#: and ``README.md`` for the total. Sides 30 and 31 are the controls, the tables of
#: jlevy/squares#1496 (T-586) and #1490 (T-579), whose totals those intakes recorded.
STATED: dict[int, dict[str, int | Fraction]] = {
    28: {
        "A": 324_451_461_035_713,
        "L": 3_343_274_680_350,
        "Z": 234_627_473_817,
        "mass": Fraction(479_297_586_320_905, 618_475_290_624),
    },
    29: {
        "A": 351_788_420_223_188,
        "L": 3_390_346_585_358,
        "Z": 0,
        "mass": Fraction(128_631_264_080_093, 154_618_822_656),
    },
    30: {"mass": Fraction(61_227_824_286_507, 68_719_476_736)},
    31: {"mass": Fraction(2_299_914_148_327, 2_415_919_104)},
}


@dataclass(frozen=True)
class Table:
    """A parsed table: its side, denominator, area quarter and line rows."""

    side: int
    denominator: int
    area: list[list[int]]
    lines: list[list[int]]


def numeric_part(data: bytes, side: int) -> bytes:
    """The numeric rows of ``data``: for an attributed side, everything before its last
    line, which must be exactly the attribution and end the file."""
    if side not in ATTRIBUTED:
        return data
    body, sep, last = data.rstrip(b"\n").rpartition(b"\n")
    if not sep or last != ATTRIBUTION or not data.endswith(b"\n"):
        raise ValueError("the table does not end in the line '# GPT-6.3 Astra'")
    return body


def parse(data: bytes, side: int) -> Table:
    """Parse ``data`` as a FINITE table of side ``side``, refusing anything malformed."""
    tokens = numeric_part(data, side).split()
    if len(tokens) < 4 or tokens[0] != b"FINITE":
        raise ValueError("the header is not FINITE K 24 d")
    if tokens[1] != str(side).encode() or tokens[2] != b"24":
        raise ValueError(f"the header names side {tokens[1]!r} and mesh {tokens[2]!r}")
    if not _INTEGER.fullmatch(tokens[3]):
        raise ValueError("the denominator is not a decimal integer")
    denominator = int(tokens[3])
    if denominator <= 0 or denominator & (denominator - 1):
        raise ValueError("the denominator is not a power of two")
    if side in ATTRIBUTED and denominator != D:
        raise ValueError("the denominator is not 2^32")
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


def refused(altered: bytes, side: int) -> bool:
    """Whether ``parse`` refuses ``altered``."""
    try:
        parse(altered, side)
    except ValueError:
        return True
    return False


def controls(data: bytes, side: int, count: int) -> list[tuple[str, bool]]:
    """Altered copies of a table, each of which the checks above must refuse."""
    numeric = numeric_part(data, side)
    tail = data[len(numeric) :]
    tokens = numeric.split()
    half = 12 * side

    def table(new: list[bytes]) -> bytes:
        return b" ".join(new) + tail

    asymmetric = list(tokens)
    asymmetric[4 + half] = b"%d" % (int(tokens[4 + half]) + 1)  # area[1][0] against area[0][1]
    heavy = list(tokens)
    heavy[4] = b"%d" % (16 * int(tokens[3]))
    cases = {
        "an asymmetric quarter": table(asymmetric),
        "another side in the header": table([tokens[0], str(side + 1).encode(), *tokens[2:]]),
        "one trailing entry": table([*tokens, b"0"]),
        "a signed entry": table([*tokens[:5], b"-" + tokens[5], *tokens[6:]]),
    }
    if side in ATTRIBUTED:
        cases |= {
            "another denominator, 2^31": table([*tokens[:3], b"%d" % (D // 2), *tokens[4:]]),
            "no attribution line": numeric + b"\n",
            "another attribution line": numeric + b"\n# GPT-6.3\n",
            "an entry after the attribution line": data + b"0\n",
        }
    out = [(name, refused(altered, side)) for name, altered in cases.items()]
    out.append(
        (
            "the corner cell at 16 d, so mass >= n",
            board_mass(parse(table(heavy), side)) >= count,
        )
    )
    return out


def report(path: Path, side: int, count: int) -> list[str]:
    """The receipt lines for one table, ending in a verdict line."""
    data = path.read_bytes()
    out = [f"{path.name}: sha256 {hashlib.sha256(data).hexdigest()}, {len(data)} bytes"]
    table = parse(data, side)
    nonzero = sum(v > 0 for row in table.area for v in row)
    ending = "; ends in '# GPT-6.3 Astra'" if side in ATTRIBUTED else ""
    out.append(
        f"  header FINITE {side} 24 {table.denominator}"
        f" (d = 2^{table.denominator.bit_length() - 1});"
        f" {len(table.area)} x {len(table.area)} area entries ({nonzero} nonzero) and"
        f" {len(table.lines)} line rows of {len(table.lines[0])}; all unsigned, at most 16 d,"
        f" quarter symmetric{ending}"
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
    for name, was_refused in controls(data, side, count):
        checks.append(was_refused)
        out.append(f"  control, {name}: {'refused' if was_refused else 'NOT REFUSED'}")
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
