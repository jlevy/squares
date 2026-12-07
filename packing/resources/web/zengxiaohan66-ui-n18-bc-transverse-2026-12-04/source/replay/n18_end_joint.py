"""Conservatively test simultaneous movement in four center boxes with continuous tilts."""
from argparse import ArgumentParser
from concurrent.futures import ProcessPoolExecutor,as_completed
from fractions import Fraction as F
from itertools import combinations,product
from functools import lru_cache
from math import ceil,floor
from pathlib import Path
import json

from n18_end_clearance import T,TICKS,half,center_limits,forced_rectangles,rectangle,survivors
from n18_fifteen_census import Geometry,STRAIGHT,pair_support,signed_interval,support_level
from n18_fourteen_adjacent import line_budgets
from n18_fourteen_positions import TARGET,cells_for
from n18_interior_grid_cover import arc_vertices,core_axes,direction,shapes
from ortools.sat.python import cp_model


ANCHORS={n:tuple(map(F,xy)) for n,xy in
         zip("ABCD",[("1.31","1.39"),("2.13","1.96"),("1.69","2.86"),("2.46","3.51")])}


@lru_cache(None)
def conservative_axis(x,y,g,grid):
    norm=max(abs(x),abs(y))
    x,y,g=F(x)/norm,F(y)/norm,F(g)/norm
    scale=100000
    a,b=round(scale*x),round(scale*y)
    error=scale*(abs(x)+abs(y))+5*grid*(abs(scale*x-a)+abs(scale*y-b))
    return a,b,ceil(scale*grid*g-error)


class FineGeometry(Geometry):
    def separate(self,i,j,normals,flags=()):
        choices=[f.Not() for f in flags]
        for a,b,threshold in sorted({conservative_axis(*n,self.grid) for n in normals}):
            low=high=0
            for k,factor in enumerate((a,b)):
                x0,x1=self.bounds[i][k]
                y0,y1=self.bounds[j][k]
                ends=sorted((factor*(x0-y1),factor*(x1-y0)))
                low+=ends[0]
                high+=ends[1]
            if low>=threshold:
                return
            if high<threshold:
                continue
            choice=self.model.new_bool_var("")
            delta=a*(self.coords[i][0]-self.coords[j][0])+b*(self.coords[i][1]-self.coords[j][1])
            self.model.add(delta>=threshold).only_enforce_if(choice)
            choices.append(choice)
        self.model.add_bool_or(choices)


def bands(lo,hi,step):
    result=[]
    while lo<hi:
        right=min(lo+step,hi)
        result.append((lo,right))
        lo=right
    return result


def chain_links(bounds,lo=F(".26"),hi=F(".31")):
    """Force a longitudinal A/B and C/D gap and a transverse B/C gap."""
    assert 0<=lo<hi and (1+hi)**2<2
    c,s=ceil(1000*direction(lo)[0]),ceil(1000*direction(hi)[1])
    result=[]
    for left,right,kind in (("A","B","along"),("C","D","along"),("B","C","across")):
        a,b=bounds[left],bounds[right]
        x=(b[0][0]-a[0][1],b[0][1]-a[0][0])
        y=(b[1][0]-a[1][1],b[1][1]-a[1][0])
        assert y[0]>0
        if kind=="along":
            assert x[0]>0 and max(s*x[1],c*y[1])<1000
            result.append((left,right,c,s))
        else:
            assert x[1]<0 and max(-c*x[0],s*y[1])<1000
            result.append((left,right,-s,c))
    return result


