"""Outer integer approximation for the interior vacancy and the opposite ordinary gap.

Uses no continuous-solver constraints or bounds on the third tile's orientation.
Install ortools, then run this file with Python 3.
"""
from argparse import ArgumentParser
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from fractions import Fraction as F
from functools import lru_cache, partial
from itertools import combinations, combinations_with_replacement, product
from math import ceil, floor

import ortools
from ortools.sat.python import cp_model


HALF = F(1, 2)
SIDE_LO, SIDE_HI = F("4.82287565"), F("4.82288")
EDGE = F(".99999")
FLAT = F(1), F(0), HALF
CORE_EDGES = tuple(map(F, ("0",".045",".09",".135",".19",".245",".30",".355",".41422")))
THIRD_EDGES = tuple(map(F, ("0",".08",".16",".24",".32",".39",".41422")))


def direction(u):
    return (1-u*u)/(1+u*u), 2*u/(1+u*u)


def arc_vertices(lo, hi):
    """The endpoints and the intersection of their tangents enclose the arc."""
    x,y = direction(lo)
    a,b = direction(hi)
    det = x*b-y*a
    return ((x,y),(a,b),((b-y)/det,(x-a)/det))


def core_axes(first, second):
    """Actual separating axes for the pair of smaller, fixed-orientation squares."""
    c,s,r = first
    d,t,h = second
    axes = []
    for x,y in ((c,s),(-s,c),(d,t),(-t,d)):
        gap = r*(abs(c*x+s*y)+abs(-s*x+c*y)) + h*(abs(d*x+t*y)+abs(-t*x+d*y))
        axes.extend(((x,y,gap),(-x,-y,gap)))
    return axes


@lru_cache(None)
def shapes(band, sign):
    lo,hi = band
    # The absolute angle error from the midpoint pose is <= hi-lo radians.
    # Multiplication by 1/(1+hi-lo) keeps that square inside every true pose.
    core = (*direction(sign*(lo+hi)/2), HALF/(1+hi-lo))
    radius = sum(direction(lo))/2
    normals = [(x,y,radius+HALF) for x,y in ((1,0),(-1,0),(0,1),(0,-1))]
    # For a rotated edge separating the true tile from a flat square,
    # n.delta >= (1+|nx|+|ny|)/2. Each arc lies in one closed quadrant,
    # so an affine test passing on the arc passes at an enclosing vertex.
    interval = (lo,hi) if sign > 0 else (-hi,-lo)
    for x,y in arc_vertices(*interval):
        for a,b in ((x,y),(-y,x),(-x,-y),(y,-x)):
            normals.append((a,b,(1+abs(a)+abs(b))/2))
    return core, normals, core_axes(core, FLAT)


def mark(index, side):
    return EDGE + index*(side-2*EDGE)/3


def bands(edges):
    assert edges[0] == 0 and (1+edges[-2])**2 < 2 < (1+edges[-1])**2
    assert all(a < b for a,b in zip(edges,edges[1:]))
    return tuple(zip(edges,edges[1:]))


def angle_cover():
    return [(a,b,s,t) for a,b in combinations_with_replacement(bands(CORE_EDGES),2)
            for s,t in product((-1,1),repeat=2)]


@lru_cache(None)
def integer_axis(x, y, gap, grid):
    """Outward relaxation after rounding each center to the nearest mesh point."""
    magnitude = max(abs(x),abs(y))
    x,y,gap = F(x)/magnitude, F(y)/magnitude, F(gap)/magnitude
    scale = 1000
    a,b = round(scale*x),round(scale*y)
    # Each coordinate difference has rounding error <= 1 in mesh units.
    # All rounded coordinate differences have magnitude <= 5*grid.
    rhs = grid*scale*gap-scale*(abs(x)+abs(y))
    rhs -= 5*grid*(abs(scale*x-a)+abs(scale*y-b))
    return a,b,ceil(rhs)


