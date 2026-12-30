"""Algebra in the inverse-tile and chord estimates, for all real parameters.

Each test negates an implication in the paper. The elementary integral,
differentiation and change of variables arguments are separate from these
polynomial tests. A timeout or unknown result fails the run.
"""

from z3 import And, If, Not, Q, Reals, SolverFor, unsat


def prove(name, hypotheses, claim):
    solver = SolverFor("QF_NRA")
    solver.set(timeout=30000)
    solver.add(*hypotheses, Not(claim))
    answer = solver.check()
    if answer != unsat:
        detail = solver.model() if str(answer) == "sat" else solver.reason_unknown()
        raise ArithmeticError((name, answer, detail))
    print("Verified", name)


def projection():
    c, s, t, H, z = Reals("c s t H z")
    a, p = c-s, c+s
    circle = [c*c+s*s == 1, 0 <= s, s <= c]
    prove("edge constant", circle, And(s*a*a < Q(13, 100), a*c+s*p == 1))
    den = 1-t*a*c*H
    X, Y = c-s*z, s+c*z
    turn = circle + [0 < t, t <= Q(1, 25), 0 <= H, H <= 1, z*den == t*s*a*H]
    prove("normal and cancellation", turn,
          And(den > 0, z >= 0, z == t*a*Y*H, X >= Y, Y >= 0, (1-t)*Y <= s))
    # The edge c*x+s*y=1, with both offsets doubled. From intrinsic
    # coordinates u,v move u to 1 while keeping v fixed.
    u, v, x, y = Reals("u v x y")
    prove("dominating edge", circle + [-1 <= u, u <= 1, -1 <= v, v <= 1,
                                         x == c-s*v, y == s+c*v],
          And(c*u-s*v <= x, s*u+c*v <= y, c*x+s*y == 1, -a <= y, y <= p,
              x >= a, c*(X*x+Y*y-1) == z*(y-s)))
    prove("positive edge", circle + [y >= 0, y <= p],
          And((y-s)*p <= y*c, If(y < a, y, a)*p >= a*y))
    prove("negative edge", circle + [y < 0, y >= -a], (y-s)*a <= c*y)

    # On the positive half use f=1 if x attains H, otherwise f=y/p.
    # On the negative half use f=-y/a. Delta=a/(4r) is the loss in the
    # average height on a segment of length at most a/2.
    a, Y, D, f, gain, cost = Reals("a Y Delta f gain cost")
    common = [t > 0, Y >= 0, D >= 0, H >= 0, a >= 0, f >= 0, f <= 1]
    prove("positive projection error", common + [
        gain <= t*Y*a*H*f, cost >= t*Y*a*f*If(H > D, H-D, 0)],
        gain-cost <= t*Y*a*D)
    prove("negative projection error", common + [
        gain <= -t*Y*a*H*f, cost <= t*Y*a*f*(H+D)],
        gain+cost <= t*Y*a*D)
    prove("strict clearance after rescaling",
          [t > 0, t < 1, a >= 0, (1-t)*Y <= s, s*a*a < Q(13, 100)],
          (1-t)*t*Y*a*a < 4*Q(325, 10000)*t)


def chords():
    c, s, x, y, e = Reals("c s x y e")
    a, p = c-s, c+s
    circle = [c*c+s*s == 1, 0 < s, s <= c]
    angle = circle + [x*c == s]
    prove("angle factors", angle, And(0 < x, x <= 1,
          s*a*(1+2*x*(Q(1, 2)-x)) <= x))
    # On the sloping branch let v=p/2-|y|. Then
    # -2sc v (log length)' = 2(c²-s²)v - sc a.
    v = Reals("v")[0]
    prove("sloping chord derivative", angle + [0 < v, v <= s],
          2*x*(2*(c*c-s*s)*v-s*c*a) <= 2*s*c*v*(1+2*x*(Q(1, 2)-x)))
    prove("middle chord midpoint", circle + [0 <= y, 2*y <= a],
          And(4*y*s <= c, 2*y*s <= c*a))
    length, later, later_product = Reals("length later later_product")
    prove("end chord midpoint", circle + [0 <= length, c*length <= 1],
          And(-a <= a-(c*c-s*s)*length, a-(c*c-s*s)*length <= a,
              2*(a-(c*c-s*s)*length) >= -1))
    # If a chord shortens, both endpoint formulas involve the same y.
    prove("shortening implies a long chord",
          [p > 0, later > p, 2*later_product == later*later-1,
           2*s*c == p*p-1, 2*length*s*c == p-2*y,
           2*length*later_product > later-2*y], length*(p+later) > 1)
    prove("shortening midpoint on end branch",
          [0 <= s, s <= c, c <= 1, p > 0, 0 <= e, e <= Q(1, 24),
           p <= later, later <= p+e*s, length*(p+later) >= 1],
          2*(a-(c*c-s*s)*length) <= 1)


def integration():
    L, z, h, r, t = Reals("length corner h r t")
    # A hinge at z inside [0,L] raises the integral relative to midpoint
    # quadrature by no more than L²/8. Off that interval the error is zero.
    prove("hinge quadrature", [0 <= z, z <= L, L*L <= 2],
          (L-z)**2 / 2 - L*If(L/2 >= z, L/2-z, 0) <= Q(1, 4))
    # On the increasing ramp F'=1-th, so the derivative after substitution
    # is 1/(r(1-th)). Its extremum is the size of the downward slope jump.
    prove("slope after substitution", [0 <= h, h <= 1, r > 0, 0 <= t, t <= Q(1, 25)],
          And(r*(1-t) > 0, r*(1-t) <= r*(1-t*h)))
    prove("wall and center clearances", [],
          And(2*Q(708, 1000)**2 > 1, Q(1415, 1000)**2 > 2, Q(7075, 10000)**2 > Q(1, 2)))


if __name__ == "__main__":
    projection()
    chords()
    integration()
