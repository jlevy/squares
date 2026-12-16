"""Print what this repository's case files hold around n = k^2 - 6, and refuse a contradiction.

Clean-room program of the stage 4 review of issue 1306, written before the source was
cloned. It reads the YAML front matter of ``n-NNN.md`` files in a directory of case
records and nothing else.

For every ``k`` of the range and every count ``n`` from ``k^2 - 6`` to ``k^2`` it prints
the case's status and its reported and verified bounds. The claim under review is
``s(k^2 - 6) = k``. Since ``s`` is non-decreasing, a case in that window holding an upper
bound below ``k`` would contradict it, so the program exits 1 naming the count. A lower
bound above ``k`` in the window would contradict the grid and is refused as well.

Usage::

    python3 r1306_register.py CASE_DIR [--kmin 11] [--kmax 18] [--json OUT]
"""

from __future__ import annotations

import argparse
import json
import sys
from fractions import Fraction
from pathlib import Path

import yaml


def front_matter(path: Path) -> dict:
    text = path.read_text(encoding="utf-8")
    if not text.startswith("---"):
        raise ValueError(f"{path}: no front matter")
    end = text.index("\n---", 3)
    return yaml.safe_load(text[3:end])


def bound(case: dict, key: str) -> str | None:
    b = case.get(key)
    if not isinstance(b, dict):
        return None
    v = b.get("exact_form") if b.get("exact_form") is not None else b.get("value")
    return None if v is None else str(v)


def as_fraction(text: str | None) -> Fraction | None:
    if text is None:
        return None
    try:
        return Fraction(text)
    except ValueError, ZeroDivisionError:
        return None


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("case_dir", type=Path)
    ap.add_argument("--kmin", type=int, default=11)
    ap.add_argument("--kmax", type=int, default=18)
    ap.add_argument("--json", type=Path)
    a = ap.parse_args()

    rows: list[dict] = []
    refusals: list[str] = []
    for k in range(a.kmin, a.kmax + 1):
        for n in range(k * k - 6, k * k + 1):
            path = a.case_dir / f"n-{n:03d}.md"
            if not path.exists():
                rows.append({"k": k, "n": n, "missing": True})
                continue
            case = front_matter(path)["packing"]
            row = {
                "k": k,
                "n": n,
                "deficit": k * k - n,
                "status": case.get("status"),
                "reported_status": case.get("reported_status"),
                "reported_upper": bound(case, "reported_upper_bound"),
                "verified_upper": bound(case, "verified_upper_bound"),
                "reported_lower": bound(case, "reported_lower_bound"),
                "verified_lower": bound(case, "verified_lower_bound"),
                "exact_value": bound(case, "exact_value"),
            }
            rows.append(row)
            for key in ("reported_upper", "verified_upper"):
                f = as_fraction(row[key])
                if row[key] is not None and f is None:
                    row.setdefault("unparsed", []).append(key)
                if f is not None and f < k:
                    refusals.append(f"n={n}: {key} {row[key]} is below k={k}")
            for key in ("reported_lower", "verified_lower"):
                f = as_fraction(row[key])
                if row[key] is not None and f is None:
                    row.setdefault("unparsed", []).append(key)
                if f is not None and f > k:
                    refusals.append(f"n={n}: {key} {row[key]} is above k={k}")
    out = {"kmin": a.kmin, "kmax": a.kmax, "rows": rows, "refusals": refusals,
           "verdict": "REFUSED" if refusals else "ACCEPTED"}
    if a.json:
        a.json.write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
    for r in rows:
        print(json.dumps(r, sort_keys=True))
    for r in refusals:
        print("REFUSED:", r)
    print(out["verdict"])
    return 1 if refusals else 0


if __name__ == "__main__":
    sys.exit(main())
