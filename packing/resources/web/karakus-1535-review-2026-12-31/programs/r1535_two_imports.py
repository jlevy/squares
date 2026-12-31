"""Run the source's two whole-library check files under two narrower import lists.

`verification/Axioms.lean` and `verification/Signatures.lean` begin `import SquarePacking`.
A plain (non-`module`) file that imports the whole library maps about 66,000 files, and this
container's `vm.max_map_count` is 65,530, so Lean stops with "failed to read file". This
lane did not change that kernel setting. Instead each file is run twice with line 1 replaced,
and nothing else changed, so line numbers are the source's:

  A  every `public import` of `SquarePacking.lean` but `SquarePacking.CubePacking.Asymptotics`
  B  `SquarePacking.CubePacking.Asymptotics` alone, the one import that pulls in all of Mathlib

A check counts as passed if it has no error in at least one of the two runs. Lean reports an
unknown name as an error, so a check cannot pass in a run where its theorem is missing.

  prepare  PROJ OUTDIR          writes OUTDIR/{Axioms,Signatures}.{A,B}.lean
  report   PROJ OUTDIR          reads OUTDIR/{Axioms,Signatures}.{A,B}.txt, prints JSON

It runs nothing itself; r1535_probe.sh runs Lean on the prepared files.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

HEAVY = "SquarePacking.CubePacking.Asymptotics"
FILES = ("Axioms", "Signatures")
ERROR = re.compile(r"^[^\s:]+\.lean:(\d+):\d+: error")


def import_lists(proj: Path) -> dict[str, str]:
    root = (proj / "SquarePacking.lean").read_text(encoding="utf-8")
    mods = re.findall(r"^public import (\S+)$", root, re.MULTILINE)
    assert HEAVY in mods
    assert len(mods) == len(set(mods))
    return {"A": " ".join(f"import {m}" for m in mods if m != HEAVY), "B": f"import {HEAVY}"}


def units(name: str, lines: list[str]) -> list[tuple[int, int, str]]:
    """(first line, last line, label) of each check, 1-based."""
    out: list[tuple[int, int, str]] = []
    if name == "Axioms":
        start = None
        for i, line in enumerate(lines, 1):
            if line.startswith("/-- info:") and start is None:
                start = i
            if line.startswith("#print axioms "):
                assert start is not None
                assert lines[i - 2].startswith("#guard_msgs")
                out.append((start, i, line.split()[2]))
                start = None
        return out
    i = 0
    n = len(lines)
    while i < n:
        first = i
        # `open ... in` and `set_option ... in` lines directly above an example belong to it.
        while i < n and re.match(r"^(open|set_option) .* in$", lines[i]):
            i += 1
        if i < n and lines[i].startswith("example"):
            j = i + 1
            while j < n and (lines[j].startswith((" ", "\t")) or not lines[j].strip()):
                j += 1
            while not lines[j - 1].strip():
                j -= 1
            out.append((first + 1, j, f"example at line {i + 1}"))
            i = j
        else:
            i = max(i, first) + 1 if i == first else i
    return out


def prepare(proj: Path, out: Path) -> None:
    lists = import_lists(proj)
    for name in FILES:
        lines = (proj / "verification" / f"{name}.lean").read_text(encoding="utf-8").split("\n")
        assert lines[0] == "import SquarePacking"
        assert not any(re.match(r"^\s*import ", x) for x in lines[1:])
        for key, text in lists.items():
            (out / f"{name}.{key}.lean").write_text(
                "\n".join([text, *lines[1:]]), encoding="utf-8"
            )


def report(proj: Path, out: Path) -> int:
    result = {}
    bad = 0
    for name in FILES:
        lines = (proj / "verification" / f"{name}.lean").read_text(encoding="utf-8").split("\n")
        us = units(name, lines)
        errs: dict[str, list[int]] = {}
        for key in ("A", "B"):
            text = (out / f"{name}.{key}.txt").read_text(encoding="utf-8")
            # A run cut short proves nothing about the lines after the cut.
            assert "maximum number of errors" not in text
            assert "failed to read file" not in text
            errs[key] = sorted(
                {int(m.group(1)) for m in map(ERROR.match, text.split("\n")) if m}
            )
        covered = set()
        for a, b, _ in us:
            covered.update(range(a, b + 1))

        def ok(key: str, a: int, b: int, errs: dict[str, list[int]] = errs) -> bool:
            return not any(a <= e <= b for e in errs[key])

        in_a = [u for u in us if ok("A", u[0], u[1])]
        in_b = [u for u in us if ok("B", u[0], u[1])]
        neither = [u[2] for u in us if not ok("A", u[0], u[1]) and not ok("B", u[0], u[1])]
        only_b = [u[2] for u in us if not ok("A", u[0], u[1]) and ok("B", u[0], u[1])]
        bad += len(neither)
        result[name] = {
            "checks": len(us),
            "passed_under_A": len(in_a),
            "passed_under_B": len(in_b),
            "passed_only_under_B": len(only_b),
            "passed_under_neither": neither,
            "errors_outside_any_check_A": [e for e in errs["A"] if e not in covered],
            "errors_outside_any_check_B_count": len([e for e in errs["B"] if e not in covered]),
            "covering_checks": len([u for u in us if "SquareCovering" in u[2]])
            if name == "Axioms"
            else len([u for u in us if 7583 <= u[0] <= 8503]),
            "covering_checks_passed_under_A": len([u for u in in_a if "SquareCovering" in u[2]])
            if name == "Axioms"
            else len([u for u in in_a if 7583 <= u[0] <= 8503]),
        }
    json.dump(result, sys.stdout, indent=1, ensure_ascii=False)
    sys.stdout.write("\n")
    return 1 if bad else 0


if __name__ == "__main__":
    mode, proj_arg, out_arg = sys.argv[1:4]
    if mode == "prepare":
        prepare(Path(proj_arg), Path(out_arg))
        raise SystemExit(0)
    raise SystemExit(report(Path(proj_arg), Path(out_arg)))
