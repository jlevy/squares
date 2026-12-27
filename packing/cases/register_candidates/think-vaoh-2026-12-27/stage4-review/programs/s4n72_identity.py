"""Which packing the regularized bound at 72 is: its squares matched against T-532's.

Decides nothing about the bound. It measures, with this review's own parsers:

1. that the registered certificate and the run's retained solved view hold the same 72
   squares, exactly (centres equal, and the view's basis equal to the certificate's
   ``((1-t^2)/(1+t^2), 2t/(1+t^2))``);
2. that T-532's certificate and the house witness the run read hold the same 72 squares,
   exactly;
3. the matching of the new certificate's squares to T-532's under each of the box's eight
   symmetries, by an optimal assignment of centres (``scipy.optimize.linear_sum_assignment``
   on distances computed from exact differences), with every square's move and turn;
4. how the certificate stands to the run's KKT point ``solve/witness.exact.txt`` (decimal
   centres, angles in degrees): the certificate's claim is that it is that point scaled by
   ``1 + 10^-20`` about the origin corner, with the side rounded up.

Usage::

    packing/.venv/bin/python -I s4n72_identity.py T532_JSON NEW_CERT VIEW_SOLVED_GZ \
        KKT_TXT HOUSE_YAML --out OUT.json
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
import time
from fractions import Fraction
from pathlib import Path

import mpmath
import numpy as np
from scipy.optimize import linear_sum_assignment

sys.path.insert(0, str(Path(__file__).resolve().parent))

import s4n72_geom as g  # noqa: E402

mpmath.mp.dps = 60
THRESHOLDS = [Fraction(1, 10**k) for k in (15, 12, 9, 6, 3, 2, 1)]


def sha(path: str) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def same_squares(a: g.Packing, b: g.Packing) -> dict:
    diffs = []
    for k, (p, q) in enumerate(zip(a.squares, b.squares, strict=True)):
        if (p.x, p.y, p.c, p.s) != (q.x, q.y, q.c, q.s):
            diffs.append(k)
    return {"same_side": a.side == b.side, "squares_differing": diffs, "identical": a.side == b.side and not diffs}


def angle_deg(c: Fraction, s: Fraction):
    return mpmath.degrees(mpmath.atan2(mpmath.mpf(s.numerator) / s.denominator, mpmath.mpf(c.numerator) / c.denominator))


def tilt_mod90(c: Fraction, s: Fraction):
    """The square's angle reduced to (-45, 45] degrees (a square is symmetric under 90)."""
    a = angle_deg(c, s)
    a = a - 90 * mpmath.floor((a + 45) / 90)
    return a


def symmetries(side: Fraction):
    return {
        "identity": lambda x, y: (x, y),
        "flip-x": lambda x, y: (side - x, y),
        "flip-y": lambda x, y: (x, side - y),
        "rotate-180": lambda x, y: (side - x, side - y),
        "transpose": lambda x, y: (y, x),
        "rotate-90": lambda x, y: (side - y, x),
        "rotate-270": lambda x, y: (y, side - x),
        "anti-transpose": lambda x, y: (side - y, side - x),
    }


def matching(new: g.Packing, old: g.Packing) -> dict:
    out = {}
    best = None
    for name, f in symmetries(old.side).items():
        ref = [f(q.x, q.y) for q in old.squares]
        cost = np.zeros((new.n, old.n))
        for i, p in enumerate(new.squares):
            for j, (rx, ry) in enumerate(ref):
                dx, dy = p.x - rx, p.y - ry
                cost[i, j] = float(dx * dx + dy * dy) ** 0.5
        rows, cols = linear_sum_assignment(cost)
        total = float(cost[rows, cols].sum())
        within = {str(float(t)): int((cost[rows, cols] <= float(t)).sum()) for t in (Fraction(1, 100), Fraction(1, 10))}
        out[name] = {"total_cost": total, "within": within, "index_identity": bool((cols == rows).all())}
        if best is None or total < best[1]:
            best = (name, total, cols)
    assert best is not None
    name, _, cols = best
    return {"by_symmetry": out, "best": name, "best_assignment": [int(c) for c in cols]}


