"""The controls of the frozen plan, run on a certificate (lane r264).

    python -I -B r264_controls.py CERT PLAN.json COUNT SHA256|- OUT.json

Each control of ``controls-plan.json`` is made from the certificate, decided by the
frozen checker and compared with the outcome the plan states. Prints one line per
control and EVERY_CONTROL_AS_STATED k of k, or the controls that came out otherwise.
"""

from __future__ import annotations

import hashlib
import json
import multiprocessing
import os
import sys
import time
from fractions import Fraction as F

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import r264_clip
import r264_decide
import r264_reader
import r264_sat

EPS = F(1, 10**30)
Row = tuple[F, F, F]
_ROWS: list[Row] = []


def reads(data: bytes) -> r264_reader.Certificate | None:
    try:
        return r264_reader.read_bytes(data)
    except r264_reader.ReadError:
        return None


def content_lines(lines: list[bytes]) -> list[int]:
    """Indices of the header and the rows among the file's lines."""
    out = []
    for index, line in enumerate(lines):
        stripped = line.strip(b" \t\r")
        if stripped and not stripped.startswith(b"#"):
            out.append(index)
    return out


def summary(decision: dict) -> dict:
    """What a control keeps of a decision."""
    pairs = decision["pairs"]
    walls = decision["walls"]
    return {
        "verdict": decision["verdict"],
        "problems": decision["problems"],
        "overlapping_by_a": len(pairs["overlapping_by_a"]),
        "overlapping_by_b": len(pairs["overlapping_by_b"]),
        "first_overlaps_by_a": pairs["overlapping_by_a"][:8],
        "disagreements": len(pairs["disagreements"]),
        "outside_by_a": len(walls["outside_by_a"]),
        "outside_by_b": len(walls["outside_by_b"]),
        "first_outside_by_a": walls["outside_by_a"][:8],
        "touching": pairs["touching_count"],
        "least_margin": pairs["least_margin"]["decimal"] if pairs["least_margin"] else None,
        "margin_multiset_sha256": pairs["margin_multiset_sha256"],
    }


def refused_by_both(decision: dict) -> bool:
    """Refused, with the two methods agreeing on every pair and wall."""
    return (
        decision["verdict"] == "REFUSE"
        and not decision["pairs"]["disagreements"]
        and decision["walls"]["outside_by_a"] == decision["walls"]["outside_by_b"]
        and "the methods' wall clearances differ" not in decision["problems"]
    )


def least_clearance(decision: dict, wall: str) -> F:
    return F(decision["walls"]["least"][wall]["clearance"])


def close_pair(rows: list[Row], i: int, j: int, extra: F = F(0)) -> Row:
    """Row ``j`` moved along the line of centres to the pair's contact, times 1 - extra."""
    num, den, _ = r264_sat.pair_factor(r264_sat.int_square(*rows[i]), r264_sat.int_square(*rows[j]))
    r = F(num, den) * (1 - extra)
    xi, yi, _ = rows[i]
    xj, yj, tj = rows[j]
    return (xi + r * (xj - xi), yi + r * (yj - yi), tj)


def _every_pair(part: tuple[int, int]) -> tuple[int, int, int, list]:
    """P3 and P4 on the pairs whose first index is ``residue`` modulo ``modulus``."""
    residue, modulus = part
    rows = _ROWS
    touching = overlapping = pairs = 0
    failures: list = []
    for i in range(residue, len(rows), modulus):
        for j in range(i + 1, len(rows)):
            pairs += 1
            at = close_pair(rows, i, j)
            past = close_pair(rows, i, j, EPS)
            ok_at = r264_decide.pair_a(rows[i], at)[0] == 0 and r264_decide.pair_b(rows[i], at) == 0
            ok_past = r264_decide.pair_a(rows[i], past)[0] < 0 and r264_decide.pair_b(rows[i], past) > 0
            touching += ok_at
            overlapping += ok_past
            if not (ok_at and ok_past) and len(failures) < 20:
                failures.append([i + 1, j + 1, bool(ok_at), bool(ok_past)])
    return pairs, touching, overlapping, failures


