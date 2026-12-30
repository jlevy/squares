"""Clean-room arithmetic for the area certificates behind issue 1434.

Written from the prose of `lower_bounds_dec16` (README.md, PROOFS.md, large/PERIODIC.md,
large_end/JOIN.md, large_end/PADCUT.md, frontier/wedge/SIGNED.md, PHASE_PERIOD.md,
MULTI.md, frontier/polish/NET.md, frontier/strict/README.md and ASYMMETRIC.md,
micro/FULLGRID.md, smallhigh/EXTRA.md) and from its data files
(`best.csv`, `proof-index.csv`, the three-line grid files), before any program of the
folder was opened. Exact integers and `Fraction` throughout.

What the prose fixes completely, and this program therefore checks end to end:

- a grid file: header `aux side_num cells S D`, increasing integer knots symmetric about
  the middle, nonnegative integer densities indexed by the folded cell pair
  (i <= j, entry i + j(j+1)/2), and its exact mass;
- a periodic field (PERIODIC.md): side k0 + alpha with k0 = 2m + 3; knots and densities
  repeat with period one on the central interval [m, L0 - m]; the board of side
  k + alpha for k >= k0 inserts h = k - k0 copies of the first period before the
  central interval; its exact mass; and, where the central square [m, L - m]^2 carries a
  constant density u >= 1, the reduction by (u - 1)(L - 2m - 2p)^2 with p = 1.414214;
- a transfer (PROOFS.md): a source exclusion of m squares at side L + t gives one of n
  squares at side L when m <= n + (j + t)^2 - j^2 with j = floor(sqrt(n)).

What the prose does not fix, and this program therefore does NOT check: the mass of a
board with a displacement d != 0. Every join after the translated one adds an "extra
profile" g that the notes describe by the inequalities it must satisfy and that the
folder's programs construct; its integral enters the mass. For such a row this program
checks only that the stated side is k + alpha + d/S, that |d/S| <= 1/8, and which note
the marker A belongs to.

`floor` then answers a question the issue does not ask: how far the claim stands with no
join at all. For each count it takes the largest side k + alpha, over the periodic
fields with d = 0 and the grids at their own side, whose mass as computed here is below
some count m <= n. That bound needs the covering statement of the one finite board (the
folder's or a clean-room decision) and nothing of the join notes.

Usage:
  r1434_cleanroom.py fields FOLDER BEST.csv INDEX.csv OUT.json
  r1434_cleanroom.py rows   FOLDER BEST.csv INDEX.csv STANDING.csv OUT.csv OUT.json
"""

from __future__ import annotations

import csv
import hashlib
import json
import math
import sys
from dataclasses import dataclass
from fractions import Fraction
from itertools import pairwise
from pathlib import Path

PAD = Fraction(1414214, 1000000)
CLAIM_RANGES = (
    "442-454, 457-475, 485-520, 530-567, 577-616, 626-627, 630-667, 677-720, 730, "
    "734-774, 785-831, 842-890, 901-950, 962-1000"
)
K_MAX = 31


def claimed_counts() -> list[int]:
    out: list[int] = []
    for part in CLAIM_RANGES.split(","):
        a, _, b = part.strip().partition("-")
        out.extend(range(int(a), int(b or a) + 1))
    return out


