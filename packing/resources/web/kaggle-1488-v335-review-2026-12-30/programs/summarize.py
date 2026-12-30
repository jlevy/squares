"""Collect lane BL's receipts for #1488's version 335 comment into out/summary.json
(30 December 2026, think-xow8).

usage: python -I summarize.py RUNS_DIR PER_N_CSV MANIFEST_JSON OUT_JSON

RUNS_DIR holds one n<N>.jsonl per count, as check_v335.py printed it: the reading line,
then one line per job for the counts that were decided. PER_N_CSV is goodpjw2008's
per_n.csv at dataset version 335, read only for its three credit columns. MANIFEST_JSON
is the published partition's witness manifest, corpus/n-325-1024/witnesses/v1, checked
against its pinned SHA-256. The register is this checkout's frontier/results.yaml, and
the house below 325 its case record. The comment's sides are the 12-place sides of
jlevy/squares#1488 issuecomment-8203103345, rounded up as it says.
"""

import csv
import hashlib
import json
import re
import sys
from fractions import Fraction
from pathlib import Path

# The packing root: the nearest directory above this file that holds devtools/.
PACKING = next(p for p in Path(__file__).resolve().parents if (p / "devtools").is_dir())
sys.path.insert(0, str(PACKING))

from sqpack.yamlio import safe_load  # noqa: E402

COMMENT = "https://github.com/jlevy/squares/issues/1488#issuecomment-8203103345"
# n: (the comment's new side, its "shortest side found before", where it says that is)
COMMENT_SIDES = {
    303: ("17.899304964225", "17.901789", "SquareMath page"),
    366: ("19.643730928464", "19.643971", "#1488"),
    627: ("25.532098899412", "25.533038", "#1488"),
    730: ("27.501241386187", "27.509202", "#1279"),
    754: ("27.898801969138", "27.899520", "#1279"),
    785: ("28.501241386187", "28.509095", "#1279"),
    786: ("28.520440978248", "28.520825", "#1488"),
    809: ("28.882632721709", "28.882891", "#1279"),
    842: ("29.501241386187", "29.502133", "#1488"),
    851: ("29.662829970581", "29.663154", "#1279"),
    856: ("29.741580171976", "29.744187", "SquareMath page"),
    874: ("29.967930912789", "29.968042", "#1279"),
    877: ("29.998440803982", "29.998865", "#1362"),
    901: ("30.501241388211", "30.502133", "#1488"),
    909: ("30.634150925375", "30.634273", "#1422"),
    917: ("30.755097990626", "30.755871", "#1279"),
    962: ("31.490969260588", "31.491424", "#1488"),
    966: ("31.562497134379", "31.562661", "#1455"),
    990: ("31.888642187194", "31.888760", "#1488"),
}
SOURCE = {
    "dataset": "https://www.kaggle.com/datasets/goodpjw2008/squares-in-squares-union-register-packings/versions/335",
    "version_created": "2026-12-29T17:24:46.21Z",
    "licence": "CC BY 4.0, by the dataset's Kaggle metadata",
    "file": "submission.csv",
    "bytes": 26342855,
    "sha256": "759d5905428f72042486d0e31bb60d90c33b9e1e8964bf38f34e0625c2460944",
    "per_n_csv_bytes": 387162,
    "per_n_csv_sha256": "9433f0d52a68d6be25e09810442ff5719d19180a4c27410eb02e0d041f9953b0",
    "reading": "rows whose n column is the count, with the file's header id,n,square_id,x,y,angle",
}
PARTITION = "corpus/n-325-1024/witnesses/v1"
PARTITION_SHA256 = "f99bcc1a120e67de873543678e117fe272fc798f47ea6e838733f767820844e5"
# "s(n) <= value" in a claim, the value a decimal or an exact rational.
BOUND = re.compile(r"s\((\d+)\)\s*(?:<=|≤)\s*([0-9]+/[0-9]+|[0-9]+\.[0-9]+)")


