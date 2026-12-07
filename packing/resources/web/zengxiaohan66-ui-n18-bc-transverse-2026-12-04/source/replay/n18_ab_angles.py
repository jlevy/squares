"""Expand the A/B angle window while C and D retain their wider bands."""
from argparse import ArgumentParser
from concurrent.futures import ProcessPoolExecutor,as_completed
from fractions import Fraction as F
from itertools import product
from pathlib import Path
import json

from n18_end_joint import bands,check


RADIUS=F(".16")
FULL=(F(".24"),F(".34"))
OLD=(F(".26"),F(".31"))
FIRST=(F(".25"),F(".32"))


def regions(inner=OLD,outer=FIRST):
    ab={"low":(outer[0],inner[0]),"mid":inner,"high":(inner[1],outer[1])}
    return {f"{a}-{b}":(ab[a],ab[b],FULL,FULL)
            for a,b in product(ab,repeat=2) if (a,b)!=("mid","mid")}


REGIONS=regions()
WIDE_REGIONS=regions(FIRST,FULL)


def clip(box,proven):
    """Outer cover of the part of a box left after subtracting a proved closed box."""
    intersection=tuple((max(a,c),min(b,d)) for (a,b),(c,d) in zip(box,proven))
    if any(a>=b for a,b in intersection):
        return [box]
    parts=[]
    rest=list(box)
    for i,(lo,hi) in enumerate(intersection):
        a,b=rest[i]
        if a<lo:
            parts.append(tuple(rest[:i]+[(a,lo)]+rest[i+1:]))
        if hi<b:
            parts.append(tuple(rest[:i]+[(hi,b)]+rest[i+1:]))
        rest[i]=lo,hi
    return parts


def read_logs(paths,target=REGIONS):
    for path in paths:
        for ln in path.read_text(encoding="utf-8").splitlines():
            row=json.loads(ln)
            assert row["line_budgets"] and F(row["radius"])==RADIUS
            assert row["extra_flat_cuts"] and row["fixed_core_boxes"]
            assert tuple(map(F,row["angle_half_tan"]))==FULL
            assert not row["focus"]
            assert not {"position_limits","spatial_escape","shell"}&row.keys()
            assert row["status"] in {"INFEASIBLE","UNKNOWN","FEASIBLE","OPTIMAL"}
            region=row["name"].rsplit("-",1)[0]
            assert region in target
            box=tuple(tuple(map(F,row["angle_limits"][i])) for i in "ABCD")
            assert all(a<=c<d<=b for (a,b),(c,d) in zip(target[region],box))
            yield region,row["status"],box


def audit(paths,target=REGIONS):
    closed={n:[] for n in target}
    for region,status,box in read_logs(paths,target):
        if status=="INFEASIBLE":
            closed[region].append(box)
    rest={}
    for n,box in target.items():
        open_boxes=[box]
        for solved in sorted(set(closed[n])):
            open_boxes=[part for entry in open_boxes for part in clip(entry,solved)]
        rest[n]=open_boxes
    return rest


def split(box,axis):
    a,b=box[axis]
    pieces=bands(a,b,(b-a)/2)
    return [box[:axis]+(part,)+box[axis+1:] for part in pieces]


def show(remains):
    for name,boxes in remains.items():
        print(name, len(boxes), "remaining")
        for box in boxes:
            print({n:list(map(str,span)) for n,span in zip("ABCD",box)})


if __name__=="__main__":
    if not __debug__:
        raise SystemExit("Run without -O.")
    p=ArgumentParser(description=__doc__)
    p.add_argument("log",type=Path,nargs="?")
    p.add_argument("--audit",type=Path,nargs="+")
    p.add_argument("--prior",type=Path,nargs="+")
    p.add_argument("--only",nargs="+",choices=tuple(REGIONS))
    p.add_argument("--split",choices="ABCD",action="append",default=[])
    p.add_argument("--next-band",action="store_true")
    p.add_argument("--workers",type=int,default=8)
    p.add_argument("--search-workers",type=int,default=2)
    p.add_argument("--grid",type=int,default=65536)
    p.add_argument("--seconds",type=int,default=55)
    p.add_argument("--step",type=F,default=F(".005"))
    args=p.parse_args()
    target=WIDE_REGIONS if args.next_band else REGIONS
    if args.audit:
        show(audit(args.audit,target))
        raise SystemExit(0)
    if args.log is None:
        p.error("Specify an output log or --audit.")
    remaining=audit(args.prior or [],target)
    selected=args.only or list(target)
    with ProcessPoolExecutor(args.workers) as pool,args.log.open("w",encoding="utf-8") as out:
        tasks=[]
        for region in selected:
            boxes=remaining[region]
            for tile in args.split:
                boxes=[part for box in boxes for part in split(box,"ABCD".index(tile))]
            for index,box in enumerate(boxes,1):
                job=f"{region}-{index}",RADIUS,*FULL,args.step,args.grid,args.seconds,()
                tasks.append(pool.submit(check,job,None,args.search_workers,False,True,True,
                                         dict(zip("ABCD",box)),None,None,True,True,True))
        for task in as_completed(tasks):
            row=task.result()
            print(json.dumps(row),file=out,flush=True)
            print(row["name"],row["status"],row["angle_limits"],flush=True)
