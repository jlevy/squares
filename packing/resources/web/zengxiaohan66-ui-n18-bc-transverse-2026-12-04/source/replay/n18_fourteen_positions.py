"""Enumerate the complete full-line location partition for fourteen labelled flat tiles."""
from argparse import ArgumentParser
from collections import Counter
from csv import writer
from fractions import Fraction
from itertools import combinations, combinations_with_replacement, product
from math import comb
from pathlib import Path

POINTS=tuple(product(range(4),repeat=2))
TARGET=((1,1),(1,2))


def transform(pair, action, flip):
    x,y=pair
    if action & 1:
        x,y=y,x
    return (flip(x) if action & 2 else x,flip(y) if action & 4 else y)


def mapped_holes(holes,action):
    return tuple(sorted(transform(p,action,lambda i:3-i) for p in holes))


def mapped_cells(cells,action):
    return tuple(sorted(transform(c,action,lambda ab:(3-ab[1],3-ab[0])) for c in cells))


def normal_form(holes):
    return min(mapped_holes(holes,g) for g in range(8))


def strips(missing):
    full=[i for i in range(4) if i not in missing]
    walls=[-1,*full,4]
    return tuple(ab for ab in zip(walls,walls[1:]) if ab not in ((-1,0),(3,4)))


def cells_for(holes):
    xs,ys=zip(*holes)
    return tuple(product(strips(xs),strips(ys)))


def position_cases():
    orbits=Counter(normal_form(h) for h in combinations(POINTS,2))
    for h in sorted(orbits):
        allowed=cells_for(h)
        stabilizer=[g for g in range(8) if mapped_holes(h,g)==h]
        for t in combinations_with_replacement(allowed,4):
            rep=min(mapped_cells(t,g) for g in stabilizer)
            yield h,t,rep


def independently_check(rows):
    # Enumerate all ordered physical cells for each of the 120 hole pairs.
    # Alternatively obtain strips by starting with the three gaps between
    # marks and merging across each missing line, extending to the wall
    # when the first/last line is deficient.
    def merged(missing):
        gaps=[[i,i+1] for i in range(3)]
        if 0 in missing:
            gaps[0][0]=-1
        if 3 in missing:
            gaps[-1][1]=4
        result=[gaps[0]]
        for l,r in gaps[1:]:
            if l in missing:
                result[-1][1]=r
            else:
                result.append([l,r])
        return list(map(tuple,result))
    found=set()
    total=0
    for holes in combinations(POINTS,2):
        h=normal_form(holes)
        action=next(g for g in range(8) if mapped_holes(holes,g)==h)
        allowed=product(*(merged(set(v)) for v in zip(*holes)))
        mapping=[mapped_cells([c],action)[0] for c in allowed]
        for ordered in product(mapping,repeat=4):
            total+=1
            found.add((h,tuple(sorted(ordered))))
    assert found=={(h,t) for h,t,_ in rows}
    return total


def repeated_narrow(cells):
    """Two centers anywhere in the same gap between adjacent full lines."""
    for axis in range(2):
        seen=set()
        for cell in cells:
            lo,hi=cell[axis]
            if 0<=lo and hi<=3 and hi==lo+1:
                if lo in seen:
                    return True
                seen.add(lo)
    return False


def check_capacity_constants():
    # For angle theta, w=cos(theta)+sin(theta). The combined chord demand
    # on the two lines is >=2*(w-p)/(w*w-1), decreasing up to w=sqrt(2).
    side=Fraction("4.82288")
    edge=Fraction(".99999")
    root_lower=Fraction("1.41421")
    pitch=(side-2*edge)/3
    spare=side-4
    assert root_lower**2<2 and pitch<1 and edge<1
    assert root_lower-spare/2>edge
    assert 2*(root_lower-pitch)>Fraction(".9464")
    assert 2*(root_lower-pitch)>spare


def cell_name(c):
    def strip_name(ab):
        a,b=ab
        return f"{'墙' if a<0 else a+1}–{'墙' if b>3 else b+1}"
    return " / ".join(map(strip_name,c))


def hole_name(h):
    return "、".join(f"({x+1},{y+1})" for x,y in h)


def save(rows,inventory,summary):
    counts=Counter(h for h,t,rep in rows)
    distinct=sorted({(h,rep) for h,t,rep in rows})
    rep_ids={row:f"P{i:04d}" for i,row in enumerate(distinct,1)}
    with inventory.open("w",encoding="utf-8-sig",newline="") as f:
        out=writer(f)
        out.writerow(["序号","两个空标记（列,行；从1开始）","方块1（横向范围 / 纵向范围）","方块2","方块3","方块4","镜像归并编号","窄带容量判据"])
        for i,(h,t,rep) in enumerate(rows,1):
            status="已排除" if repeated_narrow(t) else "未决"
            out.writerow([i,hole_name(h),*map(cell_name,t),rep_ids[h,rep],status])
    with summary.open("w",encoding="utf-8-sig",newline="") as f:
        out=writer(f)
        out.writerow(["空标记（列,行；从1开始）","对应原始点对数","中心区数","四块组合数","进一步镜像归并后","排除数","未决数","归并后排除数","归并后未决数"])
        for h,n in sorted(counts.items()):
            copies=len({mapped_holes(h,g) for g in range(8)})
            assert n==comb(len(cells_for(h))+3,4)
            unique=[t for k,t in distinct if k==h]
            excluded=sum(repeated_narrow(t) for k,t,r in rows if k==h)
            excluded_unique=sum(map(repeated_narrow,unique))
            out.writerow([hole_name(h),copies,len(cells_for(h)),n,len(unique),excluded,n-excluded,
                          excluded_unique,len(unique)-excluded_unique])


if __name__=="__main__":
    p=ArgumentParser(description=__doc__)
    p.add_argument("--inventory",type=Path)
    p.add_argument("--summary",type=Path)
    args=p.parse_args()
    rows=list(position_cases())
    check_capacity_constants()
    raw=independently_check(rows)
    print("120 pairs,",len({h for h,t,r in rows}),"hole patterns,",len(rows),"location rows,",
          len({(h,r) for h,t,r in rows}),"location orbits,",raw,"ordered raw placements")
    unique={(h,r) for h,t,r in rows}
    assert all(repeated_narrow(t)==repeated_narrow(r) for h,t,r in rows)
    dropped=sum(repeated_narrow(t) for h,t,r in rows)
    dropped_unique=sum(repeated_narrow(r) for h,r in unique)
    print("excluded and open:", dropped,len(rows)-dropped,"; symmetry reduced:",
          dropped_unique,len(unique)-dropped_unique)
    if args.inventory and args.summary:
        save(rows,args.inventory,args.summary)
