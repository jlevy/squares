"""Replay finite area grids and repeating area/line witnesses.

Uses the unmodified geometric engines from de Winter's #1290 and #1461.
The optimization programs and stored transcripts play no part in this check.
"""
from concurrent.futures import ThreadPoolExecutor
from fractions import Fraction as Q
import hashlib, math, os, re, subprocess, sys, tempfile, time
from pathlib import Path
if not __debug__:
    raise SystemExit("Run Python without -O. The underlying readers use assertions.")
ROOT = Path(__file__).resolve().parent
ENGINE = ROOT/'engine'
sys.path[:0] = [str(ENGINE/'ref/upstream'), str(ENGINE/'periodic')]
import geometry
import verify as winter

def require(test, message):
    if not test:
        raise ValueError(message)

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def area_table(path, windows=True):
    """Expand the reflection orbits. Sum the entire board before making local windows."""
    h, knots, values = path.read_text(encoding="ascii").splitlines()
    n,V,N,S,D = map(int,h.split())
    z = list(map(int,knots.split()))
    a = list(map(int,values.split()))
    L = Q(V,S)
    require(325 <= n <= 1000 and S==10**9 and D==10**10 and 18<L<32, "Grid header")
    require(0<N<1000 and len(z)==N+1 and z[0]==0 and z[-1]==V, "Knot count or endpoints")
    require(all(0<y-x<=S for x,y in zip(z,z[1:])), "Knot order or width")
    require(all(x+y==V for x,y in zip(z,reversed(z))), "Reflection mismatch")
    f = (N+1)//2
    require(len(a)==f*(f+1)//2 and min(a)>=0, "Density count or sign")
    ids = [min(i,N-1-i) for i in range(N)]
    def entry(i,j):
        p,q=sorted((ids[i],ids[j]))
        return a[q*(q+1)//2+p]
    width = [y-x for x,y in zip(z,z[1:])]
    total = sum(x*y*entry(i,j) for i,x in enumerate(width) for j,y in enumerate(width))
    # A second sum uses the lengths of folded intervals.
    w = [width[i]*(1 if i==N-1-i else 2) for i in range(f)]
    other = sum(w[i]*w[j]*a[j*(j+1)//2+i]*(1 if i==j else 2)
                for j in range(f) for i in range(j+1))
    require(total==other and sum(w)==V, "Different full and folded masses")
    M = Q(total,S*S*D)
    require(0<M<n,"The total is too large or zero")
    if not windows:
        return n,L,M,{}
    def strip(t):
        # Low centers end at 8 and high centers begin at 8 in original units.
        # A full board below 22 uses the lower-left portion alone.
        u,v = {'l':(0,9),'h':(7,17),'f':(0,12)}[t]
        for i,(x,y) in enumerate(zip(z,z[1:])):
            if t=='f' and 4*x>2*V+3*S:
                continue
            l,r=max(x,u*S),min(y,v*S)
            if r>l:
                yield i,Q(l-u*S,S),Q(r-u*S,S)
    parts = {}
    for pair in (['ff'] if L<22 else ['ll','lh','hl','hh']):
        rows=[]
        for i,x,X in strip(pair[0]):
            for j,y,Y in strip(pair[1]):
                b=entry(i,j)
                if b:
                    rows.append(((x,y,X,Y),Q(b,D)*(X-x)*(Y-y)))
        require(rows and sum(m for _,m in rows)<325, "Empty or overweight local window")
        parts[pair]=rows
    return n,L,M,parts

def periodic_table(path):
    """Check all period identities even if the table is also used directly."""
    w=winter.read(path.read_text(encoding='ascii').splitlines())
    winter.repeats(w)
    C,S,P=winter.totals(w)
    require(C>0 and S>0 and P>=0,'Invalid period costs')
    return Q(w['N'],winter.G),C,S,P,w['T']

def compile_program(binary,kind,compiler='g++',trap=False,native=True):
    file = {'area':'accelerated/check.cpp', 'plain':'ref/quick.cpp',
            'periodic':'periodic/src/check.cpp'}[kind]
    opts=['-O3','-std=c++17','-pthread','-ffp-contract=off','-Wno-psabi']
    if native:
        opts+=['-march=native']
    if trap:
        opts+=['-fsanitize=signed-integer-overflow,shift','-fsanitize-undefined-trap-on-error']
    subprocess.run([compiler,*opts,str(ENGINE/file),'-o',str(binary)],check=True)

def domain(pair,L):
    def make(low,_p,_q):
        G=geometry.G
        def interval(s):
            if s=='f':
                return math.floor(low),math.ceil(G*L/2)
            if s=='l':
                return math.floor(low),8*G
            if s=='h':
                return G,math.ceil(G*(L/2-7))
            raise ValueError('Unknown center window')
        x,X=interval(pair[0])
        y,Y=interval(pair[1])
        return x,y,X,Y
    return make

def assess(text,index=0,plain=False):
    a=text.split()
    require(len(a)==(7 if plain else 8) and a[0]=='PASS','Missing acceptance')
    if not plain:
        require(int(a[1])==index,'Answer order')
    count,leaves,clips,depth,least,changes=map(int,a[-6:])
    require(count>=leaves>0 and least>=2**48 and depth>=0 and min(clips,changes)>=0,'Invalid counters or insufficient mass')
    return count,leaves,least

def run_area(path,exe,jobs=2,plain=False):
    t0=time.monotonic()
    n,L,M,windows=area_table(path)
    require((geometry.G,geometry.M,geometry.AQ,geometry.DS)==(2**30,2**48,10**7,2**32),'Arithmetic constants')
    require((400+167)**2>2*400**2,'Truncated angle domain')
    print('AREA',path.stem,digest(path),'n',n,'L',L,'M',M,'n-M',n-M,flush=True)
    with tempfile.TemporaryDirectory() as tmp:
        folder=Path(tmp)
        for key,rows in windows.items():
            geometry.write_grid(folder/key,rows)
        def run(task):
            pair,j=task
            tree=folder/(pair+'-'+str(j))
            for depth in (5,6,7,8):
                geometry.angle_tree(j,depth,domain(pair,L),tree)
                if plain:
                    cmd=[str(exe),str(folder/pair),str(tree),'30000000']
                else:
                    tree.write_bytes(b'1\n'+tree.read_bytes())
                    cmd=[str(exe),'--batch',str(folder/pair),str(tree),'full']
                answer=subprocess.run(cmd,capture_output=True,text=True)
                if not answer.returncode:
                    return pair,j,*assess(answer.stdout,plain=plain)
                if answer.returncode!=1:
                    raise RuntimeError((pair,j,'checker exit',answer.returncode,answer.stderr[-500:]))
            raise RuntimeError((pair,j,'unresolved root',answer.stderr[-500:]))
        work=[(pair,j) for pair in windows for j in range(84)]
        results=[]
        with ThreadPoolExecutor(max_workers=jobs) as pool:
            for outcome in pool.map(run,work):
                results.append(outcome)
                if len(results)%84==0:
                    print('  checked',len(results),'of',len(work),flush=True)
        require([v[:2] for v in results]==work and len(work)==(84 if L<22 else 336),'Incomplete roots')
        print('PASS AREA',path.stem,'roots',len(work),'nodes',sum(v[2] for v in results),
              'leaves',sum(v[3] for v in results),'minimum',min(v[4] for v in results),
              'seconds',round(time.monotonic()-t0,2),flush=True)

def run_periodic(path,exe,jobs=2):
    t0=time.monotonic()
    L,C,S,P,T=periodic_table(path)
    print('PERIODIC',path.stem,digest(path),'base',L,'C',C,'S',S,'P',P,'T',T,flush=True)
    ans=subprocess.run([str(exe),str(path),str(jobs)],text=True,capture_output=True)
    require(ans.returncode==0,'Unresolved periodic cover '+str(path)+' '+(ans.stdout+ans.stderr)[-350:])
    match=re.fullmatch(r'PASS side (\d+)/1000000000 T (\d+) weight \S+ regions (\d+) boxes (\d+) depth (\d+)',ans.stdout.strip())
    require(match is not None, 'Invalid periodic completion')
    V,threshold,regions,boxes,depth=map(int,match.groups())
    require(V==L*winter.G and T==threshold and regions>0 and boxes>0 and depth>=0,'Periodic counters')
    print('PASS PERIODIC',path.stem,'regions',regions,'boxes',boxes,'depth',depth,
          'seconds',round(time.monotonic()-t0,2),flush=True)