def directed_support(geo,first,second,transverse):
    i,poses_i,index_i=first
    j,poses_j,index_j=second
    table=[(p,q,support_level(a,b)) for p,(a,_) in poses_i.items() for q,(b,_) in poses_j.items()]
    need=geo.model.new_int_var(min(r[2] for r in table),max(r[2] for r in table),"directed_gap")
    geo.model.add_allowed_assignments((index_i,index_j,need),table)
    u,v=geo.coords[i],geo.coords[j]
    choices=[]
    scale=100000
    for options in (poses_i,poses_j):
        for (band,sign),flag in options.values():
            assert sign==1
            for x,y in arc_vertices(*band):
                if transverse:
                    x,y=-y,x
                a,b=round(scale*x),round(scale*y)
                err=ceil(scale*(abs(x)+abs(y))+5*geo.grid*(abs(scale*x-a)+abs(scale*y-b)))
                choice=geo.model.new_bool_var("")
                geo.model.add_implication(choice,flag)
                geo.model.add(a*(v[0]-u[0])+b*(v[1]-u[1])+err>=need*(scale//1000)*geo.grid).only_enforce_if(choice)
                choices.append(choice)
    geo.model.add_bool_or(choices)


@lru_cache(None)
def core_boxes(bounds,occupied_items,band):
    """Outer rectangles of all survivors after removing the fixed occupied regions."""
    region=rectangle(*[v for ends in bounds for v in ends])
    occupied=dict(occupied_items)
    boxes=set()
    for poly in survivors(region,occupied,*band):
        boxes.add(tuple((min(p[axis] for p in poly),max(p[axis] for p in poly)) for axis in (0,1)))
    return tuple(sorted(boxes))


def use_core_boxes(geo,index,flag,boxes):
    grid=geo.grid
    choices=[flag.Not()]
    for bounds in boxes:
        indicator=geo.model.new_bool_var("")
        for v,(a,b) in zip(geo.coords[index],bounds):
            geo.model.add_linear_constraint(v,ceil(grid*a-half),floor(grid*b+half)).only_enforce_if(indicator)
        choices.append(indicator)
    geo.model.add_bool_or(choices)


def check(job,shell=None,search_workers=1,tighten_rest=False,use_chain=False,use_directed=False,
          angle_limits=None,spatial_escape=None,position_limits=None,use_line_budgets=False,
          extra_flat_cuts=False,use_fixed_core=False,signed_domains=None,full_chord=False,bc_transverse=False,
          active_tilts="ABCD"):
    name,rad,lo,hi,step,grid,seconds,focus=job
    if active_tilts != "ABCD":
        assert bc_transverse and active_tilts in {"ABC", "BC", "BCD"}
    if signed_domains is not None and (use_chain or use_directed):
        raise ValueError("Directed chain cuts require common positive small angles.")
    if bc_transverse:
        assert signed_domains is not None and all(sign == -1 for n in "BC" for _, sign in signed_domains[n])
    geo=FineGeometry(grid)
    used=sorted(set(product(range(4),repeat=2))-{(1,1),(1,2)})
    occupied=()
    if use_fixed_core:
        marked=dict(squares=[dict(name=f"{i}-{j}",mark=(i,j)) for i,j in used])
        occupied=tuple(forced_rectangles(marked).items())
    flat={p:geo.center([center_limits(p,used,k) for k in range(2)]) for p in used}
    for p,q in combinations(used,2):
        i,j=flat[p],flat[q]
        if p[0]==q[0] or p[1]==q[1]:
            k=int(p[0]==q[0])
            geo.model.add(geo.coords[j][k]-geo.coords[i][k]>=grid)
        else:
            geo.separate(i,j,STRAIGHT)
    tiles=[]
    windows={}
    tile_indices={}
    angle_windows={}
    for tile in active_tilts:
        x,y=ANCHORS[tile]
        radii=[rad,rad]
        if tighten_rest:
            radii=[shell[3],shell[3]]
            if tile==shell[0]:
                radii[shell[1]]=rad
        bounds=[(max(q-r,TICKS[0]),min(q+r,t)) for q,r,t in zip((x,y),radii,TICKS[2:])]
        if position_limits and tile in position_limits:
            bounds=[(max(a,c),min(b,d)) for (a,b),(c,d) in zip(bounds,position_limits[tile])]
        if shell and tile==shell[0]:
            _,axis,sign,inner=shell
            ref=(x,y)[axis]
            low,high=bounds[axis]
            bounds[axis]=(max(low,ref+inner),high) if sign>0 else (low,min(high,ref-inner))
        index=geo.center(bounds)
        windows[tile]=bounds
        tile_indices[tile]=index
        poses={}
        cores={}
        tile_lo,tile_hi=lo,hi
        if focus:
            if tile==focus[0]:
                tile_hi=F(".26")
            elif tile==focus[1]:
                tile_lo=F(".31")
        if angle_limits:
            tile_lo,tile_hi=angle_limits[tile]
        angle_windows[tile]=tile_lo,tile_hi
        candidates=(signed_domains[tile] if signed_domains is not None else
                    tuple((band,1) for band in bands(tile_lo,tile_hi,step)))
        for pose in candidates:
            band,sign=pose
            boxes=core_boxes(tuple(bounds),occupied_items=occupied,band=signed_interval(pose)) if use_fixed_core else ()
            if signed_domains is not None and use_fixed_core and not boxes:
                continue
            k=len(poses)
            cap=sum(direction(band[0]))/2
            core,outer,inner=shapes(*pose)
            flag=geo.model.new_bool_var("")
            poses[k]=pose,flag
            cores[k]=core
            if use_fixed_core:
                use_core_boxes(geo,index,flag,boxes)
            for var in geo.coords[index]:
                geo.model.add_linear_constraint(var,ceil(grid*cap-half),floor(grid*(T-cap)+half)).only_enforce_if(flag)
            for f in flat.values():
                geo.separate(index,f,outer,[flag])
                geo.separate(index,f,inner,[flag])
        flags=[flag for _,flag in poses.values()]
        if not flags:
            return dict(name=name,status="INFEASIBLE",no_footprint=tile)
        geo.model.add_exactly_one(flags)
        k=geo.model.new_int_var(0,len(flags)-1,"angle_band")
        geo.model.add(k==sum(i*flag for i,flag in enumerate(flags)))
        tiles.append(((index,poses,k),cores))
    directed={}
    if spatial_escape is not None:
        # The prerequisite rules out the enclosed box with these orientation ranges.
        sides=[]
        for tile,xy in ANCHORS.items():
            for k,q in enumerate(xy):
                var=geo.coords[tile_indices[tile]][k]
                for constraint in (var<=floor(grid*(q-spatial_escape)+half),
                                   var>=ceil(grid*(q+spatial_escape)-half)):
                    flag=geo.model.new_bool_var("")
                    geo.model.add(constraint).only_enforce_if(flag)
                    sides.append(flag)
        geo.model.add_bool_or(sides)
    if use_chain:
        low=min(v[0] for v in angle_windows.values())
        high=max(v[1] for v in angle_windows.values())
        for left,right,a,b in chain_links(windows,low,high):
            u,v=(geo.coords[tile_indices[n]] for n in (left,right))
            geo.model.add(a*(v[0]-u[0])+b*(v[1]-u[1])>=1000*grid-abs(a)-abs(b))
            if use_directed:
                directed[tile_indices[left],tile_indices[right]]=a<0
    if use_line_budgets:
        wide,_=cells_for(TARGET)
        line_budgets(geo,TARGET,[wide]*4,[t[0] for t in tiles],side=T,ticks=TICKS,
                     flat_indices=flat if extra_flat_cuts else None,full_chord=full_chord)
    for (first,a),(second,b) in combinations(tiles,2):
        key=first[0],second[0]
        if bc_transverse and key==(tile_indices["B"],tile_indices["C"]):
            left,right=windows["B"],windows["C"]
            assert right[0][1]<left[0][0] and right[1][0]>left[1][1]
            maxu=max(hi for n in "BC" for (_,hi),_ in signed_domains[n])
            assert (left[0][1]-right[0][0])*direction(maxu)[1]<1
            geo.model.add(geo.coords[key[1]][1]-geo.coords[key[0]][1]>=grid)
            pair_support(geo,first,second,normal_indices=(3,))
        elif key in directed:
            directed_support(geo,first,second,directed[key])
        else:
            pair_support(geo,first,second)
        for i,j in product(a,b):
            geo.separate(first[0],second[0],core_axes(a[i],b[j]),[first[1][i][1],second[1][j][1]])
    solver=cp_model.CpSolver()
    solver.parameters.max_time_in_seconds=seconds
    solver.parameters.num_search_workers=search_workers
    outcome=solver.solve(geo.model)
    row=dict(name=name,radius=str(rad),angle_half_tan=[str(lo),str(hi)],step=str(step),focus=focus,
             grid=grid,status=solver.status_name(outcome),variables=len(geo.model.proto.variables),
             constraints=len(geo.model.proto.constraints))
    if shell:
        row["shell"]=[*shell[:3],str(shell[3])]
        row["rest_radius"]=str(shell[3] if tighten_rest else rad)
        row["chain"]=use_chain
        row["directed"]=use_directed
    if angle_limits:
        row["angle_limits"]={n:list(map(str,t)) for n,t in angle_windows.items()}
    if spatial_escape is not None:
        row["spatial_escape"]=str(spatial_escape)
    if position_limits:
        row["position_limits"]={n:[list(map(str,v)) for v in rect] for n,rect in position_limits.items()}
    if use_line_budgets:
        row["line_budgets"]=True
        row["extra_flat_cuts"]=extra_flat_cuts
        if full_chord:
            row["full_chord"]=True
    if use_fixed_core:
        row["fixed_core_boxes"]=True
    if signed_domains is not None:
        row["surviving_angle_bands"]={n:len(poses) for n,((_,poses,_),_) in zip(active_tilts,tiles)}
    if bc_transverse:
        row["bc_transverse"]=True
    if active_tilts != "ABCD":
        row["active_tilts"]=active_tilts
    if outcome in (cp_model.FEASIBLE,cp_model.OPTIMAL):
        row["flat_centers"]={f"{i},{j}":[solver.value(v)/grid for v in geo.coords[k]]
                             for (i,j),k in flat.items()}
        row["remaining_outer_witness"]=[
            dict(name=n,center=[solver.value(v)/grid for v in geo.coords[index]],
                 band=list(map(str,signed_interval(poses[solver.value(k)][0]))))
            for n,((index,poses,k),_) in zip(active_tilts,tiles)]
    return row


if __name__=="__main__":
    p=ArgumentParser(description=__doc__)
    p.add_argument("log",type=Path)
    p.add_argument("--seconds",type=int,default=35)
    p.add_argument("--workers",type=int,default=6)
    p.add_argument("--extend",action="store_true")
    p.add_argument("--only")
    p.add_argument("--grid",type=int)
    p.add_argument("--mixed",action="store_true")
    p.add_argument("--shell",action="store_true")
    p.add_argument("--inner",type=F,default=F(".12"))
    p.add_argument("--outer",type=F,default=F(".16"))
    p.add_argument("--step",type=F,default=F(".005"))
    p.add_argument("--search-workers",type=int,default=1)
    p.add_argument("--restrict-after",type=Path)
    p.add_argument("--chain",action="store_true")
    p.add_argument("--directed",action="store_true")
    args=p.parse_args()
    specs=[
        ("narrow",".025",".26",".31",".005",32768),
        ("middle",".05",".26",".31",".005",32768),
        ("wide",".09",".26",".31",".005",32768),
        ("broad-angles",".05",".24",".34",".01",32768),
        ("tight-angles",".09",".275",".295",".0025",32768),
    ]
    if args.extend:
        specs=[
            ("wide-second-grid",".09",".26",".31",".005",65536),
            ("wider",".12",".26",".31",".005",32768),
            ("widest",".16",".26",".31",".005",32768),
            ("lower-steps",".09",".25",".31",".005",32768),
            ("upper-steps",".09",".26",".32",".005",32768),
        ]
    jobs=[(n,F(r),F(a),F(b),F(s),args.grid or g,args.seconds,()) for n,r,a,b,s,g in specs
          if args.only is None or args.only==n]
    if args.mixed:
        jobs=[(f"low-{i}-high-{j}",F(".09"),F(".25"),F(".32"),F(".005"),args.grid or 32768,args.seconds,(i,j))
              for i,j in product("ABCD",repeat=2) if i!=j]
    tasks=[(job,None,args.search_workers,False,False,False) for job in jobs]
    if args.shell:
        if not F(0)<args.inner<args.outer<=F(".2") or args.step<=0:
            p.error("Require 0 < inner < outer <= 0.2 and a positive step.")
        if args.chain and (args.only!="D-down" or not args.restrict_after or
                           (args.inner,args.outer)!=(F(".12"),F(".16"))):
            p.error("--chain is specific to the covered D-down case between 0.12 and 0.16.")
        if args.directed and not args.chain:
            p.error("--directed requires --chain.")
        dirs=("left","right","down","up")
        branches=[(f"{tile}-{d}",tile,k//2,1 if k%2 else -1)
                  for tile in "ABCD" for k,d in enumerate(dirs)]
        tasks=[((name,args.outer,F(".26"),F(".31"),args.step,args.grid or 32768,args.seconds,()),
                (tile,axis,sign,args.inner),args.search_workers,bool(args.restrict_after),args.chain,args.directed)
               for name,tile,axis,sign in branches if args.only is None or args.only==name]
        if args.restrict_after:
            if len(tasks)!=1:
                p.error("--restrict-after requires one --only branch")
            verified=set()
            for ln in args.restrict_after.read_text(encoding="utf-8").splitlines():
                row=json.loads(ln)
                if row["status"]=="INFEASIBLE" and F(row["radius"])==args.outer and F(row["shell"][3])==args.inner:
                    assert F(row.get("rest_radius",row["radius"]))==args.outer
                    assert list(map(F,row["angle_half_tan"]))==[F(".26"),F(".31")]
                    match=next((part for part in branches if part[0]==row["name"]),None)
                    assert match and list(match[1:])==row["shell"][:3]
                    verified.add(row["name"])
            if not {n for n,*_ in branches if n!=args.only}<=verified:
                p.error("A full-width log must exclude each of the other 15 branches.")
    if not tasks:
        p.error("--only did not match any case")
    with ProcessPoolExecutor(args.workers) as pool, args.log.open("w",encoding="utf-8") as log:
        pending=[pool.submit(check,*task) for task in tasks]
        for result in as_completed(pending):
            line=result.result()
            print(json.dumps(line),file=log,flush=True)
            print(line,flush=True)
