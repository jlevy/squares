"""Move all centers and the four rotations while preserving the two central vacancies."""
from argparse import ArgumentParser
from concurrent.futures import ProcessPoolExecutor
from fractions import Fraction
from pathlib import Path
import json
import math

from search_smaller_n18 import I, N, axes_at, evaluate
from n18_wall_first import loss
from n18_fourteen_witness import validate
import numpy as np
from scipy.optimize import minimize

TARGET=4.82287566
FREE=np.ones(3*N+1,dtype=bool)
FREE[2:3*14:3]=False
EDGE=.99999


def unpack(data):
    return np.array([[float(s["x"]),float(s["y"]),2*math.atan(float(s["tan_half"]))]
                     for s in data["squares"]])


def lane_constraints(marks):
    rows=[]
    intercepts=[]
    def add(i,axis,index,sign,pad):
        row=np.zeros(3*N+1)
        row[3*i+axis]=sign
        row[-1]=-sign*index/3
        rows.append(row)
        intercepts.append(pad-sign*(1-2*index/3)*EDGE)
    for i,mark in enumerate(marks):
        for axis,index in enumerate(mark):
            for sign in (-1,1):
                add(i,axis,index,sign,.5-2.e-9)
    for i in range(14,N):
        for axis,hi in enumerate((2,3)):
            add(i,axis,0,1,-2.e-9)
            add(i,axis,hi,-1,-2.e-9)
    return np.array(rows),np.array(intercepts)


def warm(layout,marks):
    ticks=np.linspace(EDGE,TARGET-EDGE,4)
    bounds=[]
    for mark in marks:
        bounds.extend((max(.5,ticks[j]-.5),min(TARGET-.5,ticks[j]+.5)) for j in mark)
        bounds.append((0.,0.))
    for i in range(4):
        bounds.extend(((ticks[0],ticks[2]),(ticks[0],ticks[3]),(-2.36,2.36)))
    fit=minimize(loss,layout.ravel(),args=(TARGET,),jac=True,method="L-BFGS-B",bounds=bounds,
                 options=dict(maxiter=210,ftol=1.e-15,gtol=2.e-9,maxls=32))
    return fit.x.reshape(N,3)


def squeeze(layout,marks,rng,tile_limits=None):
    shape,offset=lane_constraints(marks)
    z=np.r_[layout.ravel(),4.83]
    objective=np.zeros(FREE.sum())
    objective[-1]=1
    bounds=[(-2.36,2.36) if j%3==2 else (.5,5.2) for j in range(3*N) if FREE[j]]
    if tile_limits is not None:
        bounds[-12:]=tile_limits
    bounds.append((4.7,5.7))
    best=None
    for mode in ("dynamic","fixed","refresh"):
        axes=(np.full(len(I),-1,dtype=int) if mode=="dynamic" else
              axes_at(z,rng.normal(0,1.e-10,(len(I),4))))
        last=None
        def both(x):
            nonlocal last
            if last is None or not np.array_equal(x,last[0]):
                z[FREE]=x
                gaps,jac=evaluate(z,axes,1.e-13)
                last=(x.copy(),np.r_[gaps,shape@z+offset],np.vstack((jac,shape))[:,FREE])
            return last
        fit=minimize(lambda x:x[-1],z[FREE].copy(),jac=lambda x:objective,method="SLSQP",bounds=bounds,
                     constraints=dict(type="ineq",fun=lambda x:both(x)[1],jac=lambda x:both(x)[2]),
                     options=dict(maxiter=95,ftol=4.e-13))
        z[FREE]=fit.x
        gap=float(evaluate(z,np.full(len(I),-1,dtype=int),0.)[0].min())
        if gap>=-1.e-7 and min(shape@z+offset)>=-1.e-9 and (best is None or z[-1]+12*max(0,-gap)<best[0]):
            best=(z[-1]+12*max(0,-gap),z.copy(),gap)
    return best


def certificate(z,gap,marks):
    p=z[:-1].reshape(N,3)
    for extra in (3.e-12,2.e-11,1.e-10,1.e-9):
        side=math.ceil((z[-1]+12*max(0,-gap)+extra)*1.e12)/1.e12
        scale=side/z[-1]
        data=dict(side=f"{side:.12f}",narrow=0,squares=[])
        for i,(x,y,angle) in enumerate(p):
            angle=(angle+math.pi/4)%(math.pi/2)-math.pi/4
            if i>=14 and abs(angle)<1.e-7:
                return None
            item=dict(x=f"{x*scale:.15f}",y=f"{y*scale:.15f}",tan_half=f"{math.tan(angle/2):.16f}")
            if i<14:
                item["mark"]=marks[i]
            data["squares"].append(item)
        if validate(data):
            return data
    return None


def run(job):
    seed,source=job
    rng=np.random.default_rng(870341+seed)
    p=unpack(source)
    marks=[s["mark"] for s in source["squares"][:14]]
    mode=seed%6
    if seed:
        spread=(.025,.11,.18,.28,.36,.10)[mode]
        p[:, :2]+=rng.normal(0,spread,(N,2))
        p[14:, 2]+=rng.normal(0,1.6*spread,4)
        if mode in (2,3):
            flips=rng.choice(4,rng.integers(1,4),replace=False)
            p[14+flips,2]*=-1.
        if mode==4:
            p[14:,2]=rng.uniform(-math.pi/4,math.pi/4,4)
        if mode==5:
            axis=rng.integers(2)
            p[14:,axis]+=rng.uniform(-.55,.55,4)
        p=warm(p,marks)
    best=squeeze(p,marks,rng)
    if best is None:
        return seed,None,None
    estimate,z,gap=best
    data=certificate(z,gap,marks) if estimate<float(source["side"])+1.e-9 else None
    return seed,float(estimate),data


if __name__=="__main__":
    cli=ArgumentParser(description=__doc__)
    for key in ("source","certificate","log"):
        cli.add_argument(key,type=Path)
    cli.add_argument("--trials",type=int,default=180)
    cli.add_argument("--workers",type=int,default=6)
    cli.add_argument("--offset",type=int,default=0)
    args=cli.parse_args()
    source=json.loads(args.source.read_text(encoding="utf-8"))
    assert source["narrow"]==0 and validate(source)
    best=Fraction(source["side"])
    jobs=((i,source) for i in range(args.offset,args.offset+args.trials))
    with ProcessPoolExecutor(args.workers) as pool,args.log.open("w",encoding="utf-8") as log:
        for seed,estimate,data in pool.map(run,jobs):
            row=dict(seed=seed,estimate=estimate,verified=data["side"] if data else None)
            print(json.dumps(row),file=log,flush=True)
            if data and Fraction(data["side"])<best:
                best=Fraction(data["side"])
                args.certificate.write_text(json.dumps(data,indent=2),encoding="utf-8")
                print("seed",seed,"verified",data["side"],flush=True)
