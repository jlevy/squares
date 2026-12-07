"""Replay or refine each signed orientation pair not decided by the grouped cover."""
from argparse import ArgumentParser
from concurrent.futures import ProcessPoolExecutor,as_completed
from itertools import product
from pathlib import Path
import json
from n18_fifteen_census import bands,check,kind
from n18_fifteen_refine import EDGES,GROUPS,unpack

POSES=tuple(product(bands(EDGES),(-1,1)))

def pairs(group):
    return [(a,b) for a,b in product(GROUPS[group[0]],GROUPS[group[1]]) if a<=b]

def test(job,pair,seconds,grid):
    a,b=pair
    return check(job,seconds=seconds,grid=grid,pinned=(POSES[a],POSES[b],None))

if __name__=="__main__":
    p=ArgumentParser(description=__doc__)
    p.add_argument("--source",type=Path,required=True)
    p.add_argument("--log",type=Path,required=True)
    p.add_argument("--new-only",action="store_true")
    p.add_argument("--ordinary-only",action="store_true")
    p.add_argument("--workers",type=int,default=8)
    p.add_argument("--seconds",type=int,default=20)
    p.add_argument("--grid",type=int,default=512)
    args=p.parse_args()
    items=[]
    for row in map(json.loads,args.source.read_text().splitlines()):
        if row["status"]=="INFEASIBLE":
            continue
        job=unpack(row)
        if args.new_only and any(kind(job[0],cell)=="O" for cell in job[1]):
            continue
        if args.ordinary_only and all(kind(job[0],cell)!="O" for cell in job[1]):
            continue
        for pair in pairs(row["groups"]):
            items.append((job,pair))
    with ProcessPoolExecutor(args.workers) as pool,args.log.open("w",encoding="utf-8") as out:
        active={pool.submit(test,j,pair,args.seconds,args.grid):(j,pair) for j,pair in items}
        for future in as_completed(active):
            (h,c),pair=active[future]
            print(json.dumps(dict(hole=h,cells=c,pair=pair,status=future.result())),file=out,flush=True)
