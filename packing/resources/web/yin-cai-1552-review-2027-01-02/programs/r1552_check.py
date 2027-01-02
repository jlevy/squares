"""Lane r1552 (2 January 2027, think-ffk2): decide counts of the 1,000-packing archive of
Don-Yin/squares-in-squares at 4dac0f86 exactly, with this repository's programs and none
of the source's: the maintained kaggle-csv adapter, then
devtools.evand_arrangement_reports.run_case on both exact routes with the GMP backend,
as the Kaggle packets of December 2026 decided theirs.

usage: r1552_check.py AGGREGATE_CSV OUT_DIR JOBS N...
AGGREGATE_CSV: the pin's data/packings_1_to_1000.csv (header id,n,square_id,x,y,angle,
  CRLF line ends; the rows of a count are handed to the adapter with LF ends).
JOBS: comma-separated, from
  positive | duplicate-square-overlap | square-translated-outside-container
  | sharp:side-lowered-past-wall-contact | sharp:tightest-pair-closed-past-contact
  or the word `read` for the reading alone.
Writes OUT_DIR/nNNNN.jsonl: one JSON line for the reading and one per job. A count whose
file already holds a line for every job asked is skipped. Run from packing/ with the
project interpreter and -I.

What is decided: centres are the file's binary64 values as exact dyadic rationals; a
rotation in radians becomes the rational rotation whose half-angle tangent is the
tangent's value floored at 50 decimal places, found by an outward-rounded interval
enclosure; the least corner is moved to the origin and the side is the exact larger span
of the corners. The packing decided is therefore a rational packing within 1e-49 of the
one the file's decimals describe, and the side is its own.
"""

import hashlib
import json
import sys
import time
from fractions import Fraction
from pathlib import Path


def packing_root() -> Path:
    here = Path.cwd().resolve()
    for p in (here, *here.parents):
        if (p / "devtools").is_dir() and (p / "frontier").is_dir():
            return p
    raise SystemExit("run from packing/")


PACKING = packing_root()
sys.path.insert(0, str(PACKING))

from devtools import evand_arrangement_reports as kernel  # noqa: E402
from devtools import upper_bound_reports as ubr  # noqa: E402

HEADER = "id,n,square_id,x,y,angle"
LIMITS = "Review measurement of a public archive packing read through the kaggle-csv adapter."
PREFIX = "W-lane-r1552-archive-n"


def text(value: object) -> str:
    return str(value)[:44]


def main() -> None:
    path, out = Path(sys.argv[1]), Path(sys.argv[2])
    jobs = [] if sys.argv[3] == "read" else sys.argv[3].split(",")
    counts = [int(a) for a in sys.argv[4:]]
    data = path.read_bytes()
    lines = data.decode("ascii").split("\r\n")
    assert lines[0] == HEADER, lines[0]
    by_count: dict[int, list[str]] = {}
    for line in lines[1:]:
        if line:
            by_count.setdefault(int(line.split(",", 2)[1]), []).append(line)
    out.mkdir(parents=True, exist_ok=True)
    for n in counts:
        target = out / f"n{n:04d}.jsonl"
        done = set()
        if target.exists():
            done = {json.loads(x).get("control") for x in target.read_text().splitlines()}
        todo = [j for j in jobs if j not in done]
        if target.exists() and not todo:
            continue
        rows = by_count[n]
        raw = (HEADER + "\n" + "".join(r + "\n" for r in rows)).encode()
        cert = ubr.kaggle_csv(raw, n, {})
        side = cert.side
        c12 = -((-side.numerator * 10**12) // side.denominator)
        with target.open("a", encoding="utf-8") as fh:
            if None not in done:
                fh.write(
                    json.dumps({
                        "n": n,
                        "file_sha256": hashlib.sha256(data).hexdigest(),
                        "rows_with_count": len(rows),
                        "rows_sha256": hashlib.sha256(raw).hexdigest(),
                        "side_ceil12": f"{c12 // 10**12}.{c12 % 10**12:012d}",
                        "side_exact": f"{side.numerator}/{side.denominator}",
                    })
                    + "\n"
                )
            for job in todo:
                t, cpu = time.time(), time.process_time()
                if job.startswith("sharp:"):
                    control = job.split(":", 1)[1]
                    rec: dict = {"n": n, "control": job, "epsilon": str(kernel.SHARP_EPSILON)}
                    if control.startswith("tightest-pair"):
                        left, right, gap, (nx, ny) = kernel.legacy.tightest_pair(cert)
                        rec["pair"] = {
                            "left": left, "right_moved": right, "gap_float": float(gap),
                            "normal_float": [float(nx), float(ny)],
                        }
                    for past in (False, True):
                        r = kernel.run_sharp(
                            cert, control, past=past, witness_prefix=PREFIX, claim_limitations=LIMITS
                        )
                        rec["past_contact" if past else "at_contact"] = {
                            route: {
                                "passed": v["passed"],
                                "wall": text(v["wall"]),
                                "gap": text(v["gap"]),
                                "wall_float": float(v["wall"]),
                                "gap_float": float(v["gap"]),
                            }
                            for route, v in r.items()
                        }
                else:
                    r = kernel.run_case(
                        cert, job, witness_prefix=PREFIX, claim_limitations=LIMITS,
                        rational_backend="gmp",
                    )
                    ev, ind = r["exact_verify"], r["independent"]
                    rec = {
                        "n": n,
                        "control": job,
                        "exact_verify_passed": ev.get("verification_passed"),
                        "independent_passed": ind.get("verification_passed"),
                        "failures": [len(ev.get("failures") or []), len(ind.get("failures") or [])],
                        "pairs": [ev.get("pairs_tested"), ind.get("pairs_tested")],
                        "min_wall": [
                            text(ev.get("minimum_containment_clearance")),
                            text(ind.get("minimum_containment_clearance")),
                        ],
                        "min_pair_gap": [
                            text(ev.get("minimum_best_pair_gap")),
                            text(ind.get("minimum_best_pair_gap")),
                        ],
                        "min_wall_float": float(Fraction(str(ind.get("minimum_containment_clearance")))),
                        "min_pair_gap_float": float(Fraction(str(ind.get("minimum_best_pair_gap")))),
                    }
                rec["cpu"] = round(time.process_time() - cpu, 2)
                rec["wall"] = round(time.time() - t, 2)
                fh.write(json.dumps(rec) + "\n")
                fh.flush()


if __name__ == "__main__":
    main()
