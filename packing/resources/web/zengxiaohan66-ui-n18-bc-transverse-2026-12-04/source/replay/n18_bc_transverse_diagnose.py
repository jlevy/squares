"""Remove one or both outside tilted squares in the alternative B/C case."""
from argparse import ArgumentParser
from fractions import Fraction as F
from pathlib import Path
import json

from n18_end_joint import check
from n18_free_angles import MAX_U, OUTER, choices


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("active", choices=("ABC", "BCD", "BC"))
    p.add_argument("output", type=Path)
    p.add_argument("--step", type=F, default=F(".02"))
    p.add_argument("--seconds", type=int, default=75)
    a = p.parse_args()
    domain = choices(a.step, ("negative",))
    assert domain and all((1 + lo)**2 < 2 for (lo, _), _ in domain)
    job = ("transverse-" + a.active, OUTER, F(0), MAX_U, a.step, 65536, a.seconds, ())
    row = check(job, search_workers=2, use_line_budgets=True, extra_flat_cuts=True,
                signed_domains=dict.fromkeys(a.active, domain), use_fixed_core=True, full_chord=True,
                bc_transverse=True, active_tilts=a.active)
    a.output.write_text(json.dumps(row, indent=2) + "\n", encoding="utf-8")
    print(row["name"], row["status"])
