"""Lane r1227: the five-tile path lemma, checked on enclosures (clean room).

Written from `Paths.md` and pages 7-8 of the proof PDF, and from the enclosure layout
read as data (header `g m side`; per tile one inner-polygon line, then g outer centre-
polygon lines, each `k x1 y1 ... xk yk` (k vertices) in millionths of [0, 5]^2; an empty line is
`0`).  Bin k has t = tan(theta/2) in [k/g, (k + 1)/g]; the signed slope from the nearest
axis is tan(theta) below pi/4 and -cot(theta) above; only its absolute bound is used.

A path record is [axis, M, sign, arm1, arm2]: the five tiles arm1 + arm2 in increasing
order along `axis` (0: x, 1: y); `M` the row boundary in the other coordinate T; sign +1
puts arm1 on the lower side (T = M - 1/2 + Y) and arm2 on the upper (T = M + 1/2 - Y),
sign -1 the reverse.  The switch pair is the last tile of arm1 and the first of arm2.

The lemma (as this lane re-derived it): if every step is separated by a forward
longitudinal edge normal, each arm has a slope bound e (its tiles and the switch partner)
with G(e) = (1 - 3e/2 - e^2/2)/(1 + e^2)^2 > 0, the range of Y on each arm is at most
G(e), and every tile has F(z)/2 <= Y <= 1 - F(z)/2 (F(z) = sqrt(1 + z^2) - 1), then the
sum of the wall and step inequalities is contradicted.  Checks, all exact:

* step forcing, per pair of live bins: forward (x_- > a y_+) and transverse separation
  impossible (max over u in [0, a] of (y_+ + u x_+)^2 - (1 + u^2) <= 0);
* the upper test Y_max <= 1 - zmax^2/4 per bin (F/2 <= z^2/4);
* a lower test per bin: Y_min >= zmax^2/4, or the line through the centre: d = M - 1
  (lower arm) or 4 - M (upper arm) other tiles whose guaranteed chord interval (radius
  (c + s)/2 - cs at the bin's worst angle, intersected over all their live bins) contains
  every possible longitudinal coordinate of the tile in this bin, and whose centres are at
  least 0.208 farther toward the wall in every live bin; or the perpendicular arm: a
  chain of d other tiles from that wall to the tile, every step forced along the chain,
  e <= 0.44 over the chain (the tile in this bin), G(e) > 0, the chain's transverse range
  at most G(e), and U = max |W_tile - W_i| <= 1/2 - zmax^2/4.  Re-derived here: the excess
  of the distance from the wall over d + 1/2 is more than f(a) + F(p) - U p, which is at
  least F(a)/2 when a <= c/2 and U <= c/2 (c = (1 + a^2)^(-1/2)).

Usage: python3 -I r1227_paths.py DECISIONS.json ENCLOSURE_DIR OUT.json [--mutate KIND]
"""

from __future__ import annotations

import json
import os
import sys
import time
from fractions import Fraction as Q

MILLION = 10**6
RHO_DIAG = Q(207106, MILLION)  # <= (sqrt 2 - 1)/2 = 0.2071067...
FARTHER = Q(208, 1000)  # > 1/sqrt 2 - 1/2 = 0.2071067...


def read_enclosure(path):
    with open(path) as fh:
        lines = fh.read().split("\n")
    head = lines[0].split()
    g, m, side = int(head[0]), int(head[1]), int(head[2])
    if side != 5 * MILLION:
        raise ValueError("unexpected side")
    tiles = []
    i = 1

    def poly(line):
        a = list(map(int, line.split()))
        if 2 * a[0] != len(a) - 1:
            raise ValueError("bad polygon line")
        return [(Q(a[1 + 2 * k], MILLION), Q(a[2 + 2 * k], MILLION)) for k in range(a[0])]

    while i < len(lines) and lines[i].strip():
        inner = poly(lines[i])
        bins = [poly(lines[i + 1 + k]) for k in range(g)]
        tiles.append({"inner": inner, "bins": bins})
        i += 1 + g
    if any(ln.strip() for ln in lines[i:]):
        raise ValueError("trailing data")
    return g, m, tiles