def direction(t: F) -> tuple[F, F]:
    return ((1 - t * t) / (1 + t * t), 2 * t / (1 + t * t))


def run(path: str, plan_path: str, count: int, digest: str | None, workers: int = 2) -> dict:
    with open(plan_path, "rb") as handle:
        plan_bytes = handle.read()
    plan = json.loads(plan_bytes)
    with open(path, "rb") as handle:
        data = handle.read()
    certificate = r264_reader.read_bytes(data)
    side, rows, n = certificate.side, certificate.rows, certificate.n
    base = r264_decide.decide(side, rows, workers)
    out: dict[str, dict] = {}

    def record(name: str, as_stated: bool, **facts: object) -> None:
        group = next(g for g, items in plan["controls"].items() if name in items)
        stated = plan["controls"][group][name]["outcome"]
        out[name] = {"stated": stated, "as_stated": bool(as_stated), **facts}
        print(f"{name}: {'as stated' if as_stated else 'NOT AS STATED'}", flush=True)

    # --- reader controls
    lines = data.split(b"\n")
    where = content_lines(lines)
    header, first, last = where[0], where[1], where[-1]

    def with_line(index: int, new: bytes | None) -> bytes:
        copy = list(lines)
        if new is None:
            del copy[index]
        else:
            copy[index] = new
        return b"\n".join(copy)

    head_tokens = lines[header].split()
    row_tokens = lines[first].split()

    def row_one(tokens: list[bytes]) -> bytes:
        return with_line(first, b" ".join(tokens))

    refusals = {
        "R01": with_line(header, str(n - 1).encode() + b" " + head_tokens[1]),
        "R02": with_line(header, str(n + 1).encode() + b" " + head_tokens[1]),
        "R03": with_line(last, None),
        "R04": b"\n".join([*lines[: last + 1], lines[last], *lines[last + 1 :]]),
        "R05": row_one([*row_tokens, b"0"]),
        "R06": row_one(row_tokens[:2]),
        "R07": row_one([b"1/0", *row_tokens[1:]]),
        "R08": row_one([b"1e0", *row_tokens[1:]]),
        "R09": row_one([b"+" + row_tokens[0].lstrip(b"-"), *row_tokens[1:]]),
        "R11": with_line(header, head_tokens[0] + b" -" + head_tokens[1]),
        "R12": with_line(header, head_tokens[0] + b" 0"),
        "R13": with_line(header, None),
        "R14": data[: len(data) // 2],
        "R15": with_line(first, lines[first].replace(b" ", b"\xc2\xa0", 1)),
        "R16": row_one([row_tokens[0][:1] + b" " + row_tokens[0][1:], *row_tokens[1:]]),
    }
    for name, mutated in refusals.items():
        record(name, mutated != data and reads(mutated) is None)
    nan = row_one([b"nan", *row_tokens[1:]])
    inf = row_one([b"inf", *row_tokens[1:]])
    record("R10", reads(nan) is None and reads(inf) is None)

    def same_packing(mutated: bytes) -> tuple[bool, r264_reader.Certificate | None]:
        cert = reads(mutated)
        return (cert is not None and cert.n == n and cert.side == side and cert.rows == rows, cert)

    def decided_alike(cert: r264_reader.Certificate) -> tuple[bool, dict]:
        decision = r264_decide.decide(cert.side, cert.rows, workers)
        alike = (
            decision["verdict"] == base["verdict"]
            and decision["pairs"]["margin_multiset_sha256"] == base["pairs"]["margin_multiset_sha256"]
            and decision["pairs"]["near"] == base["pairs"]["near"]
            and decision["walls"]["least"] == base["walls"]["least"]
            and decision["pairs"]["touching"] == base["pairs"]["touching"]
        )
        return alike, summary(decision)

    comment_at = next((k for k, line in enumerate(lines) if line.lstrip(b" \t").startswith(b"#")), None)
    if comment_at is None:
        mutated = b"# a comment\n" + data
    else:
        old = lines[comment_at]
        mutated = with_line(comment_at, old + b"!" if len(old) < 2 else old[:-1] + (b"!" if old[-1:] != b"!" else b"?"))
    same, cert = same_packing(mutated)
    new_digest = hashlib.sha256(mutated).hexdigest()
    record(
        "R17",
        same and new_digest != certificate.sha256 and (digest is None or new_digest != digest),
        sha256=new_digest,
        digest_stated=digest is not None,
    )
    for name, mutated in (
        ("R18", data.replace(b"\n", b"\r\n")),
        ("R19", b"\n".join(lines[k] for k in where) + b"\n"),
        (
            "R20",
            row_one(
                [
                    (b"-" if value < 0 else b"")
                    + f"{2 * abs(value.numerator)}/{2 * value.denominator}".encode()
                    for value in rows[0]
                ]
            ),
        ),
    ):
        same, cert = same_packing(mutated)
        alike, kept = decided_alike(cert) if same and cert is not None else (False, {})
        extra = {}
        if name == "R20" and cert is not None:
            extra = {"not_lowest_terms": cert.not_lowest_terms - certificate.not_lowest_terms}
            alike = alike and extra["not_lowest_terms"] == 3
        if name == "R18" and cert is not None:
            extra = {"carriage_returns": cert.carriage_returns}
        record(name, same and alike, changed=mutated != data, decision=kept, **extra)

    # --- side controls
    room = min(least_clearance(base, "right"), least_clearance(base, "top"))
    unit = F(1, side.denominator)
    for name, drop in (("S1", EPS), ("S2", unit)):
        decision = r264_decide.decide(side - drop, rows, workers)
        rule_refused = room < drop
        observed = refused_by_both(decision) if rule_refused else decision["verdict"] == "ACCEPT"
        record(
            name,
            observed,
            rule="refused" if rule_refused else "accepted",
            room=r264_decide.sci(room),
            drop=r264_decide.sci(drop),
            decision=summary(decision),
        )
    decision = r264_decide.decide(side - room, rows, workers)
    contacts = {wall for _, wall in decision["walls"]["contacts"]}
    record("S3", decision["verdict"] == "ACCEPT" and bool(contacts & {"right", "top"}), decision=summary(decision))
    decision = r264_decide.decide(side - room - EPS, rows, workers)
    record("S4", refused_by_both(decision) and decision["walls"]["outside_by_a"] != [], decision=summary(decision))
    left, bottom = least_clearance(base, "left"), least_clearance(base, "bottom")
    moved = [(x - left, y - bottom, t) for x, y, t in rows]
    tight = max(F(base["walls"]["extent_x"]), F(base["walls"]["extent_y"]))
    decision = r264_decide.decide(tight, moved, workers)
    record("S5", decision["verdict"] == "ACCEPT", side=r264_decide.fixed(tight), decision=summary(decision))
    decision = r264_decide.decide(tight - EPS, moved, workers)
    record("S6", refused_by_both(decision) and decision["walls"]["outside_by_a"] != [], decision=summary(decision))

    # --- pair controls
    i, j = (k - 1 for k in base["pairs"]["least_margin"]["pair"])
    for name, extra in (("P1", F(0)), ("P2", EPS)):
        changed = list(rows)
        changed[j] = close_pair(rows, i, j, extra)
        decision = r264_decide.decide(side, changed, workers)
        margin = r264_decide.pair_a(changed[i], changed[j])[0]
        common = r264_decide.pair_b(changed[i], changed[j])
        pair = [i + 1, j + 1]
        if name == "P1":
            ok = margin == 0 and common == 0 and pair in decision["pairs"]["touching"]
        else:
            ok = (
                refused_by_both(decision)
                and margin < 0
                and common > 0
                and pair in decision["pairs"]["overlapping_by_a"]
                and pair in [entry[:2] for entry in decision["pairs"]["overlapping_by_b"]]
            )
        record(
            name,
            ok,
            pair=pair,
            margin_by_a=r264_decide.sci(margin),
            area_by_b=r264_decide.sci(common),
            is_the_certificate=changed == rows,
            decision=summary(decision),
        )
    _ROWS[:] = rows
    parts = [(residue, workers) for residue in range(workers)]
    with multiprocessing.get_context("fork").Pool(workers) as pool:
        results = pool.map(_every_pair, parts)
    pairs = sum(r[0] for r in results)
    touching = sum(r[1] for r in results)
    overlapping = sum(r[2] for r in results)
    failures = [f for r in results for f in r[3]]
    all_pairs = n * (n - 1) // 2
    record("P3", pairs == all_pairs == touching, pairs=pairs, touching=touching, failures=failures)
    record("P4", pairs == all_pairs == overlapping, pairs=pairs, overlapping=overlapping)

    # --- wall controls
    at_ok = past_ok = 0
    nearest_counts = dict.fromkeys(r264_decide.WALLS, 0)
    for x, y, t in rows:
        clear = r264_sat.wall_clearances(r264_sat.int_square(x, y, t), side)
        k = min(range(4), key=lambda index: (clear[index], index))
        nearest_counts[r264_decide.WALLS[k]] += 1
        for extra in (F(0), EPS):
            step = clear[k] + extra
            nx = x - step if k == 0 else x + step if k == 1 else x
            ny = y - step if k == 2 else y + step if k == 3 else y
            square = r264_sat.int_square(nx, ny, t)
            signs = r264_sat.wall_signs(square, side)
            by_b = r264_clip.wall_clearances(r264_clip.corners(nx, ny, t), side)
            if extra == 0:
                at_ok += signs[k] == 0 and min(signs) >= 0 and by_b[k] == 0 and min(by_b) >= 0
            else:
                past_ok += signs[k] < 0 and by_b[k] == -EPS
    record("W1", at_ok == n, squares=n, inside_at_contact=at_ok, nearest_wall=nearest_counts)
    record("W2", past_ok == n, squares=n, outside=past_ok)

    # --- duplicates
    changed = [*rows[:-1], rows[0]]
    decision = r264_decide.decide(side, changed, workers)
    record(
        "D1",
        refused_by_both(decision)
        and [1, n, "1"] in decision["pairs"]["overlapping_by_b"]
        and r264_decide.pair_a(changed[0], changed[-1])[0] == -1
        and [1, n] in decision["pairs"]["identical"],
        decision=summary(decision),
        identical=decision["pairs"]["identical"],
    )
    longer = r264_reader.read_bytes(r264_reader.write_text(n + 1, side, [*rows, rows[0]]).encode())
    decision = r264_decide.decide(longer.side, longer.rows, workers)
    record(
        "D2",
        longer.n != count
        and refused_by_both(decision)
        and [1, n + 1, "1"] in decision["pairs"]["overlapping_by_b"],
        count_read=longer.n,
        count_claimed=count,
        decision=summary(decision),
    )

    # --- rotation
    t1 = r264_decide.decide(side, [(x, y, -t) for x, y, t in rows], workers)
    record("T1", refused_by_both(t1), decision=summary(t1))
    spread = [min(abs(c) for c in direction(t)) for _, _, t in rows]
    k = max(range(n), key=lambda index: (spread[index], -index))
    changed = list(rows)
    changed[k] = (rows[k][0], rows[k][1], -rows[k][2])
    decision = r264_decide.decide(side, changed, workers)
    record("T2", refused_by_both(decision), square=k + 1, tangent=r264_decide.sci(rows[k][2], 12), decision=summary(decision))
    t3 = r264_decide.decide(side, [(y, x, t) for x, y, t in rows], workers)
    record(
        "T3",
        t3["verdict"] == t1["verdict"]
        and len(t3["pairs"]["overlapping_by_a"]) == len(t1["pairs"]["overlapping_by_a"])
        and len(t3["pairs"]["overlapping_by_b"]) == len(t1["pairs"]["overlapping_by_b"])
        and len(t3["walls"]["outside_by_a"]) == len(t1["walls"]["outside_by_a"])
        and len(t3["walls"]["outside_by_b"]) == len(t1["walls"]["outside_by_b"])
        and not t3["pairs"]["disagreements"],
        decision=summary(t3),
    )

    # --- rewritings
    def clearance(decision: dict, wall: str) -> str:
        return decision["walls"]["least"][wall]["clearance"]

    def margins_kept(decision: dict) -> bool:
        return (
            decision["verdict"] == base["verdict"] == "ACCEPT"
            and decision["pairs"]["margin_multiset_sha256"] == base["pairs"]["margin_multiset_sha256"]
            and decision["pairs"]["least_margin"]["margin"] == base["pairs"]["least_margin"]["margin"]
        )

    decision = r264_decide.decide(side, [(y, x, -t) for x, y, t in rows], workers)
    swapped = {"left": "bottom", "bottom": "left", "right": "top", "top": "right"}
    record(
        "Y1",
        margins_kept(decision) and all(clearance(decision, a) == clearance(base, b) for a, b in swapped.items()),
        decision=summary(decision),
    )
    decision = r264_decide.decide(side, [(side - x, side - y, t) for x, y, t in rows], workers)
    turned = {"left": "right", "right": "left", "bottom": "top", "top": "bottom"}
    record(
        "Y2",
        margins_kept(decision) and all(clearance(decision, a) == clearance(base, b) for a, b in turned.items()),
        decision=summary(decision),
    )
    decision = r264_decide.decide(side, [(x, y, t if t == 1 else (1 + t) / (1 - t)) for x, y, t in rows], workers)
    record(
        "Y3",
        margins_kept(decision)
        and decision["walls"]["least"] == base["walls"]["least"]
        and [e[:2] + e[3:] for e in decision["pairs"]["near"]] == [e[:2] + e[3:] for e in base["pairs"]["near"]],
        rewritten=sum(1 for _, _, t in rows if t != 1),
        decision=summary(decision),
    )
    decision = r264_decide.decide(side, rows[::-1], workers)
    record("Y4", margins_kept(decision), decision=summary(decision))

    # --- contraction
    lam = F(base["contraction"]["lambda_star"])
    binding = base["contraction"]["binding_pair"]
    decision = r264_decide.decide(side, [(lam * x, lam * y, t) for x, y, t in rows], workers)
    record(
        "K1",
        not decision["pairs"]["overlapping_by_a"]
        and not decision["pairs"]["overlapping_by_b"]
        and binding in decision["pairs"]["touching"],
        lambda_star_is_one=lam == 1,
        one_minus_lambda_star=r264_decide.sci(1 - lam),
        binding_pair=binding,
        decision=summary(decision),
    )
    low = lam - EPS
    decision = r264_decide.decide(side, [(low * x, low * y, t) for x, y, t in rows], workers)
    record(
        "K2",
        binding in decision["pairs"]["overlapping_by_a"]
        and binding in [entry[:2] for entry in decision["pairs"]["overlapping_by_b"]]
        and not decision["pairs"]["disagreements"],
        decision=summary(decision),
    )

    planned = [name for group in plan["controls"].values() for name in group if name != "definition"]
    missing = [name for name in planned if name not in out]
    otherwise = [name for name, entry in out.items() if not entry["as_stated"]]
    return {
        "program": "r264_controls.py",
        "python": sys.version.split()[0],
        "file": os.path.basename(path),
        "file_sha256": certificate.sha256,
        "plan_sha256": hashlib.sha256(plan_bytes).hexdigest(),
        "claimed_count": count,
        "base": summary(base),
        "controls": out,
        "planned": len(planned),
        "run": len(out),
        "missing": missing,
        "not_as_stated": otherwise,
        "every_control_as_stated": not missing and not otherwise,
    }


def main(argv: list[str]) -> int:
    path, plan_path, count, digest, out_path = argv[1:6]
    started = time.time()
    result = run(path, plan_path, int(count), None if digest == "-" else digest)
    result["wall_seconds"] = round(time.time() - started, 1)
    with open(out_path, "w", encoding="ascii") as handle:
        json.dump(result, handle, indent=1)
        handle.write("\n")
    if result["every_control_as_stated"]:
        print(f"EVERY_CONTROL_AS_STATED {result['run']} of {result['planned']}")
        return 0
    print(f"NOT EVERY CONTROL: otherwise {result['not_as_stated']}, missing {result['missing']}")
    return 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
