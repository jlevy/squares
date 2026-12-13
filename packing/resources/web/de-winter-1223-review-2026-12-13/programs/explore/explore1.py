"""Exploration only: reconstruct a configuration from an nN.json input as read from PROOF.md section 1."""
import json, sys
import mpmath as mp
mp.mp.dps = 120

def load(path):
    with open(path) as f:
        return json.load(f)

def values(d):
    S = d['scale']
    other = d['other']
    red = [i for i, x in enumerate(other) if x is None]
    vals = {}
    for k, x in enumerate(other):
        if x is not None:
            vals[k] = mp.mpf(x) / S
    for k, slot in enumerate(red):
        vals[slot] = mp.mpf(d['root'][k]) / S
    return vals, red

def frame_vec(t):
    den = 1 + t * t
    u = ((1 - t * t) / den, 2 * t / den)
    v = (-u[1], u[0])
    return u, v

def config(d):
    vals, red = values(d)
    L = vals[0]
    n = d['n']
    centred = d.get('centered', False)
    p = d.get('pivot', 0) or 0
    o = ((L + p) / 2, (L + p) / 2) if centred else (mp.mpf(0), mp.mpf(0))
    sq = []
    for i in range(n):
        f = d['frames'][i]
        t = vals[f] if f else mp.mpf(0)
        u, v = frame_vec(t)
        loc = []
        for term in d['terms'][2 * i: 2 * i + 2]:
            if centred:
                j, dd, s, h = term
                xj = vals[j] if j >= 0 else 0
                loc.append(s * xj + (dd + h * L) / 2)
            else:
                j, dd = term
                xj = vals[j] if j >= 0 else 0
                loc.append(xj + mp.mpf(dd) / 2)
        a, b = loc
        c = (o[0] + a * u[0] + b * v[0], o[1] + a * u[1] + b * v[1])
        sq.append((c, t, u, v, f))
    return L, sq, vals, red

def corners(c, u, v):
    out = []
    for sa in (-1, 1):
        for sb in (-1, 1):
            out.append((c[0] + (sa * u[0] + sb * v[0]) / 2, c[1] + (sa * u[1] + sb * v[1]) / 2))
    return out

def sat_gap(si, sj):
    ci, ti, ui, vi, fi = si
    cj, tj, uj, vj, fj = sj
    best = None
    for e in (ui, vi, uj, vj):
        dproj = abs(e[0] * (cj[0] - ci[0]) + e[1] * (cj[1] - ci[1]))
        hw = lambda uu, vv: (abs(e[0] * uu[0] + e[1] * uu[1]) + abs(e[0] * vv[0] + e[1] * vv[1])) / 2
        g = dproj - hw(ui, vi) - hw(uj, vj)
        best = g if best is None else max(best, g)
    return best

if __name__ == '__main__':
    d = load(sys.argv[1])
    L, sq, vals, red = config(d)
    print('n', d['n'], 'L', mp.nstr(L, 30), 'reduced slots', red)
    # containment
    worst = None
    for i, (c, t, u, v, f) in enumerate(sq):
        for (x, y) in corners(c, u, v):
            m = min(x, y, L - x, L - y)
            if worst is None or m < worst[0]:
                worst = (m, i)
    print('least wall slack', mp.nstr(worst[0], 10), 'at square', worst[1])
    # pairs
    n = d['n']
    neg = []
    near = []
    for i in range(n):
        for j in range(i + 1, n):
            ci, cj = sq[i][0], sq[j][0]
            if (ci[0] - cj[0]) ** 2 + (ci[1] - cj[1]) ** 2 > 2.0001:
                continue
            g = sat_gap(sq[i], sq[j])
            if g < -mp.mpf(10) ** -60:
                neg.append((i, j, g))
            elif g < mp.mpf(10) ** -60:
                near.append((i, j, g))
    print('overlapping pairs', len(neg), neg[:5])
    print('touching pairs (|gap|<1e-60):', len(near))
    # listed rows
    for row in d['walls']:
        i = row[0]
        c, t, u, v, f = sq[i]
        xs = [p[0] for p in corners(c, u, v)]; ys = [p[1] for p in corners(c, u, v)]
        print('wall row', row, 'frame', f, 'minx', mp.nstr(min(xs), 8), 'maxx-L', mp.nstr(max(xs) - L, 8), 'miny', mp.nstr(min(ys), 8), 'maxy-L', mp.nstr(max(ys) - L, 8))
    for row in d['pairs']:
        i, j = row[0], row[1]
        print('pair row', row, 'frames', sq[i][4], sq[j][4], 'satgap', mp.nstr(sat_gap(sq[i], sq[j]), 5))
