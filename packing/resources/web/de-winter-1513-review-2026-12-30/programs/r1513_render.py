"""Markdown tables of the review of issue 1513, from this packet's receipts.

Usage: r1513_render.py TABLES_JSON REGISTER_JSON RANGES_1434_CSV > tables.md
"""

from __future__ import annotations

import csv
import json
import re
import sys
from pathlib import Path


def short(source: str) -> str:
    """The register entry behind a bound, as the review names it."""
    ids = sorted(set(re.findall(r"T-\d{3}", source)))
    if "less" in source:
        steps = re.search(r"less (\d+)", source)
        at = re.search(r"at n = (\d+)", source)
        return f"`{ids[0]}` at {at[1] if at else '?'}, {steps[1] if steps else '?'} border steps"
    if ids:
        return ", ".join(f"`{i}`" for i in ids)
    if "n-0" in source:
        return "case record"
    return source


def main() -> int:
    tables = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    register = json.loads(Path(sys.argv[2]).read_text(encoding="utf-8"))
    with Path(sys.argv[3]).open(newline="", encoding="ascii") as stream:
        ranges = [(int(r["first"]), int(r["last"])) for r in csv.DictReader(stream)]
    out = []
    out.append("| $n$ | New bound | Table | Periods | $n - M$ | Best registered | Entry, rung | Gain | Best at `V3` | Gain | In #1290's file | In #1434 |")
    out.append("| ---: | --- | --- | ---: | ---: | ---: | --- | ---: | ---: | ---: | ---: | --- |")
    slack = {r["n"]: r["n_minus_mass"] for r in tables["improvements"]["rows"]}
    for b in register["bounds"]:
        n = b["n"]
        rel = "$>$" if b["relation"] == ">" else "$\\ge$"
        rung = re.search(r"(V\d)/(C\d)", b["registered_rungs"])
        entry = short(b["registered_from"])
        if rung:
            entry += f", `{rung[1]}`/`{rung[2]}`"
        inside = any(lo <= n <= hi for lo, hi in ranges)
        out.append(
            f"| {n} | {rel} {b['side']} | `{b['table'].split('/')[1].removesuffix('.txt')}` | {b['periods']} | "
            f"{float(slack[n]):.2e} | {float(b['registered_best']):.10g} | {entry} | {float(b['gain_over_registered']):.4f} | "
            f"{float(b['verified_best']):.6f} | {float(b['gain_over_verified']):.4f} | "
            f"{b['issue_1290_unregistered'] or 'none'} | {'yes' if inside else 'no'} |"
        )
    out.append("")
    out.append(f"In the ranges of #1434: {sum(1 for b in register['bounds'] if any(lo <= b['n'] <= hi for lo, hi in ranges))} of {len(register['bounds'])}.")
    out.append("")
    out.append("| $k$ | $k^2 + 1$ | Table of the folder | Its origin | Side $B$ | $B^2 - k^2 - 13/2$ | Best at `V3` on `main` | Settles at `V3` | Best registered | Settles as registered |")
    out.append("| ---: | ---: | --- | --- | ---: | ---: | ---: | --- | ---: | --- |")
    rows = {r["k"]: r for r in tables["theorem_1"]["rows"]}
    for r in register["claim_A"]:
        t = rows.get(r["k"])
        out.append(
            f"| {r['k']} | {r['n']} | {'`' + t['table'].split('/')[1].removesuffix('.txt') + '`' if t else 'none'} | "
            f"{('this issue' if t['new'] else '#1501') if t else 'not needed'} | {t['side'] if t else ''} | "
            f"{t['side_squared_minus_k2_minus_13_2'] if t else ''} | {float(r['verified_best']):.6f} | "
            f"{'yes' if r['verified_settles'] else 'no'} | {float(r['registered_best']):.6f} ({short(r['registered_from'])}) | "
            f"{'yes' if r['registered_settles'] else 'no'} |"
        )
    out.append("")
    out.append("| $k$ | Nonsquare counts | Settled at `V3` | New tables | Tables of #1501 | Tables of #1461 | #1494 | Open as registered |")
    out.append("| ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |")
    for k, b in register["claim_B_per_k"].items():
        opened = b["open_under_verified_by_family_kind"]
        new = sum(len(v) for key, v in opened.items() if "(new)" in key)
        out.append(
            f"| {k} | {b['nonsquares']} | {b['verified_settles']} | {new} | {len(opened.get('area', []))} | "
            f"{len(opened.get('historical', []))} | {len(opened.get('#1494', []))} | "
            f"{', '.join(map(str, b['registered_open'])) or 'none'} |"
        )
    sys.stdout.write("\n".join(out) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
