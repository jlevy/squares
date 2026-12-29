# Numerical search, certificates and verification for K = 28 and 29 by GPT-6.3 Astra under the direction of Joost de Winter.
"""Cross-check lower bounds at exact rational sample squares.

This is a diagnostic only. It integrates -H dx along the boundary of each
square where H is the *vertical* density primitive, independently computing
all crossings in a common-denominator integer coordinate system.
"""
from pathlib import Path
import math,random
from itertools import accumulate

uf=1<<50
xf=1<<48
q=24
FA=-(1<<62)
def setup(path):
 global A,L,V,H,scale,k,n,m
 data=Path(path).read_text()
 assert data.endswith('\n# GPT-6.3 Astra\n')
 header=data.rsplit('#',1)[0].split();scale=int(header[3])
 k=int(header[1]);n=q*k;m=n//2
 assert k in (28,29) and header[:3]==['FINITE',str(k),'24'] and scale==1<<32
 a=list(map(int,header[4:]));assert len(a)==m*(m+k//2)
 def row(i):
  r=a[m*i:m*(i+1)]
  return r+r[::-1]
 A=[row(min(i,n-i-1)) for i in range(n)]
 V=[list(accumulate(r,initial=0)) for r in A]
 L=[None]+[row(m+min(j,k-j)-1) for j in range(1,k)]
 H=[None]+[list(accumulate(r,initial=0)) for r in L[1:]]

def exact(x,y,u):
 # Coordinates x,y are in cells as multiples of 2^-48. u in multiples of 2^-50.
 pw=uf**2+u**2;den=xf*pw
 c=q*(uf**2-u**2)*xf;s=q*2*uf*u*xf
 x*=pw;y*=pw
 eps=c*s
 B=den*eps
 B2=B+B
 vertices=[(x,y+c),(x+s,y),(x+s+c,y+s),(x+c,y+s+c)]
 area=0;lines=0
 chords={}
 for (xx,yy),(xx2,yy2) in zip(vertices,vertices[1:]+vertices[:1]):
  tx=xx2-xx;ty=yy2-yy
  lst={0,eps}
  for i0,i1,t,d,vert in ((xx,xx2,tx,ty,True),(yy,yy2,ty,tx,False)):
   step=eps//t
   for j in range(-(-min(i0,i1)//den),max(i0,i1)//den+1):
    a=step*(j*den-i0)
    lst.add(a)
    if 0<j<n and j%q==0:
     chords.setdefault((vert,j//q),[]).append((yy if vert else xx)*eps+d*a)
  X0=xx*eps;Y0=yy*eps
  for a in sorted(lst)[1:]:
   X1=xx*eps+tx*a;Y1=yy*eps+ty*a
   i=(X0+X1)//B2;j=(Y0+Y1)//B2
   area+=(X0-X1)*(B2*V[i][j]+(Y0+Y1-B2*j)*A[i][j])
   X0=X1;Y0=Y1
 for (_,j),row in chords.items():
  def primitive(z):
   z0,r=divmod(z,B)
   return B*H[j][z0]+r*L[j][z0]
  lines+=primitive(max(row))-primitive(min(row))
 den=B*B2
 return ((area+B2*q*lines-den*scale*q*q)<<44)//(scale*den)

def tests(loops,seed):
 rand=random.Random(seed)
 M=math.isqrt(2*uf**2)-uf
 for i in range(loops):
  W=rand.randrange(1,47)
  d=(1<<W)-1
  if i%7==0:u=rand.randrange(1,200)
  elif i%7==1:u=M-rand.randrange(200)
  elif i%7==2:u=1<<rand.randrange(1,48)
  elif i%7==3:u=rand.randrange(1,1<<31)
  else:u=rand.randint(1,M)
  def choice():
   x=rand.choice([0,24*rand.randrange(k//2+1),rand.randrange(m),rand.randrange(m)])*xf
   h=rand.choice([1,1<<15,1<<27,xf,1])
   return max(1,min(x+rand.randrange(-h,h+1),m*xf))
  x=choice();y=choice()
  def pair(a,w,lo,hi):
   if i%4==0:return a,a
   if i%4==1:return max(lo,a-w),a
   if i%4==2:return a,min(hi,a+w)
   return max(lo,a-w),min(hi,a+w)
  yield (x,y,u),[*pair(x,d,0,m*xf),*pair(y,d,0,m*xf),*pair(u,d//6,0,M+1)]
