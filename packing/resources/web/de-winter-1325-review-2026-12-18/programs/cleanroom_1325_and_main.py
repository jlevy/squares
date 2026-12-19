"""Clean-room independent verification of #1325 (de Winter) tables & charge budgets,
plus exact comparison of both #1333 and #1325 against standing main (packing/frontier/n-*.md).
"""

from __future__ import annotations

import csv
import hashlib
import json
from fractions import Fraction
from math import isqrt
from pathlib import Path
import yaml

BASE = Path("/Users/levy/wrk/github/squares-tmp/review-k2m7-1325-1333")
DW = BASE / "src/de-winter-1325/lower_bounds_dec18"
FRONTIER = Path("/Users/levy/wrk/github/squares/packing/frontier")


def read_frontmatter(n: int) -> dict:
    p = FRONTIER / f"n-{n:03d}.md"
    if not p.exists():
        return {}
    text = p.read_text()
    assert text.startswith("---\n")
    end = text.index("\n---\n", 4)
    return yaml.safe_load(text[4:end])


def audit_sha256sums() -> dict:
    lines = (DW / "SHA256SUMS").read_text().splitlines()
    checked = 0
    for line in lines:
        if not line.strip():
            continue
        digest, rel = line.split(None, 1)
        rel = rel.lstrip("*")
        actual = hashlib.sha256((DW / rel).read_bytes()).hexdigest()
        assert actual == digest, f"SHA256SUMS mismatch on {rel}: {actual} != {digest}"
        checked += 1
    return {"sha256sums_entries_verified": checked}


