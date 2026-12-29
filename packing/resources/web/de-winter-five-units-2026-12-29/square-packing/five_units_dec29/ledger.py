"""Reconstruct the numerical theorem and individual comparisons from input tables."""
import csv, io, math
from collections import Counter
from dataclasses import dataclass
from fractions import Fraction as Q
from pathlib import Path
from compare import comparison, decimal, endpoints, pending, rows
from proofcheck import ROOT, area_table, periodic_table, require, digest

# Thresholds for the five-unit release.
WIDE=MIDDLE=SMALL=Q(5)
GRID=Q(49,8)
GAPS=(442,485,530,577,578,626,627,677,678,730,731,785,786,787,
      842,843,844,901,902,903,962,963,964,965)

def files(kind):
    return sorted((ROOT/kind).glob('*.txt'))

def key(path):
    return path.relative_to(ROOT).as_posix()

def display(x):
    v=decimal(x)
    return v if Q(v)==x else str(x)

def checktable(file,items,build):
    f=io.StringIO()
    csv.writer(f,lineterminator='\n').writerows(items)
    data=f.getvalue().encode('utf-8')
    path=ROOT/file
    if build:
        path.write_bytes(data)
    else:
        require(path.read_bytes()==data,'Mismatch in '+file)

@dataclass(frozen=True)
class Claim:
    side: Q
    source: str
    n0: int
    shifts: int=0
    borders: int=0
    strict: bool=False
    def score(self):
        return self.side, self.strict, -self.borders, -self.shifts
    def relation(self):
        return '>' if self.strict else '>='
    def origin(self):
        return self.n0 + math.floor(self.side)**2 - (math.floor(self.side)+self.borders)**2

def offer(d,n,v):
    if n not in d or v.score()>d[n].score():
        d[n]=v

def derive(d,n0,L,path,j=0,strict=False):
    """Integer border and monotonicity. A row is indexed by floor(sqrt(n))."""
    h=math.floor(L)
    require(h*h<n0<=(h+1)**2,'Index outside the source row')
    for k in range(min(31,h),15,-1):
        m=n0-h*h
        z=k*k+m
        if z>=(k+1)**2:
            break
        claim=Claim(L-h+k,path,n0,j,h-k,strict)
        require(claim.origin()==z and z>=257,'Border transfer')
        offer(d,z,claim)

def close(d):
    for k in range(16,32):
        for n in range(k*k+2,(k+1)**2):
            if n-1 in d:
                offer(d,n,d[n-1])
    return d

def analyse(paths,prices):
    d={}
    for path in paths:
        name=key(path)
        if path.parent.name=='area':
            n,L,M,_=area_table(path,windows=False)
            require(path.name=='A-'+str(n)+'-'+display(L)+'.txt','Area label')
            prices.append([name,digest(path),display(L),str(M),'','',0,display(L),n,str(M),str(n-M)])
            derive(d,n,L,name,strict=True)
        else:
            L,C,S,P,T=periodic_table(path)
            h=math.floor(L)
            require(16<=h<=31 and h<L and S>=h and P>=1,'Repeat range or nonmonotone excess')
            if path.parent.name=='periodic':
                require(path.name=='W-'+display(L)+'-'+digest(path)[:6]+'.txt','Period label')
            else:
                require(Q(path.stem)==L,'Historical label')
            for j in range(32-h):
                cost=C+2*j*S+j*j*P
                n=math.floor(cost)+1
                if n>=(h+j+1)**2:
                    continue
                require(cost<n and cost>=n-1,'Threshold error')
                prices.append([name,digest(path),display(L),str(C),str(S),str(P),j,
                               display(L+j),n,str(cost),str(n-cost)])
                derive(d,n,L+j,name,j)
    return close(d)

def old_support(historical):
    # Explicit numerical premises only, with no rounded square roots.
    d=historical.copy()
    for tag,col in [('1344','lower_bound'),('1290','side'),('1494','endpoint')]:
        for n,x in endpoints(tag,col).items():
            if 441<n<1024 and math.isqrt(n)<x<math.isqrt(n)+1:
                derive(d,n,x,'#'+tag)
    return close(d)

def small_rows(n):
    k=math.isqrt(n)
    K=k+1
    d=K*K-n
    if k<=8:
        if k==8 and d<=6:
            return Q(K*K),'=',str(K),'s(75) = 9 / #1309'
        if d<=5:
            return (Q(K*K),'=',str(K),{6:'s(44) = 7',7:'s(59) = 8',8:'s(76) = 9'}[k])
        r=next(r for r in rows('1325') if int(r['n'])==n)
        x=Q(r['side'])
        require(r['relation'] in ('>','>=','='),'Prior relation')
        return x*x,r['relation'],display(x),'#1325'
    if k<=20:
        if d<=6:
            return Q(K*K),'=',str(K),'six deletions / #1290 and s(190)'
        return n+GRID,'>','sqrt('+str(n+GRID)+')','#1325 and #1344'
    if d<=8:
        return Q(K*K),'=',str(K),{22:'#1416',23:'#1405'}.get(K,'#1399')
    return None

def enough(z,n,w):
    return z is not None and z.side*z.side>n+w

def targets(n):
    k=math.isqrt(n)
    return SMALL if k==6 else MIDDLE if k==7 else WIDE

