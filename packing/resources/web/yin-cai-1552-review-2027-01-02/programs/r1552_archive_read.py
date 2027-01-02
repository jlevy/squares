"""Lane r1552 (2 January 2027, think-ffk2): read every packing of the archive of issue 1552
as data and give each its exact side, without deciding any packing.

usage: r1552_archive_read.py DATA_DIR OUT_JSONL [FIRST LAST]

DATA_DIR is data/ of Don-Yin/squares-in-squares at 4dac0f86: packings/0001.json to
packings/1000.json, packings_1_to_1000.csv and PROVENANCE.csv. For each count the program

- reads packings/NNNN.json, an object {"n", "L", "q"} with q a list of [x, y, radians];
- reads the count's rows of the aggregate CSV (header id,n,square_id,x,y,angle) and checks
  that they hold the same binary64 numbers, in the same order, as the JSON file;
- passes those rows to devtools.upper_bound_reports.kaggle_csv, the maintained adapter:
  the binary64 centres are taken as the exact dyadic rationals they are, each rotation is
  the rational rotation whose half-angle tangent is tan(angle / 2) rounded down at 50
  decimal places by an outward-rounded enclosure, the least corner is moved to the origin
  and the side is the larger exact span of the corners;
- sets that exact side beside the file's "L" and the table's L_bound.

The exact side is a property of the rational packing the adapter builds, which is the one
r1552_check.py decides. Nothing here says that a packing is free of overlap.
Run from packing/ with the project interpreter and -I. One JSON line per count.
"""

import csv
import hashlib
import io
import json
import math
import sys
from fractions import Fraction
from pathlib import Path



def packing_root() -> Path:
    here = Path.cwd().resolve()
    for p in (here, *here.parents):
        if (p / "devtools").is_dir() and (p / "frontier").is_dir():
            return p
    raise SystemExit("run from packing/")


sys.path.insert(0, str(packing_root()))

from devtools import upper_bound_reports as ubr  # noqa: E402

HEADER = "id,n,square_id,x,y,angle\n"


def ceil_places(value: Fraction, places: int) -> str:
    scale = 10**places
    scaled = -((-value.numerator * scale) // value.denominator)
    return f"{scaled // scale}.{scaled % scale:0{places}d}"


def unique(pairs: list[tuple[str, object]]) -> dict[str, object]:
    out: dict[str, object] = {}
    for key, value in pairs:
        if key in out:
            raise ValueError(f"duplicate key {key}")
        out[key] = value
    return out


def main() -> None:
    data, out = Path(sys.argv[1]), Path(sys.argv[2])
    first, last = (int(sys.argv[3]), int(sys.argv[4])) if len(sys.argv) > 4 else (1, 1000)
    csv_bytes = (data / "packings_1_to_1000.csv").read_bytes()
    # The file's line ends are CRLF; the rows are handed on with LF, their fields unchanged.
    lines = [line + "\n" for line in csv_bytes.decode("ascii").split("\r\n")]
    assert lines[-1] == "\n" and lines[0] == HEADER, lines[0]
    lines.pop()
    by_count: dict[int, list[int]] = {}
    for i, line in enumerate(lines[1:], start=2):
        by_count.setdefault(int(line.split(",")[1]), []).append(i)
    assert sorted(by_count) == list(range(1, 1001)), "the CSV's counts are not 1 to 1000"
    prov_bytes = (data / "PROVENANCE.csv").read_bytes()
    prov = {int(r["n"]): r for r in csv.DictReader(io.StringIO(prov_bytes.decode("utf-8")))}
    assert sorted(prov) == list(range(1, 1001))
    with out.open("a", encoding="utf-8") as sink:
        for n in range(first, last + 1):
            raw_json = (data / "packings" / f"{n:04d}.json").read_bytes()
            value = json.loads(raw_json.decode("ascii"), object_pairs_hook=unique)
            assert type(value) is dict and set(value) == {"n", "L", "q"}, sorted(value)
            assert type(value["n"]) is int and value["n"] == n
            assert type(value["L"]) in (int, float) and math.isfinite(value["L"])
            q = value["q"]
            assert type(q) is list and len(q) == n, (n, len(q))
            for row in q:
                assert type(row) is list and len(row) == 3
                assert all(type(v) in (int, float) and math.isfinite(v) for v in row)
            where = by_count[n]
            rows = [lines[i - 1] for i in where]
            same = len(rows) == n
            for k, line in enumerate(rows):
                _, count, square_id, x, y, angle = line.rstrip("\n").split(",")
                same = same and square_id == str(k) and count == str(n)
                same = same and [float(x), float(y), float(angle)] == [float(v) for v in q[k]]
            raw = (HEADER + "".join(rows)).encode()
            cert = ubr.kaggle_csv(raw, n, {})
            side = cert.side
            stated = Fraction(float(value["L"]))
            row = prov[n]
            record = {
                "n": n,
                "json_bytes": len(raw_json),
                "json_sha256": hashlib.sha256(raw_json).hexdigest(),
                "csv_lines_first_last": [where[0], where[-1]],
                "csv_lines_contiguous": where == list(range(where[0], where[-1] + 1)),
                "csv_rows_sha256": hashlib.sha256(raw).hexdigest(),
                "csv_equals_json_binary64": same,
                "upright_squares": sum(1 for r in q if float(r[2]) == 0.0),
                "side_exact": f"{side.numerator}/{side.denominator}",
                "side_ceil12": ceil_places(side, 12),
                "side_ceil16": ceil_places(side, 16),
                "json_L": repr(float(value["L"])),
                "exact_side_minus_json_L": f"{float(side - stated):.3e}",
                "table_L_bound": row["L_bound"],
                "exact_side_minus_table_L_bound": f"{float(side - Fraction(row['L_bound'])):.3e}",
                "status": row["status"],
                "attribution_tier": row["attribution_tier"],
                "baseline_source": row["baseline_source"],
                "prior_public_L": row["prior_public_L"],
                "min_sat_gap_dec": row["min_sat_gap_dec"],
            }
            sink.write(json.dumps(record, ensure_ascii=False) + "\n")
            sink.flush()
    print(
        json.dumps({
            "csv_bytes": len(csv_bytes),
            "csv_sha256": hashlib.sha256(csv_bytes).hexdigest(),
            "csv_lines": len(lines),
            "provenance_bytes": len(prov_bytes),
            "provenance_sha256": hashlib.sha256(prov_bytes).hexdigest(),
            "counts": [first, last],
        })
    )


if __name__ == "__main__":
    main()