def ceil12(value: Fraction) -> str:
    scaled = -((-value.numerator * 10**12) // value.denominator)
    return f"{scaled // 10**12}.{scaled % 10**12:012d}"


def register_bounds(counts: set[int]) -> dict[int, list[dict]]:
    """Every registered upper bound the register states at each count, as `s(n) <= x`."""
    results = safe_load((PACKING / "frontier" / "results.yaml").read_text(encoding="utf-8"))
    found: dict[int, list[dict]] = {n: [] for n in counts}
    for result in results["results"]:
        if result.get("kind") != "upper-bound":
            continue
        scope = result.get("scope") or {}
        listed = set(scope.get("n_values") or [])
        for match in BOUND.finditer(result.get("claim") or ""):
            n = int(match.group(1))
            if n in counts and n in listed:
                found[n].append({
                    "id": result["id"],
                    "rungs": f"{result.get('verification')}/{result.get('confirmation')}",
                    "value": Fraction(match.group(2)),
                    "superseded_by": result.get("superseded_by"),
                })
    return found


def earlier_sides(counts: set[int]) -> dict[int, list[dict]]:
    """The dated upper-bound rows of frontier/source-coverage.yaml at each count."""
    coverage = safe_load(
        (PACKING / "frontier" / "source-coverage.yaml").read_text(encoding="utf-8")
    )
    found: dict[int, list[dict]] = {n: [] for n in counts}
    for row in coverage["beyond_horizon_claims"]:
        if row.get("n") in counts and row.get("claim") == "upper-bound":
            found[row["n"]].append(row)
    return found


def house_below_partition(n: int) -> Fraction:
    text = (PACKING / "frontier" / f"n-{n:03d}.md").read_text(encoding="utf-8")
    front = safe_load(text.split("---", 2)[1])
    return Fraction(front["packing"]["verified_upper_bound"]["exact_form"])


def main() -> None:
    runs, per_n_path, manifest_path, out = (Path(arg) for arg in sys.argv[1:5])
    manifest_bytes = manifest_path.read_bytes()
    assert hashlib.sha256(manifest_bytes).hexdigest() == PARTITION_SHA256
    partition = {entry["n"]: entry for entry in json.loads(manifest_bytes)["entries"]}
    per_n_bytes = per_n_path.read_bytes()
    assert hashlib.sha256(per_n_bytes).hexdigest() == SOURCE["per_n_csv_sha256"]
    per_n = {int(row["n"]): row for row in csv.DictReader(per_n_bytes.decode().splitlines())}
    registered = register_bounds(set(COMMENT_SIDES))
    dated = earlier_sides(set(COMMENT_SIDES))
    rows, cpu, pairs, decided = [], 0.0, 0, 0
    for n in sorted(COMMENT_SIDES):
        lines = [json.loads(x) for x in (runs / f"n{n}.jsonl").read_text().splitlines() if x]
        head = lines[0]
        assert head["file_sha256"] == SOURCE["sha256"] and head["rows_with_count"] == n
        side = Fraction(head["side_exact"])
        assert ceil12(side) == head["side_ceil12"]
        jobs = []
        for x in lines[1:]:
            seconds = x["cpu"]["exact_verify"] + x["cpu"]["independent"]
            cpu += seconds
            jobs.append({
                "job": x["control"],
                "exact_verify_passed": x["exact_verify_passed"],
                "independent_passed": x["independent_passed"],
                "failures": {"exact_verify": x["failures"][0], "independent": x["failures"][1]},
                "pairs_tested": x["pairs"][0],
                "cpu_seconds": round(seconds, 1),
            })
        positive = next((j for j in jobs if j["job"] == "positive"), None)
        controls = [j for j in jobs if j["job"] != "positive"]
        if positive is not None:
            decided += 1
            pairs += positive["pairs_tested"]
        comment_side, before, where = COMMENT_SIDES[n]
        bounds = sorted(registered[n], key=lambda b: b["value"])
        least = bounds[0] if bounds else None
        row = {
            "n": n,
            "rows_read": head["rows_with_count"],
            "lines": head["lines_first_last"],
            "lines_contiguous": head["lines_contiguous"],
            "rows_sha256": head["rows_sha256"],
            "side_ceil12": head["side_ceil12"],
            "comment_side_ceil12": comment_side,
            "comment_minus_side_ceil12_units": int(
                (Fraction(comment_side) - Fraction(head["side_ceil12"])) * 10**12
            ),
            "comment_before": {"side": before, "where": where},
            "decided": positive is not None,
            "accepted_on_both_routes": None
            if positive is None
            else positive["exact_verify_passed"] is True and positive["independent_passed"] is True,
            "controls_refused_on_both_routes": None
            if not controls
            else all(
                j["exact_verify_passed"] is False and j["independent_passed"] is False
                for j in controls
            ),
            "jobs": jobs,
            "register": [
                {
                    "id": b["id"],
                    "rungs": b["rungs"],
                    "side_ceil12": ceil12(b["value"]),
                    "above_side": f"{float(b['value'] - side):.9f}",
                    "superseded_by": b["superseded_by"],
                }
                for b in bounds
            ],
            "least_registered": None if least is None else least["id"],
            "below_least_registered_by": None
            if least is None
            else f"{float(least['value'] - side):.9f}",
        }
        if n in partition:
            entry = partition[n]
            standing = Fraction(entry["side_exact"])
            row["partition"] = {
                "side_ceil12": ceil12(standing),
                "author": entry["author"],
                "source_name": entry["source_name"],
                "below_by": f"{float(standing - side):.9f}",
            }
        else:
            house = house_below_partition(n)
            row["case_house"] = {
                "side_ceil12": ceil12(house),
                "below_by": f"{float(house - side):.9f}",
            }
        earlier = sorted(dated[n], key=lambda r: Fraction(r["value"]))
        row["earlier_sides"] = {
            "rows": len(earlier),
            "least": None
            if not earlier
            else {
                "value": earlier[0]["value"],
                "source_id": earlier[0]["source_id"],
                "disposition": earlier[0]["disposition"],
                "below_by": f"{float(Fraction(earlier[0]['value']) - side):.9f}",
            },
        }
        credit = per_n[n]
        row["per_n_v335"] = {
            "L_ours": credit["L_ours"],
            "credit": credit["credit"],
            "origin": credit["origin"],
            "improved_here": credit["improved_here"],
        }
        rows.append(row)
    summary = {
        "issue": "https://github.com/jlevy/squares/issues/1488",
        "comment": COMMENT,
        "lane": "lane-bl-1230 (intake pass of 30 December 2026, think-sy2r; bead think-xow8)",
        "source": SOURCE,
        "partition": {"name": PARTITION, "manifest_sha256": PARTITION_SHA256},
        "adapter": "devtools.upper_bound_reports.kaggle_csv",
        "routes": [
            "sqpack.witness.exact_verify (GMP backend) via devtools.evand_arrangement_reports.run_case",
            "devtools.check_rational_witness_independent via devtools.evand_arrangement_reports.run_case",
        ],
        "counts": len(rows),
        "decided": decided,
        "accepted_on_both_routes": sum(bool(r["accepted_on_both_routes"]) for r in rows),
        "controls_refused_on_both_routes": sum(
            bool(r["controls_refused_on_both_routes"]) for r in rows
        ),
        "ceilings_equal_to_comment": sum(
            r["comment_minus_side_ceil12_units"] == 0 for r in rows
        ),
        "positive_pairs_total": pairs,
        "cpu_seconds_total": round(cpu, 1),
        "rows": rows,
    }
    out.write_text(json.dumps(summary, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(
        summary["counts"],
        summary["decided"],
        summary["accepted_on_both_routes"],
        summary["controls_refused_on_both_routes"],
        summary["ceilings_equal_to_comment"],
        summary["positive_pairs_total"],
        summary["cpu_seconds_total"],
    )


if __name__ == "__main__":
    main()
