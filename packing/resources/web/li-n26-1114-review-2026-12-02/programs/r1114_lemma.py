"""C6: the core lemma of issue 1114 (docs/LEMMA.md, Theorem 1): an exact check of the
equality case and a floating-point falsification search.

Written by review lane r1114 from docs/LEMMA.md Sections 1 and 3 only, before any program
of the source was opened. Standard library only; imports this lane's r1114_packing.py for
arithmetic in Q(sqrt 2).

Usage:
  python -I r1114_lemma.py --out OUT.json [--coords DIR] [--samples N] [--moves M] [--seed S]

Part (a), exact. The catalogue position of the 15 core squares (LEMMA Section 1) at side
U = (7 + 3 sqrt 2)/2: the 8 wall conditions (W) hold with equality, the 14 pairs of (D)
are in contact (gap exactly zero), and with --coords the 15 squares are compared with the
squares of the same indices in the source's coords_*.json files.

Part (b), floating point, evidence only, decides nothing. For N seeded samples: catalogue
plus random slides and random rotations of all 15 squares; half of the samples are spread
out by 6 percent, the other half keep their overlaps, which are then pushed apart pair by
pair (so contacts stay tight); each is then compacted by random single-square moves that
keep the 14 pairs of (D) disjoint and the hypotheses (H1), (H2), (H3), (G) true and never
raise side + 0.001 * spread. At the end, and every 200 accepted moves, it evaluates
  side  -  [ 7/2 + (sec phi + sec psi_k + sec psi_k' + (a_k + a_k') tan phi_k)/sqrt 2
             + (g_k + g_k')/2 ]
for both diagonal pairs of corners (Theorem 1, first inequality) and side - U. A negative
value below -1e-9 would be a candidate counterexample to the lemma or to this program's
reading of it. The hypotheses are coded here from LEMMA Section 3 in the corner frames
of Section 1, independently of r1114_leaf.py, which codes LEAF_SPEC Section 3; part (c)
compares the two on the sampled configurations (as degenerate leaf domains): a point
that r1114_leaf.py verifies while the lemma's hypotheses fail here would be a defect
(`leaf_only`); the reverse (`lemma_only`) is expected at the edge of the hypotheses,
because the leaf test uses fixed parameter pairs with a margin.

K11 (probe): the same compaction without requiring the hypotheses, with all 105 pairs of
the 15 squares kept disjoint (with the 14 pairs of (D) alone the squares may pass through
one another and the side is unbounded below), reporting the least side reached.
"""

from __future__ import annotations

import argparse
import json
import math
import random
import sys
from fractions import Fraction as F
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import r1114_leaf as leaf  # noqa: E402
import r1114_packing as pk  # noqa: E402

ROLES = (0, 1, 3, 4, 6, 7, 9, 10, 12, 14, 15, 16, 18, 22, 24)
PAIRS = ((0, 1), (3, 4), (6, 7), (9, 10), (1, 12), (4, 16), (7, 14), (10, 18),
         (12, 15), (16, 15), (14, 15), (18, 15), (22, 4), (24, 10))
CORNERS = {"SW": (0, 1, None, 12, 1), "SE": (3, 4, 22, 16, 2),
           "NW": (6, 7, None, 14, 1), "NE": (9, 10, 24, 18, 2)}
TILTED = {12, 14, 15, 16, 18}
SQ2 = math.sqrt(2.0)
U_F = (7 + 3 * SQ2) / 2
SLIDE = {0: (1, 0), 3: (-1, 0), 6: (1, 0), 9: (-1, 0), 22: (0, 1), 24: (0, -1),
         12: (-1 / SQ2, 1 / SQ2), 18: (1 / SQ2, -1 / SQ2), 14: (-1 / SQ2, -1 / SQ2),
         16: (1 / SQ2, 1 / SQ2)}
SLIDE_MAX = {0: 0.30, 3: 0.30, 6: 0.30, 9: 0.30, 22: 0.63, 24: 0.63,
             12: 0.21, 18: 0.21, 14: 0.21, 16: 0.21}


