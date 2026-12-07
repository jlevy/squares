"""Exact position/angle exclusions from rectangles always covered by flat tiles."""
from argparse import ArgumentParser
from fractions import Fraction as F
from itertools import product
from pathlib import Path
import json

from n18_red_pin_proof import T, center_limits, half


EDGE=F(".99999")
TICKS=[EDGE+i*(T-2*EDGE)/3 for i in range(4)]
ENDS={
    "A": (("1.16","1.49","1.24","1.57"),("1.31","1.39")),
    "D": (("2.29","2.65","3.33","3.69"),("2.46","3.51")),
}


def dot(n,p):
    return n[0]*p[0]+n[1]*p[1]


def rectangle(x0,x1,y0,y1):
    assert x0<=x1 and y0<=y1
    return tuple(dict.fromkeys(((x0,y0),(x1,y0),(x1,y1),(x0,y1))))


def forced_rectangles(data):
    marks={tile["name"]:tuple(tile["mark"]) for tile in data["squares"] if "mark" in tile}
    assert len(marks)==14 and set(marks.values())==set(product(range(4),repeat=2))-{(1,1),(1,2)}
    covered={}
    for name,mark in marks.items():
        axes=[center_limits(mark,marks.values(),k) for k in range(2)]
        bounds=tuple(v for lo,hi in axes for v in (hi-half,lo+half))
        covered[name]=rectangle(*bounds)
    return covered


def clip(poly,axis,rhs):
    """Intersect with the closed half-plane axis dot p <= rhs, retaining points and segments."""
    if not poly:
        return ()
    a=poly[-1]
    ap=dot(axis,a)-rhs
    result=[]
    for b in poly:
        bp=dot(axis,b)-rhs
        if (ap<0<bp) or (bp<0<ap):
            s=ap/(ap-bp)
            result.append(tuple(x+s*(y-x) for x,y in zip(a,b)))
        if bp<=0:
            result.append(b)
        a,ap=b,bp
    return tuple(dict.fromkeys(result))


def core(lo,hi):
    """Fixed square guaranteed inside every unit square in the half-tangent band."""
    u=(lo+hi)/2
    c,s=(1-u*u)/(1+u*u),2*u/(1+u*u)
    return ((c,s),(-s,c)),half/(1+hi-lo)


def blocked_by(rect,axes,radius):
    """Open forbidden set. Its boundary permits touching."""
    choices=[]
    for axis in ((1,0),(0,1))+axes:
        width=radius*sum(abs(dot(axis,q)) for q in axes)
        scalars=[dot(axis,p) for p in rect]
        choices.extend(((axis,max(scalars)+width),
                        ((-axis[0],-axis[1]),-min(scalars)+width)))
    return choices


def carve(poly,forbidden):
    """Return the closed pieces that avoid the open forbidden polygon."""
    rest=poly
    for n,h in forbidden:
        # Keep the complement of this forbidden side in the overall result.
        safe=clip(rest,(-n[0],-n[1]),-h)
        if safe:
            yield safe
        rest=clip(rest,n,h)
        if not rest:
            break


def survivors(patch,rects,lo,hi):
    axes,radius=core(lo,hi)
    poss=[patch]
    for rect in rects.values():
        forbidden=blocked_by(rect,axes,radius)
        poss=[keep for poly in poss for keep in carve(poly,forbidden)]
        if not poss:
            break
    return poss


def area(poly):
    if len(poly)<3:
        return F(0)
    return abs(sum(a[0]*b[1]-a[1]*b[0] for a,b in zip(poly,poly[1:]+poly[:1])))/2


def meets(polys,box):
    x0,x1,y0,y1=box
    for poly in polys:
        for axis,rhs in (((-1,0),-x0),((1,0),x1),((0,-1),-y0),((0,1),y1)):
            poly=clip(poly,axis,rhs)
        if poly:
            return True
    return False


