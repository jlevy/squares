"""Compare jlevy/squares#1501 with the lower bounds the record holds, and read its case split.

Written by lane-au-1229 on 29 December 2026 for the triage of #1501, after lane-aq-1229's
programs/compare_1494.py in packing/resources/web/karakus-1494-1446-intake-2026-12-29/,
whose reading of the record it repeats and extends. It imports no program of the source:
family.csv, improvements.csv and PROOF.md of five_units_dec29/ are read as data.

The record's lower bound at a count is read as compare_1494.py reads it, now with the two
results that program left out because it compared them: every `s(n) >= v` and `s(n) > v`
that a result's headline or claim states (`devtools.check_standing.stated_bounds`);
T-550's per-count values from de Winter's bounds.csv at d195a287 and T-454's from his
Public-comparison.csv at 370c42de (both copied in that packet's inputs/); T-585's 229
values, which its claim does not list, from that packet's inputs/issue-1494-rows.json;
T-584's B(n) = min{k + 1, sqrt(n + 5), 4 + sqrt((k - 4)^2 + m)} at every n >= 36, entered
as its 40-digit decimal rounded down and decided exactly where it matters (below); the
corollary s(n)^2 > n + 49/8 of T-440 and T-454 for 10 <= k <= 20; the case records' lanes
for n <= 324; the universal floors and the exact families s(k^2 - d) = k for d <= 7 that
`devtools.assemble_n1024_lower_bounds` derives; the families past d = 7 that the register
holds (T-540, T-548, T-555); and Karakus's mid-row family s(k^2 + k - 5) > k + 1/2 (T-395).
A family value the assembly derives from a register entry is kept only at the counts in
that entry's own scope.n_values, so the assembly never credits a general statement
beyond its registered scope: T-427's s(k^2 - 6) = k, whose scope ends at 320, is not
credited at the eleven counts K^2 - 6 from 478 to 1018, which T-442's s(K^2 - 7) = K (in
its scope) with G-006 holds instead (review C of PR 1503, C5). The other candidates (the
families past d = 7, the mid-row family, the corollaries and the stated values) are not
filtered by scope; a copy that filters them too gives the same receipt (review D of PR
1503, D6). The record is then closed under
monotonicity (G-006) and G-007's verified border step
s(n) >= s(n + 2 floor s(n) + 1) - 1 (T-365, T-396), to a fixpoint. The results this
program's comparison registers are left out, so a value of #1501 is never compared with
itself.

It decides, all in exact arithmetic:

1. Each of the issue's 22 raised lower bounds against the largest bound the record holds
   at its count, and which of the 19 tables gives it: the table at its own count, or one
   border step from the next row (531 from 578, 677 from 730, 902 from 963).
2. For each row 21 <= k <= 31 and each nonsquare n = k^2 + m in it, three readings of the
   five-unit bound s(n)^2 >= min{K^2, n + 5}, K = k + 1, and its strict form (s(n) < K
   implies s(n)^2 > n + 5): (a) the counts T-584's formula alone leaves below
   min{K, sqrt(n + 5)}; (b) the counts the record, before #1501, leaves without
   v >= K or v^2 > n + 5 for its largest bound v (and without T-584's B(n) >= sqrt(n + 5)
   exactly, for the weak form); and (c) family.csv's row for the count: its stated side
   and relation, whether that side's square exceeds n + 5 or the side is K, which result
   it cites, that result's register entry and rung, and whether the record already holds
   that side at the count.

Usage, from packing/ of a checkout:
  .venv/bin/python -I PROGRAM . T550_CSV T454_CSV T585_ROWS_JSON FOLDER OUT_JSON
with the three inputs from resources/web/karakus-1494-1446-intake-2026-12-29/inputs/ and
FOLDER the packet's square-packing/five_units_dec29; it writes the receipt OUT_JSON and
prints the findings.
"""

from __future__ import annotations

import csv
import json
import math
import re
import sys
from decimal import ROUND_FLOOR, Decimal, getcontext
from fractions import Fraction
from pathlib import Path
from typing import Any

