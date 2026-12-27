"""T-532's exact uniform-contraction margin, and the regularized bound's gain over T-532.

Option D (think-b0w5) asks whether the new side is below T-532's certificate "shrunk
until its squares first touch". This program measures that shrink as
`devtools.contraction_margin`'s module docstring specifies it, written again from the
mathematics without reading that module's code:

* Every centre is scaled by ``lam`` about the origin, rotations fixed. For a pair, on each
  of its four edge normals ``u`` the projection of the centre difference scales by
  ``lam`` and the sum of the two half-widths stays ``T = (1 + |cos D| + |sin D|) / 2``,
  ``D`` the relative angle. So the pair stays interior-disjoint iff ``lam * M >= T``,
  ``M`` the largest ``|u . d|`` over the four normals, and the least feasible factor is
  ``lam* = max T / M`` over all pairs, an exact rational.
* The contracted squares are boxed: ``L' = max(Lx, Ly)`` from their exact corner
  extents, and the margin is ``S - L'``.

It then decides the contracted packing at ``L'`` with this review's own exact verifier
(both methods), and decides it again at ``lam* - 10^-60``, where the binding pair must
overlap, so ``lam*`` is the least factor and ``L'`` is itself a proved side.

Usage::

    packing/.venv/bin/python -I s4n72_margin.py T532_CERT_JSON NEW_CERT --out OUT.json
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
import time
from fractions import Fraction
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import s4n72_geom as g  # noqa: E402


def lam_star(pk: g.Packing) -> tuple[Fraction, tuple[int, int], int, list]:
    best = None
    pair = (-1, -1)
    ties = []
    sq = pk.squares
    for i in range(len(sq)):
        for j in range(i + 1, len(sq)):
            p, q = sq[i], sq[j]
            cos_d = p.c * q.c + p.s * q.s
            sin_d = p.c * q.s - p.s * q.c
            t_sum = (1 + abs(cos_d) + abs(sin_d)) / 2
            # check T against the half-widths on every normal, as the docstring asserts
            dx, dy = q.x - p.x, q.y - p.y
            m = Fraction(0)
            for ux, uy in g.normals(p, q):
                assert g.half_width(p, ux, uy) + g.half_width(q, ux, uy) == t_sum
                m = max(m, abs(ux * dx + uy * dy))
            ratio = t_sum / m
            if best is None or ratio > best:
                best, pair = ratio, (i, j)
            ties.append((ratio, (i, j)))
    assert best is not None
    ties.sort(reverse=True)
    return best, pair, len(ties), ties[:5]


def contract(pk: g.Packing, lam: Fraction) -> tuple[g.Packing, Fraction, Fraction, Fraction]:
    moved = [g.Square(lam * s.x, lam * s.y, s.c, s.s, s.t) for s in pk.squares]
    xs = [c[0] for s in moved for c in g.corners(s)]
    ys = [c[1] for s in moved for c in g.corners(s)]
    lo_x, lo_y = min(xs), min(ys)
    lx, ly = max(xs) - lo_x, max(ys) - lo_y
    boxed = [g.Square(s.x - lo_x, s.y - lo_y, s.c, s.s, s.t) for s in moved]
    side = max(lx, ly)
    return g.Packing(len(boxed), side, boxed, "contracted", "contracted"), lx, ly, side


def measure(pk: g.Packing) -> dict:
    lam, pair, npairs, top = lam_star(pk)
    contracted, lx, ly, side = contract(pk, lam)
    v_at = g.decide(contracted)
    below, _, _, side_below = contract(pk, lam - Fraction(1, 10**60))
    v_below = g.decide(below)
    original = g.decide(pk)
    lx0 = original.extent_x[1] - original.extent_x[0]
    ly0 = original.extent_y[1] - original.extent_y[0]
    return {
        "side": g.fstr(pk.side),
        "pairs": npairs,
        "lambda_star": g.fstr(lam),
        "one_minus_lambda_star": float(1 - lam),
        "binding_pair_0based": list(pair),
        "next_ratios": [[float(1 - r), list(p)] for r, p in top],
        "extent_before": {"x": float(lx0), "y": float(ly0), "box_slack_x": float(pk.side - lx0),
                          "box_slack_y": float(pk.side - ly0)},
        "contracted_extent": {"x": g.fstr(lx), "y": g.fstr(ly)},
        "contracted_side": g.fstr(side),
        "contracted_side_float": float(side),
        "margin": g.fstr(pk.side - side),
        "margin_float": float(pk.side - side),
        "contracted_packing_accepted": v_at.accepted,
        "contracted_touching_pairs_0based": [list(p) for p in v_at.touching_a],
        "contracted_least_wall": float(v_at.min_wall),
        "at_lambda_minus_1e-60_accepted": v_below.accepted,
        "at_lambda_minus_1e-60_overlapping_pairs": [list(p) for p in v_below.overlaps_a],
        "at_lambda_minus_1e-60_side": float(side_below),
    }


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("t532", help="T-532's square-packing-certificate/1 JSON")
    ap.add_argument("regularized", help="the registered evand certificate")
    ap.add_argument("--out")
    args = ap.parse_args()
    t0 = time.process_time()
    old = g.read_bailey_json(args.t532)
    new = g.read_evand_cert(args.regularized)
    m_old = measure(old)
    m_new = measure(new)
    margin = Fraction(m_old["margin"])
    shrunk = Fraction(m_old["contracted_side"])
    gain = old.side - new.side
    result = {
        "t532": {"file": args.t532, "sha256": hashlib.sha256(Path(args.t532).read_bytes()).hexdigest(), **m_old},
        "regularized": {"file": args.regularized, "sha256": hashlib.sha256(Path(args.regularized).read_bytes()).hexdigest(), **m_new},
        "gain_over_t532": g.fstr(gain),
        "gain_over_t532_float": float(gain),
        "gain_over_margin": float(gain / margin),
        "new_side_below_t532_shrunk_to_first_contact": new.side < shrunk,
        "within_margin": gain <= margin,
        "t532_shrunk_minus_new_side_float": float(shrunk - new.side),
        "cpu_seconds": None,
    }
    result["cpu_seconds"] = round(time.process_time() - t0, 2)
    text = json.dumps(result, indent=1)
    if args.out:
        Path(args.out).write_text(text + "\n", encoding="utf-8")
    print(text)


if __name__ == "__main__":
    main()
