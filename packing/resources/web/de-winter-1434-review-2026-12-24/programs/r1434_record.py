"""Issue 1434's 457 bounds against every lower bound the record holds, count by count.

Written on 30 December 2026 for the second sitting of the review of issue 1434, after the
author's comment of 29 December narrowed the request to 19 counts. It replaces
`r1434_standing.py` and `r1434_amend.py`, whose table was frozen on 24 December against a
register that has since gained T-540 to T-592. The reading of the record follows
`checks/record_1501.py` of `packing/resources/web/de-winter-five-units-2026-12-29/` (lane
au-1229), which this program repeats without importing it, with four differences: no
result is left out as "under comparison"; T-591's statement is entered at its counts;
every candidate keeps its relation (strict or weak) and its register entries, so that a
tie is decided by the relation; and T-395's strengthened form for k >= 16 is used.

Where the record's lower bound at a count comes from:

- every `s(n) > v` and `s(n) >= v` a result's headline or claim states
  (`devtools.check_standing.stated_bounds`);
- T-550's values from de Winter's `bounds.csv` at d195a287, T-454's from his
  `Public-comparison.csv` at 370c42de and T-585's 229 values from the rows of issue 1494
  (all three as copied in `karakus-1494-1446-intake-2026-12-29/inputs/`);
- T-584's B(n) = min{k + 1, sqrt(n + 5), 4 + sqrt((k - 4)^2 + m)}, weak, as its 40-place
  floor;
- T-591's statement in rows 21 to 31: s(n) > sqrt(n + 5) where n + 5 < (k + 1)^2, as its
  40-place floor, and s(n) >= k + 1 at the last five counts of a row;
- T-395's s(k^2 + k - 5) > L + 1/(84 L), L = k + 1/2, for k >= 16;
- the exact family s(k^2 - 8) = k of T-540 for k >= 24;
- the universal floors (T-083, T-180) and the exact families of deficit at most 7 that
  `devtools.assemble_n1024_lower_bounds` derives, a family value being kept only at the
  counts in its entry's own scope.

The record is then closed, to a fixpoint, under monotonicity (G-006) and the border step
s(n) >= s(n + 2 floor(v) + 1) - 1 for a held lower bound v at n (G-007; T-365, T-396).
Three closures are computed: the whole record; the record without T-591 and T-592, which
were registered from issue 1501 after the author's comment; and the record's entries with
a verification rung above V0 only.

A claim s(n) > c is "matched or passed" by a held bound when the held value is larger, or
equal and strict.

The program stops if a lower-bound or optimality entry names one of the 457 counts in its
scope and contributed no candidate there, so a registration it cannot read is not passed
over silently.

It also holds each claim against the upper bounds it can read: the standing side of the
table frozen on 24 December (`out/standing-325-1000.csv`, as printed to 12 places and
lowered by one unit of the last place), every upper bound a register
entry states at the count, each carried down to smaller counts, and the grid side.

Usage, from packing/ of a checkout:
  .venv/bin/python -I PROGRAM . T550_CSV T454_CSV T585_ROWS_JSON BEST_CSV FROZEN_STANDING_CSV
      OUT_CSV OUT_JSON
With the environment variable R1434_RESULTS set, the register is read from that file
instead of frontier/results.yaml (the control of the guard uses it).
"""

from __future__ import annotations

import csv
import hashlib
import json
import math
import os
import re
import sys
from dataclasses import dataclass
from decimal import ROUND_FLOOR, Decimal, getcontext
from fractions import Fraction
from pathlib import Path

getcontext().prec = 90
PLACES = Decimal("1e-40")
CLAIM_RANGES = (
    "442-454, 457-475, 485-520, 530-567, 577-616, 626-627, 630-667, 677-720, 730, "
    "734-774, 785-831, 842-890, 901-950, 962-1000"
)
AUTHOR_19 = (442, 485, 530, 577, 578, 626, 627, 677, 678, 730, 785, 786, 842, 843, 901,
             902, 962, 963, 964)  # fmt: skip
AFTER_THE_COMMENT = frozenset({"T-591", "T-592"})
TOP = 1024


def claimed_counts() -> list[int]:
    out: list[int] = []
    for part in CLAIM_RANGES.split(","):
        a, _, b = part.strip().partition("-")
        out.extend(range(int(a), int(b or a) + 1))
    return out


@dataclass(frozen=True)
class Held:
    value: Fraction
    strict: bool
    how: str
    ids: tuple[str, ...]

    def key(self) -> tuple[Fraction, bool]:
        return (self.value, self.strict)


ZERO = Held(Fraction(0), strict=False, how="none", ids=())


def floor40(value: Decimal) -> Fraction:
    return Fraction(value.quantize(PLACES, rounding=ROUND_FLOOR))


