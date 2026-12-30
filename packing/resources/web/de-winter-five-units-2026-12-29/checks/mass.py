"""Exact masses of the 19 area tables of de Winter's five_units_dec29 (jlevy/squares#1501).

Written by lane-au-1229 on 29 December 2026 for the triage of #1501. It imports no program
of the source and reads every file it is given as data.

Each table `area/A-<n>-<L>.txt` has three lines, as the folder's PROOF.md describes them:
a header `n V N S D`, the N + 1 integer knots z_0 = 0 < ... < z_N = V of both axes, and
the f(f + 1)/2 integer densities, f = (N + 1) // 2, of the folded interval pairs (a, b),
a <= b, at zero-based index b(b + 1)/2 + a, interval i folding to min(i, N - 1 - i). The
board side is V/S and the density of cell (i, j) is d/D per unit area.

For each table this program checks, from its own reading of that description and not from
the source's code: the scales S = 10^9 and D = 10^10; that the header's n and V/S are the
n and L of the file name; the knot count, order and endpoints and their reflection
z_i + z_{N-i} = V; the density count and that every density is a nonnegative integer;
and the total mass M = sum_{i,j} d(i,j) (z_{i+1} - z_i)(z_{j+1} - z_j) / (D S^2), summed
over all N x N cells of the whole board, not by folded multiplicities. It then requires
M < n, compares M and n - M with prices.csv and with the table's transcript in logs/ (read
as text), and reports L^2 - n - 5, the margin PROOF.md's table states.

Controls. Two grids of #1290 at JoostdeWinter/square-packing 9547af04 in the same format,
`lower_bounds_dec16/smallgrid/grids/G106_10.588294.txt` and
`lower_bounds_dec16/micro/grids/G326_18.198655.txt`, whose SHA-256 and exact totals the
stage 4 review of #1290 recorded (packing/resources/web/de-winter-1290-review-2026-12-16/,
programs/source-pin-after-freeze.json and out/grid-premises-106-326.json), must give those
totals. Altered copies of every new table must be refused: a negative density, a density
added at the board's centre that lifts M to n, a density dropped from the list, the scale
S = 10^8 in the header, an asymmetric knot, and another n in the header.

Usage, from packing/ of a checkout:
  .venv/bin/python -I PROGRAM FOLDER CONTROL_DIR OUT_TXT
where FOLDER is the packet's square-packing/five_units_dec29 and CONTROL_DIR holds the two
#1290 grids, written from a clone of the source repository by
`git show 9547af04:lower_bounds_dec16/smallgrid/grids/G106_10.588294.txt` and
`git show 9547af04:lower_bounds_dec16/micro/grids/G326_18.198655.txt`; this program
checks their SHA-256 before it reads them.
"""

from __future__ import annotations

import csv
import hashlib
import re
import sys
from fractions import Fraction
from pathlib import Path

S_SCALE = 10**9
D_SCALE = 10**10
#: The 19 tables the issue names, n -> L as the file names and the issue's table give them.
TABLES = {
    442: "21.149", 485: "22.1474", 530: "23.141", 577: "24.1352", 578: "24.1559",
    626: "25.1298", 730: "27.1202", 785: "28.116", 786: "28.1337", 787: "28.1473",
    842: "29.112", 843: "29.1292", 844: "29.1424", 901: "30.1083", 903: "30.1375",
    962: "31.1", 963: "31.117", 964: "31.13", 965: "31.145",
}
#: The two #1290 controls: file -> (n, SHA-256 and exact total recorded by #1290's review).
CONTROLS = {
    "G106_10.588294.txt": (
        106,
        "4dd37a0b13a7dc67acc570f87652d178ce6dd92aa55cfe40635c4a2576d1c285",
        "264999999651330335574124773451/2500000000000000000000000000",
    ),
    "G326_18.198655.txt": (
        326,
        "73c54c9fb91f1fe96ac5f742652e728596ec23ddfbfae3886739d0bbd6031377",
        "814999999721539716774966435177/2500000000000000000000000000",
    ),
}


class Refused(ValueError):
    """A table that fails one of the checks."""