def catalogue_exact() -> dict:
    Q = pk.Q2
    U = pk.U_SIDE
    h, th = Q(F(1, 2)), Q(F(3, 2))
    zx, zy = Q(F(5, 4), F(3, 4)), Q(F(7, 4), F(3, 4))
    r = Q(0, F(1, 2))
    return {
        0: (h, h, 0), 3: (U - th, h, 0), 6: (h, U - h, 0), 9: (U - th, U - h, 0),
        1: (h, th, 0), 4: (U - th, th, 0), 7: (h, U - th, 0), 10: (U - th, U - th, 0),
        22: (U - h, th, 0), 24: (U - h, U - th, 0),
        15: (zx, zy, 45), 12: (zx - r, zy - r, 45), 18: (zx + r, zy + r, 45),
        14: (zx - r, zy + r, 45), 16: (zx + r, zy - r, 45),
    }


def part_a(coords_dir: Path | None) -> dict:
    cat = catalogue_exact()
    U = pk.U_SIDE
    out: dict = {}
    out["pairs_in_contact"] = sum(pk.gap(cat[i], cat[j]).sign() == 0 for i, j in PAIRS)
    walls = [cat[1][0] - pk.extent(0), cat[7][0] - pk.extent(0),
             cat[0][1] - pk.extent(0), cat[3][1] - pk.extent(0),
             U - cat[6][1] - pk.extent(0), U - cat[9][1] - pk.extent(0),
             U - cat[22][0] - pk.extent(0), U - cat[24][0] - pk.extent(0)]
    out["walls_tight"] = sum(w.sign() == 0 for w in walls)
    allsq = [cat[r] for r in ROLES]
    chk = pk.check(allsq, U)
    out["all_105_pairs_disjoint_and_inside"] = chk["valid"]
    out["identity_2U_minus_7_squared_is_18"] = ((U + U - 7) * (U + U - 7) - 18).sign() == 0
    L0 = F(28107, 5000)
    out["U_below_28107_5000"] = (pk.Q2(L0) - U).sign() > 0 and (2 * L0 - 7) ** 2 > 18
    out["L0_minus_U"] = float(pk.Q2(L0) - U)
    if coords_dir is not None:
        match = {}
        for f in sorted(coords_dir.glob("coords_*.json")):
            raw = json.loads(f.read_text())["squares"]
            same = 0
            for r in ROLES:
                sq = raw[r]
                x = pk.Q2(F(sq["cx_a"]), F(sq["cx_b"]))
                y = pk.Q2(F(sq["cy_a"]), F(sq["cy_b"]))
                same += ((x - cat[r][0]).sign() == 0 and (y - cat[r][1]).sign() == 0
                         and sq["angle_deg"] == cat[r][2])
            match[f.name] = same
        out["core_squares_equal_in_source_files"] = match
    out["ok"] = (out["pairs_in_contact"] == 14 and out["walls_tight"] == 8
                 and out["all_105_pairs_disjoint_and_inside"]
                 and out["identity_2U_minus_7_squared_is_18"] and out["U_below_28107_5000"])
    return out


# ---- floats ---------------------------------------------------------------------------

def hw(th: float) -> float:
    return (abs(math.cos(th)) + abs(math.sin(th))) / 2


def sat_gap(a, b) -> float:
    dx, dy = a[0] - b[0], a[1] - b[1]
    best = -1e9
    for th in (a[2], b[2]):
        for k in range(2):
            nx, ny = math.cos(th + k * math.pi / 2), math.sin(th + k * math.pi / 2)
            ra = (abs(math.cos(a[2] - th - k * math.pi / 2)) + abs(math.sin(a[2] - th - k * math.pi / 2))) / 2
            rb = (abs(math.cos(b[2] - th - k * math.pi / 2)) + abs(math.sin(b[2] - th - k * math.pi / 2))) / 2
            best = max(best, abs(nx * dx + ny * dy) - ra - rb)
    return best


def side_of(cfg) -> tuple[float, float, float]:
    x0 = min(cfg[r][0] - hw(cfg[r][2]) for r in (1, 7))
    y0 = min(cfg[r][1] - hw(cfg[r][2]) for r in (0, 3))
    x1 = max(cfg[r][0] + hw(cfg[r][2]) for r in (22, 24))
    y1 = max(cfg[r][1] + hw(cfg[r][2]) for r in (6, 9))
    return max(x1 - x0, y1 - y0), x1 - x0, y1 - y0


def red(a: float) -> float:
    """The representative of a modulo pi/2 in (-pi/4, pi/4]."""
    a = math.fmod(a, math.pi / 2)
    if a > math.pi / 4:
        a -= math.pi / 2
    if a <= -math.pi / 4:
        a += math.pi / 2
    return a


