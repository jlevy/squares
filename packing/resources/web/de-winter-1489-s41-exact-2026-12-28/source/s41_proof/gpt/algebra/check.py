"""Standard-library-only verification of the upper bound. No numerical solver.
Coordinates are rational polynomials in the single specified real root z.
"""
import json,csv,math
from itertools import combinations
from pathlib import Path
from fractions import Fraction
home=Path(__file__).resolve().parent
proof=home.parent/'S41-Exact-Hard'
if (home/'coefficients.txt').is_file():proof=home
def check(b,why):
    if not b:raise ValueError(why)
P=list(map(int,(proof/'coefficients.txt').read_text().split()))[::-1]
S=10**112
def trim(a):
    while a and not a[-1]:a.pop()
    return a
def mod7(a,b):
    v=[c%7 for c in a]
    trim(v)
    while len(v)>=len(b):
        c=v[-1]*pow(b[-1],-1,7)
        for i,k in enumerate(reversed(b)):v[-i-1]=(v[-i-1]-c*k)%7
        trim(v)
    return v
def degree():
    check(len(P)==43 and P[-1]==144 and math.gcd(*P)==1,'polynomial')
    # Frobenius criterion in characteristic seven.
    h=[x%7 for x in P]
    x=[0,1]
    for i in range(1,43):
        f=[0]*(7*len(x))
        for j,c in enumerate(x):f[7*j]=c
        x=mod7(f,h)
        if i in (6,14,21):
            a=h;b=x+[0,0];b[1]-=1;b=mod7(b,h)
            while b:a,b=b,mod7(a,b)
            check(len(a)==1,'proper factor modulo 7')
    check(x==[0,1],'reducible')
def box(a,l,h):
    # l,h are numerator bounds in units 1/S. Interval Horner with both endpoints.
    lo=hi=0
    for v in reversed(a):
        ends=(lo*l,lo*h,hi*l,hi*h)
        lo=S*v+min(ends)//S;hi=S*v-((-max(ends))//S)
    return lo,hi
def isolate():
    l=73306*S//10**6;u=73307*S//10**6
    check(box(P,l,l)[1]<0<box(P,u,u)[0],'bracket')
    check(box([j*v for j,v in enumerate(P)][1:],l,u)[0]>0,'derivative')
    while u-l>10**5:
        m=(l+u)//2
        a,b=box(P,m,m)
        if a>0:u=m
        elif b<0:l=m
        else:raise ValueError('raise precision')
    check(Fraction(7*S-l,S)<Fraction.from_float(6.92669309446881),'bridge to geometry')
    return l,u
def zero(a):
    # The leading coefficient need not be 1. Pseudo-division multiplies the
    # remainder by a nonzero integer at each step.
    a=trim(list(a))
    while len(a)>=len(P):
        c=a[-1]
        a=[P[-1]*v for v in a]
        for j,t in enumerate(reversed(P)):a[-1-j]-=c*t
        trim(a)
    check(not a,'not a polynomial identity')
class R:
    def __init__(self,x):
        d,*a=x
        check(all(type(t)==int for t in x) and d>0 and len(a)<=42,'coordinate')
        l,u=box(a,*z)
        self.lo=l//d;self.hi=-((-u)//d)
        self.expr=(d,a)
    @classmethod
    def made(cls,lo,hi,expr):
        r=cls.__new__(cls)
        r.lo,r.hi,r.expr=lo,hi,expr
        return r
    def __neg__(self):return self.made(-self.hi,-self.lo,('neg',self))
    def __add__(self,v):return self.made(self.lo+v.lo,self.hi+v.hi,('+',self,v))
    def __sub__(self,v):return self+(-v)
    def __mul__(self,v):
        b=[a*c for a in (self.lo,self.hi)for c in (v.lo,v.hi)]
        return self.made(min(b)//S,-((-max(b))//S),('*',self,v))
    def exact(self):
        op,*args=self.expr
        if type(op)==int:return self.expr
        d,a=args[0].exact()
        if op=='neg':r=(d,[-x for x in a])
        else:
            e,b=args[1].exact()
            if op=='+':
                g=math.gcd(d,e)
                m=[s*(e//g) for s in a]+[0]*max(0,len(b)-len(a))
                for i,v in enumerate(b):m[i]+=v*(d//g)
                r=(d*(e//g),m)
            else:
                check(op=='*','operation')
                m=[0]*(len(a)+len(b))
                for i,v in enumerate(a):
                    for j,w in enumerate(b):m[i+j]+=v*w
                r=(d*e,m)
        self.expr=r
        return r
    def sign(self):
        if self.lo>0:return 1
        if self.hi<0:return -1
        zero(self.exact()[1]);return 0

def check_packing(path):
    # For every directed side of A, every corner of B must clear that side
    # if it is to be used as a separating line. All distances below are doubled.
    raw=json.loads(path.read_text())
    one=R([1,1]);side=R([1,7,-1])
    axes=[]
    for a,b in raw['orientation']:
        c,s=R(a),R(b)
        check((c*c+s*s-one).sign()==0,'axis length')
        axes.append([(c,s),(-s,c),(-c,-s),(s,-c)])
    centres=[];corners=[];directions=[]
    with (proof/'packing41.csv').open()as f:published=list(csv.reader(f))[1:]
    check(len(axes)==3 and len(published)==len(raw['squares'])==41,'input size')
    for i,(rx,ry,k)in enumerate(raw['squares']):
        check(type(k)==int and k in range(3),'axes')
        x,y=R(rx),R(ry);a=axes[k]
        check(int(published[i][0])==i,'index')
        for j,t in enumerate((x,y,*a[0])):
            l,h=map(Fraction,published[i][1+2*j:3+2*j])
            check(l*S<=t.lo<=t.hi<=h*S,'outside supplied intervals')
        centres.append((x+x,y+y));directions.append(a)
        corners.append([(x+x+u+v,y+y+r+s)for (u,r) in a[::2]for (v,s)in a[1::2]])
    walls=touch=0
    for i,c in enumerate(corners):
        for d in (0,1):
            for sign in (-1,1):
                g=min((side-(p[d] if sign>0 else -p[d])).sign()for p in c)
                check(g>=0,'wall '+str(i))
                walls+=g==0
    def gaps(i,j):
        x,y=centres[i]
        for u,v in directions[i]:
            yield [(a-x)*u+(b-y)*v-one for a,b in corners[j]]
    for i,j in combinations(range(41),2):
        verdict=-1
        for a,b in ((i,j),(j,i)):
            for gs in gaps(a,b):
                if min(g.hi for g in gs)<0:continue
                verdict=max(verdict,min(g.sign()for g in gs))
                if verdict==1:break
            if verdict==1:break
        check(verdict>=0,'overlap '+str((i,j)))
        touch+=verdict==0
    check((walls,touch)==(24,84),'contact totals')
    print(f'PASS all 164 wall and 820 pair tests. {walls} wall contacts and {touch} square contacts are exact.')
if __name__=='__main__':
    degree();z=isolate()
    l,h=(7*S-z[1],7*S-z[0])
    check(l//10**32==h//10**32,'uncertain 80th digit')
    print('PASS degree 42. First 80 decimals of L are '+str(l//S)+'.'+str(l%S).zfill(112)[:80])
    check_packing(home/'coordinates.json')
