"""Lane r1228: the 32 cited bounds of Section 7 (data/survey.csv) against both lower lanes on main.

Written after the checker freeze and before the findings freeze, before any program of
the source was read. Section 7's grid theorem is not among the issue's entries; this
measures whether its 32 inputs are verified lower bounds on main, and recomputes the
paper's margin L_n^2 - n over all 47 rows of its table. It decides nothing about the
inputs' own proofs.

    python3 -I r1228_survey.py SURVEY.csv INPUTS_TXT REPO_ROOT OUT.json
"""

from __future__ import annotations

import csv
import json
import sys
from fractions import Fraction as F
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import r1228_register as rr  # noqa: E402


def main() -> int:
    survey, inputs, root, out = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3]), Path(sys.argv[4])
    rows = []
    with survey.open(encoding="utf-8") as fh:
        for rec in csv.DictReader(fh):
            n, L = int(rec["n"]), F(rec["lower"])
            ln = rr.lanes(root, n)
            vl, rl = ln["verified_lower_bound"], ln["reported_lower_bound"]
            assert isinstance(vl, dict) and isinstance(rl, dict)
            lo_v = F(vl["interval"][0])
            lo_r = F(rl["interval"][0]) if rl["interval"] else None
            hi_r = F(rl["interval"][1]) if rl["interval"] else None
            rows.append({
                "n": n, "cited": rec["lower"], "credit": rec["credit"],
                "verified_lower": vl["exact_form"], "verified_lower_evidence": vl["evidence"],
                "reported_lower": rl["exact_form"],
                "cited_at_or_below_verified": L <= lo_v,
                "cited_vs_reported": None if lo_r is None else ("at or below" if L <= lo_r else ("above" if hi_r is not None and L > hi_r else "within")),
                "cited_minus_verified": float(L - lo_v),
            })  # fmt: skip
    table = []
    for line in inputs.read_text(encoding="ascii").splitlines():
        if not line.strip():
            continue
        n_s, scaled, flag = line.split(" ")
        n, L = int(n_s), F(int(scaled), 10**8)
        k = 0
        while (k + 1) ** 2 <= n:
            k += 1
        last = n == (k + 1) ** 2 - 5
        table.append({"n": n, "L": rr.tok(L), "flag": int(flag), "margin": float(L * L - n), "last_in_column": last, "L_is_k_plus_1": L == k + 1})
    inner = [r for r in table if not r["last_in_column"] and 36 < r["n"] < 100]
    doc = {
        "program": "r1228_survey.py",
        "survey_rows": len(rows),
        "survey_all_at_or_below_verified": all(r["cited_at_or_below_verified"] for r in rows),
        "survey_above_verified": [r["n"] for r in rows if not r["cited_at_or_below_verified"]],
        "survey": rows,
        "table_rows": len(table),
        "least_margin_inner": min(r["margin"] for r in inner),
        "least_margin_at": min(inner, key=lambda r: r["margin"])["n"],
        "inner_all_above_5": all(F(r["L"]) ** 2 - r["n"] > 5 for r in inner),
        "last_rows_are_k_plus_1": all(r["L_is_k_plus_1"] for r in table if r["last_in_column"]),
        "table": table,
    }
    out.write_text(json.dumps(doc, indent=1) + "\n")
    print(f"SURVEY rows={doc['survey_rows']} all_at_or_below_verified={doc['survey_all_at_or_below_verified']} "
          f"above_verified={doc['survey_above_verified']} least_margin={doc['least_margin_inner']:.12f} at {doc['least_margin_at']} "
          f"inner_above_5={doc['inner_all_above_5']} last_rows_k_plus_1={doc['last_rows_are_k_plus_1']}")  # fmt: skip
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
