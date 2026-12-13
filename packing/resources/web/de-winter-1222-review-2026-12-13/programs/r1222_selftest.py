"""Lane r1228 (issue 1222): self-tests of r1222_derive.py's exact arithmetic and parsing.

Run before the checker was frozen; reads only the retained issue body.

    python3 -I r1222_selftest.py ISSUE.json [OUT.json]
"""

from __future__ import annotations

import json
import sys
from fractions import Fraction as Q
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import r1222_derive as rd  # noqa: E402

CHECKS: list[str] = []


def check(name: str, cond: bool) -> None:
    if not cond:
        raise AssertionError(name)
    CHECKS.append(name)


def main() -> int:
    S = rd.Surd
    check("perfect-square radicand folds", S(Q(0), Q(1), Q(4)).text() == "2")
    check("rational radicand square folds", S(Q(1), Q(1), Q(9, 4)).text() == "5/2")
    r = S(Q(4), Q(1, 2), Q(2))
    check("4 + sqrt(2)/2 above 4.70710678", rd.compare(r, S(Q("4.70710678"))) == 1)
    check("4 + sqrt(2)/2 below 4.70710679", rd.compare(r, S(Q("4.70710679"))) == -1)
    check("4 + sqrt(2)/2 equals itself written apart", rd.compare(r, S(Q(4), Q(1), Q(1, 2))) == 0)
    check("minus t", rd.compare(S(Q(5), Q(1, 2), Q(2)) - Q(1), r) == 0)
    check("different radicands", rd.compare(S(Q(1, 2), Q(1), Q(125, 4)), S(Q(7, 2), Q(1, 2), Q(7))) == 1)
    check("opposite signs", rd.compare(S(Q(3), Q(-2), Q(2)), S(Q(0))) == 1 and rd.compare(S(Q(-3), Q(3), Q(2)), S(Q(0))) == 1)
    check("parse rational", rd.compare(rd.parse_form("1375175/125616"), S(Q(1375175, 125616))) == 0)
    check("parse surd", rd.compare(rd.parse_form("(7/2) + (1/2)sqrt(7)"), S(Q(7, 2), Q(1, 2), Q(7))) == 0)
    check("parse surd without parentheses on a", rd.compare(rd.parse_form("5 + (1/2)sqrt(2)"), S(Q(5), Q(1, 2), Q(2))) == 0)
    check("parse strip form", rd.compare(rd.parse_form("1/2 + sqrt(127 - floor(sqrt(127)) + 1/4)"), S(Q(1, 2), Q(1), Q(465, 4))) == 0)
    try:
        rd.parse_form("root(x^2-2, 1, 2)")
        refused = False
    except ValueError:
        refused = True
    check("parse refuses an unknown form", refused)
    body = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))["body"]
    rows = rd.parse_issue_table(body)
    check("issue table has 21 rows", len(rows) == 21)
    check("issue table has 11 strict rows", sum(1 for row in rows if row["relation"] == ">") == 11)
    check("issue table has 8 border rows", sum(1 for row in rows if row["t"] == 1) == 8)
    check("first row is 4 + 1/sqrt 2", rd.compare(rows[0]["bound"], r) == 0)  # type: ignore[arg-type]
    if len(sys.argv) > 2:
        Path(sys.argv[2]).write_text(json.dumps({"program": "r1222_selftest.py", "checks": CHECKS, "count": len(CHECKS)}, indent=1) + "\n")
    print(f"SELFTEST ok {len(CHECKS)} checks")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
