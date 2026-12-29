"""Exact scalar tests for the growing correction with 5 < waste <= 101.

The tapered chord calculation uses integer enclosures at scale 10**8.
The geometric inputs are stated in A growing area correction for square packing.
"""
from math import ceil, factorial, isqrt
from fractions import Fraction as Q
from functools import lru_cache

if not __debug__:
    raise SystemExit("Run with assertions enabled.")


def nums(*values):
    return tuple(map(Q, values))


S = 10**8
T = 14
E0, r0, R, u, b, rho = nums("6.2", ".97", ".8853", ".047", "2.2", ".0153")
CAP = R*Q("4.375")/2
ROWS = [(".22", "1.6", ".5"), (".30", 2, ".5"), (".42", "2.4", ".7"),
        (".55", 3, ".8"), (".65", 5, ".95"), (".55", 4, ".85")]


@lru_cache(None)
def root(E):
    """Lower enclosure for the cube root in the finite range."""
    a, c = 0, 5*S
    while a+1 < c:
        m = (a+c)//2
        if m**3*E.denominator <= E.numerator*S**3:
            a = m
        else:
            c = m
    assert Q(a, S)**3 <= E < Q(a+1, S)**3
    return Q(a, S)


def finite():
    # Row 0, including the triangular energy bound from the perimeter lemma.
    u0, b0, gamma = nums('.047', '2.2', '1.15')
    assert (b0/gamma)**2 + 1156*u0**2/25 < Q('3.77')
    assert Q('1.004')*Q('3.77')/Q('.99')**2 < Q('3.87')
    assert 4*(Q('.5105')+Q('1.58')*u0)*b0/(u0*Q('.99')) < 111
    assert Q('.502')*Q('3.77') < Q('1.90')
    assert b0*(1+Q('1.003')*u0)/u0 < Q('49.02')
    for l, r, log in [(5, 7, '1.8'), (7, 13, '2.08'), (13, 101, '2.65')]:
        log = Q(log)
        assert sum(log**i/factorial(i) for i in range(15)) > 1+l
        val = Q(1+l, 2*l)*(Q('3.87')*(root(r)+Q(1, S))+111*log/root(l)**5)
        assert val < T
        print('small', l, r, float(val))
    for r in nums('.01', '.93'):
        val = (5/r+Q('49.02')*5+Q('1.9')*25/(1-r))/root(5)**8
        assert val < T
        print('middle', float(r), float(val))

    # Row 2. Solve the time inequality by 512 right endpoints in B(t)/E.
    def low(r):
        return Q('7.033')-Q('27.728')*(1-r)
    u1, b1 = nums('.017', '1.897')
    assert Q('4.375')*Q('.867') <= 2*b1
    assert low(r0) > E0
    cuts = nums('.93', '.95', '.96', '.965', '.969', '.9697', '.97')
    step, scale = b1/512, 10**12
    best = 0
    for a, c in zip(cuts, cuts[1:]):
        E = low(a)
        assert E > 5
        time = 0
        for i in range(1, 513):
            rate = E*(T*root(E)**2-1/(E*cuts[0])-Q('.502')/(1-c)*
                      ((i*step/gamma)**2+1156*(u1/E)**2))
            assert rate > 0
            time += ceil(scale*step/rate)
        best = max(best, time)
    assert Q(best, scale) < u1/(1+Q('1.003')*u1)
    print('moving cut', float(Q(best, scale)))


def down(v):
    return (v*S)//1


def up(v):
    return ceil(v*S)


def exact(v):
    assert (v*S).denominator == 1
    return int(v*S)


