"""All-angle outer packing test for the two vertically adjacent interior vacancies."""
from argparse import ArgumentParser
from concurrent.futures import ProcessPoolExecutor,as_completed
from itertools import combinations,product
from math import ceil,floor
from pathlib import Path
import json
from n18_fourteen_positions import TARGET,cells_for
from n18_fifteen_census import (Geometry,HALF,L,LINES,ROOT_UP,THIRD_EDGES,bands,
    core_axes,direction,disk_axes,limits,pair_support,pose_data,rho)
from ortools.sat.python import cp_model


def flats_for(geo,holes):
    flats={}
    for i,j in product(range(4),repeat=2):
        if (i,j) in holes:
            continue
        bounds=[]
        for index,missing in ((i,[a for a,b in holes if b==j]),(j,[b for a,b in holes if a==i])):
            rank=index-sum(a<index for a in missing)
            free=L-4+len(missing)
            bounds.append((max(rank+HALF,LINES[index]-HALF),
                           min(rank+HALF+free,LINES[index]+HALF,L-HALF)))
        flats[i,j]=geo.center(bounds)
    for p,q in combinations(flats,2):
        i,j=flats[p],flats[q]
        if p[0]==q[0] or p[1]==q[1]:
            k=int(p[0]==q[0])
            geo.model.add(geo.coords[j][k]-geo.coords[i][k]>=geo.grid)
        else:
            geo.separate(i,j,((1,0,1),(-1,0,1),(0,1,1),(0,-1,1)))
    return flats


def add_other_flat_cuts(geo,axis,index,at,flat_indices,terms):
    """Charge one unit when a flat from another mark necessarily crosses the line."""
    step=geo.grid
    threshold=500*step-501
    for mark,flat in flat_indices.items():
        if mark[axis]==index:
            continue
        lo,hi=(1000*v-at for v in geo.bounds[flat][axis])
        if lo>=threshold or hi<=-threshold:
            continue
        if -threshold<lo<=hi<threshold:
            terms.append(step)
            continue
        delta=1000*geo.coords[flat][axis]-at
        paid=geo.model.new_bool_var("extra_flat_chord")
        alternatives=[paid]
        for constraint,possible in ((delta<=-threshold,lo<=-threshold),
                                    (delta>=threshold,hi>=threshold)):
            if possible:
                avoid=geo.model.new_bool_var("")
                geo.model.add(constraint).only_enforce_if(avoid)
                alternatives.append(avoid)
        geo.model.add_bool_or(alternatives)
        terms.append(step*paid)


def line_budgets(geo,holes,cells,tiles,side=L,ticks=LINES,flat_indices=None,full_chord=False):
    for axis,index in product((0,1),range(4)):
        capacity=side-4+sum(p[axis]==index for p in holes)
        terms=[]
        at=round(1000*geo.grid*ticks[index])
        if flat_indices:
            add_other_flat_cuts(geo,axis,index,at,flat_indices,terms)
        for cell,(tile,poses,_) in zip(cells,tiles):
            a,b=cell[axis]
            if not a<=index<=b:
                continue
            amount=geo.model.new_int_var(0,floor(geo.grid*capacity),"chord")
            terms.append(amount)
            delta=1000*geo.coords[tile][axis]-at
            if a<index<b:
                dist=geo.model.new_int_var(0,5000*geo.grid,"abs")
                geo.model.add_abs_equality(dist,delta)
            else:
                dist=delta if a==index else -delta
            long_cut=None
            if capacity>=1:
                long_cut=geo.model.new_bool_var("")
                geo.model.add(amount>=geo.grid).only_enforce_if(long_cut)
                if not full_chord:
                    geo.model.add(amount<geo.grid).only_enforce_if(long_cut.Not())
            for (band,sign),flag in poses.values():
                radius=pose_data(band,sign)[0]
                co,si=direction(band[1])
                if full_chord and long_cut is not None:
                    # In the middle of the square the line meets parallel edges.
                    # Its chord is 1/max(cos(theta), sin(theta)).
                    upper=max(direction(band[0])[0],si)
                    geo.model.add(amount>=floor(geo.grid/upper)).only_enforce_if([flag,long_cut])
                rate=ceil(1000*(HALF if band[1]==THIRD_EDGES[-1] else co*si))
                rule=geo.model.add(rate*(amount+1)+dist+501>=floor(1000*geo.grid*radius))
                rule.only_enforce_if([flag,long_cut.Not()] if long_cut is not None else flag)
        geo.model.add(sum(terms)<=floor(geo.grid*capacity))


