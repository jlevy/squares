"""Exact scalar and coverage checks for Five units above the area bound."""

import argparse
import sys
from fractions import Fraction as Q
from math import ceil, factorial
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import five

GAMMA, LOSS = Q('1.15'), 1156
U, B = Q('.047'), 11
# Maximum r in thousandths, minimum X.
TRIANGULAR = [(244, 247), (290, 250), (322, 251), (450, 257), (700, 277)]
# Minimum k, minimum m, maximum r in thousandths, exponent of J.
SIGNED = [(610, 1, 5, 14), (500, 2, 10, 10), (450, 3, 15, 7), (420, 4, 20, 6),
          (400, 5, 20, 5), (350, 10, 25, 3), (350, 13, 33, 2), (350, 18, 49, 2)]
STAIRS = [(300, 52), (350, 10), (400, 5), (420, 4), (450, 3), (500, 2), (610, 1)]


def atan_sum(n, count):
    return sum(Q((-1)**i, (2*i+1)*n**(2*i+1)) for i in range(count))


def trig(x, parity):
    """Alternating bounds on cosine (0) and sine (1)."""
    assert 0 <= x <= 2
    p = sum((-1)**i*x**(2*i+parity)/factorial(2*i+parity) for i in range(10))
    return p, p+x**(20+parity)/factorial(20+parity)


def arcs():
    # Machin's formula, followed by the two supporting tangents.
    lo, hi = Q('3.14159265'), Q('3.14159266')
    assert lo < 16*atan_sum(5, 8)-4*atan_sum(239, 5)
    assert hi > 16*atan_sum(5, 9)-4*atan_sum(239, 4)
    radius = Q('.8853')
    assert 2*radius*trig(Q('.6'), 1)[1] < 1
    for j, d in enumerate([Q('1.2009'), Q('1.8391')]):
        v, V = d/2-j*hi/4, d/2-j*lo/4
        assert 0 <= v <= V < lo/4
        s, S = trig(v, 1)[0], trig(V, 1)[1]
        c, C = trig(V, 0)[0], trig(v, 0)[1]
        low = (2*j+2*(s+1-C)-Q('2.596')*trig(d/2, 1)[1]
               -Q('.3')*(d-Q('1.2'))-Q('.03')*(d-trig(d, 1)[0]))
        assert low > Q('.002') > hi/2*Q('.0001')
        slope = s+c-Q('1.298')*trig(d/2, 0)[1]-Q('.3')-Q('.03')*(1-trig(d, 0)[0])
        upper = S+C-Q('1.298')*trig(d/2, 0)[0]-Q('.3')-Q('.03')*(1-trig(d, 0)[1])
        assert -Q('.0001') < slope <= upper < Q('.0001')
    assert Q('2.596')+Q('.3')*(hi-Q('1.2'))+Q('.03')*(hi+1) < 4
    assert Q('1.298')**2*lo > 4*GAMMA**2
    assert (GAMMA*radius/Q('.03'))**2 <= LOSS
    assert (GAMMA*U)**2*4*LOSS < B**2


def flux():
    for u, rho, K, budget, c, energy in [
            (U, Q('.8853'), Q('4.97'), B, Q('.99889'), Q('.502')),
            (Q('.03'), Q('.874'), Q('4.67'), Q('10.204'), Q('.999549'), Q('.501'))]:
        assert 5*K*rho/2 <= budget
        assert c*c > Q(1, 2) and c*c*(1-c*c) > u*u
        assert 1/c**2 <= Q('1.003') and 1/(c**3*(1+c)) <= energy
    c = Q('.99889')
    assert 1+2*U <= Q('1.05')**2
    assert Q('1.05')*(1/(1+c)+U/c**3) <= Q('.58')


def triangular():
    assert Q('2.006')*U <= Q('.095')
    for t, x in TRIANGULAR:
        r = Q(t, 1000)
        A, b = U*x/B, 5*U/(B*r)
        C = Q('.502')*U*B/((1-r)*GAMMA**2)
        Z = A+b
        assert 0 < b <= Q('.095') and Z >= 1
        base = 4*Z**2/27
        assert C*(Z/2+Q('.8')) <= 1 and C*(GAMMA**2-base) <= Q('.8')
        assert 1+C*base < A*(1-(Q('.095')-b)/2)


def upper():
    u, budget = Q('.03'), Q('10.204')
    A, C, eta = Q('1.751'), Q('1.59'), Q('.061')
    assert Q('2.006')*u <= eta
    assert A <= (603-Q('.501')*u**2*LOSS/Q('.073'))*u/budget
    assert C >= Q('.501')*u*budget/(Q('.073')*GAMMA**2)
    h = Q('.32')
    target = A*(1-eta/2)
    assert 1+h/(2*A) <= Q('1.1') and 2-h <= A and C <= A
    assert 1+C*A/4 < target
    assert 1-h+C*(A*(1+h)/4+Q('.55')*h*h) < target
    assert 1-h+C*((1-h)**2+h*h+2*A*h)**2/(8*A*h) < target
    assert C+(A-C)*(1-h)/A < target


