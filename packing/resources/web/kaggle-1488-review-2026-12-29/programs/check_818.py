"""Lane AZ (29 Dec 2026, think-eihn): decide the 818 rows of goodpjw2008's Union and
Register dataset, version 330, submission.csv lines 334155-334972, exactly, the way the
#1488 packet (think-pu2m) decided its 23 counts: the maintained kaggle-csv adapter, then
devtools.evand_arrangement_reports.run_case on both exact routes with the GMP backend.

usage: check_818.py SUBMISSION_CSV FIRST_LINE LAST_LINE N [CONTROL...]
Prints one JSON line per job.
"""

import hashlib
import json
import sys
import time
from pathlib import Path

# The packing root: the nearest directory above this file that holds devtools/.
PACKING = next(p for p in Path(__file__).resolve().parents if (p / "devtools").is_dir())
sys.path.insert(0, str(PACKING))

from devtools import evand_arrangement_reports as kernel  # noqa: E402
from devtools import upper_bound_reports as ubr  # noqa: E402

path, first, last, n = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
controls = sys.argv[5:] or ["positive"]
header = "id,n,square_id,x,y,angle\n"
with open(path, "rb") as fh:
    data = fh.read()
lines = data.decode("ascii").splitlines(keepends=True)
assert lines[0] == header, lines[0]
# Every row whose n column is the count, as the packet's driver selects them.
by_count = [i + 1 for i, line in enumerate(lines[1:], start=1) if line.split(",")[1] == str(n)]
span = lines[first - 1 : last]
raw = (header + "".join(line if line.endswith("\n") else line + "\n" for line in span)).encode()
cert = ubr.kaggle_csv(raw, n, {})
side = cert.side
c12 = -((-side.numerator * 10**12) // side.denominator)
print(
    json.dumps(
        {
            "n": n,
            "file_sha256": hashlib.sha256(data).hexdigest(),
            "file_lines": len(lines),
            "lines_named": [first, last],
            "rows_in_span": len(span),
            "rows_with_count": len(by_count),
            "count_rows_first_last": [by_count[0], by_count[-1]] if by_count else None,
            "span_is_all_count_rows": by_count == list(range(first, last + 1)),
            "rows_sha256": hashlib.sha256(raw).hexdigest(),
            "side_float": float(side),
            "side_ceil12": f"{c12 // 10**12}.{c12 % 10**12:012d}",
            "side_digits": [len(str(side.numerator)), len(str(side.denominator))],
        }
    ),
    flush=True,
)
for control in controls:
    t = time.time()
    r = kernel.run_case(
        cert,
        control,
        witness_prefix="W-lane-az-kaggle-n",
        claim_limitations=(
            "Triage measurement of a public Kaggle packing read through the kaggle-csv adapter."
        ),
        rational_backend="gmp",
    )
    ev, ind = r["exact_verify"], r["independent"]
    print(
        json.dumps(
            {
                "n": n,
                "control": control,
                "exact_verify_passed": ev.get("verification_passed"),
                "independent_passed": ind.get("verification_passed"),
                "failures": [len(ev.get("failures") or []), len(ind.get("failures") or [])],
                "pairs": [ev.get("pairs_tested"), ind.get("pairs_tested")],
                "min_wall": [
                    str(ev.get("minimum_containment_clearance"))[:40],
                    str(ind.get("minimum_containment_clearance"))[:40],
                ],
                "min_pair_gap": [
                    str(ev.get("minimum_best_pair_gap"))[:40],
                    str(ind.get("minimum_best_pair_gap"))[:40],
                ],
                "coordinate_provenance": [
                    ev.get("coordinate_provenance"),
                    ind.get("coordinate_provenance"),
                ],
                "cpu": r["cpu_seconds"],
                "wall": round(time.time() - t, 1),
            }
        ),
        flush=True,
    )
