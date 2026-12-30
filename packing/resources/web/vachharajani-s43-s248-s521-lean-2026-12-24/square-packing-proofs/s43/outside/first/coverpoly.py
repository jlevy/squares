# coverpoly.py MARKS U TA TB [check] : EXACT check, for ALL t = tan(theta/2) in [TA, TB] (fractions), that every closed unit square of angle theta
# inside [0,U]^2 (units 1e-6) holds a mark.  No grid: every comparison is a polynomial in t whose sign is certified on a whole closed interval
# by its Bernstein coefficients (all >= 0); intervals are halved until the picture is constant.  Integers / fractions only.
#
# C = 1-t^2, S = 2t, E = 1+t^2 (C^2+S^2 = E^2).  A centre c = (x,y) is allowed iff x, y in [r, U-r], r = D(C+S)/(2E).  Frame coordinates times E^2:
# p = E(Cx+Sy), q = E(-Sx+Cy) for a mark (x,y); box half-width (D/2)E^2; an allowed corner (X/E, Y/E) has p = CX+SY, q = -SX+CY.
# For one interval: cuts p whose order is certified on the whole interval are separated into clusters; the strips between clusters and the strips
# inside a cluster must be covered by boxes that span them for certain; every gap must be empty (lower end >= upper end) or miss the turned
# square of centres on one of its eight axes, for all t of the interval.  A set of marks that does not cover ends in STUCK, never in PASS.
import sys
from fractions import Fraction as Q
from math import comb
D = 10**6
def mul(a, b):
    r = [0] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        if x:
            for j, y in enumerate(b): r[i + j] += x * y
    return r
def add(*ps):
    n = max(map(len, ps)); return [sum(p[i] for p in ps if i < len(p)) for i in range(n)]
def sc(k, p): return [k * x for x in p]
def sub(a, b): return add(a, sc(-1, b))
C, S, E = [1, 0, -1], [0, 2], [1, 0, 1]
class Interval:
    def __init__(s, a, b):           # t = a + (b-a) z, z in [0,1]
        s.a, s.b = a, b; s.memo = {}; s.pw = {}
    def ge0(s, f):                   # certified f >= 0 on [a,b]
        while len(f) > 1 and f[-1] == 0: f = f[:-1]
        k = tuple(f)
        if k in s.memo: return s.memo[k]
        n = len(f) - 1; w = s.b - s.a; g = [Q(0)] * (n + 1)        # coefficients in z
        for i, c in enumerate(f):
            if c:
                for j in range(i + 1): g[j] += c * comb(i, j) * s.a**(i - j) * w**j
        r = all(sum(Q(comb(i, j), comb(n, j)) * g[j] for j in range(i + 1)) >= 0 for i in range(n + 1))
        s.memo[k] = r; return r
