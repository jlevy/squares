"""Lane r1177: the premises of the source's 4,988 jobs, recomputed (after the freeze).

For every row [axis, k, j, line] of the source's result list this program asks the
source's own boundary.header() for the job header the native kernel was given, and
checks it against this lane's formulas in exact rationals:

  direction   (C, H, E) is a Pythagorean triple with C, H >= 0, so the node's half-angle
              tangent is t* = H / (E + C);
  shape       the kernel's body is the octagon {|u| + tau |v| <= 1/2, |v| + tau |u| <= 1/2}
              with tau = num / 10^7 and half-side 2^30 / 2 lattice units (side exactly 1).
              It lies in a concentric unit square turned by delta when
              cos delta + sin delta <= 1 + tau; with z = tan(delta / 2) that is
              (2z - 2z^2)/(1 + z^2) <= tau, checked at both ends of the job's interval
              [a, b] = [max(0, 83(2j-1)/(400k)), 83(2j+1)/(400k)] (z is greatest there);
  centres     the box [x0, x1] x [y0, y1] (lattice units of 2^-30) contains, on the
              crossing axis, [max(L/2, L - rho_hi), L + eta - rho(a)] (rho_hi = rho(b), or
              1/sqrt 2 when the interval reaches past tan(pi/8), tested as a square), and on the other
              axis [L/2, L + eta - rho(a)]: every centre in the upper right quadrant of a
              folded square of the interval that crosses that wall of the old board.

It imports the source's boundary.py, check.py and bm.py (code already replayed) only to
obtain the headers; every comparison is this lane's.

    python3 r1177_source_boxes.py PACKAGE_DIR RESULTS.json[.gz] --side 11956481/2000000 --out OUT.json
"""

from __future__ import annotations

import argparse
import gzip
import importlib
import json
import sys
from fractions import Fraction as F
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import r1177_common as rc  # noqa: E402

G = 2**30
AQ = 10**7


def turn_need(t: F, node: F) -> F:
    z = abs(t - node) / (1 + t * node)
    return (2 * z - 2 * z * z) / (1 + z * z)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("package")
    ap.add_argument("results")
    ap.add_argument("--side", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    pkg = Path(args.package)
    cache = next((pkg / "core/run/runtime-cache").glob("frontier-*"))
    checker = cache / "base/prior/previous_168/previous_164/previous_142/previous_75/first_66/checker"
    sys.path[:0] = [str(checker)]
    boundary = importlib.import_module("boundary")
    check = importlib.import_module("check")
    data = Path(args.results).read_bytes()
    rows = json.loads(gzip.decompress(data) if data[:2] == b"\x1f\x8b" else data)
    cert = rc.load(pkg / "sources/n31-wlo2.json.gz")
    field = json.loads(gzip.decompress((pkg / "sources/n31-wlo2.json.gz").read_bytes()))
    side, new_side = cert.side, F(args.side)
    eta = (new_side - side) / 2
    bad: list[dict[str, object]] = []
    least_slack = None
    approximated = 0
    for axis, k, j, _ in rows:
        h = boundary.header(field, new_side, k, j, axis, check)
        c, s, e, half, rem, x0, y0, x1, y1, num = (int(v) for v in h)
        a = max(F(0), F(83 * (2 * j - 1), 400 * k))
        b = F(83 * (2 * j + 1), 400 * k)
        node = F(s, e + c)
        if node != F(83 * j, 200 * k):
            approximated += 1
        tau = F(num, AQ)
        need = max(turn_need(a, node), turn_need(b, node))
        top = (side + eta - rc.rho(a)) * G
        lo = (x0, y0)[axis], (y0, x0)[axis]
        if rc.below_fold(b):
            starts_low_enough = lo[0] <= max(side / 2, side - rc.rho(b)) * G
        else:  # the greatest half-width in the interval is 1/sqrt 2, reached at the fold
            gap = side - F(lo[0], G)
            starts_low_enough = gap > 0 and gap * gap >= F(1, 2)
        hi = (x1, y1)[axis], (y1, x1)[axis]
        ok = {
            "pythagorean": c > 0 and s >= 0 and c * c + s * s == e * e,
            "unit_side": half == G // 2 and rem == 0,
            "below_fold": rc.below_fold(a),
            "octagon_in_every_square": need <= tau,
            "crossing_axis_from": starts_low_enough,
            "crossing_axis_to": hi[0] >= top,
            "other_axis_from": lo[1] <= side / 2 * G,
            "other_axis_to": hi[1] >= top,
        }
        if not all(ok.values()):
            bad.append({"row": [axis, k, j], "checks": ok})
        slack = tau - need
        if least_slack is None or slack < least_slack[0]:
            least_slack = (slack, axis, k, j)
    doc = {
        "program": "r1177_source_boxes.py",
        "rows": len(rows),
        "rows_with_every_premise_true": len(rows) - len(bad),
        "failures": bad[:20],
        "nodes_replaced_by_a_nearby_rational": approximated,
        "least_octagon_slack": None if least_slack is None else {"tau_minus_need": float(least_slack[0]), "row": list(least_slack[1:])},
        "eta": rc.tok(eta),
    }
    rc.dump(doc, args.out)
    sys.stdout.write(json.dumps(doc) + "\n")
    return 0 if not bad else 1


if __name__ == "__main__":
    raise SystemExit(main())
