"""Exhaustive table checks for issue 1290: best.csv and comparison.csv against main.

Written by review lane r1290 before it opened any program of the source.  It reads the
source's CSV tables as data, this repository's case files for n <= 324, the maintained
assembler `devtools.assemble_n1024_lower_bounds` for n = 325..1000 (OR-1: the tool is
called, not copied), the beyond-horizon upper-bound claims in source-coverage.yaml, and
the published n = 325..1024 witness manifest.

Usage (any working directory, interpreter started with -I):
  python -I r1290_tables.py SOURCE_DIR PACKING_ROOT MANIFEST_JSON [--selftest]

Controls K1 (contradictions), K2 (baseline), K3 (family arithmetic) and K9 (transfer
arithmetic) of the frozen plan.  Prints a JSON receipt.
"""

from __future__ import annotations

import csv
import json
import math
import sys
from fractions import Fraction
from pathlib import Path
from typing import Any

EXACT_COUNTS = [k * k - 6 for k in range(10, 32) if k != 14]
ISSUE_EXACT = [94, 115, 138, 163, 219, 250, 283, 318, 355, 394, 435, 478, 523, 570, 619, 670, 723, 778, 835, 894, 955]


def dec(text: str) -> Fraction:
    text = text.strip()
    if not text:
        raise ValueError("empty number")
    return Fraction(text)


def lane_value(lane: dict[str, Any] | None) -> tuple[Fraction | None, bool, str]:
    """(value, exact, display) of a case-file bound lane; exact is False for a display decimal."""
    if not lane:
        return None, False, ""
    ef = lane.get("exact_form")
    val = lane.get("value")
    if ef is not None:
        try:
            return Fraction(str(ef).strip()), True, str(ef)
        except (ValueError, ZeroDivisionError):
            pass
    if val is not None:
        text = str(val).strip().rstrip("…").rstrip(".")
        try:
            return Fraction(text), ef is None and "…" not in str(val), str(val) if ef is None else f"{val} ({ef})"
        except ValueError:
            return None, False, str(val)
    return None, False, ""


def load_case(packing: Path, n: int) -> dict[str, Any]:
    import yaml

    text = (packing / "frontier" / f"n-{n:03d}.md").read_text(encoding="utf-8")
    end = text.index("\n---\n", 4)
    return dict(yaml.safe_load(text[4:end])["packing"])


