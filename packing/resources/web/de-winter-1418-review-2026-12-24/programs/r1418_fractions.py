#!/usr/bin/env python3
"""Coincidences of fractional parts between the new sides and sides on record.

Written by lane-r1418 before any program of the source of issue 1418 was opened, to the
plan's "The coincidences". It reads this lane's Route 2 receipts for the exact new
sides, the partition's manifest for the standing sides, and the summaries of the reviews
of issues 1362, 1369, 1390 and 1395 for the sides they recorded. For each new side it
lists every side on record, at any count, whose fractional part is within TOLERANCE of
the new side's (the new sides among themselves included), and it computes exactly the
differences subjects.json names. Sides are exact rationals except an algebraic standing
side, which the manifest gives in binary64. It decides nothing.

    python3 -I r1418_fractions.py SUBJECTS OUT_DIR MANIFEST PACKETS_DIR OUT.json
"""

from __future__ import annotations

import json
import sys
from fractions import Fraction
from pathlib import Path
from typing import Any

F = Fraction
TOLERANCE = F(1, 10**6)


def decimal(value: F, places: int) -> str:
    sign = "-" if value < 0 else ""
    value = abs(value)
    scaled = value.numerator * 10**places // value.denominator
    whole, part = divmod(scaled, 10**places)
    return f"{sign}{whole}.{part:0{places}d}"


def frac(value: F) -> F:
    return value - (value.numerator // value.denominator)


def circular(a: F, b: F) -> F:
    d = abs(frac(a) - frac(b))
    return min(d, 1 - d)


def recorded(packets: Path) -> list[tuple[str, int, F]]:
    out: list[tuple[str, int, F]] = []
    summary = json.loads(
        (packets / "de-winter-1358-1362-review-2026-12-23/out/SUMMARY.json").read_text()
    )
    rows = next(
        v for v in summary.values() if isinstance(v, list) and v and isinstance(v[0], dict)
    )
    out += [(f"issue {r['issue']}", r["n"], F(r["side_exact"])) for r in rows]
    for name in (
        "upper-bounds-1359-1372-review-2026-12-23",
        "cubres-1390-review-2026-12-23",
        "de-winter-1395-review-2026-12-23",
    ):
        summary = json.loads((packets / name / "out/summary.json").read_text())
        rows = summary if isinstance(summary, list) else summary["rows"]
        out += [(f"issue {r['issue']}", r["n"], F(r["side"])) for r in rows]
    return out


def main() -> int:
    subjects_path, out_dir, manifest_path, packets, target = (Path(a) for a in sys.argv[1:6])
    spec = json.loads(subjects_path.read_text(encoding="utf-8"))
    new: dict[int, F] = {}
    for subject in spec["subjects"]:
        n = subject["n"]
        receipt = json.loads((out_dir / f"route2-cleanroom-n{n:04d}.json").read_text())
        new[n] = F(receipt["pin"]["side"])
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    standing: dict[int, tuple[F, bool]] = {}
    for entry in manifest["entries"]:
        exact = entry.get("kind") == "rational" and bool(entry.get("side_exact"))
        side = F(entry["side_exact"]) if exact else F(entry["side_float"])
        standing[entry["n"]] = (side, exact)
    pool: list[tuple[str, int, F, bool]] = [
        ("standing", n, side, exact) for n, (side, exact) in sorted(standing.items())
    ]
    pool += [(label, n, side, True) for label, n, side in recorded(packets)]
    pool += [("issue 1418", n, side, True) for n, side in sorted(new.items())]

    matches: dict[str, list[dict[str, Any]]] = {}
    for n, side in sorted(new.items()):
        rows = []
        for label, m, other, exact in pool:
            if label == "issue 1418" and m == n:
                continue
            distance = circular(side, other)
            if distance <= TOLERANCE:
                whole = round(side - other)
                rows.append(
                    {
                        "record": label,
                        "count": m,
                        "count_difference": n - m,
                        "its_side_decimal_20": decimal(other, 20),
                        "its_side_exact": exact,
                        "whole_shift": whole,
                        "new_side_less_its_side_less_shift": str(side - other - whole)
                        if exact
                        else None,
                        "new_side_less_its_side_less_shift_decimal_24": decimal(
                            side - other - whole, 24
                        ),
                    }
                )
        matches[str(n)] = rows

    named = []
    for item in spec["coincidences"]:
        larger, smaller, shift = item["larger"], item["smaller"], item["shift"]
        text = item["smaller_side"]
        if text == "new":
            small, exact = new[smaller], True
        elif text == "standing":
            small, exact = standing[smaller]
        else:
            small, exact = F(text.rsplit(", ", 1)[1]), True
        difference = new[larger] - shift - small
        named.append(
            {
                **item,
                "larger_side_decimal_24": decimal(new[larger], 24),
                "smaller_side_decimal_24": decimal(small, 24),
                "smaller_side_exact": exact,
                "larger_less_shift_less_smaller": str(difference) if exact else None,
                "larger_less_shift_less_smaller_decimal_30": decimal(difference, 30),
                "larger_minus_shift_is_below_smaller": difference < 0,
            }
        )
    payload = {
        "program": "r1418_fractions.py",
        "python": sys.version.split()[0],
        "tolerance": "1e-6",
        "pool_size": len(pool),
        "new_sides_decimal_30": {str(n): decimal(s, 30) for n, s in sorted(new.items())},
        "fractional_part_matches": matches,
        "named_coincidences": named,
    }
    target.write_text(json.dumps(payload, indent=1) + "\n", encoding="utf-8")
    for n, rows in matches.items():
        for r in rows:
            sys.stdout.write(
                f"{n}: {r['record']} at {r['count']} shift {r['whole_shift']} "
                f"diff {r['new_side_less_its_side_less_shift_decimal_24']}\n"
            )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
