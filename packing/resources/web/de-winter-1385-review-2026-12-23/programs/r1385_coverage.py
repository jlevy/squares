#!/usr/bin/env python3
"""Lane r1385, plan step S6: which counts below 325 have an exact description on main.

Usage (project interpreter, -I): r1385_coverage.py PACKING_DIR TABLE.json --out COVERAGE.json

Reads only the checkout: the case records `frontier/n-NNN.md`, `frontier/results.yaml`
and `frontier/exact-side-register.json`. For each count 1..324 the house's listed upper
bound is put in one class:

  closed    the case record gives no algebraic degree and a short exact form (a closed
            expression or a decimal of the catalogue);
  algebraic the case record gives a degree above 1 or a minimal polynomial;
  rational  the case record gives degree 1 and a rational exact form: a certificate at
            a rational side, which says nothing of the arrangement's own exact side.

Beside it: the exact-side results that name the count (id, rungs, date registered, and
whether that date is before the house's source date, in which case the result was
written for an earlier house), and the exact-side register's entries for the count
(subject, relation to the house). A result's date is its `attribution.published` when
it has one, else the day it was registered.

A count is `described` when it is not `rational`; or has a register entry whose
relation to the house is "is", or a staged-house entry (the house's own arrangement at
its exact side, which the rational house sits just above); or has an exact-side
result, or one of the OTHER results below, dated on or after the house's source date.
OTHER lists the results of other kinds whose claims state an algebraic description of
a packing, as read by this lane on 23 December 2026. The rest are compared with the
issue's 30 counts. The classes are this lane's reading aid, not a registry decision,
and a date comparison cannot tell a new arrangement from a new certificate of the same
one: every count it flags is read by hand in the review.
"""


from __future__ import annotations

import argparse
import json
import os
import sys

import yaml

OTHER = ("T-121", "T-122", "T-123", "T-193", "T-247", "T-370", "T-402")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("packing")
    ap.add_argument("table")
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    issue = sorted({int(r[1]) for r in json.load(open(args.table, encoding="utf-8"))["rows"]})
    front = os.path.join(args.packing, "frontier")
    results = yaml.safe_load(open(os.path.join(front, "results.yaml"), encoding="utf-8"))
    results = results["results"] if isinstance(results, dict) else results
    exact = {}
    for r in results:
        if r.get("kind") == "exact-side" or r.get("id") in OTHER:
            for n in (r.get("scope") or {}).get("n_values") or []:
                exact.setdefault(n, []).append(r)
    register = {}
    reg = json.load(open(os.path.join(front, "exact-side-register.json"), encoding="utf-8"))
    for e in reg["entries"]:
        register.setdefault(e["n"], []).append(e)
    rows = []
    for n in range(1, 325):
        text = open(os.path.join(front, f"n-{n:03d}.md"), encoding="utf-8").read()
        case = yaml.safe_load(text.split("\n---", 1)[0].split("---", 1)[1])["packing"]
        ub = case["reported_upper_bound"]
        degree, form = ub.get("algebraic_degree"), str(ub.get("exact_form"))
        if (degree or 0) > 1 or ub.get("minimal_polynomial"):
            cls = "algebraic"
        elif degree == 1:
            cls = "rational"
        else:
            cls = "closed"
        house_date = str(ub.get("source_date") or "")
        res = []
        for r in exact.get(n, []):
            dated = str((r.get("attribution") or {}).get("published") or r.get("registered"))
            res.append({"id": r["id"], "kind": r["kind"],
                        "rungs": f"{r.get('verification')}/{r.get('confirmation')}",
                        "registered": dated,
                        "before_house_source_date": bool(house_date and dated < house_date)})
        regs = [{"subject": e["subject"], "relation": (e.get("house") or {}).get("relation"),
                 "degree": e.get("degree"), "interval_basis": (e.get("interval") or {}).get("basis"),
                 "stated_by": [x["id"] for x in e["stated_by"]["results"]]} for e in register.get(n, [])]
        described = (cls != "rational" or any(e["relation"] == "is" or e["subject"] == "staged-house" for e in regs)
                     or any(not r["before_house_source_date"] for r in res))
        rows.append({"n": n, "status": case.get("status"), "class": cls, "degree": degree,
                     "exact_form": form if len(form) <= 48 else f"({len(form)} characters)",
                     "source_key": ub.get("source_key"), "house_source_date": house_date,
                     "exact_side_results": res, "register": regs, "described": described,
                     "in_issue": n in issue})
    lacking = [r["n"] for r in rows if not r["described"]]
    out = {"counts": len(rows), "classes": {c: sum(1 for r in rows if r["class"] == c)
                                            for c in ("closed", "algebraic", "rational")},
           "issue_counts": issue, "not_described_on_main": lacking,
           "not_described_and_not_in_issue": [n for n in lacking if n not in issue],
           "in_issue_and_described_on_main": [n for n in issue if n not in lacking],
           "rows": rows}
    with open(args.out, "w", encoding="utf-8") as handle:
        json.dump(out, handle, indent=1)
        handle.write("\n")
    print("classes", out["classes"])
    print("not described on main:", len(lacking), lacking)
    print("of these, not in the issue:", out["not_described_and_not_in_issue"])
    print("in the issue, described on main:", out["in_issue_and_described_on_main"])
    for n in (29, 106, 152, 177, *out["not_described_and_not_in_issue"], *out["in_issue_and_described_on_main"]):
        r = rows[n - 1]
        print(n, r["class"], r["exact_form"], r["source_key"], r["house_source_date"],
              [(x["id"], x["rungs"], x["registered"], x["before_house_source_date"]) for x in r["exact_side_results"]],
              [(x["subject"], x["relation"], x["degree"]) for x in r["register"]], file=sys.stdout)


if __name__ == "__main__":
    main()
