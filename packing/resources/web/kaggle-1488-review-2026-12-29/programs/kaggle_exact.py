"""Triage measurement (lane AP, 29 Dec 2026): read public Kaggle rows through the
maintained kaggle-csv adapter and decide them on both maintained exact routes.

usage: kaggle_exact.py CSV FORMAT N [CONTROL...]   (FORMAT: goodpjw | miranda)
Prints one JSON line per job.
"""
import io, json, sys, time, hashlib
from pathlib import Path
# The packing root: the nearest directory above this file that holds devtools/.
sys.path.insert(0, str(next(p for p in Path(__file__).resolve().parents
                            if (p / "devtools").is_dir())))
from fractions import Fraction
from devtools import upper_bound_reports as ubr
from devtools import evand_arrangement_reports as kernel
from devtools import evand_exact_certificates as legacy

path, fmt, n = sys.argv[1], sys.argv[2], int(sys.argv[3])
controls = sys.argv[4:] or ["positive"]
out = io.StringIO()
out.write("id,n,square_id,x,y,angle\n")
k = 0
with open(path, encoding="utf-8") as fh:
    header = fh.readline().strip()
    for line in fh:
        if fmt == "goodpjw":
            parts = line.rstrip("\n").split(",")
            if parts[1] == str(n):
                out.write(line if line.endswith("\n") else line + "\n"); k += 1
        else:
            parts = line.rstrip("\n").split(",")
            if parts[0] == str(n):
                out.write(f"{k}," + ",".join(parts) + "\n"); k += 1
raw = out.getvalue().encode()
cert = ubr.kaggle_csv(raw, n, {})
side = cert.side
print(json.dumps({"n": n, "rows": k, "rows_sha256": hashlib.sha256(raw).hexdigest(),
                  "side_ceil12": str(-((-side * 10**12) // 1) / Fraction(10**12)) if False else None,
                  "side_float": float(side), "side_ceil12_str": None}), flush=True)
c12 = -((-side.numerator * 10**12) // side.denominator)
print(json.dumps({"n": n, "side_ceil12": f"{c12 // 10**12}.{c12 % 10**12:012d}"}), flush=True)
for control in controls:
    t = time.time()
    r = kernel.run_case(cert, control, witness_prefix="W-lane-ap-kaggle-n",
                        claim_limitations="Triage measurement of a public Kaggle packing read through the kaggle-csv adapter.",
                        rational_backend="gmp")
    ev, ind = r["exact_verify"], r["independent"]
    print(json.dumps({"n": n, "control": control,
                      "exact_verify_passed": ev.get("verification_passed"),
                      "independent_passed": ind.get("verification_passed"), "ind_min_pair_gap": str(ind.get("minimum_best_pair_gap"))[:40], "failures": [len(ev.get("failures") or []), len(ind.get("failures") or [])],
                      "pairs": ev.get("pairs_tested"),
                      "min_wall": ev.get("minimum_containment_clearance", "")[:40] if isinstance(ev.get("minimum_containment_clearance"), str) else ev.get("minimum_containment_clearance"),
                      "min_pair_gap": str(ev.get("minimum_best_pair_gap"))[:40],
                      "cpu": r["cpu_seconds"], "wall": round(time.time() - t, 1),
                      "ev_keys": sorted(ev.keys())[:30], "ind_keys": sorted(ind.keys())[:30]}), flush=True)
