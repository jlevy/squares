"""Exact inequalities for three fixed pin segments, with all flat squares free to move."""
from fractions import Fraction as F
from pathlib import Path
from argparse import ArgumentParser
import json
from n18_wide_exact import Q, co, si, read_geometry, verify

T=F("4.82287")
half=F(1,2)
lines=[
    ("middle","F2","F9",(1,2),(T-2,T-2),"BC"),
    ("left","F5","F3",(T-3,1),(1,T-2),"AB"),
    ("right","F8","F6",(T-2,2),(2,T-1),"CD"),
]


def absolute(x):
    return -x if x<0 else x


def center_limits(mark,used,axis):
    k=mark[axis]
    others=[p[axis] for p in used if p[1-axis]==mark[1-axis]]
    tick=F(".99999")+k*(T-2*F(".99999"))/3
    return max(tick-half,half+sum(v<k for v in others)),min(tick+half,T-half-sum(v>k for v in others))


def pin_is_covered(pin,mark,used):
    for axis,x in enumerate(pin):
        low,high=center_limits(mark,used,axis)
        assert x-half<=low<=high<=x+half


def verify_lines(data):
    verify(data)
    _,geom=read_geometry(data)
    marks={s["name"]:s["mark"] for s in data["squares"] if s["orientation"]=="flat"}
    any_angle=F(".205")
    assert (1+2*any_angle)**2<2  # .205 < (sqrt(2)-1)/2
    theta_bound=F(".176")
    assert F(22,7)/18+F(".001")<theta_bound
    assert 1-theta_bound**2/2-theta_bound>2*F(".39")
    results=[]
    for which,flat1,flat2,start,end,tiles in lines:
        pin_is_covered(start,marks[flat1],marks.values())
        pin_is_covered(end,marks[flat2],marks.values())
        dx,dy=(b-a for a,b in zip(start,end))
        norm2=dx*dx+dy*dy
        assert norm2==F("3.9999700738")<4
        if which=="middle":
            # sin of the acute difference between the old red line and this one.
            assert dx*co+dy*si>0 and (dx*si-dy*co)*(dx*si-dy*co)<norm2*F(1,2000)**2
        for name in tiles:
            move=F(".10") if which=="middle" or name in ("A","D") else F(".03")
            dist=F(".39") if which=="middle" else any_angle
            x,y=(a-b for a,b in zip(geom[name][0],start))
            delta=(abs(dx)+abs(dy))*move
            foot=dx*x+dy*y
            assert foot-delta>0 and foot+delta<norm2
            cross_max=absolute(dx*y-dy*x)+delta
            assert cross_max*cross_max<dist*dist*norm2
            results.append((which,name,str(move),str(dist)))
    return results


if __name__=="__main__":
    if not __debug__:
        raise SystemExit("Run without -O.")
    p=ArgumentParser(description=__doc__)
    p.add_argument("original",type=Path)
    data=json.loads(p.parse_args().original.read_text(encoding="utf-8"))
    for row in verify_lines(data):
        print(*row)
    print("PASS: 6 pinned points, 3 exact squared lengths, 6 uniform center-box bounds.")
