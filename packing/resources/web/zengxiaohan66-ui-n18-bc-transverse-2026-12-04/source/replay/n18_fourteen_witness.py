"""Verify the container, every pair, orientation count and the claimed mark pattern."""
from fractions import Fraction as F
from itertools import combinations
from argparse import ArgumentParser
from pathlib import Path
import json


def validate(data,tilt_count=4):
    side=F(data["side"])
    edge=F(".99999")
    marks=[edge+i*(side-2*edge)/3 for i in range(4)]
    pieces=[]
    used=set()
    narrow=0
    for item in data["squares"]:
        x,y,u=(F(item[key]) for key in ("x","y","tan_half"))
        c,s=(1-u*u)/(1+u*u),2*u/(1+u*u)
        axes=((c,s),(-s,c))
        corners=[(x+(a*c-b*s)/2,y+(a*s+b*c)/2) for a,b in ((-1,-1),(1,-1),(1,1),(-1,1))]
        if any(min(v)<0 or max(v)>side for v in corners):
            return False
        if u==0:
            i,j=item["mark"]
            if not (0<=i<4 and 0<=j<4) or (i,j) in used or max(abs(x-marks[i]),abs(y-marks[j]))>=F(1,2):
                return False
            used.add((i,j))
        else:
            if not c*s:
                return False
            if not (marks[0]<x<marks[3] and marks[0]<y<marks[3]) or x==marks[2]:
                return False
            narrow+=int(marks[2]<x)
        pieces.append((axes,corners))
    allmarks={(i,j) for i in range(4) for j in range(4)}
    if len(pieces)!=14+tilt_count or (allmarks-used)!={(1,1),(1,2)} or narrow!=data["narrow"]:
        return False
    for (axes,first),(other,second) in combinations(pieces,2):
        for a,b in axes+other:
            v=[a*x+b*y for x,y in first]
            w=[a*x+b*y for x,y in second]
            if max(v)<=min(w) or max(w)<=min(v):
                break
        else:
            return False
    return True


if __name__=="__main__":
    p=ArgumentParser(description=__doc__)
    p.add_argument("certificate",type=Path)
    data=json.loads(p.parse_args().certificate.read_text(encoding="utf-8"))
    if not validate(data):
        raise SystemExit("FAIL")
    print("PASS: 18 unit squares, 72 corners, 153 pairs, 14 marks and 4 tilted centers; side",data["side"])
