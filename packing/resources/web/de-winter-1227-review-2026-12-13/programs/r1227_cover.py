"""Lane r1227: exact point-cover certificates for unit squares in [0, B]^2 (clean room).

Claim decided for a mark set M: every closed square of side 1, at every orientation,
contained in the closed board [0, B]^2, contains a point of M.  Orientations are
theta in [0, pi/2] (all of them modulo a quarter turn), parametrized by
t = tan(theta/2) in [0, 1], so that cos and sin are rational for rational t.

Two certified methods, written from the mathematics (see plan.md, part B):

* Row chords (`chord_ok`), for angles near an axis.  A line parallel to the x-axis at
  distance d <= r = (c + s)/2 - cs from the centre meets the closed tile in a chord of
  length >= 1.  A chord of length >= 1 inside [0, B] contains a mark of any row whose
  sorted abscissae x_1 < ... < x_m satisfy x_1 <= 1, x_m >= B - 1 and gaps <= 1.  So the
  tile is covered when such a row lies within r of the centre's ordinate; on a t-interval
  where c + s is monotone, r is bounded below and h = (c + s)/2 below by endpoint values.
* Midpoint frame (`midpoint_ok`), elsewhere.  On [t0, t1] every tile contains the square
  of half-side 1/(2(1 + (t1 - t0))) concentric with it in the frame of the midpoint
  parameter (the angle moves by at most t1 - t0 from the midpoint angle, and
  cos a + sin a <= 1 + a).  The centres lie in [hmin, B - hmin]^2, hmin the least
  endpoint value of (c + s)/2 (concave on [0, pi/2]).  That square board, in the midpoint
  frame, must lie in the union of the shrunken axis-parallel boxes about the marks:
  checked on closed strips between all vertex and box abscissae.

An exact single-angle test (`exact_angle_cover`) decides coverage at one rational t with
no shrinking, and returns an exact uncovered centre when there is one; it decides that
angle only and is used for controls and probes.

Usage:
  python3 -I r1227_cover.py base OUT.json
  python3 -I r1227_cover.py sets OUT.json MOVES.txt RACKS.txt...   (probe: sampled angles)
"""

from __future__ import annotations

import json
import sys
import time
from fractions import Fraction as Q

B5 = Q(5)


def red_marks() -> list[tuple[Q, Q]]:
    rows = [Q(9, 10), Q(17, 10), Q(25, 10), Q(33, 10), Q(41, 10)]
    pts = []
    for i, y in enumerate(rows):
        xs = [Q(1), Q(2), Q(3), Q(4)] if i % 2 == 0 else [Q(1, 2), Q(3, 2), Q(5, 2), Q(7, 2), Q(9, 2)]
        pts.extend((x, y) for x in xs)
    pts.sort()
    return pts


def quarter(p):
    return (B5 - p[1], p[0])


def cs(t: Q) -> tuple[Q, Q]:
    d = 1 + t * t
    return ((1 - t * t) / d, (2 * t) / d)


def wsum(t: Q) -> Q:
    c, s = cs(t)
    return c + s


def below_tstar(t: Q) -> bool:
    """t <= sqrt(2) - 1, exactly (the positive root of t^2 + 2t - 1)."""
    return t * t + 2 * t - 1 <= 0


def above_tstar(t: Q) -> bool:
    return t * t + 2 * t - 1 >= 0


# ---------------------------------------------------------------------------
# Row chords


def chord_rows(marks, board=B5):
    rows = {}
    for x, y in marks:
        rows.setdefault(y, []).append(x)
    good = []
    for y, xs in rows.items():
        xs = sorted(xs)
        if xs[0] <= 1 and xs[-1] >= board - 1 and all(b - a <= 1 for a, b in zip(xs, xs[1:])):
            good.append(y)
    return sorted(good)


def intervals_cover(lo: Q, hi: Q, ivs: list[tuple[Q, Q]]) -> bool:
    """[lo, hi] is contained in the union of closed intervals ivs."""
    if lo > hi:
        return True
    cur = lo
    for a, b in sorted(ivs):
        if a > cur:
            return False
        if b >= cur:
            cur = b
            if cur >= hi:
                return True
    return cur >= hi