def main_bounds(packing: Path, manifest: Path) -> dict[int, dict[str, Any]]:
    """What main holds at each count 1..1000: status, lower lanes, upper bounds."""
    sys.path.insert(0, str(packing))
    from devtools import assemble_n1024_lower_bounds as asm  # noqa: PLC0415

    out: dict[int, dict[str, Any]] = {}
    for n in range(1, 325):
        case = load_case(packing, n)
        vl, vl_exact, vl_disp = lane_value(case.get("verified_lower_bound"))
        rl, rl_exact, rl_disp = lane_value(case.get("reported_lower_bound"))
        vu, _, vu_disp = lane_value(case.get("verified_upper_bound"))
        ru, _, ru_disp = lane_value(case.get("reported_upper_bound"))
        out[n] = {
            "status": str(case.get("status")),
            "reported_status": str(case.get("reported_status")),
            "verified_lower": vl, "verified_lower_exact": vl_exact, "verified_lower_display": vl_disp,
            "reported_lower": rl, "reported_lower_exact": rl_exact, "reported_lower_display": rl_disp,
            "uppers": [(name, v) for name, v in (("verified_upper", vu), ("reported_upper", ru)) if v is not None],
            "upper_display": f"{vu_disp} / {ru_disp}",
        }  # fmt: skip
    report = asm.assemble_lower_bounds(n_min=325, n_max=1000)
    records = report["records"] if isinstance(report, dict) and "records" in report else report
    man = json.loads(manifest.read_text(encoding="utf-8"))
    man_side: dict[int, Fraction] = {}
    for e in man["entries"]:
        try:
            man_side[int(e["n"])] = Fraction(str(e["side_exact"]))
        except (ValueError, ZeroDivisionError):
            man_side[int(e["n"])] = Fraction(str(e["side_float"]))  # algebraic sides: display value
    bh: dict[int, Any] = {}
    try:
        from devtools import audit_n1024_sources as audit  # noqa: PLC0415

        bh, _ = audit.load_beyond_horizon_claims(packing / "frontier" / "source-coverage.yaml", n_min=325, n_max=1000)
    except Exception as exc:  # the claims are an extra source; say so if unavailable
        out[0] = {"beyond_horizon_error": repr(exc)}
    for rec in records:
        n = int(rec["n"])
        uppers = [("trivial-grid", Fraction(math.isqrt(n - 1) + 1))]
        if n in man_side:
            uppers.append(("published-witness-manifest", man_side[n]))
        if n in bh:
            row = bh[n]
            for attr in ("value",):
                v = getattr(row, attr, None)
                if v is not None:
                    uppers.append(("beyond-horizon-claim", Fraction(str(v))))
                    break
        out[n] = {
            "status": str(rec.get("status")),
            "reported_status": str(rec.get("reported_status")),
            "verified_lower": Fraction(str(rec["verified_lower_bound"]["value"])),
            "verified_lower_exact": False,
            "verified_lower_display": str(rec["verified_lower_bound"]["value"]),
            "reported_lower": Fraction(str(rec["reported_lower_bound"]["value"])),
            "reported_lower_exact": False,
            "reported_lower_display": str(rec["reported_lower_bound"]["value"]),
            "uppers": uppers,
            "upper_display": "",
        }
    return out


