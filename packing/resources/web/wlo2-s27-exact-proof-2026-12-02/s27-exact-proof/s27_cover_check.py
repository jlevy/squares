"""Independent exact check of the 32-mark cover used by the 27-square census.

Claim: for every theta in [0, pi/2] and every centre c with the unit square at (c, theta)
inside [0,B]^2, some mark m satisfies |R(-theta)(m-c)|_inf <= RHO.

For a bin [t0,t1] of t = tan(theta/2), e(theta) lies in the triangle e0, e1, k with
k = (e0+e1)/(1+e0.e1) (the tangent intersection).  |linear| is convex, so the centres
satisfying |v.(m-c)| <= RHO and |Jv.(m-c)| <= RHO for v in {e0,e1,k} are covered by m for
every angle of the bin.  That set is a convex polygon.  The wall box with the smallest
half-width of the bin contains every legal centre.  We subtract the mark polygons from the
box with exact rational clipping; only zero-area pieces may remain (union of closed sets).
Shares no code with the cover6.py checker used by s27_feasibility.py.  Standard library
only.  Takes about half a minute:  python3 -B s27_cover_check.py
"""
from fractions import Fraction as F

B = F('5.70712'); RHO = F('0.9999') / 2

def marks():
    low = [F('.900'), F('1.770'), F('2.640')]
    rows = low + [B - y for y in reversed(low)]
    return [(B/2 + (j - F(n-1, 2))*F('.955'), y)
            for y, n in zip(rows, (5, 6, 5, 5, 6, 5)) for j in range(n)]

def clip(poly, a, b, c):               # keep a x + b y <= c
    out = []
    n = len(poly)
    for k in range(n):
        p, q = poly[k], poly[(k+1) % n]
        fp, fq = a*p[0]+b*p[1]-c, a*q[0]+b*q[1]-c
        if fp <= 0: out.append(p)
        if fp*fq < 0:
            t = fp/(fp-fq)
            out.append((p[0]+t*(q[0]-p[0]), p[1]+t*(q[1]-p[1])))
    res = []
    for v in out:
        if not res or res[-1] != v: res.append(v)
    if len(res) > 1 and res[0] == res[-1]: res.pop()
    return res

def area2(poly):
    n = len(poly)
    return sum(poly[i][0]*poly[(i+1) % n][1] - poly[(i+1) % n][0]*poly[i][1] for i in range(n)) if n > 2 else 0

def subtract(piece, halves):
    """piece minus the intersection of half-planes a x + b y <= c, as convex pieces."""
    inside, out = piece, []
    for a, b, c in halves:
        outer = clip(inside, -a, -b, -c)
        if area2(outer) != 0: out.append(outer)
        inside = clip(inside, a, b, c)
        if area2(inside) == 0:
            break
    if area2(inside) == 0:             # disjoint up to measure zero: keep the piece whole
        return [piece]
    return out

def unit(t):
    d = 1+t*t
    return ((1-t*t)/d, 2*t/d)

def covered(t0, t1, pts):
    e0, e1 = unit(t0), unit(t1)
    dot = e0[0]*e1[0]+e0[1]*e1[1]
    k = ((e0[0]+e1[0])/(1+dot), (e0[1]+e1[1])/(1+dot))
    h = min((e0[0]+e0[1])/2, (e1[0]+e1[1])/2)
    pieces = [[(h, h), (B-h, h), (B-h, B-h), (h, B-h)]]
    for mx, my in pts:
        halves = []
        for vx, vy in (e0, e1, k):
            for ux, uy in ((vx, vy), (-vy, vx)):
                um = ux*mx+uy*my
                halves.append((-ux, -uy, RHO-um))     # u.(m-c) <= RHO
                halves.append((ux, uy, RHO+um))       # u.(m-c) >= -RHO
        # quick reject on bounding box
        new = []
        for p in pieces:
            xs = [v[0] for v in p]; ys = [v[1] for v in p]
            if min(xs) > mx+F(72, 100) or max(xs) < mx-F(72, 100) or min(ys) > my+F(72, 100) or max(ys) < my-F(72, 100):
                new.append(p)
            else:
                new.extend(subtract(p, halves))
        pieces = new
        if not pieces:
            return True
    return False

def main():
    pts = marks()
    done = []
    stack = [(F(i, 8), F(i+1, 8)) for i in range(8)]
    while stack:
        t0, t1 = stack.pop()
        if covered(t0, t1, pts):
            done.append((t0, t1))
        else:
            if t1-t0 < F(1, 2**20):
                raise SystemExit(f'NOT COVERED near t in [{float(t0)}, {float(t1)}]')
            m = (t0+t1)/2
            stack += [(t0, m), (m, t1)]
    done.sort()
    assert done[0][0] == 0 and done[-1][1] == 1
    assert all(done[i][1] == done[i+1][0] for i in range(len(done)-1))
    print(f'COVER VERIFIED: {len(done)} closed bins tile t in [0,1]; B={B}, RHO={RHO}, marks={len(pts)}')

if __name__ == '__main__':
    main()