def chord_ok(t0: Q, t1: Q, marks, board=B5):
    """Row-chord certificate on [t0, t1]; c + s must be monotone there."""
    if below_tstar(t1):
        wmin, wmax = wsum(t0), wsum(t1)
    elif above_tstar(t0):
        wmin, wmax = wsum(t1), wsum(t0)
    else:
        return False, "interval straddles pi/4"
    rmin = (-wmax * wmax + wmax + 1) / 2  # r = (w - (w^2 - 1))/2, decreasing for w >= 1/2
    hmin = wmin / 2
    if rmin <= 0:
        return False, "no chord radius"
    rows = chord_rows(marks, board)
    ivs = [(y - rmin, y + rmin) for y in rows]
    ok = intervals_cover(hmin, board - hmin, ivs)
    return ok, {"rmin": str(rmin), "hmin": str(hmin), "rows": [str(y) for y in rows]}


# ---------------------------------------------------------------------------
# Strip coverage of a convex polygon by axis-parallel boxes


def poly_vrange(poly, u):
    vals = []
    n = len(poly)
    for i in range(n):
        (u1, v1), (u2, v2) = poly[i], poly[(i + 1) % n]
        if u1 == u2:
            if u == u1:
                vals.extend([v1, v2])
            continue
        lo, hi = (u1, u2) if u1 < u2 else (u2, u1)
        if lo <= u <= hi:
            vals.append(v1 + (v2 - v1) * (u - u1) / (u2 - u1))
    if not vals:
        return None
    return min(vals), max(vals)


def strips_cover(poly, boxes, want_witness=False):
    """Convex polygon (vertex list) inside union of boxes (ulo, uhi, vlo, vhi)?

    Returns (True, None) or (False, witness-or-None).  The witness, when asked, is a
    point of the polygon in no box (exact)."""
    us = [p[0] for p in poly]
    umin, umax = min(us), max(us)
    br = {umin, umax}
    for b in boxes:
        for u in (b[0], b[1]):
            if umin < u < umax:
                br.add(u)
    for p in poly:
        br.add(p[0])
    br = sorted(br)
    if len(br) == 1:
        br = [br[0], br[0]]
    for ua, ub in zip(br, br[1:]):
        ra, rb = poly_vrange(poly, ua), poly_vrange(poly, ub)
        if ra is None or rb is None:
            continue
        vlo, vhi = min(ra[0], rb[0]), max(ra[1], rb[1])
        act = [(b[2], b[3]) for b in boxes if b[0] <= ua and b[1] >= ub]
        if not intervals_cover(vlo, vhi, act):
            wit = None
            if want_witness:
                um = (ua + ub) / 2
                r = poly_vrange(poly, um)
                act_m = [(b[2], b[3]) for b in boxes if b[0] <= um <= b[1]]
                wit = gap_point(r[0], r[1], act_m)
                wit = None if wit is None else (um, wit)
            return False, wit
    return True, None


def gap_point(lo, hi, ivs):
    """A point of [lo, hi] in none of the closed intervals, or None."""
    cands = [lo, hi]
    ivs = sorted(ivs)
    for a, b in ivs:
        cands.extend([a, b])
    cands = sorted(set(c for c in cands if lo <= c <= hi))
    pts = list(cands)
    for a, b in zip(cands, cands[1:]):
        pts.append((a + b) / 2)
    for p in sorted(pts):
        if all(not (a <= p <= b) for a, b in ivs):
            return p
    return None


# ---------------------------------------------------------------------------
# Midpoint-frame certificate


def frame(t):
    c, s = cs(t)
    return c, s


def to_frame(c, s, p):
    return (c * p[0] + s * p[1], -s * p[0] + c * p[1])


def midpoint_ok(t0: Q, t1: Q, marks, side=Q(1), board=B5):
    tm = (t0 + t1) / 2
    c, s = frame(tm)
    delta = t1 - t0
    rho = (side / 2) / (1 + delta)
    hmin = side * min(wsum(t0), wsum(t1)) / 2
    lo, hi = hmin, board - hmin
    if lo > hi:
        return True
    poly = [to_frame(c, s, p) for p in ((lo, lo), (hi, lo), (hi, hi), (lo, hi))]
    boxes = []
    for p in marks:
        u, v = to_frame(c, s, p)
        boxes.append((u - rho, u + rho, v - rho, v + rho))
    ok, _ = strips_cover(poly, boxes)
    return ok


