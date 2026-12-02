"""Lane r1113: the certificate's side against the bounds other sources state at its count.

Arithmetic only, written after the checker's freeze. It reads tables as their sources
print them and decides no packing: a bound here is a *stated* bound, not a verified one.

    python -I -B r1113_compare.py N SIDE WEB DEWINTER POLKOVSKYI OUT.json

WEB is this repository's ``packing/resources/web``; DEWINTER is a directory holding
``records.csv`` and ``claimed.csv`` of JoostdeWinter/square-packing ``above1000/`` at
cc20a26 (issue 1019), which this repository does not keep in Git; POLKOVSKYI is
``certified_bounds.json`` of Mishapolk/square-packing-records at 17cc2201, the pin of this
repository's packet for issue 732, whose rows above 1024 it does not keep in Git either.

Each source gives a table count -> exact side. The closure starts from the integer grid,
takes every table, and applies three rules until nothing changes, to 10,000:

- deletion: a packing of n + 1 squares holds n, so B[n] <= B[n + 1];
- an upright L-border: a packing of m squares in side S extends to
  m + 2 floor(S) + 1 squares in side S + 1 (floor(S) in the new column, floor(S) + 1 in the
  new row);
- a k by k tiling: B[k^2 m] <= k B[m].
"""

from __future__ import annotations

import csv
import gzip
import io
import json
import os
import sys
import zipfile
from fractions import Fraction as Q
from math import isqrt

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import r1113_reader as reader

LIMIT = 10000


def csv_table(stream, count: str, side: str) -> dict[int, Q]:
    return {int(row[count]): Q(row[side]) for row in csv.DictReader(stream)}


def zipped(path: str, member: str, count: str, side: str) -> dict[int, Q]:
    with zipfile.ZipFile(path) as archive, archive.open(member) as raw:
        return csv_table(io.TextIOWrapper(raw, encoding="utf-8"), count, side)


def plain(path: str, count: str, side: str) -> dict[int, Q]:
    with open(path, newline="", encoding="utf-8") as stream:
        return csv_table(stream, count, side)


def couzo(path: str, pick) -> dict[int, Q]:
    with gzip.open(path, "rt", encoding="utf-8") as stream:
        entries = json.load(stream)["entries"]
    out = {}
    for key, entry in entries.items():
        value = pick(entry)
        if value is not None:
            out[int(key)] = Q(value)
    return out


def sources(web: str, dewinter: str, polkovskyi: str) -> list[tuple[str, str, dict[int, Q]]]:
    karimi = f"{web}/karimi-records-2026-10-31/source"
    strip = f"{web}/karimi-two-strip-2026-10-24/zenodo"
    c43 = f"{web}/couzo-43f666c-2026-10-24/source"
    return [
        ("Karimi filled-end V2.0 (issue 847)", "main: karimi-records-2026-10-31/source/filled_records.csv", plain(f"{karimi}/filled_records.csv", "n", "side_exact")),
        ("Karimi filled-end V1.0", "main: karimi_filled_end_v2.zip, filled_records.csv", zipped(f"{karimi}/karimi_filled_end_v2.zip", "filled_records.csv", "n", "side_exact")),
        ("Karimi two-strip v5 (issue 836)", "main: karimi_two_strip_records_v3_lite.zip, records.csv", zipped(f"{karimi}/karimi_two_strip_records_v3_lite.zip", "records.csv", "n", "new_side_exact")),
        ("Karimi two-strip v2 (issue 799)", "main: karimi-two-strip-2026-10-24/zenodo/zenodo-23628190/records.csv", plain(f"{strip}/zenodo-23628190/records.csv", "n", "new_side_exact")),
        ("Karimi two-strip v1 (issue 799)", "main: karimi-two-strip-2026-10-24/zenodo/zenodo-23624433/records.csv", plain(f"{strip}/zenodo-23624433/records.csv", "n", "new_side_exact")),
        ("Couzo's index at 43f666c, verified", "main: couzo-43f666c-2026-10-24/source/upper_bounds.json.gz", couzo(f"{c43}/upper_bounds.json.gz", lambda e: e.get("verified", {}).get("bound"))),
        ("Couzo's index at 43f666c, reported", "main: couzo-43f666c-2026-10-24/source/upper_bounds.json.gz", couzo(f"{c43}/upper_bounds.json.gz", lambda e: e.get("reported", {}).get("bound"))),
        ("Couzo's index at 43f666c, certified", "main: couzo-43f666c-2026-10-24/source/certified_bounds.json.gz", couzo(f"{c43}/certified_bounds.json.gz", lambda e: e.get("bound"))),
        ("Couzo's index at 43f666c, public", "main: couzo-43f666c-2026-10-24/source/public_bounds.json.gz", couzo(f"{c43}/public_bounds.json.gz", lambda e: e.get("bound"))),
        ("Polkovskyi's index at 17cc2201 (issue 732)", "source at 17cc2201, not in Git on main above 1024", polkovskyi_table(polkovskyi)),
        ("de Winter, issue 1019, claimed.csv", "source at cc20a26, not in Git on main", plain(f"{dewinter}/claimed.csv", "n", "upper_exact")),
        ("de Winter, issue 1019, records.csv", "source at cc20a26, not in Git on main", plain(f"{dewinter}/records.csv", "n", "upper_exact")),
    ]


