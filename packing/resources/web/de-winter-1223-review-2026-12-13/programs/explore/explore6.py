"""Exploration only: finite-difference check of constraint gradients (sections, corner-edge, walls)."""
import mpmath as mp
mp.mp.dps = 50
def rot(th): return ((mp.cos(th), mp.sin(th)), (-mp.sin(th), mp.cos(th)))  # u, v
def dot(a, b): return a[0]*b[0] + a[1]*b[1]
# two parallel squares: i at (0,0) angle th0, j at e*1 + f*0.3
th0 = mp.mpf('0.3')
u, v = rot(th0)
ci = (mp.mpf(0), mp.mpf(0))
cj = (u[0]*1 + v[0]*mp.mpf('0.3'), u[1]*1 + v[1]*mp.mpf('0.3'))
s = mp.mpf('0.1')
def section(ci, thi, cj, thj, s):
    ei, fi = rot(thi)
    ej, fj = rot(thj)
    # line c_i + s f_i + tau e_i ; exit from i at tau=1/2 ; entry into j: ej.(p - cj) = -1/2
    rel = (ci[0]-cj[0], ci[1]-cj[1])
    tau_j = (-mp.mpf(1)/2 - dot(ej, rel) - s*dot(ej, fi)) / dot(ej, ei)
    return tau_j - mp.mpf(1)/2
h0 = section(ci, th0, cj, th0, s)
print('h0', h0)
eps = mp.mpf(10)**-20
def fd(fun):
    return (fun(eps) - fun(-eps)) / (2*eps)
print('d/dthi', fd(lambda e: section(ci, th0+e, cj, th0, s)), 'expected s =', s)
df = dot(v, (cj[0]-ci[0], cj[1]-ci[1]))
print('d/dthj', fd(lambda e: section(ci, th0, cj, th0+e, s)), 'expected df - s =', df - s)
print('d/dcj.e', fd(lambda e: section(ci, th0, (cj[0]+e*u[0], cj[1]+e*u[1]), th0, s)), 'expected 1')
print('d/dci.e', fd(lambda e: section((ci[0]+e*u[0], ci[1]+e*u[1]), th0, cj, th0, s)), 'expected -1')
print('d/dcj.f', fd(lambda e: section(ci, th0, (cj[0]+e*v[0], cj[1]+e*v[1]), th0, s)), 'expected 0')
