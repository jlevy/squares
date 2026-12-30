"""Separate verification of the final rigid configuration and the AB exclusion.
Inputs are two labelled region files, the earlier angular/face premises, the single
algebraic coordinate certificate and lists of nonnegative multipliers. No imports
from the generating verifier or symbolic solver.
"""
import json,struct
from functools import lru_cache
from itertools import product
from pathlib import Path
import check as alg
from check import check,R
here=Path(__file__).resolve().parent
src=here.parent/'S41-Exact-Hard'
S=10**36
WEIGHT=10**14
def ceil(a,b):return -((-a)//b)
def coerce(x):return x if isinstance(x,B)else B(S*x,S*x)
class B:
    __slots__=('l','h')
    def __init__(self,l,h):
        check(type(l)==type(h)==int and l<=h,'empty or inexact interval')
        self.l=l;self.h=h
    def __neg__(self):return B(-self.h,-self.l)
    def __add__(self,o):
        t=coerce(o);return B(self.l+t.l,self.h+t.h)
    __radd__=__add__
    def __sub__(self,o):return self+(-o)
    def __rsub__(self,o):return (-self)+o
    def __mul__(self,o):
        t=coerce(o)
        a=(self.l*t.l,self.l*t.h,self.h*t.l,self.h*t.h)
        return B(min(a)//S,ceil(max(a),S))
    __rmul__=__mul__
    def __truediv__(self,o):
        t=coerce(o)
        check(t.l>0,'nonpositive denominator')
        return B(self.l*S//(t.l if self.l<0 else t.h),ceil(self.h*S,t.h if self.h<0 else t.l))
    def maxabs(self):return max(self.h,-self.l)
    def intersect(self,t):return B(max(self.l,t.l),min(self.h,t.h))
def const(x):return B(x,x)
def narrow(x):return B(x.lo*S//alg.S,ceil(x.hi*S,alg.S))
def interval(it):
    v=list(it);return B(min(t.l for t in v),max(t.h for t in v))
def add(p,q):return p[0]+q[0],p[1]+q[1]
def diff(p,q):return p[0]-q[0],p[1]-q[1]
def rotate(p,k=1):
    for _ in range(k%4):p=-p[1],p[0]
    return p
def dot(p,q):return p[0]*q[0]+p[1]*q[1]
def corner(e,m,h):
    return tuple(h*x for x in add(rotate(e,m+2),rotate(e,m+3)))
def axis(i,k):return rotate(DIR[i if i>=26 else 0],k)
zero=coerce(0);half=const(S//2)
common=[(26,27,1),(26,28,2),(27,29,2),(27,30,2),(28,29,1),(29,30,1),
 (30,31,2),(30,32,1),(31,33,1),(32,34,1),(33,35,1),(36,37,2),(37,39,3),
 (38,39,2),(39,40,2)]
short=(29,31,2)
contacts=[(18,27,3,2),(26,14,0,0),(26,8,3,3),(30,22,0,0),(34,39,1,1),
 (35,40,1,1),(36,25,0,0),(38,24,0,0),(5,31,1,0),(-1,28,1,0),(-1,37,0,3),(-1,40,0,3)]
tilted=range(26,41)
moving=[r for r,g in enumerate(contacts)if g[1]in tilted]
retained=[(i,k)for i in tilted for k in range(3) if not (32<=i<=35 and k==0 or i in (36,38)and k==1)]
terms=retained+[(i,3)for i in tilted]+[(r,j)for r in moving for j in ('n','r')]
def algebra():
    alg.degree();alg.z=alg.isolate()
    a=json.loads((here/'coordinates.json').read_text())
    e=[(R(c),R(s)) for c,s in a['orientation']]
    check([k for x,y,k in a['squares']]==[0]*26+[1]*10+[2]*5,'frames')
    X=[(R(x),R(y))for x,y,k in a['squares']]
    d=[e[k]for x,y,k in a['squares']]
    one=R([1,1]);h=R([2,1]);H=R([2,7,-1])
    def eq(x):check(x.sign()==0,'required contact')
    eq(e[0][0]-one);eq(e[0][1])
    for c,s in e:eq(c*c+s*s-one)
    for i,j,k in common+[short]:eq(dot(rotate(d[i],k),diff(X[j],X[i]))-one)
    targets={8:(H-one,one-H),14:(H-one,H-R([1,5])),22:(H-R([1,3]),H-R([1,4])),
             24:(H-R([1,4]),H-R([1,2])),25:(H-R([1,5]),H-one)}
    for i,j,k,m in contacts:
        w=add(X[j],corner(d[j],m,h))
        if i==-1:eq(w[k]+H)
        else:
            eq(dot(rotate(d[i],k),diff(w,X[i]))-h)
            if j in targets:
                for s in diff(w,targets[j]):eq(s)
            if i==18:eq(w[1]-H+R([1,4]))
            if i==5:eq(w[1]+H-one)
    print('PASS exact zero offsets from the one-variable packing.')
    return [tuple(map(narrow,v))for v in X],[tuple(map(narrow,v))for v in d]
cuts=list(map(int,(src/'grid_192_48.h').read_text().split('={',1)[1].split('}',1)[0].split(',')))
check(len(cuts)==193 and cuts[0]==0 and cuts[-1]==4096 and all(0<b-a<=34 for a,b in zip(cuts,cuts[1:])),'angles')
@lru_cache(None)
def ray(k):
    u=cuts[k];v=4096
    return coerce(v*v-u*u)/(v*v+u*u),coerce(2*u*v)/(v*v+u*u)
def bin_data(case):
    buf=(src/f'p{case}1.remain').read_bytes()
    samples={i:[] for i in tilted};pos=0;pairs=set()
    while pos<len(buf):
        i,k,n,l=struct.unpack_from('<4i',buf,pos);pos+=16
        check(i in range(41) and i==l and 0<=k<192 and 3<=n<=16 and (i,k)not in pairs,'record')
        pairs.add((i,k))
        xy=struct.unpack_from('<'+str(2*n)+'f',buf,pos);pos+=8*n
        if i<26:continue
        check(all(abs(a)<14000000 and int(a)==a for a in xy),'coordinates')
        displacements=[diff((coerce(int(x))/4000000,coerce(int(y))/4000000),POS[i])for x,y in zip(xy,xy[n:])]
        for j in (k,k+1):
            u=ray(j);t=dot(axis(i,1),u)/dot(axis(i,0),u)
            check(2*t.maxabs()<S,'slope')
            samples[i].extend((v,u,t)for v in displacements)
    return samples
class Regions:
    def __init__(self,case):
        self.samples=bin_data(case);g={}
        for i,k in retained:
            if k==2:
                g[i,k]=interval(t for v,u,t in self.samples[i])
                g[i,3]=B(0,ceil(g[i,k].maxabs()**2,4*S))
            else:
                g[i,k]=interval(dot(axis(i,k),v)+t*dot(axis(i,k+1),v)for v,u,t in self.samples[i])
        for r in moving:
            i,j,k,m=contacts[r]
            for a,h in enumerate(('n','r')):g[r,h]=self.project(j,m,axis(i,k+a))
        check(set(g)==set(terms) and len(terms)==68,'components')
        self.initial=g
    @lru_cache(None)
    def project(self,i,m,a):
        # Linear interpolation of a rotated corner has error <= width^2/8.
        loss=35*S//1000000
        check(68**2*S<=loss*8*4096**2,'interpolation')
        nom=corner(DIR[i],m,half)
        return interval(dot(a,diff(add(v,corner(u,m,half)),nom))for v,u,t in self.samples[i])+B(-loss,loss)
# Affine forms are dictionaries. The key None denotes the constant term.
def combine(*lines):
    result={}
    for line in lines:
        for i,v in line.items():result[i]=result.get(i,zero)+v
    return result
def scale(a,factor):
    return {i:v*factor for i,v in a.items()}
def sub(a,b):return combine(a,scale(b,-1))
def shift(a,t):return combine(a,{None:coerce(t)})
def field(i,k):return {(i,k):coerce(1)}if i>=26 else {}
def slope(i):return field(i,2)
def evaluation(a,g):
    r=zero
    for i,x in a.items():r+=x if i is None else x*g[i]
    return r
def face(i,k,s):
    return sub(scale(field(i,k%2),1 if k%4<2 else -1),scale(slope(i),s))
def relax(a,b,X,Y):
    # For endpoints x,y expand (a-x)(b-y). Like ends give lower bounds.
    def plane(x,y):
        return shift(combine(scale(a,const(y)),scale(b,const(x))),-(const(x)*const(y)))
    return (plane(X.l,Y.l),plane(X.h,Y.h)),(plane(X.l,Y.h),plane(X.h,Y.l))
class Linear:
    def __init__(self,reg,case):
        self.face=[]
        for i,j,k in common+[(29,31,2 if case=='AA'else 1),(26,29,2)]:
            n=axis(i,k);v=axis(i,k+1)
            p=diff(POS[j],POS[i]);b=dot(v,p)
            lower=max(reg.project(i,k+1,v).h,(b+reg.project(j,k,v)).h)-S//2
            upper=min(reg.project(i,k+2,v).l,(b+reg.project(j,k+3,v)).l)+S//2
            f=combine(face(i,k,const(lower)),face(j,k+2,b-const(lower)))
            if (i,j,k)not in common+[short]:f=shift(f,1-dot(n,p))
            self.face.append((i,j,f,upper-lower))
        self.corners=[]
        for i,j,k,m in contacts:
            n=axis(i,k);v=axis(i,k+1);w=corner(DIR[j],m,half)
            s=dot(v,add(diff(POS[j],POS[i]),w)) if i>=26 else zero
            A=face(i,k,s);B0={};C0={};c=zero;d=zero
            if j>=26:
                for e in (m+2,m+3):
                    a=axis(j,e);b=axis(j,e+1)
                    L=face(j,e,dot(w,b))
                    ca,cb=dot(n,a),dot(v,a)
                    check(ca.h<0,'dropped secant sign')
                    B0=combine(B0,scale(L,ca));C0=combine(C0,scale(L,cb))
                    c+=ca;d+=cb
            self.corners.append((i,j,A,B0,C0,c,d))
    def rows(self,g):
        allrows=[];special={}
        for i in tilted:
            T=slope(i);H=field(i,3);l,h=g[i,2].l,g[i,2].h
            for j in range(6):
                a=const((5-j)*l+j*h)/10
                w=1+a*a
                c=(1-a*a)/w;s=(a*2)/w
                allrows.append(sub(shift(scale(T,s*half),(c-1)*half),H))
            allrows.append(sub(H,scale(shift(scale(T,const(l+h)),-(const(l)*const(h))),const(S//4))))
        for i,j,f,width in self.face:
            f=combine(f,field(i,3),field(j,3));d=sub(slope(i),slope(j))
            far=sub(f,scale(d,const(width)))
            x=evaluation(d,g)
            if width>=0:allrows.extend((f,far))
            elif x.l>=0:allrows.append(f)
            elif x.h<=0:allrows.append(far)
            else:
                chord=const(width)*const(x.l)/const(x.h-x.l)
                allrows.append(sub(f,scale(shift(scale(d,-1),const(x.h)),chord)))
        for r,(i,j,A,X,Y,c,d) in enumerate(self.corners):
            A=combine(A,field(i,3))
            if j<26:
                allrows.append(A);continue
            X=combine(X,scale(field(j,3),c));Y=combine(Y,scale(field(j,3),d))
            n={(r,'n'):coerce(1)};v={(r,'r'):coerce(1)}
            for lo,hi in zip(*relax(slope(j),v,g[j,2],g[r,'r'])):
                allrows.extend([sub(combine(n,lo),X),sub(X,combine(n,hi))])
            for lo,hi in zip(*relax(slope(j),n,g[j,2],g[r,'n'])):
                allrows.extend([sub(combine(Y,lo),v),sub(v,combine(Y,hi))])
            if i>=26:
                allrows.extend(sub(sub(A,n),z)for z in relax(slope(i),v,g[i,2],g[r,'r'])[1])
            else:allrows.append(scale(n,-1))
            delta=sub(slope(j),slope(i));special[r,'d']=delta
            span=g.get((r,'d'),evaluation(delta,g))
            allrows.extend(combine(sub(A,X),z)for z in relax(delta,v,span,g[r,'r'])[0])
        return allrows,special
    def normalized(self,g,part):
        out=[]
        for i,j,f,width in self.face[:-1]:
            opposite=sub(f,scale(sub(slope(i),slope(j)),const(width)))
            if width>=0:out.extend((f,opposite))
            else:
                check((i,j)==(29,31),'second short pair')
                out.append((f,opposite)[part])
        for r,(i,j,A,X,Y,c,d) in enumerate(self.corners):
            if j<26:out.append(A)
            else:
                allowance=g[r,'r'].maxabs()*(1+(i>=26))
                out.append(shift(sub(A,X),const(-allowance)))
        return out
class Witness:
    # Each stored row has the form sum(a_j x_j)+b <= 0. Keep the whole interval
    # for each coefficient, then bound the weighted residual on the current box.
    def __init__(self,case):
        self.items=json.loads((src/(case+'.json')).read_text());self.index=0
    def bound(self,objective,sign=1):
        m=self.items[self.index];self.index+=1
        check(len(m)%2==0,'weights')
        v={k:[a.l*sign*WEIGHT,a.h*sign*WEIGHT]for k,a in objective.items()}
        check(all(l==h for l,h in v.values()),'inexact objective')
        for r,w in zip(m[::2],m[1::2]):
            check(type(r)==type(w)==int and 0<=r<len(self.rows) and w>0,'nonnegative multipliers')
            for k,c in self.rows[r].items():
                e=v.setdefault(k,[0,0]);e[0]-=c.h*w;e[1]-=c.l*w
        u=0
        for k,(l,h)in v.items():
            if k is None:u+=S*h
            else:
                x=self.box[k]
                u+=max(l*x.l,l*x.h,h*x.l,h*x.h)
        return ceil(u,S*WEIGHT)
    def use(self,rows,box):
        self.rows=rows;self.box=box
        check(all(k is None or k in box for row in rows for k in row),'unknown variable')
def verify(case):
    w=Witness(case)
    reg=Regions(case);linear=Linear(reg,case)
    g=reg.initial
    for round in range(21 if case=='AA'else 20):
        rows,extra=linear.rows(g)
        w.use(rows,{k:g[k]for k in terms})
        if case=='AB' and round==19:
            h=w.bound({})
            check(h<0,'AB contradiction failed')
            print('PASS AB contradiction, upper bound on zero',h,'/ 10^36')
            break
        new=dict(g)
        targets={k:{k:coerce(1)}for k in terms if k[1]in (2,'n','r')}
        targets.update(extra)
        check(len(targets)==36,'number of bounds')
        for k,f in targets.items():
            bound=B(-w.bound(f,-1),w.bound(f))
            new[k]=g.get(k,evaluation(f,g)).intersect(bound)
        g=new
    if case=='AA':
        check(len(retained)==39,'normalization')
        for part in (0,1):
            w.use(linear.normalized(g,part),{k:B(-S,S)for k in retained})
            m=max(w.bound({k:coerce(1)},sign)for k in retained for sign in (-1,1))
            check(m<S,'normalized displacement')
            print('PASS AA normalized maximum',part,m,'/ 10^36')
    check(w.index==len(w.items)==(1668 if case=='AA'else 1369),'consumption')
    print(case,w.index,'multiplier vectors independently checked.')
if __name__=='__main__':
    POS,DIR=algebra()
    verify('AA');verify('AB')
