#!/usr/bin/env python3
"""Altered certificates, each given to every checker that accepted the original.

Written by lane-r1553. Standard library only; it imports `r1553_sat` from its own
directory for exact corners and gaps while building the alterations, and runs three
checkers as child processes on the same bytes:

- `main`: `r1553_main_routes.py`, this repository's reader and two exact routes;
- `own`: `r1553_sat.py`, the lane's separating-edge check;
- `reporter`: the issue's `check266.py`, unchanged, in a fresh directory that holds only
  the altered file under the name the script opens (`cert266.txt`), under `env -i`, with
  `-I`, inside a new network namespace (`unshare -rn`). The script has no exit status of
  its own and no count check, so it is read as accepting exactly when it exits 0 and its
  one output line is `266 squares, 0 overlaps, side <number> True`.

The alterations, by name:

- `original`: the posted bytes. Every checker must accept.
- `pair-closed-short` / `pair-closed-past`: line B of the tightest pair (A, B) moved
  towards A's centre by k and k + 1 steps of 1e-14 along a fixed 30-place direction, k the
  greatest count at which the exact gap is still nonnegative. The first must be accepted
  and the second refused, which shows the refusal is sharp to 1e-14.
- `wall-short` / `wall-past`: a square touching the right wall moved right by 4e-13 and by
  1e-12. As posted that square stands 4.4e-13 inside the box [0, CLAIM]^2, and the claim
  exceeds the exact extent by 9.4e-13, so the first stays inside the posted box and the
  second leaves it and makes the extent exceed the claim.
- `duplicate-replacing`: line 2 replaced by line 1. `duplicate-appended`: line 1 again at
  the end, 267 lines.
- `dropped`: the last line removed, 265 lines.
- `two-fields`: the third field of line 5 removed. `not-a-number`: its third field `nan`.
- `rotated`: an upright square inside the upright block given t = 0.2.
- `claim-below-side`: the posted bytes against a claim of the exact side less 1e-20
  (`main` and `own` only: the reporter's script fixes its claim in its text).

    python3 -I r1553_controls.py PYTHON PACKING_DIR CERT REPORTER_SCRIPT SCRATCH OUT.json
"""

from __future__ import annotations

import hashlib
import json
import re
import shutil
import subprocess
import sys
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import r1553_sat as sat  # noqa: E402

N = 266
CLAIM = "16.822244266446"
STEP = Fraction(1, 10**14)
REPORTER_ACCEPTS = re.compile(r"266 squares, 0 overlaps, side [0-9.]+ True\n\Z")


def fixed(value: Fraction, places: int = 30) -> str:
    scaled = value * 10**places
    if scaled.denominator != 1:
        message = "not a terminating decimal at this many places"
        raise ValueError(message)
    sign = "-" if scaled < 0 else ""
    digits = str(abs(scaled.numerator)).rjust(places + 1, "0")
    return f"{sign}{digits[:-places]}.{digits[-places:]}"


def text_of(rows: list[list[str]]) -> bytes:
    return "".join(" ".join(row) + "\n" for row in rows).encode("ascii")


def pair_alterations(rows: list[list[str]], a: int, b: int) -> tuple[bytes, bytes, int]:
    ax, ay = Fraction(rows[a][0]), Fraction(rows[a][1])
    bx, by, bt = (Fraction(field) for field in rows[b])
    length = float((ax - bx) ** 2 + (ay - by) ** 2) ** 0.5
    dx = Fraction(round(float(ax - bx) / length * 10**15), 10**15)
    dy = Fraction(round(float(ay - by) / length * 10**15), 10**15)
    first = sat.corners(ax, ay, Fraction(rows[a][2]))

    def gap(k: int) -> Fraction:
        return sat.gap(first, sat.corners(bx + k * STEP * dx, by + k * STEP * dy, bt))

    k = 0
    while gap(k + 1) >= 0:
        k += 1
        if k > 10**4:
            message = "the pair does not close"
            raise ArithmeticError(message)

    def moved(count: int) -> bytes:
        out = [list(row) for row in rows]
        out[b] = [fixed(bx + count * STEP * dx), fixed(by + count * STEP * dy), rows[b][2]]
        return text_of(out)

    return moved(k), moved(k + 1), k