def polkovskyi_table(path: str) -> dict[int, Q]:
    with open(path, encoding="utf-8") as stream:
        entries = json.load(stream)["entries"]
    return {int(key): Q(entry["bound"]) for key, entry in entries.items()}


def closure(tables: list[tuple[str, dict[int, Q]]]) -> tuple[list[Q], list[str]]:
    best = [Q(0)] + [Q(isqrt(n - 1) + 1) for n in range(1, LIMIT + 1)]
    how = [""] + [f"the integer grid of side {isqrt(n - 1) + 1}" for n in range(1, LIMIT + 1)]
    for label, table in tables:
        for n, side in table.items():
            if 1 <= n <= LIMIT and side < best[n]:
                best[n], how[n] = side, f"{label} at {n}"
    changed = True
    while changed:
        changed = False
        for n in range(LIMIT - 1, 0, -1):
            if best[n + 1] < best[n]:
                best[n], how[n], changed = best[n + 1], how[n + 1] + ", less a square", True
        for m in range(1, LIMIT + 1):
            side = best[m]
            grown = m + 2 * (side.numerator // side.denominator) + 1
            if grown <= LIMIT and side + 1 < best[grown]:
                best[grown], how[grown], changed = side + 1, how[m] + ", plus a border layer", True
            k = 2
            while k * k * m <= LIMIT:
                if k * side < best[k * k * m]:
                    best[k * k * m], how[k * k * m], changed = k * side, how[m] + f", tiled {k} by {k}", True
                k += 1
    return best, how


def squash(text: str) -> str:
    """'x, less a square, less a square' -> 'x, less 2 squares', for reading."""
    parts = text.split(", ")
    out: list[list] = []
    for part in parts:
        if out and out[-1][0] == part:
            out[-1][1] += 1
        else:
            out.append([part, 1])
    return ", ".join(p if c == 1 else f"{p} (x{c})" for p, c in out)


def main(argv: list[str]) -> int:
    n, side, web, dewinter, polkovskyi, dest = int(argv[1]), Q(argv[2]), argv[3], argv[4], argv[5], argv[6]
    loaded = sources(web, dewinter, polkovskyi)
    rows = []
    for label, where, table in loaded:
        direct = table.get(n)
        larger = [(s, m) for m, s in table.items() if m >= n]
        least = min(larger) if larger else None
        rows.append(
            {
                "source": label,
                "read_from": where,
                "counts": len(table),
                "at_n": None if direct is None else str(direct),
                "at_n_display": None if direct is None else reader.decimal(direct, 15),
                "certificate_less_it": None if direct is None else reader.scientific(side - direct),
                "least_at_or_above_n": None if least is None else {"count": least[1], "side": reader.decimal(least[0], 15), "certificate_less_it": reader.scientific(side - least[0])},
            }
        )

    def closed(label: str, keep) -> dict:
        best, how = closure([(lab, table) for lab, _, table in loaded if keep(lab)])
        return {
            "sources": label,
            "bound": str(best[n]),
            "bound_display": reader.decimal(best[n], 15),
            "from": squash(how[n]),
            "certificate_less_it": reader.scientific(side - best[n]),
            "certificate_is_below": side < best[n],
        }

    receipt = {
        "program": "r1113_compare.py",
        "n": n,
        "certificate_side": str(side),
        "certificate_side_display": reader.decimal(side, 15),
        "sources": rows,
        "closures": [
            closed("every source", lambda lab: True),
            closed("every source but de Winter's issue 1019", lambda lab: "de Winter" not in lab),
            closed("de Winter's claimed.csv alone", lambda lab: "claimed.csv" in lab),
            closed("Karimi's tables alone", lambda lab: "Karimi" in lab),
            closed("Couzo's index alone", lambda lab: "Couzo" in lab),
            closed("Polkovskyi's index alone", lambda lab: "Polkovskyi" in lab),
        ],
        "note": "Stated bounds, read from tables; none is decided here. Closure under deletion, upright L-borders and k by k tilings, to 10,000.",
    }
    with open(dest, "w", encoding="ascii") as stream:
        json.dump(receipt, stream, indent=1)
        stream.write("\n")
    for row in rows:
        print(f"{row['source']:42s} {row['at_n_display']}  certificate less it: {row['certificate_less_it']}")
    for item in receipt["closures"]:
        print(f"closure, {item['sources']}: {item['bound_display']} from {item['from']}; certificate less it {item['certificate_less_it']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
