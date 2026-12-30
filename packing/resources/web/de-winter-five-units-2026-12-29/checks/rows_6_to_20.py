"""Rows 6 <= k <= 20 of jlevy/squares#1501 against the record's verified sources alone.

Written for the review of PR 1503 (review C, C1): does the record already settle the
five-unit statement at the 390 nonsquares from 37 to 440, without Karakuş's unregistered
paper? Every source is read as data, restricted to a verified rung (V2 or V3) and, for a
register entry, to its own scope.n_values:

* the case records' verified_lower_bound lanes (frontier/n-NNN.md, n <= 324), the exact
  form read as a fraction, weak; where it does not parse, the decimal less 1e-9;
* each V2 or V3 entry's stated lower bounds (devtools.check_standing.stated_bounds), weak;
* each V2 or V3 optimality entry whose headline states a family s(k^2 - d) = k, at each
  count n of its scope with n + d a square, the value sqrt(n + d), weak;
* T-454's per-count values (V3/C3) from the copy of de Winter's Public-comparison.csv at
  370c42de that karakus-1494-1446-intake-2026-12-29/inputs/ retains, with their relation;
* G-006, s(n) >= s(n - 1), and G-007's border step s(n) >= s(n + 2k + 1) - 1 with
  k = floor(sqrt n), strictness carried, to a fixpoint over 2..1200.

At each nonsquare n from 37 to 440, K = floor(sqrt n) + 1, it asks whether the held bound
v settles the strict form (v >= K, or v^2 > n + 5, or v^2 = n + 5 with v strict), how v
stands to the side family.csv cites, and which source supplies v. As a control it
closes the same sources without the case records' lanes, which must leave counts
unsettled; it exits 1 if the control settles everything.

Usage, from packing/ of a checkout:
  .venv/bin/python -I PROGRAM . FAMILY_CSV T454_CSV OUT_TXT
with FAMILY_CSV the packet's square-packing/five_units_dec29/family.csv and T454_CSV
resources/web/karakus-1494-1446-intake-2026-12-29/inputs/
de-winter-370c42de-lower_bounds_dec19_area-Public-comparison.csv; it writes OUT_TXT,
prints its summary and exits 1 if any count is left unsettled or the control is not
refused.
"""

from __future__ import annotations

import csv
import math
import re
import sys
from collections import Counter
from fractions import Fraction
from pathlib import Path
from typing import Any

TOP = 1200
VERIFIED = {"V2", "V3"}
#: The results registered for #1501, left out of "the record".
UNDER_COMPARISON = {"T-591", "T-592"}
FAMILY = re.compile("s\\(k\u00b2 \u2212 (\\d+)\\) = k")  # s(k^2 - d) = k as headlines write it

Held = tuple[Fraction, bool, str]


def better(a: Held, b: Held | None) -> bool:
    """A larger value, or the same value strict where the other is weak."""
    return b is None or a[0] > b[0] or (a[0] == b[0] and a[1] and not b[1])


def close(own: dict[int, list[Held]]) -> dict[int, Held | None]:
    """The best held bound at each count, closed under G-006 and G-007 to a fixpoint."""
    held: dict[int, Held | None] = {}
    for n in range(1, TOP + 1):
        best = None
        for item in own[n]:
            if better(item, best):
                best = item
        held[n] = best
    changed = True
    while changed:
        changed = False
        for n in range(2, TOP + 1):
            below = held[n - 1]
            if below is not None and better(below, held[n]):
                how = (
                    below[2]
                    if below[2].endswith("(G-006)")
                    else f"{below[2]} at {n - 1} (G-006)"
                )
                held[n] = (below[0], below[1], how)
                changed = True
        for n in range(2, TOP + 1):
            target = n + 2 * math.isqrt(n) + 1
            above = held[target] if target <= TOP else None
            if above is not None:
                step = (above[0] - 1, above[1], f"{above[2]} at {target} (G-007)")
                if better(step, held[n]):
                    held[n] = step
                    changed = True
    return held


def settles(held: Held | None, n: int, k: int) -> bool:
    """Whether a held bound gives the strict form at n in row k."""
    value, strict, _ = held or (Fraction(0), False, "none")
    square = value * value
    return value >= k + 1 or square > n + 5 or (square == n + 5 and strict)


ROWS = [(k, k * k + m) for k in range(6, 21) for m in range(1, 2 * k + 1)]