def moves_and_turns(new: g.Packing, old: g.Packing, assignment: list[int]) -> dict:
    rows = []
    for i, j in enumerate(assignment):
        p, q = new.squares[i], old.squares[j]
        dx, dy = p.x - q.x, p.y - q.y
        d2 = dx * dx + dy * dy
        cos_d = p.c * q.c + p.s * q.s
        sin_d = p.c * q.s - p.s * q.c
        turn = angle_deg(cos_d, sin_d)
        turn = turn - 90 * mpmath.floor((turn + 45) / 90)
        rows.append({
            "new": i, "old": j, "move": mpmath.sqrt(mpmath.mpf(d2.numerator) / d2.denominator),
            "turn_deg": turn, "old_tilt_deg": tilt_mod90(q.c, q.s), "new_tilt_deg": tilt_mod90(p.c, p.s),
            "new_t_zero": p.t == 0, "old_t_zero": q.t == 0,
        })
    beyond = {f"{float(t):.0e}": sum(1 for r in rows if r["move"] > float(t)) for t in THRESHOLDS}
    big = sorted(rows, key=lambda r: -r["move"])[:6]
    tilted_old = [r for r in rows if abs(r["old_tilt_deg"]) > 1]
    tilted_new = [r for r in rows if abs(r["new_tilt_deg"]) > 1]
    turned_old_small = [r for r in rows if 0 < abs(r["old_tilt_deg"]) <= 1]
    max_turn_tilted = max((abs(r["turn_deg"]) for r in tilted_old), default=0)
    max_turn_all = max(abs(r["turn_deg"]) for r in rows)
    return {
        "moved_beyond": beyond,
        "max_move": float(max(r["move"] for r in rows)),
        "largest_moves": [{"new": r["new"], "old": r["old"], "move": float(r["move"]),
                           "turn_deg": float(r["turn_deg"]), "old_tilt_deg": float(r["old_tilt_deg"]),
                           "new_tilt_deg": float(r["new_tilt_deg"])} for r in big],
        "upright_old": sum(r["old_t_zero"] for r in rows),
        "upright_new": sum(r["new_t_zero"] for r in rows),
        "tilted_beyond_1deg_old": len(tilted_old),
        "tilted_beyond_1deg_new": len(tilted_new),
        "turned_at_most_1deg_old": [{"old": r["old"], "old_tilt_deg": float(r["old_tilt_deg"]),
                                     "new_tilt_deg": float(r["new_tilt_deg"]), "new_t_zero": r["new_t_zero"]}
                                    for r in turned_old_small],
        "max_turn_deg_tilted_squares": float(max_turn_tilted),
        "max_turn_deg_all": float(max_turn_all),
        "distinct_tilts_old": len({str(mpmath.nstr(r["old_tilt_deg"], 30)) for r in rows}),
        "distinct_tilts_new": len({str(mpmath.nstr(r["new_tilt_deg"], 30)) for r in rows}),
        "distinct_exact_t_old": len({q.t for q in old.squares}),
        "distinct_exact_t_new": len({p.t for p in new.squares}),
        "tilt_classes_new_deg": sorted({float(r["new_tilt_deg"]) for r in rows}),
        "tilt_spread_within_new_class_of_old_deg": _spread(rows),
    }


def _spread(rows) -> list[list[float]]:
    """For each exact tilt class of the new packing, the range of the old tilts it gathers."""
    classes: dict[str, list] = {}
    for r in rows:
        classes.setdefault(mpmath.nstr(r["new_tilt_deg"], 40), []).append(r["old_tilt_deg"])
    out = []
    for key, olds in sorted(classes.items(), key=lambda kv: float(kv[0])):
        out.append([float(key), len(olds), float(max(olds) - min(olds))])
    return out


def read_kkt(path: str) -> tuple[Fraction, list[tuple[Fraction, Fraction, str]]]:
    lines = [ln for ln in Path(path).read_text(encoding="ascii").splitlines() if ln.strip()]
    n_s = lines[0].split()
    n = int(n_s[0])
    side = g.dec(n_s[1])
    rows = []
    for ln in lines[1:]:
        x, y, a = ln.split()
        rows.append((g.dec(x), g.dec(y), a))
    assert len(rows) == n
    return side, rows


def _mp(q: Fraction) -> mpmath.mpf:
    return mpmath.mpf(q.numerator) / q.denominator


