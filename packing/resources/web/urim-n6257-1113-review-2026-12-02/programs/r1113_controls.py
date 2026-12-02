"""Lane r1113: the controls of controls-plan.json, each against its stated outcome.

    python -I -B r1113_controls.py CERT PLAN.json N SIDE SHA256 OUT.json

Every whole-file control writes the modified packing as text, reads it back through the
reader and decides it by route G with methods A and B; K0 also runs route E. The two pair
decisions are memoized on the two poses, so a control that moves one square decides only
that square's pairs again; nothing else is carried from one control to the next.
"""

from __future__ import annotations

import functools
import json
import os
import sys
import time
from fractions import Fraction as Q

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import r1113_decide
import r1113_geometry as geo
import r1113_reader as reader

geo.margin = functools.cache(geo.margin)
geo.hull_overlap = functools.cache(geo.hull_overlap)

EPS = Q(1, 10**30)
Row = tuple[Q, Q, Q]


def cpu() -> float:
    t = os.times()
    return t.user + t.system + t.children_user + t.children_system


def decide(side: Q, rows: list[Row], exhaustive: bool = False) -> dict:
    cert = reader.read_text(reader.write_text(len(rows), side, rows))
    if cert.noncanonical or [(s.x, s.y, s.t) for s in cert.squares] != rows or cert.side != side:
        raise AssertionError("the writer and the reader disagree")
    facts = r1113_decide.decide(cert.side, cert.squares, exhaustive)
    facts["squares"] = cert.squares
    return facts


def is_refused(text: str) -> tuple[bool, str]:
    try:
        reader.read_text(text)
    except reader.Refused as error:
        return True, str(error)
    return False, ""


def brief(facts: dict) -> dict:
    return {
        "accepted": facts["accepted"],
        "overlapping_by_A": [list(p) for p in facts["overlapping_a"][:12]],
        "overlapping_pairs": len(facts["overlapping_a"]),
        "A_equals_B": facts["overlapping_a"] == facts["overlapping_b"],
        "wall_crossings": [list(c) for c in facts["crossings"][:12]],
        "wall_crossings_count": len(facts["crossings"]),
        "problems": facts["problems"],
    }


def kind(row: Row) -> str:
    return "aligned" if row[2] == 0 else "tilted"


def axis_vector(p, q, axis: int) -> tuple[Q, Q]:
    own = p if axis < 2 else q
    return ((own.c, own.s), (-own.s, own.c))[axis % 2]


def distinct_axes(p, q, axes: list[int]) -> list[int]:
    """The axes among ``axes`` that are distinct lines: parallel squares share theirs."""
    kept: list[int] = []
    for a in axes:
        ax, ay = axis_vector(p, q, a)
        if all(ax * axis_vector(p, q, b)[1] - ay * axis_vector(p, q, b)[0] != 0 for b in kept):
            kept.append(a)
    return kept


def moved_toward(squares, i: int, j: int, axis: int, by: Q) -> Row:
    """Square j (zero-based) moved toward square i along the pair's axis number ``axis``."""
    p, q = squares[i], squares[j]
    ax, ay = axis_vector(p, q, axis)
    along = (q.x - p.x) * ax + (q.y - p.y) * ay
    sign = 1 if along > 0 else -1
    return (q.x - sign * by * ax, q.y - sign * by * ay, q.t)


