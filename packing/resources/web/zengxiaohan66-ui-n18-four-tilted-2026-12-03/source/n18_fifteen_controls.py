"""Independent finite bookkeeping and rational boundary controls for the census."""
from fractions import Fraction as F
from itertools import product
from math import ceil,floor
from n18_fifteen_census import (LINES,HALF,FREE,direction,arc_vertices,pose_data,
                               support_level,signed_interval,census)
from n18_fifteen_refine import EDGES
from n18_interior_grid_cover import bands


def raw_census():
    def axis(h):
        return [(h-1,h+1)]+[(i,i+1) for i in range(3) if h not in (i,i+1)]
    def flip(v):
        return 3-v[1],3-v[0]
    raw=0
    images=set()
    for x,y in product(range(4),repeat=2):
        cells=list(product(axis(x),axis(y)))
        for triple in product(cells,repeat=3):
            raw+=1
            h=min(x,3-x),min(y,3-y)
            ts=[(flip(a) if x>1 else a,flip(b) if y>1 else b) for a,b in triple]
            if h[0]>h[1]:
                h=h[::-1]
                ts=[t[::-1] for t in ts]
            images.add((h,tuple(sorted(ts))))
    assert raw==4900 and images==set(census())
    print("All 4900 labelled, ordered placements map onto exactly 241 rows.")


def chord(u,offset):
    """Width of a vertical section, found by intersecting the four true edges."""
    c,s=direction(u)
    bounds=[]
    for intercept,slope in ((c*offset,s),(-s*offset,c)):
        if not slope:
            if abs(intercept)>=HALF:
                return F(0)
        else:
            bounds.append(sorted(((-HALF-intercept)/slope,(HALF-intercept)/slope)))
    return max(F(0),min(b[1] for b in bounds)-max(b[0] for b in bounds))


def arithmetic():
    poses=list(product(bands(EDGES),(-1,1)))
    touches=cuts=0
    grid=512
    for pose in poses:
        band,sign=pose
        for frac in (F(0),F(1,2),F(1)):
            u=sign*(band[0]+frac*(band[1]-band[0]))
            if (1+abs(u))**2>2:
                continue
            c,s=direction(u)
            radius=(abs(c)+abs(s))/2
            low,clearance,_=pose_data(*pose)
            for line in LINES:
                for offset in (F(0),F(".24"),-F(".43"),radius,-radius,radius+F(".01"),radius-F(".03")):
                    length=chord(u,offset)
                    if length>FREE:
                        continue
                    assert abs(offset)>=clearance
                    center=floor(grid*(line+offset)+HALF)
                    distance=abs(1000*center-round(1000*grid*line))
                    C,S=direction(band[1])
                    rate=ceil(1000*(HALF if band[1]==EDGES[-1] else C*S))
                    assert rate*(floor(grid*length)+1)+distance+501>=floor(1000*grid*low)
                    cuts+=1
            for other in poses:
                c2,s2=direction(other[1]*sum(other[0])/2)
                level=support_level(pose,other)
                for nx,ny in ((c,s),(-s,c)):
                    def signed(x):
                        return 1 if x>=0 else -1
                    k=signed(nx*c2+ny*s2)
                    j=signed(-nx*s2+ny*c2)
                    dx,dy=(nx+k*c2-j*s2)/2,(ny+k*s2+j*c2)/2
                    # Real squares touch at the midpoint of the owner's face
                    # and a true corner of the other tile.
                    center=F("2.0009765625")
                    X=floor((center+dx)*grid+HALF)-floor(center*grid+HALF)
                    Y=floor((center+dy)*grid+HALF)-floor(center*grid+HALF)
                    ok=False
                    for a,b in arc_vertices(*signed_interval(pose)):
                        for x,y in ((a,b),(-b,a),(-a,-b),(b,-a)):
                            m,n=round(1000*x),round(1000*y)
                            error=ceil(1000*(abs(x)+abs(y))+5*grid*(abs(1000*x-m)+abs(1000*y-n)))
                            ok |= m*X+n*Y+error>=grid*level
                    assert ok
                    touches+=1
    print("Exact tilted contacts:",touches,"and complete-line sections:",cuts)


if __name__=="__main__":
    raw_census()
    arithmetic()