def check(job, grid=128, seconds=60):
    a,b,sign_a,sign_b = job
    model = cp_model.CpModel()
    centers, bounds = [], []

    def add_center(box):
        # Use floor(grid*x + 1/2) as a single consistent tie rule.
        limits = [(ceil(grid*lo-HALF),floor(grid*hi+HALF)) for lo,hi in box]
        i = len(centers)
        centers.append(tuple(model.new_int_var(lo,hi,f"p{i}_{k}") for k,(lo,hi) in enumerate(limits)))
        bounds.append(limits)
        return i

    def separate(i, j, axes, orientation=None):
        alternatives = []
        for x,y,d in sorted({integer_axis(*axis,grid) for axis in axes}):
            low = high = 0
            for k,coef in enumerate((x,y)):
                left,right = bounds[i][k],bounds[j][k]
                ends = coef*(left[0]-right[1]), coef*(left[1]-right[0])
                low += min(ends)
                high += max(ends)
            if low >= d:
                return
            if high >= d:
                alternatives.append(x*(centers[i][0]-centers[j][0])+y*(centers[i][1]-centers[j][1]) >= d)
        if len(alternatives) == 1:
            constraint = model.add(alternatives[0])
            if orientation is not None:
                constraint.only_enforce_if(orientation)
            return
        choices = []
        for inequality in alternatives:
            flag = model.new_bool_var("")
            model.add(inequality).only_enforce_if(flag)
            choices.append(flag)
        if orientation is not None:
            choices.append(orientation.Not())
        model.add_bool_or(choices)

    flats = {}
    for i,j in product(range(4),repeat=2):
        if (i,j) == (1,1):
            continue
        box = []
        for index,short in ((i,j==1),(j,i==1)):
            rank = index - int(short and index>1)
            free = SIDE_HI-4+int(short)
            box.append((max(rank+HALF,mark(index,SIDE_LO)-HALF),
                        min(rank+HALF+free,mark(index,SIDE_HI)+HALF,SIDE_HI-HALF)))
        flats[i,j] = add_center(box)
    for first,second in combinations(flats,2):
        i,j = flats[first],flats[second]
        if first[0] == second[0]:
            model.add(centers[j][1]-centers[i][1] >= grid)
        elif first[1] == second[1]:
            model.add(centers[j][0]-centers[i][0] >= grid)
        else:
            separate(i,j,((1,0,1),(-1,0,1),(0,1,1),(0,-1,1)))

    # The first two tiles meet both short lines. Their coordinate distance
    # from either line is at most half a unit-square diagonal.
    cap = F(".707107")
    assert 2*cap*cap > 1 and SIDE_HI < 5
    cross = [(mark(1,SIDE_LO)-cap,mark(1,SIDE_HI)+cap)]*2
    intersections = []
    for band,sign in ((a,sign_a),(b,sign_b)):
        tile = add_center(cross)
        core,normals,inner_normals = shapes(band,sign)
        intersections.append((tile,core))
        for flat in flats.values():
            separate(tile,flat,normals)
            separate(tile,flat,inner_normals)
    (left,first_core),(right,second_core) = intersections
    separate(left,right,core_axes(first_core,second_core))

    third = add_center([(mark(2,SIDE_LO),mark(3,SIDE_HI))]*2)
    poses = []
    for band,sign in product(bands(THIRD_EDGES),(-1,1)):
        pose = model.new_bool_var("")
        poses.append(pose)
        core,normals,inner_normals = shapes(band,sign)
        for flat in flats.values():
            separate(third,flat,normals,pose)
            separate(third,flat,inner_normals,pose)
        for tile,other in intersections:
            separate(third,tile,core_axes(core,other),pose)
    model.add_exactly_one(poses)
    solver = cp_model.CpSolver()
    solver.parameters.max_time_in_seconds = seconds
    solver.parameters.num_search_workers = 1
    solver.parameters.linearization_level = 0
    return solver.status_name(solver.solve(model))


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--workers", type=int, default=6)
    parser.add_argument("--seconds", type=int, default=60)
    parser.add_argument("--grid", type=int, default=128)
    args = parser.parse_args()
    if min(args.workers,args.seconds,args.grid) <= 0 or args.grid > 1000000:
        parser.error("Use positive options and a grid of at most 1000000")
    jobs = angle_cover()
    assert (2*SIDE_LO-7)**2 < 7 < (2*SIDE_HI-7)**2 and 2*SIDE_LO > 7
    print(f"Interior vacancy (1,1), ordinary gap (2,2), {len(jobs)} boxes, grid {args.grid}, OR-Tools {ortools.__version__}",flush=True)
    counts = Counter()
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        for (a,b,s,t),status in zip(jobs,pool.map(partial(check,grid=args.grid,seconds=args.seconds),jobs)):
            print(f"[{a[0]},{a[1]}] [{b[0]},{b[1]}] {s:+d} {t:+d} {status}",flush=True)
            counts[status] += 1
    print(dict(counts),flush=True)
    raise SystemExit(0 if counts["INFEASIBLE"] == len(jobs) else 1)