def close(own: dict[int, Held]) -> dict[int, Held]:
    """Monotonicity and the border step to a fixpoint; a transfer replaces a held bound
    only when it is larger, or equal and strict where the held one is weak."""
    held = dict(own)
    changed = True
    while changed:
        changed = False
        for n in range(3, TOP + 1):
            if held[n - 1].key() > held[n].key():
                below = held[n - 1]
                how = (
                    below.how
                    if below.how.endswith("carried up")
                    else f"{below.how}, carried up"
                )
                held[n] = Held(below.value, below.strict, how, below.ids)
                changed = True
        for n in range(2, TOP + 1):
            target = n + 2 * math.floor(held[n].value) + 1
            if target <= TOP:
                above = held[target]
                if (above.value - 1, above.strict) > held[n].key():
                    ids = tuple(sorted({*above.ids, "T-365", "T-396"}))
                    how = f"{above.how}, border step from {target}"
                    held[n] = Held(above.value - 1, above.strict, how, ids)
                    changed = True
    return held


def main() -> int:
    packing = Path(sys.argv[1]).resolve()
    sys.path[:0] = [str(packing), str(packing / "src")]
    from devtools import assemble_n1024_lower_bounds as asm  # noqa: PLC0415
    from devtools import check_standing  # noqa: PLC0415
    from sqpack.yamlio import safe_load  # noqa: PLC0415

    t550_csv, t454_csv, t585_json, best_csv = (Path(a) for a in sys.argv[2:6])
    frozen_csv, out_csv, out_json = Path(sys.argv[6]), Path(sys.argv[7]), Path(sys.argv[8])
    results_path = Path(os.environ.get("R1434_RESULTS") or packing / "frontier/results.yaml")
    results_bytes = results_path.read_bytes()
    results = safe_load(results_bytes.decode("utf-8"))["results"]
    rung = {r["id"]: (str(r.get("verification")), str(r.get("confirmation"))) for r in results}
    kinds = {r["id"]: r.get("kind") for r in results}
    scopes = {r["id"]: set((r.get("scope") or {}).get("n_values") or []) for r in results}

    cands: dict[int, list[Held]] = {n: [] for n in range(2, TOP + 1)}
    uppers: dict[int, tuple[Fraction, str]] = {
        n: (Fraction(math.isqrt(n - 1) + 1), "grid") for n in range(2, TOP + 1)
    }

    def add(n: int, value: Fraction, how: str, *ids: str, strict: bool) -> None:
        if 2 <= n <= TOP:
            cands[n].append(Held(value, strict, how, tuple(ids)))

    # Stated bounds of every entry. The relation is read from the entry's own words; an
    # exact value "=" enters as weak at the value.
    relation_at = re.compile(r"s\((\d+)\) (>=|≥|>|=)")
    for record in results:
        scope = record.get("scope") or {}
        if scope.get("asymptotic"):
            continue
        try:
            bounds = check_standing.stated_bounds(record)
        except KeyError, ValueError, TypeError:
            continue
        text = " ".join(str(record.get(k) or "") for k in ("headline", "claim"))
        ops: dict[int, set[str]] = {}
        for n_text, op in relation_at.findall(text):
            ops.setdefault(int(n_text), set()).add(op)
        for (n, direction), value in bounds.items():
            if direction == "upper" and 2 <= n <= TOP and value.value < uppers[n][0]:
                uppers[n] = (value.value + value.slack, f"{record['id']} (stated)")
            if direction != "lower":
                continue
            # Strict only when every relation the entry writes at this count is ">".
            strict = ops.get(n) == {">"}
            add(
                n,
                value.value - value.slack,
                f"{record['id']} (stated)",
                record["id"],
                strict=strict,
            )

    with t550_csv.open(newline="", encoding="utf-8") as stream:
        t550 = {int(r["n"]): Fraction(r["side"]) for r in csv.DictReader(stream)}
    if set(t550) != scopes["T-550"]:
        raise SystemExit("T-550's scope and bounds.csv name different counts")
    for n, v in t550.items():
        add(n, v, "T-550 (bounds.csv)", "T-550", strict=False)
    with t454_csv.open(newline="", encoding="utf-8") as stream:
        t454_rows = list(csv.DictReader(stream))
    if {int(r["n"]) for r in t454_rows} != scopes["T-454"]:
        raise SystemExit("T-454's scope and Public-comparison.csv name different counts")
    for r in t454_rows:
        add(
            int(r["n"]),
            Fraction(r["lower_bound"]),
            "T-454 (table)",
            "T-454",
            strict=r["relation"] == ">",
        )
    t585 = {r["n"]: Fraction(r["proposed"]) for r in json.loads(t585_json.read_text("utf-8"))}
    if set(t585) != scopes["T-585"]:
        raise SystemExit("T-585's scope and the rows of issue 1494 name different counts")
    for n, v in t585.items():
        add(n, v, "T-585 (rows)", "T-585", strict=False)

    intervals = asm.audit.load_t180_intervals(
        packing
        / "resources/web/wand125-closed-form-2026-10-14/square-packing/problems"
        / "closed-form/intervals.json.gz"
    )
    for n in range(2, TOP + 1):
        k = math.isqrt(n)
        m = n - k * k
        if n >= 36 and m and n in scopes["T-584"]:
            b = min(Decimal(k + 1), Decimal(n + 5).sqrt(), 4 + Decimal((k - 4) ** 2 + m).sqrt())
            add(n, floor40(b), "T-584 B(n)", "T-584", strict=False)
        if n in scopes["T-591"]:
            if n + 5 < (k + 1) ** 2:
                add(
                    n, floor40(Decimal(n + 5).sqrt()), "T-591 sqrt(n + 5)", "T-591", strict=True
                )
            else:
                add(n, Fraction(k + 1), "T-591 k + 1", "T-591", strict=False)
        if k >= 16 and n == k * k + k - 5:
            side = Fraction(2 * k + 1, 2)
            add(n, side + 1 / (84 * side), "T-395 L + 1/(84 L)", "T-395", strict=True)
        elif k >= 6 and n == k * k + k - 5:
            add(n, Fraction(2 * k + 1, 2), "T-395 k + 1/2", "T-395", strict=True)
        kk = math.isqrt(n - 1) + 1
        if kk * kk - n == 8 and kk >= 24:
            add(n, Fraction(kk), "T-540 s(k^2 - 8) = k", "T-540", strict=False)
        entry = asm.assemble_lower_bound_entry(n, intervals)
        for key, label, tid in (
            ("t180_decimal_30", "T-180 floor", "T-180"),
            ("t083_decimal_30", "T-083", "T-083"),
        ):
            if entry.get(key):
                add(n, Fraction(Decimal(entry[key])), label, tid, strict=False)
        for lane in ("verified_lower_bound", "reported_lower_bound"):
            value = (entry.get(lane) or {}).get("value")
            if value is None:
                continue
            source = (entry.get(f"{lane}_source") or {}).get("theorem_id")
            if source in scopes and scopes[source] and n not in scopes[source]:
                continue
            add(
                n,
                Fraction(str(value)),
                f"assembly {lane} ({source})",
                str(source),
                strict=False,
            )

    claimed = claimed_counts()
    # Guard: an entry that names a claimed count and gave no candidate there.
    missing = [
        (tid, n)
        for tid, scope in scopes.items()
        if kinds[tid] in {"lower-bound", "optimality"}
        for n in claimed
        if n in scope and not any(tid in c.ids for c in cands[n])
    ]
    if missing:
        ids = sorted({t for t, _ in missing})
        raise SystemExit(f"entries naming claimed counts with no candidate: {ids}")

    def best_of(pool: list[Held]) -> Held:
        return max(pool, key=Held.key) if pool else ZERO

    def verified(c: Held) -> bool:
        return all(rung.get(i, ("V0", "C0"))[0] != "V0" for i in c.ids)

    own_all = {n: best_of(cands[n]) for n in cands}
    own_before = {
        n: best_of([c for c in cands[n] if not set(c.ids) & AFTER_THE_COMMENT]) for n in cands
    }
    own_verified = {n: best_of([c for c in cands[n] if verified(c)]) for n in cands}
    held_all, held_before, held_verified = (
        close(own_all),
        close(own_before),
        close(own_verified),
    )

    with best_csv.open(newline="", encoding="utf-8") as stream:
        best = {int(r["n"]): r for r in csv.DictReader(stream)}
    with frozen_csv.open(newline="", encoding="utf-8") as stream:
        for r in csv.DictReader(stream):
            # The 12-place print of the standing side, lowered by one unit of its last
            # place so that a rounded-up print cannot hide a claim above the side.
            n = int(r["n"])
            side = Fraction(r["upper_standing_float"]) - Fraction(1, 10**12)
            if side < uppers[n][0]:
                uppers[n] = (side, "standing side on 24 December")
    for n in range(TOP - 1, 1, -1):  # s(n) <= s(n + 1)
        if uppers[n + 1][0] < uppers[n][0]:
            uppers[n] = (uppers[n + 1][0], f"{uppers[n + 1][1]}, carried down")

    def rungs(ids: tuple[str, ...]) -> str:
        return ", ".join(f"{i} {'/'.join(rung.get(i, ('?', '?')))}" for i in ids)

    def verdict(claim: Fraction, h: Held) -> str:
        if h.value > claim:
            return "passed"
        if h.value == claim:
            return "matched" if h.strict else "tied, weak against strict"
        return "stands above"

    rows = []
    for n in claimed:
        row = best[n]
        if row["relation"] != ">":
            raise SystemExit(f"best.csv relation at {n} is not >")
        claim = Fraction(row["side"])
        at_count = sorted(
            {
                (c.value, c.strict, c.how)
                for c in cands[n]
                if (c.value, c.strict) >= (claim, True)
            },
            reverse=True,
        )
        a, b, v = held_all[n], held_before[n], held_verified[n]
        rows.append(
            {
                "n": n,
                "claim_1290": row["side"],
                "proof": row["proof"],
                "source": row["source"],
                "border": row["border"],
                "author_says": "remains" if n in AUTHOR_19 else "superseded",
                "at_count_matching_or_passing": "; ".join(
                    f"{how} {'>' if s else '>='} {float(val):.10f}" for val, s, how in at_count
                ),
                "record_best": f"{float(a.value):.12f}",
                "record_best_relation": ">" if a.strict else ">=",
                "record_best_from": a.how,
                "record_best_rungs": rungs(a.ids),
                "record_verdict": verdict(claim, a),
                "record_minus_claim": f"{float(a.value - claim):.10f}",
                "before_1501_best": f"{float(b.value):.12f}",
                "before_1501_relation": ">" if b.strict else ">=",
                "before_1501_from": b.how,
                "before_1501_rungs": rungs(b.ids),
                "before_1501_verdict": verdict(claim, b),
                "verified_best": f"{float(v.value):.12f}",
                "verified_relation": ">" if v.strict else ">=",
                "verified_from": v.how,
                "verified_verdict": verdict(claim, v),
                "claim_minus_verified": f"{float(claim - v.value):.10f}",
                "upper_read": f"{float(uppers[n][0]):.12f}",
                "upper_from": uppers[n][1],
                "upper_minus_claim": f"{float(uppers[n][0] - claim):.10f}",
            }
        )
    with out_csv.open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)

    def counts(key: str, value: str) -> list[int]:
        return [r["n"] for r in rows if r[key] == value]

    def by_entry(key_from: str, key_verdict: str) -> dict[str, int]:
        tally: dict[str, int] = {}
        for r in rows:
            if r[key_verdict] in {"passed", "matched"}:
                label = re.sub(r" at n = \d+", "", str(r[key_from]))
                label = re.sub(r"border step from \d+", "border step", label)
                tally[label] = tally.get(label, 0) + 1
        return dict(sorted(tally.items()))

    remains_before = counts("before_1501_verdict", "stands above") + counts(
        "before_1501_verdict", "tied, weak against strict"
    )
    remains_now = counts("record_verdict", "stands above") + counts(
        "record_verdict", "tied, weak against strict"
    )
    above_verified = counts("verified_verdict", "stands above") + counts(
        "verified_verdict", "tied, weak against strict"
    )
    gains = sorted(float(r["claim_minus_verified"]) for r in rows if r["n"] in above_verified)
    not_below_upper = [r["n"] for r in rows if Fraction(r["claim_1290"]) >= uppers[r["n"]][0]]
    gaps = sorted((float(r["upper_minus_claim"]), r["n"]) for r in rows)
    summary = {
        "claims_not_below_an_upper_bound": not_below_upper,
        "least_gaps_to_an_upper_bound": gaps[:3],
        "results_yaml_sha256": hashlib.sha256(results_bytes).hexdigest(),
        "best_csv_sha256": hashlib.sha256(best_csv.read_bytes()).hexdigest(),
        "claimed_counts": len(rows),
        "record": {
            "matched_or_passed": len(rows) - len(remains_now),
            "claim_stands_above": sorted(remains_now),
            "by_source": by_entry("record_best_from", "record_verdict"),
        },
        "record_without_T-591_T-592": {
            "matched_or_passed": len(rows) - len(remains_before),
            "claim_stands_above": sorted(remains_before),
            "by_source": by_entry("before_1501_from", "before_1501_verdict"),
        },
        "author_19": list(AUTHOR_19),
        "author_19_not_standing_before_1501": sorted(set(AUTHOR_19) - set(remains_before)),
        "standing_before_1501_not_in_author_19": sorted(set(remains_before) - set(AUTHOR_19)),
        "verified_entries_only": {
            "claim_stands_above": len(above_verified),
            "claim_matched_or_passed": sorted(set(claimed) - set(above_verified)),
            "least_median_greatest_gain": [gains[0], gains[len(gains) // 2], gains[-1]]
            if gains
            else None,
            "by_source_where_passed": by_entry("verified_from", "verified_verdict"),
        },
    }
    out_json.write_text(json.dumps(summary, indent=1) + "\n", encoding="utf-8")
    sys.stdout.write(json.dumps(summary, indent=1) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