def below_tstar(t):
    return t * t + 2 * t - 1 <= 0


def above_tstar(t):
    return t * t + 2 * t - 1 >= 0


def zmax_bin(k, g):
    t0, t1 = Q(k, g), Q(k + 1, g)
    if below_tstar(t1):
        return 2 * t1 / (1 - t1 * t1)
    if above_tstar(t0):
        return (1 - t0 * t0) / (2 * t0)
    return Q(1)


def wsum(t):
    d = 1 + t * t
    return (1 - t * t + 2 * t) / d


def rho_min_bin(k, g):
    t0, t1 = Q(k, g), Q(k + 1, g)
    if below_tstar(t1):
        w = wsum(t1)
    elif above_tstar(t0):
        w = wsum(t0)
    else:
        return RHO_DIAG
    return (-w * w + w + 1) / 2


def G(e):
    return (1 - Q(3, 2) * e - e * e / 2) / (1 + e * e) ** 2


def quad_ok(xp, yp, a):
    """max over u in [0, a] of (yp + u xp)^2 - (1 + u^2) <= 0."""
    A, Bc, C = xp * xp - 1, 2 * xp * yp, yp * yp - 1

    def f(u):
        return A * u * u + Bc * u + C

    cands = [Q(0), a]
    if A < 0:
        us = -Bc / (2 * A)
        if 0 <= us <= a:
            cands.append(us)
    return max(f(u) for u in cands) <= 0


class Box:
    __slots__ = ("lmin", "lmax", "tmin", "tmax")

    def __init__(self, pts, axis):
        ls = [p[axis] for p in pts]
        ts = [p[1 - axis] for p in pts]
        self.lmin, self.lmax, self.tmin, self.tmax = min(ls), max(ls), min(ts), max(ts)


