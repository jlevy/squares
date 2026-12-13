"""Lane r1223: a rational packing near an archive configuration, decided exactly.

Standard library only; run with `-I` from outside the source directory:

    python -I r1223_inner.py INPUT.json --house SIDE [--eps-exp 30] [--digits 60]
                             [--cert OUT.cert] [--out RECEIPT.json] [--control K9|K10]

The configuration is read at the stored root (exact rationals). Every centre is dilated
about the corner (0, 0) by `1 + eps` and rounded to `digits` decimal places, every
half-angle tangent is rounded to `digits` places, and the side is `S = (1 + eps) L~`
rounded up. Dilation turns every touching pair and wall into a clearance of order `eps`;
rounding moves nothing by more than about 1e-60. Then, entirely in `Fraction`:

- each square's axes `u = ((1 - t^2), 2t)/(1 + t^2)`, `v = (-u_2, u_1)` are exact unit
  vectors and its corners are exact;
- every corner lies in `[0, S]^2`;
- every pair of squares is separated: centres at least sqrt 2 apart, or one of the four
  edge normals of the two squares on which their projections do not overlap;
- `S` against the house side `SIDE` (an exact rational), exactly.

The certificate is written in Evan Daniel's text format (`n S`, then `x y t` per square),
which `devtools.upper_bound_reports` reads as `evand-cert`. Controls: `K9` scales by
`1 - 1e-25 / L~` instead (refused), `K10` moves one square `1e-30` past contact (refused).
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from fractions import Fraction
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from r1223_model import Model  # noqa: E402

HALF = Fraction(1, 2)


def point_values(model: Model) -> dict:
    vals = {k: model.root[k] for k in range(len(model.red))}
    return vals


def configuration(model: Model) -> tuple[Fraction, list[tuple[Fraction, Fraction, Fraction]]]:
    vals = point_values(model)
    L = model.L_poly().eval(vals)
    o = model.origin_poly().eval(vals)
    out = []
    for i in range(model.n):
        t = model.t_poly(i).eval(vals)
        a, b = (p.eval(vals) for p in model.local_polys(i))
        D = 1 + t * t
        u = ((1 - t * t) / D, 2 * t / D)
        v = (-u[1], u[0])
        out.append((o + a * u[0] + b * v[0], o + a * u[1] + b * v[1], t))
    return L, out


def rnd(x: Fraction, digits: int, up: bool = False) -> Fraction:
    q = 10**digits
    num = x * q
    n = -((-num.numerator) // num.denominator) if up else round(num)
    return Fraction(n, q)


def axes(t: Fraction) -> tuple[tuple[Fraction, Fraction], tuple[Fraction, Fraction]]:
    D = 1 + t * t
    u = ((1 - t * t) / D, 2 * t / D)
    return u, (-u[1], u[0])


def check(n: int, S: Fraction, poses: list[tuple[Fraction, Fraction, Fraction]]) -> dict:
    """Exact decision of a rational packing; returns the least clearances."""
    ax = [axes(t) for _, _, t in poses]
    bad: list[str] = []
    least_wall = None
    for i, (x, y, _t) in enumerate(poses):
        u, v = ax[i]
        for sa in (-HALF, HALF):
            for sb in (-HALF, HALF):
                px = x + sa * u[0] + sb * v[0]
                py = y + sa * u[1] + sb * v[1]
                m = min(px, py, S - px, S - py)
                least_wall = m if least_wall is None or m < least_wall else least_wall
                if m < 0:
                    bad.append(f"square {i} corner outside the box by {float(-m):.3g}")
    least_pair = None
    close = 0
    for i in range(n):
        xi, yi, _ = poses[i]
        for j in range(i + 1, n):
            xj, yj, _ = poses[j]
            dx, dy = xj - xi, yj - yi
            if abs(float(dx)) > 2 or abs(float(dy)) > 2:
                continue  # centres more than sqrt 2 apart (float margin is far above error)
            if dx * dx + dy * dy >= 2:
                continue
            close += 1
            best = None
            for e in (ax[i][0], ax[i][1], ax[j][0], ax[j][1]):
                proj = abs(e[0] * dx + e[1] * dy)
                hw = (abs(e[0] * ax[i][0][0] + e[1] * ax[i][0][1]) + abs(e[0] * ax[i][1][0] + e[1] * ax[i][1][1])) / 2
                hw += (abs(e[0] * ax[j][0][0] + e[1] * ax[j][0][1]) + abs(e[0] * ax[j][1][0] + e[1] * ax[j][1][1])) / 2
                g = proj - hw
                best = g if best is None or g > best else best
            if best < 0:
                bad.append(f"squares {i} and {j} overlap: best separating gap {float(best):.3g}")
            least_pair = best if least_pair is None or best < least_pair else least_pair
    return {"ok": not bad, "refusals": bad[:20], "refusal_count": len(bad), "close_pairs": close, "least_wall_clearance": least_wall, "least_pair_clearance": least_pair}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("input")
    ap.add_argument("--house", required=True, help="the house's exact side, p/q or decimal")
    ap.add_argument("--eps-exp", type=int, default=30)
    ap.add_argument("--digits", type=int, default=60)
    ap.add_argument("--cert")
    ap.add_argument("--out")
    ap.add_argument("--control", default=None)
    a = ap.parse_args()
    t0 = time.process_time()
    model = Model(a.input)
    L, conf = configuration(model)
    house = Fraction(a.house)
    eps = Fraction(1, 10**a.eps_exp)
    factor = 1 + eps
    if a.control == "K9":
        factor = 1 - Fraction(1, 10**25) / L
    S = rnd(factor * L, a.digits, up=True)
    poses = [(rnd(factor * x, a.digits), rnd(factor * y, a.digits), rnd(t, a.digits)) for x, y, t in conf]
    moved = None
    if a.control == "K10":
        # the closest touching pair: move its second square 1e-30 past contact along the axis
        res0 = check(model.n, S, poses)
        target = None
        ax = [axes(t) for _, _, t in poses]
        for i in range(model.n):
            for j in range(i + 1, model.n):
                dx, dy = poses[j][0] - poses[i][0], poses[j][1] - poses[i][1]
                if abs(float(dx)) > 2 or abs(float(dy)) > 2 or dx * dx + dy * dy >= 2:
                    continue
                gaps = []
                for e in (ax[i][0], ax[i][1], ax[j][0], ax[j][1]):
                    proj = e[0] * dx + e[1] * dy
                    hw = (abs(e[0] * ax[i][0][0] + e[1] * ax[i][0][1]) + abs(e[0] * ax[i][1][0] + e[1] * ax[i][1][1])) / 2
                    hw += (abs(e[0] * ax[j][0][0] + e[1] * ax[j][0][1]) + abs(e[0] * ax[j][1][0] + e[1] * ax[j][1][1])) / 2
                    gaps.append((abs(proj) - hw, e, proj))
                gaps.sort(key=lambda z: z[0], reverse=True)
                if gaps[1][0] < Fraction(-1, 10**6) and (target is None or gaps[0][0] < target[0]):
                    target = (gaps[0][0], i, j, gaps[0][1], gaps[0][2])
        g, i, j, e, proj = target
        sgn = 1 if proj > 0 else -1
        shift = g + Fraction(1, 10**30)
        x, y, t = poses[j]
        poses[j] = (x - sgn * shift * e[0], y - sgn * shift * e[1], t)
        moved = {"square": j, "towards": i, "by": float(shift), "gap_before": float(g), "least_before": float(res0["least_pair_clearance"])}
    res = check(model.n, S, poses)
    rec = {
        "input": Path(a.input).name,
        "control": a.control,
        "n": model.n,
        "stored_side": str(L),
        "eps": str(eps),
        "digits": a.digits,
        "side": str(S),
        "side_float": float(S),
        "house": str(house),
        "side_below_house": S < house,
        "house_minus_side": float(house - S),
        "moved": moved,
        "packing": res["ok"],
        "refusals": res["refusals"],
        "refusal_count": res["refusal_count"],
        "close_pairs": res["close_pairs"],
        "least_wall_clearance": float(res["least_wall_clearance"]),
        "least_pair_clearance": float(res["least_pair_clearance"]),
    }
    if a.cert and res["ok"]:
        lines = [f"{model.n} {S.numerator}/{S.denominator}"]
        for x, y, t in poses:
            lines.append(" ".join(f"{v.numerator}/{v.denominator}" if v.denominator != 1 else str(v.numerator) for v in (x, y, t)))
        Path(a.cert).write_text("\n".join(lines) + "\n")
        rec["certificate"] = Path(a.cert).name
    rec["cpu_seconds"] = round(time.process_time() - t0, 2)
    print(json.dumps(rec, indent=1))
    if a.out:
        Path(a.out).write_text(json.dumps(rec, indent=1) + "\n")
    sys.exit(0 if res["ok"] else 1)


if __name__ == "__main__":
    main()
