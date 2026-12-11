"""Lane r1194, part (d): the exact form against rational packings of the same count.

    python3 -I r1194_identity.py SUBJECT.minpoly.json OUT.json LABEL=PATH [LABEL=PATH ...]

A PATH ending in .cert is a certificate with a header line "n side" and one line
"x y t" a square (t the half-angle tangent); a PATH ending in .yaml.gz is a witness in
this repository's center-basis representation. Everything is exact: rationals for the
rational packing, rational enclosures (width below 2^-200) for the exact form.
"""

from __future__ import annotations

import gzip
import json
import os
import sys
import time
from fractions import Fraction
from math import isqrt

# run with -I: the directory of this file is not on the path by default
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import r1194_exact as X

TAU = Fraction(1, 10**15)


def read_cert(path):
    rows = [ln.split() for ln in open(path) if ln.strip() and not ln.startswith("#")]
    n, side = int(rows[0][0]), Fraction(rows[0][1])
    sq = []
    for x, y, t in rows[1:]:
        t = Fraction(t)
        den = 1 + t * t
        sq.append((Fraction(x), Fraction(y), (1 - t * t) / den, 2 * t / den))
    if len(sq) != n:
        raise ValueError("count mismatch in %s" % path)
    return side, sq


def read_witness_yaml(path):
    side = None
    sq = []
    mode = None
    cur = {}
    for ln in gzip.open(path, "rt"):
        s = ln.strip()
        if s.startswith("side:") and side is None:
            # after the checker freeze: only the witness's own side, the first in the file;
            # a later "side: same" belongs to the regularization note
            side = Fraction(s.split(":", 1)[1].strip().strip("'\""))
        elif s.startswith("representation:"):
            if "center-basis" not in s:
                raise ValueError("unknown representation")
        elif s == "center:":
            mode = "center"
            cur = {"center": [], "basis": []}
        elif s == "basis:":
            mode = "basis"
        elif s.startswith("- id:"):
            mode = None
        elif s.startswith("- ") and mode in ("center", "basis"):
            cur[mode].append(Fraction(s[2:].strip().strip("'\"")))
            if mode == "basis" and len(cur["basis"]) == 2:
                c, sn = cur["basis"]
                if c * c + sn * sn != 1:
                    raise ValueError("basis is not a unit vector")
                sq.append((cur["center"][0], cur["center"][1], c, sn))
                mode = None
    return side, sq


def d4(side, sq, k, flip):
    out = []
    for x, y, c, s in sq:
        if flip:
            x, c = side - x, -c
        for _ in range(k):
            x, y, c, s = side - y, x, -s, c
        out.append((x, y, c, s))
    return out


def decade(q):
    """floor(log10(q)) for a positive rational, by integers."""
    a, b = q.numerator, q.denominator
    e = len(str(a)) - len(str(b))
    if (a >= b * 10**e) if e >= 0 else (a * 10**-e >= b):
        return e
    return e - 1


