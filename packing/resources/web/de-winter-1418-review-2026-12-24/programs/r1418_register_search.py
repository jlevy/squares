#!/usr/bin/env python3
"""Every side stated at one of the seventeen counts in the two registers on main.

Written by lane-r1418 after the frozen programs had run; bookkeeping for the plan's
"Other reports at the same count". It scans `packing/campaign/result-requests.yaml`
and `packing/frontier/results.yaml` for text of the form `s(n) <= value` or
`s(n) ≤ value` at each count and compares each stated value with the new exact side
from this lane's Route 2 receipt and with the standing side. An entry that names a
count in a list without a side (the pointer issues 1279 and 1362) is not found by it.
It decides nothing.

    python3 -I r1418_register_search.py SUBJECTS OUT_DIR REQUESTS RESULTS OUT.json
"""

from __future__ import annotations

import json
import re
import sys
from fractions import Fraction
from pathlib import Path
from typing import Any

import yaml


def main() -> int:
    subjects_path, out_dir, requests_path, results_path, target = (
        Path(a) for a in sys.argv[1:6]
    )
    spec = json.loads(subjects_path.read_text(encoding="utf-8"))
    counts = [s["n"] for s in spec["subjects"]]
    new = {
        n: Fraction(
            json.loads((out_dir / f"route2-cleanroom-n{n:04d}.json").read_text())["pin"]["side"]
        )
        for n in counts
    }
    standing = {
        n: Fraction(
            json.loads((out_dir / f"standing-comparison-n{n:04d}.json").read_text())["side"]
        )
        for n in counts
    }
    requests = yaml.safe_load(requests_path.read_text(encoding="utf-8"))["issues"]
    results = yaml.safe_load(results_path.read_text(encoding="utf-8"))["results"]
    sources = [(f"issue {e['number']}", e.get("opened"), e) for e in requests]
    sources += [(e["id"], e.get("registered"), e) for e in results]
    rows: dict[str, list[dict[str, Any]]] = {str(n): [] for n in counts}
    for label, date, entry in sources:
        if label == "issue 1418":
            continue
        text = json.dumps(entry, ensure_ascii=False)
        for n in counts:
            values = sorted(
                set(re.findall(rf"s\({n}\)\s*(?:<=|≤)\s*([0-9]+(?:\.[0-9]+|/[0-9]+))", text))
            )
            for value in values:
                side = Fraction(value)
                rows[str(n)].append(
                    {
                        "where": label,
                        "date": str(date),
                        "stated": value if len(value) < 40 else f"{float(side):.15f}",
                        "stated_less_new_side": f"{float(side - new[n]):.6e}",
                        "stated_less_standing_side": f"{float(side - standing[n]):.6e}",
                        "new_side_is_lower": new[n] < side,
                    }
                )
    payload = {
        "program": "r1418_register_search.py",
        "stated_sides": rows,
        "all_stated_sides_above_new": all(
            r["new_side_is_lower"] for v in rows.values() for r in v
        ),
    }
    target.write_text(
        json.dumps(payload, indent=1, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    for n, found in rows.items():
        least = min(found, key=lambda r: float(r["stated_less_new_side"]), default=None)
        sys.stdout.write(
            f"{n}: {len(found)} stated sides; least above new by "
            f"{least['stated_less_new_side'] if least else '-'} "
            f"({least['where'] if least else '-'})\n"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