def audit_dw_charges() -> list[dict]:
    with (DW / "charges.csv").open(newline="") as f:
        rows = list(csv.DictReader(f))
    out = []
    for row in rows:
        n = int(row["n"])
        k = int(row["board"])
        r = int(row["resolution"])
        shorten = int(row["shorten"])
        G = 10**9 if r <= 10 else 997_920_000
        assert int(row["scale"]) == G
        side = k * G - shorten
        assert Fraction(side, G) == Fraction(row["side"])
        m = k * r
        X = [i * (G // r) - (0 if i < m // 2 else shorten // 2 if i == m // 2 else shorten) for i in range(m + 1)]
        dx = [X[i + 1] - X[i] for i in range(m)]
        assert dx == dx[::-1] and min(dx) > 0 and X[0] == 0 and X[-1] == side

        cdir = DW / "charges" / str(n)
        lines_data = [[int(x) for x in l.split()] for l in (cdir / "lines.txt").read_text().splitlines()]
        sel_data = [[int(x) for x in l.split()] for l in (cdir / "selectors.txt").read_text().splitlines()]
        pts_data = [[int(x) for x in l.split()] for l in (cdir / "points.txt").read_text().splitlines()]

        assert len(lines_data) == m + 1 and lines_data == lines_data[::-1]
        line_cost = 0
        for v in lines_data:
            assert len(v) == m and v == v[::-1] and 0 <= min(v) <= max(v) <= G
            line_cost += 2 * sum((w * r * d + G - 1) // G for w, d in zip(v, dx))

        assert sel_data[0] == [len(sel_data) - 1]
        sel_cost = sum(8 * s[0] for s in sel_data[1:])

        p_cnt, T = pts_data[0]
        assert p_cnt + 1 == len(pts_data)
        pts_cost = sum(8 * p[2] for p in pts_data[1:])

        margin = n * T - line_cost - sel_cost - pts_cost
        assert line_cost == int(row["line_cost"])
        assert sel_cost == int(row["selector_cost"])
        assert pts_cost == int(row["point_cost"])
        assert T == int(row["threshold"])
        assert margin == int(row["margin"]) and margin > 0

        out.append({
            "n": n,
            "board": k,
            "resolution": r,
            "shorten": shorten,
            "side": row["side"],
            "relation": "=" if shorten == 0 else ">=",
            "scale": G,
            "threshold": T,
            "line_cost": line_cost,
            "selector_cost": sel_cost,
            "point_cost": pts_cost,
            "margin": margin,
            "num_selectors": len(sel_data) - 1,
            "num_points": p_cnt,
        })
    return out


def extract_main_bounds(fm: dict) -> tuple[str | None, Fraction | None, Fraction | None]:
    pk = fm.get("packing", fm)
    status = pk.get("status")
    lb = None
    ub = None
    for key in ("verified_lower_bound", "reported_lower_bound"):
        v = pk.get(key)
        if isinstance(v, dict) and v.get("value") is not None:
            lb = Fraction(str(v["value"]))
            break
    for key in ("verified_upper_bound", "reported_upper_bound"):
        v = pk.get(key)
        if isinstance(v, dict) and v.get("value") is not None:
            ub = Fraction(str(v["value"]))
            break
    return status, lb, ub


def main() -> None:
    sha_res = audit_sha256sums()
    print(f"SHA256SUMS verified: {sha_res['sha256sums_entries_verified']} files")

    charges = audit_dw_charges()
    print("\n=== #1325 Charge Certificates (clean-room recomputed) ===")
    for c in charges:
        print(
            f"n={c['n']:3d}  s({c['n']}) {c['relation']:2s} {c['side']:<8s}  "
            f"k={c['board']:2d} r={c['resolution']:2d}  T={c['threshold']}  "
            f"L={c['line_cost']} S={c['selector_cost']} P={c['point_cost']}  margin={c['margin']}"
        )

    # Inspect one frontmatter to verify keys
    sample_fm = read_frontmatter(114)
    print("\nSample main frontmatter keys (n=114):", sorted(sample_fm.keys()))
    for k in ("status", "best_lower_bound", "best_upper_bound", "lower_bound", "upper_bound", "bounds", "exact_value"):
        if k in sample_fm:
            print(f"  {k}: {sample_fm[k]}")

    # Load bounds.csv and check against main
    with (DW / "bounds.csv").open(newline="") as f:
        dw_bounds = list(csv.DictReader(f))
    assert len(dw_bounds) == 209

    rel_counts = {"=": 0, ">": 0, ">=": 0}
    proof_kinds = {"charge": 0, "area": 0}
    direct_vs_borrowed = {"direct": 0, "borrowed": 0}
    used_charge_ids = set()
    used_area_ids = set()

    main_cmp_1325 = {
        "total": 0,
        "open_on_main": 0,
        "already_closed_on_main": [],
        "strictly_above_main_lb": 0,
        "not_above_main_lb": [],
        "exceeds_main_ub": [],
        "equals_main_ub": [],
        "missing_main_file": [],
    }

    for row in dw_bounds:
        n = int(row["n"])
        rel = row["relation"]
        side = Fraction(row["side"])
        rel_counts[rel] += 1
        pid = row["proof"]
        if pid.startswith("charge"):
            proof_kinds["charge"] += 1
            used_charge_ids.add(pid)
        else:
            proof_kinds["area"] += 1
            used_area_ids.add(pid)
        if int(row["source"]) == n and int(row["border"]) == 0:
            direct_vs_borrowed["direct"] += 1
        else:
            direct_vs_borrowed["borrowed"] += 1

        fm = read_frontmatter(n)
        main_cmp_1325["total"] += 1
        if not fm:
            main_cmp_1325["missing_main_file"].append(n)
            continue
        status, lb, ub = extract_main_bounds(fm)
        if status == "open":
            main_cmp_1325["open_on_main"] += 1
        else:
            main_cmp_1325["already_closed_on_main"].append((n, status))
        if lb is not None:
            if side > lb:
                main_cmp_1325["strictly_above_main_lb"] += 1
            else:
                main_cmp_1325["not_above_main_lb"].append((n, str(side), str(lb)))
        if ub is not None:
            if side > ub:
                main_cmp_1325["exceeds_main_ub"].append((n, str(side), str(ub)))
            elif side == ub:
                main_cmp_1325["equals_main_ub"].append((n, rel, str(side), str(ub)))

    print("\n=== #1325 bounds.csv summary ===")
    print("Relations:", rel_counts)
    print("Proof kinds:", proof_kinds, f"(unique charge proofs: {len(used_charge_ids)}, unique area proofs: {len(used_area_ids)})")
    print("Direct vs borrowed:", direct_vs_borrowed)
    print("Used charge proofs:", sorted(used_charge_ids))
    print("Main comparison (#1325):", json.dumps(main_cmp_1325, indent=2))

    # Compare #1333 (8 rows) against main AND against #1325
    dw_by_n = {int(r["n"]): (r["relation"], Fraction(r["side"])) for r in dw_bounds}
    k1333_rows = [
        (42, ">", Fraction("6.875")),
        (57, ">", Fraction("7.914")),
        (74, ">", Fraction("8.9465")),
        (93, ">", Fraction("9.975")),
        (114, "=", Fraction(11)),
        (137, "=", Fraction(12)),
        (162, "=", Fraction(13)),
        (189, "=", Fraction(14)),
    ]
    print("\n=== #1333 comparison against standing main and #1325 ===")
    main_cmp_1333 = []
    for n, rel, side in k1333_rows:
        fm = read_frontmatter(n)
        status, lb, ub = extract_main_bounds(fm)
        dw_entry = dw_by_n.get(n)
        rec = {
            "n": n,
            "claim_rel": rel,
            "claim_side": str(float(side)) if side.denominator != 1 else str(side.numerator),
            "claim_exact": str(side),
            "main_status": status,
            "main_lb": str(lb) if lb is not None else None,
            "main_ub": str(ub) if ub is not None else None,
            "dw_1325_rel": dw_entry[0] if dw_entry else None,
            "dw_1325_side": str(dw_entry[1]) if dw_entry else None,
            "beats_main_lb": (lb is None or side > lb),
            "beats_dw_1325": (dw_entry is None or side > dw_entry[1]),
            "le_main_ub": (ub is None or side <= ub),
        }
        main_cmp_1333.append(rec)
        print(
            f"n={n:3d}  claim: {rel} {rec['claim_side']:<7s}  "
            f"main({status}): lb={rec['main_lb']} ub={rec['main_ub']}  "
            f"#1325: {rec['dw_1325_rel']} {rec['dw_1325_side']}  "
            f"beats_main={rec['beats_main_lb']} beats_1325={rec['beats_dw_1325']}"
        )

    out_path = BASE / "receipts/cleanroom_1325_and_main.json"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps({
        "sha256sums": sha_res,
        "charges_1325": charges,
        "bounds_1325_summary": {
            "relations": rel_counts,
            "proof_kinds": proof_kinds,
            "unique_charge_proofs": sorted(used_charge_ids),
            "unique_area_proofs_count": len(used_area_ids),
            "direct_vs_borrowed": direct_vs_borrowed,
        },
        "main_comparison_1325": main_cmp_1325,
        "main_comparison_1333": main_cmp_1333,
    }, indent=2) + "\n")
    print(f"\nWrote {out_path}")


if __name__ == "__main__":
    main()