def require(test: bool, message: str) -> None:  # noqa: FBT001
    if not test:
        raise Refused(message)


def read_table(text: str) -> tuple[list[int], list[int], list[int]]:
    lines = text.split("\n")
    if lines and lines[-1] == "":
        lines.pop()
    require(len(lines) == 3, f"expected 3 lines, found {len(lines)}")
    for line in lines:
        require(re.fullmatch(r"-?[0-9]+( -?[0-9]+)*", line) is not None, "non-integer field")
    header, knots, values = ([int(t) for t in line.split(" ")] for line in lines)
    return header, knots, values


def mass(text: str, *, n_expected: int | None, side_expected: Fraction | None,
         scales: tuple[int, int] | None = (S_SCALE, D_SCALE)) -> dict[str, object]:
    header, z, d = read_table(text)
    require(len(header) == 5, "header has five fields")
    n, v, cells, s, dd = header
    if scales is not None:
        require((s, dd) == scales, f"scales S, D = {s}, {dd}, not {scales}")
    side = Fraction(v, s)
    if n_expected is not None:
        require(n == n_expected, f"header n {n} is not {n_expected}")
    if side_expected is not None:
        require(side == side_expected, f"header side {side} is not {side_expected}")
    require(cells > 0 and len(z) == cells + 1, "knot count")
    require(z[0] == 0 and z[-1] == v, "knot endpoints")
    require(all(b > a for a, b in zip(z, z[1:], strict=False)), "knots increase")
    require(all(a + b == v for a, b in zip(z, reversed(z), strict=True)), "knot reflection")
    f = (cells + 1) // 2
    require(len(d) == f * (f + 1) // 2, f"density count {len(d)}, not {f * (f + 1) // 2}")
    require(min(d) >= 0, "negative density")
    fold = [min(i, cells - 1 - i) for i in range(cells)]
    width = [b - a for a, b in zip(z, z[1:], strict=False)]
    total = 0
    for i in range(cells):
        for j in range(cells):
            a, b = sorted((fold[i], fold[j]))
            total += d[b * (b + 1) // 2 + a] * width[i] * width[j]
    m = Fraction(total, dd * s * s)
    require(m < n, f"mass {float(m)} is not below n = {n}")
    return {"n": n, "side": side, "cells": cells, "folded": f, "densities": len(d),
            "zero": sum(1 for x in d if x == 0), "max": max(d), "mass": m}


def stated_prices(folder: Path) -> dict[str, tuple[str, Fraction, Fraction]]:
    found = {}
    with (folder / "prices.csv").open(newline="", encoding="ascii") as stream:
        for row in csv.DictReader(stream):
            if row["file"].startswith("area/"):
                found[row["file"]] = (row["sha256"], Fraction(row["total_cost"]),
                                      Fraction(row["strict_mass_slack"]))
    return found


def log_mass(folder: Path, name: str) -> tuple[str, Fraction, Fraction]:
    text = (folder / "logs" / name.replace(".txt", ".log")).read_text(encoding="ascii")
    match = re.search(r"sha256 ([0-9a-f]{64}) n \d+ L \S+ M (\d+/\d+) n-M (\d+/\d+)", text) or \
        re.search(r"AREA \S+ ([0-9a-f]{64}) n \d+ L \S+ M (\d+/\d+) n-M (\d+/\d+)", text)
    require(match is not None, f"no mass line in the log of {name}")
    assert match is not None
    return match.group(1), Fraction(match.group(2)), Fraction(match.group(3))


def mutants(text: str) -> dict[str, str]:
    header, z, d = read_table(text)
    n, v, cells, s, dd = header
    f = (cells + 1) // 2
    out: dict[str, str] = {}

    def join(h: list[int], k: list[int], e: list[int]) -> str:
        return "\n".join(" ".join(map(str, x)) for x in (h, k, e)) + "\n"

    neg = list(d)
    neg[len(neg) // 2] = -1
    out["negative density"] = join(header, z, neg)
    # The centre pair (f - 1, f - 1): lift it by enough to put the mass at n or above.
    fold = [min(i, cells - 1 - i) for i in range(cells)]
    centre = [i for i in range(cells) if fold[i] == f - 1]
    w = sum(z[i + 1] - z[i] for i in centre)
    heavy = list(d)
    heavy[(f - 1) * f // 2 + (f - 1)] += -(-dd * s * s // (w * w)) * n
    out["centre density lifts the mass to n"] = join(header, z, heavy)
    out["one density dropped"] = join(header, z, d[:-1])
    out["scale S = 10^8"] = join([n, v, cells, s // 10, dd], z, d)
    bent = list(z)
    bent[1] += 1
    out["asymmetric knot"] = join(header, bent, d)
    out["another n"] = join([n + 1, v, cells, s, dd], z, d)
    return out


def main() -> int:
    folder, controls, out_path = (Path(a) for a in sys.argv[1:4])
    lines: list[str] = []
    say = lines.append
    say("Exact masses of the 19 area tables of five_units_dec29 (jlevy/squares#1501), lane-au-1229")
    prices = stated_prices(folder)
    require(len(prices) == len(TABLES), "prices.csv lists the 19 area tables")
    say("")
    say("n    L        cells folded zero-densities max-density  M = n - (n - M)            "
        "n - M                    L^2 - n - 5   prices.csv  log")
    margins: dict[int, Fraction] = {}
    for n, label in TABLES.items():
        name = f"A-{n}-{label}.txt"
        path = folder / "area" / name
        text = path.read_text(encoding="ascii")
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        got = mass(text, n_expected=n, side_expected=Fraction(label))
        m = got["mass"]
        assert isinstance(m, Fraction)
        side = Fraction(label)
        p_digest, p_mass, p_slack = prices[f"area/{name}"]
        require(p_digest == digest and p_mass == m and p_slack == n - m, f"prices.csv at {n}")
        l_digest, l_mass, l_slack = log_mass(folder, name)
        require(l_digest == digest and l_mass == m and l_slack == n - m, f"log at {n}")
        margins[n] = side * side - n - 5
        say(f"{n}  {label:8} {got['cells']:5} {got['folded']:6} {got['zero']:14} "
            f"{got['max']:12}  {float(m):.15f}  {float(n - m):.6e} = {n - m}  "
            f"{float(margins[n]):.8f}    agrees      agrees")
    say("")
    least = min(margins, key=lambda k: margins[k])
    say(f"All 19 totals are exact fractions below n, equal to prices.csv and to the logs, and "
        f"each table's SHA-256 is the one prices.csv and its log state. The least n - M is "
        f"{float(min(n - prices[f'area/A-{n}-{TABLES[n]}.txt'][1] for n in TABLES)):.6e}.")
    say(f"L^2 - n - 5 is positive at all 19 counts, least {margins[least]} at n = {least}.")
    say("")
    say("Controls: #1290's grids at 9547af04, whose totals the stage 4 review of #1290 recorded")
    for name, (n, digest, total) in CONTROLS.items():
        path = controls / name
        require(hashlib.sha256(path.read_bytes()).hexdigest() == digest, f"digest of {name}")
        got = mass(path.read_text(encoding="ascii"), n_expected=n,
                   side_expected=Fraction(name[name.index("_") + 1 : -4]))
        require(got["mass"] == Fraction(total), f"control {name}")
        say(f"  {name}: SHA-256 {digest[:16]}..., M = {got['mass']} as recorded")
    say("")
    say("Altered copies, each of which must be refused")
    refused = 0
    for n, label in TABLES.items():
        text = (folder / "area" / f"A-{n}-{label}.txt").read_text(encoding="ascii")
        for what, bad in mutants(text).items():
            try:
                mass(bad, n_expected=n, side_expected=Fraction(label))
            except Refused as error:
                refused += 1
                if n == 442:
                    say(f"  {what}: refused ({error})")
            else:
                say(f"  NOT REFUSED at {n}: {what}")
                return 1
    say(f"  {refused} of {6 * len(TABLES)} altered copies refused, six for each of the 19 tables")
    out_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    sys.stdout.write("\n".join(lines) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
