"""Exact board, upright tiles and rational spot checks.
Uses polygon clipping adapted from Hakan Karakuş's audit.py. See NOTICE.md.
This version handles a board with nonintegral grid spacing.
"""
from fractions import Fraction as F
from hashlib import sha256
from pathlib import Path
from itertools import accumulate
from math import floor, ceil
from random import Random
import subprocess

S, Q, D = 2**32, 48, 32768
unit = Q*D                 # integer length of a tile
massunit = S*unit*unit     # integer mass of one tile
tick = 144*2**44
xp, up = 2**48, 2**50

def check(ok, what):
    if not ok:
        raise ValueError(what)

class Table:
    def __init__(self, path):
        buf = Path(path).read_bytes()
        self.digest = sha256(buf).hexdigest()
        header, *rows = buf.splitlines()
        tag, side, mesh, scale, h = header.split()
        check((tag, side, mesh, scale)==(b'SHRINK',b'18',b'48',b'4294967296'), 'bad header')
        self.gap = int(h)
        check(1 <= self.gap <= 32, 'bad gap')
        self.step = w = D-self.gap
        check(len(rows)==441, 'row count')
        z = [list(map(int, row.split())) for row in rows]
        check(all(len(row)==432 and min(row)>=0 and max(row)<=8*S for row in z), 'bad data')
        check(all(z[i][j]==z[j][i] for i in range(432) for j in range(i)), 'asymmetric area')
        a = [row+row[::-1] for row in z[:432]]
        self.cells = a+a[::-1]
        l = [[0]*864]+[row+row[::-1] for row in z[432:]]
        self.lines = l+l[-2::-1]
        self.mass = sum(map(sum,self.cells))*w**2 + 2*unit*w*sum(map(sum,self.lines))
        check(self.mass < 316*massunit, 'over budget')
    def describe(self):
        print('SHA256', self.digest)
        print('Side', F(18*self.step,D), float(F(18*self.step,D)))
        print('Mass', self.mass, '/', massunit, '=', float(F(self.mass,massunit)))
        print('Gap to 316', F(316*massunit-self.mass, massunit))

