"""Global real-root count of an integer polynomial, under a wall-time cap (lane r1163).

The exact Descartes subdivision is the one written for the project's clean-room review of
issues 1128 and 1129 (imported from the neighbouring packet; not the source's code).  If
it does not finish inside the cap the count is recorded as undecided.

Usage: r1163_realroots.py --coeffs FILE --stated DECIMAL --label NAME --out OUT.json [--cap 1800]
"""

from __future__ import annotations

import argparse
import json
import multiprocessing as mp
import sys
import time
from fractions import Fraction
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "de-winter-1128-1129-review-2026-12-06" / "programs"))
import r1163_poly as rp  # noqa: E402


def work(path: str, stated: str, queue) -> None:
    import verify_polys_galois_roots as earlier

    c = rp.load_coeffs(path)
    ivs = earlier.isolate_all_real_roots_descartes(c)
    x = Fraction(stated)
    queue.put({"real_roots": len(ivs), "index_of_stated_root": [k + 1 for k, (lo, hi) in enumerate(ivs) if lo <= x <= hi]})


def main() -> None:
    ap = argparse.ArgumentParser()
    for name in ("coeffs", "stated", "label", "out"):
        ap.add_argument("--" + name, required=True)
    ap.add_argument("--cap", type=int, default=1800)
    a = ap.parse_args()
    t0 = time.time()
    q: mp.Queue = mp.Queue()
    proc = mp.Process(target=work, args=(a.coeffs, a.stated, q))
    proc.start()
    proc.join(a.cap)
    rec: dict = {"label": a.label, "cap_seconds": a.cap}
    if proc.is_alive():
        proc.terminate()
        rec["status"] = "undecided: stopped at the cap"
    else:
        rec["status"] = "decided"
        rec.update(q.get())
    rec["seconds"] = round(time.time() - t0, 1)
    Path(a.out).write_text(json.dumps(rec, indent=1) + "\n")
    print(json.dumps(rec))


if __name__ == "__main__":
    main()