def signed(k, m, t, n):
    r = Q(t, 1000)
    assert 0 < r <= Q('.05') and n >= 1
    A = 2*k*U*m/(B*(m+5))-Q('1.004')*U**3*LOSS/(B*(1-r)**2)
    b = 2*k*U*5/(B*(m+5))
    C = Q('1.004')*U*B/(GAMMA*(1-r))**2
    c = 4*(Q('.5')+Q('1.05')*r)/(1-r)
    assert A > C > 0 and b/n >= Q('6.32')*U/(1-r)
    z = (A-C)/b

    def J(s):
        return (1+b*s/(n*c))**n

    end = J(1)
    assert z*(end-1) < 1

    # On [s,v], J and U increase, M and Y decrease. Integrate s exactly.
    # Round each moment term upwards to keep the common denominator small.
    total, scale, steps = 0, 10**12, 384
    for i in range(steps):
        s, v = Q(i, steps), Q(i+1, steps)
        d, j = c+b*s/n, J(s)
        cap = 1-z*(end/J(v)-1)
        M = (C+(b+A-C)/j)/d
        Y = max(Q(0), 2*(end-j)/b-s*j/d)
        assert M > 0 and C*Y*(cap+v*M) <= j
        total += ceil(scale*(v*v-s*s)*Y*M*M/2)
    assert A*(end-1)/b-C*Q(total, scale) > 1


def uniform():
    # The first three intervals for r <= .02 use the same signed rows as
    # the finite calculation. Larger m needs no upper bound on m itself.
    for m, last, index in [(1, 1, 0), (2, 4, 1), (5, None, 4)]:
        k0, m0, t, _ = SIGNED[index]
        assert k0 <= 610 and m0 <= m
        assert (t >= 20 if last is None else 1000*(last+5) <= 2*610*t)
    assert TRIANGULAR[-1] == (700, 277) and 610-5/Q('.02') >= 277
    assert 610+Q('.7')-5/Q('.7') >= 603
    assert Q('.073') <= Q('.015')*(Q('1.0103')*611-Q('25.44'))
    assert five.SIGMA-Q('27.728')*Q('.073') > 5


def bridge(k, m):
    return any(1000*(m+5) <= 2*k*t and k*(m-5) >= x*(m+5) for t, x in TRIANGULAR)


def small(k, m):
    return any(k >= a and m >= b and 1000*(m+5) <= 2*k*t for a, b, t, _ in SIGNED)


def check_constants():
    if not __debug__:
        raise SystemExit("Run without -O to enable the exact checks.")
    arcs()
    flux()
    triangular()
    upper()
    for row in SIGNED:
        signed(*row)
    uniform()


def missing(k):
    """Offsets outside all four finite tests after checking the constants."""
    return [m for m in five.missing(k) if not bridge(k, m) and not small(k, m)]


def verify():
    check_constants()
    print("Disk and flux constants, five triangular rows, eight signed rows and k >= 610 passed.")
    rows = five.verify()
    assert five.FIRST == 21 and five.LAST == 624
    left = [(k, m) for k, offsets in rows.items() for m in offsets if not bridge(k, m)]
    assert len(left) == 20732
    assert max(m for k, m in left) == 123
    assert max(Q(m, k) for k, m in left) == Q(123, 266)
    left = [(k, m) for k, m in left if not small(k, m)]
    assert len(left) == 17109 and min(left) == (21, 1)
    assert (266, 123) in left and max(left) == (609, 1)
    assert all(k > 146 or 3*m < k for k, m in left)
    print("97,522 further counts by the triangular test and 3,623 by the signed test.")
    print(f"{389580-len(left):,} counts covered. {len(left):,} remain outside the tests.")
    for a, b in STAIRS:
        assert all(k < a or m < b for k, m in left)
        print(f"k >= {a}, m >= {b}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--row", type=int, help=f"one grid side, {five.FIRST} to {five.LAST}")
    k = parser.parse_args().row
    if k is None:
        verify()
        return
    if not five.FIRST <= k <= five.LAST:
        parser.error(f"Expected {five.FIRST} <= k <= {five.LAST}.")
    check_constants()
    left = missing(k)
    covered = sorted(set(range(1, 2*k+1)).difference(left))
    print(f"n = {k*k} + m")
    print("Certified m:", five.ranges(covered))
    print("Remaining m:", five.ranges(left))


if __name__ == "__main__":
    main()