def exact_angle_cover(t: Q, marks, side=Q(1), board=B5):
    """Coverage at exactly the orientation of t; returns (ok, witness centre or None)."""
    c, s = frame(t)
    h = side * (c + s) / 2
    lo, hi = h, board - h
    if lo > hi:
        return True, None
    poly = [to_frame(c, s, p) for p in ((lo, lo), (hi, lo), (hi, hi), (lo, hi))]
    half = side / 2
    boxes = []
    for p in marks:
        u, v = to_frame(c, s, p)
        boxes.append((u - half, u + half, v - half, v + half))
    ok, wit = strips_cover(poly, boxes, want_witness=True)
    if ok:
        return True, None
    if wit is None:
        return False, None
    # back to board coordinates: x = c u - s v, y = s u + c v
    u, v = wit
    centre = (c * u - s * v, s * u + c * v)
    return False, centre


def witness_valid(centre, t, marks, side=Q(1), board=B5):
    """The square at centre, orientation t, lies in the board and contains no mark."""
    c, s = frame(t)
    h = side * (c + s) / 2
    if not (h <= centre[0] <= board - h and h <= centre[1] <= board - h):
        return False
    for p in marks:
        dx, dy = p[0] - centre[0], p[1] - centre[1]
        a, b = c * dx + s * dy, -s * dx + c * dy
        if abs(a) <= side / 2 and abs(b) <= side / 2:
            return False
    return True


# ---------------------------------------------------------------------------
# Whole-range certificate


def certify(marks, board=B5, coarse=64, maxdepth=12, chord_t=(Q(97, 1024), Q(847, 1024))):
    """Certify the cover for t in [0, 1]; returns a record."""
    tA, tB = chord_t
    rec = {"chord_low": None, "chord_high": None, "middle_leaves": 0, "middle_failed": [], "max_depth_used": 0}
    ok_lo, info_lo = chord_ok(Q(0), tA, marks, board)
    ok_hi, info_hi = chord_ok(tB, Q(1), marks, board)
    rec["chord_low"] = {"interval": [str(Q(0)), str(tA)], "ok": ok_lo, "info": info_lo}
    rec["chord_high"] = {"interval": [str(tB), "1"], "ok": ok_hi, "info": info_hi}
    stack = []
    n = coarse
    for i in range(n):
        a = tA + (tB - tA) * i / n
        b = tA + (tB - tA) * (i + 1) / n
        stack.append((a, b, 0))
    leaves = 0
    failed = []
    maxd = 0
    while stack:
        a, b, dpt = stack.pop()
        if midpoint_ok(a, b, marks, board=board):
            leaves += 1
            maxd = max(maxd, dpt)
        elif dpt < maxdepth:
            m = (a + b) / 2
            stack.append((a, m, dpt + 1))
            stack.append((m, b, dpt + 1))
        else:
            failed.append([str(a), str(b)])
    rec["middle_leaves"] = leaves
    rec["middle_failed"] = failed
    rec["max_depth_used"] = maxd
    rec["covered"] = bool(ok_lo and ok_hi and not failed)
    return rec


def read_sets(moves_path, rack_paths):
    """Point sets of the source's auxiliary files (as data): each move replaces one base
    mark by a displaced point; each rack line is a whole set.  Millionths."""
    sets = []
    base = None
    with open(moves_path) as fh:
        lines = [ln.split() for ln in fh if ln.strip()]
    head = lines[0]
    nmarks, side_m = int(head[0]), int(head[1])
    base = []
    moves = []
    for ln in lines[1:]:
        a = list(map(int, ln))
        p = (Q(a[0], 10**6), Q(a[1], 10**6))
        base.append(p)
        k = a[2]
        for j in range(k):
            moves.append((len(base) - 1, (Q(a[3 + 2 * j], 10**6), Q(a[4 + 2 * j], 10**6))))
    assert len(base) == nmarks and side_m == 5 * 10**6
    sets.append(("base", base))
    for idx, q in moves:
        s = list(base)
        s[idx] = q
        sets.append((f"move:{idx}:{q[0]},{q[1]}", s))
    for rp in rack_paths:
        with open(rp) as fh:
            rl = [ln.split() for ln in fh if ln.strip()]
        i = 0
        while i < len(rl):
            side_r, count = int(rl[i][0]), int(rl[i][1])
            assert side_r == 5 * 10**6
            for j in range(count):
                a = list(map(int, rl[i + 1 + j]))
                n = a[0]
                pts = [(Q(a[1 + 2 * k], 10**6), Q(a[2 + 2 * k], 10**6)) for k in range(n)]
                sets.append((f"rack:{rp.rsplit('/', 1)[-1]}:{j}", pts))
            i += 1 + count
    return sets


