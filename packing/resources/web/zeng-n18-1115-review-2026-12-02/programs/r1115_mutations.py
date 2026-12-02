"""C4 of the review plan for issue 1115: the source's verify.py, replayed and mutated.

Usage: python -I r1115_mutations.py PATH_TO_SOURCE_verify.py

Copies the source's script into a fresh temporary directory per run, applies one textual
mutation, and runs the copy with the same interpreter as `-I` (and once as `-I -O`).
Reports, per run, the exit status and the last line of output. A mutation is *refused*
when the run exits non-zero. Written after the checker freezes, once verify.py had been
read; it decides nothing by itself.
"""

from __future__ import annotations

import hashlib
import json
import subprocess
import sys
import tempfile
from pathlib import Path

MUTATIONS: list[tuple[str, str, list[tuple[str, str]], list[str]]] = [
    # (name, what it tests, [(old, new), ...], extra interpreter flags)
    ("as-published", "the script as retained", [], []),
    ("M1a threshold 4.83", "upper end raised; the script pins d1 = 4r/3", [("F('0.824')", "F('0.83')")], []),
    (
        "M1b threshold 4.83, pin removed",
        "upper end raised and the d1 = 4r/3 assertion deleted: the slacks must fail",
        [("F('0.824')", "F('0.83')"), ("    assert d1 == 4*r/3\n", "")],
        [],
    ),
    (
        "M1c threshold 4.9, pin removed",
        "as M1b at 4.9",
        [("F('0.824')", "F('0.9')"), ("    assert d1 == 4*r/3\n", "")],
        [],
    ),
    (
        "M1d lower end 4.6, pin kept",
        "lower end moved below 4.618, where h = d - r is not positive",
        [("F('0.82')", "F('0.6')")],
        [],
    ),
    ("M2a r = 0.62", "a diamond too large for a 36 degree tilt", [("F('0.618')", "F('0.62')")], []),
    ("M2b r = 0.6181", "a diamond just too large", [("F('0.618')", "F('0.6181')")], []),
    (
        "M2c r = 0.61, pin removed",
        "a smaller diamond at the same threshold: the method no longer reaches 4.824",
        [("F('0.618')", "F('0.61')"), ("    assert d1 == 4*r/3\n", "")],
        [],
    ),
    (
        "M3a one gap removed",
        "the enumeration over 8 gaps instead of 9",
        [("gaps = list(product(range(3), repeat=2))", "gaps = list(product(range(3), repeat=2))[:-1]")],
        [],
    ),
    (
        "M3b row rule weakened",
        "shared-row rule only for equal gap rows",
        [("if i != a and abs(j-b) <= 1:", "if i != a and abs(j-b) <= 0:")],
        [],
    ),
    (
        "M3c same-gap rule removed",
        "equal pairs no longer skipped",
        [("        if (i,j) == (a,b):\n            continue\n", "")],
        [],
    ),
    (
        "M4a one slack reversed",
        "the same-gap overlap slack with its sign flipped",
        [("'same-gap diamond overlap': r-h,", "'same-gap diamond overlap': h-r,")],
        [],
    ),
    (
        "M4b final inequality reversed",
        "the disjoint-ranges slack with its sign flipped",
        [("'diamond disjoint ranges': d-4*h,", "'diamond disjoint ranges': 4*h-d,")],
        [],
    ),
    ("M5a as published under -O", "assertions stripped", [], ["-O"]),
    (
        "M5b r = 0.62 under -O",
        "a failing mutation with assertions stripped: does any check survive?",
        [("F('0.618')", "F('0.62')")],
        ["-O"],
    ),
    (
        "M5c final inequality reversed under -O",
        "as M4b with assertions stripped",
        [("'diamond disjoint ranges': d-4*h,", "'diamond disjoint ranges': 4*h-d,")],
        ["-O"],
    ),
]


def main() -> int:
    src = Path(sys.argv[1])
    text = src.read_text(encoding="utf-8")
    out = {
        "source": src.name,
        "sha256": hashlib.sha256(src.read_bytes()).hexdigest(),
        "interpreter": sys.version.split()[0],
        "runs": [],
    }
    for name, what, edits, flags in MUTATIONS:
        mutated = text
        for old, new in edits:
            if mutated.count(old) != 1:
                raise SystemExit(f"{name}: pattern {old!r} occurs {mutated.count(old)} times")
            mutated = mutated.replace(old, new)
        with tempfile.TemporaryDirectory() as tmp:
            copy = Path(tmp) / "verify.py"
            copy.write_text(mutated, encoding="utf-8")
            res = subprocess.run(
                [sys.executable, "-I", *flags, str(copy)],
                capture_output=True,
                text=True,
                cwd=tmp,
                timeout=120,
                check=False,
            )
        lines = (res.stdout + res.stderr).strip().splitlines()
        out["runs"].append(
            {
                "name": name,
                "tests": what,
                "flags": flags,
                "exit": res.returncode,
                "refused": res.returncode != 0,
                "stdout": res.stdout.strip().splitlines(),
                "last_line": lines[-1] if lines else "",
            }
        )
    json.dump(out, sys.stdout, indent=1)
    print()
    return 0


if __name__ == "__main__":
    sys.exit(main())
