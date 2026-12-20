"""Independent clean-room mathematical & frontier audit for GitHub issue #1344."""
from __future__ import annotations

import csv
import json
import statistics
import sys
from fractions import Fraction as Q
from pathlib import Path

WORK = Path("/Users/levy/wrk/github/squares-tmp/review-1344-n325-733-lb")
PKG = WORK / "repo" / "lower_bounds_dec19_area"
MANIFEST = WORK / "manifest_325_1024.json"
FRON_1330 = Path("/Users/levy/wrk/github/squares-tmp/review-k2m7-1330-1331/frontier_comparison_1330.json")

M = 1 << 48


def cleanroom_area_mass(path: Path) -> tuple[int, Q, Q]:
    lines = path.read_text().splitlines()
    assert len(lines) == 3, f"{path}: expected 3 lines"
    n, V, N, S, D = map(int, lines[0].split())
    z = list(map(int, lines[1].split()))
    c = list(map(int, lines[2].split()))
    assert 1 <= n <= 1024 and 0 < V < 33 * S and S > 0 and D > 0
    assert 0 < N <= 400 and len(z) == N + 1 and z[0] == 0 and z[-1] == V
    assert all(a < b for a, b in zip(z, z[1:]))
    assert all(a + b == V for a, b in zip(z, reversed(z)))
    h = (N + 1) // 2
    assert len(c) == h * (h + 1) // 2 and min(c) >= 0
    # Independent brute-force integration over all N x N cells
    idx = [min(i, N - 1 - i) for i in range(N)]
    total = 0
    for i in range(N):
        wi = z[i + 1] - z[i]
        ai = idx[i]
        for j in range(N):
            wj = z[j + 1] - z[j]
            bj = idx[j]
            p, q = (ai, bj) if ai <= bj else (bj, ai)
            val = c[p + q * (q + 1) // 2]
            if val:
                total += val * wi * wj
    return n, Q(V, S), Q(total, S * S * D)


def cleanroom_allowance(path: Path, n: int, mass: Q) -> dict:
    raw = path.read_text().splitlines()
    base, count = map(int, raw[0].split())
    assert 0 <= base < M and count == len(raw) - 1 and count <= 1024
    extra: dict[tuple[int, int], int] = {}
    for ln in raw[1:]:
        i, j, val = map(int, ln.split())
        assert 0 <= i < 32 and 0 <= j < 32 and (i, j) not in extra
        assert 0 < val < M - base
        extra[(i, j)] = val
    for (i, j), val in extra.items():
        assert extra.get((j, i)) == val, f"{path}: asymmetric ({i},{j})"
    paid_ticks = n * base + 4 * sum(extra.values())
    cost = Q(paid_ticks, M)
    margin = n - mass - cost
    assert margin > 0, f"{path}: nonpositive margin {margin}"
    return {
        "base": base,
        "nonzero_ordered_bins": count,
        "paid_ticks": paid_ticks,
        "cost_float": float(cost),
        "margin_exact": str(margin),
        "margin_float": float(margin),
    }


def cleanroom_line(folder: Path) -> dict:
    k, r, n, d, T, b = map(int, (folder / "params").read_text().split())
    assert folder.name == str(n) and 6 <= k <= 34 and 8 <= r <= 20 and r % 2 == 0
    g = 10**9 if r <= 10 else 997920000
    assert g % r == 0 and d % r == 0 and d % 40 == 0 and 0 < d < 2 * g // r and b in (1, 2) and d % b == 0
    assert 0 < d < g and (k * g - d) % g != 0  # strictly nonintegral L!
    u = (g - d) // r
    unit = [u] * r + [d // b] * b
    x = [0]
    for w in (unit * k)[:-b]:
        x.append(x[-1] + w)
    assert len(x) - 1 <= 380 and x[0] == 0 and x[-1] == k * g - d
    assert all(a + c == x[-1] for a, c in zip(x, reversed(x)))
    widths = [c - a for a, c in zip(x, x[1:])]
    a = [list(map(int, row.split())) for row in (folder / "lines.txt").read_text().splitlines()]
    assert a == a[::-1] and len(a) == len(x)
    assert all(row == row[::-1] and len(row) == len(widths) and 0 <= min(row) <= max(row) <= g for row in a)
    cost = sum(2 * ((r * w * l + g - 1) // g) for row in a for w, l in zip(row, widths))
    margin = n * T - cost
    assert margin > 0
    knots = sorted({g // 2, x[-1] // 2} | {p + s for p in x for s in (-g // 2, g // 2) if g // 2 <= p + s <= x[-1] // 2})
    q = len(knots) - 1
    return {
        "n": n,
        "k": k,
        "r": r,
        "d": d,
        "b": b,
        "G": g,
        "side": str(Q(k * g - d, g)),
        "side_Q": Q(k * g - d, g),
        "threshold": T,
        "cost": cost,
        "margin": margin,
        "roots": 7 * q * q,
    }


def main() -> None:
    # 1. Load bounds.csv and prior.csv and verify all 89 area certificates
    area_rows: dict[int, dict] = {}
    for fn, expected in [("bounds.csv", 57), ("prior.csv", 32)]:
        with (PKG / fn).open() as f:
            rows = list(csv.DictReader(f))
        assert len(rows) == expected
        for row in rows:
            n = int(row["n"])
            assert n not in area_rows
            m, side, mass = cleanroom_area_mass(PKG / f"data/{n}.txt")
            assert m == n
            assert side == Q(row["side"]) and row["relation"] == ">"
            assert mass == Q(row["mass"]) and mass < n
            assert side**2 - n == Q(row["empty_area"])
            alw = cleanroom_allowance(PKG / f"allowances/{n}.txt", n, mass)
            area_rows[n] = {
                "n": n,
                "table": fn,
                "side": row["side"],
                "side_Q": side,
                "mass_float": float(mass),
                "v1_debit_ticks": int(row["debit_ticks"]),
                "v1_margin_float": float(Q(row["margin"])),
                "v2_allowance": alw,
            }
    assert len(area_rows) == 89

    # 2. Verify all 7 line certificates
    line_ids = [351, 352, 353, 391, 392, 432, 433]
    line_rows = {n: cleanroom_line(PKG / f"lines/data/{n}") for n in line_ids}

    # 3. Verify all 100 rows of Public-comparison.csv
    with (PKG / "Public-comparison.csv").open() as f:
        pub_rows = list(csv.DictReader(f))
    assert len(pub_rows) == 100

    # Load standing main witness manifest (n = 325..1024)
    manifest = json.loads(MANIFEST.read_text())
    ub_by_n: dict[int, dict] = {int(e["n"]): e for e in manifest["entries"]}

    # Also load universal lower bounds from standing main
    sys.path.insert(0, "/Users/levy/wrk/github/squares/packing/src")
    sys.path.insert(0, "/Users/levy/wrk/github/squares/packing")
    from devtools import assemble_n1024_lower_bounds as n1024_lb
    univ_lbs = n1024_lb.assemble_lower_bounds(n_min=325, n_max=1024)["records"]
    univ_by_n = {int(entry["n"]): entry for entry in univ_lbs}

    # Load #1330 comparison if available
    lbs_1330: dict[int, dict] = {}
    if FRON_1330.exists():
        f1330 = json.loads(FRON_1330.read_text())
        items_1330 = f1330 if isinstance(f1330, list) else f1330.get("comparisons", f1330.get("rows", f1330.get("claims", [])))
        for item in items_1330:
            if isinstance(item, dict) and "n" in item:
                lbs_1330[int(item["n"])] = item

    direct_gains: list[tuple[Q, int, str, str]] = []
    basis_counts: dict[str, int] = {}
    ub_violations = []
    univ_lb_violations = []
    tightest_gap = (1e9, -1, "", 0.0)
    ub_1332_731 = Q("27.523850947699")

    comparison_records = []
    for r in pub_rows:
        n = int(r["n"])
        rel = r["relation"]
        lb = Q(r["lower_bound"])
        prev_rel = r["earlier_public_relation"]
        prev_lb = Q(r["earlier_public_bound"])
        inc = Q(r["increase"])
        basis = r["basis"]
        cert_n = int(r["certificate_n"])
        assert rel == ">"
        assert lb - prev_lb == inc
        basis_counts[basis] = basis_counts.get(basis, 0) + 1

        if basis == "area certificate":
            assert cert_n == n and n in area_rows and area_rows[n]["side_Q"] == lb
            assert inc > 0
            direct_gains.append((inc, n, r["lower_bound"], r["earlier_public_bound"]))
        elif basis == "line certificate":
            assert cert_n == n and n in line_rows and line_rows[n]["side_Q"] == lb
            assert inc > 0 and n == 351
            direct_gains.append((inc, n, r["lower_bound"], r["earlier_public_bound"]))
        elif basis == "line certificate, strict at the same value":
            assert cert_n == n and n in line_rows and line_rows[n]["side_Q"] == lb
            assert inc == 0 and prev_rel == ">=" and n in {352, 353, 391, 392, 432, 433}
            if n in lbs_1330:
                assert Q(lbs_1330[n]["exact_endpoint"]) == lb and lbs_1330[n]["relation"] == ">="
        elif basis == "removal of squares":
            assert cert_n < n and cert_n in area_rows and area_rows[cert_n]["side_Q"] == lb
            assert inc > 0
            assert (n, cert_n) in {(456, 455), (629, 628), (732, 731), (733, 731)}
        else:
            raise AssertionError(f"unexpected basis: {basis}")

        # Compare against standing main UB in manifest_325_1024.json
        ub_entry = ub_by_n[n]
        ub_float = float(ub_entry["side_float"])
        if ub_entry["kind"] == "rational":
            ub_exact = Q(ub_entry["side_exact"])
            ok_ub = lb < ub_exact
            gap_ub = float(ub_exact - lb)
        else:
            ok_ub = float(lb) < ub_float
            gap_ub = ub_float - float(lb)
        if not ok_ub:
            ub_violations.append((n, str(lb), ub_float))
        if gap_ub < tightest_gap[0]:
            tightest_gap = (gap_ub, n, r["lower_bound"], ub_float)

        # Also check n=731 against #1332 UB
        if n == 731:
            assert lb < ub_1332_731

        # Compare against standing main universal LB (verified T-083 and reported T-180)
        univ = univ_by_n[n]
        univ_val = float(univ["verified_lower_bound"]["value"])
        t180_val = float(univ["reported_lower_bound"]["value"]) if univ.get("reported_lower_bound") else univ_val
        if float(lb) <= max(univ_val, t180_val):
            univ_lb_violations.append((n, float(lb), univ_val, t180_val))

        comparison_records.append({
            "n": n,
            "relation": rel,
            "lower_bound": r["lower_bound"],
            "earlier_public_relation": prev_rel,
            "earlier_public_bound": r["earlier_public_bound"],
            "increase": r["increase"],
            "basis": basis,
            "certificate_n": cert_n,
            "main_manifest_ub_float": ub_float,
            "main_manifest_ub_kind": ub_entry["kind"],
            "gap_to_main_ub": gap_ub,
            "main_verified_lb_t083": univ_val,
            "main_reported_lb_t180": t180_val,
            "gain_over_main_t083": float(lb) - univ_val,
            "status_on_main": univ["status"],
        })

    assert not ub_violations, f"UB violations: {ub_violations}"
    assert not univ_lb_violations, f"Univ LB violations: {univ_lb_violations}"
    assert len(direct_gains) == 90

    # Check issue #1344 stats for 90 direct increases
    gains_sorted = sorted(direct_gains, key=lambda x: x[0])
    min_gain = gains_sorted[0]
    max_gain = gains_sorted[-1]
    med_gain = statistics.median([g[0] for g in gains_sorted])
    top10 = sorted(direct_gains, key=lambda x: (-x[0], x[1]))[:10]

    # 4. Verify all 276 rows of intervals.csv
    with (PKG / "intervals.csv").open() as f:
        int_rows = list(csv.DictReader(f))
    assert len(int_rows) == 276
    expected_pairs = [(k, n) for k in range(9, 21) for n in range(k * k + 1, (k + 1) ** 2 - 6)]
    assert [(int(r["k"]), int(r["n"])) for r in int_rows] == expected_pairs
    min_diff_by_k: dict[int, tuple[Q, int, str]] = {}
    for r in int_rows:
        k, n, side = int(r["k"]), int(r["n"]), Q(r["side"])
        ea = side**2 - n
        assert ea == Q(r["empty_area"]) and ea > Q(49, 8)
        if k >= 19:
            assert ea > Q("6.12654081") or (ea == Q("6.12654081") and r["relation"] == ">")
        if k <= 17:
            assert r["source"] == "#1325"
        elif n == (k + 1) ** 2 - 7:
            assert side == k + 1 and r["relation"] == "=" and r["source"] == "#1330 and #1331"
        elif n in line_rows:
            assert r["relation"] == ">" and side == line_rows[n]["side_Q"] and r["source"] == "lines"
        else:
            assert r["relation"] == ">" and side == area_rows[n]["side_Q"] and r["source"] in ("new", "previous")
        cur = min_diff_by_k.get(k)
        if cur is None or ea < cur[0]:
            min_diff_by_k[k] = (ea, n, r["side"])

    # 5. Min v2 allowance residual margins
    min_v2_bounds = min((v["v2_allowance"]["margin_float"], n) for n, v in area_rows.items() if v["table"] == "bounds.csv")
    min_v2_all = min((v["v2_allowance"]["margin_float"], n) for n, v in area_rows.items())

    out = {
        "area_certificates_checked": len(area_rows),
        "line_certificates_checked": len(line_rows),
        "public_comparison_rows": len(pub_rows),
        "basis_counts": basis_counts,
        "raised_count": sum(1 for r in pub_rows if Q(r["increase"]) > 0),
        "strict_upgrade_only_count": sum(1 for r in pub_rows if Q(r["increase"]) == 0),
        "direct_increases_count": len(direct_gains),
        "direct_min_gain": {"n": min_gain[1], "gain": float(min_gain[0]), "new": min_gain[2], "old": min_gain[3]},
        "direct_max_gain": {"n": max_gain[1], "gain": float(max_gain[0]), "new": max_gain[2], "old": max_gain[3]},
        "direct_median_gain": float(med_gain),
        "top10_direct_gains": [
            {"n": n, "new": nw, "old": ol, "gain": float(g), "gain_exact": str(g)}
            for g, n, nw, ol in top10
        ],
        "ub_violations": len(ub_violations),
        "univ_lb_violations": len(univ_lb_violations),
        "tightest_gap_to_main_manifest_ub": {
            "n": tightest_gap[1],
            "lb": tightest_gap[2],
            "ub": tightest_gap[3],
            "gap": tightest_gap[0],
        },
        "n731_interval_with_1332_ub": {
            "lb": "27.145",
            "ub_1332": "27.523850947699",
            "ub_main_manifest": ub_by_n[731]["side_float"],
            "gap_with_1332": float(ub_1332_731 - Q("27.145")),
        },
        "intervals_276_checked": len(int_rows),
        "intervals_min_empty_area_k18_20": {
            str(k): {"n": v[1], "side": v[2], "empty_area_exact": str(v[0]), "empty_area_float": float(v[0])}
            for k, v in sorted(min_diff_by_k.items())
            if k >= 18
        },
        "intervals_global_min_empty_area": min(
            ({"k": k, "n": v[1], "side": v[2], "empty_area_float": float(v[0])} for k, v in min_diff_by_k.items()),
            key=lambda x: x["empty_area_float"],
        ),
        "min_v2_margin_bounds57": {"n": min_v2_bounds[1], "margin": min_v2_bounds[0]},
        "min_v2_margin_all89": {"n": min_v2_all[1], "margin": min_v2_all[0]},
        "line_budgets": [
            {k: v for k, v in line_rows[n].items() if k != "side_Q"}
            for n in line_ids
        ],
        "comparison_records": comparison_records,
    }
    (WORK / "cleanroom_audit_receipt.json").write_text(json.dumps(out, indent=2))
    print("CLEANROOM AUDIT PASS!")
    print("Basis counts:", basis_counts)
    print("Raised:", out["raised_count"], "Strict-only upgrades:", out["strict_upgrade_only_count"])
    print("Direct 90 gains: min=", out["direct_min_gain"], "median=", f"{out['direct_median_gain']:.6f}", "max=", out["direct_max_gain"])
    print("Top 10 direct gains:")
    for t in out["top10_direct_gains"]:
        print(f"  n={t['n']}  >{t['new']} vs {t['old']}  +{t['gain']:.6f}")
    print("UB violations vs manifest_325_1024:", out["ub_violations"], "Tightest gap:", out["tightest_gap_to_main_manifest_ub"])
    print("Univ LB violations vs standing main:", out["univ_lb_violations"])
    print("Intervals k=18..20 mins:", out["intervals_min_empty_area_k18_20"])
    print("Line budgets:")
    for lb_item in out["line_budgets"]:
        print(" ", lb_item)


if __name__ == "__main__":
    main()
