"""Statement mutants for control K3 of review lane r1297.

Written after the freeze. It reads the source's audit input `Kit/audit/CheckTriGeo.lean`,
whose first long `example` spells out the final statement under the hypothesis
`Resolved Fits`, and writes copies in which that statement is changed in one place. Each
copy must fail to elaborate against `exact_eleven h`; a copy that passes would mean the
audit does not bind the statement it prints. The copies are derived from the source's
file and are not retained; `r1297_build.py --audits DIR --audit NAME...` runs them and
its receipt is.

- `MutantSide.lean`: `4+6*p` becomes `4+7*p` in every occurrence (a different number).
- `MutantClosed.lean`: `interior (Wheel.square a (f i))` and `... (f j)` lose `interior`
  (disjoint closed tiles in place of disjoint interiors).
- `MutantCount.lean`: `.ncard=8 := exact_eleven h` becomes `.ncard=4 := exact_eleven h`.
- `MutantRange.lean`: the enclosure's upper end `3.8770836` becomes `3.8770835`, which
  would put the side at exactly that rational.
- `Unchanged.lean`: the audit as published, as the positive control.

Usage: `python3 r1297_mutants.py CheckTriGeo.lean OUT_DIRECTORY`.
"""

from __future__ import annotations

import sys
from pathlib import Path

MUTANTS = {
    "MutantSide.lean": [("4+6*p", "4+7*p")],
    "MutantClosed.lean": [
        ("Disjoint (interior (Wheel.square a (f i)))", "Disjoint (Wheel.square a (f i))"),
        ("(interior (Wheel.square a (f j)))", "(Wheel.square a (f j))"),
    ],
    "MutantCount.lean": [(".ncard=8 := exact_eleven h", ".ncard=4 := exact_eleven h")],
    "MutantRange.lean": [("≤ 3.8770836 ∧", "≤ 3.8770835 ∧")],
    "Unchanged.lean": [],
}


def main(argv: list[str]) -> int:
    text = Path(argv[0]).read_text(encoding="utf-8")
    out = Path(argv[1])
    out.mkdir(parents=True, exist_ok=True)
    for name, edits in MUTANTS.items():
        mutated = text
        for old, new in edits:
            if old not in mutated:
                msg = f"{name}: {old!r} does not occur"
                raise SystemExit(msg)
            mutated = mutated.replace(old, new)
        (out / name).write_text(mutated, encoding="utf-8")
        sys.stdout.write(f"{name}\t{len(edits)} edit(s)\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
