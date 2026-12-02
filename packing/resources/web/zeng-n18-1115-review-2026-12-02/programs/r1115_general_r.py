"""After the freeze: finding F3's general form, checked with the frozen T1.

Usage: python -I r1115_general_r.py

For a diamond radius r in place of 0.618, the proof's inequalities are asked on
r < d < 4r/3 (L = 4 + d), using t1_constants of r1115_lemmas.py unchanged, loaded by
path. r = 1/(2 cos theta0) ranges over [1/2, 1/sqrt 2] for theta0 in [0, 45] degrees; the
rational radii below span that range, the last being just under 1/sqrt 2. The lower end
is taken just above r, where h = d - r > 0 starts; the check at the upper end allows
equality, as T1 does. Decides nothing about the claim itself.
"""

from __future__ import annotations

import importlib.util
import json
import sys
from fractions import Fraction as Fr
from pathlib import Path


def main() -> int:
    path = Path(__file__).resolve().parent / "r1115_lemmas.py"
    spec = importlib.util.spec_from_file_location("r1115_lemmas", path)
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    out = []
    for r in (Fr(1, 2), Fr(55, 100), Fr(6, 10), Fr(618, 1000), Fr(65, 100), Fr(7, 10), Fr(7071, 10000)):
        lo = 4 + r + Fr(1, 10**9)
        hi = 4 + 4 * r / 3
        res = mod.t1_constants(r=r, lo=lo, hi=hi)
        affine_ok = all(c["holds_on_range"] for c in res["checks"])
        out.append({"r": str(r), "side_bound": str(hi), "all_affine_inequalities_hold": affine_ok})
    # control: just above the bound one of them must fail
    res = mod.t1_constants(r=Fr(7, 10), lo=4 + Fr(7, 10) + Fr(1, 10**9), hi=4 + 4 * Fr(7, 10) / 3 + Fr(1, 1000))
    control = all(c["holds_on_range"] for c in res["checks"])
    json.dump({"radii": out, "control_above_bound_holds": control}, sys.stdout, indent=1)
    print()
    return 0 if all(o["all_affine_inequalities_hold"] for o in out) and not control else 1


if __name__ == "__main__":
    sys.exit(main())