def evaluate(build=False):
    b=comparison()
    prices=[['file','sha256','base_side','C','S','P','inserted_periods','tested_side','first_n','total_cost','strict_mass_slack']]
    history=analyse(files('historical'),prices)
    support=old_support(history)
    new=analyse(files('area')+files('periodic'),prices)
    require(all(b[n][0]>=x.side for n,x in history.items()),'Old period beyond the baseline')
    checktable('prices.csv',prices,build)
    needed=set()
    used=set()
    basefiles=set()
    prior_counts=Counter()
    ledger=[['n','k','offset','in_website_range','target_waste','relation','lower_side','lower_side_squared','proof_input','first_n','periods','borders','extra_tiles_by_monotonicity']]
    costs=Counter()
    oldfail={v:[] for v in [Q(5),Q('5.25'),Q('5.5'),Q(6)]}
    unresolved=[]
    for n in range(37,1024):
        k=math.isqrt(n)
        if k*k==n:
            continue
        K=k+1
        w=targets(n)
        require(5<=w<6,'Unstated scope')
        s=small_rows(n)
        # Exact grid, small integer rows and the earlier 49/8 family.
        if s:
            sq,rel,text,src=s
            rest=['']*4
            lane='prior result'
        else:
            for d,miss in oldfail.items():
                if b[n][0]**2<=n+d:
                    miss.append(n)
            if enough(history.get(n),n,w):
                z=history[n]
                basefiles.add(z.source)
                lane='old periodic'
            elif enough(support.get(n),n,w):
                z=support[n]
                prior_counts[z.source]+=1
                lane='other prior'
            elif enough(new.get(n),n,w):
                z=new[n]
                if z.side>b[n][0]:
                    needed.add(z.source)
                lane='new certificate'
                used.add(z.source)
            else:
                unresolved.append(n)
                continue
            sq=z.side*z.side
            text=display(z.side)
            rel=z.relation()
            src=z.source
            rest=[z.n0,z.shifts,z.borders,n-z.origin()]
            require(rest[-1]>=0 and z.origin()-k*k==z.n0-(k+z.borders)**2,'Origin')
        if not (sq==K*K and rel=='='):
            require(sq>n+w,'Too little certified waste at '+str(n))
        require(sq<=K*K,'Side exceeds the grid')
        costs[lane]+=1
        ledger.append([n,k,n-k*k,int(n<=1000),display(w),rel,text,str(sq),src,*rest])
    require(not unresolved,'Insufficient supporting rows '+str(unresolved))
    require(len(ledger)==963 and sum(r[3] for r in ledger[1:])==939,'Nonsquare count')
    require(len(oldfail[Q(5)])==19 and set(oldfail[Q(5)])==set(GAPS)-{578,627,678,731,843},'Five-unit gaps')
    require(len(oldfail[Q('5.25')])==23,'Quarter-unit gaps')
    checktable('family.csv',ledger,build)
    primary=sorted([n for n in new if n<=1000 and new[n].side>b[n][0]])
    records=[['n','prior_source','prior_side','relation','new_bound',
              'gain_over_prior','in_1434','source',
              'first_n','periods','borders','additional_tiles']]
    pend=pending()
    original=endpoints('1290')
    allpaths=set()
    for n in primary:
        z=new[n]
        origin=z.origin()
        g=z.side-b[n][0]
        allpaths.add(z.source)
        require(g>0 and origin<=n and math.isqrt(origin)==math.isqrt(n),'Individual comparison')
        records.append([n,b[n][1],display(b[n][0]),z.relation(),display(z.side),
                        decimal(g),int(n in pend),
                        z.source,z.n0,z.shifts,z.borders,n-origin])
    checktable('improvements.csv',records,build)
    checktable('family-files.csv',[['proof_input']]+[[v] for v in sorted(used)],build)
    report=[['n','side_in_1290','earlier_best','earlier_source','survived_before_this_work',
             'new_result_if_higher','gain_over_1290_if_replaced_by_this_work','best_side']]
    left=[]
    for n in sorted(pend):
        survivor=b[n][0]==original[n]
        high=new[n].side if n in primary else None
        best=max(b[n][0],high or 0)
        if best<=original[n]:
            left.append(n)
        report.append([n,display(original[n]),display(b[n][0]),b[n][1],int(survivor),
                       display(high) if high else '',decimal(high-original[n]) if high else '',display(best)])
    checktable('pending.csv',report,build)
    require(len([n for n in pend if b[n][0]==original[n]])==17,'Original survivors')
    print('FAMILY',len(ledger)-1,'nonsquares including 939 at n <= 1000. All rows covered.')
    print('Inputs',dict(costs),'new files for family',len(used),'historical files used',len(basefiles))
    print('Other prior results',dict(prior_counts))
    print('Earlier shortfalls at k=21..31 through d>=9',[(display(d),len(profile)) for d,profile in oldfail.items()])
    print('INDIVIDUAL',len(primary),'higher than prior')
    print('New wins by certificate',dict(Counter(new[n].source.split('/')[0] for n in primary)))
    print('Gains by size',[(display(g),sum(new[n].side-b[n][0]>=g for n in primary)) for g in (Q('.01'),Q('.005'),Q('.001'))])
    print('PENDING',len(pend),'old survivors 17, now left',left)
    print('PASS arithmetic and stated premises. The geometry is a separate step.')
    return used,allpaths,basefiles,new,ledger

if __name__=='__main__':
    evaluate()

