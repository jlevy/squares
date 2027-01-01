"""Run the source's two whole-library check files under three narrower import lists.

`verification/Axioms.lean` and `verification/Signatures.lean` begin `import SquarePacking`.
A plain (non-`module`) file that imports the whole library maps about 67,000 files, and this
container's `vm.max_map_count` is 65,530, so Lean stops with "failed to read file". This
lane did not change that kernel setting. Instead each file is run three times with line 1
replaced, and nothing else changed, so line numbers are the source's. The lists are in
r1543_import_lists.json, beside this file, and between them hold every `public import` of
`SquarePacking.lean` exactly once:

  A1  the `WastedSpace` and `Deficiency` imports
  A2  the rest, but `SquarePacking.CubePacking.Asymptotics`
  B   `SquarePacking.CubePacking.Asymptotics` alone, the one import that pulls in all of Mathlib

At the previous pin, 098ae00, A1 and A2 loaded as one list; at this pin they do not. The
split was found by trial: a file holding only the imports of a list must load.

A check counts as passed if it has no error in at least one of the runs. Lean reports an
unknown name as an error, so a check cannot pass in a run where its theorem is missing, and
a check that needs names from two lists passes in none and is reported.

  prepare  PROJ OUTDIR          writes OUTDIR/{Axioms,Signatures}.{A1,A2,B}.lean
  report   PROJ OUTDIR [OLD]    reads OUTDIR/{Axioms,Signatures}.{A1,A2,B}.txt, prints JSON

The report also counts the checks by the library directory the guarded theorem is in, the
checks on the theorems that issues 1543, 1544 and 1545 name (r1543_named.json, beside this
file), and, when OLD is given (a directory holding the two check files of the previous pin,
098ae00), the checks that are new at this pin: a guard whose theorem name the old file does
not guard, and an example whose text the old file does not contain.

It runs nothing itself; r1543_probe.sh runs Lean on the prepared files.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

FILES = ("Axioms", "Signatures")
ERROR = re.compile(r"^[^\s:]+\.lean:(\d+):\d+: error")


def import_lists(proj: Path) -> dict[str, str]:
    root = (proj / "SquarePacking.lean").read_text(encoding="utf-8")
    mods = re.findall(r"^public import (\S+)$", root, re.MULTILINE)
    assert len(mods) == len(set(mods))
    lists: dict[str, list[str]] = json.loads(
        Path(__file__).with_name("r1543_import_lists.json").read_text("utf-8")
    )
    listed = [m for group in lists.values() for m in group]
    # Every import of the root file is in exactly one list.
    assert sorted(listed) == sorted(mods)
    return {key: " ".join(f"import {m}" for m in group) for key, group in lists.items()}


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


def text_of(lines: list[str], unit: tuple[int, int, str]) -> str:
    return "\n".join(lines[unit[0] - 1 : unit[1]])


def report(proj: Path, out: Path, old: Path | None) -> int:
    keys = list(import_lists(proj))
    named = json.loads(Path(__file__).with_name("r1543_named.json").read_text("utf-8"))
    result = {}
    bad = 0
    for name in FILES:
        lines = (proj / "verification" / f"{name}.lean").read_text(encoding="utf-8").split("\n")
        us = units(name, lines)
        errs: dict[str, list[int]] = {}
        for key in keys:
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

        def passed(u: tuple[int, int, str], keys: list[str] = keys) -> bool:
            return any(ok(key, u[0], u[1]) for key in keys)

        neither = [u[2] for u in us if not passed(u)]
        bad += len(neither)
        entry: dict[str, object] = {"checks": len(us)}
        for key in keys:
            entry[f"passed_under_{key}"] = len([u for u in us if ok(key, u[0], u[1])])
            entry[f"errors_outside_any_check_{key}_count"] = len(
                [e for e in errs[key] if e not in covered]
            )
        entry["passed_under_at_least_one"] = len([u for u in us if passed(u)])
        entry["passed_under_none"] = neither
        if name == "Axioms":
            groups: dict[str, list[int]] = {}
            for u in us:
                key = ".".join(u[2].split(".")[:2])
                g = groups.setdefault(key, [0, 0])
                g[0] += 1
                g[1] += passed(u)
            entry["by_namespace_checks_and_passed"] = dict(sorted(groups.items()))
            by_name = {u[2]: u for u in us}
            for issue, names in named["axioms"].items():
                entry[f"issue_{issue}_named"] = {
                    n: ("not guarded" if n not in by_name else passed(by_name[n]))
                    for n in names
                }
            if old is not None:
                before = {
                    u[2]
                    for u in units(name, (old / "Axioms.lean").read_text("utf-8").split("\n"))
                }
                fresh = [u for u in us if u[2] not in before]
                entry["new_at_this_pin"] = len(fresh)
                entry["new_at_this_pin_passed"] = len([u for u in fresh if passed(u)])
                entry["guards_at_previous_pin"] = len(before)
                entry["guards_dropped_since_previous_pin"] = sorted(before - set(by_name))
        else:
            for issue, (first, last) in named["signature_lines"].items():
                inside = [u for u in us if first <= u[0] and u[1] <= last + 1]
                entry[f"issue_{issue}_lines_{first}_{last}"] = {
                    "examples": len(inside),
                    "passed": len([u for u in inside if passed(u)]),
                }
            if old is not None:
                old_lines = (old / "Signatures.lean").read_text("utf-8").split("\n")
                before_text = {text_of(old_lines, u) for u in units(name, old_lines)}
                fresh = [u for u in us if text_of(lines, u) not in before_text]
                entry["new_at_this_pin"] = len(fresh)
                entry["new_at_this_pin_passed"] = len([u for u in fresh if passed(u)])
                entry["examples_at_previous_pin"] = len(before_text)
        result[name] = entry
    json.dump(result, sys.stdout, indent=1, ensure_ascii=False)
    sys.stdout.write("\n")
    return 1 if bad else 0


if __name__ == "__main__":
    mode, proj_arg, out_arg = sys.argv[1:4]
    if mode == "prepare":
        prepare(Path(proj_arg), Path(out_arg))
        raise SystemExit(0)
    raise SystemExit(
        report(Path(proj_arg), Path(out_arg), Path(sys.argv[4]) if len(sys.argv) > 4 else None)
    )
