"""Verify the finite measure for s(1590) = 40. Requires 64-bit GCC with OpenMP."""
import argparse, hashlib, os, re, subprocess, tempfile
from pathlib import Path
from fractions import Fraction
ROOT = Path(__file__).resolve().parent
TABLE = 'c84715b5f4a782c0c4391891e6318653ff81b31ee792584e4af905c4d5cee6e3'
SOURCE = 'e14527bef2f53780a806d12658c4c3ece6c8df2035ade409ab50edc323ce6fbc'
UNIT = (1 << 32)*24*24
FLAGS = ['-O3','-march=native','-fopenmp','-fsanitize=signed-integer-overflow,shift',
         '-fsanitize-undefined-trap-on-error']
ROW = re.compile(r'start column\s+(\d+) done: bounds (\d+), accepted boxes (\d+), '
                 r'special (\d+), open (\d+), (\d+) s')
def require(test, message):
    if not test: raise ValueError(message)
def read_file(name,digest):
    data = (ROOT / name).read_bytes().replace(b'\r\n',b'\n')
    require(hashlib.sha256(data).hexdigest()==digest, 'Changed file '+name)
    return data
def mass(data):
    q=data.split()
    require(q[:4]==[b'FINITE',b'40',b'24',b'4294967296'], 'Expected side 40 on the 1/24 mesh')
    a=list(map(int,q[4:]))
    h=480
    require(len(a)==h*(h+20),'Entry count')
    require(0<=min(a) and max(a)<=16*2**32,'Density outside the allowed range')
    require(all(a[i*h+j]==a[j*h+i] for i in range(h) for j in range(i)), 'Symmetry')
    # Unfold each segment orbit. The central line occurs once per direction.
    numerator=4*sum(a[:h*h])+sum((96 if j==19 else 192)*sum(a[(h+j)*h:(h+j+1)*h]) for j in range(20))
    M=Fraction(numerator,UNIT)
    require(M<1590,'No strict inequality')
    require(M==Fraction(54631577338267,34359738368),'Unexpected total mass')
    return M
def validate(lines):
    require(len(lines)==23, 'Incomplete or unexpected output')
    require(lines[0].startswith('K^2 - total mass = 24768291638376 / 2473901162496 = ') and
            lines[0].endswith('so c = 10'), 'Incorrect mass report')
    prev=0
    for i,line in enumerate(lines[1:21]):
        match=ROW.fullmatch(line)
        require(match is not None, 'Malformed coverage report')
        j,num,accepted,_,opened,elapsed=map(int,match.groups())
        require(i==j and num>=accepted>=prev and opened==0, 'Unproved column')
        prev=accepted
    require(re.fullmatch(r'smallest accepted bound: [1-9]\d* ticks of 1/\(576\*2\^44\)',lines[-2]),'Missing positive bound')
    require(lines[-1]=='PROVED: s(40^2-10) = s(1590) = 40','Missing full conclusion')
def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--threads',type=int,default=min(6,os.cpu_count() or 1))
    parser.add_argument('--cc',default=os.getenv('CC','gcc'))
    parser.add_argument('--scalar',action='store_true',help='Use the portable scalar estimates')
    parser.add_argument('--mass-only',action='store_true')
    a=parser.parse_args()
    require(a.threads>=1,'Thread count must be positive')
    tab=read_file('side40.txt',TABLE)
    src=read_file('verify.c',SOURCE)
    v=mass(tab)
    print('M =',v,'  1590 - M =',1590-v,flush=True)
    if a.mass_only:
        print('Files and mass checked. Coverage was skipped.')
        return
    with tempfile.TemporaryDirectory() as d:
        here=Path(d)
        exe=here/('verify.exe' if os.name=='nt' else 'verify')
        (here/'verify.c').write_bytes(src)
        (here/'side40.txt').write_bytes(tab)
        env=dict(os.environ,OMP_NUM_THREADS=str(a.threads))
        env.pop('Q24_BUDGET',None)
        flags=FLAGS+(['-DQ24_SCALAR'] if a.scalar else [])
        subprocess.run([a.cc,*flags,'verify.c','-o',str(exe)],cwd=d,check=True)
        proc=subprocess.Popen([str(exe),'side40.txt'],cwd=d,env=env,stdout=subprocess.PIPE,text=True)
        lines=[]
        for line in proc.stdout:
            print(line,end='',flush=True)
            lines.append(line.rstrip())
        require(proc.wait()==0,'Coverage process failed')
        validate(lines)
        print('PASS. All 20 columns, 6,220,800 starting boxes, no unresolved boxes.')
if __name__=='__main__':main()
