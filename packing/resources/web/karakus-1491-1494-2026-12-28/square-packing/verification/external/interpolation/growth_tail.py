"""Three Fourier estimates for the growing correction at waste >= 101.

The geometric inequalities and the normalized energy estimate are inputs.
All upper enclosures use fractions. Only the final diagnostics use floats.
"""

from fractions import Fraction as Q
from math import isqrt

C = Q("3.794")
R = Q(".867")
r = Q(".97")
h = Q(".66")

# Waste threshold, new denominator, lower scale, epsilon, c, b, ell, mask, cells.
# The first row uses exactly the parameters of Deficiency.Effective.Tail.
SCALES = (
    (101, Q(11), "4.65", ".012", ".143", ".079", "9.5", 33, 350),
    (1000, Q("6.5"), 10, ".0232", ".29", ".17", 7, 28, 294),
    (8000, Q("4.5"), 20, ".0352", ".44", ".34", 8, 30, 764),
    (10**6, Q(3), 100, ".0592", ".74", 1, 11, 48, 358),
    (10**9, Q(2), 1000, ".0656", ".82", 1, 33, 480, 654),
)


def up_sqrt(x):
    return Q(isqrt((x.numerator*10**20)//x.denominator)+1, 10**10)


def constants():
    mu = h*(1-h*Q(9, 16))
    dev = mu**2*Q(9, 16)+(1-r)*mu
    assert Q("4.096")*h+dev < 4
    assert mu*(1+Q("1.048")/R)+dev/(2*R) < Q(".98")
    assert R*Q("4.375") <= C
    assert Q("1.003")*Q(".017") < Q(".018")
    assert 2*(Q(".5105")+Q("1.58")*Q(".017")) < Q("1.08")
    assert Q(".502")*(h+Q(".048")*(h+4)) < Q(".54")
    assert Q(".102")/Q(".995") < Q(".103")


def run(waste, T, N, eps, c, b, ell, m, cells):
    N, eps, c, b, ell, m = map(Q, (N, eps, c, b, ell, m))
    L, tau, eta = ell*N, b/N, c/N**2
    assert N**3 <= waste and 0 < eps < c and eta < tau <= Q(".017")
    c1 = ((1/m+2/L)/4 + Q(".18")*tau*(2+2*m/L)
          + Q(".31")*tau*(2/m+4/L+2*m/L**2) + Q("1.04")*m*(tau**2+eta**2))
    c2 = Q(".55")+Q("1.2")*(1/m+1/L)
    lam = Q(".18")+Q(".31")/L+Q("1.35")*eta*L

    def upper(a, y, v):
        # Two angle thresholds, Section 21, plus the real-board correction.
        D = eps*a+c*c*y/(2*(c-eps))
        W = ((Q("1.6")+Q("6.5")*tau)*C*C*c/N
             + Q("6.4")*(a+y)*(eps*a+c*(y+v))/N)
        X = Q("6.4")*(a+y)*b*lam
        Z = (c2/N+Q("2.04")*D)/(b-c/N)
        raw = (1/N**2 + c1*y/(c-eps)
               + C*C*((Q("1.65")+Q("6.5")*tau)/ell+14*b*b/N)/4
               + Q("5.3")*C*C*c*c/N**3 + lam*W
               + Q("1.02")*(30+950*tau)*D/N + v*up_sqrt(Z*Z+Q(".64")*X*Z))
        eng = raw/Q(".995")+Q(".103")/N**5
        Y = y/(c-eps)
        small = (1+1/N**3)/2*(Q("1.004")*eng/Q(".99")**2+Q("1.08")*Y/Q(".99"))
        middle = 100/N**5+(Q(".502")*eng/(1-r)+(1+Q("2.006")*eta)*Y/2)/N**3
        endpoints = max(Q("1.47")/(eps*N**3), 4/N**2+Q(".251")*eng+Q(".518")*h*Y/2)
        large = ((h/N**5+4/N**8+Q(".54")*(a/2)**2/N**2+a/2*endpoints)
                 / (r*h*(r-h*Q(".5625"))))
        return small, middle, large

    count = 0
    peaks = [0, 0, 0]

    def visit(i, j, n):
        nonlocal count
        assert n <= 4096
        a, y, v = C*(i+1)/n, C*(j+1)/n, C*(n-i-j)/n
        # Only the first alternative has the additional bound on y+v.
        cap = C*(1+1/N**3)/(2*T)*(Q("1.004")*C*C/(4*N**2*Q(".99")**2)
                                 + Q("1.08")*a/(Q(".99")*eps*N**3))
        _, middle, large = upper(a, y, v)
        small = upper(a, min(y, cap), min(v, cap))[0]
        if max(small, middle, large) < T:
            count += 1
            for index, value in enumerate((small, middle, large)):
                peaks[index] = max(peaks[index], value)
            return
        for ii in (2*i, 2*i+1):
            for jj in (2*j, 2*j+1):
                if ii+jj < 2*n:
                    visit(ii, jj, 2*n)

    visit(0, 0, 1)
    assert count == cells
    print("Waste >=", waste, "target", T, "cells", count,
          "maxima (approx.)", *(f"{float(z):.7g}" for z in peaks))


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run with assertions enabled.")
    constants()
    for row in SCALES:
        run(*row)
