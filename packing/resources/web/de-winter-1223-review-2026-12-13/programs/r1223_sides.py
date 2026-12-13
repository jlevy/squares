"""Lane r1223: the archive's printed sides against this lane's enclosures, exactly.

    python -I r1223_sides.py RESULTS.csv RECEIPTS_DIR [--house HOUSE.json]

For each count with a certified root receipt (`receipts/root/nN.json`, the Krawczyk box
of the side as rationals `side_lo`, `side_hi`), decides in `Fraction` whether the
24-place figure of `results.csv` is the ceiling of the side at 24 places (the side lies
in `(c - 10^-24, c]`). With `--house`, a JSON map from count to the house's exact side
(`p/q` or decimal), it also decides whether the side is strictly below the house and
prints the difference bounds. Reads the CSV as data; runs nothing of the archive.
"""

from __future__ import annotations

import argparse
import csv
import json
from fractions import Fraction
from pathlib import Path


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("results")
    ap.add_argument("receipts")
    ap.add_argument("--house")
    a = ap.parse_args()
    house = {}
    if a.house:
        raw = json.loads(Path(a.house).read_text())
        raw = raw.get("sides", raw)
        for k, v in raw.items():
            if isinstance(v, dict):
                v = v.get("exact") or v.get("side")
            try:
                house[int(k)] = Fraction(str(v))
            except (TypeError, ValueError):
                continue
    q = Fraction(1, 10**24)
    out = []
    with open(a.results, newline="") as fh:
        for row in csv.DictReader(fh):
            n = int(row["n"])
            ceil24 = Fraction(row["side_ceiling_24"])
            rp = Path(a.receipts) / "root" / f"n{n}.json"
            rec: dict = {"n": n, "printed": row["side_ceiling_24"]}
            if not rp.exists():
                rec["verdict"] = "no root receipt"
                out.append(rec)
                continue
            r = json.loads(rp.read_text())
            if not r.get("krawczyk_ok"):
                rec["verdict"] = "root not certified"
                out.append(rec)
                continue
            lo, hi = Fraction(r["side_lo"]), Fraction(r["side_hi"])
            rec["box_width"] = float(hi - lo)
            rec["is_ceiling_24"] = (ceil24 - q < lo) and (hi <= ceil24)
            if n in house:
                h = house[n]
                rec["below_house"] = hi < h
                rec["above_house"] = lo > h
                rec["house_minus_side_lo"] = float(h - hi)
                rec["house_minus_side_hi"] = float(h - lo)
            out.append(rec)
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
