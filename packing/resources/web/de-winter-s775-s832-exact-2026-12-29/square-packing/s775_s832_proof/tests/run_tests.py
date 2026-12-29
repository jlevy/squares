# Numerical search, certificates and verification for K = 28 and 29 by GPT-6.3 Astra under the direction of Joost de Winter.
"""Integrity and exact sample tests. Run using Python 3.9+ from any directory."""
from pathlib import Path
import os
import subprocess as sp
import sys
import tempfile

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import replay
import vertical

ROOT = replay.ROOT
CHECK = replay.require



def rejected(action):
    try:
        action()
    except ValueError:
        return
    raise AssertionError('unexpected acceptance')


def check_logs(k):
    rows = (ROOT / f'logs/side{k}.log').read_text().splitlines()[1:]
    replay.check_output(rows,k)
    other = (ROOT / f'logs/scalar{k}.log').read_text().splitlines()[1:]
    replay.check_output(other,k,scalar=True)
    rejected(lambda: replay.check_output(rows,k,scalar=True))
    for defective in (rows[:-1], rows[:1] + rows[2:], rows[:5] + rows[4:],
                      [line.replace('open 0', 'open 1') for line in rows],
                      [line.replace(str(replay.REFERENCE[k]["minimum"])+" ticks", '0 ticks') for line in rows],
                      rows[:-1] + ['PARTIAL RUN: no conclusion']):
        rejected(lambda: replay.check_output(defective,k))
    for mode,scalar in [('guided',False),('scalarfast',True)]:
        fast = (ROOT / f'logs/{mode}{k}.log').read_text().splitlines()
        replay.check_output(fast,k,scalar=scalar,fast=True)
        rejected(lambda: replay.check_output(fast,k,scalar=scalar,fast=False))
        rejected(lambda: replay.check_output(fast[:-1],k,scalar=scalar,fast=True))
    print('All four reference runs parsed. Wrong modes and altered transcripts rejected.')


def check_table(exe, work, k):
    data = (ROOT / f'side{k}.txt').read_bytes()
    CHECK(replay.table_mass(data,k) == replay.Fraction(replay.REFERENCE[k]['mass']), 'unexpected fraction')
    words = data.rsplit(b'#',1)[0].split()
    bad = [(0,b'UNKNOWN','only FINITE'), (1,b'32','only FINITE'),
           (2,b'12','cannot read'), (3,b'1000001','scale'),
           (4,b'-1','entry missing'), (4,b'68719476737','entry missing'),
           (5,str(int(words[5])+1).encode(),'diagonal symmetry'),
           (None,b'0','incorrect table credit'), (-1,b'','entry missing')]
    path = work/'bad.txt'
    for pos,value,msg in bad:
        changed = words.copy()
        if pos is None:
            changed.append(value)
        else:
            changed[pos] = value
        damaged = b' '.join(changed) + b'\n# GPT-6.3 Astra\n'
        rejected(lambda: replay.table_mass(damaged,k))
        path.write_bytes(damaged)
        out = sp.run([str(exe), str(path), '0', '0'], capture_output=True,
                     text=True, timeout=30)
        CHECK(out.returncode == 1 and 'REJECTED: ' + msg in out.stdout,
              'wrong result on altered table ' + str(pos))
    for damaged, msg in [(data.rsplit(b'#',1)[0], 'incorrect table credit'),
                         (data+b'1\n','extra data')]:
        rejected(lambda: replay.table_mass(damaged,k))
        path.write_bytes(damaged)
        out = sp.run([str(exe),str(path),'0','0'],capture_output=True, text=True, timeout=30)
        CHECK(out.returncode == 1 and 'REJECTED: ' + msg in out.stdout,'footer handling')
    print('Exact mass confirmed. Python and C both rejected eleven malformed tables.')


def empty_corner(exe,k):
    src = (ROOT/f'side{k}.txt').read_bytes().replace(b'\r\n',b'\n')
    words = src.rsplit(b'#',1)[0].split()
    n = 12*k
    vals = list(map(int,words[4:]))
    # Transfer all removed mass to diagonal cells, each of multiplicity 4.
    removed = 0
    for i in range(36):
        for j in range(36):
            removed += vals[n*i+j]
            vals[n*i+j] = 0
        # The first line occurs eight times. A segment is 24 times one cell area.
        removed += 48*vals[n*n+i]
        vals[n*n+i] = 0
    for i in range(40,n):
        a = i*n+i
        add = min(removed, (16<<32)-vals[a])
        vals[a] += add
        removed -= add
    CHECK(removed==0,'insufficient room to transfer corner weight')
    altered = (b' '.join(words[:4])+b'\n'+
               b'\n'.join(' '.join(map(str,vals[i:i+n])).encode() for i in range(0,len(vals),n))+
               b'\n# GPT-6.3 Astra\n')
    CHECK(replay.table_mass(altered,k)==replay.table_mass(src,k),'different mass')
    path = exe.parent/'hole.txt'
    path.write_bytes(altered)
    vertical.setup(path)
    CHECK(vertical.exact(1<<47,1<<47,1<<43)==-(576<<44),'expected zero charge')
    out = sp.check_output([str(exe),str(path),'--hole'],text=True,timeout=30)
    CHECK('Empty corner rejected by both searches' in out,'undetected coverage failure')
    print('Symmetric table with unchanged mass and an empty corner rejected by both searches.')


