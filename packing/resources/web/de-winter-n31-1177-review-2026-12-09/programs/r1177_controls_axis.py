"""Lane r1177: controls K3b and K3c again, at the axis node (written after the freeze).

The frozen r1177_controls.py builds a one-node bin as [node - 1e-12, node + 1e-12]. The
sharp place of this subject turned out to be the axis-parallel corner square, node 0,
where that bin starts below 0 and the frozen premise check refuses it before any search
(PREMISE_FAIL): a defect of the control's harness, recorded in controls.json as two
controls that did not pass. This program repeats exactly those two mutations with the
bin [0, 1e-12], node 0, core 1 - 1e-9, and changes nothing else.

    python3 r1177_controls_axis.py CERT.json.gz --eta 481/4000000 --total 30999999999/1000000000 \
        --workdir DIR --out OUT.json
"""

from __future__ import annotations

import argparse
import sys
from dataclasses import replace
from fractions import Fraction as F
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import r1177_common as rc  # noqa: E402
import r1177_controls as ctl  # noqa: E402
import r1177_decide as rd  # noqa: E402


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("cert")
    ap.add_argument("--eta", required=True)
    ap.add_argument("--total", required=True)
    ap.add_argument("--workdir", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    work = Path(args.workdir)
    cert = rc.load(args.cert)
    eta = F(args.eta)
    field = rc.scaled_masses(cert, F(args.total) / cert.total_mass)
    rects = rc.expand(field)
    px = py = cert.side + eta - F(1, 2)  # the corner of the new board, axis-parallel
    m = rc.capture(rects, F(1), F(0), px, py)
    point = rc.Bin(0, F(0), F(1, 10**12), F(0), 1 - F(1, 10**9))
    doc: dict[str, object] = {
        "program": "r1177_controls_axis.py",
        "place": {"tangent": "0", "centre": [rc.tok(px), rc.tok(py)], "unit_square_capture": float(m), "unit_square_capture_exact": rc.tok(m)},
        "bin": [rc.tok(point.a), rc.tok(point.b), rc.tok(point.node), rc.tok(point.core)],
    }
    base = rd.Decider(rects, cert.side, eta, work).decide([point])
    doc["unmutated"] = {"records": ctl.brief(base), "pass": base[0]["verdict"] == "DECIDED"}

    f = (1 - F(1, 10**7)) / m
    got = rd.Decider(rc.expand(rc.scaled_masses(field, f)), cert.side, eta, work).decide([point])
    doc["K3b"] = {"factor": float(f), "one_minus_factor": float(1 - f), "records": ctl.brief(got), "pass": got[0]["verdict"] in ctl.REFUSALS}

    shares = ctl.row_shares(field, F(1), F(0), px, py)
    top = max(range(len(shares)), key=lambda i: shares[i])
    rows = list(field.rows)
    r0 = rows[top]
    rows[top] = (r0[0], r0[1], r0[2], r0[3], r0[4] / 2)
    got = rd.Decider(rc.expand(replace(field, rows=tuple(rows))), cert.side, eta, work).decide([point])
    doc["K3c"] = {
        "row": top,
        "row_rectangle": [rc.tok(v) for v in r0[:4]],
        "row_mass": float(r0[4]),
        "row_share_of_the_square": float(shares[top]),
        "records": ctl.brief(got),
        "pass": got[0]["verdict"] in ctl.REFUSALS,
    }
    # the least mutation of that one row that the checker must still refuse: its mass times (1 - 2 margin / share)
    cut = 1 - 2 * (m - 1) / shares[top]
    rows[top] = (r0[0], r0[1], r0[2], r0[3], r0[4] * cut)
    got = rd.Decider(rc.expand(replace(field, rows=tuple(rows))), cert.side, eta, work).decide([point])
    doc["K3c_sharp"] = {"row_mass_factor": float(cut), "one_minus_factor": float(1 - cut), "records": ctl.brief(got), "pass": got[0]["verdict"] in ctl.REFUSALS}
    doc["all_pass"] = all(doc[k]["pass"] for k in ("unmutated", "K3b", "K3c", "K3c_sharp"))  # type: ignore[index]
    rc.dump(doc, args.out)
    sys.stdout.write(("PASS " if doc["all_pass"] else "NOT_ALL_PASS ") + str({k: doc[k]["pass"] for k in ("unmutated", "K3b", "K3c", "K3c_sharp")}) + "\n")  # type: ignore[index]
    return 0 if doc["all_pass"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
