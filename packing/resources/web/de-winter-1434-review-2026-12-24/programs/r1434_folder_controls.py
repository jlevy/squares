"""Negative controls on the folder's own verifier, for the review of issue 1434.

Written on 30 December 2026, after `verify.py`, `micro/blocks.py`, `micro/fullgrid.py`,
`ref/gridverify.py`, `ref/replay.py`, `full_batch.py`, `large/cert.py` and
`smallhigh/extra_grid.py` of `lower_bounds_dec16` had been read. It prepares one damaged
copy of the folder per control and prints the command to run in it; it runs nothing of
the folder itself except, for the periodic control, the folder's `cert.Witness`, which
recomputes the three mass coefficients the certificate's JSON record must carry.

A control changes one thing in the mathematics and then brings every stored digest and
stored mass into agreement with the damaged file, so that what refuses is the covering
check or the comparison of the claim with what the certificate gives, and not a digest.

Controls (COPY is a fresh copy of the folder, made by the caller):
  grid COPY NAME MUTANT      replace micro/grids/NAME.txt by MUTANT and set the digest in
                             micro/receipts/NAME.json;
  field COPY NAME INDEX      halve the density at folded index INDEX of
                             large/fields/NAME.txt and rewrite NAME.json's digest and its
                             mass0, c1, c2 and trim from the folder's own Witness;
  table COPY COUNT DELTA     raise the side of best.csv's row COUNT by DELTA and its gain
                             by the same amount.

Usage: python -E -s -B r1434_folder_controls.py MODE COPY ARGUMENTS...
"""

from __future__ import annotations

import csv
import hashlib
import io
import json
import sys
from fractions import Fraction
from pathlib import Path


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def dec(x: Fraction) -> str:
    """An exact terminating decimal, as best.csv writes its sides and gains."""
    places = 0
    while x.denominator != 1:
        x *= 10
        places += 1
        if places > 60:
            raise SystemExit("not a terminating decimal")
    num = x.numerator
    text = str(num).rjust(places + 1, "0")
    return text if not places else f"{text[:-places]}.{text[-places:]}".rstrip("0").rstrip(".")


def main(argv: list[str]) -> int:
    mode, copy = argv[1], Path(argv[2])
    note: dict[str, object] = {"mode": mode}
    if mode == "grid":
        name, mutant = argv[3], Path(argv[4])
        target = copy / "micro/grids" / f"{name}.txt"
        receipt = copy / "micro/receipts" / f"{name}.json"
        before = sha(target)
        target.write_bytes(mutant.read_bytes())
        rec = json.loads(receipt.read_text(encoding="utf-8"))
        if rec["sha256"] != before:
            raise SystemExit("the receipt did not hold the grid's digest")
        rec["sha256"] = sha(target)
        receipt.write_text(json.dumps(rec, indent=1) + "\n", encoding="utf-8")
        note.update({"grid": name, "sha256_before": before, "sha256_after": rec["sha256"]})
    elif mode == "field":
        name, index = argv[3], int(argv[4])
        target = copy / "large/fields" / f"{name}.txt"
        record = target.with_suffix(".json")
        head, knots, dens_line = target.read_text(encoding="ascii").splitlines()
        dens = [int(x) for x in dens_line.split()]
        note.update({"field": name, "folded_index": index, "density_before": dens[index]})
        dens[index] //= 2
        target.write_text(f"{head}\n{knots}\n{' '.join(map(str, dens))}\n", encoding="ascii")
        sys.path[:0] = [str(copy / "ref"), str(copy / "ref/upstream"), str(copy / "large")]
        import cert  # noqa: PLC0415  (the folder's module, read before this was written)

        w = cert.Witness(target)
        rec = json.loads(record.read_text(encoding="utf-8"))
        note.update({"mass0_before": rec["mass0"], "mass0_after": str(w.mass0)})
        rec.update(
            {
                "sha256": w.sha,
                "mass0": str(w.mass0),
                "c1": str(w.c1),
                "c2": str(w.c2),
                "trim": w.trim,
            }
        )
        record.write_text(json.dumps(rec, indent=1) + "\n", encoding="utf-8")
    elif mode == "table":
        count, delta = argv[3], Fraction(argv[4])
        path = copy / "best.csv"
        with path.open(newline="", encoding="utf-8") as fh:
            reader = csv.DictReader(fh)
            fields = list(reader.fieldnames or [])
            rows = list(reader)
        hit = [r for r in rows if r["n"] == count]
        if len(hit) != 1:
            raise SystemExit("row not found")
        note.update({"count": count, "side_before": hit[0]["side"]})
        hit[0]["side"] = dec(Fraction(hit[0]["side"]) + delta)
        hit[0]["gain"] = dec(Fraction(hit[0]["gain"]) + delta)
        note["side_after"] = hit[0]["side"]
        out = io.StringIO()
        writer = csv.DictWriter(out, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
        path.write_text(out.getvalue(), encoding="utf-8")
    else:
        raise SystemExit("unknown mode")
    sys.stdout.write(json.dumps(note) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
