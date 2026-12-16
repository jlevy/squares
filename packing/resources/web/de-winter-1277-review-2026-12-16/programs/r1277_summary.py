#!/usr/bin/env python3
"""Custody and the cross-checks read off the receipts (written after the checker freeze).

Decides nothing about a packing. It reads ``out/decisions.json``, the contraction
receipts and, as data, the extracted source folder, and writes ``out/custody.json`` and
``out/summary.json``:

- whether route 1's exact side, least pair gap and least wall clearance equal route 2's,
  compared as fractions (the frozen driver compared route 1's exact side with a
  truncated decimal and so recorded ``routes_agree_on_side: false`` on all six);
- whether the source's own first-contact side of each standing house, read from its
  ``records.csv``, equals the contracted side ``devtools.contraction_margin`` computed;
- the digests of the files this review read, and the folder's own ``SHA256SUMS`` checked
  against the extracted bytes.

    python3 -I -B r1277_summary.py --out OUT --source EXTRACTED/under325_dec16 \\
        --commit SHA N=CONTRACTION.json ...
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
from fractions import Fraction
from pathlib import Path

READ = [
    "README.md",
    "REVIEW.md",
    "SHA256SUMS",
    "verify.py",
    "cornercheck.py",
    "to_witness.py",
    "records.csv",
    "credits/SOURCES.md",
    "credits/public-inputs.csv",
    "methods/304/README.md",
    "methods/306/Method.md",
    "priorcheck/README.md",
    "witnesses/witness.schema.yaml",
]


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("contractions", nargs="+", help="N=PATH of a contraction receipt")
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--commit", required=True)
    parser.add_argument("--houses", type=Path, required=True, help="packing/witnesses/known-best")
    args = parser.parse_args()
    decisions = {row["n"]: row for row in json.loads((args.out / "decisions.json").read_text(encoding="utf-8"))}
    with (args.source / "records.csv").open(encoding="utf-8") as stream:
        records = {int(row["n"]): row for row in csv.DictReader(stream)}
    listed = ok = 0
    for line in (args.source / "SHA256SUMS").read_text(encoding="utf-8").splitlines():
        digest, _, name = line.partition("  ")
        listed += 1
        target = (args.source / name).resolve()
        if target.is_relative_to(args.source.resolve()) and target.is_file() and sha(target) == digest:
            ok += 1
    files = sum(1 for p in args.source.rglob("*") if p.is_file())
    custody = {
        "repository": "https://github.com/JoostdeWinter/square-packing",
        "commit": args.commit,
        "folder": "under325_dec16",
        "files_in_folder": files,
        "sha256sums_listed": listed,
        "sha256sums_matching": ok,
        "witnesses": {str(n): {"file": f"witnesses/{row['file']}", "bytes": row["bytes"], "sha256": row["sha256"]} for n, row in sorted(decisions.items())},
        "certificates": {str(n): {"file": f"certificates/{n}.cert", "bytes": (args.source / "certificates" / f"{n}.cert").stat().st_size, "sha256": sha(args.source / "certificates" / f"{n}.cert")} for n in sorted(decisions)},
        "priorcheck_equals_house_witness": {str(n): sha(args.source / "priorcheck" / f"n{n}.yaml") == sha(args.houses / f"n-{n}.yaml") for n in sorted(decisions)},
        "read_as_data": {name: {"bytes": (args.source / name).stat().st_size, "sha256": sha(args.source / name)} for name in READ},
    }
    (args.out / "custody.json").write_text(json.dumps(custody, indent=2) + "\n", encoding="utf-8")
    rows = []
    for spec in args.contractions:
        label, _, name = spec.partition("=")
        n = int(label)
        receipt = json.loads(Path(name).read_text(encoding="utf-8"))
        decision = decisions[n]
        r1, r2 = decision["route1_sqpack_gmp"], decision["route2_r1277_exact"]
        side = Fraction(decision["bound"]["side_exact"])
        house = Fraction(receipt["side"])
        contracted = Fraction(receipt["contracted_side"])
        record = records[n]
        header = (args.source / "certificates" / f"{n}.cert").read_text(encoding="utf-8").split("\n", 1)[0].split()
        rows.append(
            {
                "n": n,
                "routes_agree_side": Fraction(r1["side"]) == side == Fraction(r2["side_exact"]),
                "routes_agree_least_pair_gap": Fraction(r1["minimum_best_pair_gap"]) == Fraction(r2["least_pair_gap_exact"]),
                "routes_agree_wall_clearance": Fraction(r1["minimum_containment_clearance"]) == Fraction(r2["least_wall_clearance_exact"]),
                "routes_agree_pair_count": r1["pairs_tested"] == r2["pairs_total"],
                "cert_header_states_same_n_and_side": int(header[0]) == n and Fraction(header[1]) == side,
                "house_contracted_side_exact": receipt["contracted_side"] if len(receipt["contracted_side"]) < 200 else f"{len(receipt['contracted_side'])} characters, in the contraction receipt",
                "house_margin": receipt["margin_float"],
                "house_routes_accept": receipt.get("routes_accept"),
                "source_first_contact_equals_contracted_side": Fraction(record["prior_first_contact_fraction"]) == contracted,
                "source_previous_fraction_equals_house_side": Fraction(record["previous_fraction"]) == house,
                "source_new_fraction_equals_side": Fraction(record["new_fraction"]) == side,
                "side_below_contracted_house": side < contracted,
                "gain_over_contracted_house": f"{float(contracted - side):.9e}",
                "gain_over_house": receipt["against"]["gain_float"],
                "gain_over_margin": receipt["against"]["gain_over_margin"],
                "within_margin": receipt["against"]["within_margin"],
            }
        )
    (args.out / "summary.json").write_text(json.dumps(rows, indent=2) + "\n", encoding="utf-8")
    for row in rows:
        print(row["n"], {k: v for k, v in row.items() if isinstance(v, bool) or k in ("gain_over_house", "house_margin")})
    print("SHA256SUMS", ok, "of", listed, "match;", files, "files in the folder")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
