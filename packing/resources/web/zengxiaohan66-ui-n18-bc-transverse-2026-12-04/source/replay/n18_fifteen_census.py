"""Enumerate all locations of three unit squares among fifteen labelled flat tiles."""
from argparse import ArgumentParser
from collections import Counter
from concurrent.futures import ProcessPoolExecutor, as_completed
from fractions import Fraction as F
from functools import lru_cache, partial
from itertools import combinations, combinations_with_replacement, product
from math import ceil, floor
from pathlib import Path
import json

from n18_interior_grid_cover import (EDGE, HALF, SIDE_HI, THIRD_EDGES, arc_vertices, bands, core_axes,
                                     direction, integer_axis, mark, shapes)
from ortools.sat.python import cp_model

L = SIDE_HI
FREE = L-4
LINES = tuple(mark(i,L) for i in range(4))
PITCH = LINES[1]-LINES[0]
ROOT_UP = F("1.414214")
ROOT_DOWN = F("1.41421")
HOLES = ((0,0),(0,1),(1,1))
STRAIGHT = ((1,0,1),(-1,0,1),(0,1,1),(0,-1,1))


def rho(w):
    return (w-FREE*(w*w-1))/2


def lanes(short):
    """A lane is the interval between consecutive full lines (or a wall)."""
    full = [i for i in range(4) if i != short]
    ends = [-1,*full,4]
    # At a full outer line a center cannot lie between the wall and line:
    # R+rho=w-free*(w*w-1)/2 is concave, with endpoint values > EDGE.
    assert EDGE < 1 and ROOT_DOWN-FREE/2 > EDGE and ROOT_DOWN**2<2<ROOT_UP**2
    assert FREE>HALF and PITCH<1 and LINES[0]==L-LINES[-1]
    return tuple((a,b) for a,b in zip(ends,ends[1:]) if (a,b) not in ((-1,0),(3,4)))


def kind(hole, cell):
    x,y = cell
    sx = x[0]<hole[0]<x[1]
    sy = y[0]<hole[1]<y[1]
    return ("X" if sx else "R") if sy else ("C" if sx else "O")


def transpose(cells):
    return tuple(sorted((y,x) for x,y in cells))


def census():
    for hole in HOLES:
        cells = list(product(lanes(hole[0]),lanes(hole[1])))
        for triple in combinations_with_replacement(cells,3):
            yield hole,triple


def representative(hole,triple):
    return min(triple,transpose(triple)) if hole[0]==hole[1] else triple


def limits(lane, radius, clearance):
    a,b = lane
    low = radius if a==-1 else LINES[a]+clearance
    high = L-radius if b==4 else LINES[b]-clearance
    return max(radius,low),min(L-radius,high)


@lru_cache(None)
def pose_data(band,sign):
    low,high = band
    radius = sum(direction(low))/2
    width = ROOT_UP if high==THIRD_EDGES[-1] else sum(direction(high))
    return radius,rho(width),shapes(band,sign)


class Geometry:
    def __init__(self,grid):
        self.model = cp_model.CpModel()
        self.grid = grid
        self.bounds = []
        self.coords = []

    def center(self,box):
        grid = self.grid
        bounds = tuple((ceil(grid*l-HALF),floor(grid*h+HALF)) for l,h in box)
        assert all(l<=h for l,h in bounds)
        tile = len(self.coords)
        self.coords.append(tuple(self.model.new_int_var(l,h,f"v{tile}_{ax}") for ax,(l,h) in enumerate(bounds)))
        self.bounds.append(bounds)
        return tile

    def separate(self,i,j,normals,flags=()):
        terms = []
        for a,b,threshold in sorted({integer_axis(*n,self.grid) for n in normals}):
            low = high = 0
            for axis,m in enumerate((a,b)):
                x0,x1=self.bounds[i][axis]
                y0,y1=self.bounds[j][axis]
                ends=m*(x0-y1),m*(x1-y0)
                low+=min(ends)
                high+=max(ends)
            if low>=threshold:
                return
            if high>=threshold:
                terms.append(a*(self.coords[i][0]-self.coords[j][0])+b*(self.coords[i][1]-self.coords[j][1])>=threshold)
        if len(terms)==1:
            self.model.add(terms[0]).only_enforce_if(flags)
            return
        alternatives=[f.Not() for f in flags]
        for term in terms:
            choose=self.model.new_bool_var("")
            self.model.add(term).only_enforce_if(choose)
            alternatives.append(choose)
        self.model.add_bool_or(alternatives)

    def flats(self,hole):
        flats={}
        for i,j in product(range(4),repeat=2):
            if (i,j)==hole:
                continue
            box=[]
            for index,short,missing in ((i,j==hole[1],hole[0]),(j,i==hole[0],hole[1])):
                rank=index-int(short and index>missing)
                box.append((max(rank+HALF,LINES[index]-HALF),
                            min(rank+HALF+FREE+int(short),LINES[index]+HALF,L-HALF)))
            flats[i,j]=self.center(box)
        for a,b in combinations(flats,2):
            i,j=flats[a],flats[b]
            if a[0]==b[0] or a[1]==b[1]:
                axis=int(a[0]==b[0])
                self.model.add(self.coords[j][axis]-self.coords[i][axis]>=self.grid)
            else:
                self.separate(i,j,STRAIGHT)
        return list(flats.values())