def alterations(raw: bytes, a: int, b: int) -> dict[str, tuple[bytes, bool, dict[str, object]]]:
    rows = [line.split(" ") for line in raw.decode("ascii").splitlines()]
    out: dict[str, tuple[bytes, bool, dict[str, object]]] = {"original": (raw, True, {})}
    short, past, k = pair_alterations(rows, a, b)
    note: dict[str, object] = {"lines": [a + 1, b + 1], "steps_of_1e-14": k}
    out["pair-closed-short"] = (short, True, note)
    out["pair-closed-past"] = (past, False, {"lines": [a + 1, b + 1], "steps_of_1e-14": k + 1})
    top = max(Fraction(row[0]) for row in rows if row[2] == "0")
    wall = next(i for i, row in enumerate(rows) if row[2] == "0" and Fraction(row[0]) == top)
    for name, shift, expect in (
        ("wall-short", Fraction(4, 10**13), True),
        ("wall-past", Fraction(1, 10**12), False),
    ):
        changed = [list(row) for row in rows]
        changed[wall][0] = fixed(Fraction(rows[wall][0]) + shift)
        out[name] = (text_of(changed), expect, {"line": wall + 1, "moved_right_by": str(shift)})
    changed = [list(row) for row in rows]
    changed[1] = list(rows[0])
    out["duplicate-replacing"] = (text_of(changed), False, {"line": 2, "copy_of": 1})
    out["duplicate-appended"] = (text_of([*rows, rows[0]]), False, {"lines": N + 1})
    out["dropped"] = (text_of(rows[:-1]), False, {"lines": N - 1})
    changed = [list(row) for row in rows]
    changed[4] = rows[4][:2]
    out["two-fields"] = (text_of(changed), False, {"line": 5})
    changed = [list(row) for row in rows]
    changed[4] = [*rows[4][:2], "nan"]
    out["not-a-number"] = (text_of(changed), False, {"line": 5})
    inner = next(
        i
        for i, row in enumerate(rows)
        if row[2] == "0" and 8 < Fraction(row[0]) < 9 and 10 < Fraction(row[1]) < 11
    )
    changed = [list(row) for row in rows]
    changed[inner][2] = "0.2"
    out["rotated"] = (text_of(changed), False, {"line": inner + 1, "t": "0.2"})
    return out


def run(command: list[str], cwd: Path) -> tuple[int, str]:
    done = subprocess.run(  # noqa: S603
        command, cwd=cwd, capture_output=True, text=True, timeout=600, check=False
    )
    return done.returncode, done.stdout


def main() -> int:
    python, packing, cert, reporter, scratch, out_path = sys.argv[1:7]
    scratch_dir = Path(scratch)
    raw = Path(cert).read_bytes()
    base = sat.decide(Path(cert), N, Fraction(CLAIM))
    a, b = (int(v) - 1 for v in base["least_gap_pair_lines"])  # type: ignore[union-attr]
    side = Fraction(str(base["side"]))
    rows: dict[str, dict[str, object]] = {}
    jobs = [(name, data, expect, note, CLAIM) for name, (data, expect, note) in
            alterations(raw, a, b).items()]
    jobs.append(("claim-below-side", raw, False, {"claim": "side - 1e-20"},
                 fixed(side - Fraction(1, 10**20))))
    for name, data, expect, note, claim in jobs:
        folder = scratch_dir / name
        shutil.rmtree(folder, ignore_errors=True)
        folder.mkdir(parents=True)
        target = folder / "cert266.txt"
        target.write_bytes(data)
        main_code, main_out = run(
            [python, "-I", str(HERE / "r1553_main_routes.py"), packing, str(target), str(N), claim],
            scratch_dir,
        )
        own_code, own_out = run(
            [python, "-I", str(HERE / "r1553_sat.py"), str(target), str(N), claim], scratch_dir
        )
        main_json, own_json = json.loads(main_out), json.loads(own_out)
        verdicts: dict[str, object] = {"main": main_code == 0, "own": own_code == 0}
        detail: dict[str, object] = {
            "main": main_json.get("refused_by_reader")
            or [
                failure
                for box in ("as_posted", "exact_side")
                for route in ("exact_verify", "independent")
                for failure in main_json.get(box, {}).get(route, {}).get("failures", [])
            ][:2]
            or {"side_at_most_claim": main_json.get("side_at_most_claim")},
            "own": own_json.get("refused")
            or {key: own_json.get(key) for key in ("overlapping_pairs", "side_at_most_claim")},
        }
        if claim == CLAIM:
            code, output = run(
                ["unshare", "-rn", "env", "-i", python, "-I", reporter], folder
            )
            verdicts["reporter"] = code == 0 and REPORTER_ACCEPTS.fullmatch(output) is not None
            detail["reporter"] = {"exit": code, "stdout": output[:200]}
        else:
            verdicts["reporter"] = None
        rows[name] = {
            "sha256": hashlib.sha256(data).hexdigest(),
            "bytes": len(data),
            "expected_accepted": expect,
            "alteration": note,
            "accepted": verdicts,
            "as_expected": all(v is None or v is expect for v in verdicts.values()),
            "detail": detail,
        }
        shutil.rmtree(folder)
    result = {
        "certificate_sha256": hashlib.sha256(raw).hexdigest(),
        "reporter_script_sha256": hashlib.sha256(Path(reporter).read_bytes()).hexdigest(),
        "claim": CLAIM,
        "controls": rows,
        "all_as_expected": all(row["as_expected"] for row in rows.values()),
    }
    Path(out_path).write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    for name, row in rows.items():
        sys.stdout.write(f"{name}: expected {row['expected_accepted']}, got {row['accepted']}\n")
    sys.stdout.write(f"all as expected: {result['all_as_expected']}\n")
    return 0 if result["all_as_expected"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
