"""Exact arithmetic of the tables and deductions of issue 1513, written by lane-r1513.

It imports nothing of the source. The folder five_and_a_half_dec30 of
JoostdeWinter/square-packing at 7577cdc9 is read as data: the area tables, the periodic
tables (new and historical), SHA256SUMS, prices.csv, family.csv, improvements.csv,
update-counts.csv, update-files.csv and above1000.csv.

What it decides, all with integers and fractions:

1. identity: every line of SHA256SUMS against the file; the 21 files of update-files.csv.
2. every area table: the format PROOF.md states (header n V N S D, reflected knots, widths
   at most one unit, non-negative densities, folded index b(b+1)/2 + a), the total
   M = sum d_ij w_i w_j / (D S^2) over all N^2 cells, M < n, and the value in prices.csv.
3. every periodic table (periodic/ and historical/): the format of engine/periodic/PROOF.md
   Section 3, the depth c, the period identities of Section 2, the masses C, S, P as
   multiples of T, and for every whole number of periods j the cost C + 2jS + j^2 P, the
   first count above it, and the row of prices.csv.
4. family.csv, every row with n >= 50: the cited side squared exceeds n + 11/2 or the row
   is an exact value k + 1; for a row that cites a table of the folder, the table gives
   the cited side at the cited count by the stated periods, borders and extra tiles, with
   the relation (strict for an area table, weak for a periodic one). Rows that cite an
   earlier result are listed by source for r1513_register.py.
5. PROOF.md's table of Theorem 1, update-counts.csv (24 rows) and improvements.csv (26
   rows): each side and each margin from its table.

Usage: r1513_tables.py FOLDER OUT_JSON
"""

from __future__ import annotations

import csv
import hashlib
import json
import math
import re
import sys
from fractions import Fraction
from pathlib import Path
from typing import Any

HALF11 = Fraction(11, 2)


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def dec(x: Fraction, places: int = 12) -> str:
    """A terminating decimal exactly, otherwise the fraction."""
    d = x.denominator
    while d % 2 == 0:
        d //= 2
    while d % 5 == 0:
        d //= 5
    if d != 1:
        return str(x)
    s = f"{x:.{40}f}".rstrip("0").rstrip(".")
    return s