getcontext().prec = 80
GUARD = Decimal("1e-25")
#: The results registered for #1501, left out of "the record".
UNDER_COMPARISON = frozenset({"T-591", "T-592", "T-593", "T-594"})
#: The 22 raised lower bounds of the issue's table, n -> the new strict side s(n) > L.
ISSUE = {
    442: "21.149", 485: "22.1474", 530: "23.141", 531: "23.1559", 577: "24.1352",
    578: "24.1559", 626: "25.1298", 677: "26.1202", 730: "27.1202", 785: "28.116",
    786: "28.1337", 787: "28.1473", 842: "29.112", 843: "29.1292", 844: "29.1424",
    901: "30.1083", 902: "30.117", 903: "30.1375", 962: "31.1", 963: "31.117",
    964: "31.13", 965: "31.145",
}
#: The issue's "Earlier lower bound" column, n -> (value, issue it cites).
ISSUE_EARLIER = {
    442: ("21.13252985", "1290"), 485: ("22.120632", "1290"), 530: ("23.116486", "1290"),
    531: ("23.1547251194", "1494"), 577: ("24.116486", "1290"), 578: ("24.151424", "1290"),
    626: ("25.1084", "1290"), 677: ("26.104231", "1290"), 730: ("27.096431", "1290"),
    785: ("28.086826", "1290"), 786: ("28.122168", "1290"), 787: ("28.1351823081", "1494"),
    842: ("29.086826", "1290"), 843: ("29.122168", "1290"), 844: ("29.1245702262", "1494"),
    901: ("30.086826", "1290"), 902: ("30.109661", "1290"), 903: ("30.1139848664", "1494"),
    962: ("31.086826", "1290"), 963: ("31.109661", "1290"), 964: ("31.109661", "1290"),
    965: ("31.1421266", "1494"),
}
#: The 19 area tables, n -> L, by their file names.
TABLES = {
    442: "21.149", 485: "22.1474", 530: "23.141", 577: "24.1352", 578: "24.1559",
    626: "25.1298", 730: "27.1202", 785: "28.116", 786: "28.1337", 787: "28.1473",
    842: "29.112", 843: "29.1292", 844: "29.1424", 901: "30.1083", 903: "30.1375",
    962: "31.1", 963: "31.117", 964: "31.13", 965: "31.145",
}
#: PROOF.md's "Exhaustion of the rows": each earlier issue it cites in rows 21..31 and the
#: register entries that hold that issue's results (result-requests.yaml), or none.
CITED = {
    "#1399": ["T-540"], "#1405": ["T-542"], "#1416": ["T-541"], "#1344": ["T-454"],
    "#1494": ["T-585"], "#1290": [], "historical": ["T-550"],
}


def border_down(n: int, side: Fraction) -> tuple[int, Fraction]:
    """One border step down a row: s((k + 1)^2 + m) > L + 1 gives s(k^2 + m) > L."""
    k1 = math.floor(side)
    m = n - k1 * k1
    k = k1 - 1
    return k * k + m, side - 1