def corner_data(cfg, name: str):
    """Hypotheses of LEMMA Section 3 at one corner. Returns (ok, a_kappa, g_kappa, psi, phi_kappa)."""
    A, B, C, T, m = CORNERS[name]
    fx = name[1] == "E"
    fy = name[0] == "N"

    def fr(r):
        x, y, th = cfg[r]
        if fx:
            x, th = -x, -th
        if fy:
            y, th = -y, -th
        return x, y, th

    bx, by, bth = fr(B)
    beta = red(bth)
    e = (math.cos(beta), math.sin(beta))
    f = (-math.sin(beta), math.cos(beta))
    p = (bx + (e[0] + f[0]) / 2, by + (e[1] + f[1]) / 2)
    ax, ay, ath = fr(A)
    beta_a = red(ath)
    gam = beta - beta_a
    zx, zy, zth = fr(15)
    phi = red(zth - math.pi / 4)
    tx, ty, tth = fr(T)
    psi = red(tth - math.pi / 4)
    w0 = (1 / SQ2, 1 / SQ2)
    w0p = (-1 / SQ2, 1 / SQ2)
    a_k = (p[0] - zx) * w0p[0] + (p[1] - zy) * w0p[1]
    ok = 0 < a_k < (math.cos(phi) - abs(math.sin(phi))) / 2
    ok = ok and abs((p[0] - tx) * w0p[0] + (p[1] - ty) * w0p[1]) < (math.cos(psi) - abs(math.sin(psi))) / 2
    et = (math.cos(math.pi / 4 + psi), math.sin(math.pi / 4 + psi))
    ez = (math.cos(math.pi / 4 + phi), math.sin(math.pi / 4 + phi))
    r_t = ((tx - p[0]) * et[0] + (ty - p[1]) * et[1]) / math.cos(psi)
    r_z = ((zx - p[0]) * ez[0] + (zy - p[1]) * ez[1]) / math.cos(phi)
    ok = ok and 0 < r_t < r_z
    # (H2): s in (0,1), |d + 1/2 - s| < w, base + (1/2 - s) sin(gam) > 0
    d = (bx - ax) * e[0] + (by - ay) * e[1]
    w = (math.cos(gam) - abs(math.sin(gam))) / 2
    lo, hi = max(0.0, d + 0.5 - w), min(1.0, d + 0.5 + w)
    base = (bx - ax) * (-math.sin(beta_a)) + (by - ay) * math.cos(beta_a)
    sg = math.sin(gam)
    if sg > 0:
        hi = min(hi, 0.5 + base / sg)
    elif sg < 0:
        lo = max(lo, 0.5 + base / sg)
    elif base <= 0:
        ok = False
    ok = ok and lo < hi
    if C is not None:
        cx, cy, cth = fr(C)
        beta_c = red(cth)
        gam2 = beta - beta_c
        d2 = (bx - cx) * f[0] + (by - cy) * f[1]
        w2 = (math.cos(gam2) - abs(math.sin(gam2))) / 2
        lo2, hi2 = max(0.0, d2 + 0.5 - w2), min(1.0, d2 + 0.5 + w2)
        base2 = (bx - cx) * math.cos(beta_c) + (by - cy) * math.sin(beta_c)
        sg2 = math.sin(gam2)
        # base2 - (1/2 - s') sg2 > 0
        if sg2 > 0:
            lo2 = max(lo2, 0.5 - base2 / sg2)
        elif sg2 < 0:
            hi2 = min(hi2, 0.5 - base2 / sg2)
        elif base2 <= 0:
            ok = False
        ok = ok and lo2 < hi2
    else:
        lo2, hi2 = 0.0, 1.0
    # (G): sup over the admissible parameters of sin(beta) (s - s')
    sb = math.sin(beta)
    best = sb * (hi - lo2) if sb > 0 else (sb * (lo - hi2) if sb < 0 else 0.0)
    g = best - (m + 2) * (1 - math.cos(beta))
    ok = ok and (g > 0 or beta == 0.0)
    return bool(ok), a_k, max(g, 0.0), psi, phi


