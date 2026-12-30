# GPT-6.3 Astra
from fractions import Fraction as R
from pathlib import Path
import re, json, pprint
from hashlib import sha256
root=Path('s775_s832_proof')
ks=[28,29]
fhash=lambda f:sha256((root/f).read_bytes()).hexdigest()
credit='GPT-6.3 Astra under the direction of Joost de Winter'
def measure(k):
 t=(root/f'side{k}.txt').read_text()
 assert t.endswith('\n# GPT-6.3 Astra\n')
 t=t.split('#')[0].strip().splitlines();header=t[0].split()
 assert header==['FINITE',str(k),'24','4294967296']
 x=[list(map(int,l.split())) for l in t[1:]]
 h=12*k
 assert all(len(l)==h for l in x) and len(x)==h+k//2
 A=sum(map(sum,x[:h]));L=sum(map(sum,x[h:]));Z=sum(x[-1]) if k%2==0 else 0
 m=R(4*A+4*24*(2*L-Z),576*2**32)
 # Rebuild the entire array by reflections. Sum every cell and each segment in both directions.
 rho=sum(sum(l+l[::-1]) for l in x[:h]+x[:h][::-1])
 lin=2*sum(2*sum(x[h+min(j,k-j)-1]) for j in range(1,k))
 assert m==R(rho,576*2**32)+R(lin,24*2**32)
 assert R(901,100)<k*k-m<10
 return m,(A,L,Z)
def get(k,mode):
 m=measure(k)[0]
 t=(root/f'logs/{mode}{k}.log').read_text().splitlines()
 assert t[0]=='# GPT-6.3 Astra' and t[-1]==f'PROVED: s({k}^2-9) = s({k*k-9}) = {k}'
 rows=[re.fullmatch(r'start column\s+(\d+) done: bounds (\d+), accepted boxes (\d+), special (\d+), open 0, (\d+) s',l)for l in t[2:-2]]
 assert [int(r[1]) for r in rows]==list(range((k+1)//2))
 counts=[list(map(int,r.groups()[1:4])) for r in rows]
 assert all(b>=x and x>0 and z>=0 for b,x,z in counts)
 # Every split has two children. Every pair of trial evaluations adds an even number of calls.
 starts=((k+1)//2)**2*24*24*27
 b,x,z=counts[-1]
 skipped=0
 if mode in ('guided','scalarfast'):
  _,leaves,outside=get(k,'side')['counts'][-1]
  skipped=leaves+outside-starts
 assert b+skipped>=2*x+z-starts and (b+skipped-2*x-z+starts)%2==0
 minimum=int(re.fullmatch(r'smallest accepted bound: ([1-9]\d*) ticks of 1/\(576\*2\^44\)',t[-2])[1])
 assert t[1].startswith('K^2 - total mass = '+str((k*k-m)*576*2**32)+' / 2473901162496 = ') and t[1].endswith('so c = 9')
 data=dict(counts=counts,minimum=minimum)
 if mode=='side':
  data['hash']=fhash(f'side{k}.txt')
  data['mass']=str(m)
 return data
def write():
 ref={k:get(k,'side') for k in ks}
 sc={k:get(k,'scalar') for k in ks}
 fmt=lambda z:pprint.pformat(z,width=94,sort_dicts=False)
 (root/'reference.py').write_text('# Expected complete checks. '+credit+'.\nSOURCE_HASH = '+repr(fhash('verify.c'))+'\nREFERENCE = '+fmt(ref)+'\nSCALAR = '+fmt(sc)+'\n')
 for k in ks:
  print(k,measure(k),ref[k]['counts'][-1],ref[k]['minimum'],sc[k]['counts'][-1],sc[k]['minimum'])
def direct(k,mode):
 return json.loads(Path(mode+str(k)+'.json').read_text())
def trunc(x,p=10):
 t=(x*(10**p))//1
 return f'{t//(10**p)}.{t%(10**p):0{p}d}'
if __name__=='__main__':write()
