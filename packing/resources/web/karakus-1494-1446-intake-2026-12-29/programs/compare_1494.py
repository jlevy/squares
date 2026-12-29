"""Compare jlevy/squares#1494 with the lower bounds the record holds, exactly.

Written by lane-aq-1229 on 29 December 2026. It imports no program of the source. It
reads the record of the worktree it runs in and decides three things:

1. Each of the issue's 229 proposed sides against the largest lower bound the record
   holds at its count.
2. The general bound B(n) = min{k + 1, sqrt(n + 5), 4 + sqrt((k - 4)^2 + m)}, k = floor
   sqrt n, m = n - k^2, against the same, at every nonsquare 36 <= n <= 1024, decided
   exactly: B(n) > v is k + 1 > v, n + 5 > v^2 and (k - 4)^2 + m > (v - 4)^2 for v > 4.
3. B(n) against Hosono's closed form T-180 at every nonsquare 49 <= n <= 1024, on the
   80-digit decimals of `devtools.assemble_n1024_lower_bounds` (a tie is a difference
   below 1e-25, and the smallest strict difference is reported).

The record's lower bound at a count is the largest of: every `s(n) >= v` and `s(n) > v`
that a result's headline or claim states (`devtools.check_standing.stated_bounds`); T-550's
per-count values, which its claim does not state, from de Winter's bounds.csv at d195a287;
T-454's, from his Public-comparison.csv at 370c42de; the corollary s(n)^2 > n + 49/8 of
T-440 and T-454 for 10 <= k <= 20 and n <= (k + 1)^2 - 7; the verified and reported lower
lanes of the case records n <= 324; for every count, the universal floors and lanes
that `devtools.assemble_n1024_lower_bounds` derives (T-083, T-180 and the exact families
s(k^2 - d) = k for d <= 7); and the exact families past d = 7 that the register holds and
the assembly does not, s(k^2 - 8) = k for k >= 24 (T-540), s(k^2 - 9) = k for k >= 32
(T-548, reported) and s(k^2 - 10) = k for k >= 42 (T-555, reported), each giving
s(n) >= k at n = k^2 - d. The first run of 29 December omitted those three, so T-540
went unread at 721, 776 and 1016 (review B of PR 1495, finding B1). Since s is
nondecreasing, a lower bound held at a smaller count holds at every larger one, so the
record at n is the largest of those values over every count up to n, as
`devtools.lower_bound_claims`'s monotone floor reads it; the first two runs compared each
count only with what was stated there, so T-550's bounds at 444 and 1000 went unread at
445 and 1001 (review C of PR 1495, finding C1). The record also transfers lower bounds by
G-007's verified border step (T-365, T-396): s(n) + 1 >= s(n + 2 floor s(n) + 1), and since
floor s(n) >= floor v for a lower bound v at n, s(n) >= v' - 1 for any lower bound v' held
at n + 2 floor v + 1; repeated, this is the t-layer form. And it holds Karakuş's mid-row
family s(k^2 + k - 5) > k + 1/2 for k >= 6 (T-395, G-003), which no per-count reader sees.
The third run read neither, so T-454's bounds at 628 and 731 went unread at 531, 578, 579,
627 and 678 (review D of PR 1495, finding D1). The record is now the closure of the
per-count values under monotonicity and the border step, iterated to a fixpoint.

Reviews E and F of PR 1495 checked three more that are not read. G-008's
s(n) >= s(q^2 n) / q, with the best bound the record holds at q^2 n for q = 2 to 5 (the
universal floors, the families and G-003 beyond 1024, the closed record below it), raises
no count here. The general forms of the verified contraction rows of T-458, T-462 and
T-543, beyond the counts they state, reach at most 10 below 1024, down to 1014, so none of
1002 to 1013; carried down the border step from beyond 1024 they stay below B(n) there,
and they change no count. Green's s(k^2 + 1) family (T-485) would exceed the record at the
eleven counts k^2 + 1 from 442 to 962 and leave 12. Reported results are read here
(T-548, T-555 and T-550 among them), so its status is not the reason it is not: its
registered scope ends at 324, and the record's audit of 2 October 2026 found its printed
pattern fails for every k >= 4, so the record does not hold it as a family beyond its
scope. El Moumni's G-004 is literature with no registered result. This is the corrected
program, re-run the same day.

Usage, from packing/ of a checkout:
  PYTHONPATH=. .venv/bin/python -I PROGRAM . ROWS_JSON T550_CSV T454_CSV OUT_JSON
"""

from __future__ import annotations

import csv
import json
import math
import sys
from decimal import Decimal, getcontext
from fractions import Fraction
from pathlib import Path
from typing import Any

getcontext().prec = 80
GUARD = Decimal("1e-25")
#: The results this program's comparison registered (PR 1495): "the record" is the record
#: without them, as it stood on main when the lane first ran, so a value of #1494 is
#: never compared with itself.
UNDER_COMPARISON = frozenset({"T-584", "T-585"})