def main(argv: list[str]) -> int:
    mode, out = argv[1], argv[2]
    t_start = time.process_time()
    if mode == "base":
        red = red_marks()
        blue = [quarter(p) for p in red]
        res = {"red": [[str(x), str(y)] for x, y in red]}
        # blue is the exact quarter-turn of red, and the quarter-turn maps the board to itself
        res["blue_is_quarter_turn_of_red"] = blue == [quarter(p) for p in red_marks()]
        res["red_certificate"] = certify(red)
        # blue directly on the middle range (the chord rows of blue are columns)
        rb = certify(blue)
        res["blue_middle_direct"] = {k: rb[k] for k in ("middle_leaves", "middle_failed", "max_depth_used")}
        res["covered_red"] = res["red_certificate"]["covered"]
        res["covered_blue"] = res["covered_red"] and res["blue_is_quarter_turn_of_red"]
        res["cpu_seconds"] = round(time.process_time() - t_start, 1)
        with open(out, "w") as fh:
            json.dump(res, fh, indent=1, sort_keys=True)
        rc = res["red_certificate"]
        print(
            f"COVER base red covered={res['covered_red']} chord_low={rc['chord_low']['ok']} "
            f"chord_high={rc['chord_high']['ok']} middle_leaves={rc['middle_leaves']} "
            f"failed={len(rc['middle_failed'])} depth={rc['max_depth_used']} "
            f"blue_quarter={res['blue_is_quarter_turn_of_red']} blue_middle_failed={len(rb['middle_failed'])} "
            f"cpu={res['cpu_seconds']}s"
        )
        return 0 if res["covered_red"] else 1
    if mode == "sets":
        moves, racks = argv[3], argv[4:]
        sets = read_sets(moves, racks)
        nsamp = 256
        rows = []
        for name, pts in sets:
            bad = []
            for k in range(nsamp + 1):
                t = Q(k, nsamp)
                ok, wit = exact_angle_cover(t, pts)
                if not ok:
                    bad.append({"t": str(t), "witness": None if wit is None else [str(wit[0]), str(wit[1])],
                                "witness_valid": None if wit is None else witness_valid(wit, t, pts)})
            # also the quarter-turned set at the same angles
            qpts = [quarter(p) for p in pts]
            qbad = 0
            for k in range(nsamp + 1):
                ok, _ = exact_angle_cover(Q(k, nsamp), qpts)
                qbad += 0 if ok else 1
            rows.append({"set": name, "points": len(pts), "angles": nsamp + 1, "uncovered_angles": len(bad),
                         "first_failures": bad[:3], "quarter_turn_uncovered_angles": qbad})
        res = {"sets": len(rows), "sample": f"t = k/{nsamp}, k = 0..{nsamp}", "rows": rows,
               "sets_with_failures": [r["set"] for r in rows if r["uncovered_angles"] or r["quarter_turn_uncovered_angles"]],
               "cpu_seconds": round(time.process_time() - t_start, 1)}
        with open(out, "w") as fh:
            json.dump(res, fh, indent=1, sort_keys=True)
        print(f"COVER-SAMPLE sets={len(rows)} angles={nsamp + 1} sets_with_failures={len(res['sets_with_failures'])} cpu={res['cpu_seconds']}s")
        return 0
    raise SystemExit("mode is base or sets")


if __name__ == "__main__":
    sys.exit(main(sys.argv))
