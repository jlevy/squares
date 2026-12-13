"""Lane r1228: issue 1228's entries against the case records on main, in rigorous intervals.

Written in this lane before any program of the source was read. Each claimed side is an
exact rational; each register value is read from its `exact_form` as a rational interval
that contains it (exact for rationals, isqrt bounds for square roots, the stated
isolating interval for `root(...)` forms). A claim is `above` a lane when it exceeds the
interval's upper end, `below` when it is under the lower end, and `undecided` otherwise.
This measures standing; it decides nothing about whether a claim is true.

    python3 -I r1228_register.py REPO_ROOT OUT.json
"""

from __future__ import annotations

import json
import math
import re
import sys
from fractions import Fraction as Q
from pathlib import Path

import yaml

RAT = r"-?\d+(?:/\d+)?"
DIGITS = 40


def tok(v: Q) -> str:
    return str(v.numerator) if v.denominator == 1 else f"{v.numerator}/{v.denominator}"


def sqrt_interval(c: Q, digits: int = DIGITS) -> tuple[Q, Q]:
    p, q = c.numerator, c.denominator
    scale = 10**digits
    r = math.isqrt(p * q * scale * scale)
    exact = r * r == p * q * scale * scale
    return Q(r, q * scale), Q(r if exact else r + 1, q * scale)


def interval(form: str) -> tuple[Q, Q]:
    s = form.replace(" ", "")
    if re.fullmatch(RAT, s):
        v = Q(s)
        return v, v
    m = re.fullmatch(rf"\(?({RAT})\)?\+\(?({RAT})\)?\*?sqrt\(({RAT})\)", s)
    if m:
        a, b, c = Q(m.group(1)), Q(m.group(2)), Q(m.group(3))
        lo, hi = sqrt_interval(c)
        return (a + b * lo, a + b * hi) if b >= 0 else (a + b * hi, a + b * lo)
    m = re.fullmatch(rf"\(({RAT})\+({RAT})\*sqrt\(({RAT})\)\)/({RAT})", s)
    if m:
        a, b, c, d = (Q(m.group(i)) for i in range(1, 5))
        assert b >= 0 and d > 0
        lo, hi = sqrt_interval(c)
        return (a + b * lo) / d, (a + b * hi) / d
    m = re.fullmatch(r"1/2\+sqrt\((\d+)-floor\(sqrt\((\d+)\)\)\+1/4\)", s)
    if m and m.group(1) == m.group(2):
        n = int(m.group(1))
        lo, hi = sqrt_interval(Q(n - math.isqrt(n)) + Q(1, 4))
        return Q(1, 2) + lo, Q(1, 2) + hi
    m = re.fullmatch(r"root\(([^,]+),([0-9.]+),([0-9.]+)\)", s)
    if m:
        lo, hi = Q(m.group(2)), Q(m.group(3))
        assert lo < hi
        return lo, hi
    raise ValueError(f"unparsed exact form: {form!r}")


def lanes(root: Path, n: int) -> dict[str, object]:
    text = (root / "packing" / "frontier" / f"n-{n:03d}.md").read_text(encoding="utf-8")
    front = yaml.safe_load(text.split("---")[1])["packing"]
    out: dict[str, object] = {}
    for key in ("verified_lower_bound", "reported_lower_bound", "verified_upper_bound"):
        block = front.get(key) or {}
        form = block.get("exact_form")
        out[key] = {"exact_form": form, "evidence": block.get("evidence"), "interval": [tok(v) for v in interval(str(form))] if form else None}
    return out


def standing(claim: Q, iv: list[str] | None) -> str:
    if iv is None:
        return "none"
    lo, hi = Q(iv[0]), Q(iv[1])
    if claim > hi:
        return "above"
    if claim < lo:
        return "below"
    return "equal" if lo == hi == claim else "undecided"


