"""Collect lane AP's #1488 receipts into out/summary.json (29 December 2026).

usage: python -I summarize.py RUNS_DIR PER_N_CSV OUT_JSON

RUNS_DIR holds one n<N>.jsonl per count, as kaggle_exact.py printed it. PER_N_CSV is
goodpjw2008's per_n.csv at dataset version 324, read only for its attribution columns.
The issue's sides are the 12-place ceilings of jlevy/squares#1488's table.
"""

import csv
import json
import sys
from pathlib import Path

ISSUE_SIDES = {
    362: "19.533036155629", 366: "19.643970812864", 530: "23.518345773449",
    539: "23.724326275902", 542: "23.774567863014", 577: "24.517854225903",
    578: "24.533038239618", 588: "24.750232924958", 627: "25.533038239619",
    696: "26.840852823021", 786: "28.520824790727", 794: "28.669934866713",
    795: "28.686933607283", 816: "28.972357757341", 842: "29.502132933725",
    852: "29.677233672633", 859: "29.780018592921", 901: "30.502132933725",
    919: "30.781260796035", 962: "31.491423560192", 970: "31.633769104357",
    987: "31.854477989113", 990: "31.888759544718",
}
MIRANDA = {588, 696, 794, 962, 987, 990}
SOURCES = {
    "goodpjw2008-v324": {
        "dataset": "https://www.kaggle.com/datasets/goodpjw2008/squares-in-squares-union-register-packings/versions/324",
        "file": "submission.csv",
        "sha256": "f01699f1b71962e81e65654bffd00739bd8802aa9029ece72204a956a4d65c69",
        "reading": "rows whose n column is the count, with the file's header id,n,square_id,x,y,angle",
    },
    "emanuelemiranda-v4": {
        "dataset": "https://www.kaggle.com/datasets/emanuelemiranda/squares-in-squares-verified-packings/versions/4",
        "file": "packings.csv",
        "sha256": "56044decc8e8a26d8a384b17a7ef3d9e545167368abd861d66c7322f0ac6640b",
        "reading": "rows whose n column is the count (header n,square_id,x,y,angle), each prefixed with a "
        "running id from 0 so that the kaggle-csv adapter's header id,n,square_id,x,y,angle applies",
    },
}


def main() -> None:
    runs, per_n_path, out = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
    with per_n_path.open(newline="", encoding="utf-8") as handle:
        per_n = {int(row["n"]): row for row in csv.DictReader(handle)}
    rows, cpu, pairs = [], 0.0, 0
    for n in sorted(ISSUE_SIDES):
        lines = [json.loads(x) for x in (runs / f"n{n}.jsonl").read_text().splitlines() if x]
        head = lines[0]
        side = next(x["side_ceil12"] for x in lines if x.get("side_ceil12"))
        jobs = []
        for x in lines:
            if "control" not in x:
                continue
            seconds = x["cpu"]["exact_verify"] + x["cpu"]["independent"]
            cpu += seconds
            jobs.append({
                "job": x["control"],
                "exact_verify_passed": x["exact_verify_passed"],
                "independent_passed": x["independent_passed"],
                "failures": {"exact_verify": x["failures"][0], "independent": x["failures"][1]},
                "pairs_tested": x["pairs"],
                "cpu_seconds": round(seconds, 1),
            })
        positive = next(j for j in jobs if j["job"] == "positive")
        pairs += positive["pairs_tested"]
        source = "emanuelemiranda-v4" if n in MIRANDA else "goodpjw2008-v324"
        row = {
            "n": n,
            "source": source,
            "rows_read": head["rows"],
            "rows_sha256": head["rows_sha256"],
            "side_ceil12": side,
            "issue_side_ceil12": ISSUE_SIDES[n],
            "agrees_with_issue": side == ISSUE_SIDES[n],
            "accepted_on_both_routes": positive["exact_verify_passed"] is True
            and positive["independent_passed"] is True,
            "jobs": jobs,
        }
        if source == "goodpjw2008-v324":
            entry = per_n[n]
            row["per_n_v324"] = {
                "L_ours": entry["L_ours"],
                "origin": entry["origin"],
                "improved_here": entry["improved_here"],
                "credit": entry["credit"],
            }
        rows.append(row)
    summary = {
        "issue": "https://github.com/jlevy/squares/issues/1488",
        "lane": "lane-ap-1229 (intake pass of 29 December 2026, think-sy2r; bead think-pu2m)",
        "sources": SOURCES,
        "adapter": "devtools.upper_bound_reports.kaggle_csv",
        "routes": [
            "sqpack.witness.exact_verify (GMP backend) via devtools.evand_arrangement_reports.run_case",
            "devtools.check_rational_witness_independent via devtools.evand_arrangement_reports.run_case",
        ],
        "counts": len(rows),
        "accepted_on_both_routes": sum(r["accepted_on_both_routes"] for r in rows),
        "agree_with_issue": sum(r["agrees_with_issue"] for r in rows),
        "positive_pairs_total": pairs,
        "cpu_seconds_total": round(cpu, 1),
        "rows": rows,
    }
    out.write_text(json.dumps(summary, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(summary["counts"], summary["accepted_on_both_routes"], summary["agree_with_issue"],
          summary["positive_pairs_total"], summary["cpu_seconds_total"])


if __name__ == "__main__":
    main()