def check_path(rec, g, tiles, cache):
    axis, M, sign, arm1, arm2 = rec
    out = {"record": rec, "ok": False, "reasons": []}
    path = list(arm1) + list(arm2)
    if len(path) != 5 or len(set(path)) != 5 or not arm1 or not arm2 or axis not in (0, 1) or sign not in (1, -1):
        out["reasons"].append("malformed record")
        return out
    if not (1 <= M <= 4):
        out["reasons"].append("M out of range")
        return out
    boxes = {}
    live = {}
    for j in range(len(tiles)):
        live[j] = [k for k in range(g) if tiles[j]["bins"][k]]
        boxes[j] = {k: Box(tiles[j]["bins"][k], axis) for k in live[j]}
    for j in path:
        if not live[j]:
            out["reasons"].append(f"tile {j} has no live bin")
            return out
    zm = {k: cache.setdefault(("z", k, g), zmax_bin(k, g)) for k in range(g)}
    # steps
    steps = []
    nsw = len(arm1) - 1
    for i in range(4):
        a_t, b_t = path[i], path[i + 1]
        fwd = True
        trans = True
        worst_fwd = None
        for ka in live[a_t]:
            A = boxes[a_t][ka]
            for kb in live[b_t]:
                Bx = boxes[b_t][kb]
                xm = Bx.lmin - A.lmax
                xp = Bx.lmax - A.lmin
                yp = max(abs(Bx.tmax - A.tmin), abs(A.tmax - Bx.tmin))
                a = max(zm[ka], zm[kb])
                if not xm > a * yp:
                    fwd = False
                    worst_fwd = [ka, kb, float(xm), float(a * yp)]
                if xm <= 0 or not quad_ok(xp, yp, a):
                    trans = False
        steps.append({"pair": [a_t, b_t], "switch": i == nsw, "forward": fwd, "transverse_impossible": trans,
                      "worst_forward": worst_fwd})
    out["steps"] = steps
    # Y transforms
    def Ybounds(j, k, lower):
        bx = boxes[j][k]
        if lower:
            return bx.tmin - (M - Q(1, 2)), bx.tmax - (M - Q(1, 2))
        return (M + Q(1, 2)) - bx.tmax, (M + Q(1, 2)) - bx.tmin

    arm1_lower = sign == 1
    arms = [(list(arm1), arm1_lower, path[nsw + 1]), (list(arm2), not arm1_lower, path[nsw])]
    arm_res = []
    tile_res = {}
    for arm, lower, partner in arms:
        e = max([zm[k] for j in arm for k in live[j]] + [zm[k] for k in live[partner]])
        ge = G(e)
        ymins = [Ybounds(j, k, lower)[0] for j in arm for k in live[j]]
        ymaxs = [Ybounds(j, k, lower)[1] for j in arm for k in live[j]]
        rng = max(ymaxs) - min(ymins)
        arm_ok = ge > 0 and rng <= ge
        arm_res.append({"tiles": arm, "lower": lower, "e": str(e), "e_float": float(e), "G": float(ge),
                        "Y_range": float(rng), "ok": arm_ok})
        d = (M - 1) if lower else (4 - M)
        for j in arm:
            per = {"upper_fail_bins": [], "lower_by": {"first": 0, "line": 0}, "lower_fail_bins": []}
            for k in live[j]:
                ylo, yhi = Ybounds(j, k, lower)
                z2 = zm[k] * zm[k] / 4
                if not yhi <= 1 - z2:
                    per["upper_fail_bins"].append(k)
                if ylo >= z2:
                    per["lower_by"]["first"] += 1
                    continue
                if line_through_centre(j, k, lower, d, tiles, live, boxes, g, cache):
                    per["lower_by"]["line"] += 1
                    continue
                arm_chain = perpendicular_arm(j, k, lower, d, tiles, live, boxes, zm)
                if arm_chain is not None:
                    per["lower_by"]["perp"] = per["lower_by"].get("perp", 0) + 1
                    per.setdefault("perp_chains", {})[str(k)] = arm_chain
                    continue
                per["lower_fail_bins"].append(k)
            per["ok"] = not per["upper_fail_bins"] and not per["lower_fail_bins"]
            tile_res[str(j)] = per
    out["arms"] = arm_res
    out["tiles"] = tile_res
    steps_forced = all(s["forward"] and s["transverse_impossible"] for s in steps if not s["switch"])
    switch = steps[nsw]
    out["nonswitch_forced"] = steps_forced
    out["switch_forward"] = switch["forward"]
    out["switch_forced"] = switch["forward"] and switch["transverse_impossible"]
    out["hyp_ok"] = all(a["ok"] for a in arm_res) and all(t["ok"] for t in tile_res.values())
    out["ok"] = steps_forced and switch["forward"] and out["hyp_ok"]
    if not steps_forced:
        out["reasons"].append("a non-switch step is not forced")
    if not switch["forward"]:
        out["reasons"].append("switch step not forward")
    if not out["hyp_ok"]:
        out["reasons"].append("lemma hypotheses fail")
    out["switch_pair"] = sorted([path[nsw], path[nsw + 1]])
    return out


def line_through_centre(j, k, lower, d, tiles, live, boxes, g, cache):
    if d == 0:
        return True
    me = boxes[j][k]
    cnt = 0
    for o in range(len(tiles)):
        if o == j or not live[o]:
            continue
        lo = max(boxes[o][b].lmax - cache.setdefault(("r", b, g), rho_min_bin(b, g)) for b in live[o])
        hi = min(boxes[o][b].lmin + cache.setdefault(("r", b, g), rho_min_bin(b, g)) for b in live[o])
        if not (lo <= me.lmin and me.lmax <= hi):
            continue
        if lower:
            if max(boxes[o][b].tmax for b in live[o]) <= me.tmin - FARTHER:
                cnt += 1
        else:
            if min(boxes[o][b].tmin for b in live[o]) >= me.tmax + FARTHER:
                cnt += 1
        if cnt >= d:
            return True
    return False


