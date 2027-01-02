"""Lane r1552 (2 January 2027, think-ffk2): collect the receipts of the archive checks into
one summary and the tables the review prints.

usage: python -I r1552_summarize.py AGAINST_MAIN_JSON RUNS_DIR LEAN_WITNESSES_JSON OUT_DIR

AGAINST_MAIN_JSON is r1552_against_main.py's output, RUNS_DIR holds r1552_check.py's
nNNNN.jsonl files, LEAN_WITNESSES_JSON is r1552_lean_witnesses.py's output with `check`.
Writes OUT_DIR/summary.json, OUT_DIR/below-main.tsv (every count at which the archive's
exact side is below what this checkout holds, with whether it was decided exactly here),
OUT_DIR/exact-checks.tsv (every exact decision and control) and OUT_DIR/tables.md.
Standard library only.
"""

import json
import sys
from pathlib import Path

NAMED = [229, 238, 239, 264, 266, 269, 270, 271, 272, 298, 303, 305, 306, 626, 295, 304]


def main() -> None:
    against, runs, lean, out = (Path(a) for a in sys.argv[1:5])
    rows = {r["n"]: r for r in json.loads(against.read_text(encoding="utf-8"))["rows"]}
    positives: dict[int, dict] = {}
    controls: list[dict] = []
    cpu = 0.0
    for path in sorted(runs.glob("n*.jsonl")):
        for line in path.read_text(encoding="utf-8").splitlines():
            rec = json.loads(line)
            if "control" not in rec:
                continue
            cpu += rec["cpu"]
            if rec["control"] == "positive":
                positives[rec["n"]] = rec
            else:
                controls.append(rec)
    out.mkdir(parents=True, exist_ok=True)

    def passed(n: int) -> str:
        if n not in positives:
            return "not decided"
        p = positives[n]
        return "yes" if p["exact_verify_passed"] and p["independent_passed"] else "NO"

    below = [r for r in rows.values() if r["relation"] == "below"]
    lines = ["n\ttier\tarchive_side_ceil12\tmain_side_ceil12\tmain_minus_side\tmain_holder"
             "\tleast_queued_claim\tdecided_exactly_here_both_routes"]
    for r in sorted(below, key=lambda r: r["n"]):
        q = r.get("least_queued_claim")
        lines.append("\t".join([
            str(r["n"]), r["attribution_tier"], r["side_ceil12"], r["main_side_ceil12"],
            r["main_minus_side"], r["main_holder"],
            f"{q['value']} (issue {q['issue']})" if q else "", passed(r["n"]),
        ]))
    (out / "below-main.tsv").write_text("\n".join(lines) + "\n", encoding="utf-8")

    lines = ["n\tjob\texact_verify\tindependent\tpairs\tleast_wall\tleast_pair_gap\tcpu_s"]
    for n in sorted(positives):
        p = positives[n]
        lines.append("\t".join(str(v) for v in (
            n, "positive", p["exact_verify_passed"], p["independent_passed"], p["pairs"][0],
            p["min_wall_float"], p["min_pair_gap_float"], p["cpu"])))
    for c in controls:
        if c["control"].startswith("sharp:"):
            for stage in ("at_contact", "past_contact"):
                v = c[stage]
                lines.append("\t".join(str(x) for x in (
                    c["n"], f"{c['control']} {stage}", v["exact_verify"]["passed"],
                    v["independent"]["passed"], "", v["independent"]["wall_float"],
                    v["independent"]["gap_float"], c["cpu"])))
        else:
            lines.append("\t".join(str(v) for v in (
                c["n"], c["control"], c["exact_verify_passed"], c["independent_passed"],
                c["pairs"][0], c["min_wall_float"], c["min_pair_gap_float"], c["cpu"])))
    (out / "exact-checks.tsv").write_text("\n".join(lines) + "\n", encoding="utf-8")

    own = [r for r in rows.values() if r["attribution_tier"] == "strictly_own"]
    own_below = [r for r in own if r["relation"] == "below"]
    decided = sorted(positives)
    refused = [
        c for c in controls
        if not c["control"].startswith("sharp:")
        and c["exact_verify_passed"] is False and c["independent_passed"] is False
    ]
    sharp = [c for c in controls if c["control"].startswith("sharp:")]
    sharp_ok = [
        c for c in sharp
        if all(c["at_contact"][r]["passed"] for r in ("exact_verify", "independent"))
        and not any(c["past_contact"][r]["passed"] for r in ("exact_verify", "independent"))
    ]
    summary = {
        "counts_decided_exactly": len(decided),
        "counts_passed_both_routes": sum(passed(n) == "yes" for n in decided),
        "counts_failed": [n for n in decided if passed(n) != "yes"],
        "decided": decided,
        "strictly_own": len(own),
        "strictly_own_below_main": len(own_below),
        "strictly_own_below_main_decided": sorted(r["n"] for r in own_below if r["n"] in positives),
        "strictly_own_below_main_not_decided": sorted(r["n"] for r in own_below if r["n"] not in positives),
        "strictly_own_not_below_main": {
            str(r["n"]): [r["relation"], r["main_minus_side"], r["main_holder"]]
            for r in sorted(own, key=lambda r: r["n"]) if r["relation"] != "below"
        },
        "external_below_main": sorted(
            r["n"] for r in below if r["attribution_tier"] != "strictly_own"
        ),
        "queued_claim_not_above_archive": {
            str(r["n"]): r["least_queued_claim"] for r in below
            if "least_queued_claim" in r and float(r["least_queued_claim"]["minus_side"]) <= 0
        },
        "gross_controls_refused_by_both_routes": len(refused),
        "gross_controls_run": len(controls) - len(sharp),
        "sharp_controls_accepted_at_contact_and_refused_past_it": len(sharp_ok),
        "sharp_controls_run": len(sharp),
        "least_pair_gap_over_decided": min(
            (positives[n]["min_pair_gap_float"] for n in decided), default=None),
        "least_margin_below_main_over_decided": min(
            (float(rows[n]["main_minus_side"]) for n in decided if rows[n]["relation"] == "below"),
            default=None),
        "cpu_seconds_exact_checks": round(cpu, 1),
    }
    (out / "summary.json").write_text(json.dumps(summary, indent=1) + "\n", encoding="utf-8")

    md = ["| $n$ | Table's tier | Exact side, 12 places up | `main` | `main` minus side | Both exact routes | Least pair gap |",
          "| ---: | --- | ---: | ---: | ---: | --- | ---: |"]
    for n in NAMED + [72, 110]:
        r, p = rows[n], positives.get(n)
        md.append(
            f"| {n} | {r['attribution_tier'].replace('_', ' ')} | {r['side_ceil12']} | {r['main_side_ceil12']} "
            f"| {float(r['main_minus_side']):.3e} | {'accept' if passed(n) == 'yes' else passed(n)} "
            f"| {p['min_pair_gap_float']:.2e} |" if p else f"| {n} | not decided |")
    md.append("")
    witnesses = json.loads(lean.read_text(encoding="utf-8"))
    md += ["| $n$ | $K$ | $j$ | Lean side | Both routes here | Archive row | Lean minus archive | `main` | Lean minus `main` | `main` holds $< K$ |",
           "| ---: | ---: | ---: | ---: | --- | --- | ---: | ---: | ---: | --- |"]
    for w in witnesses:
        ok = "accept" if w.get("exact_verify_passed") and w.get("independent_passed") else "NO"
        md.append(
            f"| {w['n']} | {w['K']} | {w['j']} | {w['lean_side']} | {ok} "
            f"| {'own' if w['archive_tier'] == 'strictly_own' else 'external'} | {w['lean_minus_archive']} "
            f"| {w['main_side_ceil12']} | {w['lean_minus_main']} | {'yes' if w['main_below_K'] else 'no'} |")
    (out / "tables.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in summary.items() if not isinstance(v, (list, dict)) or len(v) < 8}, indent=1))


if __name__ == "__main__":
    main()
