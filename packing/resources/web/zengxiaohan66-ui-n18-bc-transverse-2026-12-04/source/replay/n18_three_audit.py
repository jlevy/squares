"""Exactly check all three segments, all 153 pairs, walls, and the assigned marks."""
from argparse import ArgumentParser
from fractions import Fraction as F
from itertools import combinations,product
from pathlib import Path
import json
import math

from n18_red_pin_proof import T,lines
from n18_wide_exact import co,si

H=F(1,2)


def dot(u,v):
    return sum(a*b for a,b in zip(u,v))


def corners(center,axes):
    (a,b),_=axes
    x,y=center
    return [(x+H*(i*a-j*b),y+H*(i*b+j*a)) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))]


def clip(start,end,center,axes):
    delta=tuple(v-u for u,v in zip(start,end))
    base=tuple(x-y for x,y in zip(start,center))
    lo,hi=F(0),F(1)
    for n in axes:
        a,b=dot(n,base),dot(n,delta)
        if b==0:
            if abs(a)>=H:
                return None
            continue
        r,s=sorted(((-H-a)/b,(H-a)/b))
        lo,hi=max(lo,r),min(hi,s)
    return (lo,hi) if hi>lo else None


def exact_geometry(data):
    assert F(data["side"])==T and len(data["squares"])==18
    ticks=[F(".99999")+i*(T-2*F(".99999"))/3 for i in range(4)]
    seen=set()
    geo={}
    for tile in data["squares"]:
        name=tile["name"]
        x,y,v=[F(tile[k]) for k in ("x","y","tan_half")]
        a,b=(1-v*v)/(1+v*v),2*v/(1+v*v)
        p,axes=(x,y),((a,b),(-b,a))
        assert a*a+b*b==1 and name not in geo
        if name.startswith("F"):
            i,j=tile["mark"]
            assert 0<=i<4 and 0<=j<4 and (i,j) not in seen and v==0
            assert abs(x-ticks[i])<H and abs(y-ticks[j])<H
            seen.add((i,j))
        else:
            assert a*b!=0 and ticks[0]<x<ticks[2] and ticks[0]<y<ticks[3]
        pp=corners(p,axes)
        assert all(0<=x<=T and 0<=y<=T for x,y in pp)
        geo[name]=(p,axes,pp)
    assert set(geo)=={*(f"F{i}" for i in range(1,15)),*"ABCD"}
    assert set(product(range(4),repeat=2))-seen=={(1,1),(1,2)}
    return geo


def audit(data):
    geo=exact_geometry(data)
    red=[sorted(dot((co,si),v) for v in geo[n][2]) for n in ("B","C")]
    overlap=min(v[-1] for v in red)-max(v[0] for v in red)
    assert overlap>0 and geo["B"][1]!=geo["C"][1]
    offsets=[dot((-si,co),tuple(x-y for x,y in zip(geo[n][0],lines[0][3]))) for n in ("B","C")]
    assert offsets[0]*offsets[1]<0 and all(v>F(".35") or v<-F(".35") for v in offsets)
    collisions=[]
    for (u,(_,axis,ps)),(v,(_,other,qs)) in combinations(geo.items(),2):
        gap=-2*T
        for n in axis+other:
            a,b=[dot(n,p) for p in ps],[dot(n,q) for q in qs]
            gap=max(gap,min(a)-max(b),min(b)-max(a))
        if gap<0:
            collisions.append((u,v,float(-gap)))
    assert not any({u,v}=={"B","C"} for u,v,_ in collisions)
    result=[]
    segments=[(name,u,v) for name,_,_,u,v,_ in lines]
    segments+= [("mirror_"+name,(u[0],T-u[1]),(v[0],T-v[1])) for name,u,v in segments]
    for line,u,v in segments:
        L=math.hypot(*(float(y-x) for x,y in zip(u,v)))
        intervals={k:clip(u,v,p,ax) for k,(p,ax,_) in geo.items()}
        intervals={k:t for k,t in intervals.items() if t is not None}
        total=sum(t[1]-t[0] for t in intervals.values())
        if not line.startswith("mirror_"):
            assert total<1
        right=F(0)
        union=F(0)
        for a,b in sorted(intervals.values()):
            union+=max(0,b-max(a,right))
            right=max(right,b)
        result.append(dict(name=line,length=L,passes=total<1,sum_length=float(total)*L,union_length=float(union)*L,
                           cuts={k:float(b-a)*L for k,(a,b) in intervals.items()}))
    return dict(red_offsets=list(map(float,offsets)),red_projection_overlap=float(overlap),
                lines=result,separate_pairs=153-len(collisions),collisions=collisions)


if __name__=="__main__":
    if not __debug__:
        raise SystemExit("Run without -O.")
    p=ArgumentParser(description=__doc__)
    p.add_argument("trial",type=Path)
    args=p.parse_args()
    print(json.dumps(audit(json.loads(args.trial.read_text(encoding="utf-8"))),indent=2))
