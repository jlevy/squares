"""The claim of issue 1434 against the frozen table of main, row by row.

Written after the columns of `best.csv` were seen and before any program of the source
was opened. Reads `best.csv` of `lower_bounds_dec16` (n, relation, side, comparison,
gain, proof, source, border, k, d, A) and a table of main in the columns of
`out/standing-325-1000.csv` of this packet: the frozen one, or the amended one that
adds the general theorem of T-395 (`r1434_amend.py`).

For every count 442 to 1000 it records the row of `best.csv`, if there is one, and two
gains: over the best value registered at the count itself, and over `best_registered`,
which also takes what monotonicity carries up from smaller counts. A registered value
that is a 30-place floor of an irrational number is compared as floor + 10^-30, so
"above" means above the true value. Every count outside the issue's list is classified.

It then checks what the issue states: 457 counts, every one strictly above every
registered bound, the least, greatest and median gain, the example at 800, and no bound
above an upper bound main holds. `--selftest` runs the controls T1 on synthetic rows.

Usage: r1434_claim.py BEST.csv STANDING.csv OUT.csv OUT.json [--selftest]
"""

from __future__ import annotations

import csv
import hashlib
import json
import statistics
import sys
from fractions import Fraction
from pathlib import Path

EPS30 = Fraction(1, 10**30)
# Counts the issue says it leaves out because another open issue covers them, as read
# from those issues' entries on main (result-requests.yaml) before the source was opened.
OTHER_ISSUES = {
    1399: [568, 617, 668, 721, 776, 833, 892, 953],
    1405: [521],
    1416: [476],
    1421: [775, 832, 891, 951, 952],
}