def check(k,seconds=30,grid=256,strong=False,fixed=(),edges=THIRD_EDGES,witness=False):
    near,far=cells_for(TARGET)
    cells=[near]*(4-k)+[far]*k
    geo=Geometry(grid)
    flats=flats_for(geo,TARGET)
    tiles=[]
    allposes=list(product(bands(edges),(-1,1)))
    for n,cell in enumerate(cells):
        choices=[(p,pose) for p,pose in enumerate(allposes) if not fixed or p in fixed[n]]
        if not choices:
            raise ValueError("empty orientation range")
        radius=min(pose_data(*pose)[0] for _,pose in choices)
        clearance=min(pose_data(*pose)[1] for _,pose in choices)
        box=[limits(lane,radius,clearance) for lane in cell]
        if any(x>y for x,y in box):
            return "INFEASIBLE"
        tile=geo.center(box)
        poses={}
        for p,(band,sign) in choices:
            radius,clearance,(_,outer,inner)=pose_data(band,sign)
            bound=[(ceil(grid*l-HALF),floor(grid*h+HALF)) for l,h in
                   (limits(lane,radius,clearance) for lane in cell)]
            if any(l>h for l,h in bound):
                continue
            flag=geo.model.new_bool_var("") if len(choices)>1 else geo.model.new_constant(1)
            poses[p]=((band,sign),flag)
            for v,(lo,hi) in zip(geo.coords[tile],bound):
                geo.model.add_linear_constraint(v,lo,hi).only_enforce_if(flag)
            for flat in flats.values():
                geo.separate(tile,flat,outer,[flag] if len(choices)>1 else [])
                geo.separate(tile,flat,inner,[flag] if len(choices)>1 else [])
        if not poses:
            return "INFEASIBLE"
        geo.model.add_exactly_one([f for _,f in poses.values()])
        index=geo.model.new_int_var(min(poses),max(poses),"pose")
        geo.model.add(index==sum(p*f for p,(_,f) in poses.items()))
        tiles.append((tile,poses,index))

    disk=disk_axes()
    for i,j in combinations(range(4),2):
        a,pa,ia=tiles[i]
        b,pb,ib=tiles[j]
        geo.separate(a,b,disk)
        if strong:
            pair_support(geo,tiles[i],tiles[j])
        if cells[i]==cells[j]:
            geo.model.add(ia<=ib)
        if fixed and len(pa)*len(pb)<=24:
            for (pi,fi),(pj,fj) in product(pa.values(),pb.values()):
                normals=core_axes(pose_data(*pi)[2][0],pose_data(*pj)[2][0])
                geo.separate(a,b,normals,([fi] if len(pa)>1 else [])+([fj] if len(pb)>1 else []))
    line_budgets(geo,TARGET,cells,tiles)
    solver=cp_model.CpSolver()
    solver.parameters.num_search_workers=1
    solver.parameters.linearization_level=0
    solver.parameters.max_time_in_seconds=seconds
    status=solver.solve(geo.model)
    name=solver.status_name(status)
    if not witness or status not in (cp_model.FEASIBLE,cp_model.OPTIMAL):
        return name
    def point(tile):
        return [solver.value(v)/grid for v in geo.coords[tile]]
    return dict(status=name,flats=[dict(mark=key,center=point(tile)) for key,tile in flats.items()],
                tilted=[dict(center=point(tile),angle=idx,band=list(map(str,allposes[idx][0])),sign=allposes[idx][1])
                        for tile,poses,v in tiles for idx in [solver.value(v)]])


if __name__=="__main__":
    p=ArgumentParser(description=__doc__)
    p.add_argument("--seconds",type=int,default=60)
    p.add_argument("--grid",type=int,default=256)
    p.add_argument("--workers",type=int,default=5)
    p.add_argument("--strong",action="store_true")
    p.add_argument("--log",type=Path,required=True)
    args=p.parse_args()
    with ProcessPoolExecutor(args.workers) as pool,args.log.open("w",encoding="utf-8") as f:
        jobs={pool.submit(check,k,args.seconds,args.grid,args.strong):k for k in range(5)}
        for work in as_completed(jobs):
            row=dict(narrow=jobs[work],status=work.result())
            print(json.dumps(row),file=f,flush=True)
            print(row,flush=True)