def ev(f, t): return sum(c * t**i for i, c in enumerate(f))
def one(M, U, a, b):
    """True if certified on [a,b]; None if not (halve)."""
    I = Interval(a, b); mid = (a + b) / 2; E2 = mul(E, E); H = sc(D // 2, E2); r = sc(D // 2, add(C, S)); lo = r; hi = sub(sc(U, E), r)
    P = [mul(E, add(sc(x, C), sc(y, S))) for x, y in M]; Z = [mul(E, add(sc(-x, S), sc(y, C))) for x, y in M]
    # corners of the allowed square: p from pmin = (lo,lo) to pmax = (hi,hi); q from (hi,lo) to (lo,hi)      (0 <= theta <= 45 degrees)
    pmin, pmax = add(mul(C, lo), mul(S, lo)), add(mul(C, hi), mul(S, hi)); qmin, qmax = add(sc(-1, mul(S, hi)), mul(C, lo)), add(sc(-1, mul(S, lo)), mul(C, hi))
    cuts = [pmin, pmax] + [f for p in P for f in (sub(p, H), add(p, H))]; ident = [('m', 0), ('M', 0)] + [(k, i) for i in range(len(M)) for k in 'ab']
    o = sorted(range(len(cuts)), key=lambda i: (ev(cuts[i], mid), i)); group = [[o[0]]]
    # clusters: a new one starts only where EVERY earlier cut is certified <= EVERY later one next to it (chained through the cluster ends)
    for i in o[1:]:
        if all(I.ge0(sub(cuts[i], cuts[j])) for j in group[-1]): group.append([i])
        else: group[-1].append(i)
    ok = False                       # a later member may still undercut the cluster before: merge until neighbouring clusters are ordered member by member
    while not ok:
        ok = True
        for n in range(len(group) - 1):
            if not all(I.ge0(sub(cuts[i], cuts[j])) for j in group[n] for i in group[n + 1]): group[n:n + 2] = [group[n] + group[n + 1]]; ok = False; break
    pos = {ident[i]: n for n, g in enumerate(group) for i in g}
    zo = sorted(range(len(M)), key=lambda i: (ev(Z[i], mid), i))
    # board coordinates of a frame point: x = (Cp - Sq)/E^3, y = (Sp + Cq)/E^3 (p, q carry E^2), compared with lo E^2 and hi E^2 (lo, hi carry E)
    lo3, hi3 = mul(lo, E2), mul(hi, E2)
    def empty(p0s, p1s, mode, qs, q1):
        """gap [p0,p1] x [q,q1] certified empty or outside; qs: covered levels, all valid (any may be used); mode any: p0 = max of p0s, p1 = min of p1s
        (one member suffices); mode all: p0 = min, p1 = max (every member must pass)"""
        for q0 in qs:
            if I.ge0(sub(q0, q1)): return True
        if I.ge0(sub(qmin, q1)) or any(I.ge0(sub(q0, qmax)) for q0 in qs): return True
        for q0 in qs:
            if mode(I.ge0(sub(lo3, sub(mul(C, p1), mul(S, q0)))) for p1 in p1s): return True
            if mode(I.ge0(sub(add(mul(S, p0), mul(C, q0)), hi3)) for p0 in p0s): return True
        if mode(I.ge0(sub(sub(mul(C, p0), mul(S, q1)), hi3)) for p0 in p0s): return True
        if mode(I.ge0(sub(lo3, add(mul(S, p1), mul(C, q1)))) for p1 in p1s): return True
        return False
    def strip(p0s, p1s, mode, span):
        qs = [qmin]
        for i in span:
            if not empty(p0s, p1s, mode, qs, sub(Z[i], H)): return False
            q2 = add(Z[i], H); qs = [q for q in qs if not I.ge0(sub(q2, q))]
            if not any(I.ge0(sub(q, q2)) for q in qs): qs.append(q2)
        return empty(p0s, p1s, mode, qs, qmax)
    first, last = pos[('m', 0)], pos[('M', 0)]
    for n in range(first, last + 1):
        g = [cuts[i] for i in group[n]]
        if len(g) > 1 and not all(I.ge0(sub(x, y)) and I.ge0(sub(y, x)) for x in g for y in g[:1]):
            if not strip(g, g, all, [i for i in zo if pos[('a', i)] < n < pos[('b', i)]]): return None
        if n < last and not strip(g, [cuts[i] for i in group[n + 1]], any, [i for i in zo if pos[('a', i)] <= n < pos[('b', i)]]): return None
    return True
def run(path, U, TA, TB, quiet=False, depth=40):
    M = [tuple(map(int, l.split())) for l in open(path)] if isinstance(path, str) else path
    assert {(U - x, y) for x, y in M} == set(M), 'mirror symmetry'; assert all(0 < x < U and 0 < y < U for x, y in M) and 0 <= TA < TB and TB * TB + 2 * TB <= 1 + Q(1, 50)
    st = [(TA, TB)]; done = 0; least = TB - TA; cover = []
    while st:
        a, b = st.pop()
        v = one(M, U, a, b)
        if v: done += 1; least = min(least, b - a); cover.append((a, b)); continue
        if b - a < Q(1, 2**depth): print('STUCK at', float(a), float(b)); return False
        m = (a + b) / 2; st += [(m, b), (a, m)]
    cover.sort(); assert cover[0][0] == TA and cover[-1][1] == TB and all(x[1] == y[0] for x, y in zip(cover, cover[1:]))
    if not quiet: print('PASS', path if isinstance(path, str) else '', 'side', U / D, 'marks', len(M), 't in [%s, %s]' % (TA, TB), 'intervals', done, 'least length %.3g' % float(least))
    return True
if __name__ == '__main__':
    sys.exit(0 if run(sys.argv[1], int(sys.argv[2]), Q(sys.argv[3]), Q(sys.argv[4])) else 1)
