#!/usr/bin/env python3
"""Custody and figures for issues 1359 to 1372. Decides nothing about validity.

Written by lane-rub before any program of either source was opened.

  custody.json     byte length and SHA-256 of every extracted file of both sources; each
                   SHA256SUMS file's listed digests against the files beside it
  neighbours.json  for each subject count, whether the new side at n is below the
                   standing side at n - 1 or above the one at n + 1 (manifest sides),
                   and the manifest's holder and source for the count

    python3 -I rub_bookkeeping.py SUBJECTS SRC_DW SRC_CU STANDING_DIR OUT_DIR
"""

from __future__ import annotations

import hashlib
import json
import sys
from fractions import Fraction
from pathlib import Path
from typing import Any


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def custody(root: Path) -> dict[str, Any]:
    files = {
        str(p.relative_to(root)): {"bytes": p.stat().st_size, "sha256": sha(p)}
        for p in sorted(root.rglob("*"))
        if p.is_file()
    }
    sums: dict[str, Any] = {}
    for listing in sorted(root.rglob("SHA256SUMS")):
        listed = matched = 0
        bad: list[str] = []
        for line in listing.read_text(encoding="utf-8").splitlines():
            parts = line.split(None, 1)
            if len(parts) != 2:
                continue
            listed += 1
            target = listing.parent / parts[1].strip().lstrip("*")
            if target.is_file() and sha(target) == parts[0]:
                matched += 1
            else:
                bad.append(parts[1])
        sums[str(listing.relative_to(root))] = {
            "listed": listed,
            "matched": matched,
            "bad": bad,
        }
    return {"file_count": len(files), "files": files, "sha256sums": sums}


def main() -> int:
    subjects_path, dw, cu, standing, out = (Path(a) for a in sys.argv[1:6])
    spec = json.loads(subjects_path.read_text(encoding="utf-8"))
    out.mkdir(parents=True, exist_ok=True)
    payload = {"sources": spec["sources"], "dw": custody(dw), "cu": custody(cu)}
    (out / "custody.json").write_text(json.dumps(payload, indent=1) + "\n", encoding="utf-8")

    manifest = json.loads((standing / "manifest.json").read_text(encoding="utf-8"))
    by_n = {e["n"]: e for e in manifest["entries"]}

    def side_of(n: int) -> Fraction | None:
        entry = by_n.get(n)
        if entry is None:
            return None
        if entry.get("kind") == "rational" and entry.get("side_exact"):
            return Fraction(entry["side_exact"])
        return Fraction(entry["side_float"])

    rows: dict[str, Any] = {}
    new_sides = {s["n"]: Fraction(s["claimed12"]) for s in spec["subjects"]}
    for subject in spec["subjects"]:
        n = subject["n"]
        entry = by_n.get(n)
        below, above = side_of(n - 1), side_of(n + 1)
        new = new_sides[n]
        rows[str(n)] = {
            "issue": subject["issue"],
            "claimed12": subject["claimed12"],
            "manifest_author": None if entry is None else entry.get("author"),
            "manifest_source_name": None if entry is None else entry.get("source_name"),
            "manifest_source_date": None if entry is None else entry.get("source_date"),
            "manifest_source_tier": None if entry is None else entry.get("source_tier"),
            "manifest_evand_credit": None if entry is None else entry.get("evand_credit"),
            "manifest_side_float": None if entry is None else entry.get("side_float"),
            "manifest_sha256": None if entry is None else entry.get("sha256"),
            "standing_at_n_minus_1_above_new": None if below is None else below > new,
            "standing_at_n_plus_1_below_new": None if above is None else above < new,
            "new_at_n_minus_1_in_these_issues": None
            if n - 1 not in new_sides
            else str(new_sides[n - 1]),
            "new_at_n_plus_1_in_these_issues": None
            if n + 1 not in new_sides
            else str(new_sides[n + 1]),
        }
    (out / "neighbours.json").write_text(json.dumps(rows, indent=1) + "\n", encoding="utf-8")
    sys.stdout.write(
        f"custody {payload['dw']['file_count']} + {payload['cu']['file_count']} files\n"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