def main() -> int:
    packing = Path(sys.argv[1]).resolve()
    sys.path[:0] = [str(packing), str(packing / "src")]
    from devtools import check_standing  # noqa: PLC0415
    from sqpack.yamlio import safe_load  # noqa: PLC0415

    results = safe_load((packing / "frontier/results.yaml").read_text(encoding="utf-8"))
    by = {r["id"]: r for r in results["results"]}
    own: dict[int, list[Held]] = {n: [] for n in range(1, TOP + 1)}
    fallbacks = []
    for n in range(2, 325):
        path = packing / f"frontier/n-{n:03d}.md"
        front: Any = safe_load(path.read_text(encoding="utf-8").split("---\n", 2)[1])
        lane = front["packing"].get("verified_lower_bound") or {}
        try:
            value = Fraction(str(lane.get("exact_form")))
        except ValueError, TypeError:
            if lane.get("value") is None:
                continue
            value = Fraction(str(lane["value"])) - Fraction(1, 10**9)
            fallbacks.append(n)
        own[n].append((value, False, f"n-{n:03d}.md verified lane"))
    for rid, record in by.items():
        if rid in UNDER_COMPARISON or record.get("verification") not in VERIFIED:
            continue
        scope = set((record.get("scope") or {}).get("n_values") or [])
        try:
            stated = check_standing.stated_bounds(record)
        except KeyError, ValueError, TypeError:
            stated = {}
        for (n, direction), bound in stated.items():
            if direction == "lower" and n in scope and n <= TOP:
                own[n].append((bound.value, False, f"{rid} stated"))
        if record.get("kind") == "optimality":
            for d in (int(x) for x in FAMILY.findall(str(record.get("headline") or ""))):
                for n in scope:
                    root = math.isqrt(n + d)
                    if root * root == n + d and n <= TOP:
                        own[n].append((Fraction(root), False, f"{rid} s(k^2 - {d}) = k"))
    t454 = set(by["T-454"]["scope"]["n_values"])
    with Path(sys.argv[3]).open(encoding="utf-8") as stream:
        for row in csv.DictReader(stream):
            n = int(row["n"])
            if n in t454:
                strict = row["relation"] == ">"
                own[n].append((Fraction(row["lower_bound"]), strict, "T-454 (370c42de)"))

    held = close(own)
    without_lanes = close(
        {
            n: [item for item in items if not item[2].startswith("n-")]
            for n, items in own.items()
        }
    )
    control = [n for k, n in ROWS if not settles(without_lanes[n], n, k)]

    with Path(sys.argv[2]).open(encoding="utf-8-sig", newline="") as stream:
        family = {int(row["n"]): row for row in csv.DictReader(stream)}
    lines, unsettled, below_side, equal_weak = [], [], [], []
    holders: Counter[str] = Counter()
    inputs: Counter[str] = Counter()
    for k, n in ROWS:
        value, strict, how = held[n] or (Fraction(0), False, "none")
        square = value * value
        settled = settles(held[n], n, k)
        row = family[n]
        exact = row["relation"] == "="
        side_squared = Fraction((k + 1) ** 2) if exact else Fraction(row["lower_side_squared"])
        if not settled:
            unsettled.append(n)
        if square < side_squared:
            below_side.append(n)
        elif square == side_squared and row["relation"] == ">" and not strict:
            equal_weak.append(n)
        first = how.split(" at ")[0].split(" ")[0]
        holders["the case records' verified lanes" if first.startswith("n-") else first] += 1
        inputs[row["proof_input"]] += 1
        lines.append(
            f"  {n}: {'>' if strict else '>='} {float(value):.10f} from {how}; "
            f"family.csv {row['relation']} {row['lower_side']} ({row['proof_input']}); "
            f"strict form {'settled' if settled else 'NOT settled'}"
        )
    rungs = {h: f"{by[h]['verification']}/{by[h]['confirmation']}" for h in holders if h in by}
    report = [
        (
            "jlevy/squares#1501, rows 6 <= k <= 20 against the record's verified sources, "
            "lane-ba-1229"
        ),
        "",
        f"{len(lines)} nonsquares from 37 to 440.",
        f"  Not settled in the strict form: {unsettled or 'none'}.",
        f"  Below the side family.csv cites: {below_side or 'none'}.",
        (
            "  Equal to the side family.csv cites, weak where family.csv's relation is "
            f"strict: {len(equal_weak)}, {equal_weak}."
        ),
        "  First holder: "
        + ", ".join(
            f"{h}{f' ({rungs[h]})' if h in rungs else ''} {c}" for h, c in holders.most_common()
        )
        + ".",
        "  family.csv's justifications: "
        + ", ".join(f"{i} {c}" for i, c in inputs.most_common())
        + ".",
        f"  Case lanes read from the decimal, less 1e-9: {fallbacks}.",
        (
            "  Control, the same sources without the case records' lanes: "
            f"{len(control)} counts left unsettled, so the test can fail "
            f"({'refused' if control else 'NOT refused'})."
        ),
        "",
        "Each count (the held bound, its source, family.csv's relation and side):",
        *lines,
    ]
    Path(sys.argv[4]).write_text("\n".join(report) + "\n", encoding="utf-8")
    sys.stdout.write("\n".join(report[:12]) + "\n")
    return 1 if unsettled or not control else 0


if __name__ == "__main__":
    raise SystemExit(main())