@dataclass(frozen=True)
class Grid:
    aux: int
    side_num: int
    cells: int
    scale: int
    dens_den: int
    knots: tuple[int, ...]
    dens: tuple[int, ...]
    sha256: str

    def fold(self, i: int) -> int:
        return min(i, self.cells - 1 - i)

    def density(self, i: int, j: int) -> int:
        a, b = sorted((self.fold(i), self.fold(j)))
        return self.dens[a + b * (b + 1) // 2]

    @property
    def side(self) -> Fraction:
        return Fraction(self.side_num, self.scale)


def read_grid(path: Path) -> tuple[Grid, list[str]]:
    raw = path.read_bytes()
    lines = [ln.split() for ln in raw.decode("ascii").splitlines() if ln.strip()]
    errors: list[str] = []
    if len(lines) != 3 or len(lines[0]) != 5:
        return Grid(0, 0, 0, 1, 1, (), (), ""), ["not a three-line grid file"]
    aux, side_num, cells, scale, dens_den = (int(x) for x in lines[0])
    knots = tuple(int(x) for x in lines[1])
    dens = tuple(int(x) for x in lines[2])
    half = (cells + 1) // 2
    if len(knots) != cells + 1:
        errors.append("knot count")
    elif knots[0] != 0 or knots[-1] != side_num:
        errors.append("knot ends")
    if any(a >= b for a, b in pairwise(knots)):
        errors.append("knots not increasing")
    if any(knots[i] + knots[cells - i] != side_num for i in range(len(knots))):
        errors.append("knots not symmetric")
    if len(dens) != half * (half + 1) // 2:
        errors.append("density count")
    if any(v < 0 for v in dens):
        errors.append("negative density")
    if scale <= 0 or dens_den <= 0:
        errors.append("denominators")
    grid = Grid(
        aux, side_num, cells, scale, dens_den, knots, dens, hashlib.sha256(raw).hexdigest()
    )
    return grid, errors


def mass_of(knots: list[int], index: list[int], grid: Grid) -> Fraction:
    """Exact mass of a board with the given knots whose cell c has the densities of the
    grid's cell index[c] in each coordinate."""
    widths = [b - a for a, b in pairwise(knots)]
    by_cell: dict[int, int] = {}
    for w, c in zip(widths, index, strict=True):
        f = grid.fold(c)
        by_cell[f] = by_cell.get(f, 0) + w
    total = 0
    for a, wa in by_cell.items():
        for b, wb in by_cell.items():
            lo, hi = (a, b) if a <= b else (b, a)
            total += wa * wb * grid.dens[lo + hi * (hi + 1) // 2]
    return Fraction(total, grid.scale * grid.scale * grid.dens_den)


@dataclass(frozen=True)
class Periodic:
    k0: int
    alpha: Fraction
    depth: int
    first: int  # index of the first cell of the central interval
    per: int  # cells in one period
    last: int  # one past the last cell of the central interval
    central: Fraction | None  # the constant density of the central square, if constant


def periodic_premises(grid: Grid) -> tuple[Periodic | None, list[str]]:
    """PERIODIC.md, 'Repeating columns and rows', checked on the finite board."""
    errors: list[str] = []
    s = grid.scale
    k0 = grid.side_num // s
    alpha = Fraction(grid.side_num - k0 * s, s)
    if (k0 - 3) % 2 or k0 < 3 or not 0 < alpha < 1:
        return None, ["side is not 2m + 3 + alpha with 0 < alpha < 1"]
    m = (k0 - 3) // 2
    lo, hi = m * s, grid.side_num - m * s
    if lo not in grid.knots or hi not in grid.knots:
        return None, ["the central interval does not start and end at knots"]
    first, last = grid.knots.index(lo), grid.knots.index(hi)
    if lo + s not in grid.knots:
        return None, ["no knot one unit into the central interval"]
    per = grid.knots.index(lo + s) - first
    # Knots repeat: every knot z of the central interval with z + S inside it has a
    # partner z + S exactly per cells later.
    for c in range(first, last + 1):
        z = grid.knots[c]
        if z + s <= hi and (c + per > last or grid.knots[c + per] != z + s):
            errors.append(f"knot {c} has no partner one unit on")
            break
    # Densities repeat along the central interval in every row, the wall rows included.
    bad = 0
    for row in range(grid.cells):
        for c in range(first, last - per):
            if grid.density(c, row) != grid.density(c + per, row):
                bad += 1
    if bad:
        errors.append(f"{bad} cell pairs one unit apart differ")
    centre = {grid.density(i, j) for i in range(first, last) for j in range(first, last)}
    central = Fraction(centre.pop(), grid.dens_den) if len(centre) == 1 else None
    return Periodic(k0, alpha, m, first, per, last, central), errors


def extended(grid: Grid, p: Periodic, k: int) -> tuple[list[int], list[int]]:
    """Knots and source-cell indices of the board of side k + alpha: h = k - k0 copies of
    the first period inserted before the central interval."""
    h = k - p.k0
    s = grid.scale
    knots = list(grid.knots[: p.first + 1])
    index = list(range(p.first))
    for copy in range(h):
        for c in range(p.first, p.first + p.per):
            index.append(c)
            knots.append(grid.knots[c + 1] + copy * s)
    for c in range(p.first, grid.cells):
        index.append(c)
        knots.append(grid.knots[c + 1] + h * s)
    return knots, index


def periodic_mass(grid: Grid, p: Periodic, k: int) -> dict[str, Fraction | None]:
    knots, index = extended(grid, p, k)
    side = k + p.alpha
    full = mass_of(knots, index, grid)
    reduced = None
    if p.central is not None and p.central >= 1:
        inner = side - 2 * p.depth - 2 * PAD
        if inner > 0:
            reduced = full - (p.central - 1) * inner * inner
    return {"side": side, "unreduced": full, "reduced": reduced}


def marker_note(a: int) -> str:
    table = [
        (0, 0, "no displacement (PERIODIC.md)"),
        (1, 128, "signed central strip (SIGNED.md)"),
        (129, 640, "phase (PHASE_PERIOD.md)"),
        (641, 896, "parallel strips (MULTI.md)"),
        (1000, 1000, "wall cut on the undisplaced board (PADCUT.md)"),
        (1001, 1128, "wall cut over a signed central strip (PADCUT.md)"),
        (1129, 1640, "wall cut over a phase join (PADCUT.md)"),
        (1641, 1896, "wall cut over parallel strips (PADCUT.md)"),
        (2049, 2304, "full crossings (NET.md)"),
        (2305, 2560, "whole crossing interval (frontier/strict/README.md)"),
        (2561, 3072, "tilt-dependent windows (ASYMMETRIC.md)"),
    ]
    for lo, hi, name in table:
        if lo <= a <= hi:
            return name
    return "marker not described in the notes read"


def find_field(folder: Path, index_row: dict[str, str]) -> Path:
    return folder / index_row["main_input"]


def load_csv(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


def survey(folder: Path, best: list[dict[str, str]], index: dict[str, dict[str, str]]):
    """Every grid or field any row of best.csv with a count above 324 points to."""
    out: dict[str, dict[str, object]] = {}
    grids: dict[str, tuple[Grid, Periodic | None]] = {}
    for row in best:
        proof = row["proof"]
        family = proof.split("/")[0]
        if family not in ("period", "micro") or proof in out or int(row["source"]) <= 324:
            continue
        path = find_field(folder, index[proof])
        grid, errors = read_grid(path)
        entry: dict[str, object] = {
            "family": family,
            "file": index[proof]["main_input"],
            "sha256": grid.sha256,
            "format_errors": errors,
        }
        if errors:
            out[proof] = entry
            continue
        own = mass_of(list(grid.knots), list(range(grid.cells)), grid)
        entry.update(
            {
                "side": str(grid.side),
                "cells": grid.cells,
                "aux": grid.aux,
                "mass_own_board": str(own),
                "aux_above_mass": grid.aux > own,
            }
        )
        per = None
        if family == "period":
            per, perrors = periodic_premises(grid)
            entry["periodic_errors"] = perrors
            if per is not None and not perrors:
                entry.update(
                    {
                        "k0": per.k0,
                        "alpha": str(per.alpha),
                        "wall_depth": per.depth,
                        "cells_per_period": per.per,
                        "central_density": None if per.central is None else str(per.central),
                    }
                )
                masses = {}
                for k in range(per.k0, K_MAX + 1):
                    pm = periodic_mass(grid, per, k)
                    masses[str(k)] = {
                        "unreduced": str(pm["unreduced"]),
                        "reduced": None if pm["reduced"] is None else str(pm["reduced"]),
                    }
                entry["mass_by_k"] = masses
                # The mass is a quadratic in h; say so from the first three values and
                # check it on the rest.
                vals = [Fraction(masses[str(k)]["unreduced"]) for k in range(per.k0, K_MAX + 1)]
                if len(vals) >= 3:
                    c2 = (vals[2] - 2 * vals[1] + vals[0]) / 2
                    c1 = vals[1] - vals[0] - c2
                    entry["quadratic_in_h"] = all(
                        vals[0] + c1 * h + c2 * h * h == v for h, v in enumerate(vals)
                    )
                    entry["c1"], entry["c2"] = str(c1), str(c2)
            else:
                per = None
        out[proof] = entry
        grids[proof] = (grid, per)
    return out, grids


def row_check(
    row: dict[str, str], grids: dict[str, tuple[Grid, Periodic | None]]
) -> dict[str, object]:
    n, source, border = int(row["n"]), int(row["source"]), int(row["border"])
    side = Fraction(row["side"])
    proof = row["proof"]
    family = proof.split("/")[0]
    j = math.isqrt(n)
    out: dict[str, object] = {
        "n": n,
        "side": row["side"],
        "family": family,
        "proof": proof,
        "source": source,
        "border": border,
        "transfer_ok": source <= n + (j + border) ** 2 - j * j,
        "kind": "own count"
        if (source, border) == (n, 0)
        else ("deletion" if border == 0 else "borders"),
        "marker": "",
        "note": "",
        "side_decodes": "",
        "mass": "",
        "source_minus_mass": "",
        "arithmetic": "not checked here",
    }
    source_side = side + border
    if proof not in grids:
        out["arithmetic"] = f"family {family}: not read by this program"
        return out
    grid, per = grids[proof]
    if family == "micro":
        own = mass_of(list(grid.knots), list(range(grid.cells)), grid)
        out["mass"] = f"{float(own):.9f}"
        out["source_minus_mass"] = f"{float(source - own):.3e}"
        if source_side == grid.side:
            out["side_decodes"] = "the grid's own side"
            out["arithmetic"] = (
                "mass below the source count" if own < source else "MASS NOT BELOW"
            )
        elif source_side > grid.side:
            out["side_decodes"] = (
                f"grid side + {float(source_side - grid.side):.3e} (extra strip)"
            )
            out["arithmetic"] = (
                "mass below the source count; the wider board is the extra-strip statement"
                if own < source
                else "MASS NOT BELOW"
            )
        else:
            out["side_decodes"] = "BELOW THE GRID SIDE"
        return out
    k, d, a = int(row["k"]), int(row["d"]), int(row["A"])
    out["marker"] = a
    out["note"] = marker_note(a)
    if per is None:
        out["arithmetic"] = "PERIODIC PREMISES FAIL"
        return out
    decoded = k + per.alpha + Fraction(d, grid.scale)
    out["side_decodes"] = "k + alpha + d/S" if decoded == source_side else "DOES NOT DECODE"
    if abs(Fraction(d, grid.scale)) > Fraction(1, 8):
        out["side_decodes"] = "DISPLACEMENT ABOVE 1/8"
    if k < per.k0:
        out["arithmetic"] = "K BELOW THE FIELD"
        return out
    pm = periodic_mass(grid, per, k)
    mass = pm["reduced"] if pm["reduced"] is not None else pm["unreduced"]
    if mass is None:
        raise SystemExit("a periodic board without a mass")
    if d == 0:
        out["mass"] = f"{float(mass):.9f}"
        out["source_minus_mass"] = f"{float(source - mass):.3e}"
        if mass < source:
            out["arithmetic"] = "mass below the source count, by the periodic note alone"
        elif a == 1000:
            out["arithmetic"] = "needs the wall cut: not below with the pad 1.414214"
        else:
            out["arithmetic"] = "MASS NOT BELOW"
    else:
        out["mass"] = ""
        out["source_minus_mass"] = f"{float(source - mass):.3e} at d = 0"
        out["arithmetic"] = (
            "displaced: the mass depends on the extra profile; not computed here"
        )
    return out


def no_join_floor(
    fields: dict[str, dict[str, object]], grids: dict[str, tuple[Grid, Periodic | None]]
) -> list[tuple[Fraction, Fraction, str, int]]:
    """(mass, side, proof, k) of every board this program can weigh with no join."""
    boards: list[tuple[Fraction, Fraction, str, int]] = []
    for proof, (grid, per) in grids.items():
        entry = fields[proof]
        if entry["family"] == "micro":
            boards.append((Fraction(str(entry["mass_own_board"])), grid.side, proof, 0))
        elif per is not None:
            for k in range(per.k0, K_MAX + 1):
                pm = periodic_mass(grid, per, k)
                mass = pm["reduced"] if pm["reduced"] is not None else pm["unreduced"]
                side = pm["side"]
                if mass is None or side is None:
                    raise SystemExit("a periodic board without a mass")
                boards.append((mass, side, proof, k))
    return boards


def main(argv: list[str]) -> int:
    mode, folder = argv[1], Path(argv[2])
    best = load_csv(Path(argv[3]))
    index = {r["proof"]: r for r in load_csv(Path(argv[4]))}
    fields, grids = survey(folder, best, index)
    if mode == "fields":
        Path(argv[5]).write_text(json.dumps(fields, indent=1) + "\n", encoding="utf-8")
        bad = [
            p
            for p, e in fields.items()
            if e["format_errors"]
            or e.get("periodic_errors")
            or not e.get("aux_above_mass", True)
        ]
        sys.stdout.write(json.dumps({"files": len(fields), "with_errors": bad}) + "\n")
        return 1 if bad else 0
    standing = {int(r["n"]): r for r in load_csv(Path(argv[5]))}
    out_csv, out_json = Path(argv[6]), Path(argv[7])
    claimed = claimed_counts()
    by_n = {int(r["n"]): r for r in best}
    boards = no_join_floor(fields, grids)
    rows = []
    for n in claimed:
        rc = row_check(by_n[n], grids)
        registered = Fraction(standing[n]["best_registered"])
        claim = Fraction(by_n[n]["side"])
        ok = [(side, proof, k, mass) for mass, side, proof, k in boards if mass < n]
        # mass < n for a board at count m <= n: the least such m is floor(mass) + 1 <= n.
        side, proof, k, mass = max(ok)
        rc.update(
            {
                "registered_best": standing[n]["best_registered_float"],
                "no_join_side": str(side),
                "no_join_proof": proof,
                "no_join_k": k,
                "no_join_least_count": math.floor(mass) + 1,
                "no_join_gain_over_main": f"{float(side - registered):.9f}",
                "claimed_gain_over_main": f"{float(claim - registered):.9f}",
                "claim_minus_no_join": f"{float(claim - side):.9f}",
            }
        )
        rows.append(rc)
    with out_csv.open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)

    def tally(key: str) -> dict[str, int]:
        return {
            v: sum(1 for r in rows if str(r[key]) == v)
            for v in sorted({str(r[key]) for r in rows})
        }

    above = [r for r in rows if float(str(r["no_join_gain_over_main"])) > 0]
    summary = {
        "rows": len(rows),
        "by_family": tally("family"),
        "by_kind": tally("kind"),
        "transfers_failing": [r["n"] for r in rows if not r["transfer_ok"]],
        "by_note": tally("note"),
        "by_side_decodes": {
            k: v for k, v in tally("side_decodes").items() if "extra strip" not in k
        },
        "micro_rows_with_extra_strip": sum(
            1 for r in rows if "extra strip" in str(r["side_decodes"])
        ),
        "by_arithmetic": tally("arithmetic"),
        "no_join": {
            "counts_above_main": len(above),
            "counts_not_above_main": [r["n"] for r in rows if r not in above],
            "least_gain": min(float(str(r["no_join_gain_over_main"])) for r in rows),
            "median_gain": sorted(float(str(r["no_join_gain_over_main"])) for r in rows)[
                len(rows) // 2
            ],
            "greatest_gain": max(float(str(r["no_join_gain_over_main"])) for r in rows),
            "median_claim_minus_no_join": sorted(
                float(str(r["claim_minus_no_join"])) for r in rows
            )[len(rows) // 2],
            "greatest_claim_minus_no_join": max(
                float(str(r["claim_minus_no_join"])) for r in rows
            ),
            "boards_used": len({(r["no_join_proof"], r["no_join_k"]) for r in rows}),
            "finite_boards_used": sorted({str(r["no_join_proof"]) for r in rows}),
        },
    }
    out_json.write_text(json.dumps(summary, indent=1) + "\n", encoding="utf-8")
    sys.stdout.write(json.dumps(summary, indent=1) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
