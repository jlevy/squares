"""Lane r1223: tabulate the receipts per count (decides nothing; reads receipts only).

    python -I r1223_tally.py RECEIPTS_DIR [--markdown]

For each count it reports the root (Krawczyk), the geometry (packing), and the first-order
checker's verdict, taking the last run that certified when there are several (the tag
after the count in the file name: `n211-d6.json` is the run at section offsets 1/10^6).
"""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path


def load(p: Path) -> dict | None:
    try:
        return json.loads(p.read_text())
    except (OSError, ValueError):
        return None


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("receipts")
    ap.add_argument("--markdown", action="store_true")
    a = ap.parse_args()
    R = Path(a.receipts)
    counts = sorted({int(m.group(1)) for f in (R / "root").glob("n*.json") if (m := re.match(r"n(\d+)", f.stem))})
    rows = []
    for n in counts:
        root = {}
        for f in sorted((R / "root").glob(f"n{n}*.json")):
            d = load(f)
            if d is not None:
                root[f.stem] = d
        geo = {}
        for f in sorted((R / "geometry").glob(f"n{n}*.json")):
            d = load(f)
            if d is not None:
                geo[f.stem] = d
        foc = {}
        for f in sorted((R / "foc").glob(f"n{n}*.json")):
            d = load(f)
            if d is not None and d.get("control") in (None, "None"):
                foc[f.stem] = d
        r_ok = [k for k, d in root.items() if d.get("krawczyk_ok")]
        g_ok = [k for k, d in geo.items() if d.get("verdict") == "packing"]
        f_ok = [k for k, d in foc.items() if d.get("certified")]
        side = None
        for d in root.values():
            if d.get("krawczyk_ok"):
                side = d.get("side_float")
        best = foc[f_ok[-1]] if f_ok else (foc[sorted(foc)[-1]] if foc else None)
        rows.append({
            "n": n,
            "root": "ok " + ",".join(r_ok) if r_ok else "refused",
            "side": side,
            "geometry": "packing " + ",".join(g_ok) if g_ok else ("refused" if geo else "not run"),
            "first_order": ("certified " + f_ok[-1]) if f_ok else ("refused" if foc else "not run"),
            "support": best.get("support") if best else None,
            "stressed": best.get("stressed_coordinates") if best else None,
            "min_weight": best.get("min_basic_weight") if best else None,
            "offset_den": best.get("offset_den") if best else None,
            "refusals": (best.get("refusals") or [])[:2] if best and not f_ok else [],
        })
    if a.markdown:
        print("| Count | Side (binary64) | Root | Geometry | First order | Support | Stressed | Least weight | Offsets |")
        print("| ---: | ---: | --- | --- | --- | ---: | ---: | ---: | ---: |")
        for r in rows:
            mw = f"{r['min_weight']:.3g}" if isinstance(r["min_weight"], float) and r["first_order"].startswith("certified") else ""
            od = f"1/{r['offset_den']}" if r["offset_den"] and r["first_order"].startswith("certified") else ""
            sup = r["support"] if r["first_order"].startswith("certified") else ""
            st = r["stressed"] if r["first_order"].startswith("certified") else ""
            side = f"{r['side']:.12f}" if r["side"] else ""
            print(f"| {r['n']} | {side} | {r['root'].split()[0]} | {r['geometry'].split()[0]} | {r['first_order'].split()[0]} | {sup} | {st} | {mw} | {od} |")
    else:
        print(json.dumps(rows, indent=1))


if __name__ == "__main__":
    main()
