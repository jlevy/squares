"""Exact 14-flat packing, shared-angle obstruction and check in Q(sqrt(7))."""
from argparse import ArgumentParser
from dataclasses import dataclass
from fractions import Fraction as F
from functools import total_ordering
from itertools import combinations, product
from pathlib import Path
import json
import math


@total_ordering
@dataclass(frozen=True,eq=False)
class Q:
    a: F=F(0)
    b: F=F(0)

    def __init__(self,a=0,b=0):
        object.__setattr__(self,"a",F(a))
        object.__setattr__(self,"b",F(b))

    def __add__(self,x):
        x=field(x)
        return Q(self.a+x.a,self.b+x.b)
    __radd__=__add__

    def __neg__(self):
        return Q(-self.a,-self.b)

    def __sub__(self,x):
        return self+-field(x)

    def __rsub__(self,x):
        return field(x)+-self

    def __mul__(self,x):
        x=field(x)
        return Q(self.a*x.a+7*self.b*x.b,self.a*x.b+self.b*x.a)
    __rmul__=__mul__

    def __eq__(self,x):
        x=field(x)
        return self.a==x.a and self.b==x.b

    def __lt__(self,x):
        v=self-field(x)
        if v.a==0 or v.b==0 or (v.a<0)==(v.b<0):
            return (v.a or v.b)<0
        return v.a*v.a<7*v.b*v.b if v.a>0 else v.a*v.a>7*v.b*v.b

    def encode(self):
        return [str(self.a),str(self.b)]

    def __float__(self):
        return float(self.a)+float(self.b)*math.sqrt(7)


def field(x):
    return x if isinstance(x,Q) else Q(x)


root=Q(0,1)
half=F(1,2)
L=(7+root)*half
co=(1+root)*F(1,4)
si=(root-1)*F(1,4)


def make():
    low,second,third,top=Q(half),Q(3*half),L-3*half,L-half
    flats=[(low,low),(low,second),(low,third),(low,top),(L-5*half,low),(second,top),
           (third,low),(third,second),(third,third),(third,top),
           (top,low),(top,second),(top,third),(top,top)]
    used=[(i,j) for i,j in product(range(4),repeat=2) if (i,j) not in ((1,1),(1,2))]
    items=[dict(name=f"F{i}",center=[x.encode(),y.encode()],orientation="flat",mark=mark)
           for i,((x,y),mark) in enumerate(zip(flats,used),1)]
    u_left=co+2*si+half
    v_bottom=root*F(1,4)
    slants=[("A",Q("2.125"),v_bottom),("B",u_left,v_bottom+1),
            ("C",u_left+1,v_bottom+half),("D",Q(F(10,3)),v_bottom+3*half)]
    for name,u,v in slants:
        items.append(dict(name=name,center=[(co*u-si*v).encode(),(si*u+co*v).encode()],orientation="tilted"))
    return dict(field="a+b*sqrt(7)",side=L.encode(),cos=co.encode(),sin=si.encode(),squares=items)


def read_geometry(data):
    side=Q(*data["side"])
    c,s=Q(*data["cos"]),Q(*data["sin"])
    assert side==L and c==co and s==si and c*c+s*s==1
    geom={}
    for tile in data["squares"]:
        name=tile["name"]
        assert name not in geom
        x,y=[Q(*v) for v in tile["center"]]
        assert tile["orientation"] in ("flat","tilted")
        a,b=(Q(1),Q(0)) if tile["orientation"]=="flat" else (c,s)
        axes=[(a,b),(-b,a)]
        corners=[(x+(a*i-b*j)*half,y+(b*i+a*j)*half) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]]
        geom[name]=((x,y),axes,corners)
    return side,geom


def verify(data):
    side,geom=read_geometry(data)
    ticks=[Q(".99999")+i*F(1,3)*(side-2*Q(".99999")) for i in range(4)]
    used=set()
    assert set(geom)=={*(f"F{i}" for i in range(1,15)),*"ABCD"}
    for tile in data["squares"]:
        (x,y),_,corners=geom[tile["name"]]
        assert all(0<=a<=side and 0<=b<=side for a,b in corners)
        if tile["name"].startswith("F"):
            assert tile["orientation"]=="flat"
            i,j=tile["mark"]
            assert 0<=i<4 and 0<=j<4 and (i,j) not in used
            used.add((i,j))
            assert -half<x-ticks[i]<half and -half<y-ticks[j]<half
        else:
            assert tile["orientation"]=="tilted" and ticks[0]<x<ticks[2] and ticks[0]<y<ticks[3]
    assert set(product(range(4),repeat=2))-used=={(1,1),(1,2)}
    touching=[]
    for (i,(_,axes,first)),(j,(_,other,second)) in combinations(geom.items(),2):
        gaps=[]
        for a,b in axes+other:
            f=[a*x+b*y for x,y in first]
            t=[a*x+b*y for x,y in second]
            gaps.extend((min(f)-max(t),min(t)-max(f)))
        clearance=max(gaps)
        assert clearance>=0,(i,j)
        if clearance==0:
            touching.append((i,j))
    # Check all links of the conditional lower-bound proof using directed projections.
    def coord(i,k):
        return geom[i][0][k]
    def u(i):
        return co*coord(i,0)+si*coord(i,1)
    assert coord("F1",1)==half and coord("F2",1)==coord("F1",1)+1 and coord("F2",0)==half
    assert coord("F10",1)==side-half and coord("F10",1)==coord("F9",1)+1
    assert coord("F13",0)==side-half and coord("F13",0)==coord("F9",0)+1
    h=(1+co+si)*half
    assert u("B")-u("F2")==h and u("C")-u("B")==1 and u("F9")-u("C")==h
    first=(Q(1),Q(2))
    last=(side-2,side-2)
    middle=tuple((x+y)*half for x,y in zip(first,last))
    assert first in geom["F2"][2] and last in geom["F9"][2]
    assert last[0]-first[0]==2*co and last[1]-first[1]==2*si
    assert (side-3)*(side-3)+(side-4)*(side-4)==4
    for name,start,end in (("B",first,middle),("C",middle,last)):
        (x,y),axes,_=geom[name]
        for point in (start,end):
            for a,b in axes:
                proj=(point[0]-x)*a+(point[1]-y)*b
                assert -half<=proj<=half
        assert end[0]-start[0]==co and end[1]-start[1]==si
    assert (1+root)*(1+root)+(root-1)*(root-1)==16
    assert (co+si)*side==2+3*co+4*si
    return touching


if __name__=="__main__":
    if not __debug__:
        raise SystemExit("Run without -O.")
    p=ArgumentParser(description=__doc__)
    p.add_argument("file",type=Path)
    p.add_argument("--generate",action="store_true")
    args=p.parse_args()
    if args.generate:
        data=make()
        verify(data)
        args.file.write_text(json.dumps(data,indent=2),encoding="utf-8")
    pairs=verify(json.loads(args.file.read_text(encoding="utf-8")))
    print("PASS: exact side (7+sqrt(7))/2; 72 vertices, 153 pairs, 14 flat, 4 wide, blocking chain.")
    print("Contacts involving tilted squares:",[p for p in pairs if any(i in "ABCD" for i in p)])