def read_area(path: Path) -> dict[str, Any]:
    lines = path.read_text(encoding="ascii").splitlines()
    if len(lines) != 3:
        raise ValueError("an area table has three lines")
    n, v, cells, s, d = (int(t) for t in lines[0].split())
    z = [int(t) for t in lines[1].split()]
    a = [int(t) for t in lines[2].split()]
    ok = {
        "scales": s == 10**9 and d == 10**10,
        "knot_count": len(z) == cells + 1 and z[0] == 0 and z[-1] == v,
        "increasing_width_at_most_one": all(0 < q - p <= s for p, q in zip(z, z[1:])),
        "reflected": all(p + q == v for p, q in zip(z, reversed(z))),
    }
    f = (cells + 1) // 2
    ok["density_count"] = len(a) == f * (f + 1) // 2
    ok["nonnegative"] = min(a) >= 0
    fold = [min(i, cells - 1 - i) for i in range(cells)]
    width = [q - p for p, q in zip(z, z[1:])]
    total = 0
    for i in range(cells):
        fi = fold[i]
        row = 0
        for j in range(cells):
            fj = fold[j]
            lo, hi = (fi, fj) if fi <= fj else (fj, fi)
            row += a[hi * (hi + 1) // 2 + lo] * width[j]
        total += row * width[i]
    mass = Fraction(total, d * s * s)
    side = Fraction(v, s)
    return {
        "n": n,
        "side": side,
        "cells_per_side": cells,
        "mass": mass,
        "checks": ok,
        "max_density": Fraction(max(a), d),
        "zero_orbits": sum(1 for t in a if t == 0),
        "orbits": len(a),
    }


def read_periodic(path: Path) -> dict[str, Any]:
    """The witness format of engine/periodic/PROOF.md, Section 3, and its masses."""
    g_unit, d_unit = 10**9, 2**24
    lines = path.read_text(encoding="ascii").splitlines()
    g, side, t, k, h = (int(x) for x in lines[0].split())
    knots = [int(x) for x in lines[1].split()]
    heights = [int(x) for x in lines[2].split()]
    a, b = (k + 1) // 2, (h + 1) // 2
    cells = [[int(x) for x in row.split()] for row in lines[3 : 3 + a]]
    lin = [[int(x) for x in row.split()] for row in lines[3 + a :]]
    ok = {
        "header": g == g_unit and t > 0 and len(knots) == k + 1 and len(heights) == h,
        "line_count": len(lines) == 3 + a + b,
        "knots": knots[0] == 0
        and knots[-1] == side
        and all(p < q for p, q in zip(knots, knots[1:]))
        and all(p + q == side for p, q in zip(knots, reversed(knots))),
        "heights": (not heights or heights[0] >= 0)
        and all(p < q for p, q in zip(heights, heights[1:]))
        and all(p + q == side for p, q in zip(heights, reversed(heights))),
        "shapes": all(len(r) == a - i for i, r in enumerate(cells)) and all(len(r) == a for r in lin),
        "nonnegative": min(min(r) for r in cells + lin) >= 0,
    }
    fold = [min(i, k - 1 - i) for i in range(k)]
    dens = [[cells[min(p, q)][abs(p - q)] for q in fold] for p in fold]
    lines_d = [[lin[min(i, h - 1 - i)][q] for q in fold] for i in range(h)]
    # the largest whole c with side >= 2c + 1 + sqrt 2
    c = 0
    while (side - 2 * (c + g_unit) - g_unit) >= 0 and (side - 2 * (c + g_unit) - g_unit) ** 2 >= 2 * g_unit**2:
        c += g_unit
    index = {x: i for i, x in enumerate(knots)}
    period = {"depth_c": c // g_unit}
    period["room"] = c >= g_unit and (side - 2 * c - g_unit) ** 2 >= 2 * g_unit**2
    period["knots_at_c"] = all(x in index for x in (c, side - c, c + g_unit, side - c - g_unit))
    inside = [x for x in knots if c <= x <= side - c]
    period["knots_repeat"] = all(x + g_unit in index for x in inside if x + g_unit <= side - c) and all(
        x - g_unit in index for x in inside if x - g_unit >= c
    )
    repeats = False
    if period["knots_at_c"]:
        first, last = index[c], index[side - c - g_unit]
        step = index[c + g_unit] - first
        repeats = all(r[j] == r[j + step] for r in dens + lines_d for j in range(first, last))
        # the knots of one period are the knots of the next
        repeats = repeats and all(knots[j + step] - knots[j] == g_unit for j in range(first, last + 1))
        live = {y: lines_d[i] for i, y in enumerate(heights) if any(lines_d[i])}
        for y, row in live.items():
            if c <= y <= side - c:
                if y + g_unit <= side - c and live.get(y + g_unit) != row:
                    repeats = False
                if y - g_unit >= c and live.get(y - g_unit) != row:
                    repeats = False
    period["densities_repeat"] = repeats

    def weight(x0: int, x1: int, y0: int, y1: int) -> int:
        """Weight with x in [x0, x1) and y in [y0, y1), in units of 1/(D G^2)."""
        xs = [max(0, min(q, x1) - max(p, x0)) for p, q in zip(knots, knots[1:])]
        ys = [max(0, min(q, y1) - max(p, y0)) for p, q in zip(knots, knots[1:])]
        total = 0
        for yy, row in zip(ys, dens):
            if yy:
                total += yy * sum(v * xx for v, xx in zip(row, xs))
        for y, row in zip(heights, lines_d):
            if y0 <= y < y1:  # the horizontal line at height y
                total += d_unit * sum(v * xx for v, xx in zip(row, xs))
            if x0 <= y < x1:  # the vertical line x = y
                total += d_unit * sum(v * yy for v, yy in zip(row, ys))
        return total

    unit = d_unit * g_unit * t
    whole = Fraction(weight(0, side + 1, 0, side + 1), unit)
    strip = Fraction(weight(c, c + g_unit, 0, side + 1), unit)
    cell = Fraction(weight(c, c + g_unit, c, c + g_unit), unit)
    line_mass = sum(sum(v * (q - p) for v, p, q in zip(row, knots, knots[1:])) for row in lines_d)
    return {
        "side": Fraction(side, g_unit),
        "T": t,
        "intervals": k,
        "heights": h,
        "live_lines": sum(1 for r in lines_d if any(r)),
        "checks": ok,
        "period": period,
        "C": whole,
        "S": strip,
        "P": cell,
        "line_share_of_C": Fraction(2 * line_mass * d_unit, unit) / whole,
    }


def main(argv: list[str]) -> int:  # noqa: C901, PLR0912, PLR0915
    folder, out_path = Path(argv[1]), Path(argv[2])
    report: dict[str, Any] = {}
    problems: list[str] = []

    # 1. identity
    listed = {}
    for row in (folder / "SHA256SUMS").read_text(encoding="ascii").splitlines():
        digest, name = row.split("  ", 1)
        listed[name] = digest
    bad = [name for name, digest in listed.items() if sha(folder / name) != digest]
    on_disk = {p.relative_to(folder).as_posix() for p in folder.rglob("*") if p.is_file()}
    report["identity"] = {
        "sha256sums_lines": len(listed),
        "mismatches": bad,
        "files_in_folder": len(on_disk),
        "files_not_listed": sorted(on_disk - set(listed)),
    }
    if bad:
        problems.append(f"SHA256SUMS mismatches: {bad}")
    with (folder / "update-files.csv").open(newline="", encoding="ascii") as stream:
        new_files = [r["proof_input"] for r in csv.DictReader(stream)]
    report["new_files"] = new_files

    prices: dict[tuple[str, int], dict[str, str]] = {}
    with (folder / "prices.csv").open(newline="", encoding="ascii") as stream:
        for r in csv.DictReader(stream):
            prices[(r["file"], int(r["inserted_periods"]))] = r

    # 2. area tables
    areas: dict[str, dict[str, Any]] = {}
    for path in sorted((folder / "area").glob("*.txt")):
        name = f"area/{path.name}"
        t = read_area(path)
        label = re.fullmatch(r"A-(\d+)-([\d.]+)\.txt", path.name)
        price = prices.get((name, 0))
        t["label_agrees"] = bool(label) and int(label[1]) == t["n"] and Fraction(label[2]) == t["side"]
        t["below_n"] = 0 < t["mass"] < t["n"]
        t["prices_csv_agrees"] = bool(price) and Fraction(price["total_cost"]) == t["mass"] and (
            Fraction(price["strict_mass_slack"]) == t["n"] - t["mass"]
        )
        t["sha256"] = sha(path)
        t["new"] = name in new_files
        if not (all(t["checks"].values()) and t["label_agrees"] and t["below_n"] and t["prices_csv_agrees"]):
            problems.append(f"area table {name}")
        areas[name] = t

    # 3. periodic tables
    periodic: dict[str, dict[str, Any]] = {}
    costs: dict[tuple[str, int], tuple[int, Fraction, Fraction]] = {}
    for kind in ("periodic", "historical"):
        for path in sorted((folder / kind).glob("*.txt")):
            name = f"{kind}/{path.name}"
            t = read_periodic(path)
            t["sha256"] = sha(path)
            t["new"] = name in new_files
            if kind == "periodic":
                label = re.fullmatch(r"W-([\d.]+)-([0-9a-f]{6})\.txt", path.name)
                t["label_agrees"] = bool(label) and Fraction(label[1]) == t["side"] and label[2] == t["sha256"][:6]
            else:
                t["label_agrees"] = Fraction(path.stem) == t["side"]
            floor_side = math.floor(t["side"])
            rows = []
            agree = True
            for j in range(32 - floor_side):
                cost = t["C"] + 2 * j * t["S"] + j * j * t["P"]
                first = math.floor(cost) + 1
                costs[(name, j)] = (first, t["side"] + j, cost)
                price = prices.get((name, j))
                in_row = first < (floor_side + j + 1) ** 2
                if price is None:
                    if in_row:
                        agree = False
                else:
                    agree = agree and (
                        Fraction(price["total_cost"]) == cost
                        and int(price["first_n"]) == first
                        and Fraction(price["tested_side"]) == t["side"] + j
                        and Fraction(price["C"]) == t["C"]
                        and Fraction(price["S"]) == t["S"]
                        and Fraction(price["P"]) == t["P"]
                        and Fraction(price["strict_mass_slack"]) == first - cost
                    )
                rows.append({"j": j, "side": t["side"] + j, "first_n": first, "slack": first - cost})
            t["periods"] = rows
            t["prices_csv_agrees"] = agree
            sound = all(t["checks"].values()) and t["label_agrees"] and agree
            repeating = all(v for k2, v in t["period"].items() if k2 != "depth_c")
            t["period_identities_hold"] = repeating
            if not sound or (kind == "periodic" and not repeating):
                problems.append(f"periodic table {name}")
            periodic[name] = t
    report["prices_csv_rows"] = len(prices)
    report["prices_csv_rows_not_rebuilt"] = sorted(
        f"{k[0]}@{k[1]}" for k in prices if k[0] not in areas and k not in costs
    )

    # 4. family.csv
    with (folder / "family.csv").open(newline="", encoding="ascii") as stream:
        family = [r for r in csv.DictReader(stream) if int(r["n"]) >= 50]
    by_source: dict[str, list[int]] = {}
    family_fail: list[str] = []
    cited: list[dict[str, Any]] = []
    seen = set()
    for r in family:
        n, k = int(r["n"]), int(r["k"])
        seen.add(n)
        src, rel = r["proof_input"], r["relation"]
        squared = Fraction(r["lower_side_squared"])
        text = r["lower_side"]
        exact_grid = rel == "=" and squared == (k + 1) ** 2
        if not (math.isqrt(n) == k and k * k < n < (k + 1) ** 2):
            family_fail.append(f"{n}: row index")
        if not exact_grid and not squared > n + HALF11:
            family_fail.append(f"{n}: squared side {squared} does not exceed n + 11/2")
        if squared > (k + 1) ** 2:
            family_fail.append(f"{n}: side above the grid")
        if src.split("/")[0] in ("area", "periodic", "historical"):
            side = Fraction(text)
            first, j, borders, extra = int(r["first_n"]), int(r["periods"]), int(r["borders"]), int(r["extra_tiles_by_monotonicity"])
            if squared != side * side:
                family_fail.append(f"{n}: squared side")
            if src.startswith("area/"):
                t = areas[src]
                got = (t["n"], t["side"]) if j == 0 else None
                strict = True
            else:
                c = costs.get((src, j))
                got = (c[0], c[1]) if c and c[2] < c[0] else None
                strict = False
                if j > 0 and not periodic[src]["period_identities_hold"]:
                    family_fail.append(f"{n}: {src} does not repeat")
            if got is None or got[0] != first:
                family_fail.append(f"{n}: {src} at {j} periods gives {got}, not count {first}")
                continue
            top = math.floor(got[1])
            landed = first - top * top + (top - borders) ** 2
            if not (
                top * top < first < (top + 1) ** 2
                and got[1] - borders == side
                and top - borders == k
                and landed + extra == n
                and extra >= 0
                and borders >= 0
                and (rel == ">") == strict
                and rel in (">", ">=")
            ):
                family_fail.append(f"{n}: transfer from {src}")
            by_source.setdefault(src.split("/")[0], []).append(n)
        else:
            by_source.setdefault(src, []).append(n)
            cited.append({"n": n, "k": k, "relation": rel, "side": text, "squared": str(squared), "source": src})
    nonsquares = [n for n in range(50, 1024) if math.isqrt(n) ** 2 != n]
    report["family"] = {
        "rows_n_at_least_50": len(family),
        "nonsquares_50_to_1023": len(nonsquares),
        "all_present_once": sorted(seen) == nonsquares and len(family) == len(nonsquares),
        "failures": family_fail,
        "counts_by_source": {k2: len(v) for k2, v in sorted(by_source.items())},
        "rows_by_k_and_source": {
            str(k): {
                s: sum(1 for n in v if math.isqrt(n) == k) for s, v in sorted(by_source.items()) if any(math.isqrt(n) == k for n in v)
            }
            for k in range(7, 32)
        },
    }
    if family_fail or not report["family"]["all_present_once"]:
        problems.append("family.csv")
    report["family_cited_rows"] = cited

    # 5. Theorem 1, update-counts.csv, improvements.csv
    theorem1 = []
    for k in [7, *range(21, 32)]:
        n = k * k + 1
        hits = [(name, t) for name, t in areas.items() if t["n"] == n]
        if len(hits) != 1:
            problems.append(f"Theorem 1: tables for {n}: {len(hits)}")
            continue
        name, t = hits[0]
        gap = t["side"] ** 2 - k * k - Fraction(13, 2)
        theorem1.append({
            "k": k, "n": n, "table": name, "new": t["new"], "side": dec(t["side"]),
            "side_squared_minus_k2_minus_13_2": dec(gap), "positive": gap > 0,
            "n_minus_mass": f"{float(n - t['mass']):.6e}",
        })
        if gap <= 0 or not (k < t["side"] < k + 1):
            problems.append(f"Theorem 1 row {k}")
    proof = (folder / "PROOF.md").read_text(encoding="utf-8")
    stated = {
        int(m[1]): (int(m[2]), Fraction(m[3]), Fraction(m[4]), m[5])
        for m in re.finditer(r"^\| (\d+) \| (\d+) \| ([\d.]+) \| ([\d.]+) \| (additional|#1501) \|$", proof, re.M)
    }
    t1_agree = len(stated) == 12 and all(
        stated.get(r["k"], (0, 0, 0, ""))[:3] == (r["n"], Fraction(r["side"]), Fraction(r["side_squared_minus_k2_minus_13_2"]))
        and (stated[r["k"]][3] == "additional") == r["new"]
        for r in theorem1
    )
    report["theorem_1"] = {"rows": theorem1, "proof_md_table_agrees": t1_agree}
    if not t1_agree:
        problems.append("PROOF.md Theorem 1 table")

    def from_table(src: str, n: int, side: Fraction, rel: str, j: int | None) -> bool:
        if src.startswith("area/"):
            t = areas[src]
            return t["n"] == n and t["side"] == side and rel == ">" and t["below_n"]
        hits = [jj for (name, jj), c in costs.items() if name == src and c[0] == n and c[1] == side and c[2] < n]
        return rel == ">=" and bool(hits) and (j is None or j in hits) and periodic[src]["period_identities_hold"]

    with (folder / "update-counts.csv").open(newline="", encoding="ascii") as stream:
        update = list(csv.DictReader(stream))
    update_rows = []
    for r in update:
        n, side = int(r["n"]), Fraction(r["new_test_side"])
        margin = side * side - n - HALF11
        ok = (
            from_table(r["proof_input"], n, side, r["relation_after"], None)
            and margin == Fraction(r["squared_margin_above_n_plus_5.5"])
            and margin > 0
            and r["proof_input"] in new_files
        )
        update_rows.append({"n": n, "relation": r["relation_after"], "side": r["new_test_side"],
                            "table": r["proof_input"], "margin": dec(margin), "holds": ok})
        if not ok:
            problems.append(f"update-counts.csv row {n}")
    report["update_counts"] = update_rows
    with (folder / "improvements.csv").open(newline="", encoding="ascii") as stream:
        improvements = list(csv.DictReader(stream))
    improvement_rows = []
    for r in improvements:
        n, side = int(r["n"]), Fraction(r["test_side"])
        j = int(r["periods"])
        ok = (
            from_table(r["proof_input"], n, side, r["relation"], j)
            and int(r["first_n"]) == n
            and int(r["borders"]) == 0
            and int(r["extra_tiles"]) == 0
            and side - Fraction(r["prior_side"]) == Fraction(r["gain_over_prior"])
            and r["proof_input"] in new_files
        )
        slack = (n - areas[r["proof_input"]]["mass"]) if r["proof_input"].startswith("area/") else (n - costs[(r["proof_input"], j)][2])
        improvement_rows.append({
            "n": n, "relation": r["relation"], "side": r["test_side"], "table": r["proof_input"],
            "periods": j, "n_minus_mass": f"{float(slack):.6e}", "author_prior": r["prior_side"],
            "author_prior_source": r["prior_source"], "gain_over_author_prior": r["gain_over_prior"],
            "side_squared_minus_n_minus_11_2": dec(side * side - n - HALF11), "holds": ok,
        })
        if not ok:
            problems.append(f"improvements.csv row {n}")
    gains = [Fraction(r["gain_over_prior"]) for r in improvements]
    report["improvements"] = {
        "rows": improvement_rows, "count": len(improvement_rows),
        "least_gain": dec(min(gains)), "largest_gain": dec(max(gains)),
        "tables_used": sorted({r["proof_input"] for r in improvements}),
        "tables_used_equal_the_21_new": sorted({r["proof_input"] for r in improvements}) == sorted(new_files),
    }

    # 6. the extensions past 1000
    with (folder / "above1000.csv").open(newline="", encoding="ascii") as stream:
        above = list(csv.DictReader(stream))
    above_rows = []
    for r in above:
        n, src, j = int(r["n"]), r["base_table"], int(r["j"])
        c = costs.get((src, j))
        ok = bool(c) and j == 15 and c[1] == Fraction(r["side"]) and c[2] == Fraction(r["total_mass"]) and c[2] < n and (
            c[1] ** 2 - n - HALF11 == Fraction(r["squared_margin_above_n_plus_5.5"]) > 0
        ) and periodic[src]["period_identities_hold"] and c[0] <= n
        above_rows.append({"n": n, "table": src, "side": r["side"], "first_n_of_cover": c[0] if c else None,
                           "n_minus_mass": f"{float(n - c[2]):.6e}" if c else None, "holds": ok})
        if not ok:
            problems.append(f"above1000.csv row {n}")
    report["above_1000"] = above_rows

    def plain(obj: Any) -> Any:
        if isinstance(obj, Fraction):
            return dec(obj)
        if isinstance(obj, dict):
            return {str(k): plain(v) for k, v in obj.items()}
        if isinstance(obj, (list, tuple)):
            return [plain(v) for v in obj]
        return obj

    for t in areas.values():
        t["n_minus_mass"] = f"{float(t['n'] - t['mass']):.6e}"
        t["mass"] = str(t["mass"])
    for t in periodic.values():
        for key in ("C", "S", "P"):
            t[key] = str(t[key])
        t["line_share_of_C"] = f"{float(t['line_share_of_C']):.6f}"
        for row in t["periods"]:
            row["slack"] = f"{float(row['slack']):.6e}"
    report["area_tables"] = areas
    report["periodic_tables"] = {k: v for k, v in periodic.items() if k.startswith("periodic/")}
    report["historical_tables"] = {
        k: {"side": v["side"], "sha256": v["sha256"], "checks_hold": all(v["checks"].values()),
            "period_identities_hold": v["period_identities_hold"], "prices_csv_agrees": v["prices_csv_agrees"],
            "depth_c": v["period"]["depth_c"]}
        for k, v in periodic.items() if k.startswith("historical/")
    }
    report["problems"] = problems
    out_path.write_text(json.dumps(plain(report), indent=1) + "\n", encoding="utf-8")

    say = [f"issue 1513, tables and deductions, lane-r1513; folder digest lines {len(listed)}, mismatches {len(bad)}"]
    say.append(f"area tables {len(areas)} ({sum(1 for t in areas.values() if t['new'])} new): all below n and equal to prices.csv: "
               f"{all(t['below_n'] and t['prices_csv_agrees'] for t in areas.values())}")
    for name, t in areas.items():
        say.append(f"  {name}{' NEW' if t['new'] else ''}: N {t['cells_per_side']}, n - M = {t['n_minus_mass']}")
    new_per = report["periodic_tables"]
    say.append(f"periodic tables {len(new_per)} new, {len(report['historical_tables'])} historical; "
               f"period identities hold in all new: {all(t['period_identities_hold'] for t in new_per.values())}; "
               f"historical without them: {[k for k, v in report['historical_tables'].items() if not v['period_identities_hold']]}")
    for name, t in new_per.items():
        say.append(f"  {name}: T {t['T']}, depth {t['period']['depth_c']}, lines {t['live_lines']}/{t['heights']}, "
                   f"line share of C {t['line_share_of_C']}")
    say.append(f"prices.csv rows {len(prices)}; rows not rebuilt {len(report['prices_csv_rows_not_rebuilt'])}")
    fam = report["family"]
    say.append(f"family.csv rows n >= 50: {fam['rows_n_at_least_50']} of {fam['nonsquares_50_to_1023']} nonsquares, "
               f"each once: {fam['all_present_once']}; failures: {fam['failures'] or 'none'}")
    say.append(f"  by source: {fam['counts_by_source']}")
    say.append(f"Theorem 1 rows {len(theorem1)}, all positive, PROOF.md agrees: {t1_agree}")
    say.append(f"update-counts.csv rows {len(update_rows)}, all hold: {all(r['holds'] for r in update_rows)}")
    imp = report["improvements"]
    say.append(f"improvements.csv rows {imp['count']}, all hold: {all(r['holds'] for r in improvement_rows)}; gains "
               f"{imp['least_gain']} to {imp['largest_gain']}; tables used are the 21 new: {imp['tables_used_equal_the_21_new']}")
    say.append(f"above1000.csv rows {len(above_rows)}, all hold: {all(r['holds'] for r in above_rows)}")
    say.append(f"problems: {problems or 'none'}")
    sys.stdout.write("\n".join(say) + "\n")
    return 1 if problems else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