def load(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


def classify(standing: dict[str, str], best: dict[str, str] | None) -> dict[str, object]:
    """One count: the row of best.csv against the frozen table."""
    n = int(standing["n"])
    at_count = Fraction(standing["best_at_count"])
    registered = Fraction(standing["best_registered"])
    irrational_at = standing["best_at_count_id"] in ("T-083", "T-180")
    irrational_reg = standing["best_registered_id"] in ("T-083", "T-180")
    upper_grid = Fraction(standing["upper_grid"])
    upper_stand = Fraction(standing["upper_standing_float"])
    out: dict[str, object] = {
        "n": n,
        "in_issue_list": int(standing["claimed_in_1434"]),
        "registered_at_count": standing["best_at_count_id"],
        "registered_best": standing["best_registered_float"],
        "registered_best_id": standing["best_registered_id"],
        "registered_best_from_n": standing["best_registered_from_n"],
    }
    if best is None:
        out.update(
            {
                "relation": "",
                "side": "",
                "proof": "",
                "source": "",
                "border": "",
                "status": "no row",
            }
        )
        out.update({"gain_at_count": "", "gain": "", "gap_to_upper": ""})
        return out
    side = Fraction(best["side"])
    above_at = side >= at_count + (EPS30 if irrational_at else 0) and (
        side > at_count or best["relation"] == "="
    )
    above = side >= registered + (EPS30 if irrational_reg else 0) and side > registered
    upper = min(upper_grid, upper_stand)
    if best["relation"] == "=":
        status = "exact in best.csv"
    elif side > upper_grid or side > upper_stand:
        status = "ABOVE AN UPPER BOUND"
    elif not above_at:
        status = "not above the count's own registered bound"
    elif not above:
        status = "not above the monotone floor"
    else:
        status = "above main"
    out.update(
        {
            "relation": best["relation"],
            "side": best["side"],
            "proof": best["proof"],
            "source": best["source"],
            "border": best["border"],
            "status": status,
            "gain_at_count": f"{float(side - at_count):.12f}",
            "gain": f"{float(side - registered):.12f}",
            "gap_to_upper": f"{float(upper - side):.12f}",
        }
    )
    return out


def selftest(standing: dict[int, dict[str, str]]) -> dict[str, bool]:
    """Controls T1: three synthetic rows, each of which must be flagged."""
    base = standing[800]

    def row(side: Fraction) -> dict[str, str]:
        return {
            "n": "800",
            "relation": ">",
            "side": str(float(side)) if side.denominator > 10**40 else _dec(side),
            "proof": "synthetic",
            "source": "800",
            "border": "0",
        }

    equal = classify(base, row(Fraction(base["best_registered"])))
    over = classify(base, row(Fraction(base["upper_standing_float"]) + Fraction(1, 10**9)))
    outside = classify(standing[455], row(Fraction(22)))
    return {
        "equal_to_registered_flagged": equal["status"] != "above main",
        "above_upper_flagged": over["status"] == "ABOVE AN UPPER BOUND",
        "count_outside_list_flagged": outside["in_issue_list"] == 0,
    }


def _dec(x: Fraction) -> str:
    scaled = x * 10**40
    whole = scaled.numerator // scaled.denominator
    text = str(whole).rjust(41, "0")
    return f"{text[:-40]}.{text[-40:]}"


def main(argv: list[str]) -> int:
    best_path, standing_path, out_csv, out_json = (Path(a) for a in argv[1:5])
    best_bytes = best_path.read_bytes()
    best = {int(r["n"]): r for r in load(best_path)}
    standing = {int(r["n"]): r for r in load(standing_path)}
    if "--selftest" in argv:
        result = selftest(standing)
        sys.stdout.write(json.dumps(result) + "\n")
        return 0 if all(result.values()) else 1
    rows = [classify(standing[n], best.get(n)) for n in range(442, 1001)]
    with out_csv.open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    listed = [r for r in rows if r["in_issue_list"]]
    others = [r for r in rows if not r["in_issue_list"]]
    named = {n: i for i, ns in OTHER_ISSUES.items() for n in ns}

    def stats(key: str) -> dict[str, object]:
        gains = sorted((float(str(r[key])), int(str(r["n"]))) for r in listed)
        return {
            "least": gains[0],
            "greatest": gains[-1],
            "median": statistics.median(g for g, _ in gains),
            "mean": statistics.fmean(g for g, _ in gains),
        }

    outside = []
    for r in others:
        n = int(str(r["n"]))
        if r["status"] == "no row":
            why = "no row in best.csv (closed in its baseline)"
        elif r["status"] == "exact in best.csv":
            why = "exact value in best.csv"
        elif n in named:
            why = f"named by issue {named[n]}"
        elif r["status"] != "above main":
            why = str(r["status"])
        else:
            why = "ABOVE MAIN AND NOT IN THE LIST"
        outside.append({"n": n, "why": why, "registered_best_id": r["registered_best_id"]})
    by_why: dict[str, list[int]] = {}
    for o in outside:
        by_why.setdefault(str(o["why"]), []).append(int(str(o["n"])))
    summary = {
        "best_csv_sha256": hashlib.sha256(best_bytes).hexdigest(),
        "listed_counts": len(listed),
        "listed_status": {
            s: sum(1 for r in listed if r["status"] == s)
            for s in sorted({str(r["status"]) for r in listed})
        },
        "listed_not_above_main": [r["n"] for r in listed if r["status"] != "above main"],
        "listed_relations": sorted({str(r["relation"]) for r in listed}),
        "gain_over_best_registered": stats("gain"),
        "gain_over_registered_at_count": stats("gain_at_count"),
        "least_gap_to_upper": sorted(
            (float(str(r["gap_to_upper"])), int(str(r["n"]))) for r in listed
        )[:5],
        "row_800": next(r for r in rows if r["n"] == 800),
        "counts_442_1000_outside_the_list": len(others),
        "outside_by_reason": dict(sorted(by_why.items())),
        "listed_by_family": {
            f: sum(1 for r in listed if str(r["proof"]).split("/")[0] == f)
            for f in sorted({str(r["proof"]).split("/")[0] for r in listed})
        },
        "listed_transfers": [
            {"n": r["n"], "source": r["source"], "border": r["border"]}
            for r in listed
            if str(r["source"]) != str(r["n"])
        ],
    }
    out_json.write_text(json.dumps(summary, indent=1) + "\n", encoding="utf-8")
    sys.stdout.write(json.dumps(summary, indent=1) + "\n")
    bad = summary["listed_not_above_main"] or "ABOVE MAIN AND NOT IN THE LIST" in by_why
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
