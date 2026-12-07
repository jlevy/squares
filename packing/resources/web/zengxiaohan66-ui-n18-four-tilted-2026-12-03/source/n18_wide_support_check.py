"""Independent check by doubled center distances and projection widths, without vertices."""
from fractions import Fraction as F
from itertools import combinations, product
import json
import sys


def add(x,y):
    return x[0]+y[0],x[1]+y[1]


def sub(x,y):
    return x[0]-y[0],x[1]-y[1]


def mul(x,y):
    return x[0]*y[0]+7*x[1]*y[1],x[0]*y[1]+x[1]*y[0]


def sign(x):
    if x==(0,0):
        return 0
    lower=F("2.6457513110645905")
    upper=F("2.6457513110645907")
    assert lower*lower<7<upper*upper
    left=x[0]+lower*x[1]
    right=x[0]+upper*x[1]
    if left*right<=0:
        raise ValueError("root bracket too wide to decide this nonzero expression")
    return 1 if left>0 else -1


def absolute(x):
    return x if sign(x)>=0 else (-x[0],-x[1])


def dot(p,q):
    return add(mul(p[0],q[0]),mul(p[1],q[1]))


def projection_width(axes,n):
    return add(absolute(dot(axes[0],n)),absolute(dot(axes[1],n)))


def check(data):
    read=lambda item:tuple(map(F,item))
    zero,one,two=(F(0),F(0)),(F(1),F(0)),(F(2),F(0))
    side=read(data["side"])
    c,s=read(data["cos"]),read(data["sin"])
    assert side==(F(7,2),F(1,2)) and c==(F(1,4),F(1,4)) and s==(F(-1,4),F(1,4))
    assert add(mul(c,c),mul(s,s))==one
    flat=((one,zero),(zero,one))
    tilted=((c,s),((-s[0],-s[1]),c))
    edge=(F(".99999"),0)
    ticks=[add(edge,mul((F(i,3),0),sub(side,mul(two,edge)))) for i in range(4)]
    boxes=[]
    marks=set()
    for item in data["squares"]:
        p=tuple(map(read,item["center"]))
        axes=flat if item["orientation"]=="flat" else tilted
        if axes==flat:
            i,j=item["mark"]
            assert (i,j) not in marks
            marks.add((i,j))
            for x,k in zip(p,(i,j)):
                assert sign(sub(one,mul(two,absolute(sub(x,ticks[k])))))==1
        else:
            assert item["orientation"]=="tilted"
            for pos,i in zip(p,(2,3)):
                assert sign(sub(pos,ticks[0]))==sign(sub(ticks[i],pos))==1
        for x,n in zip(p,flat):
            width=projection_width(axes,n)
            assert sign(sub(mul(two,x),width))>=0 and sign(sub(mul(two,sub(side,x)),width))>=0
        boxes.append((p,axes))
    assert len(boxes)==18 and len(marks)==14 and set(product(range(4),repeat=2))-marks=={(1,1),(1,2)}
    for (p,axes),(q,others) in combinations(boxes,2):
        delta=tuple(sub(x,y) for x,y in zip(p,q))
        def separates(n):
            dist=mul(two,absolute(dot(delta,n)))
            return sign(sub(dist,add(projection_width(axes,n),projection_width(others,n))))>=0
        assert any(separates(n) for n in axes+others)


if __name__=="__main__":
    if not __debug__:
        raise SystemExit("Run without -O.")
    with open(sys.argv[1],encoding="utf-8") as f:
        check(json.load(f))
    print("PASS: exact independent projection-width check, 72 wall inequalities and 153 pairs.")