def upright(tab):
    """Minimize the mass of open axis-parallel unit tiles by bilinear interpolation."""
    w=tab.step
    right=(864*w-unit)//2
    check(2*right==864*w-unit,'half board')
    X=sorted({0,right}|{i*w-s for s in (0,unit) for i in range(865) if 0<=i*w-s<=right})
    knot=[(*divmod(t,w),*divmod(t+unit,w)) for t in X]
    def sweep(row):
        p=list(accumulate(row,initial=0))
        return [(p[j]-p[i])*w+a*row[j]-b*row[i] for i,b,j,a in knot]
    area=[sweep(row) for row in tab.cells]
    line=[sweep(row) for row in tab.lines]
    live=[[j for j in range(1,18) if x<j*Q*w<x+unit] for x in X]
    # Open intervals omit a charged line exactly on the tile boundary.
    chord=[[sum(line[j][i] for j in kk)*unit for i in range(len(X))] for kk in live]
    best=10**100
    for i,strip in enumerate(zip(*area)):
        row=sweep(strip)
        for j in range(i+1):
            t=row[j]+chord[i][j]+chord[j][i]
            if t<best: best,loc=t,(X[i],X[j])
    print('Upright knots per axis',len(X),'unordered pairs',len(X)*(len(X)+1)//2)
    print('Upright minimum excess',F(best-massunit,massunit),float(F(best-massunit,massunit)),
          'at starts', *(str(F(p,unit)) for p in loc))
    check(best>massunit, 'upright failure')
    return best

# Polygon coordinates below are in units of one density cell.
def clip(p, axis, z, sgn):
    out = []
    if not p:
        return out
    a = p[-1]
    for b in p:
        u = sgn * (a[axis] - z)
        v = sgn * (b[axis] - z)
        if u * v < 0:
            t = u / (u - v)
            out.append(tuple((x + t * (y - x) for x, y in zip(a, b))))
        if v >= 0:
            out.append(b)
        a = b
    return out


def strip(p, axis, i):
    return clip(clip(p, axis, i, 1), axis, i + 1, -1)


def area(p):
    return abs(sum((a[0] * b[1] - a[1] * b[0] for a, b in zip(p, p[1:] + p[:1])), F(0))) / 2


def exact(tab, x, y, u):
    a,r=tab.cells,tab.lines
    side=F(unit,tab.step)
    U=S*side**2
    N = len(r) - 1
    c = side * (1 - u * u) / (1 + u * u)
    s = 2 * side * u / (1 + u * u)
    p = [(x, y + c), (x + s, y), (x + c + s, y + s), (x + c, y + s + c)]
    check(area(p) == side * side and 0 < s <= c and (min(x, y) >= 0) and (max(x, y) + c + s < N * Q), 'bad pose')
    area_sum = F(0)
    mass = F(0)
    line_mass = F(0)
    for i in range(floor(x), ceil(x + c + s)):
        block = strip(p, 0, i)
        low, high = (min((y0 for _, y0 in block)), max((y0 for _, y0 in block)))
        for j in range(floor(low), ceil(high)):
            val = area(strip(block, 1, j))
            area_sum += val
            mass += val * a[i][j]
    check(area_sum == side * side, 'cell partition failed')
    for ax in (0, 1):
        for j in range(1, N):
            cut = clip(clip(p, ax, j * Q, 1), ax, j * Q, -1)
            if not cut:
                continue
            ends = [z[1 - ax] for z in cut]
            lo, hi = (min(ends), max(ends))
            for k in range(floor(lo), ceil(hi)):
                line_mass += (min(k + 1, hi) - max(lo, k)) * r[j][k]
    return (mass / U - 1, (mass + side * line_mass) / U - 1)


def spots(tab, exe, cert, n=32):
    """Compare two box bounds with independent, exact clipping at rational poses."""
    rng = Random(316)
    queries=[]
    cell=tab.step*2**31
    for i in range(n):
        x=rng.randrange(101*xp)
        y=rng.randrange(101*xp)
        u=rng.randrange(1,up*41//100)
        if i%4==0:
            x=Q*cell*rng.randrange(9)+rng.randrange(1,5000)
            u=rng.randrange(1,up >> rng.randrange(6,37))
        if i%4==1:
            y=cell*rng.randrange(401)+rng.randrange(1,5000)
        if i%4==2:
            u=rng.randrange(1,up//8192)
            y=Q*cell*rng.randrange(1,9)-rng.randrange(1,5000)
        t=rng.randrange(4,17)
        dx=xp>>t
        dy=dx>>1
        du=min(up>>(t+5),up*414//1000-u)
        queries.append((max(x-dx,0),x+dx,max(y-dy,0),y+dy,max(u-du,0),u+du))
        queries.append((x,x,y,y,u,u))
    text=''.join(' '.join(map(str,p))+'\n' for p in queries)
    r=subprocess.run([str(exe),str(cert)],input=text,text=True,capture_output=True,check=True)
    out=r.stdout.splitlines()[1:]
    check(len(out)==len(queries),'missing probe output')
    err=0
    count=0
    seen=[0,0]
    cache={}
    for i,(query,result) in enumerate(zip(queries,out)):
        x0,x1,y0,y1,u0,u1=query
        x,y,u=(x0+x1)//2,(y0+y1)//2,(u0+u1)//2
        tests=[(x,y,max(1,u))]
        if i%2==0:
            tests.extend([(x0,y1,max(1,u0)),(x1,y0,u1)])
        ar,first,direct=map(int,result.split())
        for j,bound in enumerate((first,direct)):
            seen[j]+=int(bound>-(1<<61))
        for t,p in enumerate(tests):
            xx,yy,uu=p
            if p not in cache:
                cache[p]=exact(tab,F(xx,cell),F(yy,cell),F(uu,up))
            area_excess,z=cache[p]
            if t==0:
                err=max(err,abs(area_excess*tick-ar))
            check(max(first,direct)<=z*tick,'invalid bound on '+str(query))
            check(z>0,'underweight test square')
            count+=1
    check(err<512*4096 and min(seen)>0,'unexpected diagnostic result')
    print(count,'exact comparisons for',len(cache),'distinct poses and',len(out),'boxes')
    print('Centre area error below',floor(err)+1,'ticks. Finite first-order and direct bounds',*seen)
    for x,y,u in [('261/34','24/7','3/8'),('6.75398','0.5336','0.3099'),('7/10','18/5','1/3')]:
        _,z=exact(tab,F(x)*unit/tab.step,F(y)*unit/tab.step,F(u))
        check(z>0,'challenge failed')
        print('Challenge',x,y,u,'excess',float(z))
