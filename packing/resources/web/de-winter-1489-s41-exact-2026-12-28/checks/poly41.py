"""Independent check: the record's minimal polynomial for s(41) (n-041.md, Kingbird) under s = 7 - z
equals the source's coefficients.txt; isolate the root and compare with T-155's rational side."""
import re, sys, hashlib
from fractions import Fraction
import sympy as sp
case, coeffs = sys.argv[1], sys.argv[2]
for f in sys.argv[1:]:
    print('input', f.split('/')[-1], hashlib.sha256(open(f, 'rb').read()).hexdigest())
text = open(case).read()
m = re.search(r"minimal_polynomial: (.*)=0", text)
poly = m.group(1)
s, z = sp.symbols('s z')
terms = re.findall(r'([+-]?[0-9]+)(s(?:\^\{?([0-9]+)\}?)?)?', poly.replace(' ', ''))
cs = {}
for c, sv, e in terms:
    k = (int(e) if e else 1) if sv else 0
    cs[k] = cs.get(k, 0) + int(c)
P = sp.Poly(sum(sp.Integer(c)*s**k for k, c in cs.items()), s)
print('record degree', P.degree(), 'leading', P.LC())
Q = sp.Poly(P.as_expr().subs(s, 7 - z), z)
src = [int(l) for l in open(coeffs).read().split()]
S = sp.Poly(src, z)
print('source degree', S.degree(), 'leading', S.LC())
print('identical after s = 7 - z:', Q == S, '; proportional:', sp.simplify(Q.as_expr()*S.LC() - S.as_expr()*Q.LC()) == 0)
print('content of source poly', sp.gcd_list(src), 'primitive', S.primitive()[0] == 1)
# isolate root in (0.073306, 0.073307)
roots = S.intervals(inf=Fraction(73306, 10**6), sup=Fraction(73307, 10**6), eps=Fraction(1, 10**45))
print('roots in (0.073306,0.073307):', len(roots))
(a, b), mult = roots[0]
L_lo, L_hi = 7 - b, 7 - a
print('L* in [', sp.N(L_lo, 40), ',', sp.N(L_hi, 40), ']')
# T-155 rational side exact form from verified_upper_bound
vm = re.search(r"verified_upper_bound:\n    value: '([0-9.]+)'\n    exact_form: ([0-9]+)/([0-9]+)", text)
T155 = Fraction(int(vm.group(2)), int(vm.group(3)))
print('verified upper exact side', sp.N(sp.Rational(T155.numerator, T155.denominator), 40))
print('verified side - L* in [', sp.N(T155 - Fraction(L_hi), 5), ',', sp.N(T155 - Fraction(L_lo), 5), ']')
print('irreducible over GF(7):', sp.Poly(src, z, modulus=7).is_irreducible, 'degree mod 7', sp.Poly(src, z, modulus=7).degree())
