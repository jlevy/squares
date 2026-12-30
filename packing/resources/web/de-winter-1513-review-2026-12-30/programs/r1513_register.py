"""Issue 1513 against the lower bounds the record on main holds, by lane-r1513.

It reads the record as checks/record_1501.py of the packet
de-winter-five-units-2026-12-29 reads it (lane-au-1229, reviewed in pull request 1503),
and repeats that program's candidates: every bound a result's headline or claim states
(devtools.check_standing.stated_bounds), T-550's per-count values from de Winter's
bounds.csv at d195a287, T-454's from his Public-comparison.csv at 370c42de, T-585's 229
values, T-584's B(n), the corollary s(n)^2 > n + 49/8 of T-440 and T-454 for
10 <= k <= 20, the case records' lanes for n <= 324, the universal floors and exact
families of devtools.assemble_n1024_lower_bounds, the families past seven deletions
(T-540, T-548, T-555) and Karakus's mid-row family (T-395). It differs in three ways:

- T-591 and T-592 are now part of the record and are read like any other entry;
- every candidate carries the register entries it rests on, and the record is closed
  under monotonicity (G-006) and G-007's border step twice: once over the candidates
  whose entries all stand at V3 (the verified lane), and once over all of them (the
  registered lane, which adds the reported entries at V0);
- it decides the statements of issue 1513 and not those of issue 1501.

What it decides, exactly:

1. For each of the 26 raised bounds of improvements.csv: the largest lower bound of each
   lane at the count, the entries and rungs behind it, the gain over each, and the value
   the still unregistered lower_bounds_dec16/best.csv of issue 1290 (issue 1434) holds.
2. For each 7 <= k <= 31, claim A: whether each lane already gives
   s(k^2 + 1)^2 > k^2 + 13/2.
3. For each nonsquare 49 < n < 1024, claim B: whether each lane already gives
   s(n) >= k + 1 or s(n)^2 > n + 11/2; the row of family.csv, whether each lane holds
   the side that row cites, and the entries the row's source maps to.
4. What G-006 and G-007 add when the 21 new tables are entered: every count raised in
   each lane.

Usage, from packing/ of a checkout:
  .venv/bin/python -I PROGRAM . T550_CSV T454_CSV T585_ROWS_JSON FOLDER TABLES_JSON OUT_JSON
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
HALF11 = Fraction(11, 2)
Cand = tuple[Fraction, str]


def main() -> int:  # noqa: C901, PLR0912, PLR0915
    packing = Path(sys.argv[1]).resolve()
    sys.path[:0] = [str(packing), str(packing / "src")]
    from devtools import assemble_n1024_lower_bounds as asm  # noqa: PLC0415
    from devtools import check_standing  # noqa: PLC0415
    from sqpack.yamlio import safe_load  # noqa: PLC0415

    folder = Path(sys.argv[5])
    tables = json.loads(Path(sys.argv[6]).read_text(encoding="utf-8"))
    results = safe_load((packing / "frontier/results.yaml").read_text(encoding="utf-8"))
    rungs = {r["id"]: (r.get("verification"), r.get("confirmation")) for r in results["results"]}
    scopes = {r["id"]: set((r.get("scope") or {}).get("n_values") or []) for r in results["results"]}

    def entries_in(label: str) -> list[str]:
        return sorted(set(re.findall(r"T-\d{3}", label)))

    def verified(label: str) -> bool:
        """Every entry the candidate rests on stands at V3; a reported case lane does not."""
        if "reported" in label:
            return False
        return all(rungs.get(i, (None, None))[0] == "V3" for i in entries_in(label))

    def rung_of(label: str) -> str:
        ids = entries_in(label)
        return ", ".join(f"{i} {'/'.join(map(str, rungs.get(i, ('?', '?'))))}" for i in ids) or "universal floor"

    stated: dict[int, list[Cand]] = {}
    for record in results["results"]:
        scope = record.get("scope") or {}
        if scope.get("asymptotic"):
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
            stated.setdefault(int(row["n"]), []).append((Fraction(row["side"]), "T-550 (bounds.csv, d195a287)"))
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
        packing / "resources/web/wand125-closed-form-2026-10-14/square-packing/problems" / "closed-form/intervals.json.gz"
    )

    def case_lanes(n: int) -> list[Cand]:
        path = packing / f"frontier/n-{n:03d}.md"
        if not path.exists():
            return []
        front = safe_load(path.read_text(encoding="utf-8").split("---\n", 2)[1])
        found: list[Cand] = []

        def walk(node: Any) -> None:
            if isinstance(node, dict):
                for key, value in node.items():
                    if key in {"verified_lower_bound", "reported_lower_bound"} and isinstance(value, dict):
                        text = value.get("exact_form") or value.get("value")
                        lane = "verified" if key.startswith("verified") else "reported"
                        if text is not None:
                            try:
                                found.append((Fraction(str(text)), f"n-{n:03d}.md {lane} lane"))
                            except ValueError:
                                found.append((Fraction(str(value["value"])), f"n-{n:03d}.md {lane} lane"))
                    else:
                        walk(value)

        walk(front)
        return found

    families = {8: (24, "T-540"), 9: (32, "T-548"), 10: (42, "T-555")}

    def family(n: int) -> list[Cand]:
        k = math.isqrt(n - 1) + 1
        least = families.get(k * k - n)
        if least is not None and k >= least[0]:
            return [(Fraction(k), f"{least[1]} s(k^2 - {k * k - n}) = k")]
        return []

    def corollary(n: int) -> list[Cand]:
        k = math.isqrt(n)
        if 10 <= k <= 20 and k * k < n <= (k + 1) ** 2 - 7:
            root = (Decimal(8 * n + 49) / 8).sqrt() - GUARD
            return [(Fraction(root), "T-440/T-454 s(n)^2 > n + 49/8")]
        return []

    def mid_row(n: int) -> list[Cand]:
        k = math.isqrt(n)
        if k >= 6 and n == k * k + k - 5:
            return [(Fraction(2 * k + 1, 2), "T-395 s(k^2 + k - 5) > k + 1/2")]
        return []

    def b_floor(n: int) -> list[Cand]:
        k = math.isqrt(n)
        if n < 36 or k * k == n:
            return []
        m = n - k * k
        value = min(Decimal(k + 1), Decimal(n + 5).sqrt(), 4 + Decimal((k - 4) ** 2 + m).sqrt())
        return [(Fraction(value.quantize(Decimal("1e-40"), rounding=ROUND_FLOOR)), "T-584 B(n)")]

    floors: dict[int, dict[str, Any]] = {}

    def candidates(n: int) -> list[Cand]:
        entry = floors.setdefault(n, asm.assemble_lower_bound_entry(n, intervals))
        found = list(stated.get(n, [])) + corollary(n) + family(n) + mid_row(n) + case_lanes(n) + b_floor(n)
        for key, label in (("t180_decimal_30", "T-180 floor"), ("t083_decimal_30", "T-083")):
            if entry.get(key):
                found.append((Fraction(Decimal(entry[key])), label))
        for lane in ("verified_lower_bound", "reported_lower_bound"):
            value = (entry.get(lane) or {}).get("value")
            if value is not None:
                source = (entry.get(f"{lane}_source") or {}).get("theorem_id")
                if source in scopes and n not in scopes[source]:
                    continue  # a general statement beyond its registered scope
                word = "verified" if lane.startswith("verified") else "reported"
                found.append((Fraction(str(value)), f"assembly {word} lane ({source})"))
        found.append((Fraction(math.isqrt(n - 1) + 1 if math.isqrt(n) ** 2 == n else math.isqrt(n)), "area floor"))
        return found

    border_note = " by G-007's border step"
    carry_note = ", carried up (G-006)"

    def close(own: dict[int, Cand]) -> dict[int, Cand]:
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
                    held[count] = (held[count - 1][0], below if below.endswith(carry_note) else f"{below}{carry_note}")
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

    own_all: dict[int, Cand] = {}
    own_ver: dict[int, Cand] = {}
    for count in range(2, 1025):
        cands = candidates(count)
        own_all[count] = max(cands, key=lambda c: c[0])
        own_ver[count] = max((c for c in cands if verified(c[1])), key=lambda c: c[0])
    held_all, held_ver = close(own_all), close(own_ver)

    # the unregistered values of issue 1290's best.csv (issue 1434), from the folder's copy
    with (folder / "baseline/1290.csv").open(newline="", encoding="utf-8-sig") as stream:
        dec16 = {int(r["n"]): Fraction(r["side"]) for r in csv.DictReader(stream)}

    def show(v: Fraction) -> str:
        return f"{float(v):.10f}"

    # 1. the 26 bounds
    bounds = []
    for r in tables["improvements"]["rows"]:
        n, side = r["n"], Fraction(r["side"])
        va, ha = held_all[n]
        vv, hv = held_ver[n]
        bounds.append({
            "n": n, "relation": r["relation"], "side": r["side"], "table": r["table"], "periods": r["periods"],
            "verified_best": show(vv), "verified_from": hv, "verified_rungs": rung_of(hv),
            "gain_over_verified": show(side - vv),
            "registered_best": show(va), "registered_best_exact": str(va), "registered_from": ha,
            "registered_rungs": rung_of(ha), "gain_over_registered": show(side - va),
            "raises_registered": side > va or (side == va and False),
            "ties_registered": side == va,
            "author_prior": r["author_prior"], "author_prior_source": r["author_prior_source"],
            "author_prior_equals_registered": Fraction(r["author_prior"]) == va,
            "author_prior_vs_registered": show(Fraction(r["author_prior"]) - va),
            "issue_1290_unregistered": show(dec16[n]) if n in dec16 else None,
            "gain_over_issue_1290_unregistered": show(side - dec16[n]) if n in dec16 else None,
        })

    # 2. claim A
    capacity = []
    by_k_table = {row["k"]: row for row in tables["theorem_1"]["rows"]}
    for k in range(7, 32):
        n = k * k + 1
        need = k * k + Fraction(13, 2)
        row = {"k": k, "n": n}
        for word, held in (("verified", held_ver), ("registered", held_all)):
            v, how = held[n]
            row[f"{word}_best"] = show(v)
            row[f"{word}_from"] = how
            row[f"{word}_rungs"] = rung_of(how)
            row[f"{word}_settles"] = v * v > need or v >= k + 1
            row[f"{word}_squared_minus_k2_minus_13_2"] = show(v * v - need)
        row["table_of_folder"] = by_k_table.get(k, {}).get("table")
        row["table_new"] = by_k_table.get(k, {}).get("new")
        capacity.append(row)

    # 3. claim B
    with (folder / "family.csv").open(newline="", encoding="ascii") as stream:
        fam = {int(r["n"]): r for r in csv.DictReader(stream)}
    cited_entries = {
        "#1325": "T-440 (V3/C3), T-439",
        "#1325 and #1344": "T-440, T-454 (V3/C3): s(n)^2 > n + 49/8",
        "#1344": "T-454 (V3/C3)",
        "#1399": "T-540 (V3/C2)",
        "#1405": "T-542 (V3/C2)",
        "#1416": "T-541 (V3/C2)",
        "#1494": "T-585 (V0/C0)",
        "s(59) = 8": "case record n = 59",
        "s(75) = 9 / #1309": "T-424 (V3/C3)",
        "six deletions / #1290 and s(190)": "T-425, T-426, T-427 (V3/C3)",
        "historical": "T-550 (V0/C0) to 1000; unregistered beyond",
        "area": "T-592 (V0/C0) for the 11 tables of issue 1501; the 11 new tables unregistered",
        "periodic": "new, unregistered",
    }

    def settles(v: Fraction, n: int) -> bool:
        return v >= math.isqrt(n) + 1 or v * v > n + HALF11

    rows = []
    per_k: dict[int, dict[str, Any]] = {}
    new_names = set(tables["new_files"])
    for n in range(50, 1024):
        k = math.isqrt(n)
        if k * k == n:
            continue
        f = fam[n]
        src = f["proof_input"]
        kind = src.split("/")[0] if src.split("/")[0] in ("area", "periodic", "historical") else src
        cited_side_sq = Fraction(f["lower_side_squared"])
        vv, hv = held_ver[n]
        va, ha = held_all[n]
        new_table = src in new_names
        row = {
            "n": n, "k": k, "family_source": src, "family_kind": kind, "family_relation": f["relation"],
            "family_side": f["lower_side"], "new_table": new_table,
            "verified_best": show(vv), "verified_from": hv, "verified_settles": settles(vv, n),
            "verified_holds_cited_side": vv * vv >= cited_side_sq,
            "registered_best": show(va), "registered_from": ha, "registered_settles": settles(va, n),
            "registered_holds_cited_side": va * va >= cited_side_sq,
        }
        rows.append(row)
        b = per_k.setdefault(k, {
            "nonsquares": 0, "verified_settles": 0, "verified_open": [], "registered_settles": 0,
            "registered_open": [], "family_kinds": {}, "open_under_verified_by_family_kind": {},
            "open_under_registered_by_family_kind": {},
        })
        b["nonsquares"] += 1
        b["family_kinds"][kind] = b["family_kinds"].get(kind, 0) + 1
        if row["verified_settles"]:
            b["verified_settles"] += 1
        else:
            b["verified_open"].append(n)
            tag = kind + (" (new)" if new_table else "")
            b["open_under_verified_by_family_kind"].setdefault(tag, []).append(n)
        if row["registered_settles"]:
            b["registered_settles"] += 1
        else:
            b["registered_open"].append(n)
            tag = kind + (" (new)" if new_table else "")
            b["open_under_registered_by_family_kind"].setdefault(tag, []).append(n)

    # 4. the 21 tables entered, closed under G-006 and G-007
    new_values: dict[int, Cand] = {}
    for r in tables["improvements"]["rows"]:
        pass
    for name, t in tables["area_tables"].items():
        if t["new"]:
            new_values[t["n"]] = (Fraction(t["side"]), f"issue 1513 {name}")
    for name, t in tables["periodic_tables"].items():
        for row in t["periods"]:
            n, side = row["first_n"], Fraction(row["side"])
            if n <= 1024 and math.isqrt(n) ** 2 != n and n < (math.floor(side) + 1) ** 2 and (
                n not in new_values or side > new_values[n][0]
            ):
                new_values[n] = (side, f"issue 1513 {name} with {row['j']} periods")
    raised: dict[str, list[dict[str, Any]]] = {}
    for word, own, held in (("verified", own_ver, held_ver), ("registered", own_all, held_all)):
        with_new = dict(own)
        for n, cand in new_values.items():
            if cand[0] > with_new[n][0]:
                with_new[n] = cand
        after = close(with_new)
        raised[word] = [
            {"n": n, "new": show(after[n][0]), "how": after[n][1], "before": show(held[n][0]),
             "before_from": held[n][1], "gain": show(after[n][0] - held[n][0])}
            for n in range(2, 1025) if after[n][0] > held[n][0]
        ]
        # claim B once the 21 tables are entered
        open_after = [n for n in range(50, 1024) if math.isqrt(n) ** 2 != n and not settles(after[n][0], n)]
        raised[f"{word}_claim_B_open_after_the_21_tables"] = open_after
        raised[f"{word}_claim_A_open_after_the_21_tables"] = [
            k for k in range(7, 32)
            if not (after[k * k + 1][0] ** 2 > k * k + Fraction(13, 2))
        ]
    listed = {b["n"] for b in bounds}
    summary = {
        "bounds": {
            "count": len(bounds),
            "raise_the_registered_record": sum(1 for b in bounds if b["raises_registered"]),
            "tie": sum(1 for b in bounds if b["ties_registered"]),
            "below": sum(1 for b in bounds if not b["raises_registered"] and not b["ties_registered"]),
            "author_prior_equals_registered": sum(1 for b in bounds if b["author_prior_equals_registered"]),
        },
        "claim_A": {
            "verified_settles_k": [r["k"] for r in capacity if r["verified_settles"]],
            "registered_settles_k": [r["k"] for r in capacity if r["registered_settles"]],
        },
        "claim_B": {
            "nonsquares": len(rows),
            "verified_settles": sum(1 for r in rows if r["verified_settles"]),
            "registered_settles": sum(1 for r in rows if r["registered_settles"]),
            "registered_open": [r["n"] for r in rows if not r["registered_settles"]],
            "rows_where_no_lane_holds_the_cited_side": [
                r["n"] for r in rows if not r["registered_holds_cited_side"] and not r["new_table"]
            ],
        },
        "transfer": {
            "registered_counts_raised_by_the_21_tables": [r["n"] for r in raised["registered"]],
            "beyond_the_26": [r["n"] for r in raised["registered"] if r["n"] not in listed],
            "of_the_26_not_raised": sorted(listed - {r["n"] for r in raised["registered"]}),
        },
        "cited_entries": cited_entries,
    }
    parts = ['{"summary": {']
    parts += [f" {json.dumps(k)}: {json.dumps(v)}," for k, v in summary.items()]
    parts[-1] = parts[-1].rstrip(",")
    parts.append('}, "bounds": [')
    parts += [f" {json.dumps(r)}," for r in bounds]
    parts[-1] = parts[-1].rstrip(",")
    parts.append('], "claim_A": [')
    parts += [f" {json.dumps(r)}," for r in capacity]
    parts[-1] = parts[-1].rstrip(",")
    parts.append('], "claim_B_per_k": {')
    parts += [f" {json.dumps(str(k))}: {json.dumps(v)}," for k, v in per_k.items()]
    parts[-1] = parts[-1].rstrip(",")
    parts.append('}, "transfer": {')
    parts += [f" {json.dumps(k)}: {json.dumps(v)}," for k, v in raised.items()]
    parts[-1] = parts[-1].rstrip(",")
    parts.append('}, "claim_B_rows": [')
    parts += [f" {json.dumps(r)}," for r in rows]
    parts[-1] = parts[-1].rstrip(",")
    parts.append("]}")
    receipt = "\n".join(parts) + "\n"
    json.loads(receipt)
    Path(sys.argv[7]).write_text(receipt, encoding="utf-8")

    say = ["issue 1513 against the record on main, lane-r1513", "", "The 26 bounds (new; verified lane; registered lane; issue 1290 unregistered):"]
    for b in bounds:
        say.append(
            f"  s({b['n']}) {b['relation']} {b['side']}: verified {b['verified_best']} [{b['verified_rungs']}] +{b['gain_over_verified']}; "
            f"registered {b['registered_best']} from {b['registered_from']} [{b['registered_rungs']}] +{b['gain_over_registered']}; "
            f"author's prior {b['author_prior']} ({b['author_prior_source']}) minus registered {b['author_prior_vs_registered']}; "
            f"1290: {b['issue_1290_unregistered']}"
        )
    say.append(f"  {json.dumps(summary['bounds'])}")
    say += ["", "Claim A, s(k^2 + 1)^2 > k^2 + 13/2, by lane:"]
    for r in capacity:
        say.append(
            f"  k = {r['k']}: verified {r['verified_best']} ({'settles' if r['verified_settles'] else 'open'}; {r['verified_from']}); "
            f"registered {r['registered_best']} ({'settles' if r['registered_settles'] else 'open'}; {r['registered_from']}); "
            f"folder table {r['table_of_folder']}{' NEW' if r['table_new'] else ''}"
        )
    say += ["", "Claim B per k: nonsquares; settled by the verified lane; by the registered lane; open under each by the kind family.csv cites:"]
    for k, b in per_k.items():
        say.append(
            f"  k = {k}: {b['nonsquares']}; {b['verified_settles']}; {b['registered_settles']}; "
            f"verified-open {json.dumps(b['open_under_verified_by_family_kind'])}; registered-open {json.dumps(b['open_under_registered_by_family_kind'])}"
        )
    say.append(f"  {json.dumps(summary['claim_B'])}")
    say += ["", "The 21 new tables entered and closed under G-006 and G-007:"]
    say.append(f"  registered lane, counts raised: {summary['transfer']['registered_counts_raised_by_the_21_tables']}")
    say.append(f"  beyond the 26: {summary['transfer']['beyond_the_26']}; of the 26 not raised: {summary['transfer']['of_the_26_not_raised']}")
    for word in ("verified", "registered"):
        say.append(f"  claim B open after the tables, {word} lane: {len(raised[f'{word}_claim_B_open_after_the_21_tables'])}"
                   f" {raised[f'{word}_claim_B_open_after_the_21_tables'] if word == 'registered' else ''}")
        say.append(f"  claim A open after the tables, {word} lane: {raised[f'{word}_claim_A_open_after_the_21_tables']}")
    sys.stdout.write("\n".join(say) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
