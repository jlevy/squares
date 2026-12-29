"""Generate a one-variable packing. Only the result and check.py are needed for verification."""
from pathlib import Path
import math,sys,json
from functools import reduce
from fractions import Fraction
from sympy.polys.fields import field
from sympy import QQ,Poly,symbols,subresultants
base=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(base/'S41-Exact-Hard'))
import reference as old
K0,H0,p0,q0=field('H,p,q',QQ)
eqs,_,_=old.geometry(H0,p0,q0)
H,p,q,z=symbols('H p q z')
a,b,c=[e.numer.as_expr()for e in eqs]
a0=a.subs(H,0);a1=a.coeff(H)
B,C=[(u.subs(H,0)*a1-u.coeff(H)*a0).expand()for u in (b,c)]
sq=subresultants(B,C,q)
L=Poly(sq[-2],q)
F,=[f for f,m in Poly(sq[-1],p).factor_list()[1]if f.degree()==42]
sp=subresultants(F.as_expr(),a.subs(H,(7-z)/2),p)
M=Poly(sp[-2],p)
T=Poly(sp[-1],z).primitive()[1]
if T.LC()<0:T=-T
assert L.degree()==M.degree()==1
assert list(map(int,T.all_coeffs()))==list(map(int,(base/'S41-Exact-Hard/coefficients.txt').read_text().split()))
print('degrees',F.degree(),T.degree(),Poly(L.nth(1),p).degree(),Poly(M.nth(1),z).degree(),flush=True)
mod=list(map(int,reversed(T.all_coeffs())))
def trim(n):
    while n and not n[-1]:n.pop()
    return n
def mul(x,y):
    if not x or not y:return []
    v=[0]*(len(x)+len(y)-1)
    for i,c in enumerate(x):
        if c:
            for j,d in enumerate(y):v[i+j]+=c*d
    return trim(v)
class R:
    def __init__(self,num,den=1):
        if type(num)==int:num=[num]
        num=trim(num)
        while len(num)>=len(mod):
            m=num[-1];g=math.gcd(m,mod[-1]);s=mod[-1]//g;t=m//g
            if s!=1:
                den*=s;num=[s*x for x in num]
            for j,d in enumerate(reversed(mod)):num[-1-j]-=d*t
            trim(num)
        g=math.gcd(den,*num)
        if den<0:g=-g
        self.n=[x//g for x in num];self.d=den//g
    def __add__(self,b):
        if isinstance(b,int):b=R(b)
        n=[c*b.d for c in self.n]+[0]*max(0,len(b.n)-len(self.n))
        for i,v in enumerate(b.n):n[i]+=v*self.d
        return R(n,self.d*b.d)
    __radd__=__add__
    def __neg__(self):return R([-x for x in self.n],self.d)
    def __sub__(self,b):return self+(-b)
    def __rsub__(self,b):return b+(-self)
    def __mul__(self,b):
        if isinstance(b,int):return R([x*b for x in self.n],self.d)
        return R(mul(self.n,b.n),self.d*b.d)
    __rmul__=__mul__
    def __truediv__(self,b):
        if isinstance(b,int):return R(list(self.n),self.d*b)
        inverse=inv(tuple(b.n))
        return self*inverse*b.d
    def data(self):return [self.d]+self.n
from functools import lru_cache
@lru_cache(None)
def inv(n):
    # Primitive pseudo-remainders. Each pair (u,a) records u == a*n modulo mod.
    u,a=list(mod),[]
    v,b=list(n),[1]
    while len(v)>1:
        while len(u)>=len(v):
            k=len(u)-len(v)
            g=math.gcd(u[-1],v[-1]);c=v[-1]//g;d=u[-1]//g
            def step(x,y):
                z=[c*t for t in x]+[0]*max(0,k+len(y)-len(x))
                for i,t in enumerate(y):z[i+k]-=d*t
                return trim(z)
            u,a=step(u,v),step(a,b)
            g=math.gcd(*u,*a)
            if g>1:u,a=[t//g for t in u],[t//g for t in a]
        u,v=v,u;a,b=b,a
    assert len(v)==1
    r=R(b,v[0])
    assert (r*R(list(n))).data()==[1,1]
    return r
def ev(f,v,x):
    val=R(0)
    for t in Poly(f,v).all_coeffs():val=val*x+int(t)
    return val
Z=R([0,1])
P=-ev(M.nth(0),z,Z)/ev(M.nth(1),z,Z)
Q=-ev(L.nth(0),p,P)/ev(L.nth(1),p,P)
print('identified both parameters',flush=True)
equations,axes,pts=old.geometry((7-Z)/2,P,Q)
assert all(not x.n for x in equations)
data=dict(orientation=[[x.data(),y.data()]for x,y in axes],squares=[[x.data(),y.data(),k]for x,y,k in pts])
(base/'algebra/coordinates.json').write_text(json.dumps(data,separators=(',',':'))+'\n')
print('41 centres, 3 orientations, 3 contact equations exact.',flush=True)
