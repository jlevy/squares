"""Damaged copies of a three-line grid file, for the negative controls on issue 1434.

Written on 30 December 2026. It reads a grid file of `lower_bounds_dec16` as data (header
`count side_num cells S D`, knots, folded densities) and writes one mutant, with its
SHA-256, its side and its exact mass, so that the same damaged input can be given to the
clean room and to the folder's own verifier.

Modes:
  scale NUM/DEN   every density multiplied by NUM/DEN (the header's D is multiplied by DEN
                  and every density by NUM, so the file stays integral);
  margin UNITS    a zero-density cell of UNITS knot units added at each end, so the same
                  density sits concentric in a board 2 * UNITS / S wider;
  halve INDEX     the density at folded index INDEX (or `largest`) halved, rounding down;
                  with `largest`, the first entry of greatest value.

Usage: python -I r1434_mutants.py GRID_FILE OUT_FILE MODE ARGUMENT
"""

from __future__ import annotations

import hashlib
import json
import sys
from fractions import Fraction
from pathlib import Path


def mass(cells: int, scale: int, den: int, knots: list[int], dens: list[int]) -> Fraction:
    half = (cells + 1) // 2
    widths = [0] * half
    for i in range(cells):
        widths[min(i, cells - 1 - i)] += knots[i + 1] - knots[i]
    total = 0
    for a in range(half):
        for b in range(half):
            lo, hi = (a, b) if a <= b else (b, a)
            total += widths[a] * widths[b] * dens[lo + hi * (hi + 1) // 2]
    return Fraction(total, scale * scale * den)


def main(argv: list[str]) -> int:
    src, out, mode, arg = Path(argv[1]), Path(argv[2]), argv[3], argv[4]
    lines = src.read_text(encoding="ascii").splitlines()
    count, side_num, cells, scale, den = (int(x) for x in lines[0].split())
    knots = [int(x) for x in lines[1].split()]
    dens = [int(x) for x in lines[2].split()]
    half = (cells + 1) // 2
    before = mass(cells, scale, den, knots, dens)
    note: dict[str, object] = {"mode": mode, "argument": arg}
    if mode == "scale":
        factor = Fraction(arg)
        dens = [v * factor.numerator for v in dens]
        den *= factor.denominator
    elif mode == "margin":
        units = int(arg)
        knots = [0] + [z + units for z in knots] + [side_num + 2 * units]
        side_num += 2 * units
        cells += 2
        new_half = half + 1
        grown = [0] * (new_half * (new_half + 1) // 2)
        for hi in range(half):
            for lo in range(hi + 1):
                grown[(lo + 1) + (hi + 1) * (hi + 2) // 2] = dens[lo + hi * (hi + 1) // 2]
        dens = grown
    elif mode == "halve":
        index = dens.index(max(dens)) if arg == "largest" else int(arg)
        hi = next(h for h in range(half) if index < (h + 1) * (h + 2) // 2)
        note.update(
            {
                "folded_index": index,
                "folded_pair": [index - hi * (hi + 1) // 2, hi],
                "density_before": dens[index],
                "density_after": dens[index] // 2,
            }
        )
        dens[index] //= 2
    else:
        raise SystemExit("unknown mode")
    text = (
        f"{count} {side_num} {cells} {scale} {den}\n"
        + " ".join(map(str, knots))
        + "\n"
        + " ".join(map(str, dens))
        + "\n"
    )
    out.write_text(text, encoding="ascii")
    after = mass(cells, scale, den, knots, dens)
    note.update(
        {
            "source": src.name,
            "source_sha256": hashlib.sha256(src.read_bytes()).hexdigest(),
            "mutant": out.name,
            "mutant_sha256": hashlib.sha256(out.read_bytes()).hexdigest(),
            "count": count,
            "side": str(Fraction(side_num, scale)),
            "mass_before": str(before),
            "mass_after": str(after),
            "count_minus_mass_after": f"{float(count - after):.6e}",
        }
    )
    sys.stdout.write(json.dumps(note) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
