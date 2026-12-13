"""Lane r1228 (issue 1222): re-derive the 21 rows of issue 1222 from the register on main, exactly.

Written in this lane before the source's archive (README, CSV, verify_derived.py) was
read. It reads the issue's table from the retained issue body, the case records
packing/frontier/n-NNN.md on main, and T-375's retained claims-final.csv for the
relation (> or >=) of each premise. Numbers are exact: rationals, and forms a + b sqrt(c)
with rational a, b, c, compared by exact algebra when they share c and otherwise by
rigorous rational bounds on the square roots.

For each row (target n, source m, width t, relation, bound) it checks:
  - the count rule: t = 0 needs m <= n; t >= 1 needs m <= n + (k + t)^2 - k^2 with
    k = floor(sqrt(n)), and the issue's border rows use m = n + 2k + 1 exactly;
  - the premise: the source count's verified lower bound on main equals bound + t, and
    its relation (from claims-final.csv, or equality for T-367 at 27) is the row's;
  - against the target's verified and reported lower bounds and verified upper bound on
    main: above or below each, and the gain over the verified lower bound against the
    issue's gain column to six places.

    python3 -I r1222_derive.py ISSUE.json REPO_ROOT OUT.json
"""

from __future__ import annotations

import gzip
import json
import math
import re
import sys
from fractions import Fraction as Q
from pathlib import Path

import yaml

CLAIMS_FINAL = "packing/resources/web/de-winter-1060-1063-2026-11-21/lower/D/claims-final.csv.gz"


def _squarefree(n: int) -> tuple[int, int]:
    """(f, r) with n = f^2 r and r squarefree, for n >= 1, by trial division."""
    f, r, d = 1, 1, 2
    while d * d <= n:
        while n % (d * d) == 0:
            n //= d * d
            f *= d
        if n % d == 0:
            n //= d
            r *= d
        d += 1
    return f, r * n


class Surd:
    """a + b sqrt(c), with a, b rational and c a squarefree integer (normalized), or b = c = 0.

    sqrt(p/q) = sqrt(pq)/q = (f/q) sqrt(r) with pq = f^2 r, so equal values have equal
    (a, b, c), and two surds with distinct radicands and nonzero b differ.
    """

    def __init__(self, a: Q, b: Q = Q(0), c: Q = Q(0)) -> None:
        if c < 0:
            raise ValueError("negative radicand")
        if c == 0 or b == 0:
            b, c = Q(0), Q(0)
        else:
            f, r = _squarefree(c.numerator * c.denominator)
            if r == 1:
                a, b, c = a + b * Q(f, c.denominator), Q(0), Q(0)
            else:
                b, c = b * Q(f, c.denominator), Q(r)
        self.a, self.b, self.c = a, b, c

    def __sub__(self, t: Q) -> Surd:
        return Surd(self.a - t, self.b, self.c)

    def bounds(self, digits: int) -> tuple[Q, Q]:
        if self.b == 0:
            return self.a, self.a
        p, q = self.c.numerator, self.c.denominator
        scale = 10**digits
        r = math.isqrt(p * q * scale * scale)
        lo, hi = Q(r, q * scale), Q(r + 1, q * scale)  # lo <= sqrt(c) <= hi
        if self.b > 0:
            return self.a + self.b * lo, self.a + self.b * hi
        return self.a + self.b * hi, self.a + self.b * lo

    def text(self) -> str:
        if self.b == 0:
            return tok(self.a)
        return f"{tok(self.a)} + {tok(self.b)}*sqrt({tok(self.c)})"

    def approx(self) -> float:
        lo, hi = self.bounds(30)
        return float((lo + hi) / 2)


def compare(x: Surd, y: Surd) -> int:
    """-1, 0 or 1, exactly."""
    if x.b == 0 and y.b == 0:
        return (x.a > y.a) - (x.a < y.a)
    if x.c == y.c or x.b == 0 or y.b == 0:
        c = x.c if x.b != 0 else y.c
        A, B = x.a - y.a, (x.b if x.b != 0 else Q(0)) - (y.b if y.b != 0 else Q(0))
        # sign of A + B sqrt(c)
        if B == 0:
            return (A > 0) - (A < 0)
        if A >= 0 and B >= 0:
            return 1 if (A > 0 or B > 0) else 0
        if A <= 0 and B <= 0:
            return -1
        # opposite signs: compare A^2 with B^2 c
        lhs, rhs = A * A, B * B * c
        if lhs == rhs:
            return 0
        if A > 0:
            return 1 if lhs > rhs else -1
        return 1 if rhs > lhs else -1
    for digits in (30, 60, 120, 240):
        xl, xh = x.bounds(digits)
        yl, yh = y.bounds(digits)
        if xl > yh:
            return 1
        if xh < yl:
            return -1
    raise ValueError("undecided comparison between distinct surds")


def tok(v: Q) -> str:
    return str(v.numerator) if v.denominator == 1 else f"{v.numerator}/{v.denominator}"