# The issue's entries (all strict): 13 from measures, 26 further; then the uncounted
# consequences by deletion the triage named, and the two measures below standing bounds.
J = Q(1, 1386)
ENTRIES: list[tuple[int, Q, str]] = (
    [(n, Q(v), "measure") for n, v in ((37, "6.5"), (42, "6.8729"), (50, "7.4375"), (65, "8.366602"), (66, "8.445"), (67, "8.5"),
                                       (74, "8.8882"), (83, "9.383"), (84, "9.45"), (85, "9.5"), (93, "9.9"), (104, "10.45"), (127, "11.5"))]
    + [(n, Q(23, 2), "deletion") for n in (128, 129)]
    + [(151, Q(25, 2), "theorem")] + [(n, Q(25, 2), "deletion") for n in (152, 153, 154)]
    + [(177, Q(27, 2), "theorem")] + [(n, Q(27, 2), "deletion") for n in (178, 179)]
    + [(180, Q(27, 2) + J, "border")]
    + [(205, Q(29, 2), "theorem"), (206, Q(29, 2), "deletion")]
    + [(207, Q(29, 2) + J, "border"), (208, Q(29, 2) + J, "border+deletion")]
    + [(235, Q(31, 2), "theorem")]
    + [(236, Q(31, 2) + J, "border"), (237, Q(31, 2) + J, "border+deletion"), (238, Q(31, 2) + J, "border+deletion")]
    + [(267, Q(33, 2) + J, "theorem-gain")] + [(n, Q(33, 2) + J, "deletion") for n in (268, 269, 270)]
    + [(301, Q(35, 2) + Q(1, 1470), "theorem-gain")] + [(n, Q(35, 2) + Q(1, 1470), "deletion") for n in (302, 303, 304)]
)  # fmt: skip
UNCOUNTED: list[tuple[int, Q, str]] = [
    (155, Q(25, 2), "deletion from 151"),
    (181, Q(27, 2) + J, "deletion from 180"),
    (209, Q(29, 2) + J, "deletion from 207"),
    (239, Q(31, 2) + J, "deletion from 236"),
    (271, Q(33, 2) + J, "deletion from 267"),
    (305, Q(35, 2) + Q(1, 1470), "deletion from 301"),
]
BELOW: list[tuple[int, Q, str]] = [(51, Q(15, 2), "measure"), (105, Q(21, 2), "measure")]


def row(root: Path, n: int, claim: Q, rule: str) -> dict[str, object]:
    ln = lanes(root, n)
    vl, rl, vu = (ln[k]["interval"] for k in ("verified_lower_bound", "reported_lower_bound", "verified_upper_bound"))  # type: ignore[index]
    out = {
        "n": n, "claim": tok(claim), "claim_float": float(claim), "rule": rule,
        "verified_lower": ln["verified_lower_bound"]["exact_form"],  # type: ignore[index]
        "verified_lower_evidence": ln["verified_lower_bound"]["evidence"],  # type: ignore[index]
        "reported_lower": ln["reported_lower_bound"]["exact_form"],  # type: ignore[index]
        "verified_upper": ln["verified_upper_bound"]["exact_form"],  # type: ignore[index]
        "vs_verified_lower": standing(claim, vl),
        "vs_reported_lower": standing(claim, rl),
        "vs_verified_upper": standing(claim, vu),
        "gain_over_verified_lower": float(claim - (Q(vl[1]) + Q(vl[0])) / 2) if vl else None,
        "gain_over_reported_lower": float(claim - (Q(rl[1]) + Q(rl[0])) / 2) if rl else None,
    }  # fmt: skip
    return out


def main() -> int:
    root, out_path = Path(sys.argv[1]), Path(sys.argv[2])
    counted = [row(root, n, c, r) for n, c, r in ENTRIES]
    uncounted = [row(root, n, c, r) for n, c, r in UNCOUNTED]
    below = [row(root, n, c, r) for n, c, r in BELOW]
    doc = {
        "program": "r1228_register.py",
        "counted": counted,
        "counted_count": len(counted),
        "counted_above_both_lower_lanes": [r["n"] for r in counted if r["vs_verified_lower"] == "above" and r["vs_reported_lower"] == "above"],
        "counted_above_verified_only": [r["n"] for r in counted if r["vs_verified_lower"] == "above" and r["vs_reported_lower"] != "above"],
        "counted_not_above_verified": [r["n"] for r in counted if r["vs_verified_lower"] != "above"],
        "counted_below_verified_upper": all(r["vs_verified_upper"] == "below" for r in counted),
        "uncounted": uncounted,
        "below_standing": below,
    }
    out_path.write_text(json.dumps(doc, indent=1) + "\n")
    print(f"REGISTER counted={doc['counted_count']} above_both={len(doc['counted_above_both_lower_lanes'])} "
          f"above_verified_only={doc['counted_above_verified_only']} not_above_verified={doc['counted_not_above_verified']} "
          f"below_upper={doc['counted_below_verified_upper']}")  # fmt: skip
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