def main() -> int:  # noqa: C901, PLR0912, PLR0915
    packing = Path(sys.argv[1]).resolve()
    sys.path[:0] = [str(packing), str(packing / "src")]
    from devtools import assemble_n1024_lower_bounds as asm  # noqa: PLC0415
    from devtools import check_standing  # noqa: PLC0415
    from sqpack.yamlio import safe_load  # noqa: PLC0415

    folder = Path(sys.argv[5])
    results = safe_load((packing / "frontier/results.yaml").read_text(encoding="utf-8"))
    rungs = {r["id"]: f"{r.get('verification')}/{r.get('confirmation')}" for r in results["results"]}
    scopes = {
        r["id"]: set((r.get("scope") or {}).get("n_values") or []) for r in results["results"]
    }
    stated: dict[int, list[tuple[Fraction, str]]] = {}
    for record in results["results"]:
        scope = record.get("scope") or {}
        if scope.get("asymptotic") or record["id"] in UNDER_COMPARISON:
            continue
        try:
            bounds = check_standing.stated_bounds(record)
        except (KeyError, ValueError, TypeError):
            continue
        for (n, direction), value in bounds.items():
            if direction == "lower":
                stated.setdefault(n, []).append((value.value - value.slack, record["id"]))
    with Path(sys.argv[2]).open(newline="", encoding="utf-8") as stream:
        for row in csv.DictReader(stream):
            stated.setdefault(int(row["n"]), []).append(
                (Fraction(row["side"]), "T-550 (bounds.csv, d195a287)")
            )
    with Path(sys.argv[3]).open(newline="", encoding="utf-8") as stream:
        for row in csv.DictReader(stream):
            stated.setdefault(int(row["n"]), []).append(
                (Fraction(row["lower_bound"]), "T-454 (Public-comparison.csv, 370c42de)")
            )
    t585 = {r["n"]: Fraction(r["proposed"]) for r in json.loads(Path(sys.argv[4]).read_text())}
    if len(t585) != 229:
        raise SystemExit("expected T-585's 229 rows")
    for n, v in t585.items():
        stated.setdefault(n, []).append((v, "T-585 (issue-1494-rows.json)"))
    intervals = asm.audit.load_t180_intervals(
        packing
        / "resources/web/wand125-closed-form-2026-10-14/square-packing/problems"
        / "closed-form/intervals.json.gz"
    )

    def case_lanes(n: int) -> list[tuple[Fraction, str]]:
        path = packing / f"frontier/n-{n:03d}.md"
        if not path.exists():
            return []
        front = safe_load(path.read_text(encoding="utf-8").split("---\n", 2)[1])
        found: list[tuple[Fraction, str]] = []

        def walk(node: Any) -> None:
            if isinstance(node, dict):
                for key, value in node.items():
                    if key in {"verified_lower_bound", "reported_lower_bound"} and isinstance(
                        value, dict
                    ):
                        text = value.get("exact_form") or value.get("value")
                        if text is not None:
                            try:
                                found.append((Fraction(str(text)), f"n-{n:03d}.md {key}"))
                            except ValueError:
                                found.append((Fraction(str(value["value"])), key))
                    else:
                        walk(value)

        walk(front)
        return found

    families = {8: (24, "T-540"), 9: (32, "T-548 (reported)"), 10: (42, "T-555 (reported)")}

    def family(n: int) -> list[tuple[Fraction, str]]:
        k = math.isqrt(n - 1) + 1
        least = families.get(k * k - n)
        if least is not None and k >= least[0]:
            return [(Fraction(k), f"{least[1]} s(k^2 - {k * k - n}) = k")]
        return []

    def corollary(n: int) -> list[tuple[Fraction, str]]:
        k = math.isqrt(n)
        if 10 <= k <= 20 and k * k < n <= (k + 1) ** 2 - 7:
            root = (Decimal(8 * n + 49) / 8).sqrt() - GUARD
            return [(Fraction(root), "T-440/T-454 s(n)^2 > n + 49/8")]
        return []

    def mid_row(n: int) -> list[tuple[Fraction, str]]:
        k = math.isqrt(n)
        if k >= 6 and n == k * k + k - 5:
            return [(Fraction(2 * k + 1, 2), "T-395 s(k^2 + k - 5) > k + 1/2")]
        return []

    def b_floor(n: int) -> list[tuple[Fraction, str]]:
        k = math.isqrt(n)
        if n < 36 or k * k == n:
            return []
        m = n - k * k
        value = min(Decimal(k + 1), Decimal(n + 5).sqrt(), 4 + Decimal((k - 4) ** 2 + m).sqrt())
        return [(Fraction(value.quantize(Decimal("1e-40"), rounding=ROUND_FLOOR)), "T-584 B(n)")]

    floors: dict[int, dict[str, Any]] = {}

    def candidates(n: int) -> list[tuple[Fraction, str]]:
        entry = floors.setdefault(n, asm.assemble_lower_bound_entry(n, intervals))
        found = (list(stated.get(n, [])) + corollary(n) + family(n) + mid_row(n)
                 + case_lanes(n) + b_floor(n))
        for key, label in (("t180_decimal_30", "T-180 floor"), ("t083_decimal_30", "T-083")):
            if entry.get(key):
                found.append((Fraction(Decimal(entry[key])), label))
        for lane in ("verified_lower_bound", "reported_lower_bound"):
            value = (entry.get(lane) or {}).get("value")
            if value is not None:
                source = (entry.get(f"{lane}_source") or {}).get("theorem_id")
                if source in scopes and n not in scopes[source]:
                    continue  # a general statement beyond its registered scope
                found.append((Fraction(str(value)), f"assembly {lane} ({source})"))
        return found

    border_note = " by G-007's border step (T-365, T-396)"
    carry_note = ", carried up (G-006)"

    def close(own: dict[int, tuple[Fraction, str]]) -> dict[int, tuple[Fraction, str]]:
        """Each count's own largest value, closed under monotonicity (G-006) and G-007's
        border step to a fixpoint; a transfer replaces a value only when strictly larger."""
        held = dict(own)

        def named(count: int) -> str:
            value, how = held[count]
            return how if (value, how) != own[count] else f"{how} at n = {count}"

        changed = True
        while changed:
            changed = False
            for count in range(3, 1025):
                if held[count - 1][0] > held[count][0]:
                    below = named(count - 1)
                    carried = below if below.endswith(carry_note) else f"{below}{carry_note}"
                    held[count] = (held[count - 1][0], carried)
                    changed = True
            for count in range(2, 1025):
                value = held[count][0]
                target = count + 2 * math.floor(value) + 1
                if target <= 1024 and held[target][0] - 1 > value:
                    source, steps = named(target), 1
                    if border_note in source:
                        source, _, tail = source.partition(", less ")
                        steps += int(tail.split(" ", 1)[0])
                    held[count] = (held[target][0] - 1, f"{source}, less {steps}{border_note}")
                    changed = True
        return held

    own_values: dict[int, tuple[Fraction, str]] = {}
    for count in range(2, 1025):
        own_values[count] = max(candidates(count), key=lambda c: c[0])
    held = close(own_values)

    def entries_in(label: str) -> list[str]:
        return sorted(set(re.findall(r"T-\d{3}", label)))

    def rung_of(label: str) -> str:
        ids = entries_in(label)
        return ", ".join(f"{i} {rungs.get(i, '?')}" for i in ids) or "universal floor"

    # 1. The 22 raised lower bounds.
    raised = []
    for n, text in ISSUE.items():
        new = Fraction(text)
        if n in TABLES:
            source, transfer = f"area/A-{n}-{TABLES[n]}.txt", None
            if Fraction(TABLES[n]) != new:
                raise SystemExit(f"table side at {n}")
        else:
            up = next(t for t in TABLES if border_down(t, Fraction(TABLES[t])) == (n, new))
            source, transfer = f"area/A-{up}-{TABLES[up]}.txt", up
        best, how = held[n]
        earlier, cited = ISSUE_EARLIER[n]
        raised.append({
            "n": n,
            "new": f"s({n}) > {text}",
            "from_table": source,
            "border_step_from": transfer,
            "record_best": f"{float(best):.12f}",
            "record_best_exact": str(best),
            "record_best_from": how,
            "record_best_rungs": rung_of(how),
            "issue_earlier": f"{earlier} (#{cited})",
            "issue_earlier_is_record_best": Fraction(earlier) == best,
            "issue_earlier_vs_record": (
                "equal" if Fraction(earlier) == best
                else "above the record" if Fraction(earlier) > best else "below the record"
            ),
            "verdict": "raises" if new > best else "ties" if new == best else "below",
            "gain": f"{float(new - best):.10f}",
        })

    # 2. Rows 21..31.
    with (folder / "family.csv").open(newline="", encoding="utf-8") as stream:
        fam = {int(r["n"]): r for r in csv.DictReader(stream)}

    def b_at_least_root(n: int) -> bool:
        """T-584's B(n) >= min{K, sqrt(n + 5)}, exactly."""
        k = math.isqrt(n)
        m = n - k * k
        third_ok_k = (k - 4) ** 2 + m >= (k - 3) ** 2  # 4 + sqrt(.) >= k + 1
        # 4 + sqrt(a) >= sqrt(n + 5) <=> 8 sqrt(a) >= n + 5 - 16 - a, squared when positive
        a = (k - 4) ** 2 + m
        rhs = n + 5 - 16 - a
        third_ok_root = rhs <= 0 or 64 * a >= rhs * rhs
        return third_ok_k or third_ok_root

    def settles(v: Fraction, n: int, *, strict: bool) -> bool:
        k = math.isqrt(n)
        return v >= k + 1 or (v * v > n + 5 if strict else v * v >= n + 5)

    rows: dict[int, dict[str, Any]] = {}
    split: list[dict[str, Any]] = []
    for k in range(21, 32):
        t584_open, record_open_strict, record_open_weak = [], [], []
        for m in range(1, 2 * k + 1):
            n = k * k + m
            if not b_at_least_root(n):
                t584_open.append(n)
            v, how = held[n]
            if not settles(v, n, strict=True):
                record_open_strict.append(n)
                if not (settles(v, n, strict=False) or b_at_least_root(n)):
                    record_open_weak.append(n)
            row = fam[n]
            side = Fraction(row["lower_side"])
            squared = Fraction(row["lower_side_squared"])
            if squared != side * side:
                raise SystemExit(f"family.csv squared side at {n}")
            cites = row["proof_input"]
            kind = ("historical" if cites.startswith("historical/")
                    else "new table" if cites.startswith("area/") else cites)
            enough = side == k + 1 and row["relation"] == "=" or side * side > n + 5
            split.append({
                "n": n, "k": k, "m": m, "family_side": row["lower_side"],
                "relation": row["relation"], "cites": cites, "kind": kind,
                "side_settles": enough,
                "cited_entries": ", ".join(f"{i} {rungs[i]}" for i in CITED.get(kind, [])),
                "record_best": f"{float(v):.10f}", "record_best_from": how,
                "record_holds_cited_side": v >= side,
                "record_settles_strict": settles(v, n, strict=True),
            })
        rows[k] = {
            "t584_formula_leaves": t584_open,
            "record_leaves_strict": record_open_strict,
            "record_leaves_weak": record_open_weak,
        }

    by_kind: dict[str, dict[str, Any]] = {}
    for item in split:
        bucket = by_kind.setdefault(item["kind"], {
            "count": 0, "side_settles": 0, "record_holds_cited_side": 0,
            "record_settles_strict": 0, "not_held": [], "record_value_from": {},
        })
        bucket["count"] += 1
        bucket["side_settles"] += item["side_settles"]
        bucket["record_holds_cited_side"] += item["record_holds_cited_side"]
        bucket["record_settles_strict"] += item["record_settles_strict"]
        if not item["record_settles_strict"]:
            bucket["not_held"].append(item["n"])
        else:
            supplier = ", ".join(entries_in(item["record_best_from"])) or "a universal floor"
            bucket["record_value_from"][supplier] = bucket["record_value_from"].get(supplier, 0) + 1
    gaps = sorted(n for k in rows for n in rows[k]["record_leaves_strict"])
    named_24 = sorted([442, 485, 530, 577, 578, 626, 627, 677, 678, 730, 731, 785, 786, 787,
                       842, 843, 844, 901, 902, 903, 962, 963, 964, 965])
    proof_table = {}
    text = (folder / "PROOF.md").read_text(encoding="utf-8")
    for match in re.finditer(r"^\| (\d+) \| ([\d.]+) \| (\d+) \| ([\d.]+) \|$", text, re.M):
        n, side, src, margin = int(match[1]), Fraction(match[2]), int(match[3]), Fraction(match[4])
        derived = side * side - n - 5
        source_ok = (src == n) or border_down(src, Fraction(TABLES[src])) == (n, side)
        proof_table[n] = {"L": match[2], "source_count": src, "stated": match[4],
                          "recomputed": str(derived), "agrees": derived == margin and source_ok}
    # 3. The counts the record leaves that family.csv settles with a historical cover: the
    # cover's whole-period extension as prices.csv states it, checked for its arithmetic
    # and against the counts T-550's bounds.csv holds for the same witness.
    t550: dict[str, dict[int, int]] = {}
    with Path(sys.argv[2]).open(newline="", encoding="utf-8") as stream:
        for row in csv.DictReader(stream):
            t550.setdefault(row["witness"], {})[int(row["m"])] = int(row["n"])
    prices: dict[str, dict[int, dict[str, str]]] = {}
    with (folder / "prices.csv").open(newline="", encoding="ascii") as stream:
        for row in csv.DictReader(stream):
            if row["file"].startswith("historical/"):
                prices.setdefault(row["file"], {})[int(row["inserted_periods"])] = row
    extension = {}
    for item in split:
        if item["kind"] != "historical" or item["record_settles_strict"]:
            continue
        name = item["cites"]
        witness = name.removeprefix("historical/").removesuffix(".txt")
        table = prices[name]
        checks = []
        for j, row in sorted(table.items()):
            c, s, p = (Fraction(row[x]) for x in ("C", "S", "P"))
            cost = c + 2 * j * s + j * j * p
            first = math.floor(cost) + 1
            checks.append(
                cost == Fraction(row["total_cost"]) and first == int(row["first_n"])
                and Fraction(row["strict_mass_slack"]) == first - cost > 0
                and Fraction(row["tested_side"]) == Fraction(witness) + j
                and t550.get(witness, {}).get(j, first) == first
            )
        j = int(fam[item["n"]]["periods"])
        row = table[j]
        extension[item["n"]] = {
            "witness": witness, "periods": j, "side": row["tested_side"],
            "mass": row["total_cost"], "first_n": int(row["first_n"]),
            "slack": f"{float(Fraction(row['strict_mass_slack'])):.6f}",
            "side_squared_minus_n_minus_5": str(Fraction(row["tested_side"]) ** 2 - item["n"] - 5),
            "t550_holds_this_witness_at_periods": sorted(t550.get(witness, {})),
            "arithmetic_and_t550_agree_at_every_j": all(checks),
            "rows_checked": len(checks),
        }
    # 4. G-006 and G-007 applied to the 19 tables' strict bounds: what they add beyond the 22.
    with_new = dict(own_values)
    for n, label in TABLES.items():
        value = Fraction(label)
        if value > with_new[n][0]:
            with_new[n] = (value, f"#1501 area/A-{n}-{label}.txt")
    after = close(with_new)
    transfers = []
    for n in range(2, 1025):
        if after[n][0] > held[n][0] and n not in ISSUE:
            transfers.append({"n": n, "new": f"{float(after[n][0]):.10f}", "how": after[n][1],
                              "record_before": f"{float(held[n][0]):.10f}",
                              "record_before_from": held[n][1]})
    raised_after = sorted(n for n in range(2, 1025) if after[n][0] > held[n][0])
    closure_matches_issue = all(after[n][0] == Fraction(v) for n, v in ISSUE.items())
    summary = {
        "transfer_laws": {"raised_counts": raised_after, "closure_equals_issue_at_the_22": closure_matches_issue,
                          "beyond_the_22": transfers},
        "raised": {
            "rows": len(raised),
            "verdicts": {v: sum(1 for r in raised if r["verdict"] == v)
                         for v in ("raises", "ties", "below")},
            "issue_earlier_is_record_best": sum(r["issue_earlier_is_record_best"] for r in raised),
        },
        "rows_21_31": {
            "nonsquares": len(split),
            "t584_formula_leaves": sum(len(r["t584_formula_leaves"]) for r in rows.values()),
            "record_leaves_strict": gaps,
            "record_leaves_weak": sorted(n for r in rows.values() for n in r["record_leaves_weak"]),
            "named_24": named_24,
            "record_leaves_strict_minus_named_24": sorted(set(gaps) - set(named_24)),
            "named_24_minus_record_leaves_strict": sorted(set(named_24) - set(gaps)),
            "family_by_kind": by_kind,
            "family_side_fails": [i["n"] for i in split if not i["side_settles"]],
        },
        "proof_md_table": proof_table,
        "uncovered_by_record_historical_extension": extension,
        "t584_formula_leaves_per_row": {str(k): len(r["t584_formula_leaves"]) for k, r in rows.items()},
    }
    # One line per summary key, per raised bound, per row and per count, so the receipt
    # stays a few hundred lines.
    parts = ['{"summary": {']
    parts += [f" {json.dumps(k)}: {json.dumps(v)}," for k, v in summary.items()]
    parts[-1] = parts[-1].rstrip(",")
    parts.append('}, "raised": [')
    parts += [f" {json.dumps(r)}," for r in raised]
    parts[-1] = parts[-1].rstrip(",")
    parts.append('], "rows": {')
    parts += [f" {json.dumps(str(k))}: {json.dumps(v)}," for k, v in rows.items()]
    parts[-1] = parts[-1].rstrip(",")
    parts.append('}, "split": [')
    parts += [f" {json.dumps(r)}," for r in split]
    parts[-1] = parts[-1].rstrip(",")
    parts.append("]}")
    receipt = "\n".join(parts) + "\n"
    json.loads(receipt)
    Path(sys.argv[6]).write_text(receipt, encoding="utf-8")
    sys.stdout.write(report(summary, raised) + "\n")
    return 0