def sqrt_up(q, digits=60):
    """A rational upper bound of sqrt(q)."""
    scale = 10 ** (2 * digits)
    v = -((-q.numerator * scale) // q.denominator)
    return Fraction(isqrt(v) + 1, 10**digits)


def rational_structure(side, sq):
    """Best-axis gaps of every pair and wall slacks of a rational packing, exactly."""
    n = len(sq)
    gaps = {}
    for i in range(n):
        xi, yi, ci, si = sq[i]
        for j in range(i + 1, n):
            xj, yj, cj, sj = sq[j]
            dx, dy = xj - xi, yj - yi
            dot, crs = abs(ci * cj + si * sj), abs(ci * sj - si * cj)
            thr = (1 + dot + crs) / 2
            best = None
            for ax, ay in ((ci, si), (-si, ci), (cj, sj), (-sj, cj)):
                g = abs(ax * dx + ay * dy) - thr
                if best is None or g > best:
                    best = g
            gaps[(i, j)] = best
    walls = {}
    for i, (x, y, c, s) in enumerate(sq):
        h = (abs(c) + abs(s)) / 2
        walls[(i, "L")] = x - h
        walls[(i, "R")] = side - x - h
        walls[(i, "B")] = y - h
        walls[(i, "T")] = side - y - h
    return gaps, walls


def compare(nf, emb, geo, exact_touch, exact_walls, side_enc, label, path):
    side, sq0 = read_cert(path) if path.endswith(".cert") else read_witness_yaml(path)
    n = geo.n
    if len(sq0) != n:
        raise ValueError("count mismatch")
    enc = [(emb.enclosure(x, 256), emb.enclosure(y, 256)) for x, y, _ in geo.squares]
    mids = [((a[0] + a[1]) / 2, (b[0] + b[1]) / 2) for a, b in enc]
    fr_enc = [tuple(emb.enclosure(v, 256) for v in geo.frames[c][0]) for c in range(len(geo.us))]
    best = None
    for flip in (0, 1):
        for k in range(4):
            sq = d4(side, sq0, k, flip)
            match, used, worst = [], set(), Fraction(0)
            ok = True
            for i, (mx, my) in enumerate(mids):
                dj, jj = None, None
                for j, (x, y, _, _) in enumerate(sq):
                    d = (x - mx) ** 2 + (y - my) ** 2
                    if dj is None or d < dj:
                        dj, jj = d, j
                if jj in used:
                    ok = False
                    break
                used.add(jj)
                match.append(jj)
                worst = max(worst, dj)
            if ok and (best is None or worst < best[0]):
                best = (worst, flip, k, match, sq)
    if best is None:
        return {"label": label, "bijection": False}
    _, flip, k, match, sq = best
    scale_lo, scale_hi = side / side_enc[1], side / side_enc[0]
    dist, dist_dil, ang = [], [], []
    for i in range(n):
        X_, Y_, C_, S_ = sq[match[i]]
        (xl, xh), (yl, yh) = enc[i]
        d2 = max(abs(xl - X_), abs(xh - X_)) ** 2 + max(abs(yl - Y_), abs(yh - Y_)) ** 2
        dist.append(sqrt_up(d2))
        xl2, xh2, yl2, yh2 = xl * scale_lo, xh * scale_hi, yl * scale_lo, yh * scale_hi
        d2 = max(abs(xl2 - X_), abs(xh2 - X_)) ** 2 + max(abs(yl2 - Y_), abs(yh2 - Y_)) ** 2
        dist_dil.append(sqrt_up(d2))
        (cl, ch), (sl, sh) = fr_enc[geo.cls[i]]
        # |sin| of the angle between the frames modulo a quarter turn: the smaller of
        # |cross| and |dot| of the two first frame vectors, bounded above
        cross = max(abs(cl * S_ - sh * C_), abs(ch * S_ - sl * C_), abs(cl * S_ - sl * C_), abs(ch * S_ - sh * C_))
        dot = max(abs(cl * C_ + sl * S_), abs(ch * C_ + sh * S_), abs(cl * C_ + sh * S_), abs(ch * C_ + sl * S_))
        ang.append(min(cross, dot))

    def hist(vals):
        h = {}
        for v in vals:
            key = "0" if v == 0 else "1e%+d" % decade(v)
            h[key] = h.get(key, 0) + 1
        return dict(sorted(h.items(), key=lambda kv: (kv[0] != "0", int(kv[0][2:]) if kv[0] != "0" else 0)))

    far = sorted(((dist[i], i) for i in range(n) if dist[i] > TAU), reverse=True)
    gaps, walls = rational_structure(side, sq)
    inv = {match[i]: i for i in range(n)}
    near = set()
    gap_hist = {}
    negative = 0
    for (a, b), g in gaps.items():
        if g < 0:
            negative += 1
        if g < Fraction(1, 1000):
            key = "<=0" if g <= 0 else "1e%+d" % decade(g)
            gap_hist[key] = gap_hist.get(key, 0) + 1
        if g < TAU:
            i, j = inv[a], inv[b]
            near.add((min(i, j), max(i, j)))
    exact_touch = set(exact_touch)
    near_w = {(inv[a], w) for (a, w), s in walls.items() if s < TAU}
    # the rational packing was moved by the board symmetry before its walls were read,
    # so wall names are already those of the exact form
    exact_w = set(exact_walls)
    wall_neg = sum(1 for s in walls.values() if s < 0)
    shared_gaps = sorted(gaps[tuple(sorted((match[i], match[j])))] for i, j in exact_touch)
    return {
        "label": label,
        "path": path.rsplit("/", 1)[-1],
        "rational_side": str(side),
        "bijection": True,
        "board_symmetry": {"reflect_x_first": bool(flip), "quarter_turns": k},
        "matching_is_index_identity": match == list(range(n)),
        "centre_distance": {
            "max_upper_bound": X.sci(max(dist), 8),
            "histogram_by_decade": hist(dist),
            "within_1e-15": sum(1 for d in dist if d <= TAU),
            "beyond_1e-15": [{"square": i, "distance": X.sci(d, 6)} for d, i in far[:40]],
            "beyond_1e-15_count": len(far),
        },
        "centre_distance_after_dilation_by_R_over_S": {
            "max_upper_bound": X.sci(max(dist_dil), 8),
            "histogram_by_decade": hist(dist_dil),
            "within_1e-15": sum(1 for d in dist_dil if d <= TAU),
        },
        "angle_sine_mod_quarter_turn": {"max_upper_bound": X.sci(max(ang), 8) if max(ang) else "0", "histogram_by_decade": hist(ang)},
        "contacts": {
            "threshold": "1e-15",
            "exact_touching_pairs": len(exact_touch),
            "rational_near_pairs": len(near),
            "shared": len(near & exact_touch),
            "only_exact": sorted(exact_touch - near)[:60],
            "only_exact_count": len(exact_touch - near),
            "only_rational": sorted(near - exact_touch)[:60],
            "only_rational_count": len(near - exact_touch),
            "rational_gap_histogram_below_1e-3": dict(sorted(gap_hist.items())),
            "rational_pairs_overlapping": negative,
            "rational_gap_at_exact_touching_pairs": {
                "min": X.sci(shared_gaps[0], 6) if shared_gaps else None,
                "max": X.sci(shared_gaps[-1], 6) if shared_gaps else None,
            },
        },
        "walls": {
            "exact_touching": len(exact_w),
            "rational_near": len(near_w),
            "shared": len(near_w & exact_w),
            "rational_wall_slack_negative": wall_neg,
        },
    }


def main():
    subj, outpath, specs = sys.argv[1], sys.argv[2], sys.argv[3:]
    t0 = time.process_time()
    doc = json.load(open(subj))
    nf, squares, side, meta = X.load_subject(doc)
    emb = X.Embedding(nf, *meta["t_interval"])
    geo = X.Geometry(nf, emb, squares, side)
    res = geo.decide(with_incidences=False)
    side_enc = emb.enclosure(side, 256)
    out = {"lane": "r1194", "exact_valid": res["valid"], "comparisons": []}
    for spec in specs:
        label, path = spec.split("=", 1)
        rec = compare(nf, emb, geo, res["pairs"]["touching"], res["walls"]["touching"], side_enc, label, path)
        out["comparisons"].append(rec)
        print(label, json.dumps({k: rec[k] for k in ("bijection", "matching_is_index_identity", "board_symmetry") if k in rec}))
        if rec.get("bijection"):
            print("  centre max", rec["centre_distance"]["max_upper_bound"], "beyond 1e-15:", rec["centre_distance"]["beyond_1e-15_count"],
                  "contacts shared/only exact/only rational", rec["contacts"]["shared"], rec["contacts"]["only_exact_count"], rec["contacts"]["only_rational_count"])
    out["cpu_seconds"] = round(time.process_time() - t0, 2)
    with open(outpath, "w") as fh:
        json.dump(out, fh, indent=1)
        fh.write("\n")


if __name__ == "__main__":
    main()