def main() -> int:
    packing = Path(sys.argv[1]).resolve()
    sys.path[:0] = [str(packing), str(packing / "src")]
    from devtools import assemble_n1024_lower_bounds as asm  # noqa: PLC0415
    from devtools import check_standing  # noqa: PLC0415
    from sqpack.yamlio import safe_load  # noqa: PLC0415

    rows = json.loads(Path(sys.argv[2]).read_text(encoding="utf-8"))
    results = safe_load((packing / "frontier/results.yaml").read_text(encoding="utf-8"))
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
    with Path(sys.argv[3]).open(newline="", encoding="utf-8") as stream:
        for row in csv.DictReader(stream):
            stated.setdefault(int(row["n"]), []).append(
                (Fraction(row["side"]), "T-550 (bounds.csv, d195a287)")
            )
    with Path(sys.argv[4]).open(newline="", encoding="utf-8") as stream:
        for row in csv.DictReader(stream):
            stated.setdefault(int(row["n"]), []).append(
                (Fraction(row["lower_bound"]), "T-454 (Public-comparison.csv, 370c42de)")
            )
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

    #: Exact families past the assembly's deficit 7: deficit -> (least k, result id).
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

    floors: dict[int, dict[str, Any]] = {}

    def candidates(n: int) -> list[tuple[Fraction, str]]:
        entry = floors.setdefault(n, asm.assemble_lower_bound_entry(n, intervals))
        found = list(stated.get(n, [])) + corollary(n) + family(n) + mid_row(n) + case_lanes(n)
        for key, label in (("t180_decimal_30", "T-180 floor"), ("t083_decimal_30", "T-083")):
            if entry.get(key):
                found.append((Fraction(Decimal(entry[key])), label))
        for lane in ("verified_lower_bound", "reported_lower_bound"):
            value = (entry.get(lane) or {}).get("value")
            if value is not None:
                source = (entry.get(f"{lane}_source") or {}).get("theorem_id")
                found.append((Fraction(str(value)), f"assembly {lane} ({source})"))
        return found

    #: The record at each count: (value, how it is held). Each count's own largest value,
    #: then closed under monotonicity (G-006) and G-007's border step to a fixpoint; a
    #: transfer replaces a value only when it is strictly larger.
    held: dict[int, tuple[Fraction, str]] = {}
    for count in range(2, 1025):
        held[count] = max(candidates(count), key=lambda c: c[0])
    own = dict(held)

    def named(count: int) -> str:
        value, how = held[count]
        return how if (value, how) != own[count] else f"{how} at n = {count}"

    #: How a value carried down by the border step is named: "less t" after its source,
    #: one for each step, which is G-007's t-layer form.
    border_note = " by G-007's border step (T-365, T-396)"
    #: How a value carried up is named, once however many counts it crosses.
    carry_note = ", carried up (G-006)"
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

    def record(n: int) -> tuple[Fraction, str]:
        return held[n]

    def b_exceeds(n: int, v: Fraction, *, strict: bool) -> bool:
        k = math.isqrt(n)
        m = n - k * k
        terms = [(Fraction(k + 1), v), (Fraction(n + 5), v * v if v > 0 else Fraction(-1))]
        if v > 4:
            terms.append((Fraction((k - 4) ** 2 + m), (v - 4) ** 2))
        return all(a > b if strict else a >= b for a, b in terms)

    def b_decimal(n: int) -> Decimal:
        k = math.isqrt(n)
        m = n - k * k
        return min(Decimal(k + 1), Decimal(n + 5).sqrt(), 4 + Decimal((k - 4) ** 2 + m).sqrt())

    report_rows = []
    for row in rows:
        n = row["n"]
        best = record(n)
        proposed = Fraction(row["proposed"])
        verdict = "improves" if proposed > best[0] else "ties" if proposed == best[0] else "below"
        report_rows.append(
            {
                "n": n,
                "proposed": row["proposed"],
                "issue_previous": f"{row['prev_rel']} {row['prev']}",
                "issue_source": row["source"],
                "record_best": f"{float(best[0]):.12f}",
                "record_best_from": best[1],
                "issue_previous_is_record_best": Fraction(row["prev"]) == best[0],
                "verdict": verdict,
                "b_n": f"{b_decimal(n):.12f}",
                "b_n_exceeds_record": b_exceeds(n, best[0], strict=True),
            }
        )

    general: dict[str, Any] = {"exceeds": [], "ties": 0, "below": 0}
    hosono: dict[str, Any] = {"strict": 0, "ties_by_gap": {}, "below": [], "least_margin": None}
    for n in range(36, 1025):
        k = math.isqrt(n)
        if k * k == n:
            continue
        best = record(n)
        if b_exceeds(n, best[0], strict=True):
            general["exceeds"].append(
                {"n": n, "b_n": f"{b_decimal(n):.12f}", "record": f"{float(best[0]):.12f}",
                 "from": best[1]}
            )
        elif b_exceeds(n, best[0], strict=False):
            general["ties"] += 1
        else:
            general["below"] += 1
        t180 = floors[n].get("t180_decimal_30")
        if n >= 49 and t180:
            margin = b_decimal(n) - Decimal(t180)
            if margin > GUARD:
                hosono["strict"] += 1
                if hosono["least_margin"] is None or margin < Decimal(hosono["least_margin"][1]):
                    hosono["least_margin"] = [n, f"{margin:.3e}"]
            elif abs(margin) <= GUARD:
                gap = str((k + 1) ** 2 - n)
                hosono["ties_by_gap"][gap] = hosono["ties_by_gap"].get(gap, 0) + 1
            else:
                hosono["below"].append(n)

    summary = {
        "rows": len(report_rows),
        "verdicts": {
            v: sum(1 for r in report_rows if r["verdict"] == v) for v in ("improves", "ties", "below")
        },
        "issue_previous_is_record_best": sum(
            1 for r in report_rows if r["issue_previous_is_record_best"]
        ),
        "rows_where_b_n_exceeds_record": [r["n"] for r in report_rows if r["b_n_exceeds_record"]],
        "general_bound_nonsquares_36_1024": {
            "exceeds_record": len(general["exceeds"]),
            "ties_record": general["ties"],
            "below_record": general["below"],
        },
        "against_t180_nonsquares_49_1024": hosono,
    }
    Path(sys.argv[5]).write_text(
        json.dumps(
            {"summary": summary, "general_exceeds": general["exceeds"], "rows": report_rows},
            indent=1,
        )
        + "\n",
        encoding="utf-8",
    )
    sys.stdout.write(json.dumps(summary, indent=1) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
