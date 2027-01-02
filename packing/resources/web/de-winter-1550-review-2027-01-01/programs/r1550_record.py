"""The 15 claims of issue 1550 against the case records on main.

    python3 -I r1550_record.py FRONTIER_DIR [--json OUT]

Written for the stage 4 review of issue 1550. For each count it reads
FRONTIER_DIR/n-NNN.md (the YAML front matter, with PyYAML) and prints, in exact
rationals where the record gives an exact form: the reported and the verified lower
bound, the claimed side, the improvement over each lane, the verified and the
reported upper bound, and whether the claimed side is below both. It changes nothing.
"""

from __future__ import annotations

import json
import sys
from decimal import Decimal
from fractions import Fraction

import yaml

CLAIMS = {
    37: 6688, 39: 6840, 50: 7656, 51: 7740, 65: 8648, 66: 8712, 67: 8780, 68: 8836,
    69: 8904, 70: 8960, 82: 9632, 83: 9700, 84: 9752, 85: 9808, 86: 9864,
}  # numerators over 1024, as the issue states them


def front(path: str) -> dict:
    with open(path) as fh:
        text = fh.read()
    assert text.startswith("---\n")
    return yaml.safe_load(text[4 : text.index("\n---\n", 4)])


def exact(lane: dict | None) -> Fraction | None:
    if not lane:
        return None
    form = lane.get("exact_form")
    if form:
        try:
            return Fraction(str(form))
        except (ValueError, ZeroDivisionError):
            pass
    v = lane.get("value")
    return Fraction(Decimal(str(v))) if v is not None else None


def main(argv: list[str]) -> int:
    frontier = argv[0]
    out = argv[argv.index("--json") + 1] if "--json" in argv else None
    rows = []
    bad = 0
    for n, num in CLAIMS.items():
        case = front(f"{frontier}/n-{n:03d}.md")["packing"]
        claim = Fraction(num, 1024)
        rl, vl = case.get("reported_lower_bound"), case.get("verified_lower_bound")
        ru, vu = case.get("reported_upper_bound"), case.get("verified_upper_bound")
        rlx, vlx = exact(rl), exact(vl)
        rux = Fraction(Decimal(str(ru["value"]))) if ru else None
        vux = Fraction(Decimal(str(vu["value"]))) if vu else None
        note = (rl or {}).get("note", "")
        tid = note.split(" ")[0] if note.startswith("T-") else ""
        below_upper = (rux is None or claim < rux) and (vux is None or claim < vux)
        above_lower = (rlx is None or claim > rlx) and (vlx is None or claim > vlx)
        bad += not below_upper
        row = {
            "n": n,
            "claim": f"{num}/1024",
            "claim_float": float(claim),
            "status": case.get("status"),
            "reported_lower": str(rl.get("exact_form") or rl.get("value")) if rl else None,
            "reported_lower_float": float(rlx) if rlx is not None else None,
            "reported_lower_entry": tid,
            "reported_lower_by": (rl or {}).get("proved_by"),
            "verified_lower": str(vl.get("exact_form") or vl.get("value")) if vl else None,
            "verified_lower_float": float(vlx) if vlx is not None else None,
            "verified_lower_evidence": (vl or {}).get("evidence"),
            "claim_minus_reported_lower": str(claim - rlx) if rlx is not None else None,
            "claim_minus_reported_lower_float": float(claim - rlx) if rlx is not None else None,
            "claim_minus_verified_lower_float": float(claim - vlx) if vlx is not None else None,
            "verified_upper": str(vu["value"]) if vu else None,
            "reported_upper": str(ru["value"]) if ru else None,
            "upper_minus_claim_float": float(min(x for x in (rux, vux) if x is not None) - claim),
            "claim_above_both_lower_lanes": above_lower,
            "claim_below_both_upper_lanes": below_upper,
        }
        rows.append(row)
        print(
            f"n={n}: claim {num}/1024 = {float(claim):.7f}; reported lower {row['reported_lower']} = {row['reported_lower_float']:.8f} "
            f"({tid or 'no entry named'}); verified lower {row['verified_lower']} = {row['verified_lower_float']:.8f}; "
            f"improvement {row['claim_minus_reported_lower']} = {row['claim_minus_reported_lower_float']:.7f} (reported), "
            f"{row['claim_minus_verified_lower_float']:.7f} (verified); verified upper {row['verified_upper']}, reported upper {row['reported_upper']}; "
            f"upper minus claim {row['upper_minus_claim_float']:.5f}; status {row['status']}; "
            f"{'above both lower lanes' if above_lower else 'NOT ABOVE A LOWER LANE'}; "
            f"{'below both upper lanes' if below_upper else 'AT OR ABOVE AN UPPER BOUND'}"
        )
    if out:
        with open(out, "w") as fh:
            json.dump(rows, fh, indent=1)
            fh.write("\n")
    print(f"{len(rows)} counts; {bad} with the claimed side at or above an upper bound on record")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