def lemma_slack(cfg):
    """(all hypotheses hold, least of side - RHS over the two diagonal pairs, side - U)."""
    data = {n: corner_data(cfg, n) for n in CORNERS}
    ok = all(v[0] for v in data.values())
    side = side_of(cfg)[0]
    worst = 1e9
    for k1, k2 in (("SW", "NE"), ("SE", "NW")):
        _, a1, g1, psi1, phi1 = data[k1]
        _, a2, g2, psi2, phi2 = data[k2]
        rhs = 3.5 + (1 / math.cos(phi1) + 1 / math.cos(psi1) + 1 / math.cos(psi2)
                     + (a1 + a2) * math.tan(phi1)) / SQ2 + (g1 + g2) / 2
        worst = min(worst, side - rhs)
    return ok, worst, side - U_F


def disjoint(cfg, pairs=PAIRS) -> bool:
    return all(sat_gap(cfg[i], cfg[j]) >= 0 for i, j in pairs)


ALL_PAIRS = tuple((ROLES[i], ROLES[j]) for i in range(15) for j in range(i + 1, 15))


def push_apart(cfg, pairs, sweeps: int = 4000) -> bool:
    """Resolve overlaps of the listed pairs by moving both squares apart along the edge
    direction of least penetration. Returns True when no listed pair overlaps."""
    for _ in range(sweeps):
        moved = False
        for i, j in pairs:
            a, b = cfg[i], cfg[j]
            dx, dy = a[0] - b[0], a[1] - b[1]
            best = None
            for th in (a[2], b[2]):
                for k in range(2):
                    ang = th + k * math.pi / 2
                    nx, ny = math.cos(ang), math.sin(ang)
                    ra = (abs(math.cos(a[2] - ang)) + abs(math.sin(a[2] - ang))) / 2
                    rb = (abs(math.cos(b[2] - ang)) + abs(math.sin(b[2] - ang))) / 2
                    proj = nx * dx + ny * dy
                    g = abs(proj) - ra - rb
                    if best is None or g > best[0]:
                        best = (g, nx if proj >= 0 else -nx, ny if proj >= 0 else -ny)
            if best[0] < 0:
                d = -best[0] / 2 + 1e-13
                a[0] += best[1] * d
                a[1] += best[2] * d
                b[0] -= best[1] * d
                b[1] -= best[2] * d
                moved = True
        if not moved:
            return True
    return False


def start_config(rng: random.Random, rot: float, spread: float):
    cat = catalogue_exact()
    cfg = {}
    cx = cy = U_F / 2
    for r in ROLES:
        x, y, a = cat[r]
        x, y = float(x), float(y)
        if r in SLIDE:
            t = rng.uniform(0, SLIDE_MAX[r])
            x += t * SLIDE[r][0]
            y += t * SLIDE[r][1]
        th = (math.pi / 4 if a == 45 else 0.0) + rng.uniform(-rot, rot)
        cfg[r] = [cx + (x - cx) * (1 + spread), cy + (y - cy) * (1 + spread), th]
    return cfg


