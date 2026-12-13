"""Lane r1224: rebuild the final densities at 161 and 188 from the K5 lifted fields, exactly.

PROOF.md (section 2, "Gap calculation") and README.md ("The new transformations") of
issue 1224's package describe the final field at 161 and 188 as the lifted field of the
T-380 review's K5 decision, with every row mass scaled by one factor to make the total
n - 10^-9, split at 3.95 and 4.25 from each end of each axis with a gap of 0.0003 opened
at every cut (pieces translated, not stretched), and then split at the centre of each
axis with one more gap: 0.00025 at 161 and 0.00020 at 188. This program builds that
field from the lifted field alone and compares it with the package's final field, row by
row and as merged eight-fold measures.

Written by lane r1224 from the prose; standard library only; run with python3 -I.
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from collections import Counter
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import r1224_field as rf  # noqa: E402

Row = tuple[Fraction, Fraction, Fraction, Fraction, Fraction]


def split_axis(lo: Fraction, hi: Fraction, cuts: list[Fraction], gap: Fraction) -> list[tuple[Fraction, Fraction, Fraction, Fraction]]:
    """Pieces [p, q] of [lo, hi] between the cuts, each with its translated ends."""
    points = [lo] + [c for c in cuts if lo < c < hi] + [hi]
    out = []
    for p, q in zip(points, points[1:], strict=False):
        shift = gap * sum(1 for c in cuts if c <= p)
        out.append((p, q, p + shift, q + shift))
    return out


def transform(rows: list[Row], cuts: list[Fraction], gap: Fraction) -> list[Row]:
    out: list[Row] = []
    for x0, y0, x1, y1, m in rows:
        area = (x1 - x0) * (y1 - y0)
        for px, qx, nx0, nx1 in split_axis(x0, x1, cuts, gap):
            for py, qy, ny0, ny1 in split_axis(y0, y1, cuts, gap):
                out.append((nx0, ny0, nx1, ny1, m * (qx - px) * (qy - py) / area))
    return out


def rebuild(lifted: rf.Field, central_gap: Fraction, gap: Fraction = Fraction(3, 10000),
            distances: tuple[Fraction, ...] = (Fraction(79, 20), Fraction(17, 4))) -> tuple[Fraction, list[Row], dict[str, str]]:
    t1 = lifted.side
    m1 = sum((r[4] for r in lifted.rows), Fraction(0))
    target = lifted.n - Fraction(1, 10**9)
    kappa = target / m1
    rows = [(x0, y0, x1, y1, m * kappa) for x0, y0, x1, y1, m in lifted.rows]
    cuts = sorted([d for d in distances] + [t1 - d for d in distances])
    rows = transform(rows, cuts, gap)
    t2 = t1 + gap * len(cuts)
    rows = transform(rows, [t2 / 2], central_gap)
    t3 = t2 + central_gap
    info = {"T1": str(t1), "m1": str(m1), "kappa": str(kappa), "kappa_float": repr(float(kappa)), "cuts": [str(c) for c in cuts],
            "T2": str(t2), "T3": str(t3)}
    return t3, rows, info


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("lifted")
    ap.add_argument("final")
    ap.add_argument("--central-gap", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    t0 = time.process_time()
    lifted = rf.read_field(a.lifted)
    final = rf.read_field(a.final)
    side, rows, info = rebuild(lifted, Fraction(a.central_gap))
    mine = Counter(rows)
    theirs = Counter(final.rows)
    same_rows = mine == theirs
    same_order = list(rows) == list(final.rows)
    doc: dict[str, object] = {
        "program": "r1224_rebuild.py",
        "lifted": {"name": Path(a.lifted).name, "raw_sha256": lifted.raw_sha256, "rows": len(lifted.rows), "n": lifted.n},
        "final": {"name": Path(a.final).name, "sha256": final.sha256, "raw_sha256": final.raw_sha256, "rows": len(final.rows)},
        "construction": info,
        "rebuilt_rows": len(rows),
        "side_equal": side == final.side,
        "final_side": str(final.side),
        "rebuilt_total": str(sum((r[4] for r in rows), Fraction(0))),
        "final_declared_total": str(final.total),
        "same_rows_as_multiset": same_rows,
        "same_rows_in_order": same_order,
    }
    if not same_rows:
        doc["rows_only_rebuilt"] = sum((mine - theirs).values())
        doc["rows_only_final"] = sum((theirs - mine).values())
        mine_m = rf.expand(rf.Field(final.n, side, final.total, tuple(rows), "", ""))
        theirs_m = rf.expand(final)
        doc["same_measure_merged"] = mine_m == theirs_m
    doc["identical"] = bool(doc["side_equal"] and (same_rows or doc.get("same_measure_merged")))
    doc["cpu"] = round(time.process_time() - t0, 1)
    Path(a.out).write_text(json.dumps(doc, indent=1) + "\n", encoding="utf-8")
    print(f"REBUILD {Path(a.final).name} side_equal={doc['side_equal']} same_rows={same_rows} in_order={same_order} "
          f"identical={doc['identical']} kappa={info['kappa_float']} cpu={doc['cpu']}")
    return 0 if doc["identical"] else 1


if __name__ == "__main__":
    sys.exit(main())