def disk_axes():
    # For some true normal parallel to the difference of the two centers
    # the projection is >= 1. Enclose each possible normal arc by its
    # endpoint tangents (their intersection is a vertex).
    from n18_interior_grid_cover import arc_vertices
    axes=set()
    for lo,hi in zip((F(0),F(1,4),F(1,2),F(3,4)),(F(1,4),F(1,2),F(3,4),F(1))):
        for x,y in arc_vertices(lo,hi):
            axes.update(((x,y,1),(-y,x,1),(-x,-y,1),(y,-x,1)))
    return sorted(axes)


def signed_interval(pose):
    (a,b),sign=pose
    return (a,b) if sign>0 else (-b,-a)


@lru_cache(None)
def support_level(pose,other):
    a,b=signed_interval(pose)
    c,d=signed_interval(other)
    lo,hi=(a-d)/(1+a*d),(b-c)/(1+b*c)
    points=[lo,hi]+[u for u in (-1,0,1) if lo<=u<=hi]
    width=min(sum(map(abs,direction(u))) for u in points)
    return floor(1000*(1+width)/2)


def pair_support(geo,first,second,normal_indices=(0,1,2,3)):
    i,poses_i,index_i=first
    j,poses_j,index_j=second
    if i>j:
        raise ValueError("tile indices out of order")
    levels=[(p,t,support_level(pi,pj)) for p,(pi,_) in poses_i.items() for t,(pj,_) in poses_j.items()]
    level=geo.model.new_int_var(min(v for _,_,v in levels),max(v for _,_,v in levels),"support")
    geo.model.add_allowed_assignments([index_i,index_j,level],levels)
    choices=[]
    for owner,poses in ((i,poses_i),(j,poses_j)):
        for pose,flag in poses.values():
            vertices=arc_vertices(*signed_interval(pose))
            normals={((x,y),(-y,x),(-x,-y),(y,-x))[k] for x,y in vertices for k in normal_indices}
            for x,y in sorted(normals):
                a,b=round(1000*x),round(1000*y)
                error=ceil(1000*(abs(x)+abs(y))+5*geo.grid*(abs(1000*x-a)+abs(1000*y-b)))
                maximum=sum(max(m*(geo.bounds[i][k][1]-geo.bounds[j][k][0]),
                                m*(geo.bounds[i][k][0]-geo.bounds[j][k][1])) for k,m in enumerate((a,b)))
                if maximum+error<geo.grid*1000:
                    continue
                axis=geo.model.new_bool_var("")
                choices.append(axis)
                geo.model.add_implication(axis,flag)
                delta=a*(geo.coords[i][0]-geo.coords[j][0])+b*(geo.coords[i][1]-geo.coords[j][1])
                geo.model.add(delta+error>=geo.grid*level).only_enforce_if(axis)
    geo.model.add_bool_or(choices)


def shared_lines(geo,hole,cells,tiles):
    for axis,index in product(range(2),range(4)):
        short=index==hole[axis]
        capacity=L-4+int(short)
        lengths=[]
        for cell,(tile,poses,_) in zip(cells,tiles):
            a,b=cell[axis]
            if index not in (a,b) and not (short and a<index<b):
                continue
            length=geo.model.new_int_var(0,floor(geo.grid*capacity),"chord")
            lengths.append(length)
            center=geo.coords[tile][axis]
            line=round(1000*geo.grid*LINES[index])
            if a<index<b:
                distance=geo.model.new_int_var(0,5000*geo.grid,"distance")
                geo.model.add_abs_equality(distance,1000*center-line)
            else:
                distance=(1 if index==a else -1)*(1000*center-line)
            plateau=None
            if short:
                plateau=geo.model.new_bool_var("")
                geo.model.add(length>=geo.grid).only_enforce_if(plateau)
            for (band,sign),flag in poses.values():
                radius,_,_=pose_data(band,sign)
                co,si=direction(band[1])
                rate=ceil(1000*(HALF if band[1]==THIRD_EDGES[-1] else co*si))
                # The line may miss the tile. Otherwise a chord below 1 has
                # depth length*sin*cos. Floor its length in grid units;
                # 501 covers rounding of both the center and the line.
                rule=geo.model.add(rate*(length+1)+distance+501>=floor(1000*geo.grid*radius))
                rule.only_enforce_if([flag,plateau.Not()] if short else [flag])
        geo.model.add(sum(lengths)<=floor(geo.grid*capacity))