def step_forced(bA, bB, zA, zB, toward_plus):
    """One chain step A -> B along the main path's transverse axis T (chain-longitudinal),
    chain-transverse W the main path's longitudinal axis.  Boxes hold lmin/lmax (W) and
    tmin/tmax (T).  Returns (forward, transverse_impossible)."""
    if toward_plus:
        xm, xp = bB.tmin - bA.tmax, bB.tmax - bA.tmin
    else:
        xm, xp = bA.tmin - bB.tmax, bA.tmax - bB.tmin
    yp = max(abs(bB.lmax - bA.lmin), abs(bA.lmax - bB.lmin))
    a = max(zA, zB)
    fwd = xm > a * yp
    trans = xm > 0 and quad_ok(xp, yp, a)
    return fwd, trans


def perpendicular_arm(j, k, lower, d, tiles, live, boxes, zm):
    """Chain wall -> P_1 .. P_d -> tile j (in bin k) along T; None or the chain used."""
    import itertools

    if d == 0:
        return []
    me = boxes[j][k]
    cands = []
    for o in range(len(tiles)):
        if o == j or not live[o]:
            continue
        tmin = min(boxes[o][b].tmin for b in live[o])
        tmax = max(boxes[o][b].tmax for b in live[o])
        lmin = min(boxes[o][b].lmin for b in live[o])
        lmax = max(boxes[o][b].lmax for b in live[o])
        between = tmax < me.tmin if lower else tmin > me.tmax
        near = lmax >= me.lmin - Q(1, 2) and lmin <= me.lmax + Q(1, 2)
        if between and near:
            cands.append((tmin if lower else -tmax, o))
    cands.sort()
    order = [o for _, o in cands]
    if len(order) < d:
        return None
    for combo in itertools.combinations(order, d):
        chain = list(combo)  # nearest the wall first
        ok = True
        e = zm[k]
        wmin, wmax = me.lmin, me.lmax
        U = Q(0)
        for o in chain:
            e = max([e] + [zm[b] for b in live[o]])
            wmin = min([wmin] + [boxes[o][b].lmin for b in live[o]])
            wmax = max([wmax] + [boxes[o][b].lmax for b in live[o]])
            for b in live[o]:
                U = max(U, abs(me.lmax - boxes[o][b].lmin), abs(boxes[o][b].lmax - me.lmin))
        if e > Q(44, 100) or G(e) <= 0 or wmax - wmin > G(e) or U > Q(1, 2) - zm[k] * zm[k] / 4:
            continue
        seq = chain + [j]
        for A, Bt in zip(seq, seq[1:]):
            kas = live[A]
            kbs = [k] if Bt == j else live[Bt]
            for ka in kas:
                for kb in kbs:
                    fwd, trans = step_forced(boxes[A][ka], boxes[Bt][kb], zm[ka], zm[kb], lower)
                    if not (fwd and trans):
                        ok = False
                        break
                if not ok:
                    break
            if not ok:
                break
        if ok:
            return chain
    return None


def decide_record(paths, g, tiles, cache):
    res = [check_path(p, g, tiles, cache) for p in paths]
    if len(res) == 1:
        ok = res[0]["ok"] and res[0].get("switch_forced", False)
        why = [] if ok else (res[0]["reasons"] + ([] if res[0].get("switch_forced", False) else ["single path: switch not forced"]))
    elif len(res) == 2:
        same = res[0].get("switch_pair") is not None and res[0].get("switch_pair") == res[1].get("switch_pair")
        axes = {paths[0][0], paths[1][0]} == {0, 1}
        ok = res[0]["ok"] and res[1]["ok"] and same and axes
        why = []
        if not same:
            why.append("switch pairs differ")
        if not axes:
            why.append("axes not one per direction")
        for r in res:
            why.extend(r["reasons"])
    else:
        ok, why = False, ["unexpected number of paths"]
    return ok, why, res