RAT = r"-?\d+(?:/\d+)?"


def parse_form(text: str) -> Surd:
    """The exact_form strings found at these counts; anything else is refused."""
    s = text.replace(" ", "")
    if re.fullmatch(RAT, s):
        return Surd(Q(s))
    m = re.fullmatch(rf"\(?({RAT})\)?\+\(({RAT})\)sqrt\(({RAT})\)", s)
    if m:
        return Surd(Q(m.group(1)), Q(m.group(2)), Q(m.group(3)))
    m = re.fullmatch(r"1/2\+sqrt\((\d+)-floor\(sqrt\((\d+)\)\)\+1/4\)", s)
    if m and m.group(1) == m.group(2):
        n = int(m.group(1))
        return Surd(Q(1, 2), Q(1), Q(n - math.isqrt(n)) + Q(1, 4))
    raise ValueError(f"unparsed exact form: {text!r}")


def case(root: Path, n: int) -> dict[str, object]:
    text = (root / "packing" / "frontier" / f"n-{n:03d}.md").read_text(encoding="utf-8")
    front = yaml.safe_load(text.split("---")[1])["packing"]
    out: dict[str, object] = {}
    for key in ("verified_lower_bound", "reported_lower_bound", "verified_upper_bound"):
        block = front.get(key) or {}
        form = block.get("exact_form")
        out[key] = {"exact_form": form, "value": block.get("value"), "evidence": block.get("evidence")}
        out[key + "_surd"] = parse_form(str(form)) if form is not None else None
    return out


def claims_final(root: Path) -> dict[int, tuple[str, Q]]:
    rows = gzip.decompress((root / CLAIMS_FINAL).read_bytes()).decode().splitlines()
    head = rows[0].split(",")
    assert head[:3] == ["n", "relation", "endpoint"], head
    out: dict[int, tuple[str, Q]] = {}
    for line in rows[1:]:
        n, rel, end = line.split(",")[:3]
        out[int(n)] = (rel, Q(end))
    return out


def parse_issue_table(body: str) -> list[dict[str, object]]:
    rows = []
    for line in body.splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) != 5 or not cells[0].isdigit():
            continue
        n, m, t = int(cells[0]), int(cells[1]), int(cells[2])
        rel_bound = cells[3]
        rel = ">=" if rel_bound.startswith("≥") else (">" if rel_bound.startswith(">") else None)
        bound_text = rel_bound[1:].strip()
        if bound_text == "4+1/√2":
            bound = Surd(Q(4), Q(1, 2), Q(2))  # 1/sqrt 2 = (1/2) sqrt 2
        else:
            bound = Surd(Q(bound_text))
        rows.append({"n": n, "m": m, "t": t, "relation": rel, "bound": bound, "bound_text": bound_text, "gain_text": cells[4]})
    return rows