def report(summary: dict[str, Any], raised: list[dict[str, Any]]) -> str:
    """The receipt's findings as text."""
    say = [
        "jlevy/squares#1501 against the record, lane-au-1229",
        "",
        "The 22 raised lower bounds against the largest lower bound the record holds:",
    ]
    for r in raised:
        step = f", border step from {r['border_step_from']}" if r["border_step_from"] else ""
        say.append(
            f"  {r['new']:17} ({r['from_table']}{step}): record {r['record_best']} from "
            f"{r['record_best_from']} [{r['record_best_rungs']}]; the issue's earlier bound "
            f"{r['issue_earlier']} is {r['issue_earlier_vs_record']}; {r['verdict']} by {r['gain']}"
        )
    v = summary["raised"]["verdicts"]
    say.append(f"  {v['raises']} raise, {v['ties']} tie, {v['below']} below; the issue's earlier "
               f"bound is the record's at {summary['raised']['issue_earlier_is_record_best']}.")
    tl = summary["transfer_laws"]
    say.append(f"  G-006 and G-007 applied to the 19 tables raise exactly these counts "
               f"({len(tl['raised_counts'])}), at the issue's values: "
               f"{tl['closure_equals_issue_at_the_22']}; beyond them: {tl['beyond_the_22'] or 'none'}.")
    rr = summary["rows_21_31"]
    say += [
        "",
        f"Rows 21 <= k <= 31, {rr['nonsquares']} nonsquares:",
        f"  T-584's formula alone leaves {rr['t584_formula_leaves']} below min{{K, sqrt(n + 5)}}, "
        f"by row {summary['t584_formula_leaves_per_row']}.",
        f"  The record before #1501 leaves {len(rr['record_leaves_strict'])} without the strict "
        f"form: {rr['record_leaves_strict']}.",
        f"  ... and {len(rr['record_leaves_weak'])} without the weak form: {rr['record_leaves_weak']}.",
        f"  The issue's 24: {rr['named_24']}; the record holds {rr['named_24_minus_record_leaves_strict']} "
        f"of them and leaves {rr['record_leaves_strict_minus_named_24']} besides.",
        "  family.csv by the result it cites (count, side settles, record holds the cited side, "
        "record settles the strict form, left by the record, the record's value from):",
    ]
    for kind, b in rr["family_by_kind"].items():
        say.append(f"    {kind}: {b['count']}, {b['side_settles']}, {b['record_holds_cited_side']}, "
                   f"{b['record_settles_strict']}, {b['not_held'] or 'none'}, {b['record_value_from']}")
    say.append(f"  family.csv sides that fail: {rr['family_side_fails'] or 'none'}.")
    say.append("")
    say.append("The counts the record leaves that family.csv settles with a #1461 cover:")
    for n, e in summary["uncovered_by_record_historical_extension"].items():
        say.append(f"  {n}: {e['witness']} + {e['periods']} periods = {e['side']}, mass {e['mass']} "
                   f"below {e['first_n']} by {e['slack']}, side^2 - n - 5 = {e['side_squared_minus_n_minus_5']}; "
                   f"T-550 holds this cover at periods {e['t550_holds_this_witness_at_periods']}; "
                   f"prices.csv's arithmetic and T-550 agree at all {e['rows_checked']} rows: "
                   f"{e['arithmetic_and_t550_agree_at_every_j']}")
    ok = all(e["agrees"] for e in summary["proof_md_table"].values())
    say.append("")
    say.append(f"PROOF.md's table of L^2 - n - 5, {len(summary['proof_md_table'])} rows, recomputed "
               f"exactly with each row's source count: all agree: {ok}.")
    return "\n".join(say)


if __name__ == "__main__":
    raise SystemExit(main())