def compact(cfg, rng: random.Random, moves: int, need_hyp: bool, track: dict, pairs=PAIRS) -> None:
    def spread_of(c):
        return sum((c[r][0] - U_F / 2) ** 2 + (c[r][1] - U_F / 2) ** 2 for r in ROLES)

    def obj(c):
        return side_of(c)[0] + 1e-3 * spread_of(c)

    cur = obj(cfg)
    step = 0.05
    acc = 0
    for it in range(moves):
        r = rng.choice(ROLES)
        old = list(cfg[r])
        cfg[r][0] += rng.gauss(0, step)
        cfg[r][1] += rng.gauss(0, step)
        if rng.random() < 0.2:
            cfg[r][2] += rng.gauss(0, step * 0.3)
        new = obj(cfg)
        good = new <= cur and disjoint(cfg, pairs)
        if good and need_hyp:
            good = lemma_slack(cfg)[0]
        if good:
            cur = new
            acc += 1
            if acc % 200 == 0:
                record(cfg, track, need_hyp)
        else:
            cfg[r] = old
        if (it + 1) % (moves // 8) == 0:
            step *= 0.5
    record(cfg, track, need_hyp)


def record(cfg, track: dict, need_hyp: bool) -> None:
    ok, slack, over = lemma_slack(cfg)
    track["evaluations"] += 1
    track["least_side_minus_U"] = min(track["least_side_minus_U"], over)
    if ok:
        track["with_hypotheses"] += 1
        track["least_slack"] = min(track["least_slack"], slack)
        track["least_side_minus_U_with_hypotheses"] = min(track["least_side_minus_U_with_hypotheses"], over)
        if slack < -1e-9 or over < -1e-9:
            track["candidates"].append({r: list(cfg[r]) for r in ROLES})


def leaf_agrees(cfg) -> tuple[bool, bool]:
    """(float hypotheses hold, r1114_leaf verifies all eight statements on the point)."""
    doms = {}
    for r in ROLES:
        x, y, th = cfg[r]
        xi, yi = leaf.Iv.of(F(x)), leaf.Iv.of(F(y))
        dev = th - (math.pi / 4 if r in TILTED else 0.0)
        c, s = F(math.cos(dev)), F(math.sin(dev))
        pad = F(1, 10 ** 12)
        e = (leaf.Iv(leaf.Iv.of(c - pad).lo, leaf.Iv.of(c + pad).hi),
             leaf.Iv(leaf.Iv.of(s - pad).lo, leaf.Iv.of(s + pad).hi))
        doms[r] = {"x": xi, "y": yi, "s": xi + yi, "d": yi - xi, "ang": leaf.Ang(e, e)}
    mine = all(leaf.statement(doms, k, g, (0, 0, 0), F(1, 10 ** 6))["ok"]
               for k in range(4) for g in (1, 2))
    return lemma_slack(cfg)[0], mine


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--coords", type=Path)
    ap.add_argument("--samples", type=int, default=40)
    ap.add_argument("--moves", type=int, default=6000)
    ap.add_argument("--seed", type=int, default=1114)
    args = ap.parse_args()
    report: dict = {"part_a": part_a(args.coords)}
    rng = random.Random(args.seed)

    def fresh():
        return {"evaluations": 0, "with_hypotheses": 0, "least_slack": 1e9,
                "least_side_minus_U": 1e9, "least_side_minus_U_with_hypotheses": 1e9,
                "candidates": []}

    # the catalogue itself, in floats
    cat = {r: [float(v[0]), float(v[1]), math.pi / 4 if v[2] == 45 else 0.0]
           for r, v in catalogue_exact().items()}
    ok, slack, over = lemma_slack(cat)
    report["catalogue_float"] = {"hypotheses": ok, "side_minus_rhs": slack, "side_minus_U": over}
    tb = fresh()
    combos = {"both": 0, "lemma_only": 0, "leaf_only": 0, "neither": 0}

    def tally(cfg):
        a, b = leaf_agrees(cfg)
        combos["both" if a and b else "lemma_only" if a else "leaf_only" if b else "neither"] += 1

    started = 0
    for n in range(args.samples):
        # half of the samples start spread out, half start from overlaps pushed apart
        if n % 2 == 0:
            cfg = start_config(rng, 0.03, 0.06)
        else:
            cfg = start_config(rng, rng.choice((0.005, 0.02, 0.04)), 0.0)
            if not push_apart(cfg, PAIRS):
                continue
        if not (disjoint(cfg) and lemma_slack(cfg)[0]):
            continue
        started += 1
        record(cfg, tb, True)
        tally(cfg)
        compact(cfg, rng, args.moves, True, tb)
        tally(cfg)
    tb["samples_started"] = started
    report["part_b_with_hypotheses"] = tb
    tk = fresh()
    for _ in range(max(1, args.samples // 2)):
        cfg = start_config(rng, 0.04, 0.0)
        if not push_apart(cfg, ALL_PAIRS):
            continue
        compact(cfg, rng, args.moves, False, tk, ALL_PAIRS)
        tally(cfg)
    report["K11_without_hypotheses"] = {k: v for k, v in tk.items() if k != "candidates"}
    report["part_c_leaf_against_lemma"] = combos
    bad = (not report["part_a"]["ok"]) or tb["candidates"] or tb["least_slack"] < -1e-9 \
        or combos["leaf_only"]
    report["verdict"] = "NO_COUNTEREXAMPLE_FOUND" if not bad else "ATTENTION"
    args.out.write_text(json.dumps(report, indent=1, sort_keys=True) + "\n")
    sys.stdout.write(f"{report['verdict']} part_a={report['part_a']['ok']} "
                     f"least_slack={tb['least_slack']:.3e} least_side_minus_U={tb['least_side_minus_U_with_hypotheses']:.3e} "
                     f"K11_least_side_minus_U={tk['least_side_minus_U']:.3e} "
                     f"leaf_vs_lemma={combos}\n")
    return 0 if not bad else 1


if __name__ == "__main__":
    sys.exit(main())