def check(best_rows: list[dict[str, str]], comp_rows: list[dict[str, str]], main: dict[int, dict[str, Any]]) -> dict[str, Any]:
    res: dict[str, Any] = {}
    # K3: the family
    res["family"] = {
        "k_range_counts": len([k for k in range(10, 32)]),
        "new_exact_counts": EXACT_COUNTS,
        "issue_list_matches": EXACT_COUNTS == ISSUE_EXACT,
        "grid_minus_six_fits": all(k * k - 6 <= k * k for k in range(10, 32)),
    }
    rel = {">": 0, ">=": 0, "=": 0}
    rows = []
    for r in best_rows:
        n = int(r["n"])
        side = dec(r["side"])
        comp = dec(r["comparison"])
        gain = dec(r["gain"])
        rel[r["relation"]] += 1
        rows.append({"n": n, "relation": r["relation"], "side": side, "comparison": comp, "gain": gain,
                     "proof": r["proof"], "source": int(r["source"]), "border": int(r["border"]),
                     "kdA": (r["k"], r["d"], r["A"])})  # fmt: skip
    ns = [r["n"] for r in rows]
    res["best"] = {
        "rows": len(rows),
        "distinct_counts": len(set(ns)),
        "sorted": ns == sorted(ns),
        "relations": rel,
        "exact_rows_match_family": sorted(r["n"] for r in rows if r["relation"] == "=") == EXACT_COUNTS,
        "exact_rows_side_is_k": all(r["side"] == math.isqrt(r["n"]) + 1 for r in rows if r["relation"] == "="),
        "weak_rows": [(r["n"], str(r["side"])) for r in rows if r["relation"] == ">="],
        "gain_is_side_minus_comparison": all(r["gain"] == r["side"] - r["comparison"] for r in rows),
        "mean_gain": float(sum(r["gain"] for r in rows) / len(rows)),
        "max_gain": max((float(r["gain"]), r["n"]) for r in rows),
        "min_gain": min((float(r["gain"]), r["n"]) for r in rows),
        "distinct_proofs": len({r["proof"] for r in rows}),
        "counts_le_324": sum(1 for n in ns if n <= 324),
        "counts_ge_325": sum(1 for n in ns if n >= 325),
    }
    # comparison.csv agrees with best.csv, and its open rows are best.csv's rows
    comp_by_n = {int(r["n"]): r for r in comp_rows}
    open_rows = sorted(n for n, r in comp_by_n.items() if r["baseline_status"] == "open")
    res["comparison_csv"] = {
        "rows": len(comp_rows),
        "covers_1_to_1000": sorted(comp_by_n) == list(range(1, 1001)),
        "open_rows": len(open_rows),
        "open_rows_equal_best_rows": open_rows == ns,
        "status_counts": {s: sum(1 for r in comp_rows if r["baseline_status"] == s) for s in sorted({r["baseline_status"] for r in comp_rows})},
        "source_counts": {s: sum(1 for r in comp_rows if r["baseline_status"] == "open" and r["comparison_source"] == s)
                          for s in sorted({r["comparison_source"] for r in comp_rows if r["baseline_status"] == "open"})},
        "best_fields_agree": all(
            comp_by_n[r["n"]]["best_relation"] == r["relation"] and dec(comp_by_n[r["n"]]["best_side"]) == r["side"]
            and dec(comp_by_n[r["n"]]["comparison"]) == r["comparison"] for r in rows),
    }  # fmt: skip
    # K2: baseline against main.  For n >= 325 the assembler prints 12 places rounded down,
    # so a comparison value within 2e-12 above it is the same number.
    base = {"equal_to_main_best_lower": 0, "equal_within_assembler_display_2e-12": 0,
            "above_main_best_lower_by_source": {}, "above_main_best_lower_range": None,
            "below_main_best_lower": [], "claim_not_above_main": [], "claimed_count_not_open_on_main": [],
            "open_on_main_not_claimed": [], "least_claim_minus_main_best_lower": None}  # fmt: skip
    above = []
    for r in rows:
        m = main[r["n"]]
        lowers = [v for v in (m["verified_lower"], m["reported_lower"]) if v is not None]
        best_lower = max(lowers)
        d = r["comparison"] - best_lower
        src = comp_by_n[r["n"]]["comparison_source"]
        if d == 0:
            base["equal_to_main_best_lower"] += 1
        elif 0 < d <= Fraction(2, 10**12) and r["n"] >= 325:
            base["equal_within_assembler_display_2e-12"] += 1
        elif d > 0:
            above.append((float(d), r["n"]))
            base["above_main_best_lower_by_source"][src] = base["above_main_best_lower_by_source"].get(src, 0) + 1
        else:
            base["below_main_best_lower"].append((r["n"], float(d), str(r["comparison"]), m["verified_lower_display"], m["reported_lower_display"]))
        if r["relation"] == ">" and r["side"] < best_lower or r["relation"] != ">" and r["side"] <= best_lower:
            base["claim_not_above_main"].append((r["n"], str(r["side"]), float(best_lower)))
        gap = (float(r["side"] - best_lower), r["n"])
        if base["least_claim_minus_main_best_lower"] is None or gap < base["least_claim_minus_main_best_lower"]:
            base["least_claim_minus_main_best_lower"] = gap
        if m["status"] != "open" or m["reported_status"] != "open":
            base["claimed_count_not_open_on_main"].append((r["n"], m["status"], m["reported_status"]))
    if above:
        base["above_main_best_lower_range"] = {"count": len(above), "min": min(above), "max": max(above)}
    claimed = set(ns)
    for n in range(1, 1001):
        if n in main and main[n]["status"] == "open" and main[n]["reported_status"] == "open" and n not in claimed:
            base["open_on_main_not_claimed"].append(n)
    res["baseline_vs_main"] = base
    # K1: contradictions
    contra, equal_upper, tight = [], [], None
    for r in rows:
        for name, up in main[r["n"]]["uppers"]:
            gap = up - r["side"]
            if gap < 0 or (gap == 0 and r["relation"] == ">"):
                contra.append((r["n"], r["relation"], str(r["side"]), name, float(up)))
            elif gap == 0:
                equal_upper.append((r["n"], name))
            if gap > 0 and (tight is None or gap < tight[0]):
                tight = (gap, r["n"], name)
    res["contradictions"] = {
        "rows_checked": len(rows),
        "upper_bounds_compared": sum(len(main[r["n"]]["uppers"]) for r in rows),
        "claims_above_an_upper_bound": contra,
        "claims_equal_to_an_upper_bound_counts": sorted({n for n, _ in equal_upper}),
        "equal_only_at_exact_rows": sorted({n for n, _ in equal_upper}) == EXACT_COUNTS,
        "tightest_positive_gap": (float(tight[0]), tight[1], tight[2]) if tight else None,
        "five_tightest_gaps_n_ge_325": sorted(
            (float(min(u for _, u in main[r["n"]]["uppers"]) - r["side"]), r["n"]) for r in rows if r["n"] >= 325 and r["relation"] != "="
        )[:5],
        "five_tightest_gaps_n_le_324": sorted(
            (float(min(u for _, u in main[r["n"]]["uppers"]) - r["side"]), r["n"]) for r in rows if r["n"] <= 324 and r["relation"] != "="
        )[:5],
    }
    # K9: transfer arithmetic
    bad, kinds, by_proof = [], {"own": 0, "border": 0, "deletion": 0}, {}
    for r in rows:
        j = math.isqrt(r["n"])
        t = r["border"]
        if not (t >= 0 and r["source"] <= r["n"] + (j + t) ** 2 - j * j):
            bad.append((r["n"], r["source"], t))
        kinds["own" if (r["source"] == r["n"] and t == 0) else ("border" if t > 0 else "deletion")] += 1
        key = (r["proof"], r["kdA"])
        by_proof.setdefault(key, set()).add((r["side"] + t, r["source"], r["relation"] if r["relation"] != "=" else ">="))
    res["transfers"] = {
        "kinds": kinds,
        "arithmetic_failures": bad,
        "distinct_proof_and_parameters": len(by_proof),
        "source_count_below_claimed_count": sorted((r["n"], r["source"]) for r in rows if r["source"] < r["n"]),
        "source_count_above_claimed_count": sorted((r["n"], r["source"], r["border"]) for r in rows if r["source"] > r["n"]),
        "proofs_with_several_source_sides": sorted(str(p) for p, v in by_proof.items() if len(v) > 1)[:50],
        "proofs_with_several_source_sides_count": sum(1 for v in by_proof.values() if len(v) > 1),
    }
    return res


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def main_cli() -> int:
    src, packing, manifest = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
    best = read_csv(src / "best.csv")
    comp = read_csv(src / "comparison.csv")
    main = main_bounds(packing, manifest)
    res = check(best, comp, main)
    if "--selftest" in sys.argv:
        # K1 self-test: a row placed 1e-9 above an upper bound must be flagged
        mut = [dict(r) for r in best]
        n0 = int(mut[5]["n"])
        up = min(v for _, v in main[n0]["uppers"])
        mut[5]["side"] = str(float(up) + 1e-9)
        mut[5]["gain"] = str(Fraction(mut[5]["side"]) - Fraction(mut[5]["comparison"]))
        r1 = check(mut, comp, main)
        # K2 self-test: a comparison value lowered by 1e-6 must be flagged
        mut2 = [dict(r) for r in best]
        mut2[7]["comparison"] = str(Fraction(mut2[7]["comparison"]) - Fraction(1, 10**6))
        r2 = check(mut2, comp, main)
        res["selftest"] = {
            "K1_mutant_flagged": {c[0] for c in r1["contradictions"]["claims_above_an_upper_bound"]} == {n0},
            "K2_mutant_flagged": [c[0] for c in r2["baseline_vs_main"]["below_main_best_lower"]].count(int(mut2[7]["n"])) == 1,
        }
    if 0 in main:
        res["note"] = main[0]
    print(json.dumps(res, indent=1, default=str))
    return 0


if __name__ == "__main__":
    raise SystemExit(main_cli())
