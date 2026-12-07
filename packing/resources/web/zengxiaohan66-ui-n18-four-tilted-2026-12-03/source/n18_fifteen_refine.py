"""Split the orientations of the two cross tiles in unresolved census rows."""
from argparse import ArgumentParser
from collections import Counter
from concurrent.futures import ProcessPoolExecutor,as_completed
from fractions import Fraction as F
from itertools import combinations_with_replacement
from pathlib import Path
import json
from n18_fifteen_census import check,kind

EDGES=tuple(map(F,("0",".04",".08",".12",".16",".20",".24",".28",".32",".36",".39",".41422")))
GROUPS=tuple(tuple(range(i,min(i+4,2*(len(EDGES)-1)))) for i in range(0,2*(len(EDGES)-1),4))

def unpack(row):
    return tuple(row["hole"]),tuple(tuple(map(tuple,c)) for c in row["cells"])

def refinements(job):
    h,cells=job
    assert [kind(h,c) for c in cells[:2]]==["X","X"] and cells[0]==cells[1]
    return combinations_with_replacement(range(len(GROUPS)),2)

def run_one(job,groups,seconds,grid):
    i,j=groups
    return check(job,seconds,grid,EDGES,True,(GROUPS[i],GROUPS[j],None))

if __name__=="__main__":
    p=ArgumentParser(description=__doc__)
    p.add_argument("--source",type=Path,required=True)
    p.add_argument("--log",type=Path,required=True)
    p.add_argument("--seconds",type=int,default=30)
    p.add_argument("--grid",type=int,default=512)
    p.add_argument("--workers",type=int,default=10)
    args=p.parse_args()
    jobs=[unpack(row) for row in map(json.loads,args.source.read_text().splitlines()) if row["status"]!="INFEASIBLE"]
    jobs.sort(key=lambda job: sum(kind(job[0],c)=="O" for c in job[1]))
    counts=Counter()
    with ProcessPoolExecutor(args.workers) as pool,args.log.open("w",encoding="utf-8") as out:
        running={pool.submit(run_one,job,g,args.seconds,args.grid):(job,g) for job in jobs for g in refinements(job)}
        for f in as_completed(running):
            (h,c),g=running[f]
            s=f.result()
            counts[s]+=1
            print(json.dumps(dict(hole=h,cells=c,groups=g,status=s)),file=out,flush=True)
    print(dict(counts))