def ceildiv(a, b):
    return -(-a//b)


def coefficients(h, p, beta, start, end):
    """Bounds for a fixed chord test, before choosing a projection cell."""
    assert 0 < h <= Q(".66") and p >= 1 and h*(1+1/p) <= r0 and Q(".5") <= beta <= 1
    mu = h*(r0-h*(1+1/p)/2)
    mu1 = h*(1-h*(1+1/p)/2)
    deviation = mu1**2*(1+1/p)/2+(1-r0)*mu1
    gap = Q("1.003")*rho
    assert 3*deviation+2*h*(beta+gap) < 2
    loss = 1+(beta/2+gap)/R+(mu*(1+1/p)/2+1-r0)/(2*R)
    height = max(mu1/Q(".9998"), h*(1-beta/2))
    error = Q(".502")*(height+gap*(h+p/2))+Q(".669")*p*(1-beta)**3/beta
    Y = down(T-(2+h*start)/(r0*mu*root(start)**8))
    L = up(loss*start/(rho*root(start)**8))
    assert Y > 0
    # The lower rate is concave in the waste, so both endpoints suffice.
    endpoints = [(down(r0*mu*root(E)**2/h), up(Q(".1255")*E/h)) for E in (start, end)]
    return Y, L, up(error/h), up(p/(2*h)), endpoints


def verify(start, end, lo, hi, n):
    """Subdivide 0 <= z <= x <= CAP for a waste and imbalance interval."""
    params = [coefficients(*nums(*row), start, end) for row in ROWS]
    bound = up(((u/rho)**2-1)*(1-lo**2))
    l, j = exact(lo), exact(hi)
    alpha = up((Q(".5")+Q("1.003")*(u+rho)/2)/(u-rho))
    B = exact(b)
    leaves = depth = 0

    def certified(x0, x1, z0, z1):
        G = max(1, x1-z0)  # Positive upper enclosure even when x = z.
        V = B-x0
        # Q+ in the paper. Round both subtracted squares down.
        sub = max(0, 3*l*z0//(2*S)-G)
        H = ceildiv((2*x1+z1)**2*S*S-(S*S-j*j)*z0*z0-4*S*S*sub*sub, 4*S**3)
        assert H >= 0
        jcap = ceildiv(bound*z1*z1, S*S)
        tests = []
        for y, a, error, p, endpoints in params:
            loss = ceildiv(a*z1, S)
            d = max(0, y-loss)
            left = (d+isqrt(max(0, d*d-ceildiv(j*loss, S)**2)))//2
            tests.append((ceildiv(error*x1, S), p, [(c*left//G, g) for c, g in endpoints]))

        # Test the last step first to stop early if a rate is nonpositive.
        reciprocal_sum = 0
        for i in range(n, 0, -1):
            s = ceildiv(V*i, n)
            J = min(jcap, ceildiv(s*(s+2*z1), S))
            energy = H+2*J
            rate = max(min(c-ceildiv(g*energy, S) for c, g in endpoints)
                       - error - ceildiv(p*(B*n-V*(n-i)), B*n)
                       for error, p, endpoints in tests)
            if rate <= 0:
                return False
            reciprocal_sum += ceildiv(S*S, rate)
        return V*alpha*reciprocal_sum < n*S**3

    def visit(x0, x1, z0, z1, level):
        nonlocal leaves, depth
        if x1 < z0:
            return
        x0, z1 = max(x0, z0), min(x1, z1)
        if certified(x0, x1, z0, z1):
            leaves += 1
            depth = max(depth, level)
            return
        assert level <= 19, (x0, x1, z0, z1, lo, hi, level)
        xm, zm = (x0+x1)//2, (z0+z1)//2
        for xa, xb in ((x0, xm), (xm, x1)):
            for za, zb in ((z0, zm), (zm, z1)):
                visit(xa, xb, za, zb, level+1)

    visit(0, exact(CAP), 0, exact(CAP), 0)
    print("chords", float(start), float(end), float(lo), float(hi), leaves, depth)
    return leaves


if __name__ == "__main__":
    assert Q(".9998")**2*(1-Q(".9998")**2) > rho**2
    assert 1/(Q(".9998")**2*Q("1.9998")) < Q(".502")
    assert 2/(3*Q(".9998")**2) < Q(".669")
    assert Q(".99889")**2*(1-Q(".99889")**2) > u**2
    assert 1/Q(".99889")**2 < Q("1.003")
    assert 1/(Q(".99889")**3*Q("1.99889")) < Q(".502")
    assert rho <= Q(".017") and E0 > 5
    finite()
    cuts = nums(0, ".45", ".7", ".8", ".87", ".925", ".97", 1)
    cells = [verify(E0, Q(8), lo, hi, 12) for lo, hi in zip(cuts, cuts[1:])]
    cells += [verify(Q(8), Q(16), Q(0), Q(1), 8), verify(Q(16), Q(101), Q(0), Q(1), 8)]
    assert cells == [1729, 1975, 2164, 2434, 2467, 2509, 1417, 148, 253]
    print(sum(cells), "certified terminal cells")
