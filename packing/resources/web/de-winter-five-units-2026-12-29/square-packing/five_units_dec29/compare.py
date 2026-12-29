"""Numerical comparison. This code never establishes coverage of a tile.
The comparisons retain the reported endpoints even when review is pending.
"""
import csv, math
from fractions import Fraction as Q
from pathlib import Path
from collections import Counter

D = Path(__file__).resolve().parent
B = D / 'baseline'

def rows(key):
    with (B/(key+'.csv')).open(encoding='utf-8-sig',newline='') as f:
        return list(csv.DictReader(f))

def endpoints(key,col='side'):
    return {int(r['n']):Q(r[col]) for r in rows(key)}

def pending():
    return {n for x in rows('1434-ranges') for n in range(int(x['first']),int(x['last'])+1)}

def decimal(x,prec=12):
    """Truncate the display only. All comparisons use the fractions."""
    x = Q(x)
    a,b = divmod(int(abs(x)*10**prec),10**prec)
    return ('-' if x<0 else '')+str(a)+(('.'+str(b).zfill(prec)).rstrip('0') if b else '')

def upper_root(x):
    y = Q(x)*10**60
    a = math.isqrt(int(y))
    return Q(a+(a*a<y),10**30)

def scores(with1290=True):
    # Upper enclosures on formula values prevent false wins.
    t = {n:(Q(math.isqrt(n)),'grid or area') for n in range(257,1025)}
    def add(n,x,label):
        if n in t and x>t[n][0]:
            t[n]=(x,label)
    for n in t:
        k = math.isqrt(n)
        m = n-k*k
        if not m:
            continue
        d = (k+1)**2-n
        add(n,min(k+1,upper_root(n+5),4+upper_root((k-4)**2+m)),'#1494 formula')
        if k>=21:
            add(n,Q(1,2)+upper_root(Q(n-k)+Q(1,4)),'T-083')
        if n==k*k+k-5:
            add(n,k+Q(1,2),'T-395')
        if k<=20 and d>=7:
            add(n,upper_root(n+Q(49,8)),'#1325 and #1344')
        if d<=(9 if k+1>=28 else 8):
            add(n,Q(k+1),'fixed deficit')
    for key,col in [('1325','side'),('1330','exact_endpoint'),('1351','side'),('1454','side')]:
        for n,x in endpoints(key,col).items():
            add(n,x,'#'+key)
    for r in rows('other-claims'):
        add(int(r['n']),Q(r['side']),'#'+r['issue'])
    for n,x in endpoints('1344','lower_bound').items():
        add(n,x,'#1344')
    for n,x in endpoints('1461').items():
        add(n,x,'#1461')
    if with1290:
        for n,x in endpoints('1290').items():
            add(n,x,'#1290')
    for r in rows('1494'):
        if with1290 or r['issue']!='1290':
            add(int(r['n']),Q(r['prior']),'prior in #1494')
        add(int(r['n']),Q(r['endpoint']),'#1494')
    for n,x in endpoints('project-before-1494').items():
        add(n,x,'project comparison')
    for n,x in endpoints('calculator','full').items():
        add(n,x,'combined calculator')
    # Monotonicity and the unit border rule. At an integral bound the previous
    # row has the same cap, so the floor below is used only to seek a gain.
    while True:
        old=t.copy()
        for n in range(258,1025):
            if t[n-1][0]>t[n][0]:
                add(n,t[n-1][0],t[n-1][1]+f' via {n-1}')
        for n in range(1024,256,-1):
            j=n+2*math.floor(t[n][0])+1
            if j<=1024 and t[j][0]-1>t[n][0]:
                add(n,t[j][0]-1,t[j][1]+f' via {j}')
        if old==t:
            return t

def comparison():
    b=scores()
    H=endpoints('1344','lower_bound')
    A=endpoints('1290')
    P=pending()
    assert len(P)==457 and P<=A.keys()
    assert H[731]==Q('27.145')
    assert all(b[n][0]>=A[n] for n in P)
    c=Counter(b[n][1].split()[0] for n in P)
    assert c=={'#1290':17,'#1494':201,'#1461':237,'#1344':2},c
    return b