def check(job, seconds=10, grid=128, edges=THIRD_EDGES, strong=False, fixed=(), pinned=()):
    hole,cells=job
    geo=Geometry(grid)
    model=geo.model
    flats=geo.flats(hole)
    tiles=[]
    for k,cell in enumerate(cells):
        pose_list=list(product(bands(edges),(-1,1))) if not pinned or pinned[k] is None else [pinned[k]]
        if len(pose_list)==1:
            radius,clearance,_=pose_data(*pose_list[0])
        else:
            radius,clearance=HALF,rho(ROOT_UP)
        box=[limits(lane,radius,clearance) for lane in cell]
        if any(lo>hi for lo,hi in box):
            return "INFEASIBLE"
        tile=geo.center(box)
        poses={}
        for p,(band,sign) in enumerate(pose_list):
            if fixed and fixed[k] is not None and p not in fixed[k]:
                continue
            radius,clearance,(_,outer,inner)=pose_data(band,sign)
            allowed=[(ceil(grid*l-HALF),floor(grid*h+HALF)) for l,h in
                     (limits(lane,radius,clearance) for lane in cell)]
            if any(l>h for l,h in allowed):
                continue
            flag=model.new_constant(1) if len(pose_list)==1 else model.new_bool_var("")
            poses[p]=((band,sign),flag)
            for coord,(lo,hi) in zip(geo.coords[tile],allowed):
                model.add_linear_constraint(coord,lo,hi).only_enforce_if(flag)
            for flat in flats:
                flags=[] if len(pose_list)==1 else [flag]
                geo.separate(tile,flat,outer,flags)
                geo.separate(tile,flat,inner,flags)
        flags=[f for _,f in poses.values()]
        if not flags:
            return "INFEASIBLE"
        model.add_exactly_one(flags)
        index=model.new_int_var(min(poses),max(poses),"pose") if strong else None
        if strong:
            model.add(index==sum(p*v[1] for p,v in poses.items()))
        tiles.append((tile,poses,index))
    normals=disk_axes()
    for i,j in combinations(range(3),2):
        geo.separate(tiles[i][0],tiles[j][0],normals)
        if strong:
            pair_support(geo,tiles[i],tiles[j])
        if fixed or pinned:
            left,lp,_=tiles[i]
            right,rp,_=tiles[j]
            for (pi,fi),(pj,fj) in product(lp.values(),rp.values()):
                ca=pose_data(*pi)[2][0]
                cb=pose_data(*pj)[2][0]
                flags=([fi] if len(lp)>1 else [])+([fj] if len(rp)>1 else [])
                geo.separate(left,right,core_axes(ca,cb),flags)
        if cells[i]==cells[j] and not pinned:
            if strong:
                model.add(tiles[i][2]<=tiles[j][2])
            else:
                model.add(geo.coords[tiles[i][0]][0]<=geo.coords[tiles[j][0]][0])
    if strong or pinned:
        shared_lines(geo,hole,cells,tiles)
    solver=cp_model.CpSolver()
    solver.parameters.max_time_in_seconds=seconds
    solver.parameters.num_search_workers=1
    solver.parameters.linearization_level=0
    return solver.status_name(solver.solve(model))


if __name__=="__main__":
    parser=ArgumentParser(description=__doc__)
    parser.add_argument("--workers",type=int,default=8)
    parser.add_argument("--seconds",type=int,default=20)
    parser.add_argument("--grid",type=int,default=128)
    parser.add_argument("--log",type=Path,required=True)
    parser.add_argument("--retry",type=Path)
    parser.add_argument("--strong",action="store_true")
    args=parser.parse_args()
    jobs=[(h,t) for h,t in census() if representative(h,t)==t]
    if args.retry:
        old={json.dumps([r["hole"],r["cells"]]) for r in map(json.loads,args.retry.read_text().splitlines())
             if r["status"]=="INFEASIBLE"}
        jobs=[job for job in jobs if json.dumps(job) not in old]
    counts=Counter()
    with ProcessPoolExecutor(args.workers) as pool,args.log.open("w",encoding="utf-8") as out:
        running={pool.submit(check,job,args.seconds,args.grid,THIRD_EDGES,args.strong):job for job in jobs}
        for future in as_completed(running):
            h,t=running[future]
            status=future.result()
            counts[status]+=1
            print(json.dumps(dict(hole=h,cells=t,types=sorted(kind(h,c) for c in t),status=status)),file=out,flush=True)
    print(len(jobs),dict(counts))
