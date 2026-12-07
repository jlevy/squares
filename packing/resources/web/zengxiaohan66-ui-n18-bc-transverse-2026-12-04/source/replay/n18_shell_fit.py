"""Numerically fit actual squares in the last D-down branch."""
from argparse import ArgumentParser
from fractions import Fraction as F
from itertools import combinations
from pathlib import Path
import json
import math

from n18_end_joint import ANCHORS
from n18_red_pin_proof import center_limits,T
from n18_wide_squeeze import unpack
from n18_fourteen_witness import validate
from n18_wall_polish import max_clearance
from n18_three_audit import dot,exact_geometry
import numpy as np


def trial_data(source,layout):
    data=dict(side=str(float(T)),narrow=0,squares=[])
    for src,(x,y,a) in zip(source["squares"],layout):
        sq=dict(name=src["name"],x=f"{x:.16f}",y=f"{y:.16f}",tan_half=f"{math.tan(a/2):.17f}")
        if "mark" in src:
            sq["mark"]=src["mark"]
        data["squares"].append(sq)
    return data


def collisions(data):
    geo=exact_geometry(data)
    bad=[]
    for (i,(_,a,ps)),(j,(_,b,qs)) in combinations(geo.items(),2):
        best=F(-10)
        for n in a+b:
            p,q=[dot(n,x) for x in ps],[dot(n,x) for x in qs]
            best=max(best,min(p)-max(q),min(q)-max(p))
        if best<0:
            bad.append((i,j,float(-best)))
    return sorted(bad,key=lambda item:-item[2])


def fit(data,trials):
    init=unpack(data)
    marks=[tuple(t["mark"]) for t in data["squares"] if "mark" in t]
    boxes=[]
    for m in marks:
        for k in range(2):
            a,b=center_limits(m,marks,k)
            boxes.append((float(a)+1.e-10,float(b)-1.e-10))
        boxes.append((0,0))
    angles=tuple(2*math.atan(v) for v in (.26,.31))
    for name,(x,y) in ANCHORS.items():
        boxes.extend(((float(x)-.12,float(x)+.12),
                      (3.35,3.39) if name=="D" else (float(y)-.12,float(y)+.12),angles))
    bounds=np.array(boxes)
    rng=np.random.default_rng(176229)
    best=None
    log=[]
    for i in range(trials):
        start=init.copy() if i==0 or i%3==0 else best[1].copy()
        if i:
            start[:,:2]+=rng.normal(0.,.05 if i%2 else .10,(18,2))
            start[14:,2]+=rng.normal(0.,.025,4)
        coords,gaps=max_clearance(start,bounds,side=float(T))
        score=float(min(gaps))
        log.append(score)
        if best is None or score>best[0]:
            best=score,coords
    result=trial_data(data,best[1])
    if validate(result):
        return dict(trials=trials,verified=True,scores=log),result
    return dict(trials=trials,verified=False,scores=log,worst=best[0],collisions=collisions(result)),result


if __name__=="__main__":
    p=ArgumentParser(description=__doc__)
    p.add_argument("trial",type=Path)
    p.add_argument("output",type=Path)
    p.add_argument("--trials",type=int,default=48)
    args=p.parse_args()
    report,data=fit(json.loads(args.trial.read_text(encoding="utf-8")),args.trials)
    args.output.write_text(json.dumps(dict(report=report,layout=data),indent=2),encoding="utf-8")
    print({k:v for k,v in report.items() if k!="scores"})