def _turn(a: mpmath.mpf, b: mpmath.mpf) -> mpmath.mpf:
    """The least turn, in degrees, between two square orientations (period 90 degrees)."""
    d = a - b
    return abs(d - 90 * mpmath.floor((d + 45) / 90))


def against_kkt(cert: g.Packing, old: g.Packing, kkt_side: Fraction, kkt_rows) -> dict:
    """The certificate against the KKT point dilated by 1 + 1e-20, and T-532 against the point."""
    scale = 1 + Fraction(1, 10**20)
    worst_centre = Fraction(0)
    worst_angle = mpmath.mpf(0)
    differing = []
    rest_move = mpmath.mpf(0)
    rest_turn = mpmath.mpf(0)
    old_worst_move = mpmath.mpf(0)
    old_worst_turn = mpmath.mpf(0)
    old_beyond = {"1e-15": 0, "1e-14": 0, "1e-13": 0, "1e-12": 0}
    for k, (p, q, (kx, ky, ka)) in enumerate(zip(cert.squares, old.squares, kkt_rows, strict=True)):
        dx, dy = p.x - scale * kx, p.y - scale * ky
        worst_centre = max(worst_centre, abs(dx), abs(dy))
        turn = _turn(angle_deg(p.c, p.s), mpmath.mpf(ka))
        worst_angle = max(worst_angle, turn)
        move = mpmath.sqrt(_mp(dx * dx + dy * dy))
        if move > mpmath.mpf(10) ** -15 or turn > mpmath.mpf(10) ** -12:
            differing.append({"square": k, "move": float(move), "turn_deg": float(turn)})
        else:
            rest_move = max(rest_move, move)
            rest_turn = max(rest_turn, turn)
        ox, oy = q.x - kx, q.y - ky
        omove = mpmath.sqrt(_mp(ox * ox + oy * oy))
        old_worst_move = max(old_worst_move, omove)
        old_worst_turn = max(old_worst_turn, _turn(angle_deg(q.c, q.s), mpmath.mpf(ka)))
        for key in old_beyond:
            old_beyond[key] += int(omove > mpmath.mpf(key))
    return {
        "squares_differing_from_scaled_kkt_0based": differing,
        "largest_move_from_scaled_kkt_elsewhere": float(rest_move),
        "largest_turn_deg_from_kkt_elsewhere": float(rest_turn),
        "t532_to_kkt_largest_move": float(old_worst_move),
        "t532_to_kkt_largest_turn_deg": float(old_worst_turn),
        "t532_to_kkt_moved_beyond": old_beyond,
        "kkt_side": float(kkt_side),
        "kkt_side_digits": mpmath.nstr(mpmath.mpf(kkt_side.numerator) / kkt_side.denominator, 40),
        "cert_side_minus_kkt_side": float(cert.side - kkt_side),
        "cert_side_minus_scaled_kkt_side": float(cert.side - scale * kkt_side),
        "worst_centre_difference_from_scaled_kkt": float(worst_centre),
        "worst_angle_difference_deg": float(worst_angle),
    }


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("t532")
    ap.add_argument("regularized")
    ap.add_argument("view_solved")
    ap.add_argument("kkt")
    ap.add_argument("house")
    ap.add_argument("--out")
    args = ap.parse_args()
    t0 = time.process_time()
    old = g.read_bailey_json(args.t532)
    new = g.read_evand_cert(args.regularized)
    view = g.read_center_basis_yaml(args.view_solved)
    house = g.read_center_basis_yaml(args.house)
    kkt_side, kkt_rows = read_kkt(args.kkt)
    m = matching(new, old)
    result = {
        "inputs": {k: {"path": v, "sha256": sha(v)} for k, v in vars(args).items() if k != "out"},
        "certificate_equals_solved_view": same_squares(new, view),
        "t532_equals_house_witness": same_squares(old, house),
        "matching_regularized_to_t532": m,
        "moves_and_turns_under_best": moves_and_turns(new, old, m["best_assignment"]),
        "certificate_against_kkt_point": against_kkt(new, old, kkt_side, kkt_rows),
    }
    result["cpu_seconds"] = round(time.process_time() - t0, 2)
    text = json.dumps(result, indent=1, default=str)
    if args.out:
        Path(args.out).write_text(text + "\n", encoding="utf-8")
    print(text)


if __name__ == "__main__":
    main()