def check_row(row: dict[str, object], root: Path, finals: dict[int, tuple[str, Q]]) -> dict[str, object]:
    n, m, t = int(str(row["n"])), int(str(row["m"])), int(str(row["t"]))
    bound = row["bound"]
    assert isinstance(bound, Surd)
    k = math.isqrt(n)
    out: dict[str, object] = {"n": n, "m": m, "t": t, "k": k, "relation": row["relation"], "bound": bound.text()}
    if t == 0:
        out["count_rule"] = m <= n
    else:
        cap = n + (k + t) ** 2 - k**2
        out["border_capacity"] = cap
        out["count_rule"] = m <= cap and k * k <= n
        out["source_is_n_plus_2k_plus_1"] = t == 1 and m == n + 2 * k + 1
    src = case(root, m)
    prem = src["verified_lower_bound_surd"]
    assert isinstance(prem, Surd)
    out["premise_exact_form"] = src["verified_lower_bound"]["exact_form"]  # type: ignore[index]
    out["premise_evidence"] = src["verified_lower_bound"]["evidence"]  # type: ignore[index]
    # Amended after the checker freeze (see the packet README): the frozen version took
    # the relation from claims-final.csv whenever the source count had a row there, and at
    # 27 that row is T-375's own '>' bound, superseded on main by T-367's exact value. The
    # relation now comes from claims-final.csv only when its endpoint is the case record's
    # verified lower bound, and is '>=' when the count is closed (its verified lower bound
    # equals its verified upper bound, so s(m) is that value).
    src_vu = src["verified_upper_bound_surd"]
    out["claims_final_row"] = [finals[m][0], tok(finals[m][1])] if m in finals else None
    out["claims_final_is_case_record"] = compare(Surd(finals[m][1]), prem) == 0 if m in finals else None
    if m in finals and out["claims_final_is_case_record"] is True:
        out["premise_relation"] = finals[m][0]
        out["premise_relation_from"] = "claims-final.csv, endpoint equal to the case record"
    elif isinstance(src_vu, Surd) and compare(prem, src_vu) == 0:
        out["premise_relation"] = ">="
        out["premise_relation_from"] = "closed count: verified lower bound equals verified upper bound"
    else:
        out["premise_relation"] = None
        out["premise_relation_from"] = None
    out["bound_is_premise_minus_t"] = compare(prem - Q(t), bound) == 0
    out["relation_kept"] = out["premise_relation"] == row["relation"]
    tgt = case(root, n)
    vl, rl, vu = tgt["verified_lower_bound_surd"], tgt["reported_lower_bound_surd"], tgt["verified_upper_bound_surd"]
    assert isinstance(vl, Surd) and isinstance(rl, Surd) and isinstance(vu, Surd)
    out["target_verified_lower"] = tgt["verified_lower_bound"]["exact_form"]  # type: ignore[index]
    out["target_verified_lower_evidence"] = tgt["verified_lower_bound"]["evidence"]  # type: ignore[index]
    out["target_reported_lower"] = tgt["reported_lower_bound"]["exact_form"]  # type: ignore[index]
    out["target_verified_upper"] = tgt["verified_upper_bound"]["exact_form"]  # type: ignore[index]
    out["above_verified_lower"] = compare(bound, vl) > 0
    out["vs_reported_lower"] = {1: "above", 0: "equal", -1: "below"}[compare(bound, rl)]
    out["below_verified_upper"] = compare(bound, vu) < 0
    gl, gh = bound.bounds(40)
    vll, vlh = vl.bounds(40)
    gain_lo, gain_hi = gl - vlh, gh - vll
    out["gain"] = float((gain_lo + gain_hi) / 2)
    issue_gain = Q(str(row["gain_text"]))
    places = len(str(row["gain_text"]).split(".")[1])
    half = Q(1, 2 * 10**places)
    out["gain_matches_issue"] = gain_hi > issue_gain - half and gain_lo < issue_gain + half
    keys = ["count_rule", "bound_is_premise_minus_t", "relation_kept", "above_verified_lower", "below_verified_upper", "gain_matches_issue"]
    if t >= 1:
        keys.append("source_is_n_plus_2k_plus_1")
    out["ok"] = all(out[key] is True for key in keys)
    return out


def controls(root: Path, finals: dict[int, tuple[str, Q]]) -> list[dict[str, object]]:
    """Each control is refused when the check it targets fails; the other checks are listed."""
    base = {"gain_text": "0.1"}
    cases = [
        ("117 from 139 at t = 1", "count_rule", {"n": 117, "m": 139, "t": 1, "relation": ">=", "bound": Surd(Q(1200326, 100405)) - Q(1)}),
        ("116 from 115, sign made strict", "relation_kept", {"n": 116, "m": 115, "t": 0, "relation": ">", "bound": Surd(Q(1375175, 125616))}),
        ("116 from 115, bound raised by 1e-12", "bound_is_premise_minus_t", {"n": 116, "m": 115, "t": 0, "relation": ">=", "bound": Surd(Q(1375175, 125616) + Q(1, 10**12))}),
    ]
    out = []
    for name, target, row in cases:
        got = check_row({**base, **row}, root, finals)
        failed = [k for k in ("count_rule", "source_is_n_plus_2k_plus_1", "bound_is_premise_minus_t", "relation_kept") if got.get(k) is False]
        out.append({"control": name, "targeted_check": target, "refused": got.get(target) is False, "failed_checks": failed})
    return out


def main() -> int:
    issue_path, root, out_path = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
    body = json.loads(issue_path.read_text(encoding="utf-8"))["body"]
    rows = parse_issue_table(body)
    finals = claims_final(root)
    checked = [check_row(r, root, finals) for r in rows]
    doc = {
        "program": "r1222_derive.py",
        "rows": len(checked),
        "all_ok": all(r["ok"] for r in checked) and len(checked) == 21,
        "strict_rows": [r["n"] for r in checked if r["relation"] == ">"],
        "deletion_rows": [r["n"] for r in checked if r["t"] == 0],
        "border_rows": [r["n"] for r in checked if r["t"] == 1],
        "above_reported": [r["n"] for r in checked if r["vs_reported_lower"] == "above"],
        "least_gain": min(r["gain"] for r in checked),
        "greatest_gain": max(r["gain"] for r in checked),
        "checked": checked,
        "controls": controls(root, finals),
    }
    doc["controls_all_refused"] = all(c["refused"] for c in doc["controls"])  # type: ignore[union-attr]
    out_path.write_text(json.dumps(doc, indent=1) + "\n")
    print(f"DERIVE rows={doc['rows']} all_ok={doc['all_ok']} strict={doc['strict_rows']} above_reported={doc['above_reported']} "
          f"gains {doc['least_gain']:.6f}..{doc['greatest_gain']:.6f} controls_refused={doc['controls_all_refused']}")  # fmt: skip
    return 0 if doc["all_ok"] and doc["controls_all_refused"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