def main(argv: list[str]) -> int:
    path, plan_path, n_text, side_text, sha_text, out = argv[1:7]
    started, cpu0 = time.time(), cpu()
    with open(plan_path, encoding="utf-8") as stream:
        plan = {c["id"]: c for c in json.load(stream)["controls"]}
    with open(path, encoding="ascii") as stream:
        original_text = stream.read()
    cert = reader.read_path(path)
    n, side = cert.n, cert.side
    rows: list[Row] = [(s.x, s.y, s.t) for s in cert.squares]
    results: list[dict] = []

    def record(cid: str, variant: str, as_stated: bool, observed: dict) -> None:
        results.append({"id": cid, "variant": variant, "stated": plan[cid]["stated"], "as_stated": bool(as_stated), "observed": observed})
        print(f"{cid:4s} {variant:44s} {'as stated' if as_stated else 'NOT AS STATED'}", flush=True)

    # K0
    base = decide(side, rows, exhaustive=True)
    e = base["route_e"]
    ok = (
        base["accepted"]
        and n == int(n_text)
        and side == Q(side_text)
        and cert.sha256 == sha_text
        and e["overlapping"] == 0
        and e["overlapping_equals_route_g"]
        and e["touching_equals_route_g"]
    )
    record("K0", "the certificate", ok, {**brief(base), "n": n, "sha256": cert.sha256, "route_e": e, "candidates": base["candidates"], "touching": len(base["touching"])})
    margins, clear, squares = base["margins"], base["clearances"], base["squares"]
    partners: dict[int, set[int]] = {}
    for i, j in margins:
        partners.setdefault(i, set()).add(j)
        partners.setdefault(j, set()).add(i)

    # R1 to R4: the reader
    lines = original_text.split("\n")
    head = next(k for k, ln in enumerate(lines) if ln.strip() and not ln.lstrip().startswith("#"))
    first = head + 1
    variants = {
        "R1": [*lines[:head], f"{n + 1} {side}", *lines[first:]],
        "R2": [*lines[:first], lines[first] + " 0", *lines[first + 1 :]],
        "R3": [*lines[:first], " ".join([reader.decimal(rows[0][0], 20), *lines[first].split()[1:]]), *lines[first + 1 :]],
        "R4": [*lines[:head], f"{n} {side.numerator}/0", *lines[first:]],
    }
    check_first = lines[first].split() == [str(v) for v in rows[0]] and lines[head].split() == [str(n), str(side)]
    for cid, changed in variants.items():
        refused, why = is_refused("\n".join(changed))
        record(cid, "the file's text", refused and check_first, {"refused": refused, "reason": why})

    # D1: a copy appended
    picks = {"square 1": 0, "the last square": n - 1}
    for label, test in (("the first with t > 0", lambda t: t > 0), ("the first with t < 0", lambda t: t < 0)):
        found = next((k for k, row in enumerate(rows) if test(row[2])), None)
        if found is not None:
            picks[label] = found
    for label, k in picks.items():
        facts = decide(side, [*rows, rows[k]])
        m = facts["margins"]
        new = n + 1
        others = {j: m[(j, new)] for j in range(1, n + 1) if j != k + 1 and (j, new) in m}
        expected = {j: margins[(min(j, k + 1), max(j, k + 1))] for j in partners.get(k + 1, set())}
        ok = (
            not facts["accepted"]
            and facts["n"] == new
            and m.get((k + 1, new)) == -1
            and (k + 1, new) in facts["overlapping_a"]
            and (k + 1, new) in facts["overlapping_b"]
            and others == expected
        )
        record("D1", f"{label} (square {k + 1}) appended", ok, {**brief(facts), "margin_with_its_copy": str(m.get((k + 1, new))), "other_margins_equal_the_original's": others == expected})

    # D2
    facts = decide(side, [*rows[:-1], rows[0]])
    ok = not facts["accepted"] and facts["margins"].get((1, n)) == -1 and (1, n) in facts["overlapping_a"] and (1, n) in facts["overlapping_b"]
    record("D2", "the last row a copy of the first", ok, {**brief(facts), "margin_1_n": str(facts["margins"].get((1, n)))})

    # M1: an edge contact closed by a hair, per class
    seen: dict[str, tuple[int, int, int]] = {}
    for i, j in sorted(margins):
        if margins[(i, j)] != 0:
            continue
        label = "-".join(sorted((kind(rows[i - 1]), kind(rows[j - 1]))))
        if label in seen:
            continue
        axes = geo.axis_margins(squares[i - 1], squares[j - 1])
        zero = distinct_axes(squares[i - 1], squares[j - 1], [a for a in range(4) if axes[a] == 0])
        if len(zero) == 1:
            seen[label] = (i, j, zero[0])
        if len(seen) == 3:
            break
    for label, (i, j, axis) in sorted(seen.items()):
        changed = list(rows)
        changed[j - 1] = moved_toward(squares, i - 1, j - 1, axis, EPS)
        facts = decide(side, changed)
        on_axis = geo.axis_margins(facts["squares"][i - 1], facts["squares"][j - 1])[axis]
        ok = not facts["accepted"] and on_axis == -EPS and (i, j) in facts["overlapping_a"] and (i, j) in facts["overlapping_b"]
        record("M1", f"{label} pair ({i}, {j}), axis {axis}", ok, {**brief(facts), "margin_on_the_axis": str(on_axis), "pair_margin": str(facts["margins"][(i, j)])})
    if not seen:
        record("M1", "no edge contact in the facts", False, {})

    # M2: the least positive margin closed
    least = r1113_decide.least_positive(margins)
    if least is None:
        record("M2", "skipped: no positive margin among the candidates", True, {"skipped": True})
    else:
        (i, j), m_least = least
        axes = geo.axis_margins(squares[i - 1], squares[j - 1])
        axis = axes.index(m_least)
        for label, by, want in (("to contact", m_least, Q(0)), ("1e-30 past contact", m_least + EPS, -EPS)):
            changed = list(rows)
            changed[j - 1] = moved_toward(squares, i - 1, j - 1, axis, by)
            facts = decide(side, changed)
            new_axes = geo.axis_margins(facts["squares"][i - 1], facts["squares"][j - 1])
            pair_margin = facts["margins"][(i, j)]
            ok = new_axes[axis] == want
            if label != "to contact" and pair_margin < 0:
                ok = ok and not facts["accepted"] and (i, j) in facts["overlapping_a"] and (i, j) in facts["overlapping_b"]
            record("M2", f"pair ({i}, {j}), axis {axis}, {label}", ok, {**brief(facts), "least_positive_margin": reader.scientific(m_least), "margin_on_the_axis": str(new_axes[axis]), "pair_margin": reader.scientific(pair_margin), "another_axis_still_separates": pair_margin >= 0 and new_axes[axis] < 0})

    # M3
    changed = list(rows)
    changed[1] = (rows[0][0] + Q(1, 2), rows[0][1], rows[1][2])
    facts = decide(side, changed)
    ok = not facts["accepted"] and (1, 2) in facts["overlapping_a"] and (1, 2) in facts["overlapping_b"]
    record("M3", "square 2 half a unit from square 1", ok, {**brief(facts), "margin_1_2": str(facts["margins"].get((1, 2)))})

    # S1 to S3: the side rule
    q = side.denominator
    least_rt = min(min(cl[2], cl[3]) for cl in clear)
    for cid, label, delta, expect in (
        ("S1", "one unit of the side's denominator", Q(1, q), "refused"),
        ("S2", "1e-30", EPS, None),
        ("S3", "W", least_rt, "as the original"),
        ("S3", "W + 1e-30", least_rt + EPS, "refused"),
    ):
        facts = decide(side - delta, rows)
        crossing = sorted([(k + 1, "right") for k, cl in enumerate(clear) if cl[2] < delta] + [(k + 1, "top") for k, cl in enumerate(clear) if cl[3] < delta])
        rule = (
            facts["margins"] == margins
            and all(new == (old[0], old[1], old[2] - delta, old[3] - delta) for new, old in zip(facts["clearances"], clear, strict=True))
            and sorted(facts["crossings"]) == crossing
            and facts["accepted"] == (base["accepted"] and not crossing)
        )
        if expect == "refused":
            rule = rule and not facts["accepted"]
        if expect == "as the original":
            rule = rule and facts["accepted"] == base["accepted"]
        record(cid, f"the side lowered by {label}", rule, {**brief(facts), "delta": reader.scientific(delta), "least_right_or_top_clearance": str(least_rt)})

    # T1 to T3: tilted squares the wrong way round
    for label, test in (("t > 0", lambda t: t > 0), ("t < 0", lambda t: t < 0)):
        members = [k for k, row in enumerate(rows) if test(row[2])]
        if not members:
            continue
        for where, k in (("first", members[0]), ("middle", members[len(members) // 2]), ("last", members[-1])):
            changed = list(rows)
            changed[k] = (rows[k][0], rows[k][1], -rows[k][2])
            facts = decide(side, changed)
            ok = not facts["accepted"] and facts["overlapping_a"] == facts["overlapping_b"] and bool(facts["overlapping_a"] or facts["crossings"])
            record("T1", f"the {where} square with {label} (square {k + 1})", ok, brief(facts))
    tilted = [k for k, row in enumerate(rows) if row[2] != 0]
    facts = decide(side, [(x, y, -t) for x, y, t in rows])
    record("T2", f"all {len(tilted)} tilted squares", not facts["accepted"], brief(facts))
    fits, refused_count, disagreements = [], 0, 0
    for k in tilted:
        turned = reader.make(rows[k][0], rows[k][1], -rows[k][2])
        bad_wall = any(value < 0 for value in geo.clearances(turned, side))
        over_a = [j for j in sorted(partners.get(k + 1, set())) if geo.margin(turned, squares[j - 1]) < 0]
        over_b = [j for j in sorted(partners.get(k + 1, set())) if geo.hull_overlap(turned, squares[j - 1])[0]]
        disagreements += over_a != over_b
        if bad_wall or over_a:
            refused_count += 1
        else:
            fits.append(k + 1)
    record("T3", "each tilted square in turn (a measurement)", disagreements == 0, {"tilted": len(tilted), "refused": refused_count, "still_fit": fits, "A_and_B_disagree": disagreements})

    # G1 to G3: symmetries
    def same_margins(facts: dict) -> bool:
        return facts["margins"] == margins and facts["accepted"] == base["accepted"]

    facts = decide(side, [(y, x, -t) for x, y, t in rows])
    ok = same_margins(facts) and all(new == (old[1], old[0], old[3], old[2]) for new, old in zip(facts["clearances"], clear, strict=True))
    record("G1", "transposed", ok, brief(facts))
    facts = decide(side, [(side - x, y, -t) for x, y, t in rows])
    ok = same_margins(facts) and all(new == (old[2], old[1], old[0], old[3]) for new, old in zip(facts["clearances"], clear, strict=True))
    record("G2", "mirrored", ok, brief(facts))
    if any(t == -1 for _, _, t in rows):
        record("G3", "skipped: a row has t = -1", False, {})
    else:
        facts = decide(side, [(x, y, (t - 1) / (t + 1)) for x, y, t in rows])
        ok = same_margins(facts) and facts["clearances"] == clear
        record("G3", "every square a quarter turn", ok, brief(facts))

    good = sum(1 for r in results if r["as_stated"])
    summary = "EVERY_CONTROL_AS_STATED" if good == len(results) else "CONTROLS_NOT_AS_STATED"
    with open(out, "w", encoding="ascii") as stream:
        json.dump(
            {
                "program": "r1113_controls.py",
                "certificate_sha256": cert.sha256,
                "summary": f"{summary} {good} of {len(results)}",
                "results": results,
                "python": sys.version.split()[0],
                "cpu_seconds": round(cpu() - cpu0, 1),
                "wall_seconds": round(time.time() - started, 1),
            },
            stream,
            indent=1,
        )
        stream.write("\n")
    print(f"{summary} {good} of {len(results)}")
    return 0 if good == len(results) else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