def mutate(tiles, rec, kind, g):
    """Controls K-P1..K-P5 (plan): return (tiles, records)."""
    import copy

    tiles = copy.deepcopy(tiles)
    recs = copy.deepcopy(rec)
    p0 = recs[0]
    axis, M, sign, arm1, arm2 = p0
    if kind == "shift":
        # one non-switch tile of the longer arm (or arm1's first) shifted 0.3 across
        arm = arm1 if len(arm1) > 1 else arm2
        j = arm[0] if arm is arm1 else arm[-1]
        for k in range(g):
            pts = tiles[j]["bins"][k]
            if axis == 0:
                tiles[j]["bins"][k] = [(x, y + Q(3, 10)) for x, y in pts]
            else:
                tiles[j]["bins"][k] = [(x + Q(3, 10), y) for x, y in pts]
    elif kind == "stretch":
        # one tile of arm1 stretched by 1/2 each way across the path in every live bin:
        # the arm's Y range then exceeds 1 > G(e)
        j = arm1[0]
        for k in range(g):
            pts = tiles[j]["bins"][k]
            if not pts:
                continue
            if axis == 0:
                tiles[j]["bins"][k] = pts + [(x, y + Q(1, 2)) for x, y in pts] + [(x, y - Q(1, 2)) for x, y in pts]
            else:
                tiles[j]["bins"][k] = pts + [(x + Q(1, 2), y) for x, y in pts] + [(x - Q(1, 2), y) for x, y in pts]
    elif kind == "drop":
        recs = [[r[0], r[1], r[2], r[3][:-1] if len(r[3]) > 1 else r[3], r[4] if len(r[3]) > 1 else r[4][1:]] for r in recs]
    elif kind == "m":
        recs = [[r[0], r[1] + 1, r[2], r[3], r[4]] for r in recs]
    elif kind == "diag":
        j = (arm1 + arm2)[0]
        widest = max((k for k in range(g) if tiles[j]["bins"][k]), key=lambda k: len(tiles[j]["bins"][k]))
        straddle = next(k for k in range(g) if not below_tstar(Q(k + 1, g)) and not above_tstar(Q(k, g)))
        tiles[j]["bins"][straddle] = list(tiles[j]["bins"][widest])
    elif kind == "swap":
        recs = [[r[0], r[1], r[2], r[4], r[3]] for r in recs]
    else:
        raise ValueError(kind)
    return tiles, recs


def main(argv):
    dec_path, enc_dir, out = argv[1], argv[2], argv[3]
    mut = argv[5] if len(argv) > 5 and argv[4] == "--mutate" else None
    t0 = time.process_time()
    with open(dec_path) as fh:
        dec = json.load(fh)
    cache = {}
    branches = {}
    steps_total = 0
    steps_ok = 0
    for key, recs in dec.items():
        concl = [s for s in recs if s[0] == "conclusion"][-1][1]
        psteps = [s for s in recs if s[0] == "path"]
        if not psteps:
            continue
        brow = {"conclusion": concl, "path_steps": []}
        for s in psteps:
            label, digest, paths = s[1], s[2], s[3]
            g, m, tiles = read_enclosure(os.path.join(enc_dir, digest))
            if mut:
                tiles, paths = mutate(tiles, paths, mut, g)
            ok, why, res = decide_record(paths, g, tiles, cache)
            steps_total += 1
            steps_ok += 1 if ok else 0
            brow["path_steps"].append({"label": label, "enclosure": digest, "decided": ok, "why_not": why,
                                       "detail": res})
        brow["all_path_steps_decided"] = all(p["decided"] for p in brow["path_steps"])
        branches[key] = brow
    path_branches = {k: v for k, v in branches.items() if v["conclusion"] == "path"}
    res = {
        "mutation": mut,
        "path_steps": steps_total,
        "path_steps_decided": steps_ok,
        "path_conclusion_branches": len(path_branches),
        "path_conclusion_branches_decided": sum(1 for v in path_branches.values() if v["all_path_steps_decided"]),
        "other_branches_with_path_steps": {k: {"conclusion": v["conclusion"], "decided": v["all_path_steps_decided"],
                                              "steps": len(v["path_steps"])}
                                          for k, v in branches.items() if v["conclusion"] != "path"},
        "branches": branches,
        "cpu_seconds": round(time.process_time() - t0, 1),
    }
    with open(out, "w") as fh:
        json.dump(res, fh, sort_keys=True, separators=(",", ":"))
    print(f"PATHS mutation={mut} steps={steps_ok}/{steps_total} path_branches={res['path_conclusion_branches_decided']}/"
          f"{res['path_conclusion_branches']} cpu={res['cpu_seconds']}s")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