def sweep(rects,region,center,step,endpoints):
    patch=rectangle(*region)
    angle_rows=[]
    lo=endpoints[0]
    while lo<endpoints[1]:
        hi=min(lo+step,endpoints[1])
        keep=survivors(patch,rects,lo,hi)
        angle_rows.append((lo,hi,keep))
        lo=hi
    base=area(patch)*(endpoints[1]-endpoints[0])
    leftover=sum((hi-lo)*sum(map(area,keep)) for lo,hi,keep in angle_rows)
    def proved_empty(rad,selected):
        x,y=center
        return all(not meets(keep,(x-rad,x+rad,y-rad,y+rad)) for _,_,keep in selected)
    x,y=center
    limit=min(x-region[0],region[1]-x,y-region[2],region[3]-y)
    assert limit>0
    rad=0
    while F(rad+1,1000)<=limit and proved_empty(F(rad+1,1000),angle_rows):
        rad+=1
    return dict(bands=len(angle_rows),empty=sum(not row[2] for row in angle_rows),
                excluded_measure=float(1-leftover/base),radius_for_all_bands=str(F(rad,1000)) if rad else None,
                excluded_angles=[[str(lo),str(hi)] for lo,hi,keep in angle_rows if not keep])


def run(data):
    rects=forced_rectangles(data)
    assert (1+F(".41422"))**2>2
    report={}
    for name,(box,p) in ENDS.items():
        box=tuple(map(F,box))
        p=tuple(map(F,p))
        assert TICKS[0]<=box[0]<box[1]<=TICKS[2] and TICKS[0]<=box[2]<box[3]<=TICKS[3]
        report[name]={}
        for label,span in (("all",("-.41422",".41422")),("around_trial",(".24",".34")),
                           ("positive",("0",".41422")),("negative",("-.41422","0"))):
            report[name][label]=sweep(rects,box,p,F(".005"),tuple(map(F,span)))
    return report


def right_end_disk(data):
    """All angles: point (T-2,T-1) of F10 is inside D's inscribed disk."""
    point=(T-2,T-1)
    core=forced_rectangles(data)["F10"]
    assert point in core
    x,y=map(F,ENDS["D"][1])
    radius=F(".014")
    worst=max((a-point[0])**2+(b-point[1])**2
              for a,b in rectangle(x-radius,x+radius,y-radius,y+radius))
    assert worst<half*half
    return dict(center=[str(x),str(y)],coordinate_radius=str(radius),max_squared_distance=str(worst))


def controls(data):
    """Cross-check clipping against direct separating-axis tests on rational inputs."""
    rects=forced_rectangles(data)
    checks=0
    for box,_ in ENDS.values():
        x0,x1,y0,y1=map(F,box)
        patch=rectangle(x0,x1,y0,y1)
        for low in map(F,("-.4","-.3","-.14","0",".14",".25",".3",".4")):
            high=low+F(".005")
            axes,rad=core(low,high)
            safe=survivors(patch,rects,low,high)
            for i,j in product(range(8),repeat=2):
                x=x0+F(i,7)*(x1-x0)
                y=y0+F(j,7)*(y1-y0)
                (c,s),_=axes
                square=[(x+rad*(i*c-j*s),y+rad*(i*s+j*c))
                        for i,j in product((-1,1),repeat=2)]
                def apart(rect):
                    for n in ((1,0),(0,1))+axes:
                        pf=[dot(n,z) for z in square]
                        pg=[dot(n,z) for z in rect]
                        if max(pf)<=min(pg) or max(pg)<=min(pf):
                            return True
                    return False
                assert meets(safe,(x,x,y,y))==all(apart(r) for r in rects.values())
                checks+=1
    return checks


if __name__=="__main__":
    if not __debug__:
        raise SystemExit("Run without -O.")
    p=ArgumentParser(description=__doc__)
    p.add_argument("trial",type=Path)
    p.add_argument("--json",type=Path)
    p.add_argument("--controls",action="store_true")
    a=p.parse_args()
    data=json.loads(a.trial.read_text(encoding="utf-8"))
    result=run(data)
    disk=right_end_disk(data)
    print("D all-angle disk check",disk)
    if a.controls:
        print("Direct rational SAT checks:",controls(data))
    if a.json:
        a.json.write_text(json.dumps(dict(regions=result,right_end_disk=disk),indent=2),encoding="utf-8")
    for name,table in result.items():
        for label,details in table.items():
            print(name,label,{k:v for k,v in details.items() if k!="excluded_angles"})