def compare(exe,k):
    empty_corner(exe,k)
    TABLE = ROOT / f'side{k}.txt'
    vertical.setup(TABLE)
    sample = list(vertical.tests(12500, 20261229+k))
    data = ''.join(' '.join(map(str, b))+'\n' for _,b in sample)
    output = sp.check_output([str(exe),str(TABLE)], input=data, text=True)
    rows = output.splitlines()[1:]
    CHECK(len(rows) == len(sample), 'incomplete sample output')
    checked = [0,0]
    gaps = [1<<120,1<<120]
    for (point,box),row in zip(sample,rows):
        CHECK(all(box[2*i] <= point[i] <= box[2*i+1] for i in range(3)),
              'sample outside its box')
        exact = vertical.exact(*point)
        pair = list(map(int,row.split()))
        CHECK(len(pair) == 2, 'missing result')
        for k,bound in enumerate(pair):
            if bound == vertical.FA:
                continue
            CHECK(bound <= exact, 'invalid bound at '+str(point))
            checked[k] += 1
            gaps[k] = min(gaps[k], exact-bound)
    CHECK(checked[0] == len(sample) and checked[1] > 0, 'too few valid comparisons')
    print('12,500 rational points checked by vertical integration.')
    print('Available lower bounds by method',checked,'minimum gaps in ticks',gaps)


def target_cases():
    records = (ROOT/'tests/near.txt').read_text().splitlines()
    for k in (28,29):
        vertical.setup(ROOT/f'side{k}.txt')
        data = [list(map(int,l.split())) for l in records if l.startswith(str(k)+' ')]
        CHECK(len(data)=={28:156,29:75}[k], 'missing targeted examples')
        for side,x,y,u,ticks in data:
            CHECK(0 < x <= vertical.m*vertical.xf and 0 < y <= vertical.m*vertical.xf
                  and u>0 and (u+vertical.uf)**2 <= 2*vertical.uf**2, 'outside test domain')
            CHECK(vertical.exact(x,y,u)==ticks and ticks>0, 'targeted mass mismatch')
        print('Side',k,'targeted points',len(data),'minimum excess in ticks',min(a[-1] for a in data))


def check_guide(tmp):
    exe=tmp/('guided.exe' if os.name=='nt' else 'guided')
    sp.run([os.environ.get('CC','gcc'), *replay.FLAGS,'-DQ24_GUIDED','verify.c','-o',str(exe)],
           cwd=ROOT,check=True)
    tag = b'# GPT-6.3 Astra\n'
    # Fill just the first column. Bad first trees must fail before any later column is needed.
    for bad, msg in [(b'?', 'unknown subdivision direction'),
                     (b'x0','subdivision stops before covering root'),
                     (b'00','extra subdivision tokens'),
                     (b'u'*100, 'invalid subdivision')]:
        (tmp/'splits.txt').write_bytes(tag+bad+b'\n'+b'0\n'*(14*576*27-1))
        out = sp.run([str(exe),str(ROOT/'side28.txt')],cwd=tmp,capture_output=True,
                     text=True,env=dict(os.environ,OMP_NUM_THREADS='1'),timeout=30)
        CHECK(out.returncode==1 and ('REJECTED: '+msg) in out.stdout,'guide rejection '+msg)
    (tmp/'splits.txt').write_bytes(tag+b'0\n')
    out=sp.run([str(exe),str(ROOT/'side28.txt')],cwd=tmp,capture_output=True,text=True,timeout=30)
    CHECK(out.returncode==1 and 'REJECTED: missing or oversized' in out.stdout,'missing tree')
    print('Five malformed subdivision files rejected.')


def main():
    for k in replay.REFERENCE:
        check_logs(k)
    target_cases()
    with tempfile.TemporaryDirectory() as work:
        d = Path(work)
        check_guide(d)
        for src,action in [('verify.c',lambda exe,k:check_table(exe,d,k)),
                           ('tests/probe.c',compare)]:
            out = d/(Path(src).stem + ('.exe' if os.name == 'nt' else ''))
            sp.run([os.environ.get('CC','gcc'), *replay.FLAGS,src,'-o',str(out)],
                   cwd=ROOT,check=True)
            for k in replay.REFERENCE:
                print("Side",k,flush=True)
                action(out,k)
    print('Diagnostics passed. Run replay.py for the full covering test.')


if __name__ == '__main__':
    main()
